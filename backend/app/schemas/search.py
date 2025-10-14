"""
Search Pydantic schemas
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class SearchRequest(BaseModel):
    """Search request schema"""
    query: str = Field(..., min_length=1)
    entity_types: Optional[List[str]] = Field(None, description="Types of entities to search")
    similarity_threshold: Optional[float] = Field(0.7, ge=0.0, le=1.0)
    limit: Optional[int] = Field(10, ge=1, le=100)


class SearchResponse(BaseModel):
    """Search response schema"""
    entity_type: str
    entity_id: str
    title: str
    content: str
    similarity_score: float
    metadata: Dict[str, Any] = Field(default_factory=dict)