import streamlit as st
import os
from database.sqlite import DatabaseManager
from processing.worker import start_background_job

# Ensure uploads directory exists
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

def render_upload_section(db: DatabaseManager, model_name: str):
    st.header("Upload Research Paper")
    
    st.markdown("Upload a paper. It will process in the background, so you can safely navigate away!")
    
    uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")
    
    if uploaded_file is not None:
        if st.button("Process Paper"):
            try:
                # 1. Create a processing record in DB
                filename = uploaded_file.name
                paper_id = db.create_paper_record(filename)
                
                # 2. Save file permanently for background worker
                file_path = os.path.join(UPLOAD_DIR, f"{paper_id}.pdf")
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getvalue())
                    
                # 3. Start background job
                start_background_job(paper_id, file_path, model_name, db.db_path)
                
                st.success(f"Job started for '{filename}'. It is processing in the background.")
                
                # Clear the uploader visually by tricking Streamlit, but Streamlit uploader is hard to clear.
                # The user can just ignore it or upload another.
                
            except Exception as e:
                st.error(f"Error starting job: {str(e)}")
                
    st.markdown("---")
    
    col1, col2 = st.columns([0.8, 0.2])
    with col1:
        st.subheader("Recent Uploads Status")
    with col2:
        if st.button("🔄 Refresh"):
            st.rerun()
            
    # Fetch recent papers
    recent = db.get_recent_papers(limit=10)
    
    if not recent:
        st.info("No recent uploads found.")
    else:
        for p in recent:
            status = p['status'].upper() if p['status'] else "UNKNOWN"
            icon = "⏳" if status == "PROCESSING" else "✅" if status == "COMPLETED" else "❌"
            
            with st.expander(f"{icon} {p['filename']} ({p['createdAt'][:16]}) - {status}"):
                if status == "PROCESSING":
                    st.info("Still processing... click Refresh above to check.")
                elif status == "COMPLETED":
                    st.success(f"Title: {p['title'] or 'Unknown'}")
                    
                    if p.get('jsonContent'):
                        import json
                        try:
                            data = json.loads(p['jsonContent'])
                            st.json(data)
                        except:
                            st.write("Could not parse JSON output.")
                            
                    st.caption("You can also view this in the 'Search Library' tab.")
                elif status in ("FAILED", "ERROR"):
                    st.error(f"Failed: {p['errorMessage']}")

