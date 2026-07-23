from pydantic import BaseModel, HttpUrl
from typing import List

class ResearchRequest(BaseModel):
    website: HttpUrl

class ResearchResponse(BaseModel):
    company: str
    industry: str
    summary: str
    services: List[str]
    pain_points: List[str]
    email_angle: str
