-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- Create custom types
CREATE TYPE entity_type AS ENUM ('character', 'event', 'chapter', 'plot', 'place');
CREATE TYPE relationship_type AS ENUM ('family', 'romantic', 'friend', 'enemy', 'ally', 'mentor', 'rival', 'colleague', 'other');
CREATE TYPE time_confidence AS ENUM ('exact', 'inferred', 'ambiguous');
CREATE TYPE plot_status AS ENUM ('active', 'completed', 'paused', 'abandoned');

-- Characters table
CREATE TABLE characters (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    aliases TEXT[],
    description TEXT,
    personality_traits TEXT[],
    motivations TEXT[],
    appearance TEXT,
    background TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Places table
CREATE TABLE places (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    description TEXT,
    geography TEXT,
    world_region VARCHAR(255),
    coordinates POINT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Plots table
CREATE TABLE plots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    status plot_status DEFAULT 'active',
    thematic_tags TEXT[],
    color_code VARCHAR(7),
    parent_plot_id UUID REFERENCES plots(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Chapters table
CREATE TABLE chapters (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    order_index INTEGER NOT NULL,
    summary TEXT,
    draft_text TEXT,
    word_count INTEGER DEFAULT 0,
    plot_id UUID REFERENCES plots(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Subsections table
CREATE TABLE subsections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255),
    order_index INTEGER NOT NULL,
    summary TEXT,
    draft_text TEXT,
    word_count INTEGER DEFAULT 0,
    chapter_id UUID REFERENCES chapters(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Events table (TimescaleDB hypertable)
CREATE TABLE events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    summary TEXT,
    description TEXT,
    event_time TIMESTAMPTZ,
    relative_time TEXT, -- e.g., "3 days after Event X", "before Chapter 5"
    time_confidence time_confidence DEFAULT 'inferred',
    importance_score FLOAT DEFAULT 0.5,
    word_count INTEGER DEFAULT 0,
    location_id UUID REFERENCES places(id),
    plot_id UUID REFERENCES plots(id),
    chapter_id UUID REFERENCES chapters(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Convert events to TimescaleDB hypertable
SELECT create_hypertable('events', 'created_at');

-- Character relationships
CREATE TABLE character_relationships (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    character_a_id UUID REFERENCES characters(id) ON DELETE CASCADE,
    character_b_id UUID REFERENCES characters(id) ON DELETE CASCADE,
    relationship_type relationship_type NOT NULL,
    description TEXT,
    intensity FLOAT DEFAULT 0.5, -- 0-1 scale
    emotional_tone VARCHAR(50), -- positive, negative, neutral, complex
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID,
    metadata JSONB DEFAULT '{}'::jsonb,
    UNIQUE(character_a_id, character_b_id, relationship_type)
);

-- Event participants (many-to-many)
CREATE TABLE event_participants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id UUID REFERENCES events(id) ON DELETE CASCADE,
    character_id UUID REFERENCES characters(id) ON DELETE CASCADE,
    role VARCHAR(100), -- protagonist, antagonist, witness, etc.
    importance FLOAT DEFAULT 0.5,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(event_id, character_id)
);

-- Event tags
CREATE TABLE event_tags (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id UUID REFERENCES events(id) ON DELETE CASCADE,
    tag VARCHAR(100) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(event_id, tag)
);

-- Semantic embeddings for search
CREATE TABLE entity_embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_type entity_type NOT NULL,
    entity_id UUID NOT NULL,
    content TEXT NOT NULL,
    embedding vector(384), -- sentence-transformers default dimension
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(entity_type, entity_id)
);

-- Timeline relationships
CREATE TABLE timeline_relationships (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_a_id UUID REFERENCES events(id) ON DELETE CASCADE,
    event_b_id UUID REFERENCES events(id) ON DELETE CASCADE,
    relationship_type VARCHAR(50) NOT NULL, -- before, after, simultaneous, during
    confidence FLOAT DEFAULT 0.5,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(event_a_id, event_b_id, relationship_type)
);

-- Sentiment analysis
CREATE TABLE sentiment_analysis (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_type entity_type NOT NULL,
    entity_id UUID NOT NULL,
    sentiment_score FLOAT NOT NULL, -- -1 to 1
    emotional_tone VARCHAR(50),
    analysis_text TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(entity_type, entity_id, created_at)
);

-- What-if scenarios
CREATE TABLE whatif_scenarios (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    base_entity_type entity_type NOT NULL,
    base_entity_id UUID NOT NULL,
    changes JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- World map data
CREATE TABLE world_map_data (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    map_name VARCHAR(255) NOT NULL,
    map_type VARCHAR(50) NOT NULL, -- image, coordinate, generated
    map_data JSONB NOT NULL,
    image_path VARCHAR(500),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Map markers
CREATE TABLE map_markers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    map_id UUID REFERENCES world_map_data(id) ON DELETE CASCADE,
    entity_type entity_type NOT NULL,
    entity_id UUID NOT NULL,
    position POINT NOT NULL,
    label VARCHAR(255),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes for performance
CREATE INDEX idx_characters_name ON characters(name);
CREATE INDEX idx_places_name ON places(name);
CREATE INDEX idx_events_time ON events(event_time);
CREATE INDEX idx_events_plot ON events(plot_id);
CREATE INDEX idx_chapters_order ON chapters(order_index);
CREATE INDEX idx_subsections_order ON subsections(chapter_id, order_index);
CREATE INDEX idx_character_relationships_a ON character_relationships(character_a_id);
CREATE INDEX idx_character_relationships_b ON character_relationships(character_b_id);
CREATE INDEX idx_event_participants_event ON event_participants(event_id);
CREATE INDEX idx_event_participants_character ON event_participants(character_id);
CREATE INDEX idx_entity_embeddings_type_id ON entity_embeddings(entity_type, entity_id);
CREATE INDEX idx_entity_embeddings_vector ON entity_embeddings USING ivfflat (embedding vector_cosine_ops);

-- Create updated_at triggers
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_characters_updated_at BEFORE UPDATE ON characters FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_places_updated_at BEFORE UPDATE ON places FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_plots_updated_at BEFORE UPDATE ON plots FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_chapters_updated_at BEFORE UPDATE ON chapters FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_subsections_updated_at BEFORE UPDATE ON subsections FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_events_updated_at BEFORE UPDATE ON events FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_character_relationships_updated_at BEFORE UPDATE ON character_relationships FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create word count update functions
CREATE OR REPLACE FUNCTION update_word_count()
RETURNS TRIGGER AS $$
BEGIN
    -- Update word count for chapters when subsections change
    IF TG_TABLE_NAME = 'subsections' THEN
        UPDATE chapters 
        SET word_count = (
            SELECT COALESCE(SUM(word_count), 0) 
            FROM subsections 
            WHERE chapter_id = NEW.chapter_id
        )
        WHERE id = NEW.chapter_id;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_chapter_word_count 
    AFTER INSERT OR UPDATE OR DELETE ON subsections 
    FOR EACH ROW EXECUTE FUNCTION update_word_count();