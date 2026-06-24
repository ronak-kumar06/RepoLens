from pydantic import BaseModel, Field
from typing import Optional, List


class AnalyzeRequest(BaseModel):
    path: str = Field(..., description="Absolute path to the repository")


class FileInfo(BaseModel):
    filename: str
    filepath: str
    extension: str
    lines_of_code: int
    size_bytes: int
    modified_date: str


class FileMetrics(BaseModel):
    filepath: str
    filename: str
    lines_of_code: int
    num_functions: int
    num_classes: int
    num_imports: int
    cyclomatic_complexity: float


class GraphNode(BaseModel):
    id: str
    label: str
    filepath: str
    type: str  # python, javascript, typescript, c, cpp, other
    loc: int
    complexity: float
    num_functions: int
    num_classes: int
    num_imports: int
    size_bytes: int


class GraphEdge(BaseModel):
    source: str
    target: str
    relationship: str = "dependency"


class GraphData(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
    circular_dependencies: List[List[str]]
    orphan_files: List[str]
    health_score: int


class RepoMetrics(BaseModel):
    total_files: int
    total_loc: int
    total_dependencies: int
    largest_file: str
    largest_file_loc: int
    most_connected_file: str
    most_connected_count: int
    avg_complexity: float
    max_complexity: float
    hotspots: List[FileMetrics]
    language_breakdown: dict
    total_functions: int
    total_classes: int
