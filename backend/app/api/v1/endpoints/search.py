from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.core.ai_manager import AIManager
from app.schemas.search import SearchResponse, SearchResult

router = APIRouter()


@router.get("/", response_model=SearchResponse)
async def search(
    q: str = Query(..., min_length=1),
    entity_type: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Search across all entities using semantic and lexical search"""
    results = []
    
    # Semantic search using pgvector
    if entity_type in [None, "characters"]:
        stmt = select(text("""
            SELECT id, name, description, 'character' as entity_type,
                   (embedding <=> (SELECT embedding FROM characters WHERE name ILIKE :query LIMIT 1)) as distance
            FROM characters
            WHERE embedding IS NOT NULL
            ORDER BY distance
            LIMIT :limit
        """))
        result = await db.execute(stmt, {"query": f"%{q}%", "limit": limit})
        character_results = result.fetchall()
        
        for row in character_results:
            results.append(SearchResult(
                id=row.id,
                title=row.name,
                description=row.description,
                entity_type=row.entity_type,
                relevance_score=1.0 - row.distance
            ))
    
    # Lexical search using full-text search
    if entity_type in [None, "events"]:
        stmt = select(text("""
            SELECT id, title, summary, 'event' as entity_type,
                   ts_rank(to_tsvector('english', title || ' ' || COALESCE(summary, '') || ' ' || COALESCE(description, '')), plainto_tsquery('english', :query)) as rank
            FROM events
            WHERE to_tsvector('english', title || ' ' || COALESCE(summary, '') || ' ' || COALESCE(description, '')) @@ plainto_tsquery('english', :query)
            ORDER BY rank DESC
            LIMIT :limit
        """))
        result = await db.execute(stmt, {"query": q, "limit": limit})
        event_results = result.fetchall()
        
        for row in event_results:
            results.append(SearchResult(
                id=row.id,
                title=row.title,
                description=row.summary,
                entity_type=row.entity_type,
                relevance_score=row.rank
            ))
    
    # Sort by relevance score
    results.sort(key=lambda x: x.relevance_score, reverse=True)
    
    return SearchResponse(
        query=q,
        results=results[:limit],
        total=len(results)
    )


@router.get("/semantic", response_model=SearchResponse)
async def semantic_search(
    q: str = Query(..., min_length=1),
    entity_type: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Semantic search using AI embeddings"""
    # This would use the AI manager to generate embeddings and search
    # For now, return a placeholder
    return SearchResponse(
        query=q,
        results=[],
        total=0
    )