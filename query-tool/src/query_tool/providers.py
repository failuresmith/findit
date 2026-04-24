from abc import ABC, abstractmethod
from typing import List, Optional
import httpx

class Provider(ABC):
    @abstractmethod
    async def list_models(self) -> List[str]:
        pass

    @abstractmethod
    async def complete(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        pass

class OllamaProvider(Provider):
    def __init__(self, base_url: str = "http://localhost:11434", model: Optional[str] = None):
        self.base_url = base_url
        self.model = model

    async def list_models(self) -> List[str]:
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                data = response.json()
                return [m["name"] for m in data.get("models", [])]
            except Exception:
                return []

    async def complete(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        if not self.model:
            models = await self.list_models()
            if not models:
                raise ValueError("No Ollama models found and no model specified.")
            self.model = models[0]

        async with httpx.AsyncClient(timeout=60.0) as client:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
            }
            if system_prompt:
                payload["system"] = system_prompt

            response = await client.post(f"{self.base_url}/api/generate", json=payload)
            response.raise_for_status()
            return response.json().get("response", "")
