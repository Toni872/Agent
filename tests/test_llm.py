"""Tests for the optional LLM layer."""

from core.config import Settings
from core.llm import NoopLLM, OpenAICompatProvider


async def test_noop_returns_context() -> None:
    llm = NoopLLM()
    result = await llm.complete("sys", "user", "contexto recuperado")
    assert result.text == "contexto recuperado"
    assert result.provider == "noop"


def test_provider_requires_full_config() -> None:
    settings = Settings(agent_llm_base_url=None, agent_llm_model=None, agent_llm_api_key=None)
    assert OpenAICompatProvider.from_settings(settings) is None


def test_provider_builds_when_configured() -> None:
    settings = Settings(
        agent_llm_base_url="http://localhost:1",
        agent_llm_model="test-model",
        agent_llm_api_key="test-key",
    )
    provider = OpenAICompatProvider.from_settings(settings)
    assert provider is not None


def test_llm_enabled_flag() -> None:
    assert Settings(agent_llm_base_url=None, agent_llm_model=None).llm_enabled is False
    assert Settings(agent_llm_base_url="http://x", agent_llm_model="m").llm_enabled is True
