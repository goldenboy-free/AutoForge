import logging
from uuid import UUID
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.interfaces import LLMInterface
from app.models.enums import ICPSource
from app.models.icp import ICP, ICPHistory
from app.prompts import build_icp_generation_prompt
from app.repositories.icp import ICPRepository
from app.schemas.icp import (
    ICPCreate,
    ICPGeneratedProfile,
    ICPHistoryRead,
    ICPRead,
    ICPRequest,
    ICPSaveRequest,
)
from app.services.scraper import WebsiteScraperService

logger = logging.getLogger(__name__)


class ICPService:
    """
    Orchestrates the decoupled ICP workflow:
      - generate_draft: AI generates → stored in icp_history as GEMINI → returned to user
      - save_icp: User's (edited) profile → stored in icp_history as USER_EDIT → upserted to icps
      - get_icp: Fetch canonical saved ICP
      - get_draft: Fetch latest GEMINI draft from history
      - get_history: Full audit log for a project
      - delete_icp: Remove canonical ICP (history is preserved)
    """

    def __init__(
        self,
        llm: LLMInterface,
        scraper: WebsiteScraperService,
        session: AsyncSession,
    ) -> None:
        self.llm = llm
        self.scraper = scraper
        self.repo = ICPRepository(session)
        self.session = session

    # ──────────────────────────────────────────────
    # STEP 1: Generate draft (AI only, no DB save to icps)
    # ──────────────────────────────────────────────

    async def generate_draft(self, project_id: UUID, request: ICPRequest) -> ICPGeneratedProfile:
        """
        Call Gemini to generate an ICP draft.
        Records the AI output in icp_history with source=GEMINI.
        Does NOT touch the canonical icps table.
        """
        logger.info(f"Generating ICP draft for project {project_id}")

        website_context: str = ""
        if request.website_url:
            logger.info(f"Scraping website: {request.website_url}")
            raw_html = await self.scraper.download_website(str(request.website_url))
            website_context = self.scraper.clean_html(raw_html)

        prompt = build_icp_generation_prompt(
            business_description=request.business_description,
            website_context=website_context,
        )

        logger.info("Calling LLM to generate structured ICP profile")
        profile: ICPGeneratedProfile = self.llm.generate_structured_data(
            prompt=prompt, schema=ICPGeneratedProfile
        )

        # Record the AI output in history
        await self._record_history(
            project_id=project_id,
            source=ICPSource.GEMINI,
            icp_data=profile.model_dump(),
        )

        logger.info(f"ICP draft generated and recorded in history for project {project_id}")
        return profile

    # ──────────────────────────────────────────────
    # STEP 2: Save (user-approved, possibly edited)
    # ──────────────────────────────────────────────

    async def save_icp(self, project_id: UUID, request: ICPSaveRequest) -> ICPRead:
        """
        Persist the user's final (possibly edited) ICP.
        Records the save in icp_history with source=USER_EDIT.
        Upserts into the canonical icps table.
        """
        logger.info(f"Saving ICP for project {project_id}")

        # Record the user's version in history before saving
        await self._record_history(
            project_id=project_id,
            source=ICPSource.USER_EDIT,
            icp_data=request.model_dump(),
        )

        # Upsert: replace existing ICP if one exists
        existing = await self.repo.get_by_project(project_id)
        if existing:
            logger.info(f"Replacing existing ICP {existing.id} for project {project_id}")
            await self.repo.delete(existing.id)

        icp_create = ICPCreate(project_id=project_id, **request.model_dump())
        icp_instance = ICP(**icp_create.model_dump())
        created = await self.repo.create(icp_instance)
        await self.session.commit()

        logger.info(f"ICP {created.id} saved for project {project_id}")
        return ICPRead.model_validate(created)

    # ──────────────────────────────────────────────
    # Read operations
    # ──────────────────────────────────────────────

    async def get_icp(self, project_id: UUID) -> Optional[ICPRead]:
        """Fetch the active/canonical ICP for a project."""
        icp = await self.repo.get_by_project(project_id)
        return ICPRead.model_validate(icp) if icp else None

    async def get_draft(self, project_id: UUID) -> Optional[ICPGeneratedProfile]:
        """
        Fetch the most recent AI-generated draft from icp_history.
        Returns None if Gemini has never been called for this project.
        """
        result = await self.session.execute(
            select(ICPHistory)
            .where(
                ICPHistory.project_id == project_id,
                ICPHistory.source == ICPSource.GEMINI,
            )
            .order_by(ICPHistory.created_at.desc())
            .limit(1)
        )
        record = result.scalar_one_or_none()
        if not record:
            return None
        return ICPGeneratedProfile.model_validate(record.icp_data)

    async def get_history(self, project_id: UUID) -> list[ICPHistoryRead]:
        """
        Return the full audit log for a project — every AI generation and every user save.
        Ordered oldest-first so a reviewing model sees the evolution chronologically.
        """
        result = await self.session.execute(
            select(ICPHistory)
            .where(ICPHistory.project_id == project_id)
            .order_by(ICPHistory.created_at.asc())
        )
        records = result.scalars().all()
        return [ICPHistoryRead.model_validate(r) for r in records]

    async def delete_icp(self, project_id: UUID) -> bool:
        """
        Delete the canonical ICP for a project.
        History is intentionally preserved — we never delete audit records.
        """
        icp = await self.repo.get_by_project(project_id)
        if not icp:
            return False
        deleted = await self.repo.delete(icp.id)
        if deleted:
            await self.session.commit()
        return deleted

    # ──────────────────────────────────────────────
    # Private helpers
    # ──────────────────────────────────────────────

    async def _record_history(
        self, project_id: UUID, source: ICPSource, icp_data: dict
    ) -> None:
        """Append an immutable snapshot to the icp_history audit table."""
        record = ICPHistory(
            project_id=project_id,
            source=source.value,
            icp_data=icp_data,
        )
        self.session.add(record)
        await self.session.flush()
        logger.debug(f"History recorded: project={project_id} source={source.value}")
