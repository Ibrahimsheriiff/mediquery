from pydantic import BaseModel, Field
from typing import Optional


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=5, max_length=500)


class SourceDocument(BaseModel):
    title: str
    source: str
    pmid: Optional[str] = ""
    year: Optional[str] = ""
    snippet: str


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceDocument]
    question: str


class IngestRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=200)
    max_results: int = Field(default=10, ge=1, le=100)


class StatsResponse(BaseModel):
    document_count: int
    status: str = "ok"