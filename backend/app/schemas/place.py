"""
Place Pydantic schemas
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid


class Coordinates(BaseModel):
    """Coordinates schema"""
    x: float
    y: float


class PlaceBase(BaseModel):
    """Base place schema"""
    name: str = Field(..., min_length=1, max_length=255)
    category: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    geography: Optional[str] = None
    world_region: Optional[str] = Field(None, max_length=255)
    coordinates: Optional[Coordinates] = None
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class PlaceCreate(PlaceBase):
    """Place creation schema"""
    pass


class PlaceUpdate(BaseModel):
    """Place update schema"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    category: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    geography: Optional[str] = None
    world_region: Optional[str] = Field(None, max_length=255)
    coordinates: Optional[Coordinates] = None
    metadata: Optional[Dict[str, Any]] = None


class PlaceResponse(PlaceBase):
    """Place response schema"""
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    created_by: Optional[uuid.UUID] = None
    
    class Config:
        from_attributes = True