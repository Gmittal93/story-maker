from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from typing import List, Optional
import uuid
from datetime import datetime

from app.core.database import get_db
from app.models.timeline import TimelineEvent
from app.schemas.timeline import TimelineEventResponse

router = APIRouter()


@router.get("/", response_model=List[TimelineEventResponse])
async def get_timeline_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    event_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get timeline events with optional filtering"""
    stmt = select(TimelineEvent)
    
    if start_date:
        stmt = stmt.where(TimelineEvent.event_date >= start_date)
    
    if end_date:
        stmt = stmt.where(TimelineEvent.event_date <= end_date)
    
    if event_type:
        stmt = stmt.where(TimelineEvent.event_type == event_type)
    
    stmt = stmt.order_by(TimelineEvent.event_date).offset(skip).limit(limit)
    result = await db.execute(stmt)
    events = result.scalars().all()
    
    return events


@router.get("/{event_id}", response_model=TimelineEventResponse)
async def get_timeline_event(
    event_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific timeline event by ID"""
    stmt = select(TimelineEvent).where(TimelineEvent.id == event_id)
    result = await db.execute(stmt)
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Timeline event not found")
    
    return event