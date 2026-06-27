import * as d3 from 'd3'
import { Node, Edge } from '@xyflow/react'
import { GraphData } from '@/types'

export async function calculateForceLayout(
  graphData: GraphData,
  width: number = 1000,
  height: number = 800
): Promise<{ nodes: Node[], edges: Edge[] }> {
  // Convert our backend GraphNodes to React Flow Nodes
  const nodes: Node[] = graphData.nodes.map((n) => ({
    id: n.id,
    type: 'fileNode',
    position: { x: Math.random() * width, y: Math.random() * height }, // initial random position
    data: n,
  }))

  // Convert our backend GraphEdges to React Flow Edges
  const edges: Edge[] = graphData.edges.map((e, i) => ({
    id: `e-${e.source}-${e.target}-${i}`,
    source: e.source,
    target: e.target,
    animated: true,
    style: { stroke: '#3B82F6', strokeWidth: 1.5, opacity: 0.6 },
  }))

  // Create a copy for D3 since D3 mutates the nodes array
  const simulationNodes = nodes.map(n => ({ ...n, x: n.position.x, y: n.position.y }))
  const simulationLinks = edges.map(e => ({ source: e.source, target: e.target }))

  // Run D3 force simulation
  const simulation = d3.forceSimulation(simulationNodes as any)
    .force('link', d3.forceLink(simulationLinks).id((d: any) => d.id).distance(100))
    .force('charge', d3.forceManyBody().strength(-300))
    .force('center', d3.forceCenter(width / 2, height / 2))
    .force('collide', d3.forceCollide().radius(40))
    .stop()

  // Run the simulation synchronously for a fixed number of ticks
  // to pre-calculate the layout before rendering
  const ticks = Math.max(300, simulationNodes.length * 2)
  for (let i = 0; i < ticks; ++i) {
    simulation.tick()
  }

  // Map the calculated positions back to the React Flow nodes
  const layoutedNodes = nodes.map((node, i) => {
    const simNode = simulationNodes[i]
    return {
      ...node,
      position: { x: simNode.x, y: simNode.y }
    }
  })

  return { nodes: layoutedNodes, edges }
}
