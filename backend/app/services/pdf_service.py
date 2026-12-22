# app/services/pdf_service.py
import pypdf
import io
from typing import Optional

MAX_PAGES = 30
MAX_TEXT_CHARS = 20_000

def extract_text_from_pdf(file_content: bytes) -> str:
    """
    PDF dosyasından text çıkarır.
    """
    try:
        pdf_file = io.BytesIO(file_content)
        pdf_reader = pypdf.PdfReader(pdf_file)
        
        text = ""
        for page_num in range(min(len(pdf_reader.pages), MAX_PAGES)):
            page = pdf_reader.pages[page_num]
            text += page.extract_text() + "\n"
        
        return text.strip()[:MAX_TEXT_CHARS]
    
    except Exception as e:
        raise Exception(f"PDF okuma hatası: {str(e)}")

def extract_text_from_upload(file_content: bytes, filename: str) -> str:
    """
    Yüklenen dosyadan text çıkarır (PDF için).
    """
    if not filename.lower().endswith('.pdf'):
        raise Exception("Sadece PDF dosyaları desteklenir")
    
    return extract_text_from_pdf(file_content)
