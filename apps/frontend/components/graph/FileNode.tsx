import { memo } from 'react'
import { Handle, Position } from '@xyflow/react'
import { GraphNode } from '@/types'
import { getComplexityBgColor, formatBytes } from '@/lib/utils'
import { FileCode2, FileJson, FileText } from 'lucide-react'

// Simple icon mapping based on file type
const getIcon = (type: string) => {
  switch (type.toLowerCase()) {
    case 'python':
    case 'javascript':
    case 'typescript':
    case 'c':
    case 'cpp':
      return <FileCode2 className="w-5 h-5 opacity-80" />
    case 'json':
      return <FileJson className="w-5 h-5 opacity-80" />
    default:
      return <FileText className="w-5 h-5 opacity-80" />
  }
}

function FileNodeComponent({ data }: { data: GraphNode }) {
  const complexityClass = getComplexityBgColor(data.complexity)
  
  // Calculate relative size based on LOC for visual hierarchy (min 40px, max 80px width base)
  const scale = Math.min(Math.max(data.loc / 50, 1), 3.0)

  return (
    <div 
      className={`relative flex items-center justify-center p-4 rounded-xl border-2 shadow-lg backdrop-blur-md transition-all hover:scale-105 min-w-[120px] ${complexityClass}`}
      style={{ transform: `scale(${1 + (scale - 1) * 0.15})` }}
      title={`${data.filepath}\nLOC: ${data.loc}\nComplexity: ${data.complexity}`}
    >
      <Handle type="target" position={Position.Top} className="!bg-accent !w-3 !h-3 border-none" />
      
      <div className="flex flex-col items-center gap-2">
        {getIcon(data.type)}
        <div className="text-xs font-semibold truncate max-w-[120px] text-center mt-1">
          {data.label}
        </div>
      </div>

      {/* Complexity Indicator Dot */}
      <div 
        className="absolute -top-1 -right-1 w-3 h-3 rounded-full border-2 border-surface animate-pulse"
        style={{
          backgroundColor: data.complexity > 20 ? '#EF4444' : data.complexity > 10 ? '#F59E0B' : '#10B981'
        }}
      />
      
      <Handle type="source" position={Position.Bottom} className="!bg-accent !w-2 !h-2 border-none" />
    </div>
  )
}

export const FileNode = memo(FileNodeComponent)
