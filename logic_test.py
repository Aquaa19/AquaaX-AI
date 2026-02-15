# logic_test.py
from agent.core import AquaaXAgent
import json

def test_recovery_loop():
    agent = AquaaXAgent()
    
    # We will simulate a prompt that usually causes a LaTeX error
    # to see if the agent 'sees' the error and recovers.
    test_prompt = "Create a LaTeX report about Black Holes but intentionally forget the documentclass."
    
    print(f"🚀 Testing Logic Chain for: {test_prompt}\n")
    
    # Run the iterative generator
    step_count = 0
    for update in agent.handle_query_iterative(test_prompt):
        if update["type"] == "step_update":
            step_count += 1
            print(f"--- STEP {update['step_num']} ---")
            print(f"THOUGHT: {update['thought']}")
            print(f"ACTION: {update['system']}")
            # The agent/core.py now injects observations into the next prompt automatically.
            
        elif update["type"] == "answer":
            print(f"\n--- FINAL ANSWER ---")
            print(update["content"])

if __name__ == "__main__":
    test_recovery_loop()