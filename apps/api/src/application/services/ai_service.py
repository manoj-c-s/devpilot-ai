from typing import AsyncGenerator
from src.infrastructure.llm.factory import LLMProviderFactory

class AIService:
    async def generate_code_stream(
        self, prompt: str, context: str = "", provider: str = None
    ) -> AsyncGenerator[str, None]:
        llm_provider = LLMProviderFactory.get_provider(provider)
        async for chunk in llm_provider.generate_stream(prompt, context):
            yield chunk
