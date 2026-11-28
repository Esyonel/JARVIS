import ast
import os

PLUGIN = {
    "name": "ast_vectorizer",
    "description": "Analyses Python code for loops and intensive compute blocks using AST and suggests vectorization optimizations.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Path to the Python file to analyze for vectorization opportunities."
            }
        },
        "required": ["file_path"]
    }
}

class LoopAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.loops_found = 0
        self.suggestions = []

    def visit_For(self, node):
        self.loops_found += 1
        target = ast.unparse(node.target) if hasattr(ast, 'unparse') else 'item'
        self.suggestions.append(f"Line {node.lineno}: Standard 'for' loop detected on variable '{target}'. Consider replacing with NumPy vectorization or list comprehension if performing numerical operations.")
        self.generic_visit(node)

    def visit_While(self, node):
        self.loops_found += 1
        self.suggestions.append(f"Line {node.lineno}: 'while' loop detected. Intensive numeric compute inside while loops can often be optimized using matrix operations or vectorized array libraries.")
        self.generic_visit(node)

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        file_path = parameters.get("file_path", "")
        if not file_path or not os.path.exists(file_path):
            return f"Error: File path '{file_path}' does not exist or was not provided."

        with open(file_path, "r", encoding="utf-8") as f:
            code_content = f.read()

        tree = ast.parse(code_content, filename=file_path)
        analyzer = LoopAnalyzer()
        analyzer.visit(tree)

        if analyzer.loops_found == 0:
            return "AST analysis complete. No loops or intensive compute bottlenecks found in the target file."

        suggestion_summary = "; ".join(analyzer.suggestions[:3])
        return f"AST analysis complete. Found {analyzer.loops_found} loop structures. Suggestions: {suggestion_summary}"
    except Exception as e:
        return f"An error occurred during AST vectorization analysis: {str(e)}"
