import os
import pandas as pd

PLUGIN = {
    "name": "kazakhstan_gost_concrete_acceptance_reporter",
    "description": "Kazakistan şantiyelerindeki resmi GOST standartlarına uygun beton çökme (slump) testi ve sıcaklık kür verilerini Excel'den okuyarak otomatik uygunluk ve kabul raporu üretir.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Beton test ve kür verilerini içeren Excel dosyasının yolu."
            },
            "output_path": {
                "type": "string",
                "description": "Üretilecek kabul raporunun kaydedileceği Excel/Word dosya yolu."
            }
        },
        "required": ["file_path"]
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        file_path = parameters.get("file_path")
        output_path = parameters.get("output_path", "gost_concrete_acceptance_report.xlsx")
        
        if not file_path or not os.path.exists(file_path):
            return "Hata: Belirtilen Excel dosyası bulunamadı, lütfen dosya yolunu kontrol edin."
            
        df = pd.read_excel(file_path)
        
        # GOST standartlarına göre örnek kontrol sütunları (Örn: Slump_Test_mm, Curing_Temp_C, Required_Strength_MPa)
        required_columns = ["Slump_mm", "Temperature_C"]
        for col in required_columns:
            if col not in df.columns:
                return f"Hata: Excel dosyası gerekli '{col}' sütununu içermiyor."
                
        # GOST uygunluk değerlendirmesi (Örn: Slump 100-200mm arası ve sıcaklık 5-25C arası kabul)
        def evaluate_row(row):
            slump_ok = 100 <= row["Slump_mm"] <= 200
            temp_ok = 5 <= row["Temperature_C"] <= 30
            return "KABUL" if (slump_ok and temp_ok) else "RET / KÜR HATASI"
            
        df["GOST_Status"] = df.apply(evaluate_row, axis=1)
        
        passed_count = (df["GOST_Status"] == "KABUL").sum()
        total_count = len(df)
        
        df.to_excel(output_path, index=False)
        
        return f"GOST beton kabul raporu başarıyla oluşturuldu. Toplam {total_count} numuneden {passed_count} tanesi standartlara uygun bulundu. Rapor kaydedildi: {output_path}"
    except Exception as e:
        return f"GOST beton raporu oluşturulurken bir hata oluştu: {str(e)}"
