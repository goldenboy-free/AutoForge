import uuid
from datetime import datetime
from pydantic import BaseModel


class ProjectCreate(BaseModel):
    workspace_id: uuid.UUID
    name: str
    description: str | None = None


class ProjectRead(BaseModel):
    id: uuid.UUID
    workspace_id: uuid.UUID
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
