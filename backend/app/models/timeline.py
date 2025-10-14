from sqlalchemy import Column, String, Text, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class EventType(PyEnum):
    EVENT = "event"
    CHARACTER_BIRTH = "character-birth"
    CHARACTER_DEATH = "character-death"
    PLOT_MILESTONE = "plot-milestone"
    WORLD_EVENT = "world-event"


class TimelineEvent(Base):
    __tablename__ = "timeline_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    event_date = Column(DateTime(timezone=True), nullable=False)
    event_type = Column(Enum(EventType), nullable=False)
    related_entity_type = Column(String(50), nullable=False)  # 'character', 'event', 'plot', 'chapter'
    related_entity_id = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())