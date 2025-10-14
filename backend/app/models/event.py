"""
Event and timeline models
"""

from sqlalchemy import Column, String, Text, DateTime, JSON, ForeignKey, Float, Integer, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from enum import Enum

from app.core.database import Base


class TimeConfidence(str, Enum):
    EXACT = "exact"
    INFERRED = "inferred"
    AMBIGUOUS = "ambiguous"


class Event(Base):
    """Event model - TimescaleDB hypertable"""
    __tablename__ = "events"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False, index=True)
    summary = Column(Text)
    description = Column(Text)
    event_time = Column(DateTime(timezone=True), index=True)
    relative_time = Column(Text)  # e.g., "3 days after Event X", "before Chapter 5"
    time_confidence = Column(String(20), default=TimeConfidence.INFERRED)
    importance_score = Column(Float, default=0.5)
    word_count = Column(Integer, default=0)
    location_id = Column(UUID(as_uuid=True), ForeignKey("places.id"))
    plot_id = Column(UUID(as_uuid=True), ForeignKey("plots.id"))
    chapter_id = Column(UUID(as_uuid=True), ForeignKey("chapters.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_by = Column(UUID(as_uuid=True))
    metadata = Column(JSON, default=dict)
    
    # Relationships
    location = relationship("Place", back_populates="events")
    plot = relationship("Plot", back_populates="events")
    chapter = relationship("Chapter", back_populates="events")
    participants = relationship("EventParticipant", back_populates="event", cascade="all, delete-orphan")
    tags = relationship("EventTag", back_populates="event", cascade="all, delete-orphan")
    timeline_relationships_as_a = relationship(
        "TimelineRelationship",
        foreign_keys="TimelineRelationship.event_a_id",
        back_populates="event_a",
        cascade="all, delete-orphan"
    )
    timeline_relationships_as_b = relationship(
        "TimelineRelationship",
        foreign_keys="TimelineRelationship.event_b_id",
        back_populates="event_b",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<Event(id={self.id}, title='{self.title}')>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "title": self.title,
            "summary": self.summary,
            "description": self.description,
            "event_time": self.event_time.isoformat() if self.event_time else None,
            "relative_time": self.relative_time,
            "time_confidence": self.time_confidence,
            "importance_score": self.importance_score,
            "word_count": self.word_count,
            "location_id": str(self.location_id) if self.location_id else None,
            "plot_id": str(self.plot_id) if self.plot_id else None,
            "chapter_id": str(self.chapter_id) if self.chapter_id else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": str(self.created_by) if self.created_by else None,
            "metadata": self.metadata or {}
        }


class EventParticipant(Base):
    """Event participant model (many-to-many)"""
    __tablename__ = "event_participants"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(UUID(as_uuid=True), ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    character_id = Column(UUID(as_uuid=True), ForeignKey("characters.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(100))  # protagonist, antagonist, witness, etc.
    importance = Column(Float, default=0.5)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    event = relationship("Event", back_populates="participants")
    character = relationship("Character", back_populates="event_participations")
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('event_id', 'character_id', name='uq_event_participant'),
    )
    
    def __repr__(self):
        return f"<EventParticipant(event={self.event_id}, character={self.character_id}, role='{self.role}')>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "event_id": str(self.event_id),
            "character_id": str(self.character_id),
            "role": self.role,
            "importance": self.importance,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class EventTag(Base):
    """Event tag model"""
    __tablename__ = "event_tags"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(UUID(as_uuid=True), ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    tag = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    event = relationship("Event", back_populates="tags")
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('event_id', 'tag', name='uq_event_tag'),
    )
    
    def __repr__(self):
        return f"<EventTag(event={self.event_id}, tag='{self.tag}')>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "event_id": str(self.event_id),
            "tag": self.tag,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class TimelineRelationship(Base):
    """Timeline relationship model"""
    __tablename__ = "timeline_relationships"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_a_id = Column(UUID(as_uuid=True), ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    event_b_id = Column(UUID(as_uuid=True), ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    relationship_type = Column(String(50), nullable=False)  # before, after, simultaneous, during
    confidence = Column(Float, default=0.5)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    event_a = relationship("Event", foreign_keys=[event_a_id], back_populates="timeline_relationships_as_a")
    event_b = relationship("Event", foreign_keys=[event_b_id], back_populates="timeline_relationships_as_b")
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('event_a_id', 'event_b_id', 'relationship_type', name='uq_timeline_relationship'),
    )
    
    def __repr__(self):
        return f"<TimelineRelationship(event_a={self.event_a_id}, event_b={self.event_b_id}, type='{self.relationship_type}')>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "event_a_id": str(self.event_a_id),
            "event_b_id": str(self.event_b_id),
            "relationship_type": self.relationship_type,
            "confidence": self.confidence,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }