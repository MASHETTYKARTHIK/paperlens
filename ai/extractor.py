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

    def extract_metadata(self, text: str) -> Dict[str, Any]:
        """
        Extract structured JSON from text using Ollama.
        """
        system_prompt = (
            "You are an expert academic research assistant.\n"
            "Your task is to extract structured information from the provided research paper text and output ONLY valid JSON.\n"
            "CRITICAL RULES:\n"
            "- Return ONLY valid JSON.\n"
            "- Never return markdown (do NOT wrap in ```json).\n"
            "- Never explain anything.\n"
            "- Never omit fields.\n"
            "- If information cannot be found, return \"\" for strings and [] for arrays.\n"
            "- If any value cannot be extracted, return an empty value instead of removing the field."
        )
        
        example_json = {
            "title": "",
            "filename": "",
            "authors": [],
            "year": "",
            "abstract": "",
            "summary": "",
            "keywords": [],
            "research_domain": "",
            "methodology": "",
            "dataset": "",
            "algorithm": "",
            "evaluation_metrics": [],
            "key_contributions": []
        }
        
        user_prompt = f"""
        Extract the required fields from the research paper text below.
        Your response MUST be a single JSON object with EXACTLY the keys shown in the example.
        
        Example Output Format:
        {json.dumps(example_json, indent=2)}
        
        Research Paper Text:
        ---
        {text[:12000]} 
        ---
        """
        
        max_retries = 3
        last_error = ""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        for attempt in range(max_retries):
            try:
                response = ollama.chat(
                    model=self.model_name,
                    messages=messages,
                    format="json"  # Enforce JSON output in Ollama
                )
                
                output_content = response['message']['content']
                
                # Parse JSON
                parsed_json = json.loads(output_content)
                
                # Validate with Pydantic
                validated_data = PaperExtractionSchema(**parsed_json)
                return validated_data.model_dump()
                
            except json.JSONDecodeError as e:
                last_error = f"JSON Parse Error: {e}. Ensure output is raw JSON with no markdown."
            except ValidationError as e:
                last_error = f"Schema Validation Error: {e}. Ensure ALL fields are present and types are correct."
            except Exception as e:
                last_error = f"Ollama API Error: {e}"
                
            # If we failed, append the error to messages to correct the LLM on the next try
            messages.append({"role": "assistant", "content": output_content if 'output_content' in locals() else "{}"})
            messages.append({"role": "user", "content": f"Your last response failed with: {last_error}\nFix the error and return ONLY valid JSON matching the exact schema."})
                
        raise ExtractionError(f"Failed after {max_retries} attempts. Last error: {last_error}")
