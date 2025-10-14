"""
Chapter Pydantic schemas
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid


class ChapterBase(BaseModel):
    """Base chapter schema"""
    title: str = Field(..., min_length=1, max_length=255)
    order_index: int = Field(..., ge=0)
    summary: Optional[str] = None
    draft_text: Optional[str] = None
    word_count: int = Field(0, ge=0)
    plot_id: Optional[uuid.UUID] = None
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class ChapterCreate(ChapterBase):
    """Chapter creation schema"""
    pass


class ChapterUpdate(BaseModel):
    """Chapter update schema"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    order_index: Optional[int] = Field(None, ge=0)
    summary: Optional[str] = None
    draft_text: Optional[str] = None
    word_count: Optional[int] = Field(None, ge=0)
    plot_id: Optional[uuid.UUID] = None
    metadata: Optional[Dict[str, Any]] = None


class ChapterResponse(ChapterBase):
    """Chapter response schema"""
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    created_by: Optional[uuid.UUID] = None
    
    class Config:
        from_attributes = True


class SubsectionBase(BaseModel):
    """Base subsection schema"""
    title: Optional[str] = Field(None, max_length=255)
    order_index: int = Field(..., ge=0)
    summary: Optional[str] = None
    draft_text: Optional[str] = None
    word_count: int = Field(0, ge=0)
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class SubsectionCreate(SubsectionBase):
    """Subsection creation schema"""
    pass


class SubsectionUpdate(BaseModel):
    """Subsection update schema"""
    title: Optional[str] = Field(None, max_length=255)
    order_index: Optional[int] = Field(None, ge=0)
    summary: Optional[str] = None
    draft_text: Optional[str] = None
    word_count: Optional[int] = Field(None, ge=0)
    metadata: Optional[Dict[str, Any]] = None


class SubsectionResponse(SubsectionBase):
    """Subsection response schema"""
    id: uuid.UUID
    chapter_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    created_by: Optional[uuid.UUID] = None
    
    class Config:
        from_attributes = True