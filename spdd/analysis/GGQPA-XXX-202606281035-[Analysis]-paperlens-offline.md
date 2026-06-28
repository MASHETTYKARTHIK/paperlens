# SPDD Analysis: PaperLens Offline

## Original Business Requirement
Project Name

PaperLens (or) ResearchIQ Offline (or) PaperStruct AI

An offline AI-powered research paper analyzer that extracts structured knowledge from academic papers and builds a searchable local knowledge base.

Problem Statement

Researchers and students spend significant time reading lengthy research papers to identify key information such as objectives, methodology, datasets, results, limitations, and future work.

Most existing AI assistants require an internet connection and upload sensitive research documents to cloud services, making them unsuitable for confidential or offline environments.

This project provides an offline-first, CPU-optimized solution that transforms research papers into structured, searchable data entirely on the user's device.

Objective

Convert an unstructured research paper (PDF) into structured information using only local AI.

Instead of this:

50-page PDF

You get:

Title
Authors
Abstract
Keywords
Problem Statement
Methodology
Dataset Used
Algorithms
Results
Limitations
Future Work
References

Everything stored locally.

High-Level Workflow
                PDF Upload
                     │
                     ▼
          Extract PDF Text
                     │
                     ▼
          Clean & Normalize Text
                     │
                     ▼
       Local Small Language Model
                     │
                     ▼
          Structured JSON Output
                     │
          ┌──────────┴──────────┐
          ▼                     ▼
      SQLite Database       Search Index
          │                     │
          └──────────┬──────────┘
                     ▼
             Streamlit Dashboard
Input

Supported

Research Paper PDF
Conference Paper
IEEE papers
Springer papers
ACM papers
arXiv PDFs

Future

DOCX
Scanned PDFs
Images
Processing Pipeline
Step 1

Upload PDF

↓

PyMuPDF

↓

Extract text

Step 2

Normalize

Remove

headers
footers
page numbers
repeated spaces
broken lines
Step 3

Chunk the paper

Instead of sending 20 pages at once

Split into

Abstract

Introduction

Related Work

Methodology

Experiments

Results

Conclusion

Much better for small local models.

Step 4

LLM Extraction

Prompt example

Extract the following fields.

Return ONLY valid JSON.

Fields:

Title

Authors

Institution

Research Domain

Keywords

Problem Statement

Methodology

Dataset

Algorithms

Evaluation Metrics

Results

Limitations

Future Work

References
Step 5

Validate JSON

If invalid

Retry

If still invalid

Report error

Step 6

Store in SQLite

JSON Schema

Example

{
  "paper_id": "001",

  "title": "Attention Is All You Need",

  "authors": [
    "Ashish Vaswani",
    "Noam Shazeer"
  ],

  "institution": [
    "Google Brain"
  ],

  "publication_year": 2017,

  "domain": "Natural Language Processing",

  "keywords": [
    "Transformer",
    "Attention",
    "Neural Networks"
  ],

  "problem_statement":
    "Sequence modeling using recurrence is inefficient.",

  "methodology":
    "Transformer architecture",

  "datasets":[
      "WMT14 English-German"
  ],

  "algorithms":[
      "Transformer"
  ],

  "evaluation_metrics":[
      "BLEU"
  ],

  "results":"State-of-the-art translation accuracy",

  "limitations":"Requires large datasets",

  "future_work":"Scaling Transformer models",

  "summary":"Introduced attention-only architecture."
}
SQLite Tables
Papers
id

title

authors

year

domain

summary

json

created_at
Keywords
paper_id

keyword
Datasets
paper_id

dataset
Algorithms
paper_id

algorithm
UI
Dashboard
Upload Paper

────────────

Paper Preview

────────────

Extracted Metadata

────────────

Summary

────────────

Keywords

────────────

Future Work

────────────

Save
History
Previously Uploaded Papers

Search

Filter

Sort

Open

Delete
Search

Search by

Author

Year

Keyword

Algorithm

Dataset

Domain
Nice Features
Paper Comparison

Upload

Paper A

Paper B

↓

Generate

Common topic

Different methodology

Different datasets

Performance comparison
Knowledge Graph
Transformer

↓

Used by

↓

Paper A

↓

Paper B

↓

Paper C
Local Chat

Ask

Which paper used CIFAR-10?

or

Find papers using reinforcement learning.

Uses

SQLite + optional FAISS.

Export

Export

JSON

CSV

Markdown Summary
Folder Structure
paperlens/

│

├── app.py

├── frontend/

│      dashboard.py

│      upload.py

│      search.py

│      history.py

│

├── ingestion/

│      pdf_reader.py

│      parser.py

│

├── processing/

│      cleaner.py

│      chunker.py

│

├── ai/

│      prompt.py

│      extractor.py

│      validator.py

│

├── database/

│      sqlite.py

│      models.py

│

├── schemas/

│      paper_schema.py

│

├── utils/

│

├── cache/

│

