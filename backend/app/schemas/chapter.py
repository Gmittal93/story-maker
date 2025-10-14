from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum
import uuid


class ChapterStatus(str, Enum):
    DRAFT = "draft"
    IN_PROGRESS = "in-progress"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class ChapterBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    content: Optional[str] = None
    order_index: int = Field(..., ge=0)
    parent_chapter_id: Optional[uuid.UUID] = None
    word_count: int = Field(0, ge=0)
    status: ChapterStatus = ChapterStatus.DRAFT
    tags: List[str] = Field(default_factory=list)


class ChapterCreate(ChapterBase):
    pass


class ChapterUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    content: Optional[str] = None
    order_index: Optional[int] = Field(None, ge=0)
    parent_chapter_id: Optional[uuid.UUID] = None
    word_count: Optional[int] = Field(None, ge=0)
    status: Optional[ChapterStatus] = None
    tags: Optional[List[str]] = None


class ChapterResponse(ChapterBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True