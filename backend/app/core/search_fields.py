"""
Comprehensive search field definitions for all entity types
"""

from typing import Dict, List, Any
from dataclasses import dataclass


@dataclass
class SearchField:
    """Definition of a searchable field"""
    name: str
    weight: float = 1.0
    searchable: bool = True
    highlightable: bool = True
    description: str = ""


class SearchFieldConfig:
    """Configuration for search fields across all entity types"""
    
    # Character search fields
    CHARACTER_FIELDS = {
        "name": SearchField(
            name="name",
            weight=2.0,  # Higher weight for names
            description="Character name and aliases"
        ),
        "aliases": SearchField(
            name="aliases",
            weight=1.5,
            description="Character aliases and nicknames"
        ),
        "description": SearchField(
            name="description",
            weight=1.0,
            description="Character physical and personality description"
        ),
        "personality_traits": SearchField(
            name="personality_traits",
            weight=1.2,
            description="Personality traits and characteristics"
        ),
        "motivations": SearchField(
            name="motivations",
            weight=1.1,
            description="Character motivations and goals"
        ),
        "appearance": SearchField(
            name="appearance",
            weight=0.8,
            description="Physical appearance details"
        ),
        "background": SearchField(
            name="background",
            weight=1.0,
            description="Character background and history"
        ),
        "metadata": SearchField(
            name="metadata",
            weight=0.5,
            description="Additional character metadata"
        )
    }
    
    # Event search fields
    EVENT_FIELDS = {
        "title": SearchField(
            name="title",
            weight=2.0,
            description="Event title"
        ),
        "summary": SearchField(
            name="summary",
            weight=1.5,
            description="Event summary"
        ),
        "description": SearchField(
            name="description",
            weight=1.0,
            description="Detailed event description"
        ),
        "relative_time": SearchField(
            name="relative_time",
            weight=0.8,
            description="Relative time references"
        ),
        "metadata": SearchField(
            name="metadata",
            weight=0.5,
            description="Event metadata and tags"
        )
    }
    
    # Chapter search fields
    CHAPTER_FIELDS = {
        "title": SearchField(
            name="title",
            weight=2.0,
            description="Chapter title"
        ),
        "summary": SearchField(
            name="summary",
            weight=1.5,
            description="Chapter summary"
        ),
        "draft_text": SearchField(
            name="draft_text",
            weight=1.0,
            description="Chapter content and draft text"
        ),
        "metadata": SearchField(
            name="metadata",
            weight=0.5,
            description="Chapter metadata"
        )
    }
    
    # Plot search fields
    PLOT_FIELDS = {
        "title": SearchField(
            name="title",
            weight=2.0,
            description="Plot title"
        ),
        "description": SearchField(
            name="description",
            weight=1.0,
            description="Plot description"
        ),
        "thematic_tags": SearchField(
            name="thematic_tags",
            weight=1.3,
            description="Thematic tags and themes"
        ),
        "metadata": SearchField(
            name="metadata",
            weight=0.5,
            description="Plot metadata"
        )
    }
    
    # Place search fields
    PLACE_FIELDS = {
        "name": SearchField(
            name="name",
            weight=2.0,
            description="Place name"
        ),
        "category": SearchField(
            name="category",
            weight=1.2,
            description="Place category (city, forest, etc.)"
        ),
        "description": SearchField(
            name="description",
            weight=1.0,
            description="Place description"
        ),
        "geography": SearchField(
            name="geography",
            weight=1.1,
            description="Geographical details"
        ),
        "world_region": SearchField(
            name="world_region",
            weight=1.0,
            description="World region or continent"
        ),
        "metadata": SearchField(
            name="metadata",
            weight=0.5,
            description="Place metadata"
        )
    }
    
    # Relationship search fields (for character relationships)
    RELATIONSHIP_FIELDS = {
        "relationship_type": SearchField(
            name="relationship_type",
            weight=1.5,
            description="Type of relationship (friend, enemy, etc.)"
        ),
        "description": SearchField(
            name="description",
            weight=1.0,
            description="Relationship description"
        ),
        "emotional_tone": SearchField(
            name="emotional_tone",
            weight=1.2,
            description="Emotional tone of relationship"
        )
    }
    
    # Event tag search fields
    EVENT_TAG_FIELDS = {
        "tag": SearchField(
            name="tag",
            weight=1.5,
            description="Event tag name"
        )
    }
    
    # Map all entity types to their search fields
    ENTITY_SEARCH_FIELDS = {
        "character": CHARACTER_FIELDS,
        "event": EVENT_FIELDS,
        "chapter": CHAPTER_FIELDS,
        "plot": PLOT_FIELDS,
        "place": PLACE_FIELDS,
        "relationship": RELATIONSHIP_FIELDS,
        "event_tag": EVENT_TAG_FIELDS
    }
    
    @classmethod
    def get_searchable_fields(cls, entity_type: str) -> List[str]:
        """Get list of searchable field names for an entity type"""
        fields = cls.ENTITY_SEARCH_FIELDS.get(entity_type, {})
        return [field.name for field in fields.values() if field.searchable]
    
    @classmethod
    def get_field_weights(cls, entity_type: str) -> Dict[str, float]:
        """Get field weights for an entity type"""
        fields = cls.ENTITY_SEARCH_FIELDS.get(entity_type, {})
        return {field.name: field.weight for field in fields.values() if field.searchable}
    
    @classmethod
    def get_highlightable_fields(cls, entity_type: str) -> List[str]:
        """Get list of highlightable field names for an entity type"""
        fields = cls.ENTITY_SEARCH_FIELDS.get(entity_type, {})
        return [field.name for field in fields.values() if field.highlightable]
    
    @classmethod
    def get_field_description(cls, entity_type: str, field_name: str) -> str:
        """Get description for a specific field"""
        fields = cls.ENTITY_SEARCH_FIELDS.get(entity_type, {})
        field = fields.get(field_name)
        return field.description if field else ""


# Search field examples for documentation
SEARCH_EXAMPLES = {
    "character": {
        "query": "brave warrior",
        "searches_in": [
            "name: 'Aria the Brave'",
            "personality_traits: ['brave', 'determined']",
            "description: 'A courageous warrior who...'",
            "background: 'Trained as a warrior since childhood...'",
            "motivations: ['protect her village', 'prove herself']"
        ]
    },
    "event": {
        "query": "magic sword",
        "searches_in": [
            "title: 'The Discovery of the Magic Sword'",
            "summary: 'Aria finds the legendary magic sword...'",
            "description: 'The ancient magic sword glows with power...'",
            "metadata: {'tags': ['magic', 'weapon', 'discovery']}"
        ]
    },
    "plot": {
        "query": "betrayal revenge",
        "searches_in": [
            "title: 'The Betrayal Plot'",
            "description: 'A story of betrayal and revenge...'",
            "thematic_tags: ['betrayal', 'revenge', 'drama']"
        ]
    },
    "place": {
        "query": "enchanted forest",
        "searches_in": [
            "name: 'Enchanted Forest of Eldoria'",
            "category: 'forest'",
            "description: 'A mystical forest filled with ancient magic...'",
            "geography: 'Dense woodland with towering trees...'",
            "world_region: 'Northern Kingdoms'"
        ]
    },
    "chapter": {
        "query": "battle scene",
        "searches_in": [
            "title: 'Chapter 5: The Great Battle'",
            "summary: 'The epic battle between good and evil...'",
            "draft_text: 'Swords clashed as the battle raged on...'"
        ]
    }
}