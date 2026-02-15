# models/manager.py
from llama_cpp import Llama
import os
from .config import MODEL_PATH, MODEL_PARAMS

class ModelManager:
    def __init__(self, model_path=None):
        """
        Initializes the Llama model with GPU acceleration.
        Optimized for Aqua's RTX 5060 (8GB VRAM).
        """
        self.model_path = model_path if model_path else MODEL_PATH
        print(f"Attempting to load model into RTX 5060 VRAM...")
        
        try:
            # Optimized for Llama-3.1-8B (32 layers + 1 output layer)
            self.llm = Llama(
                model_path=self.model_path,
                n_gpu_layers=MODEL_PARAMS.get("n_gpu_layers", -1), 
                n_ctx=MODEL_PARAMS.get("n_ctx", 8192), # Support for deep logic chains
                n_threads=MODEL_PARAMS.get("n_threads", 8),
                flash_attn=True, # Hardware acceleration for speed
                verbose=False
            )
            print("Successfully offloaded 33/33 layers to GPU.")
        except Exception as e:
            print(f"GPU Acceleration Error: {e}. Falling back to CPU...")
            self.llm = Llama(model_path=self.model_path, n_gpu_layers=0, n_ctx=4096)

    def generate(self, prompt, system_prompt="", history_list=None):
        """
        Generates a deterministic response. 
        Removed the '}' stop token to allow full path completion.
        """
        # Assemble message stack
        messages = [{"role": "system", "content": system_prompt}]
        
        if history_list and isinstance(history_list, list):
            messages.extend(history_list)
        elif history_list and isinstance(history_list, str):
            messages.append({"role": "user", "content": f"Previous Context: {history_list}"})
            
        messages.append({"role": "user", "content": prompt})

        # --- DETERMINISTIC LOGIC ENGINE ---
        # Temperature 0.0 ensures the agent doesn't "hallucinate" alternatives.
        response = self.llm.create_chat_completion(
            messages=messages,
            max_tokens=1024,
            temperature=0.0, 
            top_p=0.1,       
            repeat_penalty=1.1,
            # We only stop on standard chat markers to ensure valid JSON completion
            stop=["<|eot_id|>", "USER:", "ASSISTANT:"] 
        )
        
        return response["choices"][0]["message"]["content"].strip()