# Story Architect - Comprehensive Search Guide

## 🔍 **Complete Field Search Coverage**

Yes! The search system comprehensively searches across **ALL** content fields with proper filtering for each category. Here's exactly what gets searched:

## 📋 **Search Field Coverage by Entity Type**

### 1. **Characters** 🧙‍♂️
**Searches in:**
- ✅ **Name** (weight: 2.0) - Character names and aliases
- ✅ **Aliases** (weight: 1.5) - Nicknames and alternative names
- ✅ **Description** (weight: 1.0) - Physical and personality descriptions
- ✅ **Personality Traits** (weight: 1.2) - Character traits and characteristics
- ✅ **Motivations** (weight: 1.1) - Goals and driving forces
- ✅ **Appearance** (weight: 0.8) - Physical appearance details
- ✅ **Background** (weight: 1.0) - Character history and backstory
- ✅ **Metadata** (weight: 0.5) - Additional character data

**Example Search:**
```json
Query: "brave warrior"
Searches in:
- name: "Aria the Brave"
- personality_traits: ["brave", "determined", "courageous"]
- description: "A courageous warrior who fights for justice"
- background: "Trained as a warrior since childhood"
- motivations: ["protect her village", "prove herself"]
```

### 2. **Events** ⚔️
**Searches in:**
- ✅ **Title** (weight: 2.0) - Event titles
- ✅ **Summary** (weight: 1.5) - Event summaries
- ✅ **Description** (weight: 1.0) - Detailed event descriptions
- ✅ **Relative Time** (weight: 0.8) - Time references
- ✅ **Metadata** (weight: 0.5) - Event tags and metadata

**Example Search:**
```json
Query: "magic sword discovery"
Searches in:
- title: "The Discovery of the Magic Sword"
- summary: "Aria finds the legendary magic sword"
- description: "The ancient magic sword glows with power"
- metadata: {"tags": ["magic", "weapon", "discovery"]}
```

### 3. **Chapters** 📖
**Searches in:**
- ✅ **Title** (weight: 2.0) - Chapter titles
- ✅ **Summary** (weight: 1.5) - Chapter summaries
- ✅ **Draft Text** (weight: 1.0) - Full chapter content
- ✅ **Metadata** (weight: 0.5) - Chapter metadata

**Example Search:**
```json
Query: "battle scene"
Searches in:
- title: "Chapter 5: The Great Battle"
- summary: "The epic battle between good and evil"
- draft_text: "Swords clashed as the battle raged on..."
```

### 4. **Plots** 📚
**Searches in:**
- ✅ **Title** (weight: 2.0) - Plot titles
- ✅ **Description** (weight: 1.0) - Plot descriptions
- ✅ **Thematic Tags** (weight: 1.3) - Theme tags and categories
- ✅ **Metadata** (weight: 0.5) - Plot metadata

**Example Search:**
```json
Query: "betrayal revenge"
Searches in:
- title: "The Betrayal Plot"
- description: "A story of betrayal and revenge"
- thematic_tags: ["betrayal", "revenge", "drama"]
```

### 5. **Places** 🗺️
**Searches in:**
- ✅ **Name** (weight: 2.0) - Place names
- ✅ **Category** (weight: 1.2) - Place categories (city, forest, etc.)
- ✅ **Description** (weight: 1.0) - Place descriptions
- ✅ **Geography** (weight: 1.1) - Geographical details
- ✅ **World Region** (weight: 1.0) - World regions or continents
- ✅ **Metadata** (weight: 0.5) - Place metadata

**Example Search:**
```json
Query: "enchanted forest"
Searches in:
- name: "Enchanted Forest of Eldoria"
- category: "forest"
- description: "A mystical forest filled with ancient magic"
- geography: "Dense woodland with towering trees"
- world_region: "Northern Kingdoms"
```

## 🔍 **Search Types and How They Work**

### 1. **Semantic Search** (Meaning-based)
- **How it works**: Converts all field content to embeddings and finds similar meanings
- **Example**: "brave warrior" finds characters described as "courageous fighter"
- **Fields searched**: ALL searchable fields combined with weights
- **Best for**: Finding content by meaning, not exact words

### 2. **Lexical Search** (Keyword-based)
- **How it works**: Searches for exact keyword matches across all fields
- **Example**: "magic sword" finds exact mentions of "magic sword"
- **Fields searched**: ALL searchable fields with individual field matching
- **Best for**: Finding specific terms and exact phrases

