import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      localStorage.removeItem('auth_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// API endpoints
export const apiClient = {
  // Characters
  characters: {
    list: (params?: { search?: string; skip?: number; limit?: number }) =>
      api.get('/characters', { params }),
    get: (id: string) => api.get(`/characters/${id}`),
    create: (data: any) => api.post('/characters', data),
    update: (id: string, data: any) => api.put(`/characters/${id}`, data),
    delete: (id: string) => api.delete(`/characters/${id}`),
    relationships: (id: string) => api.get(`/characters/${id}/relationships`),
    createRelationship: (id: string, data: any) => api.post(`/characters/${id}/relationships`, data),
    aiSuggestions: (id: string, type?: string) => api.post(`/characters/${id}/ai-suggestions`, { suggestion_type: type }),
  },

  // Events
  events: {
    list: (params?: { search?: string; skip?: number; limit?: number }) =>
      api.get('/events', { params }),
    get: (id: string) => api.get(`/events/${id}`),
    create: (data: any) => api.post('/events', data),
    update: (id: string, data: any) => api.put(`/events/${id}`, data),
    delete: (id: string) => api.delete(`/events/${id}`),
  },

  // Chapters
  chapters: {
    list: (params?: { search?: string; skip?: number; limit?: number }) =>
      api.get('/chapters', { params }),
    get: (id: string) => api.get(`/chapters/${id}`),
    create: (data: any) => api.post('/chapters', data),
    update: (id: string, data: any) => api.put(`/chapters/${id}`, data),
    delete: (id: string) => api.delete(`/chapters/${id}`),
    reorder: (data: any) => api.post('/chapters/reorder', data),
  },

  // Plots
  plots: {
    list: (params?: { search?: string; skip?: number; limit?: number }) =>
      api.get('/plots', { params }),
    get: (id: string) => api.get(`/plots/${id}`),
    create: (data: any) => api.post('/plots', data),
    update: (id: string, data: any) => api.put(`/plots/${id}`, data),
    delete: (id: string) => api.delete(`/plots/${id}`),
  },

  // Places
  places: {
    list: (params?: { search?: string; skip?: number; limit?: number }) =>
      api.get('/places', { params }),
    get: (id: string) => api.get(`/places/${id}`),
    create: (data: any) => api.post('/places', data),
    update: (id: string, data: any) => api.put(`/places/${id}`, data),
    delete: (id: string) => api.delete(`/places/${id}`),
  },

  // Search
  search: {
    semantic: (query: string, entityTypes?: string[]) =>
      api.post('/search/semantic', { query, entity_types: entityTypes }),
    lexical: (query: string, entityTypes?: string[]) =>
      api.post('/search/lexical', { query, entity_types: entityTypes }),
    hybrid: (query: string, entityTypes?: string[]) =>
      api.post('/search/hybrid', { query, entity_types: entityTypes }),
  },

  // Timeline
  timeline: {
    get: (params?: { start_date?: string; end_date?: string; plot_id?: string }) =>
      api.get('/timeline', { params }),
    create: (data: any) => api.post('/timeline', data),
    update: (id: string, data: any) => api.put(`/timeline/${id}`, data),
    delete: (id: string) => api.delete(`/timeline/${id}`),
  },

  // AI
  ai: {
    generateText: (prompt: string, options?: any) =>
      api.post('/ai/generate-text', { prompt, ...options }),
    generateEmbeddings: (texts: string[]) =>
      api.post('/ai/embeddings', { texts }),
    analyzeSentiment: (text: string) =>
      api.post('/ai/sentiment', { text }),
    continuityCheck: (data: any) =>
      api.post('/ai/continuity', data),
  },
}

export { api }