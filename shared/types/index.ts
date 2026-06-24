// Shared TypeScript types for the RepoLens monorepo.
// These mirror the Pydantic schemas in apps/analysis-engine/schemas/

export interface GraphNode {
  id: string
  label: string
  filepath: string
  type: 'python' | 'javascript' | 'typescript' | 'c' | 'cpp' | 'other'
  loc: number
  complexity: number
  num_functions: number
  num_classes: number
  num_imports: number
  size_bytes: number
}

export interface GraphEdge {
  source: string
  target: string
  relationship: string
}

export interface GraphData {
  nodes: GraphNode[]
  edges: GraphEdge[]
  circular_dependencies: string[][]
  orphan_files: string[]
  health_score: number
}

export interface FileMetrics {
  filepath: string
  filename: string
  lines_of_code: number
  num_functions: number
  num_classes: number
  num_imports: number
  cyclomatic_complexity: number
}

export interface RepoMetrics {
  total_files: number
  total_loc: number
  total_dependencies: number
  largest_file: string
  largest_file_loc: number
  most_connected_file: string
  most_connected_count: number
  avg_complexity: number
  max_complexity: number
  hotspots: FileMetrics[]
  language_breakdown: Record<string, number>
  total_functions: number
  total_classes: number
}

export interface ExplainFileResponse {
  summary: string
  cached: boolean
  error?: string
  ai_available: boolean
}

export interface RepoInsightsResponse {
  architecture_summary: string
  key_modules: string[]
  insights: string[]
  risks: string[]
  suggestions: string[]
  cached: boolean
  error?: string
  ai_available: boolean
}

export interface AnalyzeRequest {
  path: string
}

export interface ExplainFileRequest {
  filepath: string
}

export interface ExplainRepoRequest {
  path: string
}

export type LayoutMode = 'force' | 'hierarchical'
export type ComplexityLevel = 'low' | 'medium' | 'high'
export type FileType = 'python' | 'javascript' | 'typescript' | 'c' | 'cpp' | 'other'
