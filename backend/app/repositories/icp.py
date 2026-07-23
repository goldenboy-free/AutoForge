from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.icp import ICP
from app.repositories.base import BaseRepository


class ICPRepository(BaseRepository[ICP]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(ICP, session)

    async def get_by_project(self, project_id: UUID) -> ICP | None:
        result = await self.session.execute(
            select(ICP).where(ICP.project_id == project_id)
        )
        return result.scalar_one_or_none()
