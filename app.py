import streamlit as st
import os
import sys
from typing import Any
from dataclasses import replace

# Ensure imports work regardless of where the script is run from
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.sqlite import DatabaseManager
from ai.ollama_manager import DEFAULT_MODEL, detect_ollama_status, OllamaStatus
from frontend.upload import render_upload_section
from frontend.search import render_search_section
from frontend.styles.theme import inject_global_styles

# Page config
st.set_page_config(
    page_title="PaperLens Offline",
    page_icon="📚",
    layout="wide"
)

if "theme_name" not in st.session_state:
    st.session_state.theme_name = "Dark"

theme_name = st.sidebar.toggle("Light theme", value=st.session_state.theme_name == "Light")
st.session_state.theme_name = "Light" if theme_name else "Dark"
inject_global_styles(st.session_state.theme_name)

st.sidebar.markdown("## PaperLens")
st.sidebar.caption("Offline AI research intelligence")
st.sidebar.markdown(
    """
    <div class="pl-card">
        <div class="pl-card-label">Runtime</div>
        <div class="pl-card-value">CPU</div>
        <div class="pl-muted">Ollama local inference</div>
    </div>
    """,
    unsafe_allow_html=True,
)

@st.cache_data(ttl=15)
def get_ollama_status() -> Any:
    """Retrieve the current status of the local Ollama instance."""
    return detect_ollama_status(DEFAULT_MODEL)


# Settings
st.sidebar.subheader("Model")
if st.sidebar.button("Refresh Models", use_container_width=True):
    get_ollama_status.clear()
    st.rerun()

ollama_status = get_ollama_status()

if ollama_status.warning:
    st.sidebar.warning(ollama_status.warning)
if ollama_status.error:
    st.sidebar.error(ollama_status.error)

if ollama_status.installed_models:
    remembered_model = st.session_state.get("selected_model", ollama_status.selected_model)
    selected_index = (
        ollama_status.installed_models.index(remembered_model)
        if remembered_model in ollama_status.installed_models
        else ollama_status.installed_models.index(ollama_status.selected_model)
    )
    model_name = st.sidebar.selectbox(
        "Installed Ollama Models",
        ollama_status.installed_models,
        index=selected_index,
    )
    st.session_state.selected_model = model_name
    ollama_status = replace(ollama_status, selected_model=model_name)
    st.session_state.ollama_status = ollama_status
else:
    st.sidebar.selectbox(
        "Installed Ollama Models",
        ["No models installed"],
        disabled=True,
    )
    model_name = ""
    st.session_state.ollama_status = ollama_status

running_label = "Running" if ollama_status.is_running else "Not Running"
selected_label = ollama_status.selected_model or "None"
cpu_label = "Ready" if ollama_status.is_running and ollama_status.has_models else "Blocked"
st.sidebar.markdown(
    f"""
    <div class="pl-card">
        <div class="pl-card-label">Model Status</div>
        <div class="pl-muted">Ollama: <strong>{running_label}</strong></div>
        <div class="pl-muted">Selected: <strong>{selected_label}</strong></div>
        <div class="pl-muted">Installed: <strong>{len(ollama_status.installed_models)}</strong></div>
        <div class="pl-muted">CPU Local Inference: <strong>{cpu_label}</strong></div>
    </div>
    """,
    unsafe_allow_html=True,
)

if ollama_status.is_running and not ollama_status.has_models:
    st.sidebar.info("Install a local model with `ollama pull llama3`, then click Refresh Models.")

# Navigation
page = st.sidebar.radio("Navigation", ["Upload Paper", "Search Library"], label_visibility="collapsed")

# Initialize Database
@st.cache_resource
def get_database() -> DatabaseManager:
    """Initialize and return a cached DatabaseManager instance."""
    return DatabaseManager("paperlens.db")

db = get_database()

# Route to pages
if page == "Upload Paper":
    render_upload_section(db, model_name)
elif page == "Search Library":
    render_search_section(db)

st.sidebar.markdown(
    """
    <div class="pl-footer">
        100% local. No cloud API calls. Built for CPU-first hackathon demos.
    </div>
    """,
    unsafe_allow_html=True,
)
