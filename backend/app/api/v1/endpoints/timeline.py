"""
Timeline management endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc, asc
from sqlalchemy.orm import selectinload
from typing import List, Optional
from datetime import datetime, timedelta
import uuid

from app.core.database import get_db
from app.models.event import Event, TimelineRelationship
from app.models.chapter import Chapter
from app.models.plot import Plot
from app.schemas.timeline import TimelineRequest, TimelineResponse

router = APIRouter()


@router.get("/", response_model=TimelineResponse)
async def get_timeline(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    plot_id: Optional[uuid.UUID] = Query(None),
    character_id: Optional[uuid.UUID] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """Get timeline data with optional filtering"""
    # Build base query for events
    query = select(Event).options(
        selectinload(Event.participants),
        selectinload(Event.tags),
        selectinload(Event.location),
        selectinload(Event.plot)
    )
    
    # Apply filters
    if start_date:
        query = query.where(Event.event_time >= start_date)
    
    if end_date:
        query = query.where(Event.event_time <= end_date)
    
    if plot_id:
        query = query.where(Event.plot_id == plot_id)
    
    if character_id:
        # Filter events where character is a participant
        query = query.join(Event.participants).where(
            Event.participants.any(character_id=character_id)
        )
    
    # Order by event time
    query = query.order_by(asc(Event.event_time))
    
    result = await db.execute(query)
    events = result.scalars().all()
    
    # Get timeline relationships
    relationships_query = select(TimelineRelationship).where(
        or_(
            TimelineRelationship.event_a_id.in_([e.id for e in events]),
            TimelineRelationship.event_b_id.in_([e.id for e in events])
        )
    )
    
    relationships_result = await db.execute(relationships_query)
    relationships = relationships_result.scalars().all()
    
    # Get chapters if plot_id is specified
    chapters = []
    if plot_id:
        chapters_query = select(Chapter).where(Chapter.plot_id == plot_id).order_by(Chapter.order_index)
        chapters_result = await db.execute(chapters_query)
        chapters = chapters_result.scalars().all()
    
    return TimelineResponse(
        events=[event.to_dict() for event in events],
        relationships=[rel.to_dict() for rel in relationships],
        chapters=[chapter.to_dict() for chapter in chapters],
        timeline_metadata={
            "total_events": len(events),
            "date_range": {
                "start": events[0].event_time.isoformat() if events else None,
                "end": events[-1].event_time.isoformat() if events else None
            } if events else None
        }
    )


@router.post("/relationships", response_model=dict)
async def create_timeline_relationship(
    event_a_id: uuid.UUID,
    event_b_id: uuid.UUID,
    relationship_type: str,
    confidence: float = 0.5,
    db: AsyncSession = Depends(get_db)
):
    """Create a timeline relationship between two events"""
    # Validate relationship type
    valid_types = ["before", "after", "simultaneous", "during"]
    if relationship_type not in valid_types:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid relationship type. Must be one of: {valid_types}"
        )
    
    # Check if events exist
    event_a_query = select(Event).where(Event.id == event_a_id)
    event_b_query = select(Event).where(Event.id == event_b_id)
    
    event_a_result = await db.execute(event_a_query)
    event_b_result = await db.execute(event_b_query)
    
    if not event_a_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Event A not found")
    
    if not event_b_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Event B not found")
    
    # Create relationship
    relationship = TimelineRelationship(
        event_a_id=event_a_id,
        event_b_id=event_b_id,
        relationship_type=relationship_type,
        confidence=confidence
    )
    
    db.add(relationship)
    await db.commit()
    await db.refresh(relationship)
    
    return {"message": "Timeline relationship created successfully", "relationship": relationship.to_dict()}


@router.delete("/relationships/{relationship_id}")
async def delete_timeline_relationship(
    relationship_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a timeline relationship"""
    query = select(TimelineRelationship).where(TimelineRelationship.id == relationship_id)
    result = await db.execute(query)
    relationship = result.scalar_one_or_none()
    
    if not relationship:
        raise HTTPException(status_code=404, detail="Timeline relationship not found")
    
    await db.delete(relationship)
    await db.commit()
    
    return {"message": "Timeline relationship deleted successfully"}


