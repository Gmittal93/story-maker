"""
Character Pydantic schemas
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid


class CharacterBase(BaseModel):
    """Base character schema"""
    name: str = Field(..., min_length=1, max_length=255)
    aliases: Optional[List[str]] = Field(default_factory=list)
    description: Optional[str] = None
    personality_traits: Optional[List[str]] = Field(default_factory=list)
    motivations: Optional[List[str]] = Field(default_factory=list)
    appearance: Optional[str] = None
    background: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class CharacterCreate(CharacterBase):
    """Character creation schema"""
    pass


class CharacterUpdate(BaseModel):
    """Character update schema"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    aliases: Optional[List[str]] = None
    description: Optional[str] = None
    personality_traits: Optional[List[str]] = None
    motivations: Optional[List[str]] = None
    appearance: Optional[str] = None
    background: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class CharacterResponse(CharacterBase):
    """Character response schema"""
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    created_by: Optional[uuid.UUID] = None
    
    class Config:
        from_attributes = True


class CharacterRelationshipBase(BaseModel):
    """Base character relationship schema"""
    character_b_id: uuid.UUID
    relationship_type: str = Field(..., regex="^(family|romantic|friend|enemy|ally|mentor|rival|colleague|other)$")
    description: Optional[str] = None
    intensity: float = Field(0.5, ge=0.0, le=1.0)
    emotional_tone: Optional[str] = Field(None, regex="^(positive|negative|neutral|complex)$")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class CharacterRelationshipCreate(CharacterRelationshipBase):
    """Character relationship creation schema"""
    pass


class CharacterRelationshipResponse(CharacterRelationshipBase):
    """Character relationship response schema"""
    id: uuid.UUID
    character_a_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    created_by: Optional[uuid.UUID] = None
    
    class Config:
        from_attributes = True