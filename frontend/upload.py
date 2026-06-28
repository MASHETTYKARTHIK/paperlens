import streamlit as st
import os
import tempfile
from ingestion.pdf_reader import PDFExtractor
from processing.chunker import TextChunker
from ai.extractor import LLMExtractor
from database.sqlite import DatabaseManager

def render_upload_section(db: DatabaseManager, model_name: str):
    st.header("Upload Research Paper")
    
    uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")
    
    if uploaded_file is not None:
        if st.button("Process Paper"):
            with st.spinner("Extracting and processing..."):
                try:
                    # Save uploaded file temporarily
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_path = tmp_file.name
                        
                    # 1. Extract Text
                    st.text("📝 Extracting text from PDF...")
                    raw_text = PDFExtractor.extract_text(tmp_path)
                    clean_text = PDFExtractor.clean_text(raw_text)
                    
                    # 2. Chunk Text
                    st.text("✂️ Chunking text...")
                    chunks = TextChunker.chunk_text(clean_text)
                    
                    # 3. LLM Extraction
                    st.text(f"🧠 Extracting metadata using local LLM ({model_name})...")
                    st.caption("This may take a few minutes depending on your CPU.")
                    extractor = LLMExtractor(model_name=model_name)
                    extracted_data = extractor.extract_metadata(chunks)
                    
                    # 4. Save to DB
                    st.text("💾 Saving to database...")
                    paper_id = db.save_paper(extracted_data)
                    
                    # Cleanup
                    os.unlink(tmp_path)
                    
                    st.success(f"Paper processed and saved successfully! (ID: {paper_id})")
                    
                    # Preview extracted data
                    with st.expander("View Extracted Metadata", expanded=True):
                        st.json(extracted_data)
                        
                except Exception as e:
                    st.error(f"Error processing paper: {str(e)}")
