# test_model.py
from models.manager import ModelManager
import sys

def main():
    try:
        manager = ModelManager()
        print("--- AquaaX Model Test (Llama-3.1-8B) ---")
        
        user_input = "Hello! Introduce yourself briefly."
        print(f"User: {user_input}")
        
        # The manager handles the prompt formatting internally
        response = manager.generate(user_input)
        print(f"AquaaX: {response}")
        print("\nTest passed successfully!")
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()