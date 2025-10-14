"""
Enhanced search endpoints with multiple embedding models and content indexing
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
import uuid

from app.core.database import get_db
from app.core.search_engine import EmbeddingModel
from app.services.search_service import search_service
from app.schemas.search import SearchRequest, SearchResponse

router = APIRouter()


@router.post("/semantic", response_model=List[SearchResponse])
async def semantic_search(
    search_request: SearchRequest,
    model: EmbeddingModel = Query(EmbeddingModel.SENTENCE_TRANSFORMERS),
    db: AsyncSession = Depends(get_db)
):
    """Perform semantic search using specified embedding model"""
    try:
        results = await search_service.search(
            query=search_request.query,
            entity_types=search_request.entity_types,
            search_type="semantic",
            limit=search_request.limit or 10,
            db=db
        )
        
        # Convert SearchResult to SearchResponse
        return [
            SearchResponse(
                entity_type=result.entity_type,
                entity_id=result.entity_id,
                title=result.title,
                content=result.content,
                similarity_score=result.similarity_score,
                metadata=result.metadata
            )
            for result in results
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Semantic search failed: {str(e)}")


@router.post("/lexical", response_model=List[SearchResponse])
async def lexical_search(
    search_request: SearchRequest,
    db: AsyncSession = Depends(get_db)
):
    """Perform lexical search using PostgreSQL full-text search"""
    try:
        results = await search_service.search(
            query=search_request.query,
            entity_types=search_request.entity_types,
            search_type="lexical",
            limit=search_request.limit or 10,
            db=db
        )
        
        # Convert SearchResult to SearchResponse
        return [
            SearchResponse(
                entity_type=result.entity_type,
                entity_id=result.entity_id,
                title=result.title,
                content=result.content,
                similarity_score=result.similarity_score,
                metadata=result.metadata
            )
            for result in results
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lexical search failed: {str(e)}")


@router.post("/hybrid", response_model=List[SearchResponse])
async def hybrid_search(
    search_request: SearchRequest,
    db: AsyncSession = Depends(get_db)
):
    """Perform hybrid search combining semantic and lexical search"""
    try:
        results = await search_service.search(
            query=search_request.query,
            entity_types=search_request.entity_types,
            search_type="hybrid",
            limit=search_request.limit or 10,
            db=db
        )
        
        # Convert SearchResult to SearchResponse
        return [
            SearchResponse(
                entity_type=result.entity_type,
                entity_id=result.entity_id,
                title=result.title,
                content=result.content,
                similarity_score=result.similarity_score,
                metadata=result.metadata
            )
            for result in results
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Hybrid search failed: {str(e)}")


@router.post("/advanced", response_model=List[SearchResponse])
async def advanced_search(
    search_request: SearchRequest,
    filters: Dict[str, Any] = None,
    search_type: str = Query("hybrid", regex="^(semantic|lexical|hybrid)$"),
    db: AsyncSession = Depends(get_db)
):
    """Perform advanced search with filters and multiple search types"""
    try:
        results = await search_service.search(
            query=search_request.query,
            entity_types=search_request.entity_types,
            search_type=search_type,
            filters=filters or {},
            limit=search_request.limit or 10,
            db=db
        )
        
        # Convert SearchResult to SearchResponse
        return [
            SearchResponse(
                entity_type=result.entity_type,
                entity_id=result.entity_id,
                title=result.title,
                content=result.content,
                similarity_score=result.similarity_score,
                metadata=result.metadata
            )
            for result in results
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Advanced search failed: {str(e)}")


@router.get("/suggestions")
async def get_search_suggestions(
    query: str = Query(..., min_length=1),
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db)
):
    """Get search suggestions based on partial query"""
    try:
        suggestions = await search_service.get_search_suggestions(
            partial_query=query,
            limit=limit,
            db=db
        )
        
        return {"suggestions": suggestions}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get suggestions: {str(e)}")


@router.post("/index")
async def index_content(
    entity_type: str = Query(..., regex="^(character|event|chapter|plot|place)$"),
    entity_id: str = Query(...),
    content: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Manually index content for search"""
    try:
        await search_service.index_entity(entity_type, entity_id, content, db)
        return {"message": f"Content indexed for {entity_type}:{entity_id}"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Indexing failed: {str(e)}")


@router.post("/reindex")
async def reindex_all_content(
    db: AsyncSession = Depends(get_db)
):
    """Reindex all content in the database"""
    try:
        result = await search_service.reindex_all_content(db)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Reindexing failed: {str(e)}")


@router.get("/analytics")
async def get_search_analytics(
    time_period: str = Query("7d", regex="^(1d|7d|30d|90d)$"),
    db: AsyncSession = Depends(get_db)
):
    """Get search analytics and insights"""
    try:
        analytics = await search_service.get_search_analytics(
            time_period=time_period,
            db=db
        )
        return analytics
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get analytics: {str(e)}")


@router.get("/models")
async def get_available_models():
    """Get available embedding models"""
    return {
        "available_models": [
            {
                "name": "sentence-transformers",
                "description": "Local sentence transformers model (all-MiniLM-L6-v2)",
                "dimensions": 384,
                "type": "local"
            },
            {
                "name": "openai-ada-002",
                "description": "OpenAI text-embedding-ada-002",
                "dimensions": 1536,
                "type": "api"
            },
            {
                "name": "openai-3-small",
                "description": "OpenAI text-embedding-3-small",
                "dimensions": 1536,
                "type": "api"
            },
            {
                "name": "snowflake-arctic",
                "description": "Snowflake Arctic embeddings (coming soon)",
                "dimensions": "TBD",
                "type": "api"
            }
        ],
        "default_model": "sentence-transformers"
    }