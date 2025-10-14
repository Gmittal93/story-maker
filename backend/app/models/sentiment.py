"""
Sentiment analysis model
"""

from sqlalchemy import Column, String, Text, DateTime, Float, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from enum import Enum

from app.core.database import Base


class EntityType(str, Enum):
    CHARACTER = "character"
    EVENT = "event"
    CHAPTER = "chapter"
    PLOT = "plot"
    PLACE = "place"


class SentimentAnalysis(Base):
    """Sentiment analysis model"""
    __tablename__ = "sentiment_analysis"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_type = Column(String(20), nullable=False)
    entity_id = Column(UUID(as_uuid=True), nullable=False)
    sentiment_score = Column(Float, nullable=False)  # -1 to 1
    emotional_tone = Column(String(50))
    analysis_text = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('entity_type', 'entity_id', 'created_at', name='uq_sentiment_analysis'),
    )
    
    def __repr__(self):
        return f"<SentimentAnalysis(type={self.entity_type}, entity_id={self.entity_id}, score={self.sentiment_score})>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "entity_type": self.entity_type,
            "entity_id": str(self.entity_id),
            "sentiment_score": self.sentiment_score,
            "emotional_tone": self.emotional_tone,
            "analysis_text": self.analysis_text,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }