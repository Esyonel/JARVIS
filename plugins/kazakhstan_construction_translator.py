import os
import pandas as pd

PLUGIN = {
    "name": "kazakhstan_construction_translator",
    "description": "Kazakistan şantiye günlüklerindeki Rusça teknik terimleri ve kısaltmaları Türkçe standartlarına çevirerek Excel hakediş tablolarıyla eşleştirir.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Çevrilecek ve eşleştirilecek şantiye günlüğü veya Excel hakediş dosyasının yolu."
            }
        },
        "required": ["file_path"]
    }
}

TERMS_DICT = {
    "арматура": "inşaat demiri",
    "опалубка": "kalıp",
    "бетонирование": "beton dökümü",
    "фундамент": "temel",
    "котлован": "kazı çukuru",
    "свая": "kazık",
    "кладка": "duvar örgü işi",
    "гидроизоляция": "su yalıtımı",
    "кровля": "çatı kaplama",
    "отделка": "ince işler / bitirme",
    "ПСД": "proje tasdik dokümantasyonu",
    "СНиП": "yapı normları ve kuralları",
    "ГОСТ": "devlet standartları",
    "ТЗ": "teknik şartname",
    "АКТ": "hakediş/teslim tutanağı"
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        file_path = parameters.get("file_path", "")
        if not file_path or not os.path.exists(file_path):
            return "Belirtilen dosya bulunamadı. Lütfen geçerli bir şantiye günlüğü veya Excel dosyası yolu sağlayın."
        
        if file_path.endswith((".xlsx", ".xls")):
            df = pd.read_excel(file_path)
            for col in df.columns:
                df[col] = df[col].astype(str).replace(TERMS_DICT, regex=True)
            
            output_path = file_path.replace(".xlsx", "_turkce_hakedis.xlsx").replace(".xls", "_turkce_hakedis.xls")
            df.to_excel(output_path, index=False)
            return f"Excel hakediş tablosundaki Rusça terimler ve kısaltmalar başarıyla Türkçe standartlarına çevrildi. Yeni dosya kaydedildi: {os.path.basename(output_path)}"
        
        elif file_path.endswith((".txt", ".csv")):
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            for ru, tr in TERMS_DICT.items():
                content = content.replace(ru, tr)
            
            output_path = file_path.replace(".txt", "_ceviri.txt").replace(".csv", "_ceviri.csv")
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
            
            return f"Şantiye günlük metni başarıyla Türkçe standartlarına çevrildi. Kaydedilen dosya: {os.path.basename(output_path)}"
        
        else:
            return "Desteklenmeyen dosya formatı. Lütfen Excel (.xlsx/.xls) veya metin dosyası kullanın."
            
    except Exception as e:
        return f"Kazakistan inşaat terimleri çeviri modülü çalıştırılırken bir hata oluştu: {str(e)}"
