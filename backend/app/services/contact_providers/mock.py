from app.schemas.contact import ContactCreate
from app.schemas.lead import LeadRead
from app.services.contact_providers.base import ContactProvider


class MockContactProvider(ContactProvider):

    async def discover(
        self,
        lead: LeadRead,
    ) -> list[ContactCreate]:

        return [
            ContactCreate(
                name="John Doe",
                title="CEO",
                email="john@example.com",
                linkedin_url="https://linkedin.com/in/johndoe",
                confidence=0.95,
                source="mock",
            )
        ]
