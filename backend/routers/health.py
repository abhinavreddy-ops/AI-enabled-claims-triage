"""
Health check router.
"""

from datetime import datetime, timezone
from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check():
    """Simple health check endpoint."""
    return {
        "status": "healthy",
        "service": "claims-api",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
