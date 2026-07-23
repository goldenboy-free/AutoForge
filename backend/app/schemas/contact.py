from uuid import UUID
from pydantic import BaseModel, Field


class ContactRead(BaseModel):
    id: UUID
    name: str
    title: str
    email: str | None
    linkedin_url: str | None
    confidence: float = Field(ge=0, le=1)
    source: str

    model_config = {
        "from_attributes": True
    }


class ContactCreate(BaseModel):
    name: str
    title: str
    email: str | None = None
    linkedin_url: str | None = None
    confidence: float = Field(ge=0, le=1)
    source: str
