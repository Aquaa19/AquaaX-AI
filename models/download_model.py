# models/download_model.py
import os
import requests
from .config import WEIGHTS_DIR, DEFAULT_MODEL_NAME

def download_model():
    # Updated to Llama-3.1-8B-Instruct-GGUF from Bartowski
    url = "https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF/resolve/main/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf"
    target_path = os.path.join(WEIGHTS_DIR, DEFAULT_MODEL_NAME)

    if os.path.exists(target_path):
        print(f"Model already exists at {target_path}")
        return

    print(f"Downloading {DEFAULT_MODEL_NAME} to {WEIGHTS_DIR}...")
    print("This is a larger model (approx 4.9GB). This may take several minutes...")

    response = requests.get(url, stream=True)
    response.raise_for_status()

    with open(target_path, "wb") as f:
        # Added basic progress indicator logic for larger file
        downloaded = 0
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if downloaded % (1024 * 1024 * 50) == 0: # Print every 50MB
                    print(f"Progress: {downloaded // (1024 * 1024)}MB...", end="\r")
    
    print("\nDownload complete!")

if __name__ == "__main__":
    download_model()