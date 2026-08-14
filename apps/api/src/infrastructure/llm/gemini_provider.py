import asyncio
from typing import AsyncGenerator
from src.core.config import settings
from src.domain.interfaces.illm_provider import ILLMProvider

class GeminiLLMProvider(ILLMProvider):
    def __init__(self, api_key: str = settings.GEMINI_API_KEY, model: str = settings.GEMINI_MODEL):
        self.api_key = api_key
        self.model_name = model

    async def generate_stream(self, prompt: str, context: str = "") -> AsyncGenerator[str, None]:
        if not self.api_key:
            yield "// Error: GEMINI_API_KEY is not configured in settings or .env file."
            return

        try:
            from google import genai
            client = genai.Client(api_key=self.api_key)
            full_prompt = f"Context: {context}\nTask: {prompt}" if context else prompt
            
            response = client.models.generate_content_stream(
                model=self.model_name,
                contents=full_prompt,
            )
            for chunk in response:
                if chunk.text:
                    yield chunk.text
                    await asyncio.sleep(0.01)
        except Exception as e:
            yield f"// Gemini Error: {str(e)}"