### 3. **Hybrid Search** (Combined)
- **How it works**: Combines semantic (70%) and lexical (30%) results
- **Example**: Gets both meaning-based and keyword-based results
- **Fields searched**: ALL searchable fields with intelligent weighting
- **Best for**: Comprehensive search with best of both worlds

## 🎯 **Advanced Filtering Capabilities**

### 1. **Entity Type Filtering**
```json
{
  "entity_types": ["character", "event", "plot"]
}
```
Only searches within specified entity types.

### 2. **Character-Specific Filters**
```json
{
  "character_id": "uuid",
  "character_traits": ["brave", "magical"],
  "character_relationships": ["ally", "enemy"]
}
```

### 3. **Plot-Specific Filters**
```json
{
  "plot_id": "uuid",
  "plot_status": "active",
  "thematic_tags": ["adventure", "romance"]
}
```

### 4. **Time-Based Filters**
```json
{
  "date_range": {
    "start": "2023-01-01",
    "end": "2023-12-31"
  },
  "time_confidence": "exact"
}
```

### 5. **Location Filters**
```json
{
  "location": "Northern Kingdoms",
  "place_category": "forest",
  "world_region": "Eldoria"
}
```

## 🚀 **API Examples**

### 1. **Comprehensive Character Search**
```http
POST /api/v1/search/advanced
{
  "query": "brave magical warrior",
  "entity_types": ["character"],
  "filters": {
    "character_traits": ["brave", "magical"],
    "plot_id": "main-plot-uuid"
  },
  "search_type": "hybrid"
}
```

**This searches:**
- Character names containing "brave", "magical", or "warrior"
- Personality traits matching these terms
- Descriptions mentioning these concepts
- Background stories with these themes
- Motivations related to these concepts

### 2. **Event Search with Time Filtering**
```http
POST /api/v1/search/advanced
{
  "query": "battle magic sword",
  "entity_types": ["event"],
  "filters": {
    "date_range": {
      "start": "2023-06-01",
      "end": "2023-08-31"
    },
    "plot_id": "battle-arc-uuid"
  }
}
```

**This searches:**
- Event titles mentioning "battle", "magic", or "sword"
- Event summaries with these terms
- Event descriptions containing these concepts
- Event metadata and tags

### 3. **Place Search with Category Filtering**
```http
POST /api/v1/search/advanced
{
  "query": "ancient magical",
  "entity_types": ["place"],
  "filters": {
    "place_category": "ruins",
    "world_region": "Lost Lands"
  }
}
```

**This searches:**
- Place names with "ancient" or "magical"
- Place descriptions mentioning these terms
- Geography details with these concepts
- World region information

## 📊 **Search Result Information**

Each search result includes:

```json
{
  "entity_type": "character",
  "entity_id": "uuid",
  "title": "Aria the Brave",
  "content": "Combined weighted content from all fields",
  "similarity_score": 0.85,
  "search_type": "hybrid",
  "metadata": {...},
  "highlights": [
    "name: Aria the Brave",
    "personality_traits: brave, determined",
    "description: A courageous warrior who..."
  ]
}
```

## 🔧 **Field Weighting System**

The search system uses intelligent weighting:

- **High Weight (2.0)**: Names, titles - most important for identification
- **Medium-High Weight (1.2-1.5)**: Key descriptive fields
- **Medium Weight (1.0)**: Standard content fields
- **Lower Weight (0.5-0.8)**: Supporting information

This ensures that searching for "Aria" will prioritize the character's name over mentions in descriptions.

## 🎯 **Search Examples by Use Case**

### 1. **Character Discovery**
```json
Query: "wise mentor"
Finds: Characters with "wise" in traits, "mentor" in relationships, or wisdom in descriptions
```

### 2. **Plot Analysis**
```json
Query: "betrayal theme"
Finds: Plots with betrayal tags, events about betrayal, characters who betray
```

### 3. **World Building**
```json
Query: "magical forest"
Finds: Places named "forest", magical locations, enchanted woods
```

### 4. **Timeline Research**
```json
Query: "before the war"
Finds: Events with relative time references, pre-war content
```

## ✅ **Summary**

**YES** - The search system comprehensively searches across:

- ✅ **All entity types** (characters, events, chapters, plots, places)
- ✅ **All relevant fields** for each entity type
- ✅ **Proper field weighting** based on importance
- ✅ **Multiple search types** (semantic, lexical, hybrid)
- ✅ **Advanced filtering** by category, time, location, etc.
- ✅ **Intelligent highlighting** of matching content
- ✅ **Comprehensive coverage** of all story content

The search system is designed to find content wherever it exists in your story, with intelligent weighting to prioritize the most relevant results.