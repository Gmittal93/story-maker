"""
World map and marker models
"""

from sqlalchemy import Column, String, Text, DateTime, JSON, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy import func as sql_func
import uuid
from enum import Enum

from app.core.database import Base


class MapType(str, Enum):
    IMAGE = "image"
    COORDINATE = "coordinate"
    GENERATED = "generated"


class EntityType(str, Enum):
    CHARACTER = "character"
    EVENT = "event"
    CHAPTER = "chapter"
    PLOT = "plot"
    PLACE = "place"


class WorldMapData(Base):
    """World map data model"""
    __tablename__ = "world_map_data"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    map_name = Column(String(255), nullable=False)
    map_type = Column(String(50), nullable=False)
    map_data = Column(JSON, nullable=False)
    image_path = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    created_by = Column(UUID(as_uuid=True))
    metadata = Column(JSON, default=dict)
    
    # Relationships
    markers = relationship("MapMarker", back_populates="map", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<WorldMapData(id={self.id}, name='{self.map_name}', type='{self.map_type}')>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "map_name": self.map_name,
            "map_type": self.map_type,
            "map_data": self.map_data,
            "image_path": self.image_path,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "created_by": str(self.created_by) if self.created_by else None,
            "metadata": self.metadata or {}
        }


class MapMarker(Base):
    """Map marker model"""
    __tablename__ = "map_markers"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    map_id = Column(UUID(as_uuid=True), ForeignKey("world_map_data.id", ondelete="CASCADE"), nullable=False)
    entity_type = Column(String(20), nullable=False)
    entity_id = Column(UUID(as_uuid=True), nullable=False)
    position = Column(sql_func.Point, nullable=False)
    label = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    map = relationship("WorldMapData", back_populates="markers")
    place = relationship("Place", back_populates="map_markers")
    
    def __repr__(self):
        return f"<MapMarker(id={self.id}, map={self.map_id}, entity={self.entity_type}:{self.entity_id})>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "map_id": str(self.map_id),
            "entity_type": self.entity_type,
            "entity_id": str(self.entity_id),
            "position": {
                "x": self.position.x if self.position else None,
                "y": self.position.y if self.position else None
            } if self.position else None,
            "label": self.label,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }