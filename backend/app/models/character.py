"""
Character and relationship models
"""

from sqlalchemy import Column, String, Text, ARRAY, DateTime, JSON, ForeignKey, Float, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from enum import Enum

from app.core.database import Base


class RelationshipType(str, Enum):
    FAMILY = "family"
    ROMANTIC = "romantic"
    FRIEND = "friend"
    ENEMY = "enemy"
    ALLY = "ally"
    MENTOR = "mentor"
    RIVAL = "rival"
    COLLEAGUE = "colleague"
    OTHER = "other"


class Character(Base):
    """Character model"""
    __tablename__ = "characters"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True)
    aliases = Column(ARRAY(String), default=list)
    description = Column(Text)
    personality_traits = Column(ARRAY(String), default=list)
    motivations = Column(ARRAY(String), default=list)
    appearance = Column(Text)
    background = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_by = Column(UUID(as_uuid=True))
    metadata = Column(JSON, default=dict)
    
    # Relationships
    relationships_as_a = relationship(
        "CharacterRelationship",
        foreign_keys="CharacterRelationship.character_a_id",
        back_populates="character_a",
        cascade="all, delete-orphan"
    )
    relationships_as_b = relationship(
        "CharacterRelationship",
        foreign_keys="CharacterRelationship.character_b_id",
        back_populates="character_b",
        cascade="all, delete-orphan"
    )
    event_participations = relationship(
        "EventParticipant",
        back_populates="character",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<Character(id={self.id}, name='{self.name}')>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "name": self.name,
            "aliases": self.aliases or [],
            "description": self.description,
            "personality_traits": self.personality_traits or [],
            "motivations": self.motivations or [],
            "appearance": self.appearance,
            "background": self.background,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": str(self.created_by) if self.created_by else None,
            "metadata": self.metadata or {}
        }


class CharacterRelationship(Base):
    """Character relationship model"""
    __tablename__ = "character_relationships"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    character_a_id = Column(UUID(as_uuid=True), ForeignKey("characters.id", ondelete="CASCADE"), nullable=False)
    character_b_id = Column(UUID(as_uuid=True), ForeignKey("characters.id", ondelete="CASCADE"), nullable=False)
    relationship_type = Column(String(50), nullable=False)
    description = Column(Text)
    intensity = Column(Float, default=0.5)  # 0-1 scale
    emotional_tone = Column(String(50))  # positive, negative, neutral, complex
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_by = Column(UUID(as_uuid=True))
    metadata = Column(JSON, default=dict)
    
    # Relationships
    character_a = relationship("Character", foreign_keys=[character_a_id], back_populates="relationships_as_a")
    character_b = relationship("Character", foreign_keys=[character_b_id], back_populates="relationships_as_b")
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('character_a_id', 'character_b_id', 'relationship_type', name='uq_character_relationship'),
    )
    
    def __repr__(self):
        return f"<CharacterRelationship(character_a={self.character_a_id}, character_b={self.character_b_id}, type='{self.relationship_type}')>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "character_a_id": str(self.character_a_id),
            "character_b_id": str(self.character_b_id),
            "relationship_type": self.relationship_type,
            "description": self.description,
            "intensity": self.intensity,
            "emotional_tone": self.emotional_tone,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": str(self.created_by) if self.created_by else None,
            "metadata": self.metadata or {}
        }