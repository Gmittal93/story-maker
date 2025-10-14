"""
Chapter and subsection models
"""

from sqlalchemy import Column, String, Text, DateTime, JSON, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.core.database import Base


class Chapter(Base):
    """Chapter model"""
    __tablename__ = "chapters"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    order_index = Column(Integer, nullable=False, index=True)
    summary = Column(Text)
    draft_text = Column(Text)
    word_count = Column(Integer, default=0)
    plot_id = Column(UUID(as_uuid=True), ForeignKey("plots.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_by = Column(UUID(as_uuid=True))
    metadata = Column(JSON, default=dict)
    
    # Relationships
    plot = relationship("Plot", back_populates="chapters")
    subsections = relationship("Subsection", back_populates="chapter", cascade="all, delete-orphan", order_by="Subsection.order_index")
    events = relationship("Event", back_populates="chapter", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Chapter(id={self.id}, title='{self.title}', order={self.order_index})>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "title": self.title,
            "order_index": self.order_index,
            "summary": self.summary,
            "draft_text": self.draft_text,
            "word_count": self.word_count,
            "plot_id": str(self.plot_id) if self.plot_id else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": str(self.created_by) if self.created_by else None,
            "metadata": self.metadata or {}
        }


class Subsection(Base):
    """Subsection model"""
    __tablename__ = "subsections"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255))
    order_index = Column(Integer, nullable=False)
    summary = Column(Text)
    draft_text = Column(Text)
    word_count = Column(Integer, default=0)
    chapter_id = Column(UUID(as_uuid=True), ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_by = Column(UUID(as_uuid=True))
    metadata = Column(JSON, default=dict)
    
    # Relationships
    chapter = relationship("Chapter", back_populates="subsections")
    
    def __repr__(self):
        return f"<Subsection(id={self.id}, title='{self.title}', order={self.order_index})>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "title": self.title,
            "order_index": self.order_index,
            "summary": self.summary,
            "draft_text": self.draft_text,
            "word_count": self.word_count,
            "chapter_id": str(self.chapter_id),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": str(self.created_by) if self.created_by else None,
            "metadata": self.metadata or {}
        }