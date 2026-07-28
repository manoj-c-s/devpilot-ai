from src.core.config import settings
from src.domain.interfaces.illm_provider import ILLMProvider
from src.infrastructure.llm.mock_provider import MockLLMProvider
from src.infrastructure.llm.ollama_provider import OllamaLLMProvider
from src.infrastructure.llm.gemini_provider import GeminiLLMProvider

class LLMProviderFactory:
    @staticmethod
    def get_provider(provider_type: str = None) -> ILLMProvider:
        target_provider = (provider_type or settings.LLM_PROVIDER).lower()

        if target_provider == "ollama":
            return OllamaLLMProvider()
        elif target_provider == "gemini":
            return GeminiLLMProvider()
        elif target_provider == "mock":
            return MockLLMProvider()
        else:
            return MockLLMProvider()
