import logging

from app.ai.async_checkpointer_manager import async_checkpointer_manager
from fastapi import APIRouter, HTTPException

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/live")
async def health_live():
    """
    Checks whether the application process is running.
    """
    return {"status": "ok"}


@router.get("/ready")
async def health_ready():
    """
    Checks whether the application is ready to handle requests.

    Verifies PostgreSQL connectivity using the shared async checkpointer.
    """
    try:
        checkpointer = await async_checkpointer_manager.get()
        await checkpointer.conn.execute("SELECT 1")

        return {"status": "ok"}

    except Exception:
        logger.exception("Application readiness check failed")
        raise HTTPException(
            status_code=503,
            detail="Application is not ready",
        )  from None
