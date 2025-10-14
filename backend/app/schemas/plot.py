"""
Plot Pydantic schemas
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid


class PlotBase(BaseModel):
    """Base plot schema"""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    status: str = Field("active", regex="^(active|completed|paused|abandoned)$")
    thematic_tags: Optional[List[str]] = Field(default_factory=list)
    color_code: Optional[str] = Field(None, regex="^#[0-9A-Fa-f]{6}$")
    parent_plot_id: Optional[uuid.UUID] = None
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class PlotCreate(PlotBase):
    """Plot creation schema"""
    pass


class PlotUpdate(BaseModel):
    """Plot update schema"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[str] = Field(None, regex="^(active|completed|paused|abandoned)$")
    thematic_tags: Optional[List[str]] = None
    color_code: Optional[str] = Field(None, regex="^#[0-9A-Fa-f]{6}$")
    parent_plot_id: Optional[uuid.UUID] = None
    metadata: Optional[Dict[str, Any]] = None


class PlotResponse(PlotBase):
    """Plot response schema"""
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    created_by: Optional[uuid.UUID] = None
    
    class Config:
        from_attributes = True