from abc import abstractmethod
from typing import List, Optional
from uuid import UUID
from app.ai.service import GeminiAIService
from app.domain.models import Incident, IncidentStatus
from app.repositories.incident import IIncidentRepository
from app.schemas.incident import IncidentCreate, IncidentOrganizerPatch, IncidentUpdate, VolunteerReportRequest
from app.services.base import IBaseService, BaseService
from app.core.exceptions import EntityNotFoundException


class IIncidentService(IBaseService[Incident]):
    """Service interface specifying incident domain operations."""

    @abstractmethod
    async def create_from_volunteer_report(self, report: VolunteerReportRequest) -> Incident:
        pass

    @abstractmethod
    async def get_filtered_incidents(
        self,
        status: Optional[IncidentStatus] = None,
        priority: Optional[str] = None,
        incident_type: Optional[str] = None,
        assigned_team: Optional[str] = None,
        sort_by: Optional[str] = "created_at",
        sort_order: Optional[str] = "desc",
        skip: int = 0,
        limit: int = 50,
    ) -> List[Incident]:
        pass

    @abstractmethod
    async def patch_incident(self, incident_id: UUID, patch: IncidentOrganizerPatch) -> Incident:
        pass


class IncidentService(BaseService[Incident], IIncidentService):
    """
    Service implementation orchestrating Gemini AI reasoning and database operations.
    """

    def __init__(self, incident_repository: IIncidentRepository, ai_service: Optional[GeminiAIService] = None):
        super().__init__(repository=incident_repository)
        self.incident_repository = incident_repository
        self.ai_service = ai_service or GeminiAIService()

    async def create_from_volunteer_report(self, report: VolunteerReportRequest) -> Incident:
        """
        Receives volunteer report, executes single-pass Gemini AI reasoning,
        maps structured analysis fields, and saves to PostgreSQL.
        """
        # Call Gemini AI Service for single-pass reasoning
        ai_analysis = await self.ai_service.analyze_incident(
            raw_text=report.original_text,
            context=report.context,
        )

        # Map AI analysis output directly to Incident database model
        incident_obj = Incident(
            original_text=report.original_text,
            language_detected=ai_analysis.language_detected,
            incident_type=ai_analysis.incident_type.value,
            priority=ai_analysis.priority.value,
            severity_score=ai_analysis.severity_score,
            recommended_team=ai_analysis.recommended_team,
            assigned_team=None,  # Unassigned initially; organizer will assign team
            recommended_action=ai_analysis.recommended_action,
            translated_text=ai_analysis.translated_text,
            operational_summary=ai_analysis.operational_summary,
            status=IncidentStatus.Open,
        )

        # Persist in Supabase PostgreSQL
        return await self.incident_repository.create(incident_obj)

    async def get_filtered_incidents(
        self,
        status: Optional[IncidentStatus] = None,
        priority: Optional[str] = None,
        incident_type: Optional[str] = None,
        assigned_team: Optional[str] = None,
        sort_by: Optional[str] = "created_at",
        sort_order: Optional[str] = "desc",
        skip: int = 0,
        limit: int = 50,
    ) -> List[Incident]:
        """
        Queries incidents applying status, priority, incident_type, and assigned_team filters,
        along with dynamic sorting and pagination.
        """
        return await self.incident_repository.get_filtered(
            status=status,
            priority=priority,
            incident_type=incident_type,
            assigned_team=assigned_team,
            sort_by=sort_by,
            sort_order=sort_order,
            skip=skip,
            limit=limit,
        )

    async def patch_incident(self, incident_id: UUID, patch: IncidentOrganizerPatch) -> Incident:
        """
        Allows organizers to update status, assign response team, or edit notes/summaries.
        """
        db_incident = await self.incident_repository.get_by_id(incident_id)
        if not db_incident:
            raise EntityNotFoundException(entity_name="Incident", entity_id=incident_id)

        patch_data = patch.model_dump(exclude_unset=True)
        return await self.incident_repository.update(db_incident, patch_data)
