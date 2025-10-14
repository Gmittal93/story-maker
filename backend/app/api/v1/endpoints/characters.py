from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.models.character import Character, CharacterRelationship
from app.schemas.character import (
    CharacterCreate, CharacterUpdate, CharacterResponse, 
    CharacterRelationshipCreate, CharacterRelationshipResponse
)
from app.core.ai_manager import AIManager

router = APIRouter()


@router.get("/", response_model=List[CharacterResponse])
async def get_characters(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    role: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all characters with optional filtering"""
    stmt = select(Character)
    
    if role:
        stmt = stmt.where(Character.role == role)
    
    if search:
        stmt = stmt.where(
            or_(
                Character.name.ilike(f"%{search}%"),
                Character.description.ilike(f"%{search}%"),
                Character.personality.ilike(f"%{search}%")
            )
        )
    
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    characters = result.scalars().all()
    
    return characters


@router.get("/{character_id}", response_model=CharacterResponse)
async def get_character(
    character_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific character by ID"""
    stmt = select(Character).where(Character.id == character_id)
    result = await db.execute(stmt)
    character = result.scalar_one_or_none()
    
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    
    return character


@router.post("/", response_model=CharacterResponse)
async def create_character(
    character: CharacterCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new character"""
    db_character = Character(**character.dict())
    db.add(db_character)
    await db.commit()
    await db.refresh(db_character)
    
    return db_character


@router.put("/{character_id}", response_model=CharacterResponse)
async def update_character(
    character_id: uuid.UUID,
    character: CharacterUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a character"""
    stmt = select(Character).where(Character.id == character_id)
    result = await db.execute(stmt)
    db_character = result.scalar_one_or_none()
    
    if not db_character:
        raise HTTPException(status_code=404, detail="Character not found")
    
    update_data = character.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_character, field, value)
    
    await db.commit()
    await db.refresh(db_character)
    
    return db_character


@router.delete("/{character_id}")
async def delete_character(
    character_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a character"""
    stmt = select(Character).where(Character.id == character_id)
    result = await db.execute(stmt)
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
    stmt = select(CharacterRelationship).where(
        or_(
            CharacterRelationship.character_a_id == character_id,
            CharacterRelationship.character_b_id == character_id
        )
    ).options(
        selectinload(CharacterRelationship.character_a),
        selectinload(CharacterRelationship.character_b)
    )
    
    result = await db.execute(stmt)
    relationships = result.scalars().all()
    
    return relationships


@router.post("/{character_id}/relationships", response_model=CharacterRelationshipResponse)
async def create_character_relationship(
    character_id: uuid.UUID,
    relationship: CharacterRelationshipCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a relationship between two characters"""
    # Verify both characters exist
    stmt_a = select(Character).where(Character.id == character_id)
    stmt_b = select(Character).where(Character.id == relationship.character_b_id)
    
    result_a = await db.execute(stmt_a)
    result_b = await db.execute(stmt_b)
    
    if not result_a.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Character A not found")
    if not result_b.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Character B not found")
    
    db_relationship = CharacterRelationship(
        character_a_id=character_id,
        character_b_id=relationship.character_b_id,
        **relationship.dict(exclude={"character_b_id"})
    )
    
    db.add(db_relationship)
    await db.commit()
    await db.refresh(db_relationship)
    
    return db_relationship