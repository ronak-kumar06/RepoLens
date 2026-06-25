import networkx as nx
from pathlib import Path
from typing import List, Tuple, Dict
from schemas.repository import FileInfo, FileMetrics, GraphNode, GraphEdge, GraphData
from services.dependency_extractor import extract_dependencies, resolve_relative_import

EXT_TO_TYPE = {
    '.py': 'python',
    '.js': 'javascript', '.jsx': 'javascript',
    '.ts': 'typescript', '.tsx': 'typescript',
    '.c': 'c', '.h': 'c',
    '.cpp': 'cpp', '.cc': 'cpp', '.cxx': 'cpp', '.hpp': 'cpp', '.hxx': 'cpp'
}

def build_graph(
    file_infos: List[FileInfo],
    file_metrics: Dict[str, FileMetrics],
    health_score: int
) -> GraphData:
    all_filepaths = [fi.filepath for fi in file_infos]
    filepath_to_info = {fi.filepath: fi for fi in file_infos}
    filepath_to_metrics = file_metrics  # dict keyed by filepath

    G = nx.DiGraph()
    
    # Add all nodes
    for fi in file_infos:
        G.add_node(fi.filepath)

    edges: List[GraphEdge] = []

    for fi in file_infos:
        raw_deps = extract_dependencies(fi.filepath)
        for dep in raw_deps:
            resolved = resolve_relative_import(fi.filepath, dep, all_filepaths)
            if resolved and resolved != fi.filepath and resolved in filepath_to_info:
                if not G.has_edge(fi.filepath, resolved):
                    G.add_edge(fi.filepath, resolved)
                    edges.append(GraphEdge(
                        source=fi.filepath,
                        target=resolved,
                        relationship="dependency"
                    ))

    # Detect circular dependencies using simple cycle detection
    try:
        circular_deps = list(nx.simple_cycles(G))
        # Limit to first 20 cycles to avoid overwhelming output
        circular_deps = circular_deps[:20]
    except Exception:
        circular_deps = []

    # Detect orphan files (no incoming or outgoing edges)
    orphan_files = [
        fi.filepath for fi in file_infos
        if G.in_degree(fi.filepath) == 0 and G.out_degree(fi.filepath) == 0
    ]

    # Build nodes list
    nodes: List[GraphNode] = []
    for fi in file_infos:
        metrics = filepath_to_metrics.get(fi.filepath)
        nodes.append(GraphNode(
            id=fi.filepath,
            label=fi.filename,
            filepath=fi.filepath,
            type=EXT_TO_TYPE.get(fi.extension.lower(), 'other'),
            loc=fi.lines_of_code,
            complexity=metrics.cyclomatic_complexity if metrics else 0.0,
            num_functions=metrics.num_functions if metrics else 0,
            num_classes=metrics.num_classes if metrics else 0,
            num_imports=metrics.num_imports if metrics else 0,
            size_bytes=fi.size_bytes
        ))

    return GraphData(
        nodes=nodes,
        edges=edges,
        circular_dependencies=circular_deps,
        orphan_files=orphan_files,
        health_score=health_score
    )
