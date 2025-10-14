"""
Search endpoints for semantic and lexical search
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text, or_
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.core.ai import AIProvider
from app.schemas.search import SearchRequest, SearchResponse
from app.models.character import Character
from app.models.event import Event
from app.models.chapter import Chapter
from app.models.plot import Plot
from app.models.place import Place

router = APIRouter()


@router.post("/semantic", response_model=List[SearchResponse])
async def semantic_search(
    search_request: SearchRequest,
    db: AsyncSession = Depends(get_db)
):
    """Perform semantic search using pgvector"""
    ai_provider = AIProvider.get_instance()
    
    if not ai_provider.is_available():
        raise HTTPException(status_code=503, detail="AI features not available")
    
    # Generate embedding for the search query
    embeddings = await ai_provider.generate_embeddings([search_request.query])
    query_embedding = embeddings[0]
    
    # Convert to PostgreSQL array format
    embedding_str = "[" + ",".join(map(str, query_embedding)) + "]"
    
    results = []
    
    # Search in each entity type if specified
    entity_types = search_request.entity_types or ["character", "event", "chapter", "plot", "place"]
    
    if "character" in entity_types:
        query = text("""
            SELECT c.*, 
                   (c.embedding <=> :embedding) as distance
            FROM characters c
            JOIN entity_embeddings e ON e.entity_id = c.id AND e.entity_type = 'character'
            WHERE e.embedding <=> :embedding < :threshold
            ORDER BY distance
            LIMIT :limit
        """)
        
        result = await db.execute(query, {
            "embedding": embedding_str,
            "threshold": search_request.similarity_threshold or 0.7,
            "limit": search_request.limit or 10
        })
        
        for row in result.fetchall():
            results.append(SearchResponse(
                entity_type="character",
                entity_id=str(row.id),
                title=row.name,
                content=row.description or "",
                similarity_score=1 - row.distance,
                metadata=row.metadata or {}
            ))
    
    if "event" in entity_types:
        query = text("""
            SELECT e.*, 
                   (emb.embedding <=> :embedding) as distance
            FROM events e
            JOIN entity_embeddings emb ON emb.entity_id = e.id AND emb.entity_type = 'event'
            WHERE emb.embedding <=> :embedding < :threshold
            ORDER BY distance
            LIMIT :limit
        """)
        
        result = await db.execute(query, {
            "embedding": embedding_str,
            "threshold": search_request.similarity_threshold or 0.7,
            "limit": search_request.limit or 10
        })
        
        for row in result.fetchall():
            results.append(SearchResponse(
                entity_type="event",
                entity_id=str(row.id),
                title=row.title,
                content=row.summary or row.description or "",
                similarity_score=1 - row.distance,
                metadata=row.metadata or {}
            ))
    
    # Sort results by similarity score
    results.sort(key=lambda x: x.similarity_score, reverse=True)
    
    return results[:search_request.limit or 10]


@router.post("/lexical", response_model=List[SearchResponse])
async def lexical_search(
    search_request: SearchRequest,
    db: AsyncSession = Depends(get_db)
):
    """Perform lexical search using PostgreSQL full-text search"""
    results = []
    entity_types = search_request.entity_types or ["character", "event", "chapter", "plot", "place"]
    
    if "character" in entity_types:
        query = select(Character).where(
            or_(
                Character.name.ilike(f"%{search_request.query}%"),
                Character.description.ilike(f"%{search_request.query}%"),
                Character.background.ilike(f"%{search_request.query}%")
            )
        ).limit(search_request.limit or 10)
        
        result = await db.execute(query)
        characters = result.scalars().all()
        
        for character in characters:
            results.append(SearchResponse(
                entity_type="character",
                entity_id=str(character.id),
                title=character.name,
                content=character.description or "",
                similarity_score=1.0,  # Lexical search doesn't provide similarity scores
                metadata=character.metadata or {}
            ))
    
    if "event" in entity_types:
        query = select(Event).where(
            or_(
                Event.title.ilike(f"%{search_request.query}%"),
                Event.summary.ilike(f"%{search_request.query}%"),
                Event.description.ilike(f"%{search_request.query}%")
            )
        ).limit(search_request.limit or 10)
        
        result = await db.execute(query)
        events = result.scalars().all()
        
        for event in events:
            results.append(SearchResponse(
                entity_type="event",
                entity_id=str(event.id),
                title=event.title,
                content=event.summary or event.description or "",
                similarity_score=1.0,
                metadata=event.metadata or {}
            ))
    
    if "chapter" in entity_types:
        query = select(Chapter).where(
            or_(
                Chapter.title.ilike(f"%{search_request.query}%"),
                Chapter.summary.ilike(f"%{search_request.query}%"),
                Chapter.draft_text.ilike(f"%{search_request.query}%")
            )
        ).limit(search_request.limit or 10)
        
        result = await db.execute(query)
        chapters = result.scalars().all()
        
        for chapter in chapters:
            results.append(SearchResponse(
                entity_type="chapter",
                entity_id=str(chapter.id),
                title=chapter.title,
                content=chapter.summary or chapter.draft_text or "",
                similarity_score=1.0,
                metadata=chapter.metadata or {}
            ))
    
    if "plot" in entity_types:
        query = select(Plot).where(
            or_(
                Plot.title.ilike(f"%{search_request.query}%"),
                Plot.description.ilike(f"%{search_request.query}%")
            )
        ).limit(search_request.limit or 10)
        
        result = await db.execute(query)
        plots = result.scalars().all()
        
        for plot in plots:
            results.append(SearchResponse(
                entity_type="plot",
                entity_id=str(plot.id),
                title=plot.title,
                content=plot.description or "",
                similarity_score=1.0,
                metadata=plot.metadata or {}
            ))
    
    if "place" in entity_types:
        query = select(Place).where(
            or_(
                Place.name.ilike(f"%{search_request.query}%"),
                Place.description.ilike(f"%{search_request.query}%"),
                Place.geography.ilike(f"%{search_request.query}%")
            )
        ).limit(search_request.limit or 10)
        
        result = await db.execute(query)
        places = result.scalars().all()
        
        for place in places:
            results.append(SearchResponse(
                entity_type="place",
                entity_id=str(place.id),
                title=place.name,
                content=place.description or "",
                similarity_score=1.0,
                metadata=place.metadata or {}
            ))
    
    return results[:search_request.limit or 10]


@router.post("/hybrid", response_model=List[SearchResponse])
async def hybrid_search(
    search_request: SearchRequest,
    db: AsyncSession = Depends(get_db)
):
    """Perform hybrid search combining semantic and lexical search"""
    # Get semantic results
    semantic_results = await semantic_search(search_request, db)
    
    # Get lexical results
    lexical_results = await lexical_search(search_request, db)
    
    # Combine and deduplicate results
    combined_results = {}
    
    # Add semantic results with higher weight
    for result in semantic_results:
        key = f"{result.entity_type}:{result.entity_id}"
        combined_results[key] = result
        combined_results[key].similarity_score *= 1.2  # Boost semantic results
    
    # Add lexical results (don't override semantic results)
    for result in lexical_results:
        key = f"{result.entity_type}:{result.entity_id}"
        if key not in combined_results:
            combined_results[key] = result
    
    # Sort by similarity score
    final_results = list(combined_results.values())
    final_results.sort(key=lambda x: x.similarity_score, reverse=True)
    
    return final_results[:search_request.limit or 10]