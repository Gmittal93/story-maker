-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- Create custom types
CREATE TYPE character_role AS ENUM ('protagonist', 'antagonist', 'supporting', 'minor', 'narrator');
CREATE TYPE event_type AS ENUM ('event', 'character-birth', 'character-death', 'plot-milestone', 'world-event');
CREATE TYPE chapter_status AS ENUM ('draft', 'in-progress', 'completed', 'archived');
CREATE TYPE plot_status AS ENUM ('active', 'completed', 'paused', 'archived');
CREATE TYPE tag_category AS ENUM ('character', 'event', 'plot', 'chapter', 'place', 'general');
CREATE TYPE temporal_confidence AS ENUM ('exact', 'inferred', 'ambiguous', 'relative');
CREATE TYPE relationship_type AS ENUM ('family', 'romantic', 'friendship', 'enemy', 'mentor', 'colleague', 'rival', 'other');
CREATE TYPE sentiment_type AS ENUM ('positive', 'negative', 'neutral', 'mixed');

-- Characters table
CREATE TABLE characters (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    aliases TEXT[],
    description TEXT,
    age INTEGER,
    role character_role NOT NULL DEFAULT 'supporting',
    appearance TEXT,
    personality TEXT,
    background TEXT,
    motivations TEXT,
    goals TEXT,
    fears TEXT,
    secrets TEXT,
    tags TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    -- Semantic search vector
    embedding VECTOR(384)
);

-- Places table
CREATE TABLE places (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    description TEXT,
    geography TEXT,
    world_region VARCHAR(100),
    coordinates POINT,
    tags TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    embedding VECTOR(384)
);

-- Plots table
CREATE TABLE plots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    status plot_status NOT NULL DEFAULT 'active',
    parent_plot_id UUID REFERENCES plots(id) ON DELETE SET NULL,
    thematic_tags TEXT[],
    color_code VARCHAR(7), -- Hex color
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    embedding VECTOR(384)
);

-- Chapters table
CREATE TABLE chapters (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    content TEXT,
    order_index INTEGER NOT NULL,
    parent_chapter_id UUID REFERENCES chapters(id) ON DELETE CASCADE,
    word_count INTEGER DEFAULT 0,
    status chapter_status NOT NULL DEFAULT 'draft',
    tags TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    embedding VECTOR(384)
);

-- Events table (TimescaleDB hypertable)
CREATE TABLE events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    summary TEXT,
    description TEXT,
    event_type event_type NOT NULL DEFAULT 'event',
    -- Temporal fields
    absolute_date TIMESTAMP WITH TIME ZONE,
    relative_date TEXT, -- e.g., "3 years before the Great Fire"
    time_confidence temporal_confidence NOT NULL DEFAULT 'inferred',
    -- Relationships
    location_id UUID REFERENCES places(id) ON DELETE SET NULL,
    plot_id UUID REFERENCES plots(id) ON DELETE SET NULL,
    chapter_id UUID REFERENCES chapters(id) ON DELETE SET NULL,
    -- Content
    word_count INTEGER DEFAULT 0,
    importance_score FLOAT DEFAULT 0.0,
    tags TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    embedding VECTOR(384)
);

-- Convert events to TimescaleDB hypertable
SELECT create_hypertable('events', 'created_at');

-- Character relationships table
CREATE TABLE character_relationships (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    character_a_id UUID NOT NULL REFERENCES characters(id) ON DELETE CASCADE,
    character_b_id UUID NOT NULL REFERENCES characters(id) ON DELETE CASCADE,
    relationship_type relationship_type NOT NULL,
    description TEXT,
    intensity FLOAT DEFAULT 0.5, -- 0.0 to 1.0
    sentiment sentiment_type NOT NULL DEFAULT 'neutral',
    is_reciprocal BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(character_a_id, character_b_id, relationship_type)
);

-- Event participants (many-to-many)
CREATE TABLE event_participants (
    event_id UUID NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    character_id UUID NOT NULL REFERENCES characters(id) ON DELETE CASCADE,
    role VARCHAR(100), -- e.g., "witness", "perpetrator", "victim"
    importance FLOAT DEFAULT 0.5,
    PRIMARY KEY (event_id, character_id)
);

-- Plot characters (many-to-many)
CREATE TABLE plot_characters (
    plot_id UUID NOT NULL REFERENCES plots(id) ON DELETE CASCADE,
    character_id UUID NOT NULL REFERENCES characters(id) ON DELETE CASCADE,
    role VARCHAR(100),
    importance FLOAT DEFAULT 0.5,
    PRIMARY KEY (plot_id, character_id)
);

-- Plot events (many-to-many)
CREATE TABLE plot_events (
    plot_id UUID NOT NULL REFERENCES plots(id) ON DELETE CASCADE,
    event_id UUID NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    order_in_plot INTEGER,
    PRIMARY KEY (plot_id, event_id)
);

-- Chapter events (many-to-many)
CREATE TABLE chapter_events (
    chapter_id UUID NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
    event_id UUID NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    order_in_chapter INTEGER,
    PRIMARY KEY (chapter_id, event_id)
);

