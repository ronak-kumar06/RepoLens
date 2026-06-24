from pydantic import BaseModel, Field
from typing import List, Optional


class ExplainFileRequest(BaseModel):
    filepath: str = Field(..., description="Absolute path to the file to explain")


class ExplainFileResponse(BaseModel):
    summary: str
    cached: bool = False
    error: Optional[str] = None
    ai_available: bool = True


class ExplainRepoRequest(BaseModel):
    path: str = Field(..., description="Absolute path to the repository")


class RepoInsightsResponse(BaseModel):
    architecture_summary: str
    key_modules: List[str]
    insights: List[str]
    risks: List[str]
    suggestions: List[str]
    cached: bool = False
    error: Optional[str] = None
    ai_available: bool = True
