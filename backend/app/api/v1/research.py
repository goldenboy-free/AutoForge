from fastapi import APIRouter, HTTPException, Depends
from app.schemas.research import ResearchRequest, ResearchResponse
from app.services.scraper import WebsiteScraperService
from app.services.gemini import GeminiService
from app.services.research import ResearchService
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/research", tags=["Research"])

# FastAPI Dependency for injecting the configured service
def get_research_service() -> ResearchService:
    scraper = WebsiteScraperService()
    try:
        # Instantiate our specific LLM adapter
        gemini = GeminiService()
    except ValueError as e:
        logger.error(str(e))
        raise HTTPException(status_code=500, detail="Configuration error on the server")
        
    # Inject it into the orchestrator using the LLMInterface
    return ResearchService(llm_service=gemini, scraper_service=scraper)

@router.post("", response_model=ResearchResponse)
async def research(
    request: ResearchRequest, 
    service: ResearchService = Depends(get_research_service)
):
    try:
        # The route only delegates work, NO business logic here.
        return await service.analyze_website(str(request.website))
    except Exception as e:
        logger.error(f"Research failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze website: {str(e)}")
