"""
Health check endpoint for monitoring service status.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
async def health_check():
    """
    Health check endpoint to verify the service is running.
    
    Returns:
        dict: Status information
        
    Example response:
        {
            "status": "ok"
        }
    """
    return {"status": "ok"}
