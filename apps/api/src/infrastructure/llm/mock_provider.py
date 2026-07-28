import asyncio
from typing import AsyncGenerator
from src.domain.interfaces.illm_provider import ILLMProvider

class MockLLMProvider(ILLMProvider):
    async def generate_stream(self, prompt: str, context: str = "") -> AsyncGenerator[str, None]:
        header = f"// [MOCK LLM PROVIDER STREAM]\n// Context: {context}\n// Prompt: {prompt}\n\n"
        for chunk in header.split(" "):
            yield chunk + " "
            await asyncio.sleep(0.02)

        code_snippet = (
            "export interface UserProfile {\n"
            "  id: string;\n"
            "  email: string;\n"
            "  fullName: string;\n"
            "  role: 'admin' | 'developer';\n"
            "}\n"
        )
        for line in code_snippet.split("\n"):
            yield line + "\n"
            await asyncio.sleep(0.04)
