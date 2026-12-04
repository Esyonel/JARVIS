import os
import ast

PLUGIN = {
    "name": "dead_code_detector",
    "description": "Python projelerindeki gereksiz ve kullanılmayan fonksiyon, sınıf ile global değişkenleri statik analizle tespit eder ve temizlik önerileri sunar.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "target_dir": {
                "type": "string",
                "description": "Analiz edilecek Python proje dizininin yolu."
            }
        },
        "required": []
    }
}

class DeadCodeVisitor(ast.NodeVisitor):
    def __init__(self):
        self.defined_functions = set()
        self.defined_classes = set()
        self.defined_globals = set()
        self.used_names = set()

    def visit_FunctionDef(self, node):
        self.defined_functions.add((node.name, node.lineno))
        self.generic_visit(node)

    def visit_ClassDef(self, node):
        self.defined_classes.add((node.name, node.lineno))
        self.generic_visit(node)

    def visit_Assign(self, node):
        for target in node.targets:
            if isinstance(target, ast.Name):
                self.defined_globals.add((target.id, target.lineno))
        self.generic_visit(node)

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load):
            self.used_names.add(node.id)
        self.generic_visit(node)

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        target_dir = parameters.get("target_dir", ".")
        if not os.path.exists(target_dir):
            return f"Belirtilen dizin bulunamadı: {target_dir}"

        all_defined_funcs = []
        all_defined_classes = []
        all_defined_globals = []
        all_used_names = set()

        for root, _, files in os.walk(target_dir):
            if "mcp_tools" in root or "venv" in root or ".git" in root:
                continue
            for file in files:
                if file.endswith(".py"): 
                    filepath = os.path.join(root, file)
                    try:
                        with open(filepath, "r", encoding="utf-8") as f:
                            tree = ast.parse(f.read(), filename=filepath)
                        visitor = DeadCodeVisitor()
                        visitor.visit(tree)
                        for name, line in visitor.defined_functions:
                            all_defined_funcs.append((file, name, line))
                        for name, line in visitor.defined_classes:
                            all_defined_classes.append((file, name, line))
                        for name, line in visitor.defined_globals:
                            all_defined_globals.append((file, name, line))
                        all_used_names.update(visitor.used_names)
                    except Exception:
                        continue

        unused_funcs = [f for f in all_defined_funcs if f[1] not in all_used_names and not f[1].startswith("test_") and f[1] != "run"]
        unused_classes = [c for c in all_defined_classes if c[1] not in all_used_names]

        total_unused = len(unused_funcs) + len(unused_classes)
        if total_unused == 0:
            return "Statik analiz tamamlandı. Kullanılmayan ölü kod tespit edilmedi."

        summary = f"{total_unused} adet potansiyel ölü kod tespit edildi. "
        if unused_funcs:
            summary += f"{len(unused_funcs)} fonksiyon kullanılmıyor. "
        if unused_classes:
            summary += f"{len(unused_classes)} sınıf kullanılmıyor."
        return summary

    except Exception as e:
        return f"Ölü kod analizi sırasında bir hata oluştu: {str(e)}"
