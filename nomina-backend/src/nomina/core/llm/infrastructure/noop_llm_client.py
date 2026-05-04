from ..domain.llm_client import LLMClient, LLMResponse


class NoOpLLMClient(LLMClient):
    async def complete(self, prompt: str, context: dict) -> LLMResponse:
        raise NotImplementedError(
            "LLM client is disabled in MVP. M15/M23 will be enabled in Phase 8 with BedrockLLMClient."
        )
