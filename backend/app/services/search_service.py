"""
Search Service for content indexing and advanced search capabilities
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload

from app.core.search_engine import search_engine, SearchResult, EmbeddingModel
from app.core.database import get_db
from app.models.character import Character
from app.models.event import Event
from app.models.chapter import Chapter
from app.models.plot import Plot
from app.models.place import Place
from app.models.embedding import EntityEmbedding

logger = logging.getLogger(__name__)


class SearchService:
    """Service for managing search functionality and content indexing"""
    
    def __init__(self):
        self.search_engine = search_engine
        self.indexing_queue = asyncio.Queue()
        self._indexing_task = None
    
    async def start_indexing_service(self):
        """Start background indexing service"""
        if self._indexing_task is None or self._indexing_task.done():
            self._indexing_task = asyncio.create_task(self._process_indexing_queue())
            logger.info("Search indexing service started")
    
    async def stop_indexing_service(self):
        """Stop background indexing service"""
        if self._indexing_task and not self._indexing_task.done():
            self._indexing_task.cancel()
            try:
                await self._indexing_task
            except asyncio.CancelledError:
                pass
            logger.info("Search indexing service stopped")
    
    async def _process_indexing_queue(self):
        """Process indexing queue in background"""
        while True:
            try:
                # Get next indexing task
                task = await asyncio.wait_for(self.indexing_queue.get(), timeout=1.0)
                
                # Process the task
                await self._index_entity_content(
                    task["entity_type"],
                    task["entity_id"],
                    task["content"],
                    task["db"]
                )
                
                self.indexing_queue.task_done()
                
            except asyncio.TimeoutError:
                # No tasks in queue, continue
                continue
            except Exception as e:
                logger.error(f"Error processing indexing task: {e}")
    
    async def index_entity(
        self, 
        entity_type: str, 
        entity_id: str, 
        content: str, 
        db: AsyncSession
    ):
        """Queue entity for indexing"""
        await self.indexing_queue.put({
            "entity_type": entity_type,
            "entity_id": entity_id,
            "content": content,
            "db": db
        })
    
    async def _index_entity_content(
        self, 
        entity_type: str, 
        entity_id: str, 
        content: str, 
        db: AsyncSession
    ):
        """Index entity content for search"""
        try:
            # Check if already indexed
            existing = await db.execute(
                select(EntityEmbedding).where(
                    EntityEmbedding.entity_type == entity_type,
                    EntityEmbedding.entity_id == entity_id
                )
            )
            
            if existing.scalar_one_or_none():
                # Update existing
                await db.execute(
                    delete(EntityEmbedding).where(
                        EntityEmbedding.entity_type == entity_type,
                        EntityEmbedding.entity_id == entity_id
                    )
                )
            
            # Index with search engine
            await self.search_engine.index_content(entity_type, entity_id, content, db)
            
            logger.info(f"Indexed {entity_type}:{entity_id}")
            
        except Exception as e:
            logger.error(f"Failed to index {entity_type}:{entity_id}: {e}")
    
    async def search(
        self,
        query: str,
        entity_types: List[str] = None,
        search_type: str = "hybrid",
        filters: Dict[str, Any] = None,
        limit: int = 10,
        db: AsyncSession = None
    ) -> List[SearchResult]:
        """Perform search with the specified parameters"""
        
        if not db:
            async for session in get_db():
                db = session
                break
        
        # Apply filters if provided
        if filters:
            query = await self._apply_filters(query, filters, db)
        
        # Perform search based on type
        if search_type == "semantic":
            return await self.search_engine.semantic_search(
                query, entity_types, limit=limit, db=db
            )
        elif search_type == "lexical":
            return await self.search_engine.lexical_search(
                query, entity_types, limit=limit, db=db
            )
        else:  # hybrid
            return await self.search_engine.hybrid_search(
                query, entity_types, limit=limit, db=db
            )
    
    async def _apply_filters(self, query: str, filters: Dict[str, Any], db: AsyncSession) -> str:
        """Apply search filters to enhance query"""
        # This could be enhanced to use more sophisticated filtering
        # For now, we'll just add filter terms to the query
        
        filter_terms = []
        
        if "date_range" in filters:
            date_range = filters["date_range"]
            if "start" in date_range:
                filter_terms.append(f"after {date_range['start']}")
            if "end" in date_range:
                filter_terms.append(f"before {date_range['end']}")
        
        if "character_id" in filters:
            filter_terms.append(f"character {filters['character_id']}")
        
        if "plot_id" in filters:
            filter_terms.append(f"plot {filters['plot_id']}")
        
        if "location" in filters:
            filter_terms.append(f"location {filters['location']}")
        
        if filter_terms:
            query = f"{query} {' '.join(filter_terms)}"
        
        return query
    
    async def get_search_suggestions(
        self, 
        partial_query: str, 
        limit: int = 5,
        db: AsyncSession = None
    ) -> List[str]:
        """Get search suggestions based on partial query"""
        
        if not db:
            async for session in get_db():
                db = session
                break
        
        suggestions = []
        
        # Get suggestions from entity names/titles
        entity_types = ["character", "event", "chapter", "plot", "place"]
        
        for entity_type in entity_types:
            entity_class = self.search_engine._get_entity_class(entity_type)
            if not entity_class:
                continue
            
            # Get title field name
            title_field = "name" if entity_type in ["character", "place"] else "title"
            
            # Search for partial matches
            query = select(entity_class).where(
                getattr(entity_class, title_field).ilike(f"%{partial_query}%")
            ).limit(limit)
            
            result = await db.execute(query)
            entities = result.scalars().all()
            
            for entity in entities:
                title = getattr(entity, title_field)
                if title and title not in suggestions:
                    suggestions.append(title)
        
        return suggestions[:limit]
    
    async def get_search_analytics(
        self, 
        time_period: str = "7d",
        db: AsyncSession = None
    ) -> Dict[str, Any]:
        """Get search analytics and insights"""
        
        # This would implement search analytics
        # For now, return basic stats
        
        return {
            "total_searches": 0,
            "popular_queries": [],
            "search_success_rate": 0.0,
            "average_response_time": 0.0
        }
    
    async def reindex_all_content(self, db: AsyncSession):
        """Reindex all content in the database"""
        
        logger.info("Starting full content reindexing...")
        
        # Get all entities and reindex them
        entity_types = [
            ("character", Character, ["name", "description", "background"]),
            ("event", Event, ["title", "summary", "description"]),
            ("chapter", Chapter, ["title", "summary", "draft_text"]),
            ("plot", Plot, ["title", "description"]),
            ("place", Place, ["name", "description", "geography"])
        ]
        
        total_indexed = 0
        
        for entity_type, entity_class, content_fields in entity_types:
            # Get all entities of this type
            query = select(entity_class)
            result = await db.execute(query)
            entities = result.scalars().all()
            
            for entity in entities:
                # Extract content
                content_parts = []
                for field in content_fields:
                    value = getattr(entity, field, None)
                    if value:
                        if isinstance(value, list):
                            content_parts.extend([str(item) for item in value])
                        else:
                            content_parts.append(str(value))
                
                content = " ".join(content_parts)
                
                if content.strip():
                    await self._index_entity_content(
                        entity_type, 
                        str(entity.id), 
                        content, 
                        db
                    )
                    total_indexed += 1
        
        logger.info(f"Reindexing complete. Indexed {total_indexed} entities.")
        return {"indexed_count": total_indexed}
    
    async def delete_entity_index(self, entity_type: str, entity_id: str, db: AsyncSession):
        """Delete entity from search index"""
        
        await db.execute(
            delete(EntityEmbedding).where(
                EntityEmbedding.entity_type == entity_type,
                EntityEmbedding.entity_id == entity_id
            )
        )
        await db.commit()
        
        logger.info(f"Deleted index for {entity_type}:{entity_id}")


# Global search service instance
search_service = SearchService()