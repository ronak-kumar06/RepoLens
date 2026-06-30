from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from pathlib import Path
from typing import Optional
from database.connection import get_db
from schemas.repository import AnalyzeRequest, GraphData, RepoMetrics
from services.scanner import scan_repository
from services.metrics_engine import calculate_file_metrics, calculate_repo_metrics
from services.graph_builder import build_graph
from services.health_score import calculate_health_score
from services.repo_resolver import resolve_repo_path

router = APIRouter()

@router.post("/analyze", response_model=GraphData)
async def analyze_repository(request: AnalyzeRequest, db: Session = Depends(get_db)):
    raw_path = request.path.strip()
    
    # Resolve: GitHub URL → cloned local path, or validate local path
    try:
        repo_path = resolve_repo_path(raw_path)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        # 1. Scan files
        file_infos = scan_repository(repo_path)
        
        if not file_infos:
            raise HTTPException(
                status_code=422,
                detail="No supported source files found in the repository. Supported: .py, .js, .ts, .tsx, .jsx, .c, .cpp, .h"
            )

        # 2. Calculate metrics per file
        all_file_metrics = [calculate_file_metrics(fi) for fi in file_infos]
        metrics_dict = {m.filepath: m for m in all_file_metrics}

        # 3. Build graph (nodes + edges + circular deps + orphans)
        from services.dependency_extractor import extract_dependencies, resolve_relative_import
        from schemas.repository import GraphEdge
        import networkx as nx
        
        all_filepaths = [fi.filepath for fi in file_infos]
        edges_temp = []
        G_temp = nx.DiGraph()
        for fi in file_infos:
            G_temp.add_node(fi.filepath)
        for fi in file_infos:
            raw_deps = extract_dependencies(fi.filepath)
            for dep in raw_deps:
                resolved = resolve_relative_import(fi.filepath, dep, all_filepaths)
                if resolved and resolved != fi.filepath and resolved in set(all_filepaths):
                    if not G_temp.has_edge(fi.filepath, resolved):
                        edges_temp.append(GraphEdge(source=fi.filepath, target=resolved, relationship="dependency"))
        
        try:
            circular_deps_temp = list(nx.simple_cycles(G_temp))[:20]
        except Exception:
            circular_deps_temp = []
        
        orphans_temp = [
            fi.filepath for fi in file_infos
            if G_temp.in_degree(fi.filepath) == 0 and G_temp.out_degree(fi.filepath) == 0
        ]

        # 4. Calculate health score
        score = calculate_health_score(all_file_metrics, circular_deps_temp, orphans_temp, edges_temp)

        # 5. Build final graph
        graph_data = build_graph(file_infos, metrics_dict, score)
        
        return graph_data

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/metrics", response_model=RepoMetrics)
async def get_metrics(path: str = Query(..., description="Absolute path or GitHub URL to the repository")):
    raw_path = path.strip()
    
    try:
        repo_path = resolve_repo_path(raw_path)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        file_infos = scan_repository(repo_path)
        
        if not file_infos:
            raise HTTPException(status_code=422, detail="No supported source files found.")

        all_file_metrics = [calculate_file_metrics(fi) for fi in file_infos]
        
        from services.dependency_extractor import extract_dependencies, resolve_relative_import
        from schemas.repository import GraphEdge
        all_filepaths = [fi.filepath for fi in file_infos]
        edges = []
        for fi in file_infos:
            raw_deps = extract_dependencies(fi.filepath)
            for dep in raw_deps:
                resolved = resolve_relative_import(fi.filepath, dep, all_filepaths)
                if resolved and resolved != fi.filepath and resolved in set(all_filepaths):
                    edges.append(GraphEdge(source=fi.filepath, target=resolved))
        
        metrics = calculate_repo_metrics(file_infos, all_file_metrics, edges)
        return metrics

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Metrics calculation failed: {str(e)}")
