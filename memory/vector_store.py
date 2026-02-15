# memory/vector_store.py
import chromadb
from chromadb.config import Settings
import os
from memory.embeddings import EmbeddingManager

class VectorStore:
    def __init__(self, db_path="memory/chroma_db"):
        abs_db_path = os.path.abspath(db_path)
        os.makedirs(abs_db_path, exist_ok=True)
        
        # Explicit settings for Python 3.12 compatibility
        self.client = chromadb.PersistentClient(
            path=abs_db_path,
            settings=Settings(anonymized_telemetry=False)
        )
        
        self.embedding_manager = EmbeddingManager()
        self.collection = self.client.get_or_create_collection(name="aquaa_knowledge")

    def add_documents(self, texts, metadatas, ids):
        embeddings = self.embedding_manager.encode(texts).tolist()
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )

    def query(self, query_text, n_results=3):
        query_embeddings = self.embedding_manager.encode([query_text]).tolist()
        results = self.collection.query(
            query_embeddings=query_embeddings,
            n_results=n_results
        )
        return results["documents"][0] if results["documents"] else []