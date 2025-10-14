from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid


class PlaceBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    category: Optional[str] = None
    description: Optional[str] = None
    geography: Optional[str] = None
    world_region: Optional[str] = None
    coordinates: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class PlaceCreate(PlaceBase):
    pass


class PlaceUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    category: Optional[str] = None
    description: Optional[str] = None
    geography: Optional[str] = None
    world_region: Optional[str] = None
    coordinates: Optional[str] = None
    tags: Optional[List[str]] = None


class PlaceResponse(PlaceBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True