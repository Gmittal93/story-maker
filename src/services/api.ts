import { 
  Character, 
  Event, 
  Chapter, 
  Plot, 
  Place, 
  Tag, 
  TimelineEvent, 
  SearchResponse,
  CharacterRelationship,
  EventParticipant
} from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

class ApiService {
  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const url = `${API_BASE_URL}${endpoint}`;
    const response = await fetch(url, {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    });

    if (!response.ok) {
      throw new Error(`API request failed: ${response.statusText}`);
    }

    return response.json();
  }

  // Character endpoints
  async getCharacters(params?: {
    skip?: number;
    limit?: number;
    role?: string;
    search?: string;
  }): Promise<Character[]> {
    const searchParams = new URLSearchParams();
    if (params?.skip) searchParams.append('skip', params.skip.toString());
    if (params?.limit) searchParams.append('limit', params.limit.toString());
    if (params?.role) searchParams.append('role', params.role);
    if (params?.search) searchParams.append('search', params.search);

    const query = searchParams.toString();
    return this.request<Character[]>(`/characters${query ? `?${query}` : ''}`);
  }

  async getCharacter(id: string): Promise<Character> {
    return this.request<Character>(`/characters/${id}`);
  }

  async createCharacter(character: Omit<Character, 'id' | 'createdAt' | 'updatedAt'>): Promise<Character> {
    return this.request<Character>('/characters', {
      method: 'POST',
      body: JSON.stringify(character),
    });
  }

  async updateCharacter(id: string, character: Partial<Character>): Promise<Character> {
    return this.request<Character>(`/characters/${id}`, {
      method: 'PUT',
      body: JSON.stringify(character),
    });
  }

  async deleteCharacter(id: string): Promise<void> {
    await this.request(`/characters/${id}`, {
      method: 'DELETE',
    });
  }

  async getCharacterRelationships(characterId: string): Promise<CharacterRelationship[]> {
    return this.request<CharacterRelationship[]>(`/characters/${characterId}/relationships`);
  }

  async createCharacterRelationship(characterId: string, relationship: Omit<CharacterRelationship, 'id' | 'characterAId' | 'createdAt' | 'updatedAt'>): Promise<CharacterRelationship> {
    return this.request<CharacterRelationship>(`/characters/${characterId}/relationships`, {
      method: 'POST',
      body: JSON.stringify(relationship),
    });
  }

  // Event endpoints
  async getEvents(params?: {
    skip?: number;
    limit?: number;
    eventType?: string;
    plotId?: string;
    chapterId?: string;
    search?: string;
  }): Promise<Event[]> {
    const searchParams = new URLSearchParams();
    if (params?.skip) searchParams.append('skip', params.skip.toString());
    if (params?.limit) searchParams.append('limit', params.limit.toString());
    if (params?.eventType) searchParams.append('event_type', params.eventType);
    if (params?.plotId) searchParams.append('plot_id', params.plotId);
    if (params?.chapterId) searchParams.append('chapter_id', params.chapterId);
    if (params?.search) searchParams.append('search', params.search);

    const query = searchParams.toString();
    return this.request<Event[]>(`/events${query ? `?${query}` : ''}`);
  }

  async getEvent(id: string): Promise<Event> {
    return this.request<Event>(`/events/${id}`);
  }

  async createEvent(event: Omit<Event, 'id' | 'createdAt' | 'updatedAt'>): Promise<Event> {
    return this.request<Event>('/events', {
      method: 'POST',
      body: JSON.stringify(event),
    });
  }

  async updateEvent(id: string, event: Partial<Event>): Promise<Event> {
    return this.request<Event>(`/events/${id}`, {
      method: 'PUT',
      body: JSON.stringify(event),
    });
  }

  async deleteEvent(id: string): Promise<void> {
    await this.request(`/events/${id}`, {
      method: 'DELETE',
    });
  }

  async getEventParticipants(eventId: string): Promise<EventParticipant[]> {
    return this.request<EventParticipant[]>(`/events/${eventId}/participants`);
  }

  async addEventParticipant(eventId: string, participant: Omit<EventParticipant, 'eventId'>): Promise<EventParticipant> {
    return this.request<EventParticipant>(`/events/${eventId}/participants`, {
      method: 'POST',
      body: JSON.stringify(participant),
    });
  }

  // Chapter endpoints
  async getChapters(params?: {
    skip?: number;
    limit?: number;
    status?: string;
    search?: string;
  }): Promise<Chapter[]> {
    const searchParams = new URLSearchParams();
    if (params?.skip) searchParams.append('skip', params.skip.toString());
    if (params?.limit) searchParams.append('limit', params.limit.toString());
    if (params?.status) searchParams.append('status', params.status);
    if (params?.search) searchParams.append('search', params.search);

    const query = searchParams.toString();
    return this.request<Chapter[]>(`/chapters${query ? `?${query}` : ''}`);
  }

  async getChapter(id: string): Promise<Chapter> {
    return this.request<Chapter>(`/chapters/${id}`);
  }

  async createChapter(chapter: Omit<Chapter, 'id' | 'createdAt' | 'updatedAt'>): Promise<Chapter> {
    return this.request<Chapter>('/chapters', {
      method: 'POST',
      body: JSON.stringify(chapter),
    });
  }

  async updateChapter(id: string, chapter: Partial<Chapter>): Promise<Chapter> {
    return this.request<Chapter>(`/chapters/${id}`, {
      method: 'PUT',
      body: JSON.stringify(chapter),
    });
  }

  async deleteChapter(id: string): Promise<void> {
    await this.request(`/chapters/${id}`, {
      method: 'DELETE',
    });
  }

  // Plot endpoints
  async getPlots(params?: {
    skip?: number;
    limit?: number;
    status?: string;
    search?: string;
  }): Promise<Plot[]> {
    const searchParams = new URLSearchParams();
    if (params?.skip) searchParams.append('skip', params.skip.toString());
    if (params?.limit) searchParams.append('limit', params.limit.toString());
    if (params?.status) searchParams.append('status', params.status);
    if (params?.search) searchParams.append('search', params.search);

    const query = searchParams.toString();
    return this.request<Plot[]>(`/plots${query ? `?${query}` : ''}`);
  }

  async getPlot(id: string): Promise<Plot> {
    return this.request<Plot>(`/plots/${id}`);
  }

  async createPlot(plot: Omit<Plot, 'id' | 'createdAt' | 'updatedAt'>): Promise<Plot> {
    return this.request<Plot>('/plots', {
      method: 'POST',
      body: JSON.stringify(plot),
    });
  }

  async updatePlot(id: string, plot: Partial<Plot>): Promise<Plot> {
    return this.request<Plot>(`/plots/${id}`, {
      method: 'PUT',
      body: JSON.stringify(plot),
    });
  }

  async deletePlot(id: string): Promise<void> {
    await this.request(`/plots/${id}`, {
      method: 'DELETE',
    });
  }

  // Place endpoints
  async getPlaces(params?: {
    skip?: number;
    limit?: number;
    category?: string;
    search?: string;
  }): Promise<Place[]> {
    const searchParams = new URLSearchParams();
    if (params?.skip) searchParams.append('skip', params.skip.toString());
    if (params?.limit) searchParams.append('limit', params.limit.toString());
    if (params?.category) searchParams.append('category', params.category);
    if (params?.search) searchParams.append('search', params.search);

    const query = searchParams.toString();
    return this.request<Place[]>(`/places${query ? `?${query}` : ''}`);
  }

  async getPlace(id: string): Promise<Place> {
    return this.request<Place>(`/places/${id}`);
  }

  async createPlace(place: Omit<Place, 'id' | 'createdAt' | 'updatedAt'>): Promise<Place> {
    return this.request<Place>('/places', {
      method: 'POST',
      body: JSON.stringify(place),
    });
  }

  async updatePlace(id: string, place: Partial<Place>): Promise<Place> {
    return this.request<Place>(`/places/${id}`, {
      method: 'PUT',
      body: JSON.stringify(place),
    });
  }

  async deletePlace(id: string): Promise<void> {
    await this.request(`/places/${id}`, {
      method: 'DELETE',
    });
  }

  // Timeline endpoints
  async getTimelineEvents(params?: {
    skip?: number;
    limit?: number;
    startDate?: string;
    endDate?: string;
    eventType?: string;
  }): Promise<TimelineEvent[]> {
    const searchParams = new URLSearchParams();
    if (params?.skip) searchParams.append('skip', params.skip.toString());
    if (params?.limit) searchParams.append('limit', params.limit.toString());
    if (params?.startDate) searchParams.append('start_date', params.startDate);
    if (params?.endDate) searchParams.append('end_date', params.endDate);
    if (params?.eventType) searchParams.append('event_type', params.eventType);

    const query = searchParams.toString();
    return this.request<TimelineEvent[]>(`/timeline${query ? `?${query}` : ''}`);
  }

  // Search endpoints
  async search(query: string, entityType?: string, limit?: number): Promise<SearchResponse> {
    const searchParams = new URLSearchParams();
    searchParams.append('q', query);
    if (entityType) searchParams.append('entity_type', entityType);
    if (limit) searchParams.append('limit', limit.toString());

    return this.request<SearchResponse>(`/search?${searchParams.toString()}`);
  }

  async semanticSearch(query: string, entityType?: string, limit?: number): Promise<SearchResponse> {
    const searchParams = new URLSearchParams();
    searchParams.append('q', query);
    if (entityType) searchParams.append('entity_type', entityType);
    if (limit) searchParams.append('limit', limit.toString());

    return this.request<SearchResponse>(`/search/semantic?${searchParams.toString()}`);
  }
}

export const apiService = new ApiService();