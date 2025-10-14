"""
Chapter management endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc
from sqlalchemy.orm import selectinload
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.models.chapter import Chapter, Subsection
from app.schemas.chapter import ChapterCreate, ChapterUpdate, ChapterResponse, SubsectionCreate, SubsectionUpdate, SubsectionResponse

router = APIRouter()


@router.get("/", response_model=List[ChapterResponse])
async def get_chapters(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    plot_id: Optional[uuid.UUID] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all chapters with optional search and filtering"""
    query = select(Chapter).options(
        selectinload(Chapter.subsections),
        selectinload(Chapter.plot),
        selectinload(Chapter.events)
    )
    
    if search:
        query = query.where(
            or_(
                Chapter.title.ilike(f"%{search}%"),
                Chapter.summary.ilike(f"%{search}%"),
                Chapter.draft_text.ilike(f"%{search}%")
            )
        )
    
    if plot_id:
        query = query.where(Chapter.plot_id == plot_id)
    
    query = query.offset(skip).limit(limit).order_by(Chapter.order_index)
    
    result = await db.execute(query)
    chapters = result.scalars().all()
    
    return [ChapterResponse.model_validate(chapter) for chapter in chapters]


@router.get("/{chapter_id}", response_model=ChapterResponse)
async def get_chapter(
    chapter_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific chapter by ID"""
    query = select(Chapter).options(
        selectinload(Chapter.subsections),
        selectinload(Chapter.plot),
        selectinload(Chapter.events)
    ).where(Chapter.id == chapter_id)
    
    result = await db.execute(query)
    chapter = result.scalar_one_or_none()
    
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    return ChapterResponse.model_validate(chapter)


@router.post("/", response_model=ChapterResponse)
async def create_chapter(
    chapter_data: ChapterCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new chapter"""
    chapter = Chapter(**chapter_data.dict())
    db.add(chapter)
    await db.commit()
    await db.refresh(chapter)
    
    return ChapterResponse.model_validate(chapter)


@router.put("/{chapter_id}", response_model=ChapterResponse)
async def update_chapter(
    chapter_id: uuid.UUID,
    chapter_data: ChapterUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a chapter"""
    query = select(Chapter).where(Chapter.id == chapter_id)
    result = await db.execute(query)
    chapter = result.scalar_one_or_none()
    
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    update_data = chapter_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(chapter, field, value)
    
    await db.commit()
    await db.refresh(chapter)
    
    return ChapterResponse.model_validate(chapter)


@router.delete("/{chapter_id}")
async def delete_chapter(
    chapter_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a chapter"""
    query = select(Chapter).where(Chapter.id == chapter_id)
    result = await db.execute(query)
    chapter = result.scalar_one_or_none()
    
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    await db.delete(chapter)
    await db.commit()
    
    return {"message": "Chapter deleted successfully"}


@router.post("/reorder")
async def reorder_chapters(
    chapter_orders: List[dict],
    db: AsyncSession = Depends(get_db)
):
    """Reorder chapters"""
    for item in chapter_orders:
        chapter_id = item["chapter_id"]
        new_order = item["order_index"]
        
        query = select(Chapter).where(Chapter.id == chapter_id)
        result = await db.execute(query)
        chapter = result.scalar_one_or_none()
        
        if chapter:
            chapter.order_index = new_order
    
    await db.commit()
    return {"message": "Chapters reordered successfully"}


# Subsection endpoints
@router.get("/{chapter_id}/subsections", response_model=List[SubsectionResponse])
async def get_chapter_subsections(
    chapter_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get all subsections for a chapter"""
    query = select(Subsection).where(Subsection.chapter_id == chapter_id).order_by(Subsection.order_index)
    
    result = await db.execute(query)
    subsections = result.scalars().all()
    
    return [SubsectionResponse.model_validate(subsection) for subsection in subsections]


@router.post("/{chapter_id}/subsections", response_model=SubsectionResponse)
async def create_subsection(
    chapter_id: uuid.UUID,
    subsection_data: SubsectionCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new subsection"""
    subsection = Subsection(
        chapter_id=chapter_id,
        **subsection_data.dict()
    )
    
    db.add(subsection)
    await db.commit()
    await db.refresh(subsection)
    
    return SubsectionResponse.model_validate(subsection)


@router.put("/subsections/{subsection_id}", response_model=SubsectionResponse)
async def update_subsection(
    subsection_id: uuid.UUID,
    subsection_data: SubsectionUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a subsection"""
    query = select(Subsection).where(Subsection.id == subsection_id)
    result = await db.execute(query)
    subsection = result.scalar_one_or_none()
    
    if not subsection:
        raise HTTPException(status_code=404, detail="Subsection not found")
    
    update_data = subsection_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(subsection, field, value)
    
    await db.commit()
    await db.refresh(subsection)
    
    return SubsectionResponse.model_validate(subsection)


@router.delete("/subsections/{subsection_id}")
async def delete_subsection(
    subsection_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a subsection"""
    query = select(Subsection).where(Subsection.id == subsection_id)
    result = await db.execute(query)
    subsection = result.scalar_one_or_none()
    
    if not subsection:
        raise HTTPException(status_code=404, detail="Subsection not found")
    
    await db.delete(subsection)
    await db.commit()
    
    return {"message": "Subsection deleted successfully"}