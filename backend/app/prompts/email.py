"""
app/prompts/email.py

All prompt templates for cold email generation.
Prompts are pure functions — typed inputs, string output. No business logic.

NOTE: Email generation is a planned feature. This module is a placeholder
that defines the contract for future email prompts so the architecture is
consistent from day one.
"""


def build_cold_email_prompt(
    sender_business_description: str,
    prospect_company: str,
    prospect_industry: str,
    prospect_pain_points: list[str],
    target_persona: str,
    email_angle: str,
) -> str:
    """
    Constructs a cold outreach email generation prompt.

    Args:
        sender_business_description: What the sender's company does.
        prospect_company:            Name of the prospect company.
        prospect_industry:           Industry the prospect operates in.
        prospect_pain_points:        List of known pain points for the prospect.
        target_persona:              Job title of the recipient (e.g. "Head of Sales").
        email_angle:                 The specific hook/angle to lead with.

    Returns:
        A fully formatted prompt string ready to send to the LLM.
    """
    pain_points_formatted = "\n".join(f"- {p}" for p in prospect_pain_points)

    return f"""You are an expert SDR (Sales Development Representative) who writes \
high-converting cold outreach emails.

Write a personalised cold email with the following context:

Sender's Business:
{sender_business_description}

Prospect Details:
- Company:    {prospect_company}
- Industry:   {prospect_industry}
- Recipient:  {target_persona}
- Pain Points:
{pain_points_formatted}

Email Angle / Hook:
{email_angle}

Requirements:
- Subject line: compelling, under 8 words, no spam triggers
- Opening: reference something specific about the prospect (not generic)
- Body: 2-3 short sentences connecting their pain point to the sender's solution
- CTA: one clear, low-friction call to action (e.g. a 15-minute call)
- Tone: professional but conversational, not salesy
- Total length: under 120 words (excluding subject line)

Output the subject line and email body separately.
"""
