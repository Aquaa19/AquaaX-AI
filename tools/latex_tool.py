# tools/latex_tool.py
import os
import subprocess
from tools.base import BaseTool

class LaTeXTool(BaseTool):
    @property
    def name(self):
        return "latex_tool"

    @property
    def description(self):
        return (
            "Creates professional LaTeX documents and renders them to PDF. "
            "Use this whenever a 'report' or 'document' is requested. "
            "Action: 'render'. Params: 'content' (LaTeX source), 'filename' (name without .pdf)."
        )

    @property
    def parameters(self):
        """Defines the input schema for the Agent Brain."""
        return {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["render"]},
                "content": {
                    "type": "string", 
                    "description": "Full LaTeX code including document class and document environment."
                },
                "filename": {
                    "type": "string", 
                    "description": "The output filename without extensions."
                }
            },
            "required": ["action", "content", "filename"]
        }

    def run(self, action, content, filename):
        """Executes the LaTeX rendering logic and returns a clear observation for the AI."""
        if action == "render":
            # --- FIXED: Use absolute path relative to project root ---
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            output_dir = os.path.join(base_dir, "data", "outputs")
            os.makedirs(output_dir, exist_ok=True)
            
            # --- AUTO-FIX: Inject required packages if missing ---
            if "\\documentclass" in content and "\\usepackage{amsmath}" not in content:
                content = content.replace("\\documentclass{article}", "\\documentclass{article}\n\\usepackage{amsmath}\n\\usepackage{geometry}")

            # Clean filename and setup paths
            safe_filename = "".join([c for c in filename if c.isalnum() or c in (' ', '_')]).strip()
            if not safe_filename: safe_filename = "aquaa_report"
            tex_file = os.path.join(output_dir, f"{safe_filename}.tex")
            
            try:
                # 1. Write the .tex source file
                with open(tex_file, "w", encoding="utf-8") as f:
                    f.write(content)
                
                # 2. Check for the local pdflatex engine
                try:
                    # -interaction=nonstopmode ensures the process doesn't hang on syntax errors
                    result = subprocess.run(
                        ["pdflatex", "-interaction=nonstopmode", f"-output-directory={output_dir}", tex_file],
                        capture_output=True, 
                        text=True, 
                        timeout=30
                    )
                    
                    if result.returncode == 0:
                        return f"SUCCESS: PDF rendered at data/outputs/{safe_filename}.pdf."
                    else:
                        # Provide snippet to help the agent debug
                        error_msg = result.stdout[-300:] if result.stdout else "Unknown compilation error."
                        return f"LATEX ERROR: Compilation failed. Log snippet: {error_msg}"
                        
                except FileNotFoundError:
                    return f"SYSTEM ERROR: 'pdflatex' not found. Source saved to {tex_file}."
            
            except Exception as e:
                return f"FILESYSTEM ERROR: {str(e)}"
        
        return "ERROR: Unsupported action."