from sqlalchemy import Column, String, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class TagCategory(PyEnum):
    CHARACTER = "character"
    EVENT = "event"
    PLOT = "plot"
    CHAPTER = "chapter"
    PLACE = "place"
    GENERAL = "general"


class Tag(Base):
    __tablename__ = "tags"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False, unique=True)
    color = Column(String(7), nullable=False, default="#3B82F6")
    category = Column(Enum(TagCategory), nullable=False, default=TagCategory.GENERAL)
    created_at = Column(DateTime(timezone=True), server_default=func.now())