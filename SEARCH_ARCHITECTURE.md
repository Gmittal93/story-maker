# Story Architect - Search Architecture

## 🔍 **Search System Overview**

The Story Architect search system is designed to provide comprehensive, intelligent search capabilities across all story content. It combines multiple search techniques to deliver the most relevant results.

## 🏗️ **Architecture Components**

### 1. **Search Engine Core** (`app/core/search_engine.py`)
- **Enhanced Search Engine**: Handles multiple embedding models and search types
- **Embedding Models**: Support for various embedding providers
- **Content Indexing**: Automatic content indexing and management
- **Search Types**: Semantic, lexical, and hybrid search

### 2. **Search Service** (`app/services/search_service.py`)
- **Background Indexing**: Asynchronous content indexing
- **Search Orchestration**: Coordinates different search types
- **Analytics**: Search performance and usage analytics
- **Content Management**: Handles content updates and deletions

### 3. **Search API** (`app/api/v1/endpoints/search.py`)
- **REST Endpoints**: Expose search functionality via HTTP
- **Multiple Search Types**: Semantic, lexical, hybrid, and advanced search
- **Real-time Features**: Search suggestions and analytics

## 🧠 **Embedding Models Supported**

### 1. **Sentence Transformers** (Default)
```python
Model: all-MiniLM-L6-v2
Dimensions: 384
Type: Local
Performance: Fast, good quality
Use Case: General semantic search
```

### 2. **OpenAI Embeddings**
```python
# Ada-002
Model: text-embedding-ada-002
Dimensions: 1536
Type: API
Performance: High quality, slower
Use Case: High-accuracy semantic search

# 3-Small
Model: text-embedding-3-small
Dimensions: 1536
Type: API
Performance: Balanced quality/speed
Use Case: Production semantic search
```

### 3. **Snowflake Arctic** (Planned)
```python
Model: Snowflake Arctic Embeddings
Dimensions: TBD
Type: API
Performance: Enterprise-grade
Use Case: Large-scale semantic search
```

## 🔍 **Search Types**

### 1. **Semantic Search**
- **Purpose**: Find content by meaning, not just keywords
- **Technology**: Vector similarity search using pgvector
- **Example**: Search "brave warrior" finds characters described as "courageous fighter"
- **Strengths**: Understands context and synonyms
- **Use Cases**: Character discovery, plot analysis, thematic search

### 2. **Lexical Search**
- **Purpose**: Find exact matches and keyword-based content
- **Technology**: PostgreSQL full-text search
- **Example**: Search "magic sword" finds exact mentions of "magic sword"
- **Strengths**: Precise keyword matching
- **Use Cases**: Specific term lookup, exact phrase search

### 3. **Hybrid Search**
- **Purpose**: Combine semantic and lexical search for best results
- **Technology**: Weighted combination of both search types
- **Weighting**: Semantic (70%) + Lexical (30%)
- **Strengths**: Best of both worlds
- **Use Cases**: General search, comprehensive content discovery

### 4. **Advanced Search**
- **Purpose**: Search with filters and complex queries
- **Features**: Date ranges, character filters, plot filters, location filters
- **Technology**: Combines search types with filtering
- **Use Cases**: Complex queries, filtered discovery

## 📊 **Content Indexing**

### 1. **Automatic Indexing**
- **Trigger**: When entities are created or updated
- **Process**: Background queue processing
- **Content Extraction**: Automatically extracts searchable content
- **Storage**: Stored in `entity_embeddings` table

### 2. **Content Fields Indexed**
```python
# Characters
fields = ["name", "description", "background", "personality_traits"]

# Events  
fields = ["title", "summary", "description"]

# Chapters
fields = ["title", "summary", "draft_text"]

# Plots
fields = ["title", "description"]

# Places
fields = ["name", "description", "geography"]
```

### 3. **Manual Indexing**
- **API Endpoint**: `POST /search/index`
- **Use Case**: Force reindexing of specific content
- **Process**: Immediate indexing, bypasses queue

## 🚀 **Search API Endpoints**

### 1. **Basic Search**
```http
POST /api/v1/search/semantic
POST /api/v1/search/lexical  
POST /api/v1/search/hybrid
```

**Request Body:**
```json
{
  "query": "brave warrior who fights dragons",
  "entity_types": ["character", "event"],
  "similarity_threshold": 0.7,
  "limit": 10
}
```

**Response:**
```json
[
  {
    "entity_type": "character",
    "entity_id": "uuid",
    "title": "Aria the Brave",
    "content": "A courageous warrior known for...",
    "similarity_score": 0.85,
    "metadata": {...}
  }
]
```

### 2. **Advanced Search**
```http
POST /api/v1/search/advanced
```

