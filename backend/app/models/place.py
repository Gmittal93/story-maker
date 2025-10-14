from sqlalchemy import Column, String, Text, ARRAY, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
import uuid

from app.core.database import Base


class Place(Base):
    __tablename__ = "places"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    category = Column(String(100))
    description = Column(Text)
    geography = Column(Text)
    world_region = Column(String(100))
    coordinates = Column(String)  # Store as string for now, could be POINT type
    tags = Column(ARRAY(String), default=[])
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    embedding = Column(Vector(384))

    # Relationships
    events = relationship("Event", back_populates="location")
    map_markers = relationship("MapMarker", back_populates="place")