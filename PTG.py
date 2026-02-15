import os

def generate_tree(startpath, exclude_dirs=None):
    if exclude_dirs is None:
        exclude_dirs = {'.git', 'venv', '__pycache__', '.pytest_cache', '.idea', '.vscode'}
    
    tree_str = f"Project Structure for: {os.path.abspath(startpath)}\n"
    tree_str += "=" * 50 + "\n"

    for root, dirs, files in os.walk(startpath):
        # Filter out excluded directories
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        
        level = root.replace(startpath, '').count(os.sep)
        indent = ' ' * 4 * level
        tree_str += f"{indent}{os.path.basename(root)}/\n"
        
        sub_indent = ' ' * 4 * (level + 1)
        for f in files:
            tree_str += f"{sub_indent}{f}\n"
            
    return tree_str

if __name__ == "__main__":
    # Get current directory or specify your project path
    project_path = os.getcwd() 
    structure = generate_tree(project_path)
    
    # Save to file
    with open("project_structure.txt", "w", encoding="utf-8") as f:
        f.write(structure)
        
    print("Project structure saved to project_structure.txt")
    print("\nPreview:")
    print(structure)