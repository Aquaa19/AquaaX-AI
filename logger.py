#logger.py

import os
from datetime import datetime

# Configuration
LOG_BASE_DIR = "logging"
RESPONSE_DIR = os.path.join(LOG_BASE_DIR, "AI Response")
ERROR_DIR = os.path.join(LOG_BASE_DIR, "Error Logging")

def _ensure_directories():
    """Creates logging directories if they do not exist."""
    os.makedirs(RESPONSE_DIR, exist_ok=True)
    os.makedirs(ERROR_DIR, exist_ok=True)

def _get_timestamp():
    """Returns current time formatted for filenames."""
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")

def log_ai_response(content: str):
    """Logs AI thoughts and responses to a timestamped file."""
    _ensure_directories()
    filename = f"response_{_get_timestamp()}.txt"
    filepath = os.path.join(RESPONSE_DIR, filename)
    
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return True
    except Exception as e:
        print(f"Failed to write response log: {e}")
        return False

def log_error(error_message: str, context: str = ""):
    """Logs errors to a timestamped file."""
    _ensure_directories()
    filename = f"error_{_get_timestamp()}.txt"
    filepath = os.path.join(ERROR_DIR, filename)
    
    full_content = f"Time: {datetime.now()}\nContext: {context}\nError: {error_message}"
    
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(full_content)
        return True
    except Exception as e:
        print(f"Failed to write error log: {e}")
        return False