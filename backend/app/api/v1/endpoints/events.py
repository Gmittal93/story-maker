"""
Event management endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc
from sqlalchemy.orm import selectinload
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.models.event import Event, EventParticipant, EventTag
from app.schemas.event import EventCreate, EventUpdate, EventResponse, EventParticipantCreate, EventTagCreate
from app.core.ai import AIProvider

router = APIRouter()


@router.get("/", response_model=List[EventResponse])
async def get_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    plot_id: Optional[uuid.UUID] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all events with optional search and filtering"""
    query = select(Event).options(
        selectinload(Event.participants),
        selectinload(Event.tags),
        selectinload(Event.location),
        selectinload(Event.plot)
    )
    
    if search:
        query = query.where(
            or_(
                Event.title.ilike(f"%{search}%"),
                Event.summary.ilike(f"%{search}%"),
                Event.description.ilike(f"%{search}%")
            )
        )
    
    if plot_id:
        query = query.where(Event.plot_id == plot_id)
    
    query = query.offset(skip).limit(limit).order_by(desc(Event.event_time), desc(Event.created_at))
    
    result = await db.execute(query)
    events = result.scalars().all()
    
    return [EventResponse.model_validate(event) for event in events]


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific event by ID"""
    query = select(Event).options(
        selectinload(Event.participants),
        selectinload(Event.tags),
        selectinload(Event.location),
        selectinload(Event.plot)
    ).where(Event.id == event_id)
    
    result = await db.execute(query)
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    return EventResponse.model_validate(event)


@router.post("/", response_model=EventResponse)
async def create_event(
    event_data: EventCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new event"""
    event = Event(**event_data.dict())
    db.add(event)
    await db.commit()
    await db.refresh(event)
    
    return EventResponse.model_validate(event)


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: uuid.UUID,
    event_data: EventUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update an event"""
    query = select(Event).where(Event.id == event_id)
    result = await db.execute(query)
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    update_data = event_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(event, field, value)
    
    await db.commit()
    await db.refresh(event)
    
    return EventResponse.model_validate(event)


@router.delete("/{event_id}")
async def delete_event(
    event_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete an event"""
    query = select(Event).where(Event.id == event_id)
    result = await db.execute(query)
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    await db.delete(event)
    await db.commit()
    
    return {"message": "Event deleted successfully"}


@router.post("/{event_id}/participants", response_model=EventParticipant)
async def add_event_participant(
    event_id: uuid.UUID,
    participant_data: EventParticipantCreate,
    db: AsyncSession = Depends(get_db)
):
    """Add a participant to an event"""
    participant = EventParticipant(
        event_id=event_id,
        **participant_data.dict()
    )
    
    db.add(participant)
    await db.commit()
    await db.refresh(participant)
    
    return participant


@router.delete("/{event_id}/participants/{character_id}")
async def remove_event_participant(
    event_id: uuid.UUID,
    character_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Remove a participant from an event"""
    query = select(EventParticipant).where(
        and_(
            EventParticipant.event_id == event_id,
            EventParticipant.character_id == character_id
        )
    )
    
    result = await db.execute(query)
    participant = result.scalar_one_or_none()
    
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    await db.delete(participant)
    await db.commit()
    
    return {"message": "Participant removed successfully"}


@router.post("/{event_id}/tags", response_model=EventTag)
async def add_event_tag(
    event_id: uuid.UUID,
    tag_data: EventTagCreate,
    db: AsyncSession = Depends(get_db)
):
    """Add a tag to an event"""
    tag = EventTag(
        event_id=event_id,
        **tag_data.dict()
    )
    
    db.add(tag)
    await db.commit()
    await db.refresh(tag)
    
    return tag


@router.delete("/{event_id}/tags/{tag}")
async def remove_event_tag(
    event_id: uuid.UUID,
    tag: str,
    db: AsyncSession = Depends(get_db)
):
    """Remove a tag from an event"""
    query = select(EventTag).where(
        and_(
            EventTag.event_id == event_id,
            EventTag.tag == tag
        )
    )
    
    result = await db.execute(query)
    event_tag = result.scalar_one_or_none()
    
    if not event_tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    
    await db.delete(event_tag)
    await db.commit()
    
    return {"message": "Tag removed successfully"}


@router.post("/{event_id}/ai-suggestions")
async def get_ai_suggestions(
    event_id: uuid.UUID,
    suggestion_type: str = Query("all", regex="^(all|summary|participants|timeline|continuity)$"),
    db: AsyncSession = Depends(get_db)
):
    """Get AI suggestions for event development"""
    ai_provider = AIProvider.get_instance()
    
    if not ai_provider.is_available():
        raise HTTPException(status_code=503, detail="AI features not available")
    
    # Get event data
    query = select(Event).where(Event.id == event_id)
    result = await db.execute(query)
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    suggestions = {}
    
    if suggestion_type in ["all", "summary"]:
        prompt = f"Suggest a detailed summary for this event: {event.title}. Description: {event.description or 'No description provided'}"
        suggestions["summary"] = await ai_provider.generate_text(prompt, max_tokens=300)
    
    if suggestion_type in ["all", "participants"]:
        prompt = f"Suggest potential participants for this event: {event.title}. Current participants: {len(event.participants)}"
        suggestions["participants"] = await ai_provider.generate_text(prompt, max_tokens=200)
    
    if suggestion_type in ["all", "timeline"]:
        prompt = f"Suggest timeline placement for this event: {event.title}. Current time: {event.event_time or 'Not set'}"
        suggestions["timeline"] = await ai_provider.generate_text(prompt, max_tokens=200)
    
    if suggestion_type in ["all", "continuity"]:
        # Get related events for context
        related_events = await db.execute(
            select(Event).where(Event.plot_id == event.plot_id).limit(5)
        )
        context = {
            "event": event.to_dict(),
            "related_events": [e.to_dict() for e in related_events.scalars().all()]
        }
        suggestions["continuity"] = await ai_provider.suggest_continuity_fixes(context)
    
    return suggestions