import fitz  # PyMuPDF
import re
from typing import Optional

class PDFExtractionError(Exception):
    pass

class PDFExtractor:
    @staticmethod
    def extract_text(file_path: str, max_pages: int = 5) -> str:
        """
        Extract text from a PDF file using PyMuPDF.
        Optimized: Only extracts up to `max_pages` (Title, abstract, intro) to save CPU time.
        """
        try:
            doc = fitz.open(file_path)
            full_text = []
            
            # Limit pages to speed up extraction and LLM context
            pages_to_extract = min(len(doc), max_pages)
            
            for page_num in range(pages_to_extract):
                page = doc[page_num]
                blocks = page.get_text("blocks")
                blocks.sort(key=lambda b: (b[1], b[0]))
                
                page_text = ""
                for b in blocks:
                    if b[6] == 0: 
                        text = b[4].strip()
                        if len(text) < 4 and text.isdigit():
                            continue
                        page_text += text + "\n\n"
                        
                full_text.append(page_text)
                
            return "\n".join(full_text)
            
        except Exception as e:
            raise PDFExtractionError(f"Failed to extract text from {file_path}: {e}")
            
    @staticmethod
    def clean_text(text: str) -> str:
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = text.replace('\u200b', '')
        text = re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)
        return text.strip()
