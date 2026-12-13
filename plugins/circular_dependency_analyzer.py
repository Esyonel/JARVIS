import ast
import os
from pathlib import Path

PLUGIN = {
    "name": "circular_dependency_analyzer",
    "description": "Statically analyzes Python modules for circular dependencies and suggests import ordering optimizations.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "directory": {
                "type": "string",
                "description": "Target directory to scan for Python files."
            }
        },
        "required": []
    }
}

class DependencyVisitor(ast.NodeVisitor):
    def __init__(self, module_name):
        self.module_name = module_name
        self.imports = set()

    def visit_Import(self, node):
        for alias in node.names:
            self.imports.add(alias.name.split('.')[0])
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        if node.module:
            base = node.module.split('.')[0]
            self.imports.add(base)
        self.generic_visit(node)

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        target_dir = parameters.get("directory", ".")
        root_path = Path(target_dir)
        if not root_path.exists():
            return f"Directory not found: {target_dir}"

        modules = {}
        py_files = list(root_path.glob("**/*.py"))
        
        for file_path in py_files:
            if "site-packages" in str(file_path) or "pyenv" in str(file_path):
                continue
            try:
                rel_path = file_path.relative_to(root_path)
                mod_name = str(rel_path.with_suffix("")).replace(os.sep, ".")
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    tree = ast.parse(f.read(), filename=str(file_path))
                visitor = DependencyVisitor(mod_name)
                visitor.visit(tree)
                modules[mod_name] = visitor.imports
            except Exception:
                continue

        cycles = []
        mod_list = list(modules.keys())
        for i, mod_a in enumerate(mod_list):
            for mod_b in mod_list[i+1:]:
                imports_a = modules.get(mod_a, set())
                imports_b = modules.get(mod_b, set())
                
                # Check basic mutual dependency or cycle
                match_a = any(mod_b.startswith(imp) or imp == mod_b for imp in imports_a)
                match_b = any(mod_a.startswith(imp) or imp == mod_a for imp in imports_b)
                
                if match_a and match_b:
                    cycles.append((mod_a, mod_b))

        if not cycles:
            return f"Scanned {len(modules)} Python modules. No circular dependencies detected."

        result_msg = f"Detected {len(cycles)} circular dependency pairs. Consider moving shared types to a common module or using local imports."
        return result_msg
    except Exception as e:
        return f"Failed to analyze dependencies due to an error: {str(e)}"
