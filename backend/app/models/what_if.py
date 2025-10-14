from sqlalchemy import Column, String, Text, DateTime, Boolean, Enum, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class TemporalConfidence(PyEnum):
    EXACT = "exact"
    INFERRED = "inferred"
    AMBIGUOUS = "ambiguous"
    RELATIVE = "relative"


class EventType(PyEnum):
    EVENT = "event"
    CHARACTER_BIRTH = "character-birth"
    CHARACTER_DEATH = "character-death"
    PLOT_MILESTONE = "plot-milestone"
    WORLD_EVENT = "world-event"


class WhatIfScenario(Base):
    __tablename__ = "what_if_scenarios"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    base_timeline_id = Column(UUID(as_uuid=True))  # Reference to original timeline
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    events = relationship("WhatIfEvent", back_populates="scenario")


class WhatIfEvent(Base):
    __tablename__ = "what_if_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    scenario_id = Column(UUID(as_uuid=True), ForeignKey("what_if_scenarios.id"), nullable=False)
    original_event_id = Column(UUID(as_uuid=True), ForeignKey("events.id"))
    title = Column(String(255), nullable=False)
    summary = Column(Text)
    description = Column(Text)
    event_type = Column(Enum(EventType), nullable=False)
    absolute_date = Column(DateTime(timezone=True))
    relative_date = Column(Text)
    time_confidence = Column(Enum(TemporalConfidence), nullable=False, default=TemporalConfidence.INFERRED)
    location_id = Column(UUID(as_uuid=True), ForeignKey("places.id"))
    word_count = Column(Integer, default=0)
    importance_score = Column(Float, default=0.0)
    tags = Column(ARRAY(String), default=[])
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    scenario = relationship("WhatIfScenario", back_populates="events")
    original_event = relationship("Event")
    location = relationship("Place")