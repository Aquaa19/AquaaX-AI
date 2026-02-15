# models/config.py
import os

# Base directory for models
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
WEIGHTS_DIR = os.path.join(MODEL_DIR, "weights")

# Ensure weights directory exists
os.makedirs(WEIGHTS_DIR, exist_ok=True)

# Default Model Configuration
DEFAULT_MODEL_NAME = "Llama-3.1-8B-Instruct-Q4_K_M.gguf"
MODEL_PATH = os.path.join(WEIGHTS_DIR, DEFAULT_MODEL_NAME)

# Inference Parameters optimized for RTX 5060 (Blackwell 8GB VRAM)
# Now that CUDA is compiled, these settings will trigger GPU acceleration
MODEL_PARAMS = {
    "n_ctx": 4096,         # Context window (approx 3000 words)
    "n_threads": 8,        # i7-13th Gen performance cores
    "n_gpu_layers": -1,    # Offload all layers to RTX 5060 VRAM
    "verbose": True,       # Temporarily True to verify GPU offloading in terminal
    "flash_attn": True     # Hardware-level acceleration for Blackwell
}

GEN_PARAMS = {
    "max_tokens": 1024,
    "temperature": 0.7,
    "top_p": 0.95,
    "repeat_penalty": 1.1
}