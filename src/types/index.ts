export interface Character {
  id: string;
  name: string;
  description: string;
  age?: number;
  role: 'protagonist' | 'antagonist' | 'supporting' | 'minor';
  appearance: string;
  personality: string;
  background: string;
  relationships: CharacterRelationship[];
  tags: string[];
  createdAt: Date;
  updatedAt: Date;
}

export interface CharacterRelationship {
  characterId: string;
  relationship: string;
  description: string;
}

export interface Event {
  id: string;
  title: string;
  description: string;
  date: Date;
  location: string;
  characters: string[]; // Character IDs
  plotId?: string;
  chapterId?: string;
  tags: string[];
  wordCount: number;
  createdAt: Date;
  updatedAt: Date;
}

export interface Chapter {
  id: string;
  title: string;
  description: string;
  content: string;
  order: number;
  parentChapterId?: string; // For subchapters
  wordCount: number;
  status: 'draft' | 'in-progress' | 'completed' | 'archived';
  events: string[]; // Event IDs
  tags: string[];
  createdAt: Date;
  updatedAt: Date;
}

export interface Plot {
  id: string;
  title: string;
  description: string;
  events: string[]; // Event IDs
  characters: string[]; // Character IDs
  status: 'active' | 'completed' | 'paused' | 'archived';
  tags: string[];
  createdAt: Date;
  updatedAt: Date;
}

export interface Tag {
  id: string;
  name: string;
  color: string;
  category: 'character' | 'event' | 'plot' | 'chapter' | 'general';
  createdAt: Date;
}

export interface TimelineEvent {
  id: string;
  title: string;
  date: Date;
  type: 'event' | 'character-birth' | 'character-death' | 'plot-milestone';
  relatedId: string; // ID of the related entity
  description: string;
}

export interface WordCountStats {
  total: number;
  byChapter: { [chapterId: string]: number };
  byCharacter: { [characterId: string]: number };
  byPlot: { [plotId: string]: number };
  daily: { [date: string]: number };
}

export interface AppState {
  characters: Character[];
  events: Event[];
  chapters: Chapter[];
  plots: Plot[];
  tags: Tag[];
  timeline: TimelineEvent[];
  wordCountStats: WordCountStats;
  currentChapter?: string;
  searchQuery: string;
  selectedTags: string[];
  viewMode: 'timeline' | 'characters' | 'plots' | 'chapters';
}