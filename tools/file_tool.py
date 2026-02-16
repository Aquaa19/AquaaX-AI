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
            "Intelligent file system operations: list, read, write, find. "
            "Implements in-situ and ex-situ (recursive) searching. "
            "If a file isn't in the current path, the tool will automatically attempt to locate it elsewhere. "
            "Returns raw data for AI processing."
        )

    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list", "read", "write", "find"]},
                "path": {"type": "string", "description": "Starting directory. Defaults to current location."},
                "filename": {"type": "string", "description": "Target file name for read/write/find."},
                "content": {"type": "string", "description": "Required for 'write' action."}
            },
            "required": ["action"]
        }

    def run(self, action, path=".", filename=None, content=None):
        """Execute file operations with autonomous path-finding and security guards."""
        # Normalize project root (assuming this file is in project_root/tools/)
        proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        if action not in ["list", "read", "write", "find"]:
            return f"ERROR: Unsupported action '{action}'."

        # Action: Write (Strictly to data/outputs)
        if action == "write":
            if not filename: return "ERROR: Filename required for writing."
            out_dir = os.path.join(proj_root, "data", "outputs")
            os.makedirs(out_dir, exist_ok=True)
            
            try:
                f_path = os.path.normpath(os.path.join(out_dir, filename))
                with open(f_path, "w", encoding="utf-8") as f:
                    f.write(content if content else "")
                return f"SUCCESS: File saved ex-situ at `data/outputs/{filename}`."
            except Exception as e:
                return f"ERROR: {str(e)}"

        # Action: Find (In-situ then Ex-situ recursive search)
        if action == "find":
            if not filename: return "ERROR: Filename required for finding."
            
            # Start search in-situ (current target path)
            search_start = os.path.normpath(os.path.join(proj_root, path))
            matches = []
            
            # 1. In-situ check
            if os.path.exists(search_start) and os.path.isdir(search_start):
                for item in os.listdir(search_start):
                    if filename.lower() in item.lower():
                        matches.append(os.path.join(search_start, item))
            
            # 2. Ex-situ check (Global project search) if nothing found
            if not matches:
                for root, _, files in os.walk(proj_root):
                    # Skip noise/heavy folders
                    if any(x in root for x in [".git", "venv", "__pycache__"]):
                        continue
                    for f in files:
                        if filename.lower() in f.lower():
                            matches.append(os.path.join(root, f))

            if not matches:
                return f"OBSERVATION: '{filename}' not found in-situ or ex-situ."
            
            rel_paths = [os.path.relpath(m, proj_root) for m in matches]
            return f"SUCCESS: Found matches for '{filename}':\n" + ", ".join([f"`{p}`" for p in rel_paths])

        # Action: List/Read with intelligent fallbacks
        else:
            # Map common shortcuts
            if path in ["outputs", "./outputs"]: path = os.path.join("data", "outputs")
            
            if os.path.isabs(path):
                t_path = os.path.normpath(path)
            else:
                t_path = os.path.normpath(os.path.join(proj_root, path))

            # Security Guard
            u_home = os.path.expanduser("~").lower().rstrip(os.sep)
            p_root_low = proj_root.lower().rstrip(os.sep)
            t_path_low = t_path.lower().rstrip(os.sep)
            
            if not (t_path_low.startswith(u_home) or t_path_low.startswith(p_root_low)):
                return (
                    f"ERROR: Access denied to '{t_path}'. Restricted to project scope. "
                    f"Project Root: {proj_root}"
                )

            try:
                if action == "list":
                    if not os.path.exists(t_path): return "ERROR: Path not found."
                    if not os.path.isdir(t_path): return "ERROR: Not a directory."
                    
                    items = os.listdir(t_path)
                    dirs = [f"[{d}]" for d in items if os.path.isdir(os.path.join(t_path, d))]
                    files = [f"`{f}`" for f in items if os.path.isfile(os.path.join(t_path, f))]
                    
                    res = []
                    if dirs: res.append(f"Dirs: {', '.join(dirs)}")
                    if files: res.append(f"Files: {', '.join(files)}")
                    return f"Contents of '{t_path}':\n" + "\n".join(res) if res else "Empty."

                elif action == "read":
                    if not filename: return "ERROR: Filename required for reading."
                    f_read = os.path.normpath(os.path.join(t_path, filename))
                    
                    # Human-like Intelligence: If not found at specific path, attempt global discovery
                    if not os.path.exists(f_read):
                        for root, _, files in os.walk(proj_root):
                            if any(x in root for x in [".git", "venv"]): continue
                            if filename in files:
                                f_read = os.path.join(root, filename)
                                break
                    
                    if not os.path.exists(f_read): return "ERROR: File not found."
                    
                    with open(f_read, 'r', encoding='utf-8') as f:
                        # Return header with relative path to help the AI acknowledge the location
                        content_body = f.read(5000) # Increased buffer for better intelligence context
                        return f"READING CONTENT FROM `{os.path.relpath(f_read, proj_root)}`:\n\n{content_body}"

            except Exception as e:
                return f"ERROR: {str(e)}"