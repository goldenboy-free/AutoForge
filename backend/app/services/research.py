from app.prompts import build_website_research_prompt
from app.schemas.research import ResearchResponse
from app.services.scraper import WebsiteScraperService
from app.core.interfaces import LLMInterface
import logging

logger = logging.getLogger(__name__)

class ResearchService:
    def __init__(self, llm_service: LLMInterface, scraper_service: WebsiteScraperService):
        # Dependency Injection happens here!
        self.llm = llm_service
        self.scraper = scraper_service

    async def analyze_website(self, url: str) -> ResearchResponse:
        logger.info(f"Starting research analysis for {url}")
        
        # 1. Scrape the website
        raw_html = await self.scraper.download_website(url)
        clean_text = self.scraper.clean_html(raw_html)
        
        # 2. Construct the prompt
        prompt = build_website_research_prompt(clean_text)
        
        # 3. Call the abstract LLM interface to get strict Pydantic output
        result = self.llm.generate_structured_data(prompt=prompt, schema=ResearchResponse)
        
        logger.info("Successfully generated research profile.")
        return result
