import threading
import os
from database.sqlite import DatabaseManager
from ingestion.pdf_reader import PDFExtractor
from processing.chunker import TextChunker
from ai.extractor import LLMExtractor

def background_process_paper(paper_id: str, file_path: str, model_name: str, db_path: str):
    """
    Background worker function to extract text and run LLM.
    We pass db_path because sqlite connections shouldn't be shared across threads.
    """
    # Create a fresh database connection for this thread
    db = DatabaseManager(db_path)
    
    try:
        # 1. Extract Text
        raw_text = PDFExtractor.extract_text(file_path)
        clean_text = PDFExtractor.clean_text(raw_text)
        
        # 2. Chunk Text
        chunks = TextChunker.chunk_text(clean_text)
        
        # 3. LLM Extraction
        extractor = LLMExtractor(model_name=model_name)
        extracted_data = extractor.extract_metadata(chunks)
        
        # 4. Save success to DB
        db.update_paper_success(paper_id, extracted_data)
        
    except Exception as e:
        # Save error to DB
        db.update_paper_error(paper_id, str(e))
        print(f"Error processing paper {paper_id}: {e}")
    finally:
        # Cleanup the saved file
        if os.path.exists(file_path):
            try:
                os.unlink(file_path)
            except Exception:
                pass

def start_background_job(paper_id: str, file_path: str, model_name: str, db_path: str):
    """Spawns a thread to process the paper."""
    thread = threading.Thread(
        target=background_process_paper,
        args=(paper_id, file_path, model_name, db_path),
        daemon=True
    )
    thread.start()
