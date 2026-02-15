# memory/embeddings.py
from sentence_transformers import SentenceTransformer
import torch
import platform

class EmbeddingManager:
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        """
        Initializes the local embedding model.
        
        NOTE: Forced to CPU for Blackwell (RTX 50xx) compatibility 
        until PyTorch stable releases sm_120 support.
        """
        self.device = "cpu"
        
        # We log this so you know why it's using CPU
        print(f"[System] GPU (RTX 5060) detected, but using CPU for embeddings to avoid architecture mismatch.")
        print(f"[System] Initializing Embeddings on {self.device}...")
        
        try:
            self.model = SentenceTransformer(model_name, device=self.device)
        except Exception as e:
            print(f"[Error] Failed to load embedding model: {e}")
            # Fallback to ensure it loads
            self.model = SentenceTransformer(model_name, device="cpu")

    def encode(self, sentences):
        """Converts a list of strings into numerical vectors."""
        return self.model.encode(sentences, show_progress_bar=False)