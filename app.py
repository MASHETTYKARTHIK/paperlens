import streamlit as st
import os
import sys

# Ensure imports work regardless of where the script is run from
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.sqlite import DatabaseManager
from frontend.upload import render_upload_section
from frontend.search import render_search_section

# Page config
st.set_page_config(
    page_title="PaperLens Offline",
    page_icon="📚",
    layout="wide"
)

# Sidebar
st.sidebar.title("📚 PaperLens Offline")
st.sidebar.markdown("An offline-first AI research paper analyzer.")

# Settings
st.sidebar.subheader("Settings")
model_name = st.sidebar.text_input("Ollama Model Name", value="qwen2.5:3b")

# Navigation
page = st.sidebar.radio("Navigation", ["Upload Paper", "Search Library"])

# Initialize Database
@st.cache_resource
def get_database():
    return DatabaseManager("paperlens.db")

db = get_database()

# Route to pages
if page == "Upload Paper":
    render_upload_section(db, model_name)
elif page == "Search Library":
    render_search_section(db)

st.sidebar.markdown("---")
st.sidebar.caption("Hackathon Prototype - 100% Local")
