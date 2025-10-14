"""
Enhanced Search Engine with multiple embedding models and content indexing
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from sentence_transformers import SentenceTransformer
import openai
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text, or_, and_
import uuid

from app.core.config import settings
from app.core.database import get_db
from app.models.character import Character
from app.models.event import Event
from app.models.chapter import Chapter
from app.models.plot import Plot
from app.models.place import Place
from app.models.embedding import EntityEmbedding

logger = logging.getLogger(__name__)


class EmbeddingModel(str, Enum):
    SENTENCE_TRANSFORMERS = "sentence-transformers"
    OPENAI_ADA_002 = "openai-ada-002"
    OPENAI_3_SMALL = "openai-3-small"
    SNOWFLAKE_ARCTIC = "snowflake-arctic"
    LOCAL_EMBEDDING = "local-embedding"


@dataclass
class SearchResult:
    """Enhanced search result with metadata"""
    entity_type: str
    entity_id: str
    title: str
    content: str
    similarity_score: float
    search_type: str  # semantic, lexical, hybrid
    metadata: Dict[str, Any]
    highlights: List[str] = None
    context: str = None


class EnhancedSearchEngine:
    """Enhanced search engine with multiple embedding models and content indexing"""
    
    def __init__(self):
        self.embedding_models = {}
        self.content_index = {}
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize available embedding models"""
        try:
            # Local sentence transformers model
            self.embedding_models[EmbeddingModel.SENTENCE_TRANSFORMERS] = SentenceTransformer(
                settings.EMBEDDING_MODEL
            )
            logger.info(f"Initialized {EmbeddingModel.SENTENCE_TRANSFORMERS} model")
        except Exception as e:
            logger.error(f"Failed to initialize sentence transformers: {e}")
        
        # OpenAI models (will be initialized when needed)
        if settings.OPENAI_API_KEY:
            openai.api_key = settings.OPENAI_API_KEY
            self.embedding_models[EmbeddingModel.OPENAI_ADA_002] = "openai-ada-002"
            self.embedding_models[EmbeddingModel.OPENAI_3_SMALL] = "text-embedding-3-small"
            logger.info("OpenAI embedding models available")
    
    async def generate_embeddings(
        self, 
        texts: List[str], 
        model: EmbeddingModel = EmbeddingModel.SENTENCE_TRANSFORMERS
    ) -> List[List[float]]:
        """Generate embeddings using specified model"""
        
        if model == EmbeddingModel.SENTENCE_TRANSFORMERS:
            if model not in self.embedding_models:
                raise ValueError("Sentence transformers model not available")
            
            embeddings = self.embedding_models[model].encode(texts)
            return embeddings.tolist()
        
        elif model in [EmbeddingModel.OPENAI_ADA_002, EmbeddingModel.OPENAI_3_SMALL]:
            if not settings.OPENAI_API_KEY:
                raise ValueError("OpenAI API key not available")
            
            try:
                response = await openai.Embedding.acreate(
                    model=self.embedding_models[model],
                    input=texts
                )
                return [item["embedding"] for item in response["data"]]
            except Exception as e:
                logger.error(f"OpenAI embedding generation failed: {e}")
                raise
        
        elif model == EmbeddingModel.SNOWFLAKE_ARCTIC:
            # Snowflake Arctic integration (if available)
            return await self._generate_arctic_embeddings(texts)
        
        else:
            raise ValueError(f"Unsupported embedding model: {model}")
    
    async def _generate_arctic_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using Snowflake Arctic (if available)"""
        # This would integrate with Snowflake Arctic API when available
        # For now, fallback to sentence transformers
        logger.warning("Snowflake Arctic not yet implemented, falling back to sentence transformers")
        return await self.generate_embeddings(texts, EmbeddingModel.SENTENCE_TRANSFORMERS)
    
    async def index_content(self, entity_type: str, entity_id: str, content: str, db: AsyncSession):
        """Index content for search"""
        try:
            # Generate embeddings for the content
            embeddings = await self.generate_embeddings([content])
            embedding = embeddings[0]
            
            # Store in database
            entity_embedding = EntityEmbedding(
                entity_type=entity_type,
                entity_id=entity_id,
                content=content,
                embedding=embedding
            )
            
            db.add(entity_embedding)
            await db.commit()
            
            # Update content index
            self.content_index[f"{entity_type}:{entity_id}"] = {
                "content": content,
                "embedding": embedding,
                "indexed_at": asyncio.get_event_loop().time()
            }
            
            logger.info(f"Indexed content for {entity_type}:{entity_id}")
            
        except Exception as e:
            logger.error(f"Failed to index content for {entity_type}:{entity_id}: {e}")
            raise
    
    async def semantic_search(
        self,
        query: str,
        entity_types: List[str] = None,
        model: EmbeddingModel = EmbeddingModel.SENTENCE_TRANSFORMERS,
        similarity_threshold: float = 0.7,
        limit: int = 10,
        db: AsyncSession = None
    ) -> List[SearchResult]:
        """Perform semantic search using embeddings"""
        
        if not db:
            async for session in get_db():
                db = session
                break
        
        # Generate query embedding
        query_embeddings = await self.generate_embeddings([query], model)
        query_embedding = query_embeddings[0]
        
        # Convert to PostgreSQL array format
        embedding_str = "[" + ",".join(map(str, query_embedding)) + "]"
        
        results = []
        entity_types = entity_types or ["character", "event", "chapter", "plot", "place"]
        
        for entity_type in entity_types:
            # Build dynamic query based on entity type
            table_name = f"{entity_type}s"
            
            query_sql = text(f"""
                SELECT e.*, 
                       (e.embedding <=> :embedding) as distance,
                       e.content
                FROM entity_embeddings e
                WHERE e.entity_type = :entity_type
                  AND e.embedding <=> :embedding < :threshold
                ORDER BY distance
                LIMIT :limit
            """)
            
            result = await db.execute(query_sql, {
                "embedding": embedding_str,
                "entity_type": entity_type,
                "threshold": similarity_threshold,
                "limit": limit
            })
            
            for row in result.fetchall():
                # Get the actual entity data
                entity_data = await self._get_entity_data(entity_type, row.entity_id, db)
                
                if entity_data:
                    results.append(SearchResult(
                        entity_type=entity_type,
                        entity_id=str(row.entity_id),
                        title=entity_data.get("title", ""),
                        content=row.content,
                        similarity_score=1 - row.distance,
                        search_type="semantic",
                        metadata=entity_data.get("metadata", {}),
                        highlights=self._generate_highlights(query, row.content)
                    ))
        
        # Sort by similarity score
        results.sort(key=lambda x: x.similarity_score, reverse=True)
        return results[:limit]
    
    async def lexical_search(
        self,
        query: str,
        entity_types: List[str] = None,
        limit: int = 10,
        db: AsyncSession = None
    ) -> List[SearchResult]:
        """Perform lexical search using PostgreSQL full-text search"""
        
        if not db:
            async for session in get_db():
                db = session
                break
        
        results = []
        entity_types = entity_types or ["character", "event", "chapter", "plot", "place"]
        
        # Define search fields for each entity type
        search_fields = {
            "character": ["name", "description", "background", "personality_traits"],
            "event": ["title", "summary", "description"],
            "chapter": ["title", "summary", "draft_text"],
            "plot": ["title", "description"],
            "place": ["name", "description", "geography"]
        }
        
        for entity_type in entity_types:
            if entity_type not in search_fields:
                continue
            
            # Build search conditions
            conditions = []
            for field in search_fields[entity_type]:
                conditions.append(f"{field} ILIKE :query")
            
            where_clause = " OR ".join(conditions)
            
            # Get entity class
            entity_class = self._get_entity_class(entity_type)
            if not entity_class:
                continue
            
            # Execute search
            search_query = select(entity_class).where(
                or_(*[getattr(entity_class, field).ilike(f"%{query}%") 
                     for field in search_fields[entity_type]])
            ).limit(limit)
            
            result = await db.execute(search_query)
            entities = result.scalars().all()
            
            for entity in entities:
                # Extract content for highlighting
                content = self._extract_entity_content(entity, entity_type)
                
                results.append(SearchResult(
                    entity_type=entity_type,
                    entity_id=str(entity.id),
                    title=self._extract_entity_title(entity, entity_type),
                    content=content,
                    similarity_score=1.0,  # Lexical search doesn't provide similarity scores
                    search_type="lexical",
                    metadata=entity.metadata or {},
                    highlights=self._generate_highlights(query, content)
                ))
        
        return results[:limit]
    
    async def hybrid_search(
        self,
        query: str,
        entity_types: List[str] = None,
        semantic_weight: float = 0.7,
        lexical_weight: float = 0.3,
        limit: int = 10,
        db: AsyncSession = None
    ) -> List[SearchResult]:
        """Perform hybrid search combining semantic and lexical results"""
        
        # Get semantic results
        semantic_results = await self.semantic_search(
            query, entity_types, limit=limit * 2, db=db
        )
        
        # Get lexical results
        lexical_results = await self.lexical_search(
            query, entity_types, limit=limit * 2, db=db
        )
        
        # Combine and deduplicate results
        combined_results = {}
        
        # Add semantic results with weight
        for result in semantic_results:
            key = f"{result.entity_type}:{result.entity_id}"
            result.similarity_score *= semantic_weight
            combined_results[key] = result
        
        # Add lexical results (don't override semantic results)
        for result in lexical_results:
            key = f"{result.entity_type}:{result.entity_id}"
            if key not in combined_results:
                result.similarity_score *= lexical_weight
                combined_results[key] = result
            else:
                # Boost existing result if it appears in both
                combined_results[key].similarity_score += lexical_weight * 0.5
        
        # Sort by combined score
        final_results = list(combined_results.values())
        final_results.sort(key=lambda x: x.similarity_score, reverse=True)
        
        return final_results[:limit]
    
    async def advanced_search(
        self,
        query: str,
        filters: Dict[str, Any] = None,
        entity_types: List[str] = None,
        search_type: str = "hybrid",
        limit: int = 10,
        db: AsyncSession = None
    ) -> List[SearchResult]:
        """Advanced search with filters and multiple search types"""
        
        # Apply filters to narrow down search space
        if filters:
            # This would implement filtering logic
            pass
        
        # Choose search type
        if search_type == "semantic":
            return await self.semantic_search(query, entity_types, limit=limit, db=db)
        elif search_type == "lexical":
            return await self.lexical_search(query, entity_types, limit=limit, db=db)
        else:
            return await self.hybrid_search(query, entity_types, limit=limit, db=db)
    
    def _get_entity_class(self, entity_type: str):
        """Get entity class by type"""
        entity_classes = {
            "character": Character,
            "event": Event,
            "chapter": Chapter,
            "plot": Plot,
            "place": Place
        }
        return entity_classes.get(entity_type)
    
    async def _get_entity_data(self, entity_type: str, entity_id: str, db: AsyncSession) -> Dict[str, Any]:
        """Get entity data by type and ID"""
        entity_class = self._get_entity_class(entity_type)
        if not entity_class:
            return None
        
        query = select(entity_class).where(entity_class.id == entity_id)
        result = await db.execute(query)
        entity = result.scalar_one_or_none()
        
        if not entity:
            return None
        
        return entity.to_dict()
    
    def _extract_entity_title(self, entity, entity_type: str) -> str:
        """Extract title from entity based on type"""
        title_fields = {
            "character": "name",
            "event": "title",
            "chapter": "title",
            "plot": "title",
            "place": "name"
        }
        
        field = title_fields.get(entity_type, "title")
        return getattr(entity, field, "")
    
    def _extract_entity_content(self, entity, entity_type: str) -> str:
        """Extract searchable content from entity"""
        content_fields = {
            "character": ["description", "background"],
            "event": ["summary", "description"],
            "chapter": ["summary", "draft_text"],
            "plot": ["description"],
            "place": ["description", "geography"]
        }
        
        fields = content_fields.get(entity_type, ["description"])
        content_parts = []
        
        for field in fields:
            value = getattr(entity, field, None)
            if value:
                content_parts.append(str(value))
        
        return " ".join(content_parts)
    
    def _generate_highlights(self, query: str, content: str) -> List[str]:
        """Generate highlighted snippets from content"""
        if not content or not query:
            return []
        
        # Simple highlighting - in production, use more sophisticated algorithms
        query_words = query.lower().split()
        content_lower = content.lower()
        
        highlights = []
        sentences = content.split('.')
        
        for sentence in sentences:
            if any(word in sentence.lower() for word in query_words):
                # Truncate long sentences
                if len(sentence) > 200:
                    sentence = sentence[:200] + "..."
                highlights.append(sentence.strip())
                
                if len(highlights) >= 3:  # Limit highlights
                    break
        
        return highlights


# Global search engine instance
search_engine = EnhancedSearchEngine()