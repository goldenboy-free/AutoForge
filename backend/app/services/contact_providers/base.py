from abc import ABC, abstractmethod

from app.schemas.contact import ContactCreate
from app.schemas.lead import LeadRead


class ContactProvider(ABC):

    @abstractmethod
    async def discover(
        self,
        lead: LeadRead,
    ) -> list[ContactCreate]:
        ...
