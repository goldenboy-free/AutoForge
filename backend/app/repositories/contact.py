from uuid import UUID

from sqlalchemy import select

from app.models.contact import Contact
from app.repositories.base import BaseRepository


class ContactRepository(BaseRepository[Contact]):

    def __init__(self, session):
        super().__init__(Contact, session)

    async def list_by_lead(
        self,
        lead_id: UUID,
    ) -> list[Contact]:

        result = await self.session.execute(
            select(Contact)
            .where(Contact.lead_id == lead_id)
            .order_by(Contact.created_at.desc())
        )

        return list(result.scalars().all())

    async def exists(
        self,
        lead_id: UUID,
        email: str | None,
        linkedin_url: str | None,
    ) -> bool:
        """
        Check whether a contact with this email or LinkedIn URL is already
        recorded for this lead. Scoped to lead_id: the same person may
        legitimately be a contact at more than one lead, so a global
        email/linkedin match must not suppress discovery for a different lead.
        """
        if email:
            result = await self.session.execute(
                select(Contact.id)
                .where(Contact.lead_id == lead_id, Contact.email == email)
                .limit(1)
            )
            if result.scalar_one_or_none():
                return True

        if linkedin_url:
            result = await self.session.execute(
                select(Contact.id)
                .where(Contact.lead_id == lead_id, Contact.linkedin_url == linkedin_url)
                .limit(1)
            )
            if result.scalar_one_or_none():
                return True

        return False

    async def bulk_create(
        self,
        contacts: list[Contact],
    ) -> list[Contact]:

        self.session.add_all(contacts)
        await self.session.flush()

        for contact in contacts:
            await self.session.refresh(contact)

        return contacts
