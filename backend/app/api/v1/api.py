"""
Main API router for v1
"""

from fastapi import APIRouter
from app.api.v1.endpoints import characters, events, chapters, plots, places, search, timeline, ai, websocket

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(characters.router, prefix="/characters", tags=["characters"])
api_router.include_router(events.router, prefix="/events", tags=["events"])
api_router.include_router(chapters.router, prefix="/chapters", tags=["chapters"])
api_router.include_router(plots.router, prefix="/plots", tags=["plots"])
api_router.include_router(places.router, prefix="/places", tags=["places"])
api_router.include_router(search.router, prefix="/search", tags=["search"])
api_router.include_router(timeline.router, prefix="/timeline", tags=["timeline"])
api_router.include_router(ai.router, prefix="/ai", tags=["ai"])