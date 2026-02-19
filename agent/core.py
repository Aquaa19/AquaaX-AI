import json
import re
import traceback
from models.manager import ModelManager
from agent.memory import ChatMemory
from agent.prompts import AGENT_SYSTEM_PROMPT
from tools.file_tool import FileTool
from tools.search_tool import SearchTool
from tools.latex_tool import LaTeXTool
from tools.system_tool import SystemTool
from logger import log_ai_response, log_error


class AquaaXAgent:
    TOOL_ALLOWLIST = {
        "logic_reasoning": [],
        "system_check": ["system_tool"],
        "file_ops": ["file_tool"],
        "report_gen": ["latex_tool"],
        "knowledge_search": ["search_tool"],
        "unknown": ["file_tool", "search_tool", "latex_tool", "system_tool"]
    }

    # Single-use intents: one tool call = task complete
    SINGLE_USE_INTENTS = {
        "system_check": "system_tool",
        "file_ops": "file_tool",
        "report_gen": "latex_tool",
        "knowledge_search": "search_tool",
    }

    def __init__(self, model_manager=None):
        self.model_manager = model_manager if model_manager else ModelManager()
        self.memory = ChatMemory(max_messages=15)
        self.tools = {
            "file_tool": FileTool(),
            "search_tool": SearchTool(),
            "latex_tool": LaTeXTool(),
            "system_tool": SystemTool()
        }

    def _infer_intent(self, user_input):
        t = user_input.lower()
        if any(k in t for k in ["logic", "reason", "puzzle"]):
            return "logic_reasoning"
        if any(k in t for k in ["cpu", "gpu", "ram", "system", "spec"]):
            return "system_check"
        if any(k in t for k in ["file", "read", "write", "save", "open", "create"]):
            return "file_ops"
        if any(k in t for k in ["report", "pdf", "latex"]):
            return "report_gen"
        if any(k in t for k in ["search", "who is", "history", "latest"]):
            return "knowledge_search"
        return "unknown"

    def _clean_final_text(self, text):
        text = re.sub(r"```json.*?```", "", text, flags=re.DOTALL)
        text = re.sub(r"\{.*\}", "", text, flags=re.DOTALL)
        return text.strip()

    # 🔧 FIX 1: extract filename for file_ops
    def _extract_filename(self, user_input):
        match = re.search(r"(data/[\\w/.-]+\\.txt)", user_input)
        if match:
            return match.group(1)
        # safe default
        return "data/logs/test_log.txt"

    def _execute_tool(self, tool_name, action, params, user_input):
        try:
            tool = self.tools[tool_name]
            if tool_name == "system_tool":
                return tool.run(action=action, **params)
            if tool_name == "search_tool":
                return tool.run(query=params.get("query", user_input))
            if tool_name == "latex_tool":
                return tool.run(
                    "render",
                    params.get("content", ""),
                    params.get("filename", "document")
                )
            if tool_name == "file_tool":
                return tool.run(
                    params.get("action", action),
                    params.get("path", "."),
                    params.get("filename", ""),
                    params.get("content")
                )
            return "ERROR: Unknown tool."
        except Exception as e:
            return f"EXECUTION ERROR: {str(e)}"

    # 🔧 FIX 2: correct system_tool action
    def _inject_tool_by_intent(self, intent, user_input):
        if intent == "system_check":
            return "system_tool", "get_stats", {}
        if intent == "file_ops":
            filename = self._extract_filename(user_input)
            return "file_tool", "read", {"filename": filename}
        if intent == "report_gen":
            return "latex_tool", "render", {
                "content": "\\documentclass{article}\\begin{document}Report\\end{document}",
                "filename": "monthly_report"
            }
        if intent == "knowledge_search":
            return "search_tool", "run", {}
        return None

    def handle_query_iterative(self, user_input, intent=None):
        if intent is None:
            intent = self._infer_intent(user_input)

        history = self.memory.get_history_list()

        try:
            # LOGIC-ONLY
            if intent == "logic_reasoning":
                raw = self.model_manager.generate(
                    user_input,
                    AGENT_SYSTEM_PROMPT,
                    history,
                    role="agent"
                )
                answer = self._clean_final_text(raw)
                self.memory.add_message("user", user_input)
                self.memory.add_message("assistant", answer)
                log_ai_response(answer)
                yield {"type": "answer", "content": answer}
                return

            # SINGLE-USE AUTO-FINALIZATION
            if intent in self.SINGLE_USE_INTENTS:
                injected = self._inject_tool_by_intent(intent, user_input)
                if injected:
                    tool, action, params = injected
                    obs = self._execute_tool(tool, action, params, user_input)

                    final_answer = (
                        f"Tool used: {tool}\n\n"
                        f"Result:\n{obs}"
                    )

                    self.memory.add_message("user", user_input)
                    self.memory.add_message("assistant", final_answer)
                    log_ai_response(final_answer)

                    yield {
                        "type": "step_update",
                        "tool_decision": tool,
                        "observation": obs
                    }
                    yield {
                        "type": "answer",
                        "content": final_answer
                    }
                    return

            # Fallback
            raw = self.model_manager.generate(
                user_input,
                AGENT_SYSTEM_PROMPT,
                history,
                role="agent"
            )
            answer = self._clean_final_text(raw)
            yield {"type": "answer", "content": answer}

        except Exception as e:
            err = f"CRITICAL ERROR: {str(e)}\n{traceback.format_exc()}"
            log_error(err, context=user_input)
            yield {"type": "answer", "content": err}
