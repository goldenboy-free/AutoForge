from google import genai
from google.genai import types
from pydantic import BaseModel
from typing import Type, TypeVar
import logging
from app.core.config import settings
from app.core.interfaces import LLMInterface

logger = logging.getLogger(__name__)

T = TypeVar('T', bound=BaseModel)

class GeminiService(LLMInterface):
    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not set in the configuration.")
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model_name = "gemini-2.5-flash"

    def generate_structured_data(self, prompt: str, schema: Type[T]) -> T:
        logger.info(f"Generating structured data using {self.model_name}")
        
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=schema,
            ),
        )
        
        # Enforce Pydantic parsing of the JSON response
        return schema.model_validate_json(response.text)
