"""
app/prompts/icp.py

All prompt templates for ICP generation.
Prompts are pure functions — typed inputs, string output. No business logic.
"""

# Max characters of website text to send to the LLM to control token costs.
WEBSITE_CONTEXT_CHAR_LIMIT: int = 15_000


def build_icp_generation_prompt(business_description: str, website_context: str = "") -> str:
    """
    Constructs the ICP generation prompt sent to the LLM.

    Args:
        business_description: The user's description of their own business/product.
        website_context:      Optional pre-cleaned website text for additional context.
                              Pass an empty string if no URL was provided.

    Returns:
        A fully formatted prompt string ready to send to the LLM.
    """
    context_section = (
        f"\n\nWebsite Content (additional context — use this to refine the ICP):\n"
        f"{website_context[:WEBSITE_CONTEXT_CHAR_LIMIT]}"
        if website_context
        else ""
    )

    return f"""You are an expert Go-To-Market strategist and Sales Development Representative (SDR).

Your task is to generate a precise Ideal Customer Profile (ICP) for the business described below.
The ICP defines the exact type of company that would benefit most from this business's product or service.

Business Description:
{business_description}{context_section}

Generate a comprehensive ICP with the following fields:
- industry:           The primary industry of the ideal customer (e.g. "FinTech", "E-commerce", "Healthcare SaaS")
- location:           Geographic focus of the ideal customer (e.g. "United States", "Western Europe", "Global")
- company_size:       Team/employee range (e.g. "10-50 employees", "50-200 employees")
- business_model:     The customer's business model (e.g. "B2B SaaS", "Agency", "Marketplace")
- value_proposition:  A concise statement of why this business's offering is compelling to this ICP
- description:        A 2-3 sentence narrative describing the ideal customer in detail
- pain_points:        3-5 core pain points the ideal customer faces that this business solves
- target_personas:    3-5 specific job titles most likely to be the buyer or champion \
(e.g. "Head of Sales", "VP Engineering")
- key_verticals:      3-5 specific sub-industries or niches that are the best fit
- buying_triggers:    3-5 events or conditions that would prompt this customer to seek a solution \
(e.g. "Series A funding", "rapid headcount growth")

Be specific and actionable — avoid generic answers.
"""
