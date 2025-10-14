from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
from typing import List, Optional
import uuid
from datetime import datetime

from app.core.database import get_db
from app.models.event import Event, EventParticipant
from app.schemas.event import (
    EventCreate, EventUpdate, EventResponse,
    EventParticipantCreate, EventParticipantResponse
)

router = APIRouter()


@router.get("/", response_model=List[EventResponse])
async def get_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    event_type: Optional[str] = None,
    plot_id: Optional[uuid.UUID] = None,
    chapter_id: Optional[uuid.UUID] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all events with optional filtering"""
    stmt = select(Event)
    
    if event_type:
        stmt = stmt.where(Event.event_type == event_type)
    
    if plot_id:
        stmt = stmt.where(Event.plot_id == plot_id)
    
    if chapter_id:
        stmt = stmt.where(Event.chapter_id == chapter_id)
    
    if search:
        stmt = stmt.where(
            or_(
                Event.title.ilike(f"%{search}%"),
                Event.summary.ilike(f"%{search}%"),
                Event.description.ilike(f"%{search}%")
            )
        )
    
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    events = result.scalars().all()
    
    return events


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific event by ID"""
    stmt = select(Event).where(Event.id == event_id)
    result = await db.execute(stmt)
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    return event


@router.post("/", response_model=EventResponse)
async def create_event(
    event: EventCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new event"""
    db_event = Event(**event.dict())
    db.add(db_event)
    await db.commit()
    await db.refresh(db_event)
    
    return db_event


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: uuid.UUID,
    event: EventUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update an event"""
    stmt = select(Event).where(Event.id == event_id)
    result = await db.execute(stmt)
    db_event = result.scalar_one_or_none()
    
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    update_data = event.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_event, field, value)
    
    await db.commit()
    await db.refresh(db_event)
    
    return db_event


@router.delete("/{event_id}")
async def delete_event(
    event_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete an event"""
    stmt = select(Event).where(Event.id == event_id)
    result = await db.execute(stmt)
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    await db.delete(event)
    await db.commit()
    
    return {"message": "Event deleted successfully"}


@router.get("/{event_id}/participants", response_model=List[EventParticipantResponse])
async def get_event_participants(
    event_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get all participants for an event"""
    stmt = select(EventParticipant).where(
        EventParticipant.event_id == event_id
    ).options(selectinload(EventParticipant.character))
    
    result = await db.execute(stmt)
    participants = result.scalars().all()
    
    return participants


@router.post("/{event_id}/participants", response_model=EventParticipantResponse)
async def add_event_participant(
    event_id: uuid.UUID,
    participant: EventParticipantCreate,
    db: AsyncSession = Depends(get_db)
):
    """Add a participant to an event"""
    # Verify event exists
    stmt = select(Event).where(Event.id == event_id)
    result = await db.execute(stmt)
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    db_participant = EventParticipant(
        event_id=event_id,
        **participant.dict()
    )
    
    db.add(db_participant)
    await db.commit()
    await db.refresh(db_participant)
    
    return db_participant