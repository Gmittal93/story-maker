from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum
import uuid


class CharacterRole(str, Enum):
    PROTAGONIST = "protagonist"
    ANTAGONIST = "antagonist"
    SUPPORTING = "supporting"
    MINOR = "minor"
    NARRATOR = "narrator"


class RelationshipType(str, Enum):
    FAMILY = "family"
    ROMANTIC = "romantic"
    FRIENDSHIP = "friendship"
    ENEMY = "enemy"
    MENTOR = "mentor"
    COLLEAGUE = "colleague"
    RIVAL = "rival"
    OTHER = "other"


class SentimentType(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"


class CharacterBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    aliases: List[str] = Field(default_factory=list)
    description: Optional[str] = None
    age: Optional[int] = Field(None, ge=0, le=1000)
    role: CharacterRole = CharacterRole.SUPPORTING
    appearance: Optional[str] = None
    personality: Optional[str] = None
    background: Optional[str] = None
    motivations: Optional[str] = None
    goals: Optional[str] = None
    fears: Optional[str] = None
    secrets: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class CharacterCreate(CharacterBase):
    pass


class CharacterUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    aliases: Optional[List[str]] = None
    description: Optional[str] = None
    age: Optional[int] = Field(None, ge=0, le=1000)
    role: Optional[CharacterRole] = None
    appearance: Optional[str] = None
    personality: Optional[str] = None
    background: Optional[str] = None
    motivations: Optional[str] = None
    goals: Optional[str] = None
    fears: Optional[str] = None
    secrets: Optional[str] = None
    tags: Optional[List[str]] = None


class CharacterResponse(CharacterBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CharacterRelationshipBase(BaseModel):
    character_b_id: uuid.UUID
    relationship_type: RelationshipType
    description: Optional[str] = None
    intensity: float = Field(0.5, ge=0.0, le=1.0)
    sentiment: SentimentType = SentimentType.NEUTRAL
    is_reciprocal: bool = True


class CharacterRelationshipCreate(CharacterRelationshipBase):
    pass


class CharacterRelationshipResponse(CharacterRelationshipBase):
    id: uuid.UUID
    character_a_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True