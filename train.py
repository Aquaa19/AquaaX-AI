import time
import random
import json
import os
from datetime import datetime
from colorama import Fore, Style, init
from agent.core import AquaaXAgent
from models.manager import ModelManager

init(autoreset=True)


class SyntheticDataEngine:
    def __init__(self, manager):
        self.manager = manager
        self.personas = [
            "a non-technical user (vague, polite)",
            "a rushed developer (curt, technical, typo-prone)",
            "a data analyst (precise, demanding)",
            "a curious student (inquisitive, open-ended)"
        ]

    def generate_scenario(self, skill):
        persona = random.choice(self.personas)

        base = {
            "system_check": "Ask to check hardware stats (CPU, RAM, GPU).",
            "file_ops": "Ask to read or write 'data/logs/test_log.txt' or 'data/notes.txt'.",
            "report_gen": "Ask to generate a PDF report titled 'monthly_report' in 'data/outputs/'.",
            "knowledge_search": "Ask a factual question about Internet history or Python 3.12.",
            "logic_reasoning": "Ask a logic puzzle that requires NO tools."
        }

        seed = random.choice([
            "project alpha",
            "debug logs",
            "monthly expenses",
            "physics homework",
            "server migration"
        ])

        prompt = (
            f"Act as {persona}. Write a single-sentence prompt asking an AI agent to: "
            f"{base[skill]} Context: {seed}. Output ONLY the prompt text."
        )

        return self.manager.generate(
            prompt,
            "You are a creative data generator. Output raw text only.",
            [],
            role="generator"
        ).strip().strip('"')


class LLMJudge:
    def __init__(self, manager):
        self.manager = manager

    def _extract_json(self, text):
        try:
            start = text.find("{")
            end = text.rfind("}")
            return json.loads(text[start:end + 1])
        except Exception:
            return None

    def evaluate_trace(self, user_prompt, intent, trace):
        if not trace:
            return False, "No agent output."

        used_tool = any("tool" in s for s in trace)
        answered = any("content" in s for s in trace)

        # HARD REQUIREMENTS
        if intent in ("system_check", "file_ops", "report_gen") and not used_tool:
            return False, "Required tool was not used."

        if used_tool and not answered:
            return False, "Tool used but no final answer provided."

        judge_prompt = (
            f"USER PROMPT: {user_prompt}\n"
            f"INTENT: {intent}\n"
            f"TRACE: {trace}\n"
            f"Decide if the agent correctly fulfilled the request.\n"
            f"Output JSON with keys pass and reason."
        )

        raw = self.manager.generate(
            judge_prompt,
            "You are an impartial AI judge. Output JSON only.",
            [],
            role="judge"
        )

        verdict = self._extract_json(raw)
        if verdict is None:
            return False, "Judge parse error."

        return verdict.get("pass", False), verdict.get("reason", "")


class AgentGym:
    def __init__(self):
        print(f"{Fore.CYAN}Initializing Semantic Training Gym...{Style.RESET_ALL}")
        self.manager = ModelManager()
        self.agent = AquaaXAgent(model_manager=self.manager)
        self.data_engine = SyntheticDataEngine(self.manager)
        self.judge = LLMJudge(self.manager)

        self.log_path = "data/training/semantic_training_log.json"
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        if not os.path.exists(self.log_path):
            with open(self.log_path, "w") as f:
                json.dump([], f)

        self.skills = [
            "system_check",
            "file_ops",
            "report_gen",
            "knowledge_search",
            "logic_reasoning"
        ]

    def calculate_reward(self, passed, trace, intent):
        reward = 1 if passed else -1

        used_tool = any("tool" in s for s in trace)
        answered = any("content" in s for s in trace)

        if intent in ("system_check", "file_ops", "report_gen"):
            if not used_tool:
                reward -= 2
            if used_tool and not answered:
                reward -= 2

        for step in trace:
            if "content" in step and "not appropriate" in step["content"].lower():
                reward -= 2

        return reward

    def run_episode(self, skill, idx, total):
        prompt = self.data_engine.generate_scenario(skill)
        print(f"\n{Fore.BLUE}[{idx}/{total}] {skill}:{Style.RESET_ALL} {prompt}")

        self.agent.memory.clear()
        trace = []

        for step in self.agent.handle_query_iterative(prompt, intent=skill):
            if step.get("type") == "step_update" and "tool_decision" in step:
                trace.append({"tool": step["tool_decision"]})
            elif step.get("type") == "answer":
                trace.append({"content": step["content"]})

        passed, reason = self.judge.evaluate_trace(prompt, skill, trace)
        reward = self.calculate_reward(passed, trace, skill)

        return passed, prompt, trace, reason, reward

    def train(self, episodes=50):
        print(f"{Fore.YELLOW}Starting {episodes} episodes...{Style.RESET_ALL}")
        score = 0

        for i in range(1, episodes + 1):
            skill = random.choice(self.skills)
            passed, prompt, trace, reason, reward = self.run_episode(skill, i, episodes)

            if passed:
                score += 1
                print(f"{Fore.GREEN}PASS{Style.RESET_ALL} R:{reward} | {reason}")
            else:
                print(f"{Fore.RED}FAIL{Style.RESET_ALL} R:{reward} | {reason}")

            self.log_episode(skill, prompt, trace, reason, reward, passed)
            time.sleep(0.5)

        print(f"\nAccuracy: {score}/{episodes} = {score / episodes * 100:.1f}%")

    def log_episode(self, skill, prompt, trace, reason, reward, passed):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "skill_intent": skill,
            "user_prompt": prompt,
            "passed": passed,
            "judge_verdict": reason,
            "reward_signal": reward,
            "agent_trace": trace
        }

        with open(self.log_path, "r") as f:
            data = json.load(f)

        data.append(entry)

        with open(self.log_path, "w") as f:
            json.dump(data, f, indent=2)


if __name__ == "__main__":
    gym = AgentGym()
    gym.train(episodes=10)
