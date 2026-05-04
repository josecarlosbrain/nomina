from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class LLMResponse:
    content: str
    model: str
    tokens_used: int
    finish_reason: str


class LLMClient(ABC):
    @abstractmethod
    async def complete(self, prompt: str, context: dict) -> LLMResponse: ...
