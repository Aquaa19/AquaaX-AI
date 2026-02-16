#agent/core.py

import json
import re
import os
import traceback
from models.manager import ModelManager
from agent.memory import ChatMemory
from agent.prompts import AGENT_SYSTEM_PROMPT
from tools.file_tool import FileTool
from tools.search_tool import SearchTool
from tools.latex_tool import LaTeXTool
from logger import log_ai_response, log_error

class AquaaXAgent:
    def __init__(self):
        self.model_manager = ModelManager()
        self.memory = ChatMemory(max_messages=15)
        self.tools = {
            "file_tool": FileTool(),
            "search_tool": SearchTool(),
            "latex_tool": LaTeXTool()
        }

    def _extract_json(self, text):
        if not text: return None
        
        text = text.replace('```json', '').replace('```', '').strip()
        
        try:
            start_idx = text.find('{')
            end_idx = text.rfind('}')
            
            if start_idx == -1 or end_idx == -1 or end_idx <= start_idx:
                return None
                
            json_str = text[start_idx:end_idx + 1]
            
            # Sanitize newlines inside strings
            if '\n' in json_str:
                 json_str = json_str.replace('\n', ' ')

            # Normalize backslashes
            json_str = re.sub(r'(?<!\\)\\(?!["\\\/bfnrt]|u[0-9a-fA-F]{4})', r'\\\\', json_str)
            
            # Remove trailing commas
            json_str = re.sub(r',\s*([\]}])', r'\1', json_str)
            
            return json.loads(json_str, strict=False)

        except Exception:
            # Fallback regex for tool structure
            try:
                match = re.search(r'(\{.*"tool":\s*".*?"\s*\})', text, re.DOTALL)
                if match:
                    inner = match.group(1)
                    inner = inner.replace('\n', ' ')
                    inner = re.sub(r'(?<!\\)\\(?!["\\\/bfnrt]|u[0-9a-fA-F]{4})', r'\\\\', inner)
                    return json.loads(inner, strict=False)
            except:
                pass
            return None

    def _clean_final_text(self, text):
        text = re.sub(r'```json.*?```', '', text, flags=re.DOTALL)
        text = re.sub(r'\{.*\}', '', text, flags=re.DOTALL)
        
        patterns = [
            r'(PLAN|THOUGHT|STEP \d+|FINAL ANSWER|OBSERVATION|SYSTEM|PROGRESS LOG|INSTRUCTION|TASK_LOG|USER_GOAL|GUIDANCE|VALIDATION):',
            r'\[.*?\]:',
            r'!!!.*?!!!',
            r'MISSION (STATUS|COMPLETE):.*',
            r'Retrying JSON block',
            r'Ensuring milestones\.\.\.'
        ]
        for p in patterns:
            text = re.compile(p, re.IGNORECASE | re.DOTALL).sub('', text)
        
        text = text.replace('\\n', '\n').replace('\\"', '"').replace("\\'", "'")
        return text.strip()

    def _escape_latex(self, text):
        if not isinstance(text, str): return text
        chars = {'&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#', '_': r'\_'}
        for char, escaped in chars.items():
            text = re.sub(r'(?<!\\)' + re.escape(char), escaped, text)
        return text

    def _execute_tool(self, tool_name, action, params, user_input):
        if tool_name not in self.tools:
            return f"ERROR: Tool '{tool_name}' is not registered."
        
        try:
            tool = self.tools[tool_name]
            
            if tool_name == "latex_tool":
                content = params.get("content", "")
                if "\\documentclass" not in content and action == "render":
                    return "ERROR: LaTeX content MUST start with \\documentclass."
                content = self._escape_latex(content)
                return tool.run("render", content, params.get("filename", "document"))
            
            if tool_name == "file_tool":
                action = params.get("action", action)
                filename = params.get("filename", "")
                path = params.get("path", ".")

                if action == "write" and filename and "." not in filename:
                    filename += ".txt"

                path = path.lstrip('\\/')
                if filename and (os.sep in filename or "/" in filename):
                    path = os.path.dirname(filename) or path
                    filename = os.path.basename(filename)
                
                if action == "read" and not filename and path != ".":
                    filename = os.path.basename(path)
                    path = os.path.dirname(path) or "."

                return tool.run(action, path, filename, params.get("content"))
            
            if tool_name == "search_tool":
                return tool.run(query=params.get("query", user_input))
            
            return tool.run(**params)
        except Exception as e:
            error_msg = f"EXECUTION ERROR: {str(e)}"
            log_error(error_msg, context=f"Tool: {tool_name}, Action: {action}")
            return error_msg

    def _get_milestones(self, goal, chain):
        log_text = str(chain).upper()
        
        has_read = "READING CONTENT" in log_text
        has_rendered = False
        has_fallback = False
        
        for step in chain:
            content = str(step.get("content", "")).upper()
            if "SUCCESS" in content and "PDF" in content:
                has_rendered = True
            if "SUCCESS" in content and ("SAVED" in content or ".TXT" in content):
                has_fallback = True
                
        is_complete = False
        if has_read and (has_rendered or has_fallback):
            is_complete = True
            
        return {"is_complete": is_complete, "has_read": has_read}

    def handle_query_iterative(self, user_input):
        session_log = []
        session_log.append(f"USER QUERY: {user_input}\n")
        
        try:
            if any(t in user_input.lower() for t in ["play songs", "play music"]):
                response = "Opening your 'VIBE' library on Spotify now!"
                log_ai_response(f"USER QUERY: {user_input}\nFINAL ANSWER: {response}")
                yield {"type": "answer", "content": response}
                return

            history = self.memory.get_history_list()
            chain = []
            
            for i in range(1, 10):
                ms = self._get_milestones(user_input, chain)
                
                if not chain:
                    prompt = f"USER_GOAL: {user_input}\nINSTRUCTION: Output the first JSON tool call."
                else:
                    log_entries = [f"Step {idx+1}: {c['content']}" for idx, c in enumerate(chain)]
                    
                    if ms["is_complete"]:
                        # Force plain text, block JSON
                        instruction = "MISSION SUCCESS. The PDF or file is ready. Summarize findings in plain text and STOP."
                        schema_instruction = "FORMAT: Plain text summary only. DO NOT USE JSON."
                    elif ms["has_read"]:
                        instruction = "File content retrieved. Now RENDER the LaTeX report or save as fallback. Use JSON."
                        schema_instruction = 'SCHEMA: {"plan": ["next steps"], "thought": "reasoning", "tool": "tool_name", "action": "action", "params": {}}'
                    else:
                        instruction = "Locate and READ the file. Use JSON."
                        schema_instruction = 'SCHEMA: {"plan": ["next steps"], "thought": "reasoning", "tool": "tool_name", "action": "action", "params": {}}'

                    prompt = (
                        f"USER_GOAL: {user_input}\n"
                        f"LOG:\n" + "\n".join(log_entries) + 
                        f"\nGUIDANCE: {instruction}\n"
                        f"{schema_instruction}"
                    )

                raw_response = self.model_manager.generate(prompt, AGENT_SYSTEM_PROMPT, history)
                session_log.append(f"--- STEP {i} RAW RESPONSE ---\n{raw_response}\n")
                
                data = self._extract_json(raw_response)

                if not data:
                    if ms["is_complete"]:
                        answer = self._clean_final_text(raw_response)
                        if answer:
                            self.memory.add_message("user", user_input)
                            self.memory.add_message("assistant", answer)
                            session_log.append(f"--- FINAL ANSWER ---\n{answer}")
                            log_ai_response("\n".join(session_log))
                            yield {"type": "answer", "content": answer}
                            return
                    
                    yield {"type": "step_update", "step_num": i, "plan": ["JSON Recovery"], "thought": "Repairing output format...", "system": "Retrying JSON"}
                    chain.append({
                        "role": "SYSTEM", 
                        "content": "ERROR: Your last response was not valid JSON. You MUST provide a single JSON block. Example: {\"tool\": \"file_tool\", \"action\": \"list\", \"params\": {\"path\": \".\"}}"
                    })
                    continue

                if "tool" in data:
                    if ms["is_complete"]:
                         chain.append({"role": "SYSTEM", "content": "MISSION COMPLETE. Stop using tools. Provide a plain text summary."})
                         continue

                    tool_name, action, params = data["tool"], data.get("action", "run"), data.get("params", {})
                    sig = json.dumps({"t": tool_name, "a": action, "p": params}, sort_keys=True)
                    
                    if any(entry.get("sig") == sig for entry in chain):
                        chain.append({"role": "SYSTEM", "content": "ERROR: Redundant action. Change your path or target."})
                        continue

                    yield {"type": "step_update", "step_num": i, "plan": data.get("plan", []), "thought": data.get("thought", "Thinking..."), "system": f"Active: {tool_name}"}
                    
                    observation = self._execute_tool(tool_name, action, params, user_input)
                    session_log.append(f"--- STEP {i} OBSERVATION ---\n{observation}\n")
                    
                    if "EXECUTION ERROR" in observation:
                         log_error(observation, context=f"User Query: {user_input}\nStep: {i}")

                    chain.append({"role": "SYSTEM_OBSERVATION", "content": observation, "sig": sig})
                    
                    yield {"type": "step_update", "step_num": i, "plan": data.get("plan", []), "thought": f"Observed: {observation[:80]}...", "system": "Step complete."}
                    continue

                answer = self._clean_final_text(raw_response)
                if answer and ms["is_complete"]:
                    self.memory.add_message("user", user_input)
                    self.memory.add_message("assistant", answer)
                    session_log.append(f"--- FINAL ANSWER ---\n{answer}")
                    log_ai_response("\n".join(session_log))
                    yield {"type": "answer", "content": answer}
                    return

            final_msg = "The logic limit was reached. Please check data/outputs/ for generated reports."
            session_log.append(f"--- LIMIT REACHED ---\n{final_msg}")
            log_ai_response("\n".join(session_log))
            yield {"type": "answer", "content": final_msg}

        except Exception as e:
            error_msg = f"CRITICAL AGENT ERROR: {str(e)}\n{traceback.format_exc()}"
            log_error(error_msg, context=f"User Query: {user_input}")
            session_log.append(f"--- CRITICAL ERROR ---\n{error_msg}")
            log_ai_response("\n".join(session_log))
            yield {"type": "answer", "content": f"An internal error occurred: {str(e)}"}