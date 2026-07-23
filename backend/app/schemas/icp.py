import uuid
from datetime import datetime
from pydantic import BaseModel, HttpUrl
from typing import Optional


class ICPGeneratedProfile(BaseModel):
    """
    The schema Gemini must populate via structured JSON output.
    Returned to the user as a draft for review.
    Never persisted to the icps table directly.
    """
    industry: str
    location: str
    company_size: str
    business_model: str
    value_proposition: str
    description: str
    pain_points: list[str]
    target_personas: list[str]
    key_verticals: list[str]
    buying_triggers: list[str]


class ICPRequest(BaseModel):
    """User-facing request body to trigger AI generation."""
    business_description: str
    website_url: Optional[HttpUrl] = None


class ICPSaveRequest(BaseModel):
    """
    User-facing request body to save (and optionally edit) a draft ICP.
    All ICP content fields are required — user must send the full profile.
    This is what gets written to the canonical icps table.
    """
    industry: str
    location: str
    company_size: Optional[str] = None
    business_model: Optional[str] = None
    description: Optional[str] = None
    value_proposition: Optional[str] = None
    pain_points: list[str] = []
    target_personas: list[str] = []
    key_verticals: list[str] = []
    buying_triggers: list[str] = []


class ICPCreate(BaseModel):
    """Internal model used by ICPService to persist data to icps table."""
    project_id: uuid.UUID
    industry: str
    location: str
    company_size: Optional[str] = None
    business_model: Optional[str] = None
    description: Optional[str] = None
    value_proposition: Optional[str] = None
    pain_points: list[str] = []
    target_personas: list[str] = []
    key_verticals: list[str] = []
    buying_triggers: list[str] = []


class ICPRead(BaseModel):
    """Full ICP read response — the active, saved ICP for a project."""
    id: uuid.UUID
    project_id: uuid.UUID
    industry: str
    location: str
    company_size: Optional[str]
    business_model: Optional[str]
    description: Optional[str]
    value_proposition: Optional[str]
    pain_points: list[str]
    target_personas: list[str]
    key_verticals: list[str]
    buying_triggers: list[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ICPHistoryRead(BaseModel):
    """One entry in the ICP audit log."""
    id: uuid.UUID
    project_id: uuid.UUID
    source: str           # 'GEMINI' or 'USER_EDIT'
    icp_data: dict        # full snapshot of ICP fields at that point in time
    created_at: datetime

    model_config = {"from_attributes": True}
