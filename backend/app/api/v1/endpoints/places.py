from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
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
    category: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all places with optional filtering"""
    stmt = select(Place)
    
    if category:
        stmt = stmt.where(Place.category == category)
    
    if search:
        stmt = stmt.where(
            or_(
                Place.name.ilike(f"%{search}%"),
                Place.description.ilike(f"%{search}%"),
                Place.geography.ilike(f"%{search}%")
            )
        )
    
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    places = result.scalars().all()
    
    return places


@router.get("/{place_id}", response_model=PlaceResponse)
async def get_place(
    place_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific place by ID"""
    stmt = select(Place).where(Place.id == place_id)
    result = await db.execute(stmt)
    place = result.scalar_one_or_none()
    
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    return place


@router.post("/", response_model=PlaceResponse)
async def create_place(
    place: PlaceCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new place"""
    db_place = Place(**place.dict())
    db.add(db_place)
    await db.commit()
    await db.refresh(db_place)
    
    return db_place


@router.put("/{place_id}", response_model=PlaceResponse)
async def update_place(
    place_id: uuid.UUID,
    place: PlaceUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a place"""
    stmt = select(Place).where(Place.id == place_id)
    result = await db.execute(stmt)
    db_place = result.scalar_one_or_none()
    
    if not db_place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    update_data = place.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_place, field, value)
    
    await db.commit()
    await db.refresh(db_place)
    
    return db_place


@router.delete("/{place_id}")
async def delete_place(
    place_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a place"""
    stmt = select(Place).where(Place.id == place_id)
    result = await db.execute(stmt)
    place = result.scalar_one_or_none()
    
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    await db.delete(place)
    await db.commit()
    
    return {"message": "Place deleted successfully"}