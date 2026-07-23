"""
app/prompts/qualification.py

Prompt template for the Lead Qualification Engine.
Takes a project ICP and a lead's research profile, produces a structured 0-100 score.
"""

from app.schemas.icp import ICPRead
from app.schemas.research import ResearchResponse


def build_lead_qualification_prompt(icp: ICPRead, research: ResearchResponse) -> str:
    """
    Constructs the lead qualification prompt sent to the LLM.

    The LLM receives:
      - The project's full ICP (the benchmark to score against)
      - The lead's researched profile (what we know about them)

    The LLM must return a LeadScoreResult with:
      - score (0–100 aggregate)
      - priority (HIGH / MEDIUM / LOW)
      - reason (plain-English justification)
      - signals (per-dimension scores, each 0–10)

    Args:
        icp:      The saved, canonical ICP for this project.
        research: The ResearchResponse from analysing the lead's website.

    Returns:
        A fully formatted prompt string ready to send to the LLM.
    """
    icp_pain_points = "\n".join(f"  - {p}" for p in icp.pain_points)
    icp_personas = "\n".join(f"  - {p}" for p in icp.target_personas)
    icp_verticals = "\n".join(f"  - {v}" for v in icp.key_verticals)
    icp_triggers = "\n".join(f"  - {t}" for t in icp.buying_triggers)

    lead_services = "\n".join(f"  - {s}" for s in research.services)
    lead_pain_points = "\n".join(f"  - {p}" for p in research.pain_points)

    return f"""You are an expert Sales Development Representative (SDR) and Lead Qualification Analyst.

Your task is to score a prospective lead against an Ideal Customer Profile (ICP) and assign a qualification score from 0 to 100.

═══════════════════════════════════════════
IDEAL CUSTOMER PROFILE (the benchmark)
═══════════════════════════════════════════
Industry:          {icp.industry}
Location:          {icp.location}
Company Size:      {icp.company_size or "Not specified"}
Business Model:    {icp.business_model or "Not specified"}
Description:       {icp.description or "Not specified"}
Value Proposition: {icp.value_proposition or "Not specified"}

Pain Points we solve:
{icp_pain_points}

Target Personas (buyer titles):
{icp_personas}

Key Verticals (best-fit sub-industries):
{icp_verticals}

Buying Triggers (events that prompt purchase):
{icp_triggers}

═══════════════════════════════════════════
LEAD PROFILE (the prospect to evaluate)
═══════════════════════════════════════════
Company:   {research.company}
Industry:  {research.industry}
Summary:   {research.summary}

Services / Products they offer:
{lead_services}

Pain Points they face:
{lead_pain_points}

Email Angle identified:
{research.email_angle}

═══════════════════════════════════════════
SCORING INSTRUCTIONS
═══════════════════════════════════════════
Score the lead on each of the following 10 dimensions (0–10 each).
Then produce an overall score (0–100) as the weighted sum.

Dimensions:
1.  industry_match          — How closely does the lead's industry match the ICP?
2.  company_size_match      — Does their scale match the ICP's company size target?
3.  location_match          — Is the lead in the ICP's target geography?
4.  buying_intent           — Do their pain points or services suggest active need for a solution?
5.  pain_point_alignment    — How well do their pain points align with what the ICP seller solves?
6.  decision_maker_presence — Do the known contacts or titles match the ICP's target personas?
7.  tech_stack_fit          — Does their tech stack suggest compatibility with the seller's product?
8.  funding_stage_fit       — Is their funding/growth stage aligned with ICP buying triggers?
9.  business_model_match    — Does their business model match the ICP's target (B2B SaaS, Agency, etc.)?
10. value_prop_relevance    — Would the seller's value proposition genuinely resonate with this lead?

Priority tiers:
- HIGH:   score 75–100
- MEDIUM: score 50–74
- LOW:    score 0–49

Be rigorous. A score of 90+ should be rare — only a near-perfect ICP fit.
Return concise, honest reasoning. Do not inflate scores.
"""
