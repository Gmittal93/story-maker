"""
Event Pydantic schemas
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid


class EventBase(BaseModel):
    """Base event schema"""
    title: str = Field(..., min_length=1, max_length=255)
    summary: Optional[str] = None
    description: Optional[str] = None
    event_time: Optional[datetime] = None
    relative_time: Optional[str] = None
    time_confidence: str = Field("inferred", regex="^(exact|inferred|ambiguous)$")
    importance_score: float = Field(0.5, ge=0.0, le=1.0)
    word_count: int = Field(0, ge=0)
    location_id: Optional[uuid.UUID] = None
    plot_id: Optional[uuid.UUID] = None
    chapter_id: Optional[uuid.UUID] = None
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class EventCreate(EventBase):
    """Event creation schema"""
    pass


class EventUpdate(BaseModel):
    """Event update schema"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    summary: Optional[str] = None
    description: Optional[str] = None
    event_time: Optional[datetime] = None
    relative_time: Optional[str] = None
    time_confidence: Optional[str] = Field(None, regex="^(exact|inferred|ambiguous)$")
    importance_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    word_count: Optional[int] = Field(None, ge=0)
    location_id: Optional[uuid.UUID] = None
    plot_id: Optional[uuid.UUID] = None
    chapter_id: Optional[uuid.UUID] = None
    metadata: Optional[Dict[str, Any]] = None


class EventResponse(EventBase):
    """Event response schema"""
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    created_by: Optional[uuid.UUID] = None
    
    class Config:
        from_attributes = True


class EventParticipantCreate(BaseModel):
    """Event participant creation schema"""
    character_id: uuid.UUID
    role: Optional[str] = None
    importance: float = Field(0.5, ge=0.0, le=1.0)


class EventTagCreate(BaseModel):
    """Event tag creation schema"""
    tag: str = Field(..., min_length=1, max_length=100)