from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum
import uuid


class PlotStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    PAUSED = "paused"
    ARCHIVED = "archived"


class PlotBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    status: PlotStatus = PlotStatus.ACTIVE
    parent_plot_id: Optional[uuid.UUID] = None
    thematic_tags: List[str] = Field(default_factory=list)
    color_code: Optional[str] = None


class PlotCreate(PlotBase):
    pass


class PlotUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[PlotStatus] = None
    parent_plot_id: Optional[uuid.UUID] = None
    thematic_tags: Optional[List[str]] = None
    color_code: Optional[str] = None


class PlotResponse(PlotBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True