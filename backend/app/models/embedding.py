"""
Entity embedding model for semantic search
"""

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, ARRAY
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


class EntityEmbedding(Base):
    """Entity embedding model for semantic search"""
    __tablename__ = "entity_embeddings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_type = Column(String(20), nullable=False)
    entity_id = Column(UUID(as_uuid=True), nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(ARRAY(Float))  # Vector embedding
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('entity_type', 'entity_id', name='uq_entity_embedding'),
    )
    
    def __repr__(self):
        return f"<EntityEmbedding(type={self.entity_type}, entity_id={self.entity_id})>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "entity_type": self.entity_type,
            "entity_id": str(self.entity_id),
            "content": self.content,
            "embedding": self.embedding,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }