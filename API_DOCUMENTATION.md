# Story Architect API Documentation

## Overview

The Story Architect API provides comprehensive endpoints for managing stories, characters, events, plots, and world-building elements. The API is built with FastAPI and supports both REST and WebSocket communication.

## Base URL

- Development: `http://localhost:8000/api/v1`
- Production: `https://your-domain.com/api/v1`

## Authentication

Currently, the API does not require authentication for development purposes. In production, you should implement proper authentication using JWT tokens or OAuth2.

## Response Format

All API responses follow a consistent format:

```json
{
  "data": {...},
  "message": "Success message",
  "status": "success"
}
```

Error responses:

```json
{
  "detail": "Error message",
  "status_code": 400
}
```

## Endpoints

### Characters

#### GET /characters
Get all characters with optional search and filtering.

**Query Parameters:**
- `skip` (int, optional): Number of records to skip (default: 0)
- `limit` (int, optional): Maximum number of records to return (default: 100, max: 1000)
- `search` (string, optional): Search term for name or description

**Response:**
```json
[
  {
    "id": "uuid",
    "name": "Character Name",
    "aliases": ["Alias1", "Alias2"],
    "description": "Character description",
    "personality_traits": ["trait1", "trait2"],
    "motivations": ["motivation1", "motivation2"],
    "appearance": "Physical description",
    "background": "Character background",
    "created_at": "2023-01-01T00:00:00Z",
    "updated_at": "2023-01-01T00:00:00Z",
    "created_by": "uuid"
  }
]
```

#### POST /characters
Create a new character.

**Request Body:**
```json
{
  "name": "Character Name",
  "aliases": ["Alias1", "Alias2"],
  "description": "Character description",
  "personality_traits": ["trait1", "trait2"],
  "motivations": ["motivation1", "motivation2"],
  "appearance": "Physical description",
  "background": "Character background",
  "metadata": {}
}
```

#### GET /characters/{character_id}
Get a specific character by ID.

#### PUT /characters/{character_id}
Update a character.

#### DELETE /characters/{character_id}
Delete a character.

#### GET /characters/{character_id}/relationships
Get all relationships for a character.

#### POST /characters/{character_id}/relationships
Create a relationship between characters.

**Request Body:**
```json
{
  "character_b_id": "uuid",
  "relationship_type": "friend",
  "description": "Relationship description",
  "intensity": 0.8,
  "emotional_tone": "positive"
}
```

#### POST /characters/{character_id}/ai-suggestions
Get AI suggestions for character development.

**Query Parameters:**
- `suggestion_type` (string, optional): Type of suggestions (all, personality, motivations, relationships)

### Events

#### GET /events
Get all events with optional search and filtering.

**Query Parameters:**
- `skip` (int, optional): Number of records to skip
- `limit` (int, optional): Maximum number of records to return
- `search` (string, optional): Search term
- `plot_id` (uuid, optional): Filter by plot ID

#### POST /events
Create a new event.

**Request Body:**
```json
{
  "title": "Event Title",
  "summary": "Event summary",
  "description": "Detailed description",
  "event_time": "2023-01-01T12:00:00Z",
  "relative_time": "3 days after previous event",
  "time_confidence": "exact",
  "importance_score": 0.8,
  "location_id": "uuid",
  "plot_id": "uuid",
  "chapter_id": "uuid"
}
```

#### GET /events/{event_id}
Get a specific event by ID.

#### PUT /events/{event_id}
Update an event.

#### DELETE /events/{event_id}
Delete an event.

#### POST /events/{event_id}/participants
Add a participant to an event.

**Request Body:**
```json
{
  "character_id": "uuid",
  "role": "protagonist",
  "importance": 0.9
}
```

#### POST /events/{event_id}/tags
Add a tag to an event.

**Request Body:**
```json
{
  "tag": "action"
}
```

### Chapters

#### GET /chapters
Get all chapters with optional search and filtering.

#### POST /chapters
Create a new chapter.

**Request Body:**
```json
{
  "title": "Chapter Title",
  "order_index": 1,
  "summary": "Chapter summary",
  "draft_text": "Chapter content",
  "plot_id": "uuid"
}
```

#### GET /chapters/{chapter_id}
Get a specific chapter by ID.

#### PUT /chapters/{chapter_id}
Update a chapter.

#### DELETE /chapters/{chapter_id}
Delete a chapter.

#### POST /chapters/reorder
Reorder chapters.

**Request Body:**
```json
[
  {"chapter_id": "uuid", "order_index": 1},
  {"chapter_id": "uuid", "order_index": 2}
]
```

#### GET /chapters/{chapter_id}/subsections
Get all subsections for a chapter.

#### POST /chapters/{chapter_id}/subsections
Create a new subsection.

#### PUT /chapters/subsections/{subsection_id}
Update a subsection.

#### DELETE /chapters/subsections/{subsection_id}
Delete a subsection.

### Plots

#### GET /plots
Get all plots with optional search and filtering.

#### POST /plots
Create a new plot.

**Request Body:**
```json
{
  "title": "Plot Title",
  "description": "Plot description",
  "status": "active",
  "thematic_tags": ["betrayal", "revenge"],
  "color_code": "#FF5733",
  "parent_plot_id": "uuid"
}
```

#### GET /plots/{plot_id}
Get a specific plot by ID.

#### PUT /plots/{plot_id}
Update a plot.

#### DELETE /plots/{plot_id}
Delete a plot.

#### GET /plots/{plot_id}/subplots
Get all subplots for a plot.

#### GET /plots/{plot_id}/timeline
Get timeline data for a plot.

### Places

