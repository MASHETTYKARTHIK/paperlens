# PaperLens Offline PDF Analyzer

## Requirements
Implement an offline-first research paper analyzer that extracts structured knowledge from academic PDFs using local LLMs and provides a Streamlit dashboard for searching and visualizing the extracted metadata.

## Entities
```mermaid
classDiagram
direction TB

class Paper {
    +String id
    +String title
    +List~String~ authors
    +int year
    +String domain
    +String summary
    +String jsonContent
    +DateTime createdAt
}

class Keyword {
    +String paperId
    +String keyword
}

class Dataset {
    +String paperId
    +String datasetName
}

class Algorithm {
    +String paperId
    +String algorithmName
}

Paper "1" -- "N" Keyword : has
Paper "1" -- "N" Dataset : has
Paper "1" -- "N" Algorithm : has
```

## Approach
1. Extraction Pipeline:
   - Use PyMuPDF to extract and normalize text from uploaded PDF files.
   - Implement semantic chunking to split text into coherent sections for the LLM.
   - Use Ollama API to run local lightweight LLMs (like Qwen2.5:3B) with strict JSON prompts.

2. Data Storage:
   - Use SQLite for offline data persistence.
   - Normalize the extracted JSON into relational tables (Papers, Keywords, Datasets, Algorithms) to enable efficient multidimensional search.

3. Frontend Dashboard:
   - Build a Streamlit application with distinct pages/sections: Upload, Preview, Extracted Metadata, Search, and History.
   - Use Streamlit components to display the extracted JSON and visualize relationships.

## Structure
### Dependencies
1. Streamlit App depends on PipelineManager and DatabaseManager.
2. PipelineManager depends on PDFExtractor, TextChunker, and LLMExtractor.
3. LLMExtractor depends on Ollama Client and Pydantic validator.
4. DatabaseManager manages SQLite connection and schema definitions.

### Layered Architecture
1. UI Layer (Streamlit): Handles user interaction, file uploads, and data visualization.
2. Orchestration Layer (PipelineManager): Coordinates the extraction flow from PDF to Database.
3. Processing Layer: Handles specific tasks (PDF Extraction, Chunking, LLM Inference, Validation).
4. Data Access Layer (DatabaseManager): Handles SQLite CRUD operations.

## Operations
### Create DatabaseManager
1. Responsibility: Manage SQLite connection and schema initialization.
2. Attributes:
   - dbPath: str - Path to the SQLite database file.
3. Methods:
   - initializeSchema(): void
     - Logic: Create tables for Papers, Keywords, Datasets, and Algorithms if they don't exist.
   - savePaper(paperData: dict): str
     - Logic: Insert paper details, extract nested arrays (keywords, datasets, algorithms), and insert into respective tables. Return paper ID.
   - searchPapers(query: dict): List[dict]
     - Logic: Perform SQL queries based on provided filters.

### Implement PDFExtractor & TextChunker
1. Responsibility: Extract text from PDFs and split it into sections.
2. Core Methods:
   - extractText(filePath: str): str
     - Business Logic: Use PyMuPDF (fitz) to read text blocks, removing headers/footers based on position/regex.
   - chunkText(text: str): List[str]
     - Business Logic: Attempt semantic splitting by headings (Abstract, Introduction), fallback to overlapping text blocks of ~1000 words.

### Implement LLMExtractor
1. Responsibility: Call Ollama API to extract structured JSON from chunks.
2. Core Methods:
   - extractMetadata(chunks: List[str]): dict
     - Logic: Iterate over chunks, prompt the local model for specific fields, collect results.
     - Exception Handling: Retry 3 times if JSON parsing fails, then raise ExtractionError.

### Create Streamlit Application
1. Responsibility: Main UI entry point.
2. Core Methods:
   - renderUploadSection(): void
     - Logic: File uploader, trigger PipelineManager, display progress.
   - renderSearchSection(): void
     - Logic: Filter inputs, call DatabaseManager, display results in a table.

## Norms
1. Code Structure: Organize Python files by layer (e.g., `app.py`, `database.py`, `extraction.py`).
2. Error Handling: Define custom exceptions like `ExtractionError` and `DatabaseError`.
3. Validation: Use Pydantic models to define the expected JSON schema and validate LLM outputs.
4. Logging: Use Python's built-in `logging` module to log extraction progress and errors.

## Safeguards
1. Functional Constraints: Must run entirely offline without API keys (except local Ollama URL).
2. Data Constraints: Extracted JSON must match the defined schema before saving to SQLite.
3. Error Handling Constraints: LLM failures must not crash the application; they should be caught and reported in the UI.
4. Performance Constraints: Async processing or background threads should be used for LLM inference to keep Streamlit responsive.
