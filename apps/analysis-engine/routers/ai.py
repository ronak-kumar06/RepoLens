from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pathlib import Path
from database.connection import get_db
from schemas.ai import ExplainFileRequest, ExplainFileResponse, ExplainRepoRequest, RepoInsightsResponse
from services.ai_service import explain_file, explain_repository
from services.scanner import scan_repository
from services.metrics_engine import calculate_file_metrics, calculate_repo_metrics
from services.graph_builder import build_graph
from services.health_score import calculate_health_score
from services.dependency_extractor import extract_dependencies, resolve_relative_import
from schemas.repository import GraphEdge
import networkx as nx

router = APIRouter()

@router.post("/explain-file", response_model=ExplainFileResponse)
async def explain_file_endpoint(request: ExplainFileRequest, db: Session = Depends(get_db)):
    result = explain_file(request.filepath, db)
    return ExplainFileResponse(
        summary=result.get("summary", ""),
        cached=result.get("cached", False),
        error=result.get("error"),
        ai_available=result.get("ai_available", True)
    )

@router.post("/explain-repository", response_model=RepoInsightsResponse)
async def explain_repository_endpoint(request: ExplainRepoRequest, db: Session = Depends(get_db)):
    raw_path = request.path.strip()
    from services.repo_resolver import resolve_repo_path
    
    try:
        repo_path = resolve_repo_path(raw_path)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        file_infos = scan_repository(repo_path)
        all_file_metrics = [calculate_file_metrics(fi) for fi in file_infos]
        metrics_dict = {m.filepath: m for m in all_file_metrics}
        
        all_filepaths = [fi.filepath for fi in file_infos]
        edges = []
        G = nx.DiGraph()
        for fi in file_infos:
            G.add_node(fi.filepath)
        for fi in file_infos:
            raw_deps = extract_dependencies(fi.filepath)
            for dep in raw_deps:
                resolved = resolve_relative_import(fi.filepath, dep, all_filepaths)
                if resolved and resolved != fi.filepath and resolved in set(all_filepaths):
                    if not G.has_edge(fi.filepath, resolved):
                        edges.append(GraphEdge(source=fi.filepath, target=resolved))
        
        try:
            circular_deps = list(nx.simple_cycles(G))[:20]
        except Exception:
            circular_deps = []
        orphans = [fi.filepath for fi in file_infos if G.in_degree(fi.filepath) == 0 and G.out_degree(fi.filepath) == 0]
        score = calculate_health_score(all_file_metrics, circular_deps, orphans, edges)
        graph_data = build_graph(file_infos, metrics_dict, score)
        metrics = calculate_repo_metrics(file_infos, all_file_metrics, edges)

        graph_dict = {
            "nodes": [n.model_dump() for n in graph_data.nodes],
            "edges": [e.model_dump() for e in graph_data.edges],
            "circular_dependencies": graph_data.circular_dependencies,
        }
        metrics_dict_out = metrics.model_dump()

        result = explain_repository(repo_path, graph_dict, metrics_dict_out, db)
        return RepoInsightsResponse(
            architecture_summary=result.get("architecture_summary", ""),
            key_modules=result.get("key_modules", []),
            insights=result.get("insights", []),
            risks=result.get("risks", []),
            suggestions=result.get("suggestions", []),
            cached=result.get("cached", False),
            error=result.get("error"),
            ai_available=result.get("ai_available", True)
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Repository analysis failed: {str(e)}")
