# models/manager.py
from llama_cpp import Llama
import os
import sys
from .config import MODEL_PATH, MODEL_PARAMS

class ModelManager:
    def __init__(self, model_path=None):
        """Initialize Llama model with GPU acceleration optimized for structural tasks."""
        self.model_path = model_path if model_path else MODEL_PATH
        print(f"Loading model to RTX 5060 VRAM...")
        
        # Streamlit-safe initialization
        try:
            # Full GPU offloading for Llama-3.1-8B on RTX 5060
            # verbose=True is REQUIRED on Windows + Streamlit to avoid [WinError 1]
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
            print(f"GPU initialization failed: {e}. Falling back to system CPU...")
            try:
                self.llm = Llama(
                    model_path=self.model_path, 
                    n_gpu_layers=0, 
                    n_ctx=4096, 
                    verbose=True
                )
            except Exception as cpu_e:
                raise RuntimeError(f"Critical Model Failure: {cpu_e}")

    def generate(self, prompt, system_prompt="", history_list=None):
        """Generates content with greedy decoding to prevent JSON schema breakage."""
        messages = [{"role": "system", "content": system_prompt}]
        
        if history_list and isinstance(history_list, list):
            messages.extend(history_list)
        elif history_list and isinstance(history_list, str):
            messages.append({"role": "user", "content": f"Context: {history_list}"})
            
        messages.append({"role": "user", "content": prompt})

        # Critical: temperature 0.0 + repeat_penalty 1.0 ensures JSON syntax is preserved
        response = self.llm.create_chat_completion(
            messages=messages,
            max_tokens=1024,
            temperature=0.0, 
            top_p=1.0,       
            repeat_penalty=1.0,
            stop=["<|eot_id|>", "USER:", "ASSISTANT:", "###"] 
        )
        
        return response["choices"][0]["message"]["content"].strip()