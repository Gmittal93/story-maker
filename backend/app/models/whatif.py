"""
What-if scenario model
"""

from sqlalchemy import Column, String, Text, DateTime, JSON, ForeignKey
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


class WhatIfScenario(Base):
    """What-if scenario model"""
    __tablename__ = "whatif_scenarios"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    base_entity_type = Column(String(20), nullable=False)
    base_entity_id = Column(UUID(as_uuid=True), nullable=False)
    changes = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    created_by = Column(UUID(as_uuid=True))
    metadata = Column(JSON, default=dict)
    
    def __repr__(self):
        return f"<WhatIfScenario(id={self.id}, name='{self.name}')>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "base_entity_type": self.base_entity_type,
            "base_entity_id": str(self.base_entity_id),
            "changes": self.changes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "created_by": str(self.created_by) if self.created_by else None,
            "metadata": self.metadata or {}
        }