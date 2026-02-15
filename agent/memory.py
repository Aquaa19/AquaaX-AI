# agent/memory.py

class ChatMemory:
    def __init__(self, max_messages=10):
        """
        Initializes a structured sliding window memory.
        Optimized for the llama-cpp-python Chat Completion API.
        """
        self.messages = []
        self.max_messages = max_messages

    def add_message(self, role, content):
        """
        Adds a message to the internal list with strict pruning.
        """
        # Ensure we don't store empty logic residue
        if not content or content.strip() == "":
            return

        self.messages.append({"role": role, "content": content})
        
        # Pruning: Keep the last (max_messages * 2) messages
        if len(self.messages) > (self.max_messages * 2):
            self.messages = self.messages[-(self.max_messages * 2):]

    def get_history_list(self):
        """
        Returns the history for the LLM. 
        """
        return self.messages

    def clear(self):
        """
        Wipes the memory for a fresh session.
        Explicitly re-initializes the list to break object references.
        """
        self.messages = []
        print("AquaaX Memory: Session context purged.")

    def __len__(self):
        return len(self.messages)