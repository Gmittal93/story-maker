from pydantic import BaseModel, Field
from typing import List


class SearchResult(BaseModel):
    id: str
    title: str
    description: str
    entity_type: str
    relevance_score: float = Field(..., ge=0.0, le=1.0)


class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]
    total: int