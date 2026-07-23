from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.lead import Lead
from app.repositories.base import BaseRepository


class LeadRepository(BaseRepository[Lead]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Lead, session)

    async def list_by_project(self, project_id: UUID) -> list[Lead]:
        result = await self.session.execute(
            select(Lead).where(Lead.project_id == project_id)
        )
        return list(result.scalars().all())
