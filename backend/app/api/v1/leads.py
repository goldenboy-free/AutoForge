import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.schemas.lead import LeadIngestionRequest, LeadRead
from app.services.gemini import GeminiService
from app.services.qualification import QualificationService
from app.services.scraper import WebsiteScraperService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/projects/{project_id}/leads", tags=["Leads"])


def get_qualification_service(
    session: AsyncSession = Depends(get_db_session),
) -> QualificationService:
    """FastAPI dependency: builds QualificationService with all injected dependencies."""
    scraper = WebsiteScraperService()
    try:
        gemini = GeminiService()
    except ValueError as e:
        logger.error(str(e))
        raise HTTPException(status_code=500, detail="LLM configuration error on the server")
    return QualificationService(llm=gemini, scraper=scraper, session=session)


@router.post("/qualify", response_model=LeadRead, status_code=201)
async def qualify_lead(
    project_id: UUID,
    request: LeadIngestionRequest,
    service: QualificationService = Depends(get_qualification_service),
) -> LeadRead:
    """
    Submit a raw lead (company + website) for AI qualification.

    The engine will:
    1. Scrape and research the lead's website
    2. Score the lead 0-100 against the project's ICP
    3. Assign priority (HIGH / MEDIUM / LOW)
    4. Persist and return the fully qualified lead

    Requires a saved ICP for the project — 400 returned if none exists.
    """
    try:
        return await service.qualify_lead(project_id=project_id, request=request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Lead qualification failed for project {project_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Qualification failed: {str(e)}")


@router.get("", response_model=list[LeadRead])
async def list_leads(
    project_id: UUID,
    service: QualificationService = Depends(get_qualification_service),
) -> list[LeadRead]:
    """
    List all qualified leads for a project.
    Results are ordered by score descending (highest priority leads first).
    """
    return await service.list_leads(project_id=project_id)


@router.get("/{lead_id}", response_model=LeadRead)
async def get_lead(
    project_id: UUID,
    lead_id: UUID,
    service: QualificationService = Depends(get_qualification_service),
) -> LeadRead:
    """Fetch a single lead by ID."""
    lead = await service.get_lead(lead_id=lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id} not found.")
    return lead


@router.delete("/{lead_id}", status_code=204)
async def delete_lead(
    project_id: UUID,
    lead_id: UUID,
    service: QualificationService = Depends(get_qualification_service),
) -> None:
    """Remove a lead from the project."""
    deleted = await service.delete_lead(lead_id=lead_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id} not found.")
