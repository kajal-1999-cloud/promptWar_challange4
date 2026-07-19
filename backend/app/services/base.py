from abc import ABC, abstractmethod
from typing import Generic, List, Optional, TypeVar, Any
from app.repositories.base import IBaseRepository

T = TypeVar("T")


class IBaseService(ABC, Generic[T]):
    """Abstract interface contract for application services."""

    @abstractmethod
    async def get_by_id(self, id: Any) -> Optional[T]:
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        pass


class BaseService(IBaseService[T]):
    """Generic base service orchestrating access via repository interfaces."""

    def __init__(self, repository: IBaseRepository[T]):
        self.repository = repository

    async def get_by_id(self, id: Any) -> Optional[T]:
        return await self.repository.get_by_id(id)

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        return await self.repository.get_multi(skip=skip, limit=limit)
