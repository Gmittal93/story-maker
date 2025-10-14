"""
Plot management endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc
from sqlalchemy.orm import selectinload
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.models.plot import Plot
from app.schemas.plot import PlotCreate, PlotUpdate, PlotResponse

router = APIRouter()


@router.get("/", response_model=List[PlotResponse])
async def get_plots(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    status: Optional[str] = None,
    parent_plot_id: Optional[uuid.UUID] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all plots with optional search and filtering"""
    query = select(Plot).options(
        selectinload(Plot.sub_plots),
        selectinload(Plot.parent_plot),
        selectinload(Plot.chapters),
        selectinload(Plot.events)
    )
    
    if search:
        query = query.where(
            or_(
                Plot.title.ilike(f"%{search}%"),
                Plot.description.ilike(f"%{search}%")
            )
        )
    
    if status:
        query = query.where(Plot.status == status)
    
    if parent_plot_id:
        query = query.where(Plot.parent_plot_id == parent_plot_id)
    
    query = query.offset(skip).limit(limit).order_by(Plot.created_at)
    
    result = await db.execute(query)
    plots = result.scalars().all()
    
    return [PlotResponse.model_validate(plot) for plot in plots]


@router.get("/{plot_id}", response_model=PlotResponse)
async def get_plot(
    plot_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific plot by ID"""
    query = select(Plot).options(
        selectinload(Plot.sub_plots),
        selectinload(Plot.parent_plot),
        selectinload(Plot.chapters),
        selectinload(Plot.events)
    ).where(Plot.id == plot_id)
    
    result = await db.execute(query)
    plot = result.scalar_one_or_none()
    
    if not plot:
        raise HTTPException(status_code=404, detail="Plot not found")
    
    return PlotResponse.model_validate(plot)


@router.post("/", response_model=PlotResponse)
async def create_plot(
    plot_data: PlotCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new plot"""
    plot = Plot(**plot_data.dict())
    db.add(plot)
    await db.commit()
    await db.refresh(plot)
    
    return PlotResponse.model_validate(plot)


@router.put("/{plot_id}", response_model=PlotResponse)
async def update_plot(
    plot_id: uuid.UUID,
    plot_data: PlotUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a plot"""
    query = select(Plot).where(Plot.id == plot_id)
    result = await db.execute(query)
    plot = result.scalar_one_or_none()
    
    if not plot:
        raise HTTPException(status_code=404, detail="Plot not found")
    
    update_data = plot_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(plot, field, value)
    
    await db.commit()
    await db.refresh(plot)
    
    return PlotResponse.model_validate(plot)


@router.delete("/{plot_id}")
async def delete_plot(
    plot_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a plot"""
    query = select(Plot).where(Plot.id == plot_id)
    result = await db.execute(query)
    plot = result.scalar_one_or_none()
    
    if not plot:
        raise HTTPException(status_code=404, detail="Plot not found")
    
    await db.delete(plot)
    await db.commit()
    
    return {"message": "Plot deleted successfully"}


@router.get("/{plot_id}/subplots", response_model=List[PlotResponse])
async def get_subplots(
    plot_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get all subplots for a plot"""
    query = select(Plot).where(Plot.parent_plot_id == plot_id).order_by(Plot.created_at)
    
    result = await db.execute(query)
    subplots = result.scalars().all()
    
    return [PlotResponse.model_validate(subplot) for subplot in subplots]


@router.get("/{plot_id}/timeline")
async def get_plot_timeline(
    plot_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get timeline data for a plot"""
    # Get all events for this plot
    from app.models.event import Event
    query = select(Event).where(Event.plot_id == plot_id).order_by(Event.event_time)
    
    result = await db.execute(query)
    events = result.scalars().all()
    
    # Get all chapters for this plot
    from app.models.chapter import Chapter
    query = select(Chapter).where(Chapter.plot_id == plot_id).order_by(Chapter.order_index)
    
    result = await db.execute(query)
    chapters = result.scalars().all()
    
    return {
        "events": [event.to_dict() for event in events],
        "chapters": [chapter.to_dict() for chapter in chapters]
    }