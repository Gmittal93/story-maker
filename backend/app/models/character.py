from sqlalchemy import Column, String, Text, Integer, ARRAY, DateTime, Enum, Float
from sqlalchemy.dialects.postgresql import UUID, INET
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class CharacterRole(PyEnum):
    PROTAGONIST = "protagonist"
    ANTAGONIST = "antagonist"
    SUPPORTING = "supporting"
    MINOR = "minor"
    NARRATOR = "narrator"


class RelationshipType(PyEnum):
    FAMILY = "family"
    ROMANTIC = "romantic"
    FRIENDSHIP = "friendship"
    ENEMY = "enemy"
    MENTOR = "mentor"
    COLLEAGUE = "colleague"
    RIVAL = "rival"
    OTHER = "other"


class SentimentType(PyEnum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"


class Character(Base):
    __tablename__ = "characters"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    aliases = Column(ARRAY(String), default=[])
    description = Column(Text)
    age = Column(Integer)
    role = Column(Enum(CharacterRole), nullable=False, default=CharacterRole.SUPPORTING)
    appearance = Column(Text)
    personality = Column(Text)
    background = Column(Text)
    motivations = Column(Text)
    goals = Column(Text)
    fears = Column(Text)
    secrets = Column(Text)
    tags = Column(ARRAY(String), default=[])
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    embedding = Column(Vector(384))

    # Relationships
    relationships_as_a = relationship(
        "CharacterRelationship",
        foreign_keys="CharacterRelationship.character_a_id",
        back_populates="character_a"
    )
    relationships_as_b = relationship(
        "CharacterRelationship", 
        foreign_keys="CharacterRelationship.character_b_id",
        back_populates="character_b"
    )
    event_participations = relationship("EventParticipant", back_populates="character")
    plot_participations = relationship("PlotCharacter", back_populates="character")


class CharacterRelationship(Base):
    __tablename__ = "character_relationships"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    character_a_id = Column(UUID(as_uuid=True), nullable=False)
    character_b_id = Column(UUID(as_uuid=True), nullable=False)
    relationship_type = Column(Enum(RelationshipType), nullable=False)
    description = Column(Text)
    intensity = Column(Float, default=0.5)  # 0.0 to 1.0
    sentiment = Column(Enum(SentimentType), nullable=False, default=SentimentType.NEUTRAL)
    is_reciprocal = Column(String, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    character_a = relationship("Character", foreign_keys=[character_a_id], back_populates="relationships_as_a")
    character_b = relationship("Character", foreign_keys=[character_b_id], back_populates="relationships_as_b")