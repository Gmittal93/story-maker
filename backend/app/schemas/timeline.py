"""
Timeline Pydantic schemas
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class TimelineRequest(BaseModel):
    """Timeline request schema"""
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    plot_id: Optional[str] = None
    character_id: Optional[str] = None


class TimelineResponse(BaseModel):
    """Timeline response schema"""
    events: List[Dict[str, Any]]
    relationships: List[Dict[str, Any]]
    chapters: List[Dict[str, Any]]
    timeline_metadata: Dict[str, Any]