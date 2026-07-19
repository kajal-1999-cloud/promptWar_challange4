from abc import ABC, abstractmethod
from typing import Generic, List, Optional, Type, TypeVar, Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class IBaseRepository(ABC, Generic[ModelType]):
    """Abstract Interface for Generic Data Repositories."""

    @abstractmethod
    async def get_by_id(self, id: Any) -> Optional[ModelType]:
        pass

    @abstractmethod
    async def get_multi(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        pass

    @abstractmethod
    async def create(self, obj: ModelType) -> ModelType:
        pass

    @abstractmethod
    async def update(self, db_obj: ModelType, obj_data: dict) -> ModelType:
        pass

    @abstractmethod
    async def delete(self, id: Any) -> bool:
        pass


class BaseRepository(IBaseRepository[ModelType]):
    """Generic SQLAlchemy Async Repository implementation."""

    def __init__(self, model: Type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session

    async def get_by_id(self, id: Any) -> Optional[ModelType]:
        result = await self.session.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalars().first()

    async def get_multi(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        result = await self.session.execute(
            select(self.model).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, obj: ModelType) -> ModelType:
        self.session.add(obj)
        await self.session.flush()
        await self.session.refresh(obj)
        return obj

    async def update(self, db_obj: ModelType, obj_data: dict) -> ModelType:
        for field, value in obj_data.items():
            if hasattr(db_obj, field) and value is not None:
                setattr(db_obj, field, value)
        await self.session.flush()
        await self.session.refresh(db_obj)
        return db_obj

    async def delete(self, id: Any) -> bool:
        db_obj = await self.get_by_id(id)
        if db_obj:
            await self.session.delete(db_obj)
            await self.session.flush()
            return True
        return False
