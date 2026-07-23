from typing import Protocol, Type, TypeVar
from pydantic import BaseModel

T = TypeVar('T', bound=BaseModel)

class LLMInterface(Protocol):
    """
    Abstract interface for any LLM provider used in AutoForge.
    All external adapters (GeminiService, OpenAIService) must implement this.
    """
    def generate_structured_data(self, prompt: str, schema: Type[T]) -> T:
        """
        Takes a text prompt and a Pydantic schema, and returns the response
        parsed into that strictly typed schema.
        """
        ...
