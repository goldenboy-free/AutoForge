import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.interfaces import LLMInterface
from app.models.lead import Lead
from app.prompts.qualification import build_lead_qualification_prompt
from app.repositories.icp import ICPRepository
from app.repositories.lead import LeadRepository
from app.schemas.icp import ICPRead
from app.schemas.lead import LeadCreate, LeadIngestionRequest, LeadRead, LeadScoreResult
from app.schemas.research import ResearchResponse
from app.services.scraper import WebsiteScraperService
from app.prompts.research import build_website_research_prompt

logger = logging.getLogger(__name__)


class QualificationService:
    """
    Orchestrates the full lead qualification pipeline:
      1. Fetch the project's ICP (scoring benchmark — 404 if missing)
      2. Scrape + analyse the lead's website → ResearchResponse
      3. Score the lead against the ICP via LLM → LeadScoreResult
      4. Persist the fully qualified Lead to PostgreSQL
      5. Return LeadRead

    Dependencies injected at construction:
      - llm:     LLMInterface (Gemini or any future adapter)
      - scraper: WebsiteScraperService
      - session: AsyncSession
    """

    def __init__(
        self,
        llm: LLMInterface,
        scraper: WebsiteScraperService,
        session: AsyncSession,
    ) -> None:
        self.llm = llm
        self.scraper = scraper
        self.icp_repo = ICPRepository(session)
        self.lead_repo = LeadRepository(session)
        self.session = session

    async def qualify_lead(
        self, project_id: UUID, request: LeadIngestionRequest
    ) -> LeadRead:
        """
        Full qualification pipeline for a single raw lead.
        Raises ValueError if the project has no saved ICP (can't score without a benchmark).
        """
        logger.info(f"Qualifying lead '{request.company}' for project {project_id}")

        # Step 1: Fetch ICP — required for scoring
        icp_record = await self.icp_repo.get_by_project(project_id)
        if not icp_record:
            raise ValueError(
                f"Project {project_id} has no saved ICP. "
                "Generate and approve an ICP before qualifying leads."
            )
        icp = ICPRead.model_validate(icp_record)

        # Step 2: Scrape + analyse the lead's website
        website_url = str(request.website_url)
        logger.info(f"Scraping lead website: {website_url}")
        raw_html = await self.scraper.download_website(website_url)
        clean_text = self.scraper.clean_html(raw_html)

        research_prompt = build_website_research_prompt(clean_text)
        research: ResearchResponse = self.llm.generate_structured_data(
            prompt=research_prompt, schema=ResearchResponse
        )
        logger.info(f"Research complete for '{research.company}'")

        # Step 3: Score the lead against the ICP
        qualification_prompt = build_lead_qualification_prompt(icp=icp, research=research)
        score_result: LeadScoreResult = self.llm.generate_structured_data(
            prompt=qualification_prompt, schema=LeadScoreResult
        )
        logger.info(
            f"Lead '{request.company}' scored {score_result.score}/100 "
            f"({score_result.priority})"
        )

        # Step 4: Persist the fully qualified lead
        lead_create = LeadCreate(
            project_id=project_id,
            website=website_url,
            company=request.company,
            # Research fields
            industry=research.industry,
            summary=research.summary,
            services=research.services,
            pain_points=research.pain_points,
            email_angle=research.email_angle,
            # Qualification fields
            score=score_result.score,
            score_reason=score_result.reason,
            priority=score_result.priority,
            qualification_signals=score_result.signals.model_dump(),
        )

        lead_instance = Lead(**lead_create.model_dump())
        created = await self.lead_repo.create(lead_instance)
        await self.session.commit()

        logger.info(f"Lead {created.id} saved for project {project_id}")
        return LeadRead.model_validate(created)

    async def list_leads(self, project_id: UUID) -> list[LeadRead]:
        """
        Return all qualified leads for a project, ordered by score descending.
        Unqualified leads (score=None) are sorted last.
        """
        leads = await self.lead_repo.list_by_project(project_id)
        # Sort in Python: scored leads first (desc), unscored last
        sorted_leads = sorted(
            leads,
            key=lambda l: l.score if l.score is not None else -1,
            reverse=True,
        )
        return [LeadRead.model_validate(l) for l in sorted_leads]

    async def get_lead(self, lead_id: UUID) -> LeadRead | None:
        """Fetch a single lead by ID."""
        lead = await self.lead_repo.get_by_id(lead_id)
        return LeadRead.model_validate(lead) if lead else None

    async def delete_lead(self, lead_id: UUID) -> bool:
        """Delete a lead. Returns True if deleted, False if not found."""
        deleted = await self.lead_repo.delete(lead_id)
        if deleted:
            await self.session.commit()
        return deleted
