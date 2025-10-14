from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.models.chapter import Chapter
from app.schemas.chapter import ChapterCreate, ChapterUpdate, ChapterResponse

router = APIRouter()


@router.get("/", response_model=List[ChapterResponse])
async def get_chapters(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all chapters with optional filtering"""
    stmt = select(Chapter)
    
    if status:
        stmt = stmt.where(Chapter.status == status)
    
    if search:
        stmt = stmt.where(
            or_(
                Chapter.title.ilike(f"%{search}%"),
                Chapter.description.ilike(f"%{search}%"),
                Chapter.content.ilike(f"%{search}%")
            )
        )
    
    stmt = stmt.order_by(Chapter.order_index).offset(skip).limit(limit)
    result = await db.execute(stmt)
    chapters = result.scalars().all()
    
    return chapters


@router.get("/{chapter_id}", response_model=ChapterResponse)
async def get_chapter(
    chapter_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific chapter by ID"""
    stmt = select(Chapter).where(Chapter.id == chapter_id)
    result = await db.execute(stmt)
    chapter = result.scalar_one_or_none()
    
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    return chapter


@router.post("/", response_model=ChapterResponse)
async def create_chapter(
    chapter: ChapterCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new chapter"""
    db_chapter = Chapter(**chapter.dict())
    db.add(db_chapter)
    await db.commit()
    await db.refresh(db_chapter)
    
    return db_chapter


@router.put("/{chapter_id}", response_model=ChapterResponse)
async def update_chapter(
    chapter_id: uuid.UUID,
    chapter: ChapterUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a chapter"""
    stmt = select(Chapter).where(Chapter.id == chapter_id)
    result = await db.execute(stmt)
    db_chapter = result.scalar_one_or_none()
    
    if not db_chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    update_data = chapter.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_chapter, field, value)
    
    await db.commit()
    await db.refresh(db_chapter)
    
    return db_chapter


@router.delete("/{chapter_id}")
async def delete_chapter(
    chapter_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a chapter"""
    stmt = select(Chapter).where(Chapter.id == chapter_id)
    result = await db.execute(stmt)
    chapter = result.scalar_one_or_none()
    
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    await db.delete(chapter)
    await db.commit()
    
    return {"message": "Chapter deleted successfully"}