# AI Agents in PaperLens Offline

PaperLens Offline leverages local Language Learning Models (LLMs) to function as specialized agents that extract and structure information from academic papers.

## The Extraction Agent

The core agent in PaperLens is the **Extraction Agent**. Its primary role is to read chunked text from a PDF and output structured JSON conforming to a specific schema.

### How it Works

1. **Text Chunking**: Because research papers can exceed the context window of smaller local models, the text is split into semantic chunks.
2. **Prompting**: The agent is provided with a strict system prompt instructing it to act as an academic research assistant. It is told to extract specific entities (Title, Authors, Abstract, Keywords, Methodology, Results) and to output *only* valid JSON.
3. **Local Inference**: We use Ollama to run the inference locally. This ensures that no data is sent to external APIs.
4. **Validation**: The JSON output is parsed and validated against Pydantic schemas before being stored in the database.

### Supported Models

We recommend using models optimized for instruction following and JSON generation, such as:

- `qwen2.5:3b`
- `llama3`
- `phi3`

### Customizing the Agent

You can customize the extraction behavior by modifying the system prompt located in `ai/ollama_manager.py` or by adding new Pydantic schemas in the `schemas/` directory if you wish to extract different types of data.
