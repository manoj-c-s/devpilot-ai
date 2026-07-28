import json
import httpx
from typing import AsyncGenerator
from src.core.config import settings
from src.domain.interfaces.illm_provider import ILLMProvider

class OllamaLLMProvider(ILLMProvider):
    def __init__(self, base_url: str = settings.OLLAMA_BASE_URL, model: str = settings.OLLAMA_MODEL):
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def generate_stream(self, prompt: str, context: str = "") -> AsyncGenerator[str, None]:
        full_prompt = f"Context: {context}\nTask: {prompt}" if context else prompt
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": True
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                async with client.stream("POST", f"{self.base_url}/api/generate", json=payload) as response:
                    if response.status_code != 200:
                        yield f"// Ollama Error: HTTP {response.status_code}"
                        return

                    async for line in response.aiter_lines():
                        if line:
                            data = json.loads(line)
                            token = data.get("response", "")
                            if token:
                                yield token
            except Exception as e:
                yield f"// Ollama Connection Error: {str(e)}"
