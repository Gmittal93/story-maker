import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { v4 as uuidv4 } from 'uuid';
import { AppState, Character, Event, Chapter, Plot, Tag, TimelineEvent, WordCountStats } from '../types';

interface StoryStore extends AppState {
  // Character actions
  addCharacter: (character: Omit<Character, 'id' | 'createdAt' | 'updatedAt'>) => void;
  updateCharacter: (id: string, updates: Partial<Character>) => void;
  deleteCharacter: (id: string) => void;
  
  // Event actions
  addEvent: (event: Omit<Event, 'id' | 'createdAt' | 'updatedAt'>) => void;
  updateEvent: (id: string, updates: Partial<Event>) => void;
  deleteEvent: (id: string) => void;
  
  // Chapter actions
  addChapter: (chapter: Omit<Chapter, 'id' | 'createdAt' | 'updatedAt'>) => void;
  updateChapter: (id: string, updates: Partial<Chapter>) => void;
  deleteChapter: (id: string) => void;
  setCurrentChapter: (id: string) => void;
  
  // Plot actions
  addPlot: (plot: Omit<Plot, 'id' | 'createdAt' | 'updatedAt'>) => void;
  updatePlot: (id: string, updates: Partial<Plot>) => void;
  deletePlot: (id: string) => void;
  
  // Tag actions
  addTag: (tag: Omit<Tag, 'id' | 'createdAt'>) => void;
  updateTag: (id: string, updates: Partial<Tag>) => void;
  deleteTag: (id: string) => void;
  
  // UI actions
  setSearchQuery: (query: string) => void;
  setSelectedTags: (tags: string[]) => void;
  setViewMode: (mode: 'timeline' | 'characters' | 'plots' | 'chapters') => void;
  
  // Utility actions
  updateWordCount: () => void;
  getFilteredCharacters: () => Character[];
  getFilteredEvents: () => Event[];
  getFilteredChapters: () => Chapter[];
  getFilteredPlots: () => Plot[];
}

const defaultWordCountStats: WordCountStats = {
  total: 0,
  byChapter: {},
  byCharacter: {},
  byPlot: {},
  daily: {}
};

