from fastapi import APIRouter, Depends, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from app.core.config import settings
from app.db.session import get_db
from app.schemas.common import HealthResponse, ResponseEnvelope

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/health",
    response_model=ResponseEnvelope[HealthResponse],
    status_code=status.HTTP_200_OK,
    summary="Backend & Database Health Probe",
)
async def check_health(db: AsyncSession = Depends(get_db)):
    """
    Performs system health check by executing a lightweight ping on Supabase PostgreSQL.
    """
    db_connected = False
    try:
        result = await db.execute(text("SELECT 1"))
        if result.scalar() == 1:
            db_connected = True
    except Exception as exc:
        logger.error(f"Health check database ping failed: {str(exc)}")

    health_status = "healthy" if db_connected else "degraded"

    data = HealthResponse(
        status=health_status,
        service=settings.PROJECT_NAME,
        environment=settings.ENVIRONMENT,
        database_connected=db_connected,
    )

    return ResponseEnvelope(success=True, data=data)
