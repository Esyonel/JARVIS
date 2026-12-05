import os
import ast

PLUGIN = {
    "name": "python_test_generator",
    "description": "Açık bir Python dosyasındaki fonksiyon ve sınıfları analiz edip otomatik olarak unittest temelli birim test şablonları oluşturur.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Testi oluşturulacak hedef Python dosyasının yolu"
            },
            "output_path": {
                "type": "string",
                "description": "Oluşturulacak test dosyasının kaydedileceği yol (opsiyonel)"
            }
        },
        "required": ["file_path"]
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        file_path = parameters.get("file_path")
        if not file_path or not os.path.exists(file_path):
            return f"Belirtilen dosya bulunamadı: {file_path}"
        
        with open(file_path, "r", encoding="utf-8") as f:
            code = f.read()
            
        tree = ast.parse(code)
        functions = []
        classes = []
        
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                functions.append(node.name)
            elif isinstance(node, ast.ClassDef):
                methods = [m.name for m in node.body if isinstance(m, ast.FunctionDef) and not m.name.startswith("__")]
                classes.append({"name": node.name, "methods": methods})
                
        test_lines = [
            "import unittest",
            f"import {os.path.splitext(os.path.basename(file_path))[0]}",
            "",
            f"class Test{os.path.splitext(os.path.basename(file_path))[0].capitalize()}(unittest.TestCase):"
        ]
        
        for func in functions:
            test_lines.extend([
                f"    def test_{func}(self):",
                f"        # TODO: Implement test for {func}",
                "        self.assertTrue(True)",
                ""
            ])
            
        for cls in classes:
            for method in cls["methods"]:
                test_lines.extend([
                    f"    def test_{cls['name'].lower()}_{method}(self):",
                    f"        # TODO: Implement test for {cls['name']}.{method}",
                    "        self.assertTrue(True)",
                    ""
                ])
                
        test_lines.append("if __name__ == '__main__':")
        test_lines.append("    unittest.main()")
        
        test_code = "\n".join(test_lines)
        
        output_path = parameters.get("output_path")
        if not output_path:
            dir_name = os.path.dirname(file_path)
            base_name = os.path.basename(file_path)
            output_path = os.path.join(dir_name, f"test_{base_name}")
            
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(test_code)
            
        return f"Birim test şablonu başarıyla oluşturuldu ve {output_path} konumuna kaydedildi."
    except Exception as e:
        return f"Test şablonu oluşturulurken bir hata oluştu: {str(e)}"
