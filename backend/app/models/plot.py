"""
Plot model
"""

from sqlalchemy import Column, String, Text, DateTime, JSON, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from enum import Enum

from app.core.database import Base


class PlotStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    PAUSED = "paused"
    ABANDONED = "abandoned"


class Plot(Base):
    """Plot model"""
    __tablename__ = "plots"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(String(20), default=PlotStatus.ACTIVE)
    thematic_tags = Column(ARRAY(String), default=list)
    color_code = Column(String(7))  # Hex color code
    parent_plot_id = Column(UUID(as_uuid=True), ForeignKey("plots.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_by = Column(UUID(as_uuid=True))
    metadata = Column(JSON, default=dict)
    
    # Relationships
    parent_plot = relationship("Plot", remote_side=[id], back_populates="sub_plots")
    sub_plots = relationship("Plot", back_populates="parent_plot", cascade="all, delete-orphan")
    chapters = relationship("Chapter", back_populates="plot", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="plot", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Plot(id={self.id}, title='{self.title}', status='{self.status}')>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "thematic_tags": self.thematic_tags or [],
            "color_code": self.color_code,
            "parent_plot_id": str(self.parent_plot_id) if self.parent_plot_id else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": str(self.created_by) if self.created_by else None,
            "metadata": self.metadata or {}
        }