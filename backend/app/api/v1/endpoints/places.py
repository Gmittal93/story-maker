"""
Place management endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc
from sqlalchemy.orm import selectinload
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.models.place import Place
from app.schemas.place import PlaceCreate, PlaceUpdate, PlaceResponse

router = APIRouter()


@router.get("/", response_model=List[PlaceResponse])
async def get_places(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    category: Optional[str] = None,
    world_region: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all places with optional search and filtering"""
    query = select(Place).options(
        selectinload(Place.events),
        selectinload(Place.map_markers)
    )
    
    if search:
        query = query.where(
            or_(
                Place.name.ilike(f"%{search}%"),
                Place.description.ilike(f"%{search}%"),
                Place.geography.ilike(f"%{search}%")
            )
        )
    
    if category:
        query = query.where(Place.category == category)
    
    if world_region:
        query = query.where(Place.world_region == world_region)
    
    query = query.offset(skip).limit(limit).order_by(Place.name)
    
    result = await db.execute(query)
    places = result.scalars().all()
    
    return [PlaceResponse.model_validate(place) for place in places]


@router.get("/{place_id}", response_model=PlaceResponse)
async def get_place(
    place_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific place by ID"""
    query = select(Place).options(
        selectinload(Place.events),
        selectinload(Place.map_markers)
    ).where(Place.id == place_id)
    
    result = await db.execute(query)
    place = result.scalar_one_or_none()
    
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    return PlaceResponse.model_validate(place)


@router.post("/", response_model=PlaceResponse)
async def create_place(
    place_data: PlaceCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new place"""
    place = Place(**place_data.dict())
    db.add(place)
    await db.commit()
    await db.refresh(place)
    
    return PlaceResponse.model_validate(place)


@router.put("/{place_id}", response_model=PlaceResponse)
async def update_place(
    place_id: uuid.UUID,
    place_data: PlaceUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a place"""
    query = select(Place).where(Place.id == place_id)
    result = await db.execute(query)
    place = result.scalar_one_or_none()
    
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    update_data = place_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(place, field, value)
    
    await db.commit()
    await db.refresh(place)
    
    return PlaceResponse.model_validate(place)


@router.delete("/{place_id}")
async def delete_place(
    place_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a place"""
    query = select(Place).where(Place.id == place_id)
    result = await db.execute(query)
    place = result.scalar_one_or_none()
    
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    await db.delete(place)
    await db.commit()
    
    return {"message": "Place deleted successfully"}


@router.get("/categories/list")
async def get_place_categories(
    db: AsyncSession = Depends(get_db)
):
    """Get all unique place categories"""
    query = select(Place.category).distinct().where(Place.category.isnot(None))
    
    result = await db.execute(query)
    categories = [row[0] for row in result.fetchall()]
    
    return {"categories": categories}


@router.get("/regions/list")
async def get_world_regions(
    db: AsyncSession = Depends(get_db)
):
    """Get all unique world regions"""
    query = select(Place.world_region).distinct().where(Place.world_region.isnot(None))
    
    result = await db.execute(query)
    regions = [row[0] for row in result.fetchall()]
    
    return {"regions": regions}