from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
import logging

from app.api.deps import get_incident_service
from app.core.exceptions import EntityNotFoundException
from app.domain.models import IncidentStatus
from app.schemas.common import ResponseEnvelope
from app.schemas.incident import (
    IncidentOrganizerPatch,
    IncidentResponse,
    VolunteerReportRequest,
)
from app.services.incident import IIncidentService

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "",
    response_model=ResponseEnvelope[IncidentResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Submit Volunteer Field Incident Report",
    description=(
        "Receives a raw alert text from a field volunteer, executes single-pass "
        "Gemini AI reasoning for language detection, classification, severity scoring, "
        "priority assignment, and responder recommendations, and stores the incident in PostgreSQL."
    ),
)
async def create_incident(
    report: VolunteerReportRequest,
    service: IIncidentService = Depends(get_incident_service),
):
    """
    Submits a volunteer incident report, triggers Gemini AI intelligence triage, and persists in DB.
    """
    logger.info("Received volunteer report submission. Triggering Gemini AI triage...")
    created_incident = await service.create_from_volunteer_report(report)
    
    return ResponseEnvelope(
        success=True,
        data=IncidentResponse.model_validate(created_incident),
        meta={"message": "Incident reported and AI triaged successfully."},
    )


@router.get(
    "",
    response_model=ResponseEnvelope[List[IncidentResponse]],
    status_code=status.HTTP_200_OK,
    summary="Query Stadium Incidents Queue",
    description=(
        "Returns a paginated list of stadium incidents with multi-field filtering "
        "(status, priority, incident_type, assigned_team) and dynamic sorting."
    ),
)
async def list_incidents(
    status_param: Optional[IncidentStatus] = Query(None, alias="status", description="Filter by state (Open, Assigned, Resolved)"),
    priority: Optional[str] = Query(None, description="Filter by priority level (Low, Medium, High, Critical)"),
    incident_type: Optional[str] = Query(None, description="Filter by type (MEDICAL, SECURITY, FIRE, CROWD_DENSITY, etc.)"),
    assigned_team: Optional[str] = Query(None, description="Filter by assigned response team"),
    sort_by: Optional[str] = Query("created_at", description="Field to sort by (created_at, severity_score, priority)"),
    sort_order: Optional[str] = Query("desc", description="Sort direction ('desc' or 'asc')"),
    skip: int = Query(0, ge=0, description="Pagination offset"),
    limit: int = Query(50, ge=1, le=100, description="Pagination limit"),
    service: IIncidentService = Depends(get_incident_service),
):
    """
    Retrieves filtered, sorted, and paginated incident queue for command center operators.
    """
    incidents = await service.get_filtered_incidents(
        status=status_param,
        priority=priority,
        incident_type=incident_type,
        assigned_team=assigned_team,
        sort_by=sort_by,
        sort_order=sort_order,
        skip=skip,
        limit=limit,
    )

    data = [IncidentResponse.model_validate(inc) for inc in incidents]
    
    return ResponseEnvelope(
        success=True,
        data=data,
        meta={
            "count": len(data),
            "skip": skip,
            "limit": limit,
            "filters": {
                "status": status_param,
                "priority": priority,
                "incident_type": incident_type,
                "assigned_team": assigned_team,
            },
            "sort": {"by": sort_by, "order": sort_order},
        },
    )


@router.get(
    "/{id}",
    response_model=ResponseEnvelope[IncidentResponse],
    status_code=status.HTTP_200_OK,
    summary="Get Incident Details by ID",
)
async def get_incident_by_id(
    id: UUID,
    service: IIncidentService = Depends(get_incident_service),
):
    """
    Retrieves detailed incident record by UUID.
    """
    incident = await service.get_by_id(id)
    if not incident:
        raise EntityNotFoundException(entity_name="Incident", entity_id=id)

    return ResponseEnvelope(
        success=True,
        data=IncidentResponse.model_validate(incident),
    )


@router.patch(
    "/{id}",
    response_model=ResponseEnvelope[IncidentResponse],
    status_code=status.HTTP_200_OK,
    summary="Update Incident Status / Assign Response Team (Organizer Patch)",
    description=(
        "Allows stadium organizers to update operational status (Open -> Assigned -> Resolved), "
        "assign a human response team, or edit operational summaries and action protocols."
    ),
)
async def patch_incident(
    id: UUID,
    patch: IncidentOrganizerPatch,
    service: IIncidentService = Depends(get_incident_service),
):
    """
    Updates status, assigns response team, or updates notes for a specific incident.
    """
    logger.info(f"Organizer updating incident {id} with patch payload...")
    updated_incident = await service.patch_incident(incident_id=id, patch=patch)

    return ResponseEnvelope(
        success=True,
        data=IncidentResponse.model_validate(updated_incident),
        meta={"message": "Incident updated successfully."},
    )
