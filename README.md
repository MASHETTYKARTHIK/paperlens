# PaperLens Offline (PaperStruct AI)

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Checked with mypy](https://www.mypy-lang.org/static/mypy_badge.svg)](https://mypy-lang.org/)
[![GitLab CI](https://img.shields.io/badge/GitLab-CI-orange)](.gitlab-ci.yml)

An offline AI-powered research paper analyzer that extracts structured knowledge from academic papers and builds a searchable local knowledge base.

## 📚 Documentation

- [User Manual](USER_MANUAL.md) - How to run and use the application
- [Agents Architecture](AGENTS.md) - Details on local LLM usage
- [Contributing](CONTRIBUTING.md) - How to contribute to this repository
- [Code of Conduct](CODE_OF_CONDUCT.md) - Community guidelines
- [Security](SECURITY.md) - Security policies and reporting
- [Changelog](CHANGELOG.md) - Version history


## 🚀 Overview

Researchers and students spend significant time reading lengthy research papers to identify key information such as objectives, methodology, datasets, results, limitations, and future work. Most existing AI assistants require an internet connection and upload sensitive research documents to cloud services, making them unsuitable for confidential or offline environments.

PaperLens provides an **offline-first, CPU-optimized solution** that transforms research papers into structured, searchable data entirely on the user's local device.

## 🎯 Features

*   **100% Offline Processing**: Ensures complete data privacy; no internet connection required after initial setup.
*   **Intelligent PDF Extraction**: Uses PyMuPDF to extract and normalize text from academic PDFs (IEEE, ACM, Springer, arXiv).
*   **Semantic Chunking**: Intelligently chunks paper sections (Abstract, Introduction, Methodology) for optimal LLM context windows.
*   **Local LLM Inference**: Leverages lightweight, local language models (like Qwen2.5:3B or Phi-3 Mini) via Ollama to generate strict JSON outputs.
*   **Structured Metadata Storage**: Persists extracted JSON data into normalized SQLite tables (Keywords, Datasets, Algorithms) for efficient multidimensional searching.
*   **Interactive Dashboard**: A Streamlit frontend to upload papers, preview extractions, and search/filter across your local knowledge base.

## 🛠️ Tech Stack

*   **Frontend**: Streamlit
*   **PDF Parsing**: PyMuPDF (`fitz`)
*   **Local LLM**: Ollama
*   **Database**: SQLite
*   **Language**: Python 3.10+

## ⚙️ How It Works

1.  **Upload PDF**: The user uploads an academic PDF via the Streamlit UI.
2.  **Extract & Clean**: The system extracts text blocks and normalizes them, removing irrelevant headers/footers.
3.  **Chunk**: Text is split into coherent semantic sections to avoid overwhelming the local model.
4.  **Extract (LLM)**: An Ollama-powered local model processes the chunks with strict prompts to output structured JSON (Title, Authors, Methodology, Results, Datasets, etc.).
5.  **Validate & Store**: The JSON is validated against a Pydantic schema and saved relationally in SQLite.
6.  **Search & Visualize**: Users can explore their library, filter by domain/year/algorithm, and compare papers.

## 📁 Project Structure

```
paperlens/
├── app.py                  # Main Streamlit UI entry point
├── frontend/               # UI components (dashboard, upload, search, history)
├── ingestion/              # PDF reading and text extraction
├── processing/             # Text cleaning and semantic chunking
├── ai/                     # Ollama integration, prompting, and JSON validation
├── database/               # SQLite connection and schema management
├── schemas/                # Pydantic schemas for structured output
└── requirements.txt
```

## 🚀 Getting Started

### Prerequisites

*   Python 3.10 or higher
*   [Ollama](https://ollama.com/) installed and running locally.
*   A compatible local LLM pulled via Ollama (e.g., `ollama run qwen2.5:3b`).

### Installation

1.  Clone the repository:
    ```bash
    git clone <your-repo-url>
    cd <your-repo-name>
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

3.  Run the application:
    ```bash
    streamlit run app.py
    ```

## 💡 Future Enhancements

*   **Semantic Search**: Integrate FAISS for embedding-based vector search.
*   **OCR Support**: Add EasyOCR to support scanned PDFs and images.
*   **Knowledge Graph**: Visualize relationships between papers based on shared datasets, algorithms, and citations.
