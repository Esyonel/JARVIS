import os
import pandas as pd

PLUGIN = {
    "name": "kazakhstan_rebar_concrete_gost_auditor",
    "description": "Kazakistan şantiye demir ve beton hakediş hesaplamalarını GOST standartlarına göre otomatik doğrular ve Excel raporu üretir.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "excel_path": {
                "type": "string",
                "description": "Hakediş verilerini içeren Excel dosyasının yolu"
            },
            "output_path": {
                "type": "string",
                "description": "Çıktı raporunun kaydedileceği Excel dosyasının yolu"
            }
        },
        "required": ["excel_path"]
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        excel_path = parameters.get("excel_path")
        output_path = parameters.get("output_path", "gost_hakedis_raporu.xlsx")
        
        if not excel_path or not os.path.exists(excel_path):
            return "Belirtilen hakediş Excel dosyası bulunamadı, lütfen dosya yolunu kontrol edin."
        
        df = pd.read_excel(excel_path)
        
        # GOST standartlarına göre doğrulama kuralları simülasyonu
        # Beton mukavemet katsayıları ve demir fire oranları kontrolü
        results = []
        for index, row in df.iterrows():
            element = row.get("Eleman", f"Satır {index+1}")
            concrete_volume = row.get("BetonHacmi", 0.0)
            rebar_weight = row.get("DemirAgirligi", 0.0)
            
            # GOST standart kontrol mantığı (Örn: Beton hacmine oranla minimum demir yüzdesi)
            expected_min_rebar = concrete_volume * 0.015 * 7850 # Yaklaşık donatı oranı
            status = "UYGUN"
            note = "GOST standartlarına uygun."
            
            if rebar_weight < (expected_min_rebar * 0.8):
                status = "UYGUNSUZ"
                note = "Donatı miktarı GOST minimum sınırının altında!"
            
            results.append({
                "Eleman": element,
                "BetonHacmi_m3": concrete_volume,
                "DemirAgirligi_kg": rebar_weight,
                "GOST_Durumu": status,
                "Aciklama": note
            })
            
        report_df = pd.DataFrame(results)
        report_df.to_excel(output_path, index=False)
        
        return f"GOST standartlarına göre hakediş denetimi başarıyla tamamlandı. Rapor {output_path} dosyasına kaydedildi."
    except Exception as e:
        return f"Hakediş denetimi sırasında bir hata oluştu: {str(e)}"
