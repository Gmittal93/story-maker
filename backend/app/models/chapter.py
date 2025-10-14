from sqlalchemy import Column, String, Text, Integer, ARRAY, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class ChapterStatus(PyEnum):
    DRAFT = "draft"
    IN_PROGRESS = "in-progress"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class Chapter(Base):
    __tablename__ = "chapters"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    content = Column(Text)
    order_index = Column(Integer, nullable=False)
    parent_chapter_id = Column(UUID(as_uuid=True), ForeignKey("chapters.id"))
    word_count = Column(Integer, default=0)
    status = Column(Enum(ChapterStatus), nullable=False, default=ChapterStatus.DRAFT)
    tags = Column(ARRAY(String), default=[])
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    embedding = Column(Vector(384))

    # Relationships
    parent_chapter = relationship("Chapter", remote_side=[id], back_populates="subchapters")
    subchapters = relationship("Chapter", back_populates="parent_chapter")
    events = relationship("Event", back_populates="chapter")
    chapter_events = relationship("ChapterEvent", back_populates="chapter")


class ChapterEvent(Base):
    __tablename__ = "chapter_events"

    chapter_id = Column(UUID(as_uuid=True), ForeignKey("chapters.id"), primary_key=True)
    event_id = Column(UUID(as_uuid=True), ForeignKey("events.id"), primary_key=True)
    order_in_chapter = Column(Integer)

    # Relationships
    chapter = relationship("Chapter", back_populates="chapter_events")
    event = relationship("Event")