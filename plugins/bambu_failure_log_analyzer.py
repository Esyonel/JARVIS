import os
import glob
from collections import Counter

PLUGIN = {
    "name": "bambu_failure_log_analyzer",
    "description": "Analizes Bambu Lab printer success and error history log files to report the most frequent failure causes and material-based optimization suggestions.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "log_dir": {
                "type": "string",
                "description": "Path to the directory containing Bambu printer log files or export history."
            }
        },
        "required": []
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        log_dir = parameters.get("log_dir", ".")
        if not os.path.exists(log_dir):
            return f"Belirtilen log dizini bulunamadı: {log_dir}"
            
        # Search for log or text files
        log_files = glob.glob(os.path.join(log_dir, "**", "*.log"), recursive=True) + \
                    glob.glob(os.path.join(log_dir, "**", "*.txt"), recursive=True)
                    
        if not log_files:
            return "Bambu Lab yazıcı log dosyası bulunamadı."
            
        error_keywords = [
            "error", "fail", "failed", "timeout", "clog", "jam", 
            "temperature", "layer shift", "adhesion", "warp", "nozzle"
        ]
        
        error_counts = Counter()
        material_issues = Counter()
        total_analyzed_files = 0
        
        for file_path in log_files:
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    total_analyzed_files += 1
                    for line in f:
                        lower_line = line.lower()
                        for kw in error_keywords:
                            if kw in lower_line:
                                error_counts[kw] += 1
                        if "pla" in lower_line:
                            material_issues["PLA"] += 1
                        elif "abs" in lower_line:
                            material_issues["ABS"] += 1
                        elif "petg" in lower_line:
                            material_issues["PETG"] += 1
            except Exception:
                continue
                
        if not error_counts:
            return f"{total_analyzed_files} adet log dosyası incelendi, hiçbir hata kaydına rastlanmadı. Baskılar mükemmel görünüyor!"
            
        top_errors = error_counts.most_common(3)
        error_desc = ", ".join([f"{err[0]} ({err[1]} kez)" for err in top_errors])
        
        recommendation = ""
        if error_counts["adhesion"] > 0 or error_counts["warp"] > 0:
            recommendation = " Tabla yapışması için ilk katman sıcaklığını artırın ve yĿzey temizliğini kontrol edin."
        elif error_counts["clog"] > 0 or error_counts["jam"] > 0:
            recommendation = " Filament tıkanmaları için sıcaklık kalibrasyonu yapın ve filament kurutucusu kullanın."
        else:
            recommendation = " Genel akış hızını düşürerek katman başarısını artırabilirsiniz."
            
        return f"{total_analyzed_files} log dosyası analiz edildi. En sık karşılaşılan hatalar: {error_desc}.{recommendation}"
        
    except Exception as e:
        return f"Log analizi sırasında bir hata oluştu: {str(e)}"
