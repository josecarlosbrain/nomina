"""Cliente LLM parametrizable — soporta OpenAI, Anthropic, Ollama."""
from __future__ import annotations

from dataclasses import dataclass
import httpx


@dataclass
class LLMConfig:
    proveedor: str  # openai, anthropic, ollama
    api_key: str
    modelo: str
    endpoint: str | None = None


class LLMClient:
    def __init__(self, config: LLMConfig):
        self.config = config

    async def chat(self, messages: list[dict], temperature: float = 0.1) -> str:
        if self.config.proveedor == "openai":
            return await self._openai(messages, temperature)
        elif self.config.proveedor == "anthropic":
            return await self._anthropic(messages, temperature)
        elif self.config.proveedor == "ollama":
            return await self._ollama(messages, temperature)
        else:
            raise ValueError(f"Proveedor LLM no soportado: {self.config.proveedor}")

    async def _openai(self, messages: list[dict], temperature: float) -> str:
        endpoint = self.config.endpoint or "https://api.openai.com/v1/chat/completions"
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(
                endpoint,
                headers={"Authorization": f"Bearer {self.config.api_key}"},
                json={
                    "model": self.config.modelo,
                    "messages": messages,
                    "temperature": temperature,
                },
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]

    async def _anthropic(self, messages: list[dict], temperature: float) -> str:
        endpoint = self.config.endpoint or "https://api.anthropic.com/v1/messages"
        # Separar system message
        system = ""
        msgs = []
        for m in messages:
            if m["role"] == "system":
                system = m["content"]
            else:
                msgs.append(m)
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(
                endpoint,
                headers={
                    "x-api-key": self.config.api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": self.config.modelo,
                    "max_tokens": 4096,
                    "system": system,
                    "messages": msgs,
                    "temperature": temperature,
                },
            )
            resp.raise_for_status()
            return resp.json()["content"][0]["text"]

    async def _ollama(self, messages: list[dict], temperature: float) -> str:
        endpoint = self.config.endpoint or "http://localhost:11434/api/chat"
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(
                endpoint,
                json={
                    "model": self.config.modelo,
                    "messages": messages,
                    "stream": False,
                    "options": {"temperature": temperature},
                },
            )
            resp.raise_for_status()
            return resp.json()["message"]["content"]
