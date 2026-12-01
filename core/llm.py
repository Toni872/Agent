"""Optional LLM provider.

The agent runs without an LLM (deterministic mode): retrieved context is
returned verbatim. When ``AGENT_LLM_*`` are configured, an OpenAI-compatible
chat-completions client takes over.
"""

import asyncio
from dataclasses import dataclass
from typing import Any, Protocol

import httpx

from core.config import Settings


@dataclass(frozen=True)
class LLMResult:
    """Normalised completion result."""

    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    cost: float = 0.0
    provider: str = "none"


class LLMClient(Protocol):
    """Async completion interface consumed by the engine."""

    async def complete(self, system: str, user: str, context: str) -> LLMResult: ...


class NoopLLM:
    """Deterministic fallback: echo the retrieved context verbatim."""

    async def complete(self, system: str, user: str, context: str) -> LLMResult:
        return LLMResult(text=context, provider="noop")


class OpenAICompatProvider:
    """Minimal OpenAI-compatible chat-completions client."""

    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None) -> None:
        assert settings.agent_llm_base_url is not None
        assert settings.agent_llm_model is not None
        self._settings = settings
        self._client = client or httpx.AsyncClient(timeout=30.0)
        self._base_url = settings.agent_llm_base_url.rstrip("/")
        self._model = settings.agent_llm_model
        self._api_key = settings.agent_llm_api_key

    @classmethod
    def from_settings(cls, settings: Settings) -> "OpenAICompatProvider | None":
        """Build a provider, or ``None`` when the LLM is not fully configured."""
        if not settings.llm_enabled or not settings.agent_llm_api_key:
            return None
        return cls(settings)

    async def complete(self, system: str, user: str, context: str) -> LLMResult:
        """Call the provider and normalise the first assistant message."""
        messages: list[dict[str, str]] = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
        if context:
            messages.append({"role": "assistant", "content": f"Contexto recuperado:\n{context}"})
        headers = {"Authorization": f"Bearer {self._api_key}"} if self._api_key else {}
        body: dict[str, Any] = {
            "model": self._model,
            "messages": messages,
            "temperature": self._settings.agent_llm_temperature,
            "max_tokens": self._settings.agent_llm_max_tokens,
        }
        max_retries = max(0, int(self._settings.agent_llm_max_retries))
        backoff_base = float(self._settings.agent_llm_backoff_base)
        backoff_max = float(self._settings.agent_llm_backoff_max)
        response: httpx.Response | None = None
        for attempt in range(max_retries + 1):
            try:
                response = await self._client.post(
                    f"{self._base_url}/chat/completions", json=body, headers=headers
                )
            except httpx.HTTPError:
                if attempt < max_retries:
                    await asyncio.sleep(min(backoff_base * (2 ** attempt), backoff_max))
                    continue
                raise
            if response.status_code in (429, 500, 502, 503, 504):
                if attempt < max_retries:
                    await asyncio.sleep(min(backoff_base * (2 ** attempt), backoff_max))
                    continue
            response.raise_for_status()
            break
        assert response is not None
        data: dict[str, Any] = response.json()
        usage = data.get("usage") or {}
        input_tokens = int(usage.get("prompt_tokens") or 0)
        output_tokens = int(usage.get("completion_tokens") or 0)
        cost = (
            input_tokens * self._settings.agent_llm_price_input
            + output_tokens * self._settings.agent_llm_price_output
        )
        text = self._extract_text(data)
        return LLMResult(
            text=text,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=cost,
            provider=self._model,
        )

    @staticmethod
    def _extract_text(data: dict[str, Any]) -> str:
        choices = data.get("choices")
        if not choices:
            raise RuntimeError("LLM response missing choices")
        first = choices[0]
        message = first.get("message") or {}
        return str(message.get("content") or "").strip()

    async def aclose(self) -> None:
        """Release the underlying HTTP client."""
        await self._client.aclose()
