from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum
import uuid


class EventType(str, Enum):
    EVENT = "event"
    CHARACTER_BIRTH = "character-birth"
    CHARACTER_DEATH = "character-death"
    PLOT_MILESTONE = "plot-milestone"
    WORLD_EVENT = "world-event"


class TemporalConfidence(str, Enum):
    EXACT = "exact"
    INFERRED = "inferred"
    AMBIGUOUS = "ambiguous"
    RELATIVE = "relative"


class EventBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    summary: Optional[str] = None
    description: Optional[str] = None
    event_type: EventType = EventType.EVENT
    absolute_date: Optional[datetime] = None
    relative_date: Optional[str] = None
    time_confidence: TemporalConfidence = TemporalConfidence.INFERRED
    location_id: Optional[uuid.UUID] = None
    plot_id: Optional[uuid.UUID] = None
    chapter_id: Optional[uuid.UUID] = None
    word_count: int = Field(0, ge=0)
    importance_score: float = Field(0.0, ge=0.0, le=1.0)
    tags: List[str] = Field(default_factory=list)


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    summary: Optional[str] = None
    description: Optional[str] = None
    event_type: Optional[EventType] = None
    absolute_date: Optional[datetime] = None
    relative_date: Optional[str] = None
    time_confidence: Optional[TemporalConfidence] = None
    location_id: Optional[uuid.UUID] = None
    plot_id: Optional[uuid.UUID] = None
    chapter_id: Optional[uuid.UUID] = None
    word_count: Optional[int] = Field(None, ge=0)
    importance_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    tags: Optional[List[str]] = None


class EventResponse(EventBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class EventParticipantBase(BaseModel):
    character_id: uuid.UUID
    role: Optional[str] = None
    importance: float = Field(0.5, ge=0.0, le=1.0)


class EventParticipantCreate(EventParticipantBase):
    pass


class EventParticipantResponse(EventParticipantBase):
    event_id: uuid.UUID

    class Config:
        from_attributes = True