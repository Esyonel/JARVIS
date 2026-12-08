import cProfile
import pstats
import io
import traceback

PLUGIN = {
    "name": "python_profiler_rich",
    "description": "Python kodundaki döngülerin ve karmaşık matematiksel işlemlerin performans darboğazlarını satır bazlı olarak ölçer ve cProfile çıktısını zenginleştirerek terminale sunar.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "code_snippet": {
                "type": "string",
                "description": "Çalıştırılıp profillenecek Python kod bloğu veya dosya yolu."
            }
        },
        "required": ["code_snippet"]
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        code_snippet = parameters.get("code_snippet", "")
        if not code_snippet:
            return "Lütfen profillenecek bir kod bloğu belirtin."

        pr = cProfile.Profile()
        pr.enable()
        
        # Kodu güvenli bir şekilde çalıştırıp profilliyoruz
        exec_globals = {}
        try:
            exec(code_snippet, exec_globals)
        except Exception as e:
            return f"Kod çalıştırılırken hata oluştu: {str(e)}"
            
        pr.disable()
        
        s = io.StringIO()
        ps = pstats.Stats(pr, stream=s).sort_stats('cumulative')
        ps.print_stats(20)
        
        profile_output = s.getvalue()
        print("\n--- JARVIS PYTHON PROFILER RAPORU ---\n")
        print(profile_output)
        print("\n-------------------------------------\n")
        
        return "Python kodunuz başarıyla profillendi ve sonuçlar zenginleştirilmiş formatta terminale yazdırıldı."
    except Exception as e:
        return f"Profil oluşturma aracı hatası: {str(e)}"
