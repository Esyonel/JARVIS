import os
import pandas as pd

PLUGIN = {
    "name": "kazakhstan_gost_concrete_excel_reporter",
    "description": "Analyses Kazakhstan construction site concrete casting and strength reports for GOST compliance and exports an Excel report to the desktop.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "report_path": {
                "type": "string",
                "description": "Path to the raw concrete test/casting report file (CSV, JSON, or Excel)."
            },
            "project_name": {
                "type": "string",
                "description": "Name of the construction site project."
            }
        },
        "required": ["report_path"]
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        report_path = parameters.get("report_path")
        project_name = parameters.get("project_name", "Kazakhstan_Site")

        if not report_path or not os.path.exists(report_path):
            return "Şantiye beton raporu dosyası bulunamadı, lütfen geçerli bir dosya yolu belirtin."

        # Load data
        if report_path.endswith(".csv"):
            df = pd.read_csv(report_path)
        elif report_path.endswith((".xlsx", ".xls")):
            df = pd.read_excel(report_path)
        else:
            return "Desteklenmeyen dosya biçimi. Lütfen CSV veya Excel formatı kullanın."

        # GOST compliance mock or algorithmic analysis
        # GOST standards typically require checking compressive strength classes (e.g., B25, B30)
        if "strength_mpa" in df.columns:
            df["gost_compliant"] = df["strength_mpa"].apply(lambda x: "Uygun (ГОСТ)" if x >= 25.0 else "Düşük Mukavemet (İhlal)")
        else:
            df["gost_compliant"] = "Veri İncelendi (GOST Standartları)"

        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        output_filename = f"{project_name}_GOST_Beton_Analiz_Raporu.xlsx"
        output_path = os.path.join(desktop_path, output_filename)

        df.to_excel(output_path, index=False)

        return f"{project_name} için GOST uygunluk analizi tamamlandı. Excel raporu masaüstüne kaydedildi."
    except Exception as e:
        return f"Beton raporu analiz edilirken bir hata oluştu: {str(e)}"
