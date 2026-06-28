from pydantic import BaseModel, Field, field_validator
from typing import List

class PaperExtractionSchema(BaseModel):
    title: str = Field(default="", description="The title of the research paper")
    filename: str = Field(default="", description="The original filename of the paper if mentioned, else empty")
    authors: List[str] = Field(default_factory=list, description="List of author names")
    year: str = Field(default="", description="The publication year of the paper as a string")
    abstract: str = Field(default="", description="The abstract of the paper")
    summary: str = Field(default="", description="A concise summary of the paper")
    keywords: List[str] = Field(default_factory=list, description="List of keywords relevant to the paper")
    research_domain: str = Field(default="", description="The research domain or field of study")
    methodology: str = Field(default="", description="The methodology used in the research")
    dataset: str = Field(default="", description="The primary dataset used in the paper, or empty string")
    algorithm: str = Field(default="", description="The primary algorithm or method used in the paper, or empty string")
    evaluation_metrics: List[str] = Field(default_factory=list, description="List of evaluation metrics used")
    key_contributions: List[str] = Field(default_factory=list, description="List of key contributions of the paper")

    @field_validator('*', mode='before')
    @classmethod
    def parse_empty(cls, v, info):
        # Convert None to empty values based on expected type to avoid validation errors
        if v is None:
            if info.field_name in ['authors', 'keywords', 'evaluation_metrics', 'key_contributions']:
                return []
            return ""
        return v
