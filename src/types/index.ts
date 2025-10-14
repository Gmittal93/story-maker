// Character types
export interface Character {
  id: string;
  name: string;
  aliases: string[];
  description?: string;
  age?: number;
  role: 'protagonist' | 'antagonist' | 'supporting' | 'minor' | 'narrator';
  appearance?: string;
  personality?: string;
  background?: string;
  motivations?: string;
  goals?: string;
  fears?: string;
  secrets?: string;
  tags: string[];
  createdAt: string;
  updatedAt: string;
}

export interface CharacterRelationship {
  id: string;
  characterAId: string;
  characterBId: string;
  relationshipType: 'family' | 'romantic' | 'friendship' | 'enemy' | 'mentor' | 'colleague' | 'rival' | 'other';
  description?: string;
  intensity: number; // 0.0 to 1.0
  sentiment: 'positive' | 'negative' | 'neutral' | 'mixed';
  isReciprocal: boolean;
  createdAt: string;
  updatedAt: string;
}

// Event types
export interface Event {
  id: string;
  title: string;
  summary?: string;
  description?: string;
  eventType: 'event' | 'character-birth' | 'character-death' | 'plot-milestone' | 'world-event';
  absoluteDate?: string;
  relativeDate?: string;
  timeConfidence: 'exact' | 'inferred' | 'ambiguous' | 'relative';
  locationId?: string;
  plotId?: string;
  chapterId?: string;
  wordCount: number;
  importanceScore: number;
  tags: string[];
  createdAt: string;
  updatedAt: string;
}

export interface EventParticipant {
  eventId: string;
  characterId: string;
  role?: string;
  importance: number;
}

// Chapter types
export interface Chapter {
  id: string;
  title: string;
  description?: string;
  content?: string;
  orderIndex: number;
  parentChapterId?: string;
  wordCount: number;
  status: 'draft' | 'in-progress' | 'completed' | 'archived';
  tags: string[];
  createdAt: string;
  updatedAt: string;
}

// Plot types
export interface Plot {
  id: string;
  title: string;
  description?: string;
  status: 'active' | 'completed' | 'paused' | 'archived';
  parentPlotId?: string;
  thematicTags: string[];
  colorCode?: string;
  createdAt: string;
  updatedAt: string;
}

// Place types
export interface Place {
  id: string;
  name: string;
  category?: string;
  description?: string;
  geography?: string;
  worldRegion?: string;
  coordinates?: string;
  tags: string[];
  createdAt: string;
  updatedAt: string;
}

// Tag types
export interface Tag {
  id: string;
  name: string;
  color: string;
  category: 'character' | 'event' | 'plot' | 'chapter' | 'place' | 'general';
  createdAt: string;
}

// Timeline types
export interface TimelineEvent {
  id: string;
  title: string;
  description?: string;
  eventDate: string;
  eventType: 'event' | 'character-birth' | 'character-death' | 'plot-milestone' | 'world-event';
  relatedEntityType: string;
  relatedEntityId: string;
  createdAt: string;
}

// Search types
export interface SearchResult {
  id: string;
  title: string;
  description?: string;
  entityType: string;
  relevanceScore: number;
}

export interface SearchResponse {
  query: string;
  results: SearchResult[];
  total: number;
}

// What-if scenario types
export interface WhatIfScenario {
  id: string;
  name: string;
  description?: string;
  baseTimelineId?: string;
  isActive: boolean;
  createdAt: string;
  updatedAt: string;
}

// World map types
export interface WorldMap {
  id: string;
  name: string;
  description?: string;
  imagePath?: string;
  width?: number;
  height?: number;
  scaleFactor: number;
  createdAt: string;
  updatedAt: string;
}

export interface MapMarker {
  id: string;
  mapId: string;
  placeId: string;
  xCoordinate: number;
  yCoordinate: number;
  label?: string;
  createdAt: string;
}

// Statistics types
export interface WordCountStats {
  total: number;
  byChapter: { [chapterId: string]: number };
  byCharacter: { [characterId: string]: number };
  byPlot: { [plotId: string]: number };
  daily: { [date: string]: number };
}

// App state
export interface AppState {
  characters: Character[];
  events: Event[];
  chapters: Chapter[];
  plots: Plot[];
  places: Place[];
  tags: Tag[];
  timeline: TimelineEvent[];
  wordCountStats: WordCountStats;
  currentChapter?: string;
  searchQuery: string;
  selectedTags: string[];
  viewMode: 'timeline' | 'characters' | 'plots' | 'chapters' | 'places' | 'world-map';
  isLoading: boolean;
  error?: string;
}