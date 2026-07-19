import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
from app.domain.models import IncidentStatus


class VolunteerReportRequest(BaseModel):
    """
    Request payload submitted by field volunteers to report an incident.
    """
    original_text: str = Field(
        ...,
        min_length=1,
        description="Raw alert text submitted by volunteer or field responder",
        examples=["Se ha iniciado una pelea entre hinchas en la Puerta 4 del sector Norte."],
    )
    context: Optional[str] = Field(
        None,
        description="Optional stadium section or gate location context",
        examples=["Gate 4, North Precinct, Lower Concourse"],
    )


class IncidentOrganizerPatch(BaseModel):
    """
    Request payload for stadium organizers to update operational status,
    assign responder teams, or update notes/summaries.
    """
    status: Optional[IncidentStatus] = Field(
        None,
        description="Updated lifecycle state (Open, Assigned, Resolved)",
    )
    assigned_team: Optional[str] = Field(
        None,
        max_length=100,
        description="Human dispatched unit or response team",
        examples=["Security Team Alpha"],
    )
    operational_summary: Optional[str] = Field(
        None,
        description="Organizer notes or updated executive summary",
    )
    recommended_action: Optional[str] = Field(
        None,
        description="Updated dispatcher action protocol",
    )


class IncidentBase(BaseModel):
    """Shared base properties for incident entity representations."""
    original_text: str = Field(..., description="Raw report text", min_length=1)
    language_detected: Optional[str] = Field(None, max_length=10)
    incident_type: Optional[str] = Field(None, max_length=100)
    priority: Optional[str] = Field(None, max_length=20)
    severity_score: Optional[int] = Field(None, ge=1, le=10)
    recommended_team: Optional[str] = Field(None, max_length=100)
    assigned_team: Optional[str] = Field(None, max_length=100)
    recommended_action: Optional[str] = Field(None)
    translated_text: Optional[str] = Field(None)
    operational_summary: Optional[str] = Field(None)


class IncidentCreate(IncidentBase):
    """Internal model for creating an incident entity."""
    status: Optional[IncidentStatus] = Field(default=IncidentStatus.Open)


class IncidentUpdate(BaseModel):
    """Internal model for updating incident fields."""
    original_text: Optional[str] = Field(None, min_length=1)
    language_detected: Optional[str] = Field(None, max_length=10)
    incident_type: Optional[str] = Field(None, max_length=100)
    priority: Optional[str] = Field(None, max_length=20)
    severity_score: Optional[int] = Field(None, ge=1, le=10)
    recommended_team: Optional[str] = Field(None, max_length=100)
    assigned_team: Optional[str] = Field(None, max_length=100)
    recommended_action: Optional[str] = Field(None)
    translated_text: Optional[str] = Field(None)
    operational_summary: Optional[str] = Field(None)
    status: Optional[IncidentStatus] = Field(None)


class IncidentResponse(IncidentBase):
    """Response schema returned to clients."""
    id: uuid.UUID
    status: IncidentStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
