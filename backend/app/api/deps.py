from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.ai.service import GeminiAIService
from app.db.session import get_db
from app.repositories.incident import IIncidentRepository, IncidentRepository
from app.services.incident import IIncidentService, IncidentService


def get_ai_service() -> GeminiAIService:
    """Dependency provider for Gemini AI Service."""
    return GeminiAIService()


def get_incident_repository(
    db: AsyncSession = Depends(get_db),
) -> IIncidentRepository:
    """Dependency provider for Incident Repository interface."""
    return IncidentRepository(session=db)


def get_incident_service(
    repo: IIncidentRepository = Depends(get_incident_repository),
    ai_service: GeminiAIService = Depends(get_ai_service),
) -> IIncidentService:
    """Dependency provider for Incident Service interface."""
    return IncidentService(incident_repository=repo, ai_service=ai_service)