**Request Body:**
```json
{
  "query": "magic sword",
  "entity_types": ["event", "place"],
  "filters": {
    "date_range": {
      "start": "2023-01-01",
      "end": "2023-12-31"
    },
    "character_id": "uuid",
    "plot_id": "uuid"
  },
  "search_type": "hybrid",
  "limit": 20
}
```

### 3. **Search Suggestions**
```http
GET /api/v1/search/suggestions?query=magic&limit=5
```

**Response:**
```json
{
  "suggestions": [
    "Magic Sword of Power",
    "Magic Forest",
    "Magic Academy",
    "Magic Potion",
    "Magic Spell"
  ]
}
```

### 4. **Search Analytics**
```http
GET /api/v1/search/analytics?time_period=7d
```

**Response:**
```json
{
  "total_searches": 1250,
  "popular_queries": [
    "brave warrior",
    "magic sword",
    "dragon fight"
  ],
  "search_success_rate": 0.92,
  "average_response_time": 0.15
}
```

## 🔧 **Configuration**

### 1. **Environment Variables**
```bash
# Embedding Model
EMBEDDING_MODEL=all-MiniLM-L6-v2
VECTOR_DIMENSION=384

# Search Settings
SIMILARITY_THRESHOLD=0.7
CACHE_TTL=3600

# AI Providers
OPENAI_API_KEY=your-key
ANTHROPIC_API_KEY=your-key
```

### 2. **Database Setup**
```sql
-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- Create embeddings table
CREATE TABLE entity_embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_type VARCHAR(20) NOT NULL,
    entity_id UUID NOT NULL,
    content TEXT NOT NULL,
    embedding vector(384),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(entity_type, entity_id)
);

-- Create index for vector similarity search
CREATE INDEX idx_entity_embeddings_vector 
ON entity_embeddings USING ivfflat (embedding vector_cosine_ops);
```

## 📈 **Performance Optimization**

### 1. **Caching Strategy**
- **Query Caching**: Cache frequent search queries
- **Embedding Caching**: Cache generated embeddings
- **Result Caching**: Cache search results

### 2. **Database Optimization**
- **Vector Indexes**: ivfflat indexes for fast similarity search
- **Query Optimization**: Optimized SQL queries
- **Connection Pooling**: Efficient database connections

### 3. **Background Processing**
- **Async Indexing**: Non-blocking content indexing
- **Queue Management**: Efficient task processing
- **Resource Management**: Controlled resource usage

## 🔍 **Search Examples**

### 1. **Character Search**
```python
# Find brave characters
query = "brave warrior who fights for justice"
results = await search_service.search(
    query=query,
    entity_types=["character"],
    search_type="semantic"
)
```

### 2. **Event Search**
```python
# Find battle events
query = "epic battle with dragons"
results = await search_service.search(
    query=query,
    entity_types=["event"],
    search_type="hybrid"
)
```

### 3. **Plot Analysis**
```python
# Find betrayal themes
query = "betrayal and revenge"
results = await search_service.search(
    query=query,
    entity_types=["plot", "event"],
    search_type="semantic"
)
```

### 4. **World Building**
```python
# Find magical places
query = "enchanted forest with ancient magic"
results = await search_service.search(
    query=query,
    entity_types=["place"],
    search_type="hybrid"
)
```

## 🚀 **Future Enhancements**

### 1. **Snowflake Arctic Integration**
- **Enterprise Embeddings**: High-quality embeddings for large-scale search
- **Custom Models**: Fine-tuned models for story content
- **Advanced Analytics**: Detailed search insights

### 2. **Advanced Features**
- **Fuzzy Search**: Handle typos and variations
- **Faceted Search**: Filter by multiple criteria
- **Search Highlighting**: Highlight matching terms in results
- **Search History**: Track user search patterns

### 3. **Performance Improvements**
- **Distributed Search**: Scale across multiple nodes
- **Real-time Updates**: Live search result updates
- **Advanced Caching**: Multi-level caching strategy

## 🛠️ **Development Usage**

### 1. **Local Development**
```bash
# Start search service
python -m app.services.search_service

# Test search
curl -X POST "http://localhost:8000/api/v1/search/hybrid" \
  -H "Content-Type: application/json" \
  -d '{"query": "brave warrior", "entity_types": ["character"]}'
```

### 2. **Production Deployment**
```bash
# Start with search indexing
docker-compose up -d

# Reindex all content
curl -X POST "http://localhost:8000/api/v1/search/reindex"
```

## 📚 **Best Practices**

### 1. **Query Optimization**
- Use specific entity types when possible
- Set appropriate similarity thresholds
- Limit result sets for performance

### 2. **Content Management**
- Keep content updated for accurate search
- Use meaningful titles and descriptions
- Regular reindexing for large datasets

### 3. **Performance Monitoring**
- Monitor search response times
- Track search success rates
- Analyze popular queries

This search architecture provides a robust, scalable foundation for intelligent content discovery in the Story Architect application.