└── tests/
Tech Stack
Component	Tool
Frontend	Streamlit
PDF Parsing	PyMuPDF
OCR (optional)	EasyOCR
Local LLM	Ollama
Model	Qwen2.5:3B / Phi-3 Mini
Database	SQLite
Semantic Search (optional)	FAISS
Language	Python
Deployment	Local / Docker
Why This Fits the Hackathon
Hackathon Requirement	Solution
Offline-first	All processing runs locally; no internet required after setup.
CPU-first	Uses lightweight quantized local models (e.g., Qwen2.5:3B or Phi-3 Mini) through Ollama.
Unstructured → Structured	Converts PDF text into a well-defined JSON schema.
Local Storage	Persists extracted data in SQLite (and optionally FAISS for semantic search).
Resource Efficiency	Chunk-based processing avoids loading entire documents into the model at once.
Data Schema Alignment	Consistent JSON schema for every processed paper.
Extensibility	Can later support scanned PDFs (OCR), audio lectures (Whisper.cpp), or research presentations without redesigning the architecture.

## Domain Concept Identification

#### Existing Concepts (from codebase)
- None (Greenfield project, verified via directory listing which only shows markdown files).

#### New Concepts Required
- Paper: The core entity representing a research paper, containing metadata like title, authors, domain, publication year, etc.
- PDF Document: The raw unstructured input file to be parsed.
- Paper Chunk: Sections of the parsed paper (e.g., Abstract, Introduction, Methodology) to be sent to the LLM.
- Extraction Result: The structured JSON output from the LLM containing parsed fields.
- Metadata Nodes: Individual knowledge components such as Keywords, Datasets, and Algorithms associated with a Paper.

#### Key Business Rules
- All processing must occur offline, using local AI models (privacy requirement).
- Papers must be chunked before LLM processing to avoid overwhelming small local models.
- The system must retry JSON extraction if the output is invalid, and report errors if it repeatedly fails.
- Extracted JSON data must conform strictly to the defined schema before storage.

## Strategic Approach

#### Solution Direction
- The application will be a local Python tool with a Streamlit frontend.
- PyMuPDF will handle PDF parsing, and the text will be normalized before chunking.
- Processing will use Ollama for local LLM inference (e.g., Qwen2.5:3B or Phi-3 Mini) with strict JSON prompts.
- Structured output will be persisted locally in SQLite, with normalized tables for keywords, datasets, and algorithms to support advanced filtering and search.

#### Key Design Decisions
- **LLM Provider Integration**: Use Ollama API -> Recommendation: Simplifies local model management and fits the offline-first requirement perfectly. Use structured outputs or grammar-based constraints to enforce JSON schema.
- **Chunking Strategy**: Semantic/section-based chunking vs token-based -> Recommendation: Attempt semantic section-based chunking (Abstract, Methodology) to maintain context, falling back to overlapping token-based chunking if explicit sections are too large or undetectable.
- **Storage Strategy**: Relational database (SQLite) vs pure JSON store -> Recommendation: SQLite with normalized tables (Keywords, Datasets, Algorithms) to enable efficient multidimensional search and comparisons, as specified in the schema.
- **Error Handling for LLM**: LLMs might produce malformed JSON -> Recommendation: Implement a retry mechanism with Pydantic for validation. If it fails `n` times, save raw output and flag for manual review.

#### Alternatives Considered
- Cloud-based LLMs (e.g., OpenAI API) -> Rejected because the problem statement explicitly requires offline, confidential processing.
- Loading the whole paper at once -> Rejected because local small language models have limited context windows and reasoning capabilities.

## Risk & Gap Analysis

#### Requirement Ambiguities
- **Section Parsing**: The requirement lists "Split into Abstract, Introduction, Related Work..." but it is notoriously difficult to reliably extract these sections from diverse academic PDF formats due to varied layouts.
- **JSON Schema Strictness**: It's unclear how the system handles optional fields or missing data if the paper doesn't explicitly mention datasets or algorithms.
- **Retry Mechanism**: The exact number of retries and the backoff strategy for LLM validation are not specified.

#### Edge Cases
- Papers with complex multi-column layouts, figures, and tables disrupting text flow.
- Scanned PDFs without OCR (though OCR is marked as "optional" or "future").
- Very long papers (e.g., 100+ page survey papers) that might take excessively long to process on CPU.

#### Technical Risks
- **CPU Performance**: Running a 3B parameter model on CPU might be slow, leading to a poor user experience during ingestion. Mitigation direction: Process papers asynchronously in a background thread and show a progress bar in Streamlit.
- **LLM Hallucinations/JSON Formatting**: Small models often struggle with complex JSON schema adherence. Mitigation direction: Use models optimized for function calling or constrained generation (e.g., outline strict system prompts and utilize Ollama's format="json" flag).
- **PDF Extraction Quality**: PyMuPDF can struggle with reading order in complex two-column IEEE/ACM papers. Mitigation direction: Use block-level text extraction to preserve column ordering.

#### Acceptance Criteria Coverage
| AC# | Description | Addressable? | Gaps/Notes |
|-----|-------------|--------------|------------|
| 1 | Extract text from supported PDFs | Yes | IEEE/ACM formats may require complex heuristic parsing |
| 2 | Clean and chunk paper text | Yes | Semantic chunking is a hard technical challenge |
| 3 | Use local small LLM to output valid JSON | Yes | Depends on the strictness of the LLM JSON parser |
| 4 | Store structured data in SQLite | Yes | Normalizing authors arrays into the schema may need a mapping table |
| 5 | Search and filter via Streamlit UI | Yes | |
| 6 | Completely offline processing | Yes | Requires user to have Ollama pre-installed |
