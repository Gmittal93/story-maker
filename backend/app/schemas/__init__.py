"""
Pydantic schemas for API serialization
"""

from .character import CharacterCreate, CharacterUpdate, CharacterResponse, CharacterRelationshipCreate, CharacterRelationshipResponse
from .event import EventCreate, EventUpdate, EventResponse, EventParticipantCreate, EventTagCreate
from .chapter import ChapterCreate, ChapterUpdate, ChapterResponse, SubsectionCreate, SubsectionUpdate, SubsectionResponse
from .plot import PlotCreate, PlotUpdate, PlotResponse
from .place import PlaceCreate, PlaceUpdate, PlaceResponse
from .search import SearchRequest, SearchResponse
from .timeline import TimelineRequest, TimelineResponse
from .ai import AISuggestionRequest, AISuggestionResponse

__all__ = [
    "CharacterCreate", "CharacterUpdate", "CharacterResponse",
    "CharacterRelationshipCreate", "CharacterRelationshipResponse",
    "EventCreate", "EventUpdate", "EventResponse",
    "EventParticipantCreate", "EventTagCreate",
    "ChapterCreate", "ChapterUpdate", "ChapterResponse",
    "SubsectionCreate", "SubsectionUpdate", "SubsectionResponse",
    "PlotCreate", "PlotUpdate", "PlotResponse",
    "PlaceCreate", "PlaceUpdate", "PlaceResponse",
    "SearchRequest", "SearchResponse",
    "TimelineRequest", "TimelineResponse",
    "AISuggestionRequest", "AISuggestionResponse"
]