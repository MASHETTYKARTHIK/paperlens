import ollama
import json
from typing import List, Dict, Any
from pydantic import ValidationError
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from schemas.paper_schema import PaperExtractionSchema

class ExtractionError(Exception):
    pass

class LLMExtractor:
    def __init__(self, model_name: str = "qwen2.5:3b"):
        self.model_name = model_name

    def extract_metadata(self, chunks: List[str]) -> Dict[str, Any]:
        """
        Extract structured JSON from text chunks using Ollama.
        Iterates over chunks and attempts to build a comprehensive schema.
        """
        
        # We will extract from the first chunk (usually Abstract/Intro) which contains 
        # most of the metadata. For a full production system, we'd use a map-reduce 
        # approach across all chunks. For this prototype, we'll combine the first 
        # few chunks if they aren't too long, to get Title, Authors, and main concepts.
        
        combined_text = "\n\n".join(chunks[:3]) # Limit to first 3 chunks to avoid context window explosion
        
        system_prompt = (
            "You are an expert academic research assistant. Your task is to extract "
            "structured information from the provided research paper text and output ONLY valid JSON. "
            "Do not output markdown, explanations, or any text other than the JSON object."
        )
        
        schema_json = PaperExtractionSchema.model_json_schema()
        
        user_prompt = f"""
        Extract the following fields from the research paper text.
        Your response MUST be a JSON object conforming to this schema:
        
        {json.dumps(schema_json, indent=2)}
        
        Research Paper Text:
        ---
        {combined_text[:6000]} 
        ---
        """
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = ollama.chat(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    format="json"  # Enforce JSON output in Ollama
                )
                
                output_content = response['message']['content']
                
                # Parse JSON
                parsed_json = json.loads(output_content)
                
                # Validate with Pydantic
                validated_data = PaperExtractionSchema(**parsed_json)
                
                return validated_data.model_dump()
                
            except json.JSONDecodeError as e:
                if attempt == max_retries - 1:
                    raise ExtractionError(f"Failed to parse JSON after {max_retries} attempts: {e}")
            except ValidationError as e:
                if attempt == max_retries - 1:
                    raise ExtractionError(f"LLM output did not match schema after {max_retries} attempts: {e}")
            except Exception as e:
                raise ExtractionError(f"Ollama API error: {e}")
                
        raise ExtractionError("Unknown extraction failure")
