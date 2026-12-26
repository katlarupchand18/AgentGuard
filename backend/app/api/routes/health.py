import logging

from fastapi import APIRouter

router = APIRouter()

logger = logging.getLogger("agentguard.api.health")


@router.get("/health")
def health_check():
    logger.info("health_check_requested")

    return {
        "status": "healthy",
        "service": "AgentGuard",
        "message": "Backend is running successfully",
    }
