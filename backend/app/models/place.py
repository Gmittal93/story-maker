"""
Place model
"""

from sqlalchemy import Column, String, Text, DateTime, JSON, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy import func as sql_func
import uuid

from app.core.database import Base


class Place(Base):
    """Place model"""
    __tablename__ = "places"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, index=True)
    category = Column(String(100))
    description = Column(Text)
    geography = Column(Text)
    world_region = Column(String(255))
    coordinates = Column(sql_func.Point)  # PostGIS point type
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_by = Column(UUID(as_uuid=True))
    metadata = Column(JSON, default=dict)
    
    # Relationships
    events = relationship("Event", back_populates="location", cascade="all, delete-orphan")
    map_markers = relationship("MapMarker", back_populates="place", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Place(id={self.id}, name='{self.name}')>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "name": self.name,
            "category": self.category,
            "description": self.description,
            "geography": self.geography,
            "world_region": self.world_region,
            "coordinates": {
                "x": self.coordinates.x if self.coordinates else None,
                "y": self.coordinates.y if self.coordinates else None
            } if self.coordinates else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": str(self.created_by) if self.created_by else None,
            "metadata": self.metadata or {}
        }