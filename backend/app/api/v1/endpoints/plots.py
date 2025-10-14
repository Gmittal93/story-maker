from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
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
    status: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all plots with optional filtering"""
    stmt = select(Plot)
    
    if status:
        stmt = stmt.where(Plot.status == status)
    
    if search:
        stmt = stmt.where(
            or_(
                Plot.title.ilike(f"%{search}%"),
                Plot.description.ilike(f"%{search}%")
            )
        )
    
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    plots = result.scalars().all()
    
    return plots


@router.get("/{plot_id}", response_model=PlotResponse)
async def get_plot(
    plot_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific plot by ID"""
    stmt = select(Plot).where(Plot.id == plot_id)
    result = await db.execute(stmt)
    plot = result.scalar_one_or_none()
    
    if not plot:
        raise HTTPException(status_code=404, detail="Plot not found")
    
    return plot


@router.post("/", response_model=PlotResponse)
async def create_plot(
    plot: PlotCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new plot"""
    db_plot = Plot(**plot.dict())
    db.add(db_plot)
    await db.commit()
    await db.refresh(db_plot)
    
    return db_plot


@router.put("/{plot_id}", response_model=PlotResponse)
async def update_plot(
    plot_id: uuid.UUID,
    plot: PlotUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a plot"""
    stmt = select(Plot).where(Plot.id == plot_id)
    result = await db.execute(stmt)
    db_plot = result.scalar_one_or_none()
    
    if not db_plot:
        raise HTTPException(status_code=404, detail="Plot not found")
    
    update_data = plot.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_plot, field, value)
    
    await db.commit()
    await db.refresh(db_plot)
    
    return db_plot


@router.delete("/{plot_id}")
async def delete_plot(
    plot_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a plot"""
    stmt = select(Plot).where(Plot.id == plot_id)
    result = await db.execute(stmt)
    plot = result.scalar_one_or_none()
    
    if not plot:
        raise HTTPException(status_code=404, detail="Plot not found")
    
    await db.delete(plot)
    await db.commit()
    
    return {"message": "Plot deleted successfully"}