-- Tags table
CREATE TABLE tags (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL UNIQUE,
    color VARCHAR(7) NOT NULL DEFAULT '#3B82F6',
    category tag_category NOT NULL DEFAULT 'general',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Timeline events (for visualization)
CREATE TABLE timeline_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    event_date TIMESTAMP WITH TIME ZONE NOT NULL,
    event_type event_type NOT NULL,
    related_entity_type VARCHAR(50) NOT NULL, -- 'character', 'event', 'plot', 'chapter'
    related_entity_id UUID NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Convert timeline_events to TimescaleDB hypertable
SELECT create_hypertable('timeline_events', 'event_date');

-- Sentiment analysis table
CREATE TABLE sentiment_analysis (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_type VARCHAR(50) NOT NULL, -- 'chapter', 'event', 'character_arc'
    entity_id UUID NOT NULL,
    sentiment sentiment_type NOT NULL,
    confidence FLOAT NOT NULL,
    analysis_text TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- What-if scenarios table
CREATE TABLE what_if_scenarios (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    base_timeline_id UUID, -- Reference to original timeline
    is_active BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- What-if events (cloned events for scenarios)
CREATE TABLE what_if_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    scenario_id UUID NOT NULL REFERENCES what_if_scenarios(id) ON DELETE CASCADE,
    original_event_id UUID REFERENCES events(id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL,
    summary TEXT,
    description TEXT,
    event_type event_type NOT NULL,
    absolute_date TIMESTAMP WITH TIME ZONE,
    relative_date TEXT,
    time_confidence temporal_confidence NOT NULL DEFAULT 'inferred',
    location_id UUID REFERENCES places(id) ON DELETE SET NULL,
    word_count INTEGER DEFAULT 0,
    importance_score FLOAT DEFAULT 0.0,
    tags TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- World maps table
CREATE TABLE world_maps (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    image_path VARCHAR(500),
    width INTEGER,
    height INTEGER,
    scale_factor FLOAT DEFAULT 1.0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Map markers (for places on maps)
CREATE TABLE map_markers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    map_id UUID NOT NULL REFERENCES world_maps(id) ON DELETE CASCADE,
    place_id UUID NOT NULL REFERENCES places(id) ON DELETE CASCADE,
    x_coordinate FLOAT NOT NULL,
    y_coordinate FLOAT NOT NULL,
    label VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- AI analysis cache table
CREATE TABLE ai_analysis_cache (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_type VARCHAR(50) NOT NULL,
    entity_id UUID NOT NULL,
    analysis_type VARCHAR(50) NOT NULL, -- 'summary', 'sentiment', 'continuity', 'suggestion'
    content_hash VARCHAR(64) NOT NULL,
    result JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE,
    UNIQUE(entity_type, entity_id, analysis_type, content_hash)
);

-- Create indexes for performance
CREATE INDEX idx_characters_name ON characters(name);
CREATE INDEX idx_characters_role ON characters(role);
CREATE INDEX idx_characters_tags ON characters USING GIN(tags);
CREATE INDEX idx_events_title ON events(title);
CREATE INDEX idx_events_absolute_date ON events(absolute_date);
CREATE INDEX idx_events_plot_id ON events(plot_id);
CREATE INDEX idx_events_chapter_id ON events(chapter_id);
CREATE INDEX idx_events_tags ON events USING GIN(tags);
CREATE INDEX idx_chapters_order ON chapters(order_index);
CREATE INDEX idx_chapters_status ON chapters(status);
CREATE INDEX idx_plots_status ON plots(status);
CREATE INDEX idx_places_name ON places(name);
CREATE INDEX idx_places_category ON places(category);
CREATE INDEX idx_timeline_events_date ON timeline_events(event_date);
CREATE INDEX idx_character_relationships_a ON character_relationships(character_a_id);
CREATE INDEX idx_character_relationships_b ON character_relationships(character_b_id);

-- Create vector indexes for semantic search
CREATE INDEX idx_characters_embedding ON characters USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX idx_events_embedding ON events USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX idx_chapters_embedding ON chapters USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX idx_plots_embedding ON plots USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX idx_places_embedding ON places USING ivfflat (embedding vector_cosine_ops);

-- Create full-text search indexes
CREATE INDEX idx_characters_fts ON characters USING gin(to_tsvector('english', name || ' ' || COALESCE(description, '') || ' ' || COALESCE(personality, '') || ' ' || COALESCE(background, '')));
CREATE INDEX idx_events_fts ON events USING gin(to_tsvector('english', title || ' ' || COALESCE(summary, '') || ' ' || COALESCE(description, '')));
CREATE INDEX idx_chapters_fts ON chapters USING gin(to_tsvector('english', title || ' ' || COALESCE(description, '') || ' ' || COALESCE(content, '')));
CREATE INDEX idx_plots_fts ON plots USING gin(to_tsvector('english', title || ' ' || COALESCE(description, '')));
CREATE INDEX idx_places_fts ON places USING gin(to_tsvector('english', name || ' ' || COALESCE(description, '') || ' ' || COALESCE(geography, '')));

-- Create functions for updating timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_characters_updated_at BEFORE UPDATE ON characters FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_events_updated_at BEFORE UPDATE ON events FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_chapters_updated_at BEFORE UPDATE ON chapters FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_plots_updated_at BEFORE UPDATE ON plots FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_places_updated_at BEFORE UPDATE ON places FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_what_if_scenarios_updated_at BEFORE UPDATE ON what_if_scenarios FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_what_if_events_updated_at BEFORE UPDATE ON what_if_events FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_world_maps_updated_at BEFORE UPDATE ON world_maps FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();