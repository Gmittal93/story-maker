"""
Character management endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.models.character import Character, CharacterRelationship
from app.schemas.character import CharacterCreate, CharacterUpdate, CharacterResponse, CharacterRelationshipCreate, CharacterRelationshipResponse
from app.core.ai import AIProvider

router = APIRouter()


@router.get("/", response_model=List[CharacterResponse])
async def get_characters(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all characters with optional search"""
    query = select(Character).options(selectinload(Character.relationships_as_a), selectinload(Character.relationships_as_b))
    
    if search:
        query = query.where(
            or_(
                Character.name.ilike(f"%{search}%"),
                Character.description.ilike(f"%{search}%")
            )
        )
    
    query = query.offset(skip).limit(limit).order_by(Character.name)
    
    result = await db.execute(query)
    characters = result.scalars().all()
    
    return [CharacterResponse.model_validate(character) for character in characters]


@router.get("/{character_id}", response_model=CharacterResponse)
async def get_character(
    character_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific character by ID"""
    query = select(Character).options(
        selectinload(Character.relationships_as_a),
        selectinload(Character.relationships_as_b),
        selectinload(Character.event_participations)
    ).where(Character.id == character_id)
    
    result = await db.execute(query)
    character = result.scalar_one_or_none()
    
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    
    return CharacterResponse.model_validate(character)


@router.post("/", response_model=CharacterResponse)
async def create_character(
    character_data: CharacterCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new character"""
    character = Character(**character_data.dict())
    db.add(character)
    await db.commit()
    await db.refresh(character)
    
    return CharacterResponse.model_validate(character)


@router.put("/{character_id}", response_model=CharacterResponse)
async def update_character(
    character_id: uuid.UUID,
    character_data: CharacterUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a character"""
    query = select(Character).where(Character.id == character_id)
    result = await db.execute(query)
    character = result.scalar_one_or_none()
    
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    
    update_data = character_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(character, field, value)
    
    await db.commit()
    await db.refresh(character)
    
    return CharacterResponse.model_validate(character)


@router.delete("/{character_id}")
async def delete_character(
    character_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a character"""
    query = select(Character).where(Character.id == character_id)
    result = await db.execute(query)
    character = result.scalar_one_or_none()
    
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    
    await db.delete(character)
    await db.commit()
    
    return {"message": "Character deleted successfully"}


@router.get("/{character_id}/relationships", response_model=List[CharacterRelationshipResponse])
async def get_character_relationships(
    character_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get all relationships for a character"""
    query = select(CharacterRelationship).options(
        selectinload(CharacterRelationship.character_a),
        selectinload(CharacterRelationship.character_b)
    ).where(
        or_(
            CharacterRelationship.character_a_id == character_id,
            CharacterRelationship.character_b_id == character_id
        )
    )
    
    result = await db.execute(query)
    relationships = result.scalars().all()
    
    return [CharacterRelationshipResponse.model_validate(rel) for rel in relationships]


@router.post("/{character_id}/relationships", response_model=CharacterRelationshipResponse)
async def create_character_relationship(
    character_id: uuid.UUID,
    relationship_data: CharacterRelationshipCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a relationship between characters"""
    # Ensure character_a_id is the smaller UUID for consistency
    char_a_id = min(character_id, relationship_data.character_b_id)
    char_b_id = max(character_id, relationship_data.character_b_id)
    
    relationship = CharacterRelationship(
        character_a_id=char_a_id,
        character_b_id=char_b_id,
        **relationship_data.dict(exclude={"character_b_id"})
    )
    
    db.add(relationship)
    await db.commit()
    await db.refresh(relationship)
    
    return CharacterRelationshipResponse.model_validate(relationship)


@router.post("/{character_id}/ai-suggestions")
async def get_ai_suggestions(
    character_id: uuid.UUID,
    suggestion_type: str = Query("all", regex="^(all|personality|motivations|relationships)$"),
    db: AsyncSession = Depends(get_db)
):
    """Get AI suggestions for character development"""
    ai_provider = AIProvider.get_instance()
    
    if not ai_provider.is_available():
        raise HTTPException(status_code=503, detail="AI features not available")
    
    # Get character data
    query = select(Character).where(Character.id == character_id)
    result = await db.execute(query)
    character = result.scalar_one_or_none()
    
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    
    suggestions = {}
    
    if suggestion_type in ["all", "personality"]:
        prompt = f"Suggest personality traits for this character: {character.name}. Description: {character.description or 'No description provided'}"
        suggestions["personality"] = await ai_provider.generate_text(prompt, max_tokens=200)
    
    if suggestion_type in ["all", "motivations"]:
        prompt = f"Suggest motivations and goals for this character: {character.name}. Background: {character.background or 'No background provided'}"
        suggestions["motivations"] = await ai_provider.generate_text(prompt, max_tokens=200)
    
    if suggestion_type in ["all", "relationships"]:
        prompt = f"Suggest potential relationships for this character: {character.name}. Current relationships: {len(character.relationships_as_a + character.relationships_as_b)}"
        suggestions["relationships"] = await ai_provider.generate_text(prompt, max_tokens=200)
    
    return suggestions