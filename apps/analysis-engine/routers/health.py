from fastapi import APIRouter
import os

router = APIRouter()


def is_ai_available() -> bool:
    """Check if the Gemini API key is configured."""
    key = os.getenv("GEMINI_API_KEY", "")
    return bool(key and key.strip() and key != "your_gemini_api_key_here")


@router.get("/health")
async def health_check():
    """Health check endpoint returning system status."""
    return {
        "status": "healthy",
        "ai_available": is_ai_available(),
        "version": "1.0.0"
    }
