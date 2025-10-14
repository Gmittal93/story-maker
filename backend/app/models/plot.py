from sqlalchemy import Column, String, Text, ARRAY, DateTime, Enum, ForeignKey, Integer, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class PlotStatus(PyEnum):
    ACTIVE = "active"
    COMPLETED = "completed"
    PAUSED = "paused"
    ARCHIVED = "archived"


class Plot(Base):
    __tablename__ = "plots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(Enum(PlotStatus), nullable=False, default=PlotStatus.ACTIVE)
    parent_plot_id = Column(UUID(as_uuid=True), ForeignKey("plots.id"))
    thematic_tags = Column(ARRAY(String), default=[])
    color_code = Column(String(7))  # Hex color
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    embedding = Column(Vector(384))

    # Relationships
    parent_plot = relationship("Plot", remote_side=[id], back_populates="subplots")
    subplots = relationship("Plot", back_populates="parent_plot")
    events = relationship("Event", back_populates="plot")
    plot_characters = relationship("PlotCharacter", back_populates="plot")
    plot_events = relationship("PlotEvent", back_populates="plot")


class PlotCharacter(Base):
    __tablename__ = "plot_characters"

    plot_id = Column(UUID(as_uuid=True), ForeignKey("plots.id"), primary_key=True)
    character_id = Column(UUID(as_uuid=True), ForeignKey("characters.id"), primary_key=True)
    role = Column(String(100))
    importance = Column(Float, default=0.5)

    # Relationships
    plot = relationship("Plot", back_populates="plot_characters")
    character = relationship("Character", back_populates="plot_participations")


class PlotEvent(Base):
    __tablename__ = "plot_events"

    plot_id = Column(UUID(as_uuid=True), ForeignKey("plots.id"), primary_key=True)
    event_id = Column(UUID(as_uuid=True), ForeignKey("events.id"), primary_key=True)
    order_in_plot = Column(Integer)

    # Relationships
    plot = relationship("Plot", back_populates="plot_events")
    event = relationship("Event")