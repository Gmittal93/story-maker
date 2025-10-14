from pydantic import BaseModel, Field
from typing import Dict, Any
import uuid


class AIAnalysisRequest(BaseModel):
    entity_type: str
    entity_id: uuid.UUID
    analysis_type: str
    content: str
    prompt: str


class AIAnalysisResponse(BaseModel):
    entity_type: str
    entity_id: uuid.UUID
    analysis_type: str
    result: Dict[str, Any]
    provider: str