export const useStore = create<StoryStore>()(
  persist(
    (set, get) => ({
      // Initial state
      characters: [],
      events: [],
      chapters: [],
      plots: [],
      tags: [],
      timeline: [],
      wordCountStats: defaultWordCountStats,
      currentChapter: undefined,
      searchQuery: '',
      selectedTags: [],
      viewMode: 'timeline',

      // Character actions
      addCharacter: (characterData) => {
        const character: Character = {
          ...characterData,
          id: uuidv4(),
          createdAt: new Date(),
          updatedAt: new Date(),
        };
        set((state) => ({
          characters: [...state.characters, character],
          timeline: [
            ...state.timeline,
            {
              id: uuidv4(),
              title: `${character.name} created`,
              date: new Date(),
              type: 'character-birth',
              relatedId: character.id,
              description: `Character ${character.name} was added to the story.`
            }
          ]
        }));
        get().updateWordCount();
      },

      updateCharacter: (id, updates) => {
        set((state) => ({
          characters: state.characters.map((char) =>
            char.id === id ? { ...char, ...updates, updatedAt: new Date() } : char
          ),
        }));
        get().updateWordCount();
      },

      deleteCharacter: (id) => {
        set((state) => ({
          characters: state.characters.filter((char) => char.id !== id),
          events: state.events.map((event) => ({
            ...event,
            characters: event.characters.filter((charId) => charId !== id)
          })),
          plots: state.plots.map((plot) => ({
            ...plot,
            characters: plot.characters.filter((charId) => charId !== id)
          }))
        }));
        get().updateWordCount();
      },

      // Event actions
      addEvent: (eventData) => {
        const event: Event = {
          ...eventData,
          id: uuidv4(),
          createdAt: new Date(),
          updatedAt: new Date(),
        };
        set((state) => ({
          events: [...state.events, event],
          timeline: [
            ...state.timeline,
            {
              id: uuidv4(),
              title: event.title,
              date: event.date,
              type: 'event',
              relatedId: event.id,
              description: event.description
            }
          ]
        }));
        get().updateWordCount();
      },

      updateEvent: (id, updates) => {
        set((state) => ({
          events: state.events.map((event) =>
            event.id === id ? { ...event, ...updates, updatedAt: new Date() } : event
          ),
        }));
        get().updateWordCount();
      },

      deleteEvent: (id) => {
        set((state) => ({
          events: state.events.filter((event) => event.id !== id),
          timeline: state.timeline.filter((timelineEvent) => timelineEvent.relatedId !== id)
        }));
        get().updateWordCount();
      },

      // Chapter actions
      addChapter: (chapterData) => {
        const chapter: Chapter = {
          ...chapterData,
          id: uuidv4(),
          createdAt: new Date(),
          updatedAt: new Date(),
        };
        set((state) => ({
          chapters: [...state.chapters, chapter].sort((a, b) => a.order - b.order)
        }));
        get().updateWordCount();
      },

      updateChapter: (id, updates) => {
        set((state) => ({
          chapters: state.chapters.map((chapter) =>
            chapter.id === id ? { ...chapter, ...updates, updatedAt: new Date() } : chapter
          ).sort((a, b) => a.order - b.order)
        }));
        get().updateWordCount();
      },

      deleteChapter: (id) => {
        set((state) => ({
          chapters: state.chapters.filter((chapter) => chapter.id !== id),
          events: state.events.map((event) => ({
            ...event,
            chapterId: event.chapterId === id ? undefined : event.chapterId
          }))
        }));
        get().updateWordCount();
      },

      setCurrentChapter: (id) => {
        set({ currentChapter: id });
      },

      // Plot actions
      addPlot: (plotData) => {
        const plot: Plot = {
          ...plotData,
          id: uuidv4(),
          createdAt: new Date(),
          updatedAt: new Date(),
        };
        set((state) => ({
          plots: [...state.plots, plot]
        }));
        get().updateWordCount();
      },

      updatePlot: (id, updates) => {
        set((state) => ({
          plots: state.plots.map((plot) =>
            plot.id === id ? { ...plot, ...updates, updatedAt: new Date() } : plot
          )
        }));
        get().updateWordCount();
      },

      deletePlot: (id) => {
        set((state) => ({
          plots: state.plots.filter((plot) => plot.id !== id),
          events: state.events.map((event) => ({
            ...event,
            plotId: event.plotId === id ? undefined : event.plotId
          }))
        }));
        get().updateWordCount();
      },

      // Tag actions
      addTag: (tagData) => {
        const tag: Tag = {
          ...tagData,
          id: uuidv4(),
          createdAt: new Date(),
        };
        set((state) => ({
          tags: [...state.tags, tag]
        }));
      },

      updateTag: (id, updates) => {
        set((state) => ({
          tags: state.tags.map((tag) =>
            tag.id === id ? { ...tag, ...updates } : tag
          )
        }));
      },

      deleteTag: (id) => {
        set((state) => ({
          tags: state.tags.filter((tag) => tag.id !== id),
          characters: state.characters.map((char) => ({
            ...char,
            tags: char.tags.filter((tagId) => tagId !== id)
          })),
          events: state.events.map((event) => ({
            ...event,
            tags: event.tags.filter((tagId) => tagId !== id)
          })),
          chapters: state.chapters.map((chapter) => ({
            ...chapter,
            tags: chapter.tags.filter((tagId) => tagId !== id)
          })),
          plots: state.plots.map((plot) => ({
            ...plot,
            tags: plot.tags.filter((tagId) => tagId !== id)
          }))
        }));
      },

      // UI actions
      setSearchQuery: (query) => set({ searchQuery: query }),
      setSelectedTags: (tags) => set({ selectedTags: tags }),
      setViewMode: (mode) => set({ viewMode: mode }),

      // Utility actions
      updateWordCount: () => {
        const state = get();
        const byChapter: { [key: string]: number } = {};
        const byCharacter: { [key: string]: number } = {};
        const byPlot: { [key: string]: number } = {};
        const daily: { [key: string]: number } = {};

        // Calculate word counts
        state.chapters.forEach((chapter) => {
          byChapter[chapter.id] = chapter.wordCount;
        });

        state.events.forEach((event) => {
          event.characters.forEach((charId) => {
            byCharacter[charId] = (byCharacter[charId] || 0) + event.wordCount;
          });
          if (event.plotId) {
            byPlot[event.plotId] = (byPlot[event.plotId] || 0) + event.wordCount;
          }
          const date = event.date.toISOString().split('T')[0];
          daily[date] = (daily[date] || 0) + event.wordCount;
        });

        const total = Object.values(byChapter).reduce((sum, count) => sum + count, 0);

        set({
          wordCountStats: {
            total,
            byChapter,
            byCharacter,
            byPlot,
            daily
          }
        });
      },

      getFilteredCharacters: () => {
        const state = get();
        let filtered = state.characters;

        if (state.searchQuery) {
          const query = state.searchQuery.toLowerCase();
          filtered = filtered.filter((char) =>
            char.name.toLowerCase().includes(query) ||
            char.description.toLowerCase().includes(query) ||
            char.role.toLowerCase().includes(query)
          );
        }

        if (state.selectedTags.length > 0) {
          filtered = filtered.filter((char) =>
            char.tags.some((tagId) => state.selectedTags.includes(tagId))
          );
        }

        return filtered;
      },

      getFilteredEvents: () => {
        const state = get();
        let filtered = state.events;

        if (state.searchQuery) {
          const query = state.searchQuery.toLowerCase();
          filtered = filtered.filter((event) =>
            event.title.toLowerCase().includes(query) ||
            event.description.toLowerCase().includes(query) ||
            event.location.toLowerCase().includes(query)
          );
        }

        if (state.selectedTags.length > 0) {
          filtered = filtered.filter((event) =>
            event.tags.some((tagId) => state.selectedTags.includes(tagId))
          );
        }

        return filtered.sort((a, b) => a.date.getTime() - b.date.getTime());
      },

      getFilteredChapters: () => {
        const state = get();
        let filtered = state.chapters;

        if (state.searchQuery) {
          const query = state.searchQuery.toLowerCase();
          filtered = filtered.filter((chapter) =>
            chapter.title.toLowerCase().includes(query) ||
            chapter.description.toLowerCase().includes(query) ||
            chapter.content.toLowerCase().includes(query)
          );
        }

        if (state.selectedTags.length > 0) {
          filtered = filtered.filter((chapter) =>
            chapter.tags.some((tagId) => state.selectedTags.includes(tagId))
          );
        }

        return filtered.sort((a, b) => a.order - b.order);
      },

      getFilteredPlots: () => {
        const state = get();
        let filtered = state.plots;

        if (state.searchQuery) {
          const query = state.searchQuery.toLowerCase();
          filtered = filtered.filter((plot) =>
            plot.title.toLowerCase().includes(query) ||
            plot.description.toLowerCase().includes(query)
          );
        }

        if (state.selectedTags.length > 0) {
          filtered = filtered.filter((plot) =>
            plot.tags.some((tagId) => state.selectedTags.includes(tagId))
          );
        }

        return filtered;
      },
    }),
    {
      name: 'story-management-storage',
      partialize: (state) => ({
        characters: state.characters,
        events: state.events,
        chapters: state.chapters,
        plots: state.plots,
        tags: state.tags,
        timeline: state.timeline,
        wordCountStats: state.wordCountStats,
        currentChapter: state.currentChapter,
      }),
    }
  )
);