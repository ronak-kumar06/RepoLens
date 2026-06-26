import {
  GraphData,
  RepoMetrics,
  ExplainFileResponse,
  RepoInsightsResponse
} from '@/types'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message)
    this.name = 'ApiError'
  }
}

async function fetcher<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  })

  if (!response.ok) {
    let errorMsg = 'An error occurred'
    try {
      const errorData = await response.json()
      errorMsg = errorData.detail || errorData.message || errorMsg
    } catch {
      // Ignored
    }
    throw new ApiError(response.status, errorMsg)
  }

  return response.json()
}

export const api = {
  health: () => fetcher<{ status: string; ai_available: boolean; version: string }>('/health'),
  
  analyzeRepo: (path: string) => 
    fetcher<GraphData>('/repository/analyze', {
      method: 'POST',
      body: JSON.stringify({ path })
    }),
    
  getMetrics: (path: string) => 
    fetcher<RepoMetrics>(`/repository/metrics?path=${encodeURIComponent(path)}`),
    
  explainFile: (filepath: string) => 
    fetcher<ExplainFileResponse>('/ai/explain-file', {
      method: 'POST',
      body: JSON.stringify({ filepath })
    }),
    
  explainRepo: (path: string) => 
    fetcher<RepoInsightsResponse>('/ai/explain-repository', {
      method: 'POST',
      body: JSON.stringify({ path })
    })
}
