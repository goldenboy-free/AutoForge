"""
app/prompts/__init__.py

Public surface of the prompts package.
Import prompt builder functions from here for clean imports across services.

Usage:
    from app.prompts import build_icp_generation_prompt, build_website_research_prompt
"""

from app.prompts.icp import build_icp_generation_prompt
from app.prompts.research import build_website_research_prompt
from app.prompts.email import build_cold_email_prompt
from app.prompts.qualification import build_lead_qualification_prompt

__all__ = [
    "build_icp_generation_prompt",
    "build_website_research_prompt",
    "build_cold_email_prompt",
    "build_lead_qualification_prompt",
]
