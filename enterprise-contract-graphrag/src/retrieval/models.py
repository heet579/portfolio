from pydantic import BaseModel, Field


class Evidence(BaseModel):
    chunk_id: str
    document_id: str
    title: str
    section_path: list[str] = Field(default_factory=list)
    text: str
    score: float
    source: str


class Answer(BaseModel):
    question: str
    answer: str
    evidence: list[Evidence]
    mode: str
