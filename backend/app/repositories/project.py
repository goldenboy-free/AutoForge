from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.project import Project
from app.repositories.base import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Project, session)

    async def list_by_workspace(self, workspace_id: UUID) -> list[Project]:
        result = await self.session.execute(
            select(Project).where(Project.workspace_id == workspace_id)
        )
        return list(result.scalars().all())
