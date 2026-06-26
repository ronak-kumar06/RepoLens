import { create } from 'zustand'
import { GraphData, RepoMetrics, GraphNode, LayoutMode } from '@/types'
import { api } from '@/lib/api'

interface RepoState {
  // State
  repoPath: string
  graphData: GraphData | null
  metrics: RepoMetrics | null
  selectedFile: GraphNode | null
  isAnalyzing: boolean
  error: string | null
  layoutMode: LayoutMode

  // Actions
  setRepoPath: (path: string) => void
  setLayoutMode: (mode: LayoutMode) => void
  selectFile: (node: GraphNode | null) => void
  clearRepo: () => void
  
  // Async Actions
  analyzeRepo: (path: string) => Promise<void>
}

export const useRepoStore = create<RepoState>((set) => ({
  // Initial State
  repoPath: '',
  graphData: null,
  metrics: null,
  selectedFile: null,
  isAnalyzing: false,
  error: null,
  layoutMode: 'force',

  // Actions
  setRepoPath: (path) => set({ repoPath: path }),
  setLayoutMode: (mode) => set({ layoutMode: mode }),
  selectFile: (node) => set({ selectedFile: node }),
  clearRepo: () => set({ 
    repoPath: '', 
    graphData: null, 
    metrics: null, 
    selectedFile: null, 
    error: null 
  }),

  // Async Actions
  analyzeRepo: async (path: string) => {
    set({ isAnalyzing: true, error: null, repoPath: path })
    try {
      // Fetch graph and metrics concurrently
      const [graphData, metrics] = await Promise.all([
        api.analyzeRepo(path),
        api.getMetrics(path)
      ])
      set({ graphData, metrics, isAnalyzing: false })
    } catch (err: any) {
      set({ 
        error: err.message || 'Failed to analyze repository', 
        isAnalyzing: false,
        graphData: null,
        metrics: null
      })
    }
  }
}))
