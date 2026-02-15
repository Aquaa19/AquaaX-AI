# ingest_data.py
import os
import uuid
from memory.vector_store import VectorStore

def run_ingestion(data_dir="data"):
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"[System] Created {data_dir} directory.")
        return

    store = VectorStore()
    print(f"[System] Indexing documents in {data_dir}...")
    
    files_processed = 0
    for filename in os.listdir(data_dir):
        if filename.endswith((".txt", ".md")):
            file_path = os.path.join(data_dir, filename)
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Paragraph-based chunking
            chunks = [c.strip() for c in content.split("\n\n") if len(c.strip()) > 20]
            if chunks:
                ids = [f"{filename}_{uuid.uuid4().hex[:8]}" for _ in chunks]
                metadatas = [{"source": filename} for _ in chunks]
                store.add_documents(chunks, metadatas, ids)
                print(f"  -> Processed {filename}")
                files_processed += 1

    print("[System] Knowledge Base updated." if files_processed > 0 else "[System] No files found.")

if __name__ == "__main__":
    run_ingestion()