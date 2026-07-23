"""
app/prompts/research.py

All prompt templates for website research/analysis.
Prompts are pure functions — typed inputs, string output. No business logic.
"""

# Max characters of scraped website text to send to the LLM.
WEBSITE_TEXT_CHAR_LIMIT: int = 15_000


def build_website_research_prompt(website_text: str) -> str:
    """
    Constructs the website research prompt sent to the LLM.

    Args:
        website_text: Pre-cleaned plain text scraped from the target website.

    Returns:
        A fully formatted prompt string ready to send to the LLM.
    """
    truncated_text = website_text[:WEBSITE_TEXT_CHAR_LIMIT]

    return f"""You are an expert Sales Development Representative (SDR) and Business Analyst.

Analyze the following website content and extract the required information into a \
strictly structured JSON profile.

Website Content:
{truncated_text}

Extract the following fields:
- company:      The company name
- industry:     The industry the company operates in
- summary:      A concise 1-2 sentence description of what the company does
- services:     A list of the main products or services they offer
- pain_points:  The key pain points or problems this company's customers face
- email_angle:  A short, direct hook idea for a cold outreach email to this company

Provide comprehensive answers for pain_points and email_angle. \
The email_angle should be specific and immediately usable by an SDR.
"""
