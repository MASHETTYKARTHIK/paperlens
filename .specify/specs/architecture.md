# PaperLens Offline Architecture

## Overview

PaperLens Offline is a Streamlit-based web application that orchestrates PDF ingestion, text processing, local LLM inference, and data storage.

## Components

### 1. Frontend (`frontend/`)
- **`app.py`**: The main Streamlit entry point. Manages routing, theme injection, and sidebar state.
- **`upload.py`**: Handles file uploads, calls the ingestion pipeline, and displays results.
- **`search.py`**: Queries the SQLite database and renders data tables/cards.

### 2. Ingestion (`ingestion/`)
- **`pdf_reader.py`**: Utilizes `PyMuPDF` (`fitz`) to extract raw text blocks from PDF documents. Applies basic heuristic cleaning.

### 3. Processing (`processing/`)
- **`chunker.py`**: Splits raw text into manageable chunks using a sliding window approach with overlap to preserve context for the LLM.

### 4. AI Engine (`ai/`)
- **`ollama_manager.py`**: Interfaces with the local Ollama API. Defines system prompts, constructs user prompts from chunks, and enforces JSON output.

### 5. Data Layer (`database/`, `schemas/`)
- **`schemas/`**: Pydantic models defining the expected structure of the extracted data.
- **`sqlite.py`**: Database manager class handling schema creation, CRUD operations, and safe querying.
