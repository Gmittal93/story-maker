from sqlalchemy import Column, String, Text, Integer, ARRAY, DateTime, Enum, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class EventType(PyEnum):
    EVENT = "event"
    CHARACTER_BIRTH = "character-birth"
    CHARACTER_DEATH = "character-death"
    PLOT_MILESTONE = "plot-milestone"
    WORLD_EVENT = "world-event"


class TemporalConfidence(PyEnum):
    EXACT = "exact"
    INFERRED = "inferred"
    AMBIGUOUS = "ambiguous"
    RELATIVE = "relative"


class Event(Base):
    __tablename__ = "events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    summary = Column(Text)
    description = Column(Text)
    event_type = Column(Enum(EventType), nullable=False, default=EventType.EVENT)
    
    # Temporal fields
    absolute_date = Column(DateTime(timezone=True))
    relative_date = Column(Text)  # e.g., "3 years before the Great Fire"
    time_confidence = Column(Enum(TemporalConfidence), nullable=False, default=TemporalConfidence.INFERRED)
    
    # Relationships
    location_id = Column(UUID(as_uuid=True), ForeignKey("places.id"))
    plot_id = Column(UUID(as_uuid=True), ForeignKey("plots.id"))
    chapter_id = Column(UUID(as_uuid=True), ForeignKey("chapters.id"))
    
    # Content
    word_count = Column(Integer, default=0)
    importance_score = Column(Float, default=0.0)
    tags = Column(ARRAY(String), default=[])
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    embedding = Column(Vector(384))

    # Relationships
    location = relationship("Place", back_populates="events")
    plot = relationship("Plot", back_populates="events")
    chapter = relationship("Chapter", back_populates="events")
    participants = relationship("EventParticipant", back_populates="event")


class EventParticipant(Base):
    __tablename__ = "event_participants"

    event_id = Column(UUID(as_uuid=True), ForeignKey("events.id"), primary_key=True)
    character_id = Column(UUID(as_uuid=True), ForeignKey("characters.id"), primary_key=True)
    role = Column(String(100))  # e.g., "witness", "perpetrator", "victim"
    importance = Column(Float, default=0.5)

    # Relationships
    event = relationship("Event", back_populates="participants")
    character = relationship("Character", back_populates="event_participations")