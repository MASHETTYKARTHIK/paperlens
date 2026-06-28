import threading
import os
from database.sqlite import DatabaseManager
from ingestion.pdf_reader import PDFExtractor
from ai.extractor import LLMExtractor

def background_process_paper(paper_id: str, file_path: str, model_name: str, db_path: str):
    db = DatabaseManager(db_path)
    
    try:
        # Extract text (only first 5 pages for speed)
        raw_text = PDFExtractor.extract_text(file_path)
        clean_text = PDFExtractor.clean_text(raw_text)
        
        # LLM Extraction directly (text is now small enough for context)
        extractor = LLMExtractor(model_name=model_name)
        extracted_data = extractor.extract_metadata(clean_text)
        
        # Ensure filename is preserved from DB if not extracted
        # Or just trust the DB
        db.update_paper_success(paper_id, extracted_data)
        
    except Exception as e:
        db.update_paper_error(paper_id, str(e))
        print(f"Error processing paper {paper_id}: {e}")
    finally:
        pass # We might want to keep the PDF for "Open PDF" functionality in search!
        # Do NOT delete the file if we want to serve it later.

def start_background_job(paper_id: str, file_path: str, model_name: str, db_path: str):
    thread = threading.Thread(
        target=background_process_paper,
        args=(paper_id, file_path, model_name, db_path),
        daemon=True
    )
    thread.start()
