import logging
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.contact import Contact
from app.repositories.contact import ContactRepository
from app.repositories.lead import LeadRepository
from app.schemas.contact import ContactCreate, ContactRead
from app.schemas.lead import LeadRead
from app.services.contact_providers.base import ContactProvider

logger = logging.getLogger(__name__)


class ContactDiscoveryService:
    """
    Orchestrates contact discovery for a qualified lead:
      1. Fetch the lead (and verify it belongs to the given project)
      2. Ask the configured ContactProvider for candidate contacts
      3. Drop candidates already recorded for this lead (email / LinkedIn)
      4. Persist the new contacts and stamp the lead as discovered
      5. Return the full contact list for the lead

    Dependencies injected at construction:
      - provider:           ContactProvider (Mock today; Hunter/Apollo/PDL later)
      - lead_repository:    LeadRepository
      - contact_repository: ContactRepository
      - session:            AsyncSession (owned here, not borrowed from a repo)
    """

    def __init__(
        self,
        provider: ContactProvider,
        lead_repository: LeadRepository,
        contact_repository: ContactRepository,
        session: AsyncSession,
    ) -> None:
        self.provider = provider
        self.lead_repository = lead_repository
        self.contact_repository = contact_repository
        self.session = session

    async def discover(
        self,
        project_id: UUID,
        lead_id: UUID,
    ) -> list[ContactRead]:
        """
        Run contact discovery for a single lead and persist any new contacts.
        Raises ValueError if the lead doesn't exist or belongs to another project.
        """
        lead = await self.lead_repository.get_by_id(lead_id)
        if lead is None or lead.project_id != project_id:
            raise ValueError(f"Lead {lead_id} not found in project {project_id}")

        logger.info(f"Discovering contacts for lead {lead_id} ({lead.company})")

        try:
            candidates = await self.provider.discover(lead=LeadRead.model_validate(lead))
        except Exception as e:
            logger.error(f"Contact provider failed for lead {lead_id}: {e}")
            raise ValueError(f"Contact discovery failed: {e}") from e

        new_contacts = await self._filter_new(lead_id, candidates)

        if new_contacts:
            orms = [Contact(lead_id=lead_id, **data.model_dump()) for data in new_contacts]
            try:
                await self.contact_repository.bulk_create(orms)
            except IntegrityError as e:
                # DB-level unique index caught a race that the app-level check missed
                # (concurrent discovery calls for the same lead). Safe to drop and
                # return what's already stored rather than fail the whole request.
                logger.warning(f"Duplicate contact(s) skipped for lead {lead_id}: {e}")
                await self.session.rollback()

        lead.contact_discovered_at = datetime.now(timezone.utc)
        await self.session.commit()

        contacts = await self.contact_repository.list_by_lead(lead_id)
        return [ContactRead.model_validate(c) for c in contacts]

    async def list_contacts(
        self,
        project_id: UUID,
        lead_id: UUID,
    ) -> list[ContactRead]:
        """List all contacts discovered for a lead."""
        lead = await self.lead_repository.get_by_id(lead_id)
        if lead is None or lead.project_id != project_id:
            raise ValueError(f"Lead {lead_id} not found in project {project_id}")

        contacts = await self.contact_repository.list_by_lead(lead_id)
        return [ContactRead.model_validate(c) for c in contacts]

    async def _filter_new(
        self,
        lead_id: UUID,
        candidates: list[ContactCreate],
    ) -> list[ContactCreate]:
        """Drop candidates that already exist for this lead (by email or LinkedIn)."""
        new_candidates = []
        for candidate in candidates:
            exists = await self.contact_repository.exists(
                lead_id=lead_id,
                email=candidate.email,
                linkedin_url=candidate.linkedin_url,
            )
            if not exists:
                new_candidates.append(candidate)
        return new_candidates
