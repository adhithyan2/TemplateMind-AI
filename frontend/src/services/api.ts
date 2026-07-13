import axios, { AxiosError } from 'axios'
import type {
  AuthTokens,
  User,
  Document,
  DocumentBlock,
  Template,
  ExportRecord,
  Project,
  DocumentVersion,
  AIActionResponse,
  AISuggestion,
  OCRExtractResponse,
  PaginatedResponse,
} from '@/types'

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    if (error.response?.status === 401) {
      const refreshToken = localStorage.getItem('refresh_token')
      if (refreshToken) {
        try {
          const { data } = await axios.post('/api/v1/auth/refresh', {
            refresh_token: refreshToken,
          })
          localStorage.setItem('access_token', data.access_token)
          localStorage.setItem('refresh_token', data.refresh_token)
          if (error.config) {
            error.config.headers.Authorization = `Bearer ${data.access_token}`
            return api(error.config)
          }
        } catch {
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          window.location.href = '/login'
        }
      } else {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

// Auth
export const authApi = {
  signup: (data: { email: string; password: string; full_name: string }) =>
    api.post<AuthTokens>('/auth/signup', data),

  login: (data: { email: string; password: string }) =>
    api.post<AuthTokens>('/auth/login', data),

  refresh: (refresh_token: string) =>
    api.post<AuthTokens>('/auth/refresh', { refresh_token }),

  getMe: () => api.get<User>('/auth/me'),
}

// Documents
export const documentApi = {
  upload: (file: File, title?: string) => {
    const formData = new FormData()
    formData.append('file', file)
    if (title) formData.append('title', title)
    return api.post<Document>('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 120000,
    })
  },

  list: (params?: { page?: number; page_size?: number; status?: string }) =>
    api.get<PaginatedResponse<Document>>('/documents', { params }),

  get: (id: string) => api.get<Document>(`/documents/${id}`),

  update: (id: string, data: Partial<Document>) =>
    api.patch<Document>(`/documents/${id}`, data),

  delete: (id: string) => api.delete(`/documents/${id}`),
}

// Editor
export const editorApi = {
  getBlocks: (documentId: string) =>
    api.get<DocumentBlock[]>(`/editor/${documentId}/blocks`),

  updateBlock: (blockId: string, data: Partial<DocumentBlock>) =>
    api.patch<DocumentBlock>(`/editor/blocks/${blockId}`, data),

  createBlock: (documentId: string, data: Partial<DocumentBlock>) =>
    api.post<DocumentBlock>(`/editor/${documentId}/blocks`, data),

  deleteBlock: (blockId: string) =>
    api.delete(`/editor/blocks/${blockId}`),

  uploadImage: (documentId: string, file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post<DocumentBlock>(`/editor/${documentId}/images`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

// AI
export const aiApi = {
  action: (data: {
    document_id: string
    block_id: string
    action_type: string
    tone?: string
    custom_prompt?: string
  }) => api.post<AIActionResponse>('/ai/action', data),

  generateSection: (data: {
    document_id: string
    section_title: string
    context?: string
    style?: Record<string, unknown>
  }) => api.post('/ai/generate-section', data),

  suggestImprovements: (data: {
    document_id: string
    block_ids?: string[]
  }) => api.post<{ suggestions: AISuggestion[] }>('/ai/suggest-improvements', data),

  autoFill: (document_id: string) =>
    api.post('/ai/auto-fill', { document_id }),

  extractOCR: (data: { document_id: string; block_id: string }) =>
    api.post<OCRExtractResponse>('/ai/image-ocr', data),
}

// Export
export const exportApi = {
  exportPDF: (document_id: string, options?: Record<string, unknown>) =>
    api.post<ExportRecord>('/export/pdf', { document_id, options }),

  download: (exportId: string) =>
    api.get(`/export/download/${exportId}`, { responseType: 'blob' }),

  history: () => api.get<{ items: ExportRecord[]; total: number }>('/export/history'),
}

// Templates
export const templateApi = {
  list: (params?: { category?: string; page?: number; page_size?: number }) =>
    api.get<PaginatedResponse<Template>>('/templates', { params }),

  get: (id: string) => api.get<Template>(`/templates/${id}`),
}

// Projects
export const projectApi = {
  list: () => api.get<{ items: Project[]; total: number }>('/projects'),
  get: (id: string) => api.get<Project>(`/projects/${id}`),
  create: (data: { document_id: string; title: string }) => api.post<Project>('/projects', data),
  update: (id: string, data: Partial<Project>) => api.patch<Project>(`/projects/${id}`, data),
  delete: (id: string) => api.delete(`/projects/${id}`),
}

// Versions
export const versionApi = {
  list: (documentId: string) =>
    api.get<{ items: DocumentVersion[]; total: number }>(`/editor/${documentId}/versions`),
  create: (documentId: string, data: { change_description?: string }) =>
    api.post<DocumentVersion>(`/editor/${documentId}/versions`, data),
  get: (documentId: string, versionId: string) =>
    api.get<DocumentVersion>(`/editor/${documentId}/versions/${versionId}`),
}

// Users
export const userApi = {
  getProfile: () => api.get<User>('/users/profile'),
  updateProfile: (data: Partial<User>) => api.patch<User>('/users/profile', data),
  changePassword: (data: { current_password: string; new_password: string }) =>
    api.post('/users/change-password', data),
}

// Dashboard
export const dashboardApi = {
  stats: () => api.get<{ total_documents: number; ai_actions: number; exports: number; total_blocks: number }>('/documents/stats'),
}

export default api
