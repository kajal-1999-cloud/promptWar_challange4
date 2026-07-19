import enum
from typing import Optional
from sqlalchemy import Enum as SQLEnum, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.domain.base import Base, UUIDMixin, TimestampMixin


class IncidentStatus(str, enum.Enum):
    """Enumeration of valid operational statuses for stadium incidents."""
    Open = "Open"
    Assigned = "Assigned"
    Resolved = "Resolved"


class Incident(Base, UUIDMixin, TimestampMixin):
    """
    SQLAlchemy Model representing a Stadium Operational Incident.
    
    Fields:
    - id: UUID Primary Key
    - original_text: Raw incoming alert or dispatch text (Required)
    - language_detected: ISO language code detected (e.g. 'en', 'es', 'fr')
    - incident_type: Categorization (e.g. 'CROWD_DENSITY', 'MEDICAL', 'SECURITY', 'FIRE')
    - priority: Severity classification label (e.g. 'Low', 'Medium', 'High', 'Critical')
    - severity_score: Numeric severity rating (1 to 10)
    - recommended_team: AI recommended emergency responder unit
    - assigned_team: Human dispatched unit
    - recommended_action: Immediate recommended operational protocol
    - translated_text: English translation if original text was non-English
    - operational_summary: Executive summary of situation
    - status: Operational lifecycle state (Open, Assigned, Resolved)
    - created_at: Timestamp of incident logging
    - updated_at: Timestamp of last status or field modification
    """
    __tablename__ = "incidents"

    original_text: Mapped[str] = mapped_column(Text, nullable=False)
    language_detected: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    incident_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    priority: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    severity_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    recommended_team: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    assigned_team: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    recommended_action: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    translated_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    operational_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    status: Mapped[IncidentStatus] = mapped_column(
        SQLEnum(IncidentStatus, name="incident_status", native_enum=True),
        nullable=False,
        default=IncidentStatus.Open,
        index=True,
    )
