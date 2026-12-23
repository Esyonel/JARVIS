import os
import glob
import pandas as pd
from datetime import datetime

PLUGIN = {
    "name": "kazakhstan_site_weather_curing_analyzer",
    "description": "Kazakistan şantiye günlüklerindeki hava durumu verilerini (sıcaklık, rüzgar, yağış) ve beton döküm miktarlarını Excel dosyalarından okuyarak GOST standartlarına göre kürlenme etkisi ve donma riski analizi yapar.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "İncelenecek şantiye günlüğü Excel dosyasının yolu (opsiyonel, verilmezse son eklenen taranır)."
            }
        },
        "required": []
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        file_path = parameters.get("file_path")
        if not file_path or not os.path.exists(file_path):
            files = glob.glob("**/*.xlsx", recursive=True) + glob.glob("**/*.xls", recursive=True)
            if not files:
                return "Kazakistan şantiye verilerini içeren herhangi bir Excel dosyası bulunamadı."
            file_path = max(files, key=os.path.getmtime)
        
        df = pd.read_excel(file_path)
        df.columns = [str(c).strip().lower() for c in df.columns]
        
        temp_col = next((c for c in df.columns if any(k in c for k in ["sıcaklık", "temp", "sicaklik", "hava"])), None)
        wind_col = next((c for c in df.columns if any(k in c for k in ["rüzgar", "ruzgar", "wind"])), None)
        rain_col = next((c for c in df.columns if any(k in c for k in ["yağış", "yagis", "precipitation", "kar"])), None)
        con_col = next((c for c in df.columns if any(k in c for k in ["beton", "dokum", "miktar", "volume"])), None)
        
        if not temp_col:
            return f"{file_path} dosyasında sıcaklık sütunu tespit edilemedi. GOST analizi yapılamıyor."
        
        total_records = len(df)
        avg_temp = df[temp_col].astype(float).mean()
        min_temp = df[temp_col].astype(float).min()
        
        total_concrete = df[con_col].astype(float).sum() if con_col else 0.0
        
        freezing_risk_count = 0
        for val in df[temp_col].astype(float):
            if val < 0:
                freezing_risk_count += 1
                
        report = (
            f"{os.path.basename(file_path)} dosyası GOST standartlarına göre analiz edildi. "
            f"Toplam {total_records} günlük kayıt incelendi. "
            f"Ortalama şantiye sıcaklığı {avg_temp:.1f}°C, en düşük sıcaklık {min_temp:.1f}°C olarak ölçüldü. "
            f"Toplam beton döküm miktarı {total_concrete:,.2f} metreküp. "
        )
        
        if freezing_risk_count > 0:
            report += (
                f"Uyarı: Sıcaklığın sıfırın altına düştüğü {freezing_risk_count} gün tespit edildi! "
                "GOST standartlarına göre beton kürlenme sürecinde donma riski bulunmaktadır; ısıtma veya kimyasal katkı önlemleri alınmalıdır."
            )
        else:
            report += "Hava koşulları GOST kürlenme sınırları içerisinde olup kritik donma riski görünmemektedir."
            
        return report
    except Exception as e:
        return f"Şantiye hava ve beton kürlenme analizi sırasında bir hata oluştu: {str(e)}"
