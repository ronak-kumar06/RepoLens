import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from database import models
from routers import health, repository, ai

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create all database tables on startup."""
    models.Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="RepoLens Analysis Engine",
    description="Repository Structure Analysis and Visualization API — transforms any codebase into a visual knowledge graph.",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, tags=["Health"])
app.include_router(repository.router, prefix="/repository", tags=["Repository"])
app.include_router(ai.router, prefix="/ai", tags=["AI"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
