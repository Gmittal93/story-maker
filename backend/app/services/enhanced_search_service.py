"""
Enhanced Search Service with comprehensive field searching and filtering
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, or_, and_, func
from sqlalchemy.orm import selectinload

from app.core.search_engine import search_engine, SearchResult, EmbeddingModel
from app.core.search_fields import SearchFieldConfig, SEARCH_EXAMPLES
from app.core.database import get_db
from app.models.character import Character, CharacterRelationship
from app.models.event import Event, EventTag
from app.models.chapter import Chapter
from app.models.plot import Plot
from app.models.place import Place
from app.models.embedding import EntityEmbedding

logger = logging.getLogger(__name__)


class EnhancedSearchService:
    """Enhanced search service with comprehensive field searching"""
    
    def __init__(self):
        self.search_engine = search_engine
        self.field_config = SearchFieldConfig()
    
    async def comprehensive_search(
        self,
        query: str,
        entity_types: List[str] = None,
        search_type: str = "hybrid",
        filters: Dict[str, Any] = None,
        field_weights: Dict[str, float] = None,
        limit: int = 10,
        db: AsyncSession = None
    ) -> List[SearchResult]:
        """Perform comprehensive search across all relevant fields"""
        
        if not db:
            async for session in get_db():
                db = session
                break
        
        # Apply filters to enhance query
        enhanced_query = await self._enhance_query_with_filters(query, filters or {}, db)
        
        # Get search results
        if search_type == "semantic":
            results = await self._semantic_search_with_fields(
                enhanced_query, entity_types, field_weights, limit, db
            )
        elif search_type == "lexical":
            results = await self._lexical_search_with_fields(
                enhanced_query, entity_types, field_weights, limit, db
            )
        else:  # hybrid
            results = await self._hybrid_search_with_fields(
                enhanced_query, entity_types, field_weights, limit, db
            )
        
        # Apply post-processing
        results = await self._post_process_results(results, filters or {}, db)
        
        return results[:limit]
    
    async def _semantic_search_with_fields(
        self,
        query: str,
        entity_types: List[str],
        field_weights: Dict[str, float],
        limit: int,
        db: AsyncSession
    ) -> List[SearchResult]:
        """Semantic search with field-specific weighting"""
        
        # Generate query embedding
        query_embeddings = await self.search_engine.generate_embeddings([query])
        query_embedding = query_embeddings[0]
        
        results = []
        entity_types = entity_types or ["character", "event", "chapter", "plot", "place"]
        
        for entity_type in entity_types:
            # Get all searchable fields for this entity type
            searchable_fields = self.field_config.get_searchable_fields(entity_type)
            field_weights_for_type = self.field_config.get_field_weights(entity_type)
            
            # Build content for each entity by combining all searchable fields
            entities = await self._get_entities_with_content(entity_type, db)
            
            for entity in entities:
                # Extract and weight content from all fields
                weighted_content = self._extract_weighted_content(
                    entity, entity_type, searchable_fields, field_weights_for_type
                )
                
                if weighted_content.strip():
                    # Generate embedding for this entity's content
                    content_embeddings = await self.search_engine.generate_embeddings([weighted_content])
                    content_embedding = content_embeddings[0]
                    
                    # Calculate similarity
                    similarity = self._calculate_cosine_similarity(query_embedding, content_embedding)
                    
                    if similarity > 0.3:  # Threshold for relevance
                        results.append(SearchResult(
                            entity_type=entity_type,
                            entity_id=str(entity.id),
                            title=self._extract_entity_title(entity, entity_type),
                            content=weighted_content,
                            similarity_score=similarity,
                            search_type="semantic",
                            metadata=entity.metadata or {},
                            highlights=self._generate_field_highlights(query, entity, entity_type)
                        ))
        
        # Sort by similarity score
        results.sort(key=lambda x: x.similarity_score, reverse=True)
        return results
    
    async def _lexical_search_with_fields(
        self,
        query: str,
        entity_types: List[str],
        field_weights: Dict[str, float],
        limit: int,
        db: AsyncSession
    ) -> List[SearchResult]:
        """Lexical search with field-specific weighting"""
        
        results = []
        entity_types = entity_types or ["character", "event", "chapter", "plot", "place"]
        
        for entity_type in entity_types:
            searchable_fields = self.field_config.get_searchable_fields(entity_type)
            field_weights_for_type = self.field_config.get_field_weights(entity_type)
            
            # Get entity class
            entity_class = self._get_entity_class(entity_type)
            if not entity_class:
                continue
            
            # Build search conditions for all fields
            search_conditions = []
            for field_name in searchable_fields:
                field = getattr(entity_class, field_name, None)
                if field:
                    # Handle array fields (like personality_traits)
                    if hasattr(field, 'any'):  # Array field
                        search_conditions.append(field.any(func.lower(func.cast(func.text(func.unnest(field)), str)).ilike(f"%{query.lower()}%")))
                    else:
                        search_conditions.append(field.ilike(f"%{query}%"))
            
            if search_conditions:
                # Execute search
                search_query = select(entity_class).where(or_(*search_conditions)).limit(limit * 2)
                result = await db.execute(search_query)
                entities = result.scalars().all()
                
                for entity in entities:
                    # Calculate relevance score based on field matches
                    relevance_score = self._calculate_lexical_relevance(
                        query, entity, entity_type, searchable_fields, field_weights_for_type
                    )
                    
                    if relevance_score > 0:
                        weighted_content = self._extract_weighted_content(
                            entity, entity_type, searchable_fields, field_weights_for_type
                        )
                        
                        results.append(SearchResult(
                            entity_type=entity_type,
                            entity_id=str(entity.id),
                            title=self._extract_entity_title(entity, entity_type),
                            content=weighted_content,
                            similarity_score=relevance_score,
                            search_type="lexical",
                            metadata=entity.metadata or {},
                            highlights=self._generate_field_highlights(query, entity, entity_type)
                        ))
        
        # Sort by relevance score
        results.sort(key=lambda x: x.similarity_score, reverse=True)
        return results
    
    async def _hybrid_search_with_fields(
        self,
        query: str,
        entity_types: List[str],
        field_weights: Dict[str, float],
        limit: int,
        db: AsyncSession
    ) -> List[SearchResult]:
        """Hybrid search combining semantic and lexical with field weighting"""
        
        # Get semantic results
        semantic_results = await self._semantic_search_with_fields(
            query, entity_types, field_weights, limit * 2, db
        )
        
        # Get lexical results
        lexical_results = await self._lexical_search_with_fields(
            query, entity_types, field_weights, limit * 2, db
        )
        
        # Combine and deduplicate
        combined_results = {}
        
        # Add semantic results with weight
        for result in semantic_results:
            key = f"{result.entity_type}:{result.entity_id}"
            result.similarity_score *= 0.7  # Semantic weight
            combined_results[key] = result
        
        # Add lexical results
        for result in lexical_results:
            key = f"{result.entity_type}:{result.entity_id}"
            if key not in combined_results:
                result.similarity_score *= 0.3  # Lexical weight
                combined_results[key] = result
            else:
                # Boost if found in both
                combined_results[key].similarity_score += 0.2
        
        # Sort by combined score
        final_results = list(combined_results.values())
        final_results.sort(key=lambda x: x.similarity_score, reverse=True)
        
        return final_results
    
    def _extract_weighted_content(
        self,
        entity,
        entity_type: str,
        searchable_fields: List[str],
        field_weights: Dict[str, float]
    ) -> str:
        """Extract and weight content from all searchable fields"""
        
        content_parts = []
        
        for field_name in searchable_fields:
            field_value = getattr(entity, field_name, None)
            if field_value:
                # Handle different field types
                if isinstance(field_value, list):
                    # Array fields (like personality_traits, aliases)
                    field_content = " ".join([str(item) for item in field_value])
                else:
                    field_content = str(field_value)
                
                if field_content.strip():
                    # Apply field weight by repeating content
                    weight = field_weights.get(field_name, 1.0)
                    weighted_content = " ".join([field_content] * int(weight))
                    content_parts.append(weighted_content)
        
        return " ".join(content_parts)
    
    def _calculate_lexical_relevance(
        self,
        query: str,
        entity,
        entity_type: str,
        searchable_fields: List[str],
        field_weights: Dict[str, float]
    ) -> float:
        """Calculate lexical relevance score based on field matches"""
        
        query_lower = query.lower()
        query_words = query_lower.split()
        total_score = 0.0
        total_weight = 0.0
        
        for field_name in searchable_fields:
            field_value = getattr(entity, field_name, None)
            if field_value:
                field_weight = field_weights.get(field_name, 1.0)
                
                if isinstance(field_value, list):
                    # Array fields
                    field_text = " ".join([str(item).lower() for item in field_value])
                else:
                    field_text = str(field_value).lower()
                
                # Calculate match score
                field_score = 0.0
                for word in query_words:
                    if word in field_text:
                        # Exact match gets higher score
                        if word == field_text.strip():
                            field_score += 2.0
                        elif word in field_text.split():
                            field_score += 1.5
                        else:
                            field_score += 1.0
                
                total_score += field_score * field_weight
                total_weight += field_weight
        
        return total_score / total_weight if total_weight > 0 else 0.0
    
    def _calculate_cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        import numpy as np
        
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)
        
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def _generate_field_highlights(
        self,
        query: str,
        entity,
        entity_type: str
    ) -> List[str]:
        """Generate highlights from specific fields"""
        
        highlights = []
        query_lower = query.lower()
        query_words = query_lower.split()
        
        # Get highlightable fields
        highlightable_fields = self.field_config.get_highlightable_fields(entity_type)
        
        for field_name in highlightable_fields:
            field_value = getattr(entity, field_name, None)
            if field_value:
                if isinstance(field_value, list):
                    field_text = " ".join([str(item) for item in field_value])
                else:
                    field_text = str(field_value)
                
                # Check if any query words are in this field
                if any(word in field_text.lower() for word in query_words):
                    # Truncate if too long
                    if len(field_text) > 150:
                        field_text = field_text[:150] + "..."
                    
                    highlights.append(f"{field_name}: {field_text}")
                    
                    if len(highlights) >= 5:  # Limit highlights
                        break
        
        return highlights
    
    async def _get_entities_with_content(
        self,
        entity_type: str,
        db: AsyncSession
    ) -> List[Any]:
        """Get all entities of a type with their content loaded"""
        
        entity_class = self._get_entity_class(entity_type)
        if not entity_class:
            return []
        
        # Load entities with related data
        query = select(entity_class)
        
        # Add specific loading for different entity types
        if entity_type == "character":
            query = query.options(
                selectinload(Character.relationships_as_a),
                selectinload(Character.relationships_as_b)
            )
        elif entity_type == "event":
            query = query.options(
                selectinload(Event.participants),
                selectinload(Event.tags)
            )
        
        result = await db.execute(query)
        return result.scalars().all()
    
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
    
    async def _enhance_query_with_filters(
        self,
        query: str,
        filters: Dict[str, Any],
        db: AsyncSession
    ) -> str:
        """Enhance query with filter information"""
        
        enhanced_query = query
        
        # Add character-specific filters
        if "character_id" in filters:
            character = await self._get_entity_by_id("character", filters["character_id"], db)
            if character:
                enhanced_query += f" character:{character.name}"
        
        # Add plot-specific filters
        if "plot_id" in filters:
            plot = await self._get_entity_by_id("plot", filters["plot_id"], db)
            if plot:
                enhanced_query += f" plot:{plot.title}"
        
        # Add location filters
        if "location" in filters:
            enhanced_query += f" location:{filters['location']}"
        
        # Add date range filters
        if "date_range" in filters:
            date_range = filters["date_range"]
            if "start" in date_range:
                enhanced_query += f" after:{date_range['start']}"
            if "end" in date_range:
                enhanced_query += f" before:{date_range['end']}"
        
        return enhanced_query
    
    async def _get_entity_by_id(self, entity_type: str, entity_id: str, db: AsyncSession):
        """Get entity by ID and type"""
        entity_class = self._get_entity_class(entity_type)
        if not entity_class:
            return None
        
        query = select(entity_class).where(entity_class.id == entity_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()
    
    async def _post_process_results(
        self,
        results: List[SearchResult],
        filters: Dict[str, Any],
        db: AsyncSession
    ) -> List[SearchResult]:
        """Apply post-processing filters to results"""
        
        # Apply additional filters that couldn't be handled in the query
        filtered_results = []
        
        for result in results:
            # Apply entity-specific filters
            if self._matches_filters(result, filters, db):
                filtered_results.append(result)
        
        return filtered_results
    
    def _matches_filters(self, result: SearchResult, filters: Dict[str, Any], db: AsyncSession) -> bool:
        """Check if result matches additional filters"""
        
        # This would implement additional filtering logic
        # For now, return True (no additional filtering)
        return True
    
    async def get_search_field_info(self, entity_type: str) -> Dict[str, Any]:
        """Get information about searchable fields for an entity type"""
        
        searchable_fields = self.field_config.get_searchable_fields(entity_type)
        field_weights = self.field_config.get_field_weights(entity_type)
        highlightable_fields = self.field_config.get_highlightable_fields(entity_type)
        
        field_info = {}
        for field_name in searchable_fields:
            field_info[field_name] = {
                "weight": field_weights.get(field_name, 1.0),
                "highlightable": field_name in highlightable_fields,
                "description": self.field_config.get_field_description(entity_type, field_name)
            }
        
        return {
            "entity_type": entity_type,
            "searchable_fields": field_info,
            "example_query": SEARCH_EXAMPLES.get(entity_type, {}).get("query", ""),
            "searches_in": SEARCH_EXAMPLES.get(entity_type, {}).get("searches_in", [])
        }


# Global enhanced search service instance
enhanced_search_service = EnhancedSearchService()