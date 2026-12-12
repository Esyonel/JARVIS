import os
import glob
from typing import Dict
try:
    import pytesseract
    from PIL import Image
    import openpyxl
except ImportError:
    pytesseract = None
    openpyxl = None

PLUGIN = {
    "name": "kazakhstan_site_log_excel_processor",
    "description": "Kazakistan santiyelerindeki santiye gunlukleri ve malzeme fislerindeki Rusca metinleri OCR ile okuyup Excel metraj tablolarina isler.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "image_path": {
                "type": "string",
                "description": "Taranacak santiye gunlugu veya malzeme fisi gorselinin dosya yolu (ornek: C:/santiyeler/fis.jpg)"
            },
            "excel_path": {
                "type": "string",
                "description": "Verilerin islenecegi hedef Excel metraj tablosunun dosya yolu (ornek: C:/santiyeler/metraj.xlsx)"
            }
        },
        "required": ["image_path", "excel_path"]
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        if not pytesseract or not openpyxl:
            return "Gerekli kutuphaneler (pytesseract veya openpyxl) eksik. Lutfen kurulumu tamamlayin."
        
        image_path = parameters.get("image_path")
        excel_path = parameters.get("excel_path")
        
        if not image_path or not os.path.exists(image_path):
            return f"Belirtilen gorsel bulunamadi: {image_path}"
        
        if not excel_path or not os.path.exists(excel_path):
            return f"Belirtilen Excel dosyasi bulunamadi: {excel_path}"
            
        # Rusca ve Ingilizce OCR destegi ile metni oku
        image = Image.open(image_path)
        ocr_text = pytesseract.image_to_string(image, lang='rus+eng')
        
        # Excel dosyasina metni ve sonuclari isleme
        wb = openpyxl.load_workbook(excel_path)
        ws = wb.active
        
        # Bos bir satir bul ve OCR sonucunu ekle
        next_row = ws.max_row + 1
        ws.cell(row=next_row, column=1, value=os.path.basename(image_path))
        ws.cell(row=next_row, column=2, value=ocr_text.strip())
        
        wb.save(excel_path)
        
        return f"Santiye fisi ve gunlugu basariyla okunarak Rusca metinler {excel_path} dosyasina islendi."
    except Exception as e:
        return f"Kazakistan santiye evragi islenirken hata olustu: {str(e)}"