#### GET /places
Get all places with optional search and filtering.

#### POST /places
Create a new place.

**Request Body:**
```json
{
  "name": "Place Name",
  "category": "city",
  "description": "Place description",
  "geography": "Geographical details",
  "world_region": "Northern Kingdom",
  "coordinates": {"x": 100.5, "y": 200.3}
}
```

#### GET /places/{place_id}
Get a specific place by ID.

#### PUT /places/{place_id}
Update a place.

#### DELETE /places/{place_id}
Delete a place.

#### GET /places/categories/list
Get all unique place categories.

#### GET /places/regions/list
Get all unique world regions.

### Search

#### POST /search/semantic
Perform semantic search using AI embeddings.

**Request Body:**
```json
{
  "query": "characters who betray their friends",
  "entity_types": ["character", "event"],
  "similarity_threshold": 0.7,
  "limit": 10
}
```

#### POST /search/lexical
Perform lexical search using PostgreSQL full-text search.

**Request Body:**
```json
{
  "query": "magic sword",
  "entity_types": ["place", "event"],
  "limit": 10
}
```

#### POST /search/hybrid
Perform hybrid search combining semantic and lexical search.

### Timeline

#### GET /timeline
Get timeline data with optional filtering.

**Query Parameters:**
- `start_date` (datetime, optional): Start date filter
- `end_date` (datetime, optional): End date filter
- `plot_id` (uuid, optional): Filter by plot ID
- `character_id` (uuid, optional): Filter by character ID

#### POST /timeline/relationships
Create a timeline relationship between events.

**Request Body:**
```json
{
  "event_a_id": "uuid",
  "event_b_id": "uuid",
  "relationship_type": "before",
  "confidence": 0.8
}
```

#### DELETE /timeline/relationships/{relationship_id}
Delete a timeline relationship.

#### GET /timeline/contradictions
Detect timeline contradictions and inconsistencies.

#### GET /timeline/suggestions
Get AI-powered timeline suggestions.

### AI

#### POST /ai/generate-text
Generate text using AI.

**Request Body:**
```json
{
  "prompt": "Write a dramatic scene where...",
  "max_tokens": 1000,
  "temperature": 0.7,
  "model": "gpt-3.5-turbo"
}
```

#### POST /ai/embeddings
Generate embeddings for texts.

**Request Body:**
```json
{
  "texts": ["Text 1", "Text 2", "Text 3"]
}
```

#### POST /ai/sentiment
Analyze sentiment of text.

**Request Body:**
```json
{
  "text": "The character felt betrayed and angry."
}
```

#### POST /ai/continuity
Check story continuity and suggest fixes.

**Request Body:**
```json
{
  "story_context": {
    "characters": [...],
    "events": [...],
    "timeline": [...]
  }
}
```

#### POST /ai/suggestions
Get AI suggestions for various story elements.

**Request Body:**
```json
{
  "suggestion_type": "character",
  "context": {
    "name": "Character Name",
    "description": "Character description"
  }
}
```

#### GET /ai/status
Get AI provider status and capabilities.

## WebSocket Endpoints

### /ws
Main WebSocket endpoint for real-time updates.

**Message Types:**
- `ping`: Health check
- `subscribe`: Subscribe to entity updates
- `entity_update`: Real-time entity updates
- `timeline_update`: Timeline changes
- `ai_suggestion`: AI suggestions

## Error Codes

- `400`: Bad Request - Invalid input data
- `404`: Not Found - Resource not found
- `422`: Unprocessable Entity - Validation error
- `500`: Internal Server Error - Server error
- `503`: Service Unavailable - AI features not available

## Rate Limiting

Currently, there are no rate limits implemented. In production, you should implement rate limiting to prevent abuse.

## CORS

The API supports CORS for cross-origin requests. Configure allowed origins in the environment variables.

## Examples

### Creating a Complete Story

1. **Create a plot:**
```bash
curl -X POST "http://localhost:8000/api/v1/plots" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "The Quest for the Magic Sword",
    "description": "A fantasy adventure story",
    "thematic_tags": ["adventure", "magic", "heroism"]
  }'
```

2. **Create characters:**
```bash
curl -X POST "http://localhost:8000/api/v1/characters" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Aria the Brave",
    "description": "A young warrior seeking adventure",
    "personality_traits": ["brave", "determined", "loyal"],
    "motivations": ["protect her village", "prove herself"]
  }'
```

3. **Create events:**
```bash
curl -X POST "http://localhost:8000/api/v1/events" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "The Call to Adventure",
    "summary": "Aria receives a quest to find the magic sword",
    "event_time": "2023-01-01T09:00:00Z",
    "plot_id": "plot-uuid"
  }'
```

4. **Create chapters:**
```bash
curl -X POST "http://localhost:8000/api/v1/chapters" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Chapter 1: The Beginning",
    "order_index": 1,
    "summary": "Aria begins her quest",
    "plot_id": "plot-uuid"
  }'
```

### Using AI Features

1. **Get character suggestions:**
```bash
curl -X POST "http://localhost:8000/api/v1/characters/character-uuid/ai-suggestions?type=personality"
```

2. **Generate text:**
```bash
curl -X POST "http://localhost:8000/api/v1/ai/generate-text" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Write a dramatic scene where Aria discovers the magic sword",
    "max_tokens": 500
  }'
```

3. **Search semantically:**
```bash
curl -X POST "http://localhost:8000/api/v1/search/semantic" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "characters who are brave and determined",
    "entity_types": ["character"]
  }'
```

## Development

For development setup, see the main README.md file. The API includes interactive documentation at `/api/docs` when running in development mode.