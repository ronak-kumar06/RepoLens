"use client"

import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { useRepoStore } from "@/store/repoStore"
import { Skeleton } from "@/components/ui/Skeleton"
import { Button } from "@/components/ui/Button"
import { Network, ListTree, BrainCircuit, BarChart3 } from "lucide-react"

// Stubs for next phases
const DependencyGraph = () => <div className="w-full h-full flex items-center justify-center text-muted">Dependency Graph Area (Phase 7)</div>
const FileDetailsPanel = () => <div className="w-80 h-full border-l border-border bg-surface flex items-center justify-center text-muted text-center p-4">File Details (Phase 8)</div>
const MetricsOverview = () => <div className="h-24 border-b border-border bg-surface flex items-center justify-center text-muted">Metrics Overview (Phase 9)</div>
const HeatmapView = () => <div className="w-full h-full flex items-center justify-center text-muted">Complexity Heatmap (Phase 10)</div>
const RepoInsightsView = () => <div className="w-full h-full flex items-center justify-center text-muted">AI Repository Insights (Phase 8)</div>

type Tab = 'graph' | 'heatmap' | 'insights'

export default function Dashboard() {
  const router = useRouter()
  const { repoPath, graphData, isAnalyzing } = useRepoStore()
  const [activeTab, setActiveTab] = useState<Tab>('graph')

  // Redirect to home if no repository is loaded or being loaded
  useEffect(() => {
    if (!repoPath && !isAnalyzing) {
      router.push("/")
    }
  }, [repoPath, isAnalyzing, router])

  if (isAnalyzing || (!graphData && repoPath)) {
    return (
      <div className="flex w-full h-full items-center justify-center bg-background">
        <div className="flex flex-col items-center space-y-4">
          <div className="w-12 h-12 border-4 border-accent border-t-transparent rounded-full animate-spin" />
          <p className="text-muted font-mono animate-pulse">Analyzing {repoPath}...</p>
        </div>
      </div>
    )
  }

  if (!graphData) return null

  return (
    <div className="flex flex-col w-full h-full">
      {/* Top Metrics Row */}
      <MetricsOverview />

      {/* Main Content Area */}
      <div className="flex flex-1 overflow-hidden relative">
        {/* Left Toolbar / Tabs */}
        <div className="w-16 border-r border-border bg-surface-2 flex flex-col items-center py-4 space-y-4 z-10 shrink-0">
          <Button 
            variant="ghost" 
            size="icon" 
            className={`rounded-xl ${activeTab === 'graph' ? 'bg-accent/20 text-accent' : 'text-muted hover:text-foreground'}`}
            onClick={() => setActiveTab('graph')}
            title="Dependency Graph"
          >
            <Network className="w-6 h-6" />
          </Button>
          <Button 
            variant="ghost" 
            size="icon" 
            className={`rounded-xl ${activeTab === 'heatmap' ? 'bg-accent/20 text-accent' : 'text-muted hover:text-foreground'}`}
            onClick={() => setActiveTab('heatmap')}
            title="Complexity Heatmap"
          >
            <BarChart3 className="w-6 h-6" />
          </Button>
          <Button 
            variant="ghost" 
            size="icon" 
            className={`rounded-xl ${activeTab === 'insights' ? 'bg-accent/20 text-accent' : 'text-muted hover:text-foreground'}`}
            onClick={() => setActiveTab('insights')}
            title="AI Repository Insights"
          >
            <BrainCircuit className="w-6 h-6" />
          </Button>
        </div>

        {/* View Area */}
        <div className="flex-1 bg-background relative overflow-hidden">
          {activeTab === 'graph' && <DependencyGraph />}
          {activeTab === 'heatmap' && <HeatmapView />}
          {activeTab === 'insights' && <RepoInsightsView />}
        </div>

        {/* Right Sidebar (Contextual) */}
        {activeTab === 'graph' && <FileDetailsPanel />}
      </div>
    </div>
  )
}
