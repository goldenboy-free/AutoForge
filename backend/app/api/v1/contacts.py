import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.repositories.contact import ContactRepository
from app.repositories.lead import LeadRepository
from app.schemas.contact import ContactRead
from app.services.contact_discovery import ContactDiscoveryService
from app.services.contact_providers.base import ContactProvider
from app.services.contact_providers.mock import MockContactProvider

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/projects/{project_id}/leads/{lead_id}/contacts", tags=["Contacts"])


def get_contact_provider() -> ContactProvider:
    """
    FastAPI dependency: resolves the active ContactProvider implementation.
    Swap this single function to point at Hunter/Apollo/PDL later —
    no other code in this router changes.
    """
    return MockContactProvider()


def get_contact_discovery_service(
    session: AsyncSession = Depends(get_db_session),
    provider: ContactProvider = Depends(get_contact_provider),
) -> ContactDiscoveryService:
    """FastAPI dependency: builds ContactDiscoveryService with all injected dependencies."""
    return ContactDiscoveryService(
        provider=provider,
        lead_repository=LeadRepository(session),
        contact_repository=ContactRepository(session),
        session=session,
    )


@router.post("/discover", response_model=list[ContactRead], status_code=201)
async def discover_contacts(
    project_id: UUID,
    lead_id: UUID,
    service: ContactDiscoveryService = Depends(get_contact_discovery_service),
) -> list[ContactRead]:
    """
    Run contact discovery for a qualified lead.

    Calls the configured ContactProvider, dedupes against contacts already
    recorded for this lead, persists any new ones, and returns the full
    contact list for the lead (existing + newly discovered).
    """
    try:
        return await service.discover(project_id=project_id, lead_id=lead_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Contact discovery failed for lead {lead_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Contact discovery failed: {str(e)}")


@router.get("", response_model=list[ContactRead])
async def list_contacts(
    project_id: UUID,
    lead_id: UUID,
    service: ContactDiscoveryService = Depends(get_contact_discovery_service),
) -> list[ContactRead]:
    """List all contacts discovered for a lead."""
    try:
        return await service.list_contacts(project_id=project_id, lead_id=lead_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
