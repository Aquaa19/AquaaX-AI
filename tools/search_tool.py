# tools/search_tool.py
from tools.base import BaseTool
from memory.vector_store import VectorStore

class SearchTool(BaseTool):
    def __init__(self):
        # Initializing the local vector database
        self.vector_store = VectorStore()

    @property
    def name(self):
        return "search_tool"

    @property
    def description(self):
        return (
            "Searches the local knowledge base for info about the user, "
            "hardware specs, project history (like AquaaX or Artemon), "
            "and personal preferences (like the VIBE library). "
            "Action: 'query'. Params: 'query' (the search string)."
        )

    @property
    def parameters(self):
        """Defines the search schema for the Agent Brain."""
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string", 
                    "description": "The natural language query to search in vector memory."
                }
            },
            "required": ["query"]
        }

    def run(self, query):
        """
        Queries the vector store for relevant context.
        Returns a formatted string for the Agent's TASK LOG.
        """
        try:
            # Perform similarity search
            results = self.vector_store.query(query)
            
            if not results:
                return f"OBSERVATION: No specific records found for '{query}' in local memory."
            
            # Format results into a single context block
            context = "\n---\n".join(results)
            return f"SUCCESS: Retrieved Knowledge for '{query}':\n{context}"
            
        except Exception as e:
            return f"SYSTEM ERROR in SearchTool: {str(e)}"