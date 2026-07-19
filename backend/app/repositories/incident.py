from abc import abstractmethod
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, asc, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.models import Incident, IncidentStatus
from app.repositories.base import IBaseRepository, BaseRepository


class IIncidentRepository(IBaseRepository[Incident]):
    """Interface for Incident specific repository queries."""

    @abstractmethod
    async def get_by_status(self, status: IncidentStatus, skip: int = 0, limit: int = 100) -> List[Incident]:
        pass

    @abstractmethod
    async def get_by_type(self, incident_type: str, skip: int = 0, limit: int = 100) -> List[Incident]:
        pass

    @abstractmethod
    async def get_filtered(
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
        """Queries incidents with multi-field filtering and dynamic sorting."""
        pass


class IncidentRepository(BaseRepository[Incident], IIncidentRepository):
    """SQLAlchemy implementation of Incident repository operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(model=Incident, session=session)

    async def get_by_status(self, status: IncidentStatus, skip: int = 0, limit: int = 100) -> List[Incident]:
        stmt = (
            select(Incident)
            .where(Incident.status == status)
            .order_by(Incident.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_type(self, incident_type: str, skip: int = 0, limit: int = 100) -> List[Incident]:
        stmt = (
            select(Incident)
            .where(Incident.incident_type == incident_type)
            .order_by(Incident.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_filtered(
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
        stmt = select(Incident)

        # Apply Filters
        if status:
            stmt = stmt.where(Incident.status == status)
        if priority:
            stmt = stmt.where(Incident.priority.ilike(f"%{priority}%"))
        if incident_type:
            stmt = stmt.where(Incident.incident_type.ilike(f"%{incident_type}%"))
        if assigned_team:
            stmt = stmt.where(Incident.assigned_team.ilike(f"%{assigned_team}%"))

        # Apply Sorting
        sort_column = getattr(Incident, sort_by, Incident.created_at) if sort_by else Incident.created_at
        if sort_order and sort_order.lower() == "asc":
            stmt = stmt.order_by(asc(sort_column))
        else:
            stmt = stmt.order_by(desc(sort_column))

        # Apply Pagination
        stmt = stmt.offset(skip).limit(limit)

        result = await self.session.execute(stmt)
        return list(result.scalars().all())
