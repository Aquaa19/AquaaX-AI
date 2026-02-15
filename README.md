# AquaaX

**AquaaX** is a fully local, private, agentic AI assistant designed to run offline. It serves as a personal intelligence layer for your local machine, capable of managing knowledge, automating system tasks, and assisting in development without leaking data to external APIs.

## Core Features
- **Local Intelligence**: Runs fully offline using locally hosted LLMs via `llama.cpp` (GGUF) or `Ollama`.
- **Agentic Behavior**: Capable of step-wise task planning and tool execution.
- **Privacy First**: No external API dependencies; all logs and data stay local.
- **RAG (Retrieval-Augmented Generation)**: Index local PDFs, codebases, and notes into persistent vector memory (ChromaDB/FAISS).
- **System Automation**: File management, script execution, and data analysis.

## Initial Setup
1. Create a virtual environment: `python -m venv venv`
2. Activate it: 
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`

## Directory Overview
- `agent/`: Core reasoning and planning logic.
- `memory/`: Vector storage and semantic search indexing.
- `tools/`: Modular toolsets for system and web interaction.
- `models/`: Configuration and drivers for local model runners.
- `data/`: Local storage for documents and activity logs.
- `ui/`: Interface components (CLI/Web).