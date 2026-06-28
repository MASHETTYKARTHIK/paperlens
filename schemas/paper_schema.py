from pydantic import BaseModel, Field, field_validator
from typing import List, Optional

class PaperExtractionSchema(BaseModel):
    title: str = Field(description="The title of the research paper")
    authors: List[str] = Field(default_factory=list, description="List of author names")
    year: int = Field(default=0, description="The publication year of the paper, if available, otherwise 0")
    domain: str = Field(default="Unknown", description="The research domain or field of study")
    summary: str = Field(description="A concise summary or abstract of the paper")
    keywords: List[str] = Field(default_factory=list, description="List of keywords relevant to the paper")
    datasets: List[str] = Field(default_factory=list, description="List of datasets used in the paper")
    algorithms: List[str] = Field(default_factory=list, description="List of algorithms or methods used in the paper")
    problem_statement: str = Field(default="", description="The main problem statement addressed by the paper")
    methodology: str = Field(default="", description="The methodology used in the research")
    results: str = Field(default="", description="The main results of the paper")
    limitations: str = Field(default="", description="Any limitations mentioned in the paper")
    future_work: str = Field(default="", description="Future work suggested by the paper")

    @field_validator('year', mode='before')
    @classmethod
    def parse_year(cls, v):
        if v == "" or v is None:
            return 0
        try:
            return int(v)
        except ValueError:
            return 0
