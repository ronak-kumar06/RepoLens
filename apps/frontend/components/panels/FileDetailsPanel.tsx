import { useState, useEffect } from 'react'
import { X, FileCode2, Zap, LayoutList, BrainCircuit, RefreshCw } from 'lucide-react'
import { useRepoStore } from '@/store/repoStore'
import { formatBytes, getComplexityColor } from '@/lib/utils'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Skeleton } from '@/components/ui/Skeleton'
import { api } from '@/lib/api'

export function FileDetailsPanel() {
  const { selectedFile, selectFile } = useRepoStore()
  const [aiSummary, setAiSummary] = useState<string | null>(null)
  const [isAiLoading, setIsAiLoading] = useState(false)
  const [aiError, setAiError] = useState<string | null>(null)

  useEffect(() => {
    // Reset AI state when selected file changes
    setAiSummary(null)
    setAiError(null)
  }, [selectedFile])

  if (!selectedFile) return null

  const handleExplain = async () => {
    setIsAiLoading(true)
    setAiError(null)
    try {
      const result = await api.explainFile(selectedFile.filepath)
      if (result.error) {
        setAiError(result.error)
      } else {
        setAiSummary(result.summary)
      }
    } catch (e: any) {
      setAiError(e.message || "Failed to fetch AI explanation")
    } finally {
      setIsAiLoading(false)
    }
  }

  return (
    <div className="w-96 h-full bg-surface border-l border-border flex flex-col shadow-2xl animate-slide-in-right z-20 shrink-0">
      {/* Header */}
      <div className="h-16 flex items-center justify-between px-4 border-b border-border bg-surface-2/50 shrink-0">
        <div className="flex items-center space-x-2 truncate">
          <FileCode2 className="w-5 h-5 text-accent shrink-0" />
          <h3 className="font-semibold text-foreground truncate" title={selectedFile.filepath}>
            {selectedFile.label}
          </h3>
        </div>
        <Button variant="ghost" size="icon" onClick={() => selectFile(null)} className="shrink-0">
          <X className="w-5 h-5" />
        </Button>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-4 space-y-6">
        
        {/* Metrics Card */}
        <div className="space-y-3">
          <h4 className="text-sm font-semibold text-muted uppercase tracking-wider flex items-center">
            <Zap className="w-4 h-4 mr-2" /> Metrics
          </h4>
          <div className="grid grid-cols-2 gap-3">
            <div className="bg-background rounded-lg p-3 border border-border">
              <div className="text-xs text-muted mb-1">Lines of Code</div>
              <div className="text-xl font-mono font-semibold">{selectedFile.loc}</div>
            </div>
            <div className="bg-background rounded-lg p-3 border border-border">
              <div className="text-xs text-muted mb-1">Complexity</div>
              <div className={`text-xl font-mono font-semibold ${getComplexityColor(selectedFile.complexity)}`}>
                {selectedFile.complexity}
              </div>
            </div>
            <div className="bg-background rounded-lg p-3 border border-border">
              <div className="text-xs text-muted mb-1">Functions/Classes</div>
              <div className="text-xl font-mono font-semibold">{selectedFile.num_functions + selectedFile.num_classes}</div>
            </div>
            <div className="bg-background rounded-lg p-3 border border-border">
              <div className="text-xs text-muted mb-1">File Size</div>
              <div className="text-xl font-mono font-semibold">{formatBytes(selectedFile.size_bytes)}</div>
            </div>
          </div>
        </div>

        {/* Path Info */}
        <div className="space-y-2">
          <h4 className="text-sm font-semibold text-muted uppercase tracking-wider flex items-center">
            <LayoutList className="w-4 h-4 mr-2" /> Details
          </h4>
          <div className="text-sm bg-background p-3 rounded-lg border border-border break-all font-mono text-muted">
            {selectedFile.filepath}
          </div>
          <div className="flex space-x-2 mt-2">
            <Badge variant="outline">{selectedFile.type.toUpperCase()}</Badge>
            <Badge variant={selectedFile.complexity > 20 ? 'destructive' : selectedFile.complexity > 10 ? 'warning' : 'success'}>
              {selectedFile.complexity > 20 ? 'High Risk' : selectedFile.complexity > 10 ? 'Medium Risk' : 'Healthy'}
            </Badge>
          </div>
        </div>

        {/* AI Explanation Section */}
        <div className="space-y-3 pt-4 border-t border-border">
          <h4 className="text-sm font-semibold text-muted uppercase tracking-wider flex items-center">
            <BrainCircuit className="w-4 h-4 mr-2 text-accent" /> AI Insights
          </h4>
          
          {!aiSummary && !isAiLoading && !aiError && (
            <Button onClick={handleExplain} className="w-full h-10 shadow-lg shadow-accent-glow">
              <BrainCircuit className="w-4 h-4 mr-2" /> Generate Explanation
            </Button>
          )}

          {isAiLoading && (
            <div className="space-y-2 pt-2">
              <Skeleton className="h-4 w-full" />
              <Skeleton className="h-4 w-5/6" />
              <Skeleton className="h-4 w-4/6" />
              <div className="flex items-center text-xs text-muted mt-2 justify-center pt-2">
                <RefreshCw className="w-3 h-3 mr-2 animate-spin" /> Analyzing code...
              </div>
            </div>
          )}

          {aiError && (
            <div className="p-3 bg-danger/10 border border-danger/20 rounded-lg text-sm text-danger animate-fade-in">
              {aiError}
              <Button variant="outline" size="sm" onClick={handleExplain} className="w-full mt-2 h-8 text-xs bg-background">
                Retry
              </Button>
            </div>
          )}

          {aiSummary && (
            <div className="prose prose-invert prose-sm max-w-none text-muted bg-background p-4 rounded-lg border border-border animate-fade-in shadow-inner">
              <div className="whitespace-pre-wrap">{aiSummary}</div>
            </div>
          )}
        </div>

      </div>
    </div>
  )
}
