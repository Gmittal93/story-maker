from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid


class EventType(str, Enum):
    EVENT = "event"
    CHARACTER_BIRTH = "character-birth"
    CHARACTER_DEATH = "character-death"
    PLOT_MILESTONE = "plot-milestone"
    WORLD_EVENT = "world-event"


class TimelineEventResponse(BaseModel):
    id: uuid.UUID
    title: str
    description: Optional[str] = None
    event_date: datetime
    event_type: EventType
    related_entity_type: str
    related_entity_id: uuid.UUID
    created_at: datetime

    class Config:
        from_attributes = True