@router.get("/contradictions")
async def detect_timeline_contradictions(
    plot_id: Optional[uuid.UUID] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """Detect timeline contradictions and inconsistencies"""
    # Get all events for the plot
    query = select(Event).where(Event.plot_id == plot_id) if plot_id else select(Event)
    result = await db.execute(query)
    events = result.scalars().all()
    
    # Get all timeline relationships
    relationships_query = select(TimelineRelationship).where(
        or_(
            TimelineRelationship.event_a_id.in_([e.id for e in events]),
            TimelineRelationship.event_b_id.in_([e.id for e in events])
        )
    )
    relationships_result = await db.execute(relationships_query)
    relationships = relationships_result.scalars().all()
    
    contradictions = []
    
    # Check for direct contradictions
    for rel in relationships:
        event_a = next((e for e in events if e.id == rel.event_a_id), None)
        event_b = next((e for e in events if e.id == rel.event_b_id), None)
        
        if not event_a or not event_b:
            continue
        
        # Check if relationship contradicts actual event times
        if event_a.event_time and event_b.event_time:
            if rel.relationship_type == "before" and event_a.event_time >= event_b.event_time:
                contradictions.append({
                    "type": "time_contradiction",
                    "description": f"Event '{event_a.title}' is marked as before '{event_b.title}' but occurs at or after it",
                    "event_a": event_a.title,
                    "event_b": event_b.title,
                    "relationship_type": rel.relationship_type,
                    "event_a_time": event_a.event_time.isoformat(),
                    "event_b_time": event_b.event_time.isoformat()
                })
            elif rel.relationship_type == "after" and event_a.event_time <= event_b.event_time:
                contradictions.append({
                    "type": "time_contradiction",
                    "description": f"Event '{event_a.title}' is marked as after '{event_b.title}' but occurs at or before it",
                    "event_a": event_a.title,
                    "event_b": event_b.title,
                    "relationship_type": rel.relationship_type,
                    "event_a_time": event_a.event_time.isoformat(),
                    "event_b_time": event_b.event_time.isoformat()
                })
    
    # Check for circular dependencies
    # This is a simplified check - in a real implementation, you'd use graph algorithms
    for rel1 in relationships:
        for rel2 in relationships:
            if (rel1.event_b_id == rel2.event_a_id and 
                rel1.relationship_type == "before" and 
                rel2.relationship_type == "before"):
                # Check if this creates a cycle
                event_a = next((e for e in events if e.id == rel1.event_a_id), None)
                event_c = next((e for e in events if e.id == rel2.event_b_id), None)
                
                if event_a and event_c and event_a.id == event_c.id:
                    contradictions.append({
                        "type": "circular_dependency",
                        "description": f"Circular dependency detected involving event '{event_a.title}'",
                        "events": [event_a.title]
                    })
    
    return {
        "contradictions": contradictions,
        "total_events": len(events),
        "total_relationships": len(relationships)
    }


@router.get("/suggestions")
async def get_timeline_suggestions(
    plot_id: Optional[uuid.UUID] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """Get AI-powered timeline suggestions"""
    from app.core.ai import AIProvider
    
    ai_provider = AIProvider.get_instance()
    
    if not ai_provider.is_available():
        raise HTTPException(status_code=503, detail="AI features not available")
    
    # Get events for the plot
    query = select(Event).where(Event.plot_id == plot_id) if plot_id else select(Event)
    result = await db.execute(query)
    events = result.scalars().all()
    
    if not events:
        return {"suggestions": []}
    
    # Create context for AI
    context = {
        "events": [event.to_dict() for event in events],
        "plot_id": str(plot_id) if plot_id else None
    }
    
    # Get AI suggestions
    prompt = f"""
    Analyze this timeline and suggest improvements:
    
    Events: {[e.title for e in events]}
    
    Please suggest:
    1. Missing events that would improve the story flow
    2. Events that might be in the wrong order
    3. Gaps in the timeline that need filling
    4. Pacing improvements
    
    Return your suggestions as a JSON array.
    """
    
    try:
        suggestions_text = await ai_provider.generate_text(prompt, max_tokens=500)
        # Parse the AI response (in a real implementation, you'd have better error handling)
        suggestions = eval(suggestions_text) if suggestions_text.startswith('[') else []
    except Exception as e:
        suggestions = [{"type": "error", "message": f"Failed to generate suggestions: {str(e)}"}]
    
    return {"suggestions": suggestions}