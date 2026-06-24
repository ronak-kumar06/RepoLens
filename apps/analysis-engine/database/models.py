from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from database.connection import Base


class AiSummary(Base):
    __tablename__ = "ai_summaries"

    id = Column(Integer, primary_key=True, index=True)
    filepath = Column(String(1024), index=True, nullable=False)
    file_hash = Column(String(64), nullable=False)  # SHA256 hex
    summary = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class RepoInsightCache(Base):
    __tablename__ = "repo_insight_cache"

    id = Column(Integer, primary_key=True, index=True)
    repo_path = Column(String(1024), index=True, nullable=False)
    repo_hash = Column(String(64), nullable=False)
    architecture_summary = Column(Text, nullable=False)
    key_modules = Column(Text, nullable=False)   # JSON string
    insights = Column(Text, nullable=False)      # JSON string
    risks = Column(Text, nullable=False)         # JSON string
    suggestions = Column(Text, nullable=False)   # JSON string
    created_at = Column(DateTime(timezone=True), server_default=func.now())
