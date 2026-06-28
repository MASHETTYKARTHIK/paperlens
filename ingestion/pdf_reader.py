import fitz  # PyMuPDF
import re
from typing import Optional

class PDFExtractionError(Exception):
    pass

class PDFExtractor:
    @staticmethod
    def extract_text(file_path: str) -> str:
        """
        Extract text from a PDF file using PyMuPDF.
        Removes headers and footers using basic heuristics.
        """
        try:
            doc = fitz.open(file_path)
            full_text = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Use "blocks" extraction to handle multi-column layouts better
                blocks = page.get_text("blocks")
                
                # Sort blocks vertically then horizontally (basic reading order)
                blocks.sort(key=lambda b: (b[1], b[0]))
                
                page_text = ""
                for b in blocks:
                    # Filter out tiny text (often headers/footers or page numbers)
                    # Block tuple: (x0, y0, x1, y1, "lines in block", block_no, block_type)
                    # block_type 0 is text
                    if b[6] == 0: 
                        text = b[4].strip()
                        
                        # Basic heuristics to skip page numbers or short headers/footers
                        if len(text) < 4 and text.isdigit():
                            continue
                            
                        # If the block is at the very top or very bottom of the page, it might be a header/footer
                        # (Coordinates depend on the page size, but we'll do a simple text length check as a fallback)
                        
                        page_text += text + "\n\n"
                        
                full_text.append(page_text)
                
            return "\n".join(full_text)
            
        except Exception as e:
            raise PDFExtractionError(f"Failed to extract text from {file_path}: {e}")
            
    @staticmethod
    def clean_text(text: str) -> str:
        """
        Normalize and clean extracted text.
        """
        # Remove repeated newlines
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Remove zero-width spaces and other problematic unicode characters
        text = text.replace('\u200b', '')
        
        # Join hyphenated words at the end of lines
        text = re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)
        
        return text.strip()
