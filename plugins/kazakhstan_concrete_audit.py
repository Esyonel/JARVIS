import os
import pandas as pd

PLUGIN = {
    "name": "kazakhstan_concrete_audit",
    "description": "Kazakistan şantiyelerindeki beton döküm ve mukavemet raporlarını Excel üzerinden otomatik okur, hacim ve maliyet sapmalarını analiz eder.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Okunacak Excel raporunun dosya yolu."
            }
        },
        "required": ["file_path"]
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        file_path = parameters.get("file_path", "").strip()
        if not file_path or not os.path.exists(file_path):
            return "Belirtilen dosya bulunamadı, lütfen geçerli bir Excel dosya yolu sağlayın."

        df = pd.read_excel(file_path)
        
        # Beklenen kolonlar: 'Element', 'Planned_Volume', 'Actual_Volume', 'Unit_Cost'
        required_columns = ['Element', 'Planned_Volume', 'Actual_Volume', 'Unit_Cost']
        for col in required_columns:
            if col not in df.columns:
                return f"Excel dosyası gerekli '{col}' sütununu içermiyor."

        df['Volume_Variance'] = df['Actual_Volume'] - df['Planned_Volume']
        df['Cost_Variance'] = df['Volume_Variance'] * df['Unit_Cost']
        
        total_volume_variance = df['Volume_Variance'].sum()
        total_cost_variance = df['Cost_Variance'].sum()

        return f"Beton döküm ve maliyet denetimi tamamlandı. Toplam hacim sapması {total_volume_variance:,.2f} metreküp, toplam maliyet sapması ise {total_cost_variance:,.2f} tenge olarak hesaplandı."
    except Exception as e:
        return f"Beton denetim analizi sırasında bir hata oluştu: {str(e)}"
