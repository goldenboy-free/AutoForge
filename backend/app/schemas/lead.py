import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, HttpUrl


class LeadIngestionRequest(BaseModel):
    """
    Minimal input to submit a raw lead for qualification.
    Company name + website is all we need — the engine researches the rest.
    """
    company: str
    website_url: HttpUrl


class LeadScoreSignals(BaseModel):
    """
    Structured per-dimension breakdown of the qualification score.
    Stored in qualification_signals JSONB. Used to explain the score in the UI
    and available for future model review.
    """
    industry_match: int          # 0-10
    company_size_match: int      # 0-10
    location_match: int          # 0-10
    buying_intent: int           # 0-10
    pain_point_alignment: int    # 0-10
    decision_maker_presence: int # 0-10
    tech_stack_fit: int          # 0-10
    funding_stage_fit: int       # 0-10
    business_model_match: int    # 0-10
    value_prop_relevance: int    # 0-10


class LeadScoreResult(BaseModel):
    """
    Structured output the LLM must produce when qualifying a lead.
    score is the weighted aggregate of all signals (0-100).
    """
    score: int                     # 0-100
    priority: str                  # HIGH / MEDIUM / LOW
    reason: str                    # 1-2 sentence plain-English justification
    signals: LeadScoreSignals      # per-dimension breakdown


class LeadCreate(BaseModel):
    """Internal model used by QualificationService to persist a fully qualified lead."""
    project_id: uuid.UUID
    website: str
    company: str
    # Research fields
    industry: Optional[str] = None
    location: Optional[str] = None
    employee_count: Optional[str] = None
    funding_stage: Optional[str] = None
    summary: Optional[str] = None
    services: list[str] = []
    pain_points: list[str] = []
    tech_stack: list[str] = []
    email_angle: Optional[str] = None
    # Qualification fields
    score: Optional[int] = None
    score_reason: Optional[str] = None
    priority: Optional[str] = None
    qualification_signals: Optional[dict] = None


class LeadRead(BaseModel):
    """Full lead response including research and qualification data."""
    id: uuid.UUID
    project_id: uuid.UUID
    website: str
    company: str
    # Research
    industry: Optional[str]
    location: Optional[str]
    employee_count: Optional[str]
    funding_stage: Optional[str]
    summary: Optional[str]
    services: list[str]
    pain_points: list[str]
    tech_stack: list[str]
    email_angle: Optional[str]
    # Qualification
    score: Optional[int]
    score_reason: Optional[str]
    priority: Optional[str]
    qualification_signals: Optional[dict]
    # Timestamps
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
