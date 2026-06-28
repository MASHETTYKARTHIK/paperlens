# PaperLens Offline Constitution

## 1. Core Principles

- **Offline First:** The application MUST function entirely without an internet connection after the initial setup. No data should be transmitted to external servers.
- **Privacy by Design:** User data (PDFs, parsed text, database) remains locally on the machine.
- **CPU Optimization:** Given the offline constraints, processing and inference should be optimized for CPU execution, allowing for accessibility on standard laptops.
- **Extensibility:** The architecture should allow for easy integration of new local LLM models and additional parsing features.

## 2. Technical Standards

- **Language:** Python 3.10+
- **Frontend:** Streamlit
- **Database:** SQLite
- **LLM Engine:** Ollama
- **Type Checking:** All new Python code must be statically typed (checked with `mypy`).
- **Formatting:** `black` and `ruff` enforce code style.

## 3. Communication and AI Agent Interaction

- AI Agents must have strict system prompts to prevent hallucination.
- Output from LLMs MUST be validated using Pydantic schemas before being processed or stored.
- Error handling should be graceful, especially during LLM inference timeouts or malformed JSON generation.
