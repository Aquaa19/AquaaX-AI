# agent/core.py
import json
import re
import os
from models.manager import ModelManager
from agent.memory import ChatMemory
from agent.prompts import AGENT_SYSTEM_PROMPT
from tools.file_tool import FileTool
from tools.search_tool import SearchTool
from tools.latex_tool import LaTeXTool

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
        """Ultra-robust extraction: handles markdown, artifacts, and Windows path escaping."""
        try:
            clean_text = re.sub(r'```json\s*|\s*```', '', text).strip()
            start_idx = clean_text.find('{')
            end_idx = clean_text.rfind('}')
            
            if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                json_str = clean_text[start_idx:end_idx + 1]
                # Fix Windows unescaped backslashes
                json_str = re.sub(r'(?<!\\)\\(?!\\)', r'\\\\', json_str)
                json_str = re.sub(r'\s+', ' ', json_str)
                return json.loads(json_str)
        except Exception as e:
            print(f"!!! JSON Parse Error: {e}") 
            return None
        return None

    def _clean_final_text(self, text):
        """Removes reasoning labels and JSON residue from the user-facing answer."""
        text = re.sub(r'\{.*\}', '', text, flags=re.DOTALL)
        patterns = [
            r'PLAN:', r'THOUGHT:', r'STEP \d+:', 
            r'FINAL ANSWER:', r'\*\*FINAL ANSWER\*\*', 
            r'\[SYSTEM OBSERVATION\]:.*',
            r'OBSERVATION:', r'RESULT OF STEP \d+:', r'!!! TOOL CRITICAL ERROR:.*?!!!',
            r'\[DIRECT RENDER REQUEST\]:.*', r'\[TASK LOG\]:.*', r'SOURCE:',
            r'STRIKE \d+:.*', r'\[SYSTEM INSTRUCTION\]:.*', r'\[SYSTEM NOTE\]:.*'
        ]
        for p in patterns:
            text = re.compile(p, re.IGNORECASE).sub('', text)
        return text.strip()

    def handle_query_iterative(self, user_input):
        """
        Iterative generator with Path-Aware Smart Stop and Reasoning Chain persistence.
        """
        # 1. Hardcoded Spotify trigger
        if any(t in user_input.lower() for t in ["play songs", "play music"]):
            yield {"type": "answer", "content": "Opening your 'VIBE' library on Spotify now, Aqua! Enjoy the deep work session."}
            return

        # 2. History Retrieval
        history_list = self.memory.get_history_list()
        last_assistant_msg = next((m["content"] for m in reversed(history_list) if m["role"] == "assistant"), "")
        
        # 3. Memory Override
        report_keywords = ["report", "summary", "summarize", "analyze", "what is in", "what file"]
        if "Contents of" in last_assistant_msg and any(k in user_input.lower() for k in report_keywords):
            user_input = (
                f"[SYSTEM NOTE]: The conversation history already contains the folder contents. "
                f"DO NOT use file_tool 'list'. Use the existing data to answer: {user_input}"
            )

        is_find_request = any(kw in user_input.lower() for kw in ["find", "locate", "where is", "search for file", "list files", "show files"])
        latex_patterns = [r'\\documentclass', r'\\begin\{document\}', r'\\section\{']
        is_direct_latex = (not is_find_request and (any(re.search(p, user_input) for p in latex_patterns)))

        working_logic_chain = []
        final_answer_found = False
        
        for i in range(6):
            latex_errors = sum(1 for item in working_logic_chain if "LATEX ERROR" in item["content"])
            
            # --- Input Preparation ---
            if is_direct_latex and i == 0:
                iteration_input = f"[DIRECT RENDER REQUEST]: Use latex_tool action='render'.\nSOURCE:\n{user_input}"
            elif working_logic_chain:
                chain_str = "\n".join([f"{item['role']}: {item['content']}" for item in working_logic_chain])
                instruction = ""
                if latex_errors >= 2:
                    instruction = "\n[SYSTEM INSTRUCTION]: LaTeX failed twice. Pivot to file_tool to write .txt."
                elif is_find_request:
                    instruction = "\n[SYSTEM INSTRUCTION]: Use file_tool 'list' for discovery."
                iteration_input = f"[TASK LOG]:\n{chain_str}{instruction}\n\nUSER_REQUEST: {user_input}"
            else:
                iteration_input = user_input

            # --- Model Generation ---
            raw_response = self.model_manager.generate(iteration_input, AGENT_SYSTEM_PROMPT, history_list)
            data = self._extract_json(raw_response)
            
            if not data:
                yield {
                    "type": "step_update", "step_num": i + 1,
                    "plan": ["Format Correction"],
                    "thought": f"Parsing response... (Raw: {raw_response[:25]}...)",
                    "system": "JSON Parse Failure. Retrying..."
                }
                working_logic_chain.append({"role": "SYSTEM", "content": "ERROR: Invalid JSON. Ensure your next response is a valid JSON block."})
                continue

            # --- Tool Execution ---
            if "tool" in data:
                tool_name, action, params = data["tool"], data.get("action", "run"), data.get("params", {})
                
                yield {
                    "type": "step_update", "step_num": i + 1,
                    "plan": data.get("plan", []),
                    "thought": data.get("thought", "Analyzing..."),
                    "system": f"Calling {tool_name}..."
                }

                if tool_name in self.tools:
                    try:
                        if tool_name == "latex_tool":
                            observation = self.tools[tool_name].run("render", params.get("content"), params.get("filename", "document"))
                        elif tool_name == "file_tool":
                            observation = self.tools[tool_name].run(action, params.get("path", "."), params.get("filename"), params.get("content"))
                        else:
                            observation = self.tools[tool_name].run(query=params.get("query", user_input))
                    except Exception as e:
                        observation = f"EXECUTION ERROR: {str(e)}"
                else:
                    observation = f"SYSTEM ERROR: Tool '{tool_name}' not found."

                formatted_obs = f"!!! TOOL CRITICAL ERROR: {observation} !!!" if "ERROR" in observation else observation
                
                # --- PATH-AWARE SMART STOP ---
                if working_logic_chain:
                    last_obs_item = next((item for item in reversed(working_logic_chain) if item["role"] == "SYSTEM_OBSERVATION"), None)
                    if last_obs_item:
                        last_obs_content = last_obs_item["content"]
                        clean_current = re.sub(r'^(?:RESULT OF STEP \d+: |STEP \d+ RESULT: )', '', formatted_obs)
                        clean_last = re.sub(r'^(?:RESULT OF STEP \d+: |STEP \d+ RESULT: )', '', last_obs_content)
                        
                        current_path_hint = params.get("path", "").lower()
                        path_match = current_path_hint in clean_last.lower() or not current_path_hint
                        
                        if clean_current == clean_last and path_match:
                            final_answer_found = True
                            clean_text = f"I've already confirmed those folder contents: {clean_current}"
                            self.memory.add_message("assistant", clean_text)
                            yield {"type": "answer", "content": clean_text}
                            break
                
                working_logic_chain.append({"role": "SYSTEM_OBSERVATION", "content": f"RESULT OF STEP {i+1}: {formatted_obs}"})

                # --- Exit Success States (Captures Reasoning for UI) ---
                if "SUCCESS" in observation and tool_name == "file_tool" and action == "write":
                    final_answer_found = True
                    self.memory.add_message("user", user_input)
                    self.memory.add_message("assistant", observation)
                    yield {"type": "answer", "content": f"Success: {observation}"}
                    break

                if action == "list" and "Contents of" in observation and is_find_request:
                    final_answer_found = True
                    self.memory.add_message("user", user_input)
                    self.memory.add_message("assistant", observation)
                    yield {"type": "answer", "content": f"Discovery complete:\n{observation}"}
                    break
                
                yield { "type": "step_update", "step_num": i + 1, "plan": data.get("plan", []),
                        "thought": f"Observation: {formatted_obs[:80]}...", "system": "Step complete." }
                continue 

            # --- Final Answer Phase ---
            clean_text = self._clean_final_text(raw_response)
            if clean_text:
                self.memory.add_message("user", user_input)
                self.memory.add_message("assistant", clean_text)
                yield {"type": "answer", "content": clean_text}
                final_answer_found = True
                break
        
        if not final_answer_found:
            msg = "Logic limit reached. Please check the logs for tool results."
            self.memory.add_message("assistant", msg)
            yield {"type": "answer", "content": msg}