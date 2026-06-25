from typing import List
from schemas.repository import FileMetrics, GraphEdge

def calculate_health_score(
    file_metrics: List[FileMetrics],
    circular_dependencies: List[List[str]],
    orphan_files: List[str],
    edges: List[GraphEdge]
) -> int:
    """
    Calculate a repository health score from 0-100.
    
    Scoring breakdown:
    - Complexity score: 35 points
    - Circular dependency penalty: 25 points
    - Large file penalty: 25 points
    - Coupling score: 15 points
    """
    if not file_metrics:
        return 100

    # --- Complexity Score (35 pts) ---
    avg_complexity = sum(m.cyclomatic_complexity for m in file_metrics) / len(file_metrics)
    high_complexity_files = sum(1 for m in file_metrics if m.cyclomatic_complexity > 20)
    complexity_ratio = high_complexity_files / len(file_metrics)
    
    if avg_complexity < 5:
        complexity_score = 35
    elif avg_complexity < 10:
        complexity_score = 30
    elif avg_complexity < 20:
        complexity_score = 20
    elif avg_complexity < 40:
        complexity_score = 10
    else:
        complexity_score = 0
    
    # Deduct extra for ratio of high-complexity files
    complexity_score = max(0, complexity_score - int(complexity_ratio * 10))

    # --- Circular Dependency Penalty (25 pts) ---
    if not circular_dependencies:
        circular_score = 25
    elif len(circular_dependencies) <= 2:
        circular_score = 15
    elif len(circular_dependencies) <= 5:
        circular_score = 8
    else:
        circular_score = 0

    # --- Large File Penalty (25 pts) ---
    large_files = sum(1 for m in file_metrics if m.lines_of_code > 500)
    very_large_files = sum(1 for m in file_metrics if m.lines_of_code > 1000)
    large_file_ratio = large_files / len(file_metrics)
    
    if large_file_ratio < 0.05:
        large_file_score = 25
    elif large_file_ratio < 0.15:
        large_file_score = 18
    elif large_file_ratio < 0.30:
        large_file_score = 10
    else:
        large_file_score = 3
    
    large_file_score = max(0, large_file_score - very_large_files * 2)

    # --- Coupling Score (15 pts) ---
    if not edges or not file_metrics:
        coupling_score = 15
    else:
        avg_connections = len(edges) / len(file_metrics)
        if avg_connections < 2:
            coupling_score = 15
        elif avg_connections < 5:
            coupling_score = 10
        elif avg_connections < 10:
            coupling_score = 5
        else:
            coupling_score = 2

    total = complexity_score + circular_score + large_file_score + coupling_score
    return min(100, max(0, total))
