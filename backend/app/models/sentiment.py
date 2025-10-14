from sqlalchemy import Column, String, Text, DateTime, Enum, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class SentimentType(PyEnum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"


class SentimentAnalysis(Base):
    __tablename__ = "sentiment_analysis"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_type = Column(String(50), nullable=False)  # 'chapter', 'event', 'character_arc'
    entity_id = Column(UUID(as_uuid=True), nullable=False)
    sentiment = Column(Enum(SentimentType), nullable=False)
    confidence = Column(Float, nullable=False)
    analysis_text = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())