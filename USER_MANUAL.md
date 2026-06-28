# PaperLens Offline User Manual

Welcome to PaperLens Offline! This manual will guide you through setting up and using the application to extract structured data from academic research papers entirely locally.

## Prerequisites

- **Python 3.10+** installed on your system.
- **Ollama** installed and running. [Download Ollama](https://ollama.com/).
- At least one model pulled in Ollama (e.g., `ollama pull qwen2.5:3b` or `ollama pull llama3`).

## Installation

1. Clone or download this repository.
2. Navigate to the project directory in your terminal.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

Start the Streamlit dashboard by running:

```bash
streamlit run app.py
```

This will open a local web server (typically at `http://localhost:8501`) in your default web browser.

## Navigating the Interface

### Sidebar Configuration

- **Theme Toggle**: Switch between Light and Dark mode.
- **Model Selection**: Select the local LLM you want to use from the "Installed Ollama Models" dropdown. You can click "Refresh Models" if you recently pulled a new model.
- **Navigation**: Switch between "Upload Paper" and "Search Library".

### Upload Paper

1. Go to the **Upload Paper** tab.
2. Drag and drop a PDF file into the upload area or click to browse your files.
3. Once the PDF is uploaded, the system will extract the text.
4. Click **Extract Structured Data** to process the text using the selected Ollama model.
5. The extracted JSON data (Title, Authors, Abstract, Keywords, Methodology, Results) will be displayed and saved to your local database.

### Search Library

1. Go to the **Search Library** tab.
2. You will see a list of all papers you've processed.
3. Use the search bar to find papers by title, authors, or keywords.
4. You can view the structured details of each paper directly in the dashboard.

## Database Management

All extracted data is stored in `paperlens.db` (a SQLite database) in the root directory. You can delete this file if you wish to reset your library.

## Troubleshooting

- **Ollama Not Running**: Ensure the Ollama app is open and running in the background.
- **No Models Found**: Open a terminal and run `ollama pull llama3` to download a model.
- **High Memory Usage**: If processing large PDFs causes issues, try closing other applications or using a smaller model (e.g., a 3B parameter model).
