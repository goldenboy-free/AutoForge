import httpx
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class WebsiteScraperService:
    async def download_website(self, url: str) -> str:
        """Downloads the raw HTML content of a website."""
        logger.info(f"Downloading website: {url}")
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            response = await client.get(str(url))
            response.raise_for_status()
            return response.text

    def clean_html(self, html: str) -> str:
        """Strips HTML tags, scripts, and styles to extract clean, readable text."""
        logger.info("Cleaning HTML content")
        soup = BeautifulSoup(html, "html.parser")
        
        # Remove noisy elements
        for script in soup(["script", "style", "noscript", "header", "footer", "nav"]):
            script.decompose()
            
        # Get raw text and collapse whitespace
        text = soup.get_text(separator=" ", strip=True)
        return text
