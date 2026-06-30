import { useEffect, useState, useMemo, useCallback } from 'react'
import {
  ReactFlow,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  Panel,
  Node,
  Edge
} from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import { useRepoStore } from '@/store/repoStore'
import { FileNode } from './FileNode'
import { calculateForceLayout } from '@/lib/graphLayout'
import { Button } from '@/components/ui/Button'
import { RefreshCw } from 'lucide-react'

const nodeTypes = {
  fileNode: FileNode,
}

export function DependencyGraph() {
  const { graphData, selectFile, selectedFile } = useRepoStore()
  
  const [nodes, setNodes, onNodesChange] = useNodesState([])
  const [edges, setEdges, onEdgesChange] = useEdgesState([])
  const [isLoading, setIsLoading] = useState(true)

  const buildGraph = useCallback(async () => {
    if (!graphData) return
    setIsLoading(true)
    try {
      // Calculate D3 Force Layout
      const { nodes: layoutedNodes, edges: layoutedEdges } = await calculateForceLayout(
        graphData,
        window.innerWidth - 400, // Account for sidebars
        window.innerHeight - 200 // Account for headers
      )
      setNodes(layoutedNodes)
      setEdges(layoutedEdges)
    } catch (e) {
      console.error("Failed to layout graph:", e)
    } finally {
      setIsLoading(false)
    }
  }, [graphData, setNodes, setEdges])

  useEffect(() => {
    buildGraph()
  }, [buildGraph])

  const onNodeClick = (_: React.MouseEvent, node: Node) => {
    selectFile(node.data as any)
  }

  const onPaneClick = () => {
    selectFile(null)
  }

  if (isLoading) {
    return (
      <div className="w-full h-full flex flex-col items-center justify-center bg-background">
        <RefreshCw className="w-8 h-8 text-accent animate-spin mb-4" />
        <p className="text-muted font-mono animate-pulse">Calculating optimal layout...</p>
      </div>
    )
  }

  return (
    <div className="w-full h-full bg-background relative">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onNodeClick={onNodeClick}
        onPaneClick={onPaneClick}
        nodeTypes={nodeTypes}
        fitView
        fitViewOptions={{ padding: 0.2 }}
        minZoom={0.1}
        maxZoom={4}
        panOnScroll
        panOnDrag
        zoomOnPinch
        selectionOnDrag={false}
        proOptions={{ hideAttribution: true }}
      >
        <Background color="#1E293B" gap={16} size={1} />
        <Controls />
        
        {/* Graph Legend / Controls */}
        <Panel position="top-right" className="bg-surface/90 backdrop-blur border border-border p-3 rounded-lg shadow-xl">
          <div className="flex flex-col space-y-2 text-xs">
            <h4 className="font-semibold text-foreground mb-1">Complexity Heatmap</h4>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-node-low" />
              <span className="text-muted">Low (&lt;10)</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-node-medium" />
              <span className="text-muted">Medium (10-25)</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-node-high" />
              <span className="text-muted">High (&gt;25)</span>
            </div>
            
            <div className="border-t border-border mt-2 pt-2">
              <Button 
                variant="outline" 
                size="sm" 
                className="w-full text-xs h-7"
                onClick={buildGraph}
              >
                <RefreshCw className="w-3 h-3 mr-2" />
                Relayout Graph
              </Button>
            </div>
          </div>
        </Panel>
      </ReactFlow>
    </div>
  )
}
