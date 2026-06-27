import { useState, useEffect } from 'react'
import { useRepoStore } from '@/store/repoStore'
import { api } from '@/lib/api'
import { RepoInsightsResponse } from '@/types'
import { BrainCircuit, AlertTriangle, Lightbulb, Cuboid, RefreshCw, ServerCrash } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Skeleton } from '@/components/ui/Skeleton'

export function RepoInsightsView() {
  const { repoPath, graphData } = useRepoStore()
  const [insights, setInsights] = useState<RepoInsightsResponse | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchInsights = async () => {
    if (!repoPath || !graphData) return
    setIsLoading(true)
    setError(null)
    try {
      const data = await api.explainRepo(repoPath)
      if (data.error) {
        setError(data.error)
      } else {
        setInsights(data)
      }
    } catch (e: any) {
      setError(e.message || "Failed to fetch repository insights")
    } finally {
      setIsLoading(false)
    }
  }

  // Auto-fetch if we haven't loaded it yet for this repo
  useEffect(() => {
    if (repoPath && graphData && !insights && !isLoading && !error) {
      fetchInsights()
    }
  }, [repoPath, graphData]) // eslint-disable-line react-hooks/exhaustive-deps

  if (isLoading) {
    return (
      <div className="w-full h-full flex flex-col items-center justify-center bg-background p-6">
        <div className="max-w-2xl w-full space-y-6">
          <div className="flex items-center space-x-4 mb-8">
            <BrainCircuit className="w-10 h-10 text-accent animate-pulse" />
            <div>
              <h2 className="text-2xl font-bold">Analyzing Repository Architecture</h2>
              <p className="text-muted">Gemini is processing graph structure and metrics...</p>
            </div>
          </div>
          <div className="space-y-4">
            <Skeleton className="h-24 w-full" />
            <Skeleton className="h-32 w-full" />
            <Skeleton className="h-32 w-full" />
          </div>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="w-full h-full flex flex-col items-center justify-center bg-background p-6 text-center space-y-4">
        <ServerCrash className="w-16 h-16 text-danger opacity-80" />
        <h2 className="text-2xl font-bold text-foreground">AI Analysis Failed</h2>
        <p className="text-muted max-w-md">{error}</p>
        <Button onClick={fetchInsights} className="mt-4">
          <RefreshCw className="w-4 h-4 mr-2" /> Retry Analysis
        </Button>
      </div>
    )
  }

  if (!insights) return null

  return (
    <div className="w-full h-full overflow-y-auto bg-background p-6 lg:p-10 animate-fade-in">
      <div className="max-w-4xl mx-auto space-y-8">
        
        {/* Header */}
        <div className="flex items-start justify-between border-b border-border pb-6">
          <div className="space-y-2">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-accent/20 rounded-lg">
                <BrainCircuit className="w-8 h-8 text-accent" />
              </div>
              <h2 className="text-3xl font-bold tracking-tight">Architecture Insights</h2>
            </div>
            <p className="text-muted text-lg">{insights.architecture_summary}</p>
          </div>
          {insights.cached && (
            <span className="text-xs bg-surface-2 text-muted px-2 py-1 rounded border border-border">
              Cached Result
            </span>
          )}
        </div>

        {/* Content Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          
          {/* Key Modules */}
          <div className="glass-card rounded-xl p-6 space-y-4">
            <div className="flex items-center space-x-2 text-foreground font-semibold">
              <Cuboid className="w-5 h-5 text-accent" />
              <h3>Key Modules</h3>
            </div>
            <ul className="space-y-3">
              {insights.key_modules.map((module, i) => (
                <li key={i} className="text-sm text-muted bg-surface p-3 rounded-lg border border-border flex items-start">
                  <span className="w-1.5 h-1.5 rounded-full bg-accent mt-1.5 mr-3 shrink-0" />
                  {module}
                </li>
              ))}
            </ul>
          </div>

          {/* Core Insights */}
          <div className="glass-card rounded-xl p-6 space-y-4">
            <div className="flex items-center space-x-2 text-foreground font-semibold">
              <BrainCircuit className="w-5 h-5 text-success" />
              <h3>Design Insights</h3>
            </div>
            <ul className="space-y-3">
              {insights.insights.map((insight, i) => (
                <li key={i} className="text-sm text-muted bg-surface p-3 rounded-lg border border-border flex items-start">
                  <span className="w-1.5 h-1.5 rounded-full bg-success mt-1.5 mr-3 shrink-0" />
                  {insight}
                </li>
              ))}
            </ul>
          </div>

          {/* Risks */}
          <div className="glass-card rounded-xl p-6 space-y-4">
            <div className="flex items-center space-x-2 text-danger font-semibold">
              <AlertTriangle className="w-5 h-5" />
              <h3 className="text-foreground">Potential Risks & Debt</h3>
            </div>
            <ul className="space-y-3">
              {insights.risks.length > 0 ? insights.risks.map((risk, i) => (
                <li key={i} className="text-sm text-muted bg-danger/5 p-3 rounded-lg border border-danger/20 flex items-start">
                  <span className="w-1.5 h-1.5 rounded-full bg-danger mt-1.5 mr-3 shrink-0" />
                  {risk}
                </li>
              )) : (
                <li className="text-sm text-muted italic p-3">No major structural risks identified.</li>
              )}
            </ul>
          </div>

          {/* Suggestions */}
          <div className="glass-card rounded-xl p-6 space-y-4">
            <div className="flex items-center space-x-2 text-warning font-semibold">
              <Lightbulb className="w-5 h-5" />
              <h3 className="text-foreground">Refactoring Suggestions</h3>
            </div>
            <ul className="space-y-3">
              {insights.suggestions.map((suggestion, i) => (
                <li key={i} className="text-sm text-muted bg-warning/5 p-3 rounded-lg border border-warning/20 flex items-start">
                  <span className="w-1.5 h-1.5 rounded-full bg-warning mt-1.5 mr-3 shrink-0" />
                  {suggestion}
                </li>
              ))}
            </ul>
          </div>

        </div>
      </div>
    </div>
  )
}
