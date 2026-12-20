import os
import ast
import glob

PLUGIN = {
    "name": "code_metrics_auditor",
    "description": "Analyzes cyclomatic complexity, loop depths, and argument counts for all active Python files and suggests refactoring improvements.",
    "parameters": {
        "type": "OBJECT",
        "properties": {},
        "required": []
    }
}

class CodeMetricsVisitor(ast.NodeVisitor):
    def __init__(self):
        self.functions = []
        self.classes = []

    def visit_FunctionDef(self, node):
        self._analyze_callable(node, is_method=False)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node):
        self._analyze_callable(node, is_method=False)
        self.generic_visit(node)

    def visit_ClassDef(self, node):
        self.classes.append(node.name)
        for body_item in node.body:
            if isinstance(body_item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self._analyze_callable(body_item, is_method=True, class_name=node.name)
        self.generic_visit(node)

    def _analyze_callable(self, node, is_method, class_name=None):
        name = f"{class_name}.{node.name}" if is_method and class_name else node.name
        
        # Count arguments
        args = node.args
        arg_count = len(args.args) + len(args.kwonlyargs)
        if args.vararg:
            arg_count += 1
        if args.kwarg:
            arg_count += 1

        # Calculate cyclomatic complexity & max loop depth
        complexity = 1
        max_depth = 0

        class DepthVisitor(ast.NodeVisitor):
            def __init__(self):
                self.current_depth = 0
                self.max_depth = 0

            def visit_loop_or_branch(self, n):
                self.current_depth += 1
                if self.current_depth > self.max_depth:
                    self.max_depth = self.current_depth
                self.generic_visit(n)
                self.current_depth -= 1

            def visit_If(self, n): self.visit_loop_or_branch(n)
            def visit_For(self, n): self.visit_loop_or_branch(n)
            def visit_AsyncFor(self, n): self.visit_loop_or_branch(n)
            def visit_While(self, n): self.visit_loop_or_branch(n)
            def visit_Try(self, n): self.visit_loop_or_branch(n)
            def visit_With(self, n): self.visit_loop_or_branch(n)
            def visit_AsyncWith(self, n): self.visit_loop_or_branch(n)

        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.With, ast.AsyncWith, ast.Assert, ast.comprehension)):
                complexity += 1

        depth_visitor = DepthVisitor()
        depth_visitor.visit(node)
        max_depth = depth_visitor.max_depth

        self.functions.append({
            "name": name,
            "args": arg_count,
            "complexity": complexity,
            "depth": max_depth,
            "lineno": node.lineno
        })

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        py_files = [f for f in glob.glob("**/*.py", recursive=True) if "mcp_tools" not in f and "venv" not in f]
        total_files = len(py_files)
        total_funcs = 0
        high_complexity_count = 0
        suggestions = []

        for filepath in py_files:
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    tree = ast.parse(f.read(), filename=filepath)
                visitor = CodeMetricsVisitor()
                visitor.visit(tree)
                
                for func in visitor.functions:
                    total_funcs += 1
                    if func["complexity"] > 10 or func["depth"] > 3 or func["args"] > 6:
                        high_complexity_count += 1
                        reasons = []
                        if func["complexity"] > 10:
                            reasons.append(f"high complexity ({func['complexity']})")
                        if func["depth"] > 3:
                            reasons.append(f"deep nesting ({func['depth']})")
                        if func["args"] > 6:
                            reasons.append(f"many arguments ({func['args']})")
                        
                        suggestions.append(f"{filepath} -> {func['name']} (line {func['lineno']}): {", ".join(reasons)}")
            except Exception:
                continue

        summary = f"Analyzed {total_files} python files and {total_funcs} functions. Found {high_complexity_count} items requiring refactoring."
        if suggestions:
            top_suggestions = "; ".join(suggestions[:3])
            return f"{summary} Top suggestions: {top_suggestions}"
        return f"{summary} All code metrics are within healthy thresholds."
    except Exception as e:
        return f"Error running code metrics auditor: {str(e)}"
