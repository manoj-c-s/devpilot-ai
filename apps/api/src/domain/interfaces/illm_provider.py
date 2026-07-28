from abc import ABC, abstractmethod
from typing import AsyncGenerator

class ILLMProvider(ABC):
    @abstractmethod
    async def generate_stream(self, prompt: str, context: str = "") -> AsyncGenerator[str, None]:
        pass
