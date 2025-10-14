"""
AI Pydantic schemas
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class AISuggestionRequest(BaseModel):
    """AI suggestion request schema"""
    suggestion_type: str = Field(..., regex="^(character|plot|dialogue|worldbuilding|all)$")
    context: Dict[str, Any] = Field(default_factory=dict)


class AISuggestionResponse(BaseModel):
    """AI suggestion response schema"""
    suggestions: Dict[str, str]
    suggestion_type: str
    ai_provider: str
    context_used: Dict[str, Any]