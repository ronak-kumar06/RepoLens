import { useMemo, useState } from 'react'
import { useRepoStore } from '@/store/repoStore'
import { getComplexityBgColor, formatBytes } from '@/lib/utils'
import { ArrowUpDown, Search, FileCode2 } from 'lucide-react'
import { GraphNode } from '@/types'

type SortField = 'label' | 'loc' | 'complexity' | 'num_functions' | 'size_bytes'
type SortOrder = 'asc' | 'desc'

export function HeatmapView() {
  const { graphData, selectFile } = useRepoStore()
  const [searchTerm, setSearchTerm] = useState('')
  const [sortField, setSortField] = useState<SortField>('complexity')
  const [sortOrder, setSortOrder] = useState<SortOrder>('desc')

  const handleSort = (field: SortField) => {
    if (sortField === field) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')
    } else {
      setSortField(field)
      setSortOrder('desc')
    }
  }

  const filteredAndSortedNodes = useMemo(() => {
    if (!graphData) return []
    let nodes = [...graphData.nodes]

    if (searchTerm) {
      const term = searchTerm.toLowerCase()
      nodes = nodes.filter(n => 
        n.label.toLowerCase().includes(term) || 
        n.filepath.toLowerCase().includes(term)
      )
    }

    nodes.sort((a, b) => {
      let valA = a[sortField]
      let valB = b[sortField]
      
      if (typeof valA === 'string' && typeof valB === 'string') {
        return sortOrder === 'asc' 
          ? valA.localeCompare(valB)
          : valB.localeCompare(valA)
      } else {
        return sortOrder === 'asc'
          ? (valA as number) - (valB as number)
          : (valB as number) - (valA as number)
      }
    })

    return nodes
  }, [graphData, searchTerm, sortField, sortOrder])

  if (!graphData) return null

  const SortHeader = ({ field, label }: { field: SortField, label: string }) => (
    <th 
      className="px-6 py-3 text-left text-xs font-semibold text-muted uppercase tracking-wider cursor-pointer hover:bg-surface-2 transition-colors"
      onClick={() => handleSort(field)}
    >
      <div className="flex items-center space-x-1">
        <span>{label}</span>
        <ArrowUpDown className={`w-3 h-3 ${sortField === field ? 'text-accent' : 'text-transparent group-hover:text-muted/50'}`} />
      </div>
    </th>
  )

  return (
    <div className="w-full h-full flex flex-col bg-background p-6 lg:p-10 animate-fade-in">
      <div className="max-w-6xl w-full mx-auto flex flex-col h-full">
        
        {/* Header & Search */}
        <div className="flex items-center justify-between mb-6 shrink-0">
          <div>
            <h2 className="text-2xl font-bold tracking-tight">Complexity Heatmap</h2>
            <p className="text-muted">Identify structural hotspots and tech debt candidates.</p>
          </div>
          
          <div className="relative w-72">
            <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-muted" />
            <input 
              type="text" 
              placeholder="Filter files..."
              value={searchTerm}
              onChange={e => setSearchTerm(e.target.value)}
              className="w-full h-10 pl-9 pr-4 bg-surface border border-border rounded-lg text-sm focus:outline-none focus:border-accent transition-colors"
            />
          </div>
        </div>

        {/* Table */}
        <div className="flex-1 bg-surface border border-border rounded-xl overflow-hidden shadow-lg flex flex-col">
          <div className="overflow-x-auto flex-1">
            <table className="w-full text-sm text-left">
              <thead className="bg-surface-2/50 border-b border-border sticky top-0 z-10 backdrop-blur-md group">
                <tr>
                  <SortHeader field="label" label="File" />
                  <SortHeader field="complexity" label="Complexity" />
                  <SortHeader field="loc" label="LOC" />
                  <SortHeader field="num_functions" label="Functions" />
                  <SortHeader field="size_bytes" label="Size" />
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {filteredAndSortedNodes.map(node => (
                  <tr 
                    key={node.id} 
                    className="hover:bg-surface-2/30 transition-colors cursor-pointer"
                    onClick={() => selectFile(node)}
                  >
                    <td className="px-6 py-4 font-medium flex items-center space-x-3">
                      <FileCode2 className="w-4 h-4 text-muted" />
                      <div>
                        <div className="text-foreground">{node.label}</div>
                        <div className="text-xs text-muted font-mono">{node.filepath}</div>
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      <div className={`inline-flex px-2.5 py-1 rounded-full text-xs font-semibold border ${getComplexityBgColor(node.complexity)}`}>
                        {node.complexity}
                      </div>
                    </td>
                    <td className="px-6 py-4 font-mono text-muted">{node.loc}</td>
                    <td className="px-6 py-4 font-mono text-muted">{node.num_functions + node.num_classes}</td>
                    <td className="px-6 py-4 font-mono text-muted">{formatBytes(node.size_bytes)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            
            {filteredAndSortedNodes.length === 0 && (
              <div className="w-full h-32 flex items-center justify-center text-muted">
                No files found matching your criteria.
              </div>
            )}
          </div>
        </div>

      </div>
    </div>
  )
}
