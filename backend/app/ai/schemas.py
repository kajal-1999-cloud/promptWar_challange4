from enum import Enum
from pydantic import BaseModel, Field, field_validator


class IncidentPriorityEnum(str, Enum):
    """Enumeration of operational priority levels."""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class IncidentCategoryEnum(str, Enum):
    """Enumeration of stadium operational incident types."""
    MEDICAL = "MEDICAL"
    SECURITY = "SECURITY"
    FIRE = "FIRE"
    CROWD_DENSITY = "CROWD_DENSITY"
    INFRASTRUCTURE = "INFRASTRUCTURE"
    VIP_SAFETY = "VIP_SAFETY"
    OTHER = "OTHER"


class GeminiIncidentAnalysisSchema(BaseModel):
    """
    Pydantic Schema enforcing single-pass structured output from Gemini.
    """
    language_detected: str = Field(
        ...,
        description="Language code or name of the source incident text (e.g., 'es', 'Spanish', 'en')",
    )
    incident_type: IncidentCategoryEnum = Field(
        ...,
        description="Primary operational classification (MEDICAL, SECURITY, FIRE, CROWD_DENSITY, INFRASTRUCTURE, VIP_SAFETY, OTHER)",
    )
    severity_score: int = Field(
        ...,
        description="Numeric severity rating strictly from 1 to 10",
    )
    priority: IncidentPriorityEnum = Field(
        ...,
        description="Dispatch operational priority level (Low, Medium, High, Critical)",
    )
    recommended_team: str = Field(
        ...,
        description="Specific stadium emergency responder unit recommended for immediate dispatch",
    )
    recommended_action: str = Field(
        ...,
        description="Concise, actionable first-response protocol for dispatchers",
    )
    translated_text: str = Field(
        ...,
        description="Direct, fluent English translation of original_text",
    )
    operational_summary: str = Field(
        ...,
        description="2 to 3 sentence factual executive summary formatted for stadium operators",
    )

    @field_validator("severity_score", mode="before")
    @classmethod
    def validate_severity(cls, v: any) -> int:
        try:
            val = int(v)
            return max(1, min(10, val))
        except Exception:
            return 5
