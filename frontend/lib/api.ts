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
      api.get('/characters', { params }).then(res => res.data),
    get: (id: string) => api.get(`/characters/${id}`).then(res => res.data),
    create: (data: any) => api.post('/characters', data).then(res => res.data),
    update: (id: string, data: any) => api.put(`/characters/${id}`, data).then(res => res.data),
    delete: (id: string) => api.delete(`/characters/${id}`).then(res => res.data),
    relationships: (id: string) => api.get(`/characters/${id}/relationships`).then(res => res.data),
    createRelationship: (id: string, data: any) => api.post(`/characters/${id}/relationships`, data).then(res => res.data),
    aiSuggestions: (id: string, type?: string) => api.post(`/characters/${id}/ai-suggestions`, { suggestion_type: type }).then(res => res.data),
  },

  // Events
  events: {
    list: (params?: { search?: string; skip?: number; limit?: number }) =>
      api.get('/events', { params }).then(res => res.data),
    get: (id: string) => api.get(`/events/${id}`).then(res => res.data),
    create: (data: any) => api.post('/events', data).then(res => res.data),
    update: (id: string, data: any) => api.put(`/events/${id}`, data).then(res => res.data),
    delete: (id: string) => api.delete(`/events/${id}`).then(res => res.data),
  },

  // Chapters
  chapters: {
    list: (params?: { search?: string; skip?: number; limit?: number }) =>
      api.get('/chapters', { params }).then(res => res.data),
    get: (id: string) => api.get(`/chapters/${id}`).then(res => res.data),
    create: (data: any) => api.post('/chapters', data).then(res => res.data),
    update: (id: string, data: any) => api.put(`/chapters/${id}`, data).then(res => res.data),
    delete: (id: string) => api.delete(`/chapters/${id}`).then(res => res.data),
    reorder: (data: any) => api.post('/chapters/reorder', data).then(res => res.data),
  },

  // Plots
  plots: {
    list: (params?: { search?: string; skip?: number; limit?: number }) =>
      api.get('/plots', { params }).then(res => res.data),
    get: (id: string) => api.get(`/plots/${id}`).then(res => res.data),
    create: (data: any) => api.post('/plots', data).then(res => res.data),
    update: (id: string, data: any) => api.put(`/plots/${id}`, data).then(res => res.data),
    delete: (id: string) => api.delete(`/plots/${id}`).then(res => res.data),
  },

  // Places
  places: {
    list: (params?: { search?: string; skip?: number; limit?: number }) =>
      api.get('/places', { params }).then(res => res.data),
    get: (id: string) => api.get(`/places/${id}`).then(res => res.data),
    create: (data: any) => api.post('/places', data).then(res => res.data),
    update: (id: string, data: any) => api.put(`/places/${id}`, data).then(res => res.data),
    delete: (id: string) => api.delete(`/places/${id}`).then(res => res.data),
  },

  // Search
  search: {
    semantic: (query: string, entityTypes?: string[]) =>
      api.post('/search/semantic', { query, entity_types: entityTypes }).then(res => res.data),
    lexical: (query: string, entityTypes?: string[]) =>
      api.post('/search/lexical', { query, entity_types: entityTypes }).then(res => res.data),
    hybrid: (query: string, entityTypes?: string[]) =>
      api.post('/search/hybrid', { query, entity_types: entityTypes }).then(res => res.data),
  },

  // Timeline
  timeline: {
    get: (params?: { start_date?: string; end_date?: string; plot_id?: string }) =>
      api.get('/timeline', { params }).then(res => res.data),
    create: (data: any) => api.post('/timeline', data).then(res => res.data),
    update: (id: string, data: any) => api.put(`/timeline/${id}`, data).then(res => res.data),
    delete: (id: string) => api.delete(`/timeline/${id}`).then(res => res.data),
  },

  // AI
  ai: {
    generateText: (prompt: string, options?: any) =>
      api.post('/ai/generate-text', { prompt, ...options }).then(res => res.data),
    generateEmbeddings: (texts: string[]) =>
      api.post('/ai/embeddings', { texts }).then(res => res.data),
    analyzeSentiment: (text: string) =>
      api.post('/ai/sentiment', { text }).then(res => res.data),
    continuityCheck: (data: any) =>
      api.post('/ai/continuity', data).then(res => res.data),
  },
}

export { api }