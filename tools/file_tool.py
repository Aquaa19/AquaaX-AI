# tools/file_tool.py
import os
from tools.base import BaseTool

class FileTool(BaseTool):
    @property
    def name(self):
        return "file_tool"

    @property
    def description(self):
        return (
            "Essential for file system operations. "
            "Actions: 'list', 'read', 'write'. Supports relative and absolute paths. "
            "Returns RAW data only; UI handles formatting."
        )

    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list", "read", "write"]},
                "path": {"type": "string", "description": "Dir path (absolute or relative)."},
                "filename": {"type": "string", "description": "Required for read/write."},
                "content": {"type": "string", "description": "Required for write."}
            },
            "required": ["action"]
        }

    def run(self, action, path=".", filename=None, content=None):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        if action not in ["list", "read", "write"]:
            return f"ERROR: Unsupported action '{action}'."

        # --- WRITE ACTION ---
        if action == "write":
            if not filename: return "ERROR: Filename required."
            target_dir = os.path.join(base_dir, "data", "outputs")
            os.makedirs(target_dir, exist_ok=True)
            
            try:
                file_path = os.path.join(target_dir, filename)
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(content if content else "")
                return f"SUCCESS: File saved to `data/outputs/{filename}`."
            except Exception as e:
                return f"ERROR: {str(e)}"

        # --- LIST & READ ACTIONS ---
        else:
            # Auto-correction for common relative paths
            if path in ["outputs", "./outputs"]:
                path = os.path.join("data", "outputs")

            if os.path.isabs(path):
                target_path = os.path.normpath(path)
            else:
                target_path = os.path.normpath(os.path.join(base_dir, path))

            # Robust Security Guard
            user_home = os.path.expanduser("~").lower().rstrip(os.sep)
            base_dir_lower = base_dir.lower().rstrip(os.sep)
            target_path_lower = target_path.lower().rstrip(os.sep)
            
            allowed = (target_path_lower.startswith(user_home) or 
                       target_path_lower.startswith(base_dir_lower))
            
            if not allowed:
                return f"ERROR: Access denied to '{target_path}'."

            try:
                if action == "list":
                    if not os.path.exists(target_path): return f"ERROR: Path not found."
                    if not os.path.isdir(target_path): return f"ERROR: Not a directory."
                    
                    items = os.listdir(target_path)
                    
                    # RAW format: [dir] and `file` - NO emojis here to avoid AI confusion
                    dirs = [f"[{d}]" for d in items if os.path.isdir(os.path.join(target_path, d))]
                    files = [f"`{f}`" for f in items if os.path.isfile(os.path.join(target_path, f))]
                    
                    result = []
                    if dirs: result.append(f"Directories: {', '.join(dirs)}")
                    if files: result.append(f"Files: {', '.join(files)}")
                    
                    return f"Contents of '{target_path}':\n" + "\n".join(result) if result else "Empty."

                elif action == "read":
                    if not filename: return "ERROR: Filename required."
                    file_to_read = os.path.join(target_path, filename)
                    if not os.path.exists(file_to_read): return f"ERROR: File not found."
                    
                    with open(file_to_read, 'r', encoding='utf-8') as f:
                        return f.read(2000)

            except Exception as e:
                return f"ERROR: {str(e)}"