from typing import Generic, TypeVar, Type
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """
    Generic async CRUD repository.
    All concrete repositories inherit from this.
    Business logic never lives here — only database operations.
    """

    def __init__(self, model: Type[ModelType], session: AsyncSession) -> None:
        self.model = model
        self.session = session

    async def get_by_id(self, record_id: UUID) -> ModelType | None:
        result = await self.session.get(self.model, record_id)
        return result

    async def list(self, limit: int = 100, offset: int = 0) -> list[ModelType]:
        result = await self.session.execute(
            select(self.model).limit(limit).offset(offset)
        )
        return list(result.scalars().all())

    async def create(self, instance: ModelType) -> ModelType:
        self.session.add(instance)
        await self.session.flush()  # Flush to get DB-generated fields (e.g. created_at)
        await self.session.refresh(instance)
        return instance

    async def delete(self, record_id: UUID) -> bool:
        instance = await self.get_by_id(record_id)
        if not instance:
            return False
        await self.session.delete(instance)
        await self.session.flush()
        return True
