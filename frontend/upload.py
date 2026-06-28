import streamlit as st
import os
import json
from database.sqlite import DatabaseManager
from ai.ollama_manager import OllamaStatus, validate_selected_model
from frontend.components.ui import render_empty_state, render_hero, status_badge
from processing.worker import start_background_job

# Ensure uploads directory exists
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

def render_upload_section(db: DatabaseManager, model_name: str, ollama_status: OllamaStatus | None = None) -> None:
    """Render the PDF upload section of the dashboard."""
    if ollama_status is None:
        ollama_status = st.session_state.get("ollama_status")

    render_hero(
        "Turn PDFs into structured research intelligence",
        "Upload a paper, keep processing local, and let Ollama extract searchable metadata in the background.",
        "Offline PDF Pipeline",
    )

    st.markdown(
        """
        <div class="pl-upload-shell">
            <div class="pl-kicker">Drop zone</div>
            <h3>Upload an academic PDF</h3>
            <p class="pl-muted">The original upload, extracted JSON, and search data stay on this machine.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader("Choose a PDF file", type="pdf", label_visibility="collapsed")
    upload_disabled = (
        not model_name
        or (ollama_status is not None and (not ollama_status.is_running or not ollama_status.has_models))
    )

    if ollama_status is not None and not ollama_status.is_running:
        st.error("Ollama is not running. Start Ollama locally, then refresh models before uploading.")
    elif ollama_status is not None and not ollama_status.has_models:
        st.error("No Ollama models are installed. Run `ollama pull llama3`, then click Refresh Models.")
    
    if uploaded_file is not None:
        col_preview, col_action = st.columns([0.72, 0.28])
        with col_preview:
            st.info(f"Ready to process: {uploaded_file.name} ({uploaded_file.size / 1024:.1f} KB)")
        with col_action:
            process_clicked = st.button("Process Paper", use_container_width=True, disabled=upload_disabled)

        if process_clicked:
            model_ok, model_error = validate_selected_model(model_name)
            if not model_ok:
                st.error(model_error)
                return

            try:
                # 1. Create a processing record in DB
                filename = uploaded_file.name
                paper_id = db.create_paper_record(filename)
                
                # 2. Save file permanently for background worker
                file_path = os.path.join(UPLOAD_DIR, f"{paper_id}.pdf")
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getvalue())
                db.update_paper_filepath(paper_id, file_path)
                    
                # 3. Start background job
                start_background_job(paper_id, file_path, model_name, db.db_path)
                
                st.success(f"Job started for '{filename}'. It is processing in the background.")
                st.toast("Paper queued for local extraction.")
                
                # Clear the uploader visually by tricking Streamlit, but Streamlit uploader is hard to clear.
                # The user can just ignore it or upload another.
                
            except Exception as e:
                st.error(f"Error starting job: {str(e)}")
                
    col1, col2 = st.columns([0.8, 0.2])
    with col1:
        st.subheader("Recent Uploads")
    with col2:
        if st.button("Refresh", use_container_width=True):
            st.rerun()
            
    # Fetch recent papers
    recent = db.get_recent_papers(limit=10)
    
    if not recent:
        render_empty_state("No uploads yet", "Start with a PDF and PaperLens will build your local research library.")
    else:
        for p in recent:
            status = p['status'].upper() if p['status'] else "UNKNOWN"
            
            st.markdown(
                f"""
                <div class="pl-paper-card">
                    <div class="pl-title">{p['filename']}</div>
                    {status_badge(status)}
                    <span class="pl-badge">{p['createdAt'][:16]}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.expander("Processing details"):
                if status == "PROCESSING":
                    st.progress(65, text="Local extraction is running in the background.")
                    st.info("Still processing. Use Refresh to check the latest status.")
                elif status == "COMPLETED":
                    st.success(f"Title: {p['title'] or 'Unknown'}")
                    
                    if p.get('jsonContent'):
                        try:
                            data = json.loads(p['jsonContent'])
                            st.json(data)
                        except json.JSONDecodeError:
                            st.write("Could not parse JSON output.")
                            
                    st.caption("You can also view this in the 'Search Library' tab.")
                elif status in ("FAILED", "ERROR"):
                    st.error(f"Failed: {p['errorMessage']}")

