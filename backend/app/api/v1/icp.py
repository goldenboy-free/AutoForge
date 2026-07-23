import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.schemas.icp import ICPGeneratedProfile, ICPHistoryRead, ICPRead, ICPRequest, ICPSaveRequest
from app.services.gemini import GeminiService
from app.services.icp import ICPService
from app.services.scraper import WebsiteScraperService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/projects/{project_id}/icp", tags=["ICP"])


def get_icp_service(session: AsyncSession = Depends(get_db_session)) -> ICPService:
    """FastAPI dependency: builds ICPService with all injected dependencies."""
    scraper = WebsiteScraperService()
    try:
        gemini = GeminiService()
    except ValueError as e:
        logger.error(str(e))
        raise HTTPException(status_code=500, detail="LLM configuration error on the server")
    return ICPService(llm=gemini, scraper=scraper, session=session)


# ─────────────────────────────────────────────────────────────
# Generation (AI only — does NOT write to icps table)
# ─────────────────────────────────────────────────────────────

@router.post("/generate", response_model=ICPGeneratedProfile, status_code=200)
async def generate_icp_draft(
    project_id: UUID,
    request: ICPRequest,
    service: ICPService = Depends(get_icp_service),
) -> ICPGeneratedProfile:
    """
    Ask Gemini to generate an ICP draft.
    The result is returned for user review — it is NOT saved to the icps table.
    The AI output IS recorded in the icp_history audit log with source=GEMINI.
    """
    try:
        return await service.generate_draft(project_id=project_id, request=request)
    except Exception as e:
        logger.error(f"ICP generation failed for project {project_id}: {e}")
        raise HTTPException(status_code=500, detail=f"ICP generation failed: {str(e)}")


# ─────────────────────────────────────────────────────────────
# Save (user-approved, possibly edited)
# ─────────────────────────────────────────────────────────────

@router.post("", response_model=ICPRead, status_code=201)
async def save_icp(
    project_id: UUID,
    request: ICPSaveRequest,
    service: ICPService = Depends(get_icp_service),
) -> ICPRead:
    """
    Save the user's final (possibly edited) ICP.
    Writes to the canonical icps table and records the save in icp_history with source=USER_EDIT.
    If an ICP already exists for this project it will be replaced.
    """
    try:
        return await service.save_icp(project_id=project_id, request=request)
    except Exception as e:
        logger.error(f"ICP save failed for project {project_id}: {e}")
        raise HTTPException(status_code=500, detail=f"ICP save failed: {str(e)}")


# ─────────────────────────────────────────────────────────────
# Read endpoints
# ─────────────────────────────────────────────────────────────

@router.get("", response_model=ICPRead)
async def get_icp(
    project_id: UUID,
    service: ICPService = Depends(get_icp_service),
) -> ICPRead:
    """Fetch the active/canonical ICP for a project."""
    icp = await service.get_icp(project_id=project_id)
    if not icp:
        raise HTTPException(
            status_code=404,
            detail=f"No ICP saved for project {project_id}. Generate and approve one first.",
        )
    return icp


@router.get("/draft", response_model=ICPGeneratedProfile)
async def get_icp_draft(
    project_id: UUID,
    service: ICPService = Depends(get_icp_service),
) -> ICPGeneratedProfile:
    """
    Retrieve the most recently AI-generated draft from history.
    Useful when the user generates a draft, navigates away, and returns to review.
    """
    draft = await service.get_draft(project_id=project_id)
    if not draft:
        raise HTTPException(
            status_code=404,
            detail=f"No AI-generated draft found for project {project_id}.",
        )
    return draft


@router.get("/history", response_model=list[ICPHistoryRead])
async def get_icp_history(
    project_id: UUID,
    service: ICPService = Depends(get_icp_service),
) -> list[ICPHistoryRead]:
    """
    Return the full ICP audit log for this project.
    Includes every GEMINI generation and every USER_EDIT save, ordered oldest-first.
    A future model can use this to analyse how the user modified the AI output.
    """
    return await service.get_history(project_id=project_id)


# ─────────────────────────────────────────────────────────────
# Delete
# ─────────────────────────────────────────────────────────────

@router.delete("", status_code=204)
async def delete_icp(
    project_id: UUID,
    service: ICPService = Depends(get_icp_service),
) -> None:
    """
    Delete the canonical ICP for a project.
    History records are never deleted — the audit log is preserved.
    """
    deleted = await service.delete_icp(project_id=project_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail=f"No ICP found for project {project_id}.",
        )
