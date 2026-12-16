import os
import ast

PLUGIN = {
    "name": "code_complexity_analyzer",
    "description": "Aktif Python projelerindeki fonksiyon ve siniflarin karmasiklik (cyclomatic complexity) metriklerini statik analizle olcer, refaktor edilmesi gereken riskli modulleri raporlar.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "path": {
                "type": "string",
                "description": "Analiz edilecek python projesinin dizin yolu."
            },
            "threshold": {
                "type": "integer",
                "description": "Karmasiklik esik degeri (varsayilan: 10)."
            }
        },
        "required": []
    }
}

class ComplexityVisitor(ast.NodeVisitor):
    def __init__(self):
        self.complexities = []

    def visit_FunctionDef(self, node):
        complexity = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler, ast.With, ast.Assert,
                                  ast.AsyncFor, ast.AsyncWith, ast.IfExp, ast.comprehension)):
                complexity += 1
        self.complexities.append((node.name, complexity, node.lineno))
        self.generic_visit(node)

    def visit_ClassDef(self, node):
        self.generic_visit(node)

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        target_path = parameters.get("path", ".")
        threshold = int(parameters.get("threshold", 10))

        if not os.path.exists(target_path):
            return f"Belirtilen dizin bulunamadi: {target_path}"

        risky_items = []
        total_files = 0

        for root, dirs, files in os.walk(target_path):
            # Yoksayilacak dizinler
            if any(p in root for p in ["__pycache__", ".git", "venv", "env", "mcp_tools"]):
                continue
            for file in files:
                if file.endswith(".py"):
                    total_files += 1
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, "r", encoding="utf-8") as f:
                            content = f.read()
                        tree = ast.parse(content, filename=file_path)
                        visitor = ComplexityVisitor()
                        visitor.visit(tree)
                        for func_name, comp, lineno in visitor.complexities:
                            if comp >= threshold:
                                risky_items.append(f"{file}:{func_name} (satir {lineno}) - Karmasiklik: {comp}")
                    except Exception:
                        continue

        if not risky_items:
            return f"{total_files} dosya incelendi. Esik degeri {threshold} uzerinde karmasik bilesen bulunamadi, kod tabani temiz."

        report_summary = f"{total_files} dosya tarandi. {len(risky_items)} adet yuksek karmasiklikta bilesen tespit edildi. ";
        top_risks = ", ".join(risky_items[:5])
        return report_summary + "Riskli bilesenler: " + top_risks
    except Exception as e:
        return f"Kod karmasikligi analizi sirasinda bir hata olustu: {str(e)}"
