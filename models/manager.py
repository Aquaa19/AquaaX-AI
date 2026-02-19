# models/manager.py
from llama_cpp import Llama
import os
import sys
from .config import MODEL_PATH, MODEL_PARAMS

class ModelManager:
    def __init__(self, model_path=None):
        """Initialize Llama model with GPU acceleration optimized for structural tasks."""
        self.model_path = model_path if model_path else MODEL_PATH
        print("Loading model to RTX 5060 VRAM...")

        try:
            self.llm = Llama(
                model_path=self.model_path,
                n_gpu_layers=MODEL_PARAMS.get("n_gpu_layers", -1),
                n_ctx=MODEL_PARAMS.get("n_ctx", 8192),
                n_threads=MODEL_PARAMS.get("n_threads", 8),
                flash_attn=False,
                verbose=True
            )
            print("VRAM mapping successful. GPU inference active.")
        except Exception as e:
            print(f"GPU initialization failed: {e}. Falling back to CPU...")
            self.llm = Llama(
                model_path=self.model_path,
                n_gpu_layers=0,
                n_ctx=4096,
                verbose=True
            )

    def generate(self, prompt, system_prompt="", history_list=None, role="agent"):
        """
        Role-based generation contract.

        Roles:
        - agent: deterministic, structured JSON or plain text
        - judge: deterministic, MUST emit complete JSON
        - generator: creative, high-entropy
        """

        messages = [{"role": "system", "content": system_prompt}]

        if history_list and isinstance(history_list, list):
            messages.extend(history_list)
        elif isinstance(history_list, str):
            messages.append({"role": "user", "content": f"Context: {history_list}"})

        messages.append({"role": "user", "content": prompt})

        # Defaults (agent-safe)
        temperature = 0.0
        top_p = 1.0
        repeat_penalty = 1.0

        # ❗ CRITICAL FIX: NEVER stop on "}" for judge or agent
        stop_tokens = ["<|eot_id|>", "USER:", "ASSISTANT:", "###"]

        if role == "generator":
            temperature = 0.7
            top_p = 0.9
            repeat_penalty = 1.1

        elif role == "judge":
            temperature = 0.0
            top_p = 1.0
            repeat_penalty = 1.0
            # DO NOT include "}" here — this was the bug

        elif role == "agent":
            temperature = 0.0
            top_p = 1.0
            repeat_penalty = 1.0

        response = self.llm.create_chat_completion(
            messages=messages,
            max_tokens=1024,
            temperature=temperature,
            top_p=top_p,
            repeat_penalty=repeat_penalty,
            stop=stop_tokens
        )

        output = response["choices"][0]["message"]["content"].strip()

        # ✅ Safe post-processing: trim trailing junk WITHOUT truncating valid JSON
        if role in ("agent", "judge"):
            last_brace = output.rfind("}")
            if last_brace != -1:
                output = output[:last_brace + 1]

        return output
