"""Application settings loaded from ``AGENT_*`` environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the agent core.

    Every product-specific variable uses the ``AGENT_`` prefix. The database
    URL keeps the conventional, unpredicated ``DATABASE_URL`` name.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Persistence.
    database_url: str = "sqlite+aiosqlite:///./agent.db"

    # Profile to serve (one deployment per profile).
    agent_profile: str = "demo"

    # Optional LLM provider (OpenAI-compatible). Disabled when the model is empty.
    agent_llm_base_url: str | None = None
    agent_llm_api_key: str | None = None
    agent_llm_model: str | None = None
    agent_llm_temperature: float = 0.2
    agent_llm_max_tokens: int = 512
    agent_llm_max_retries: int = 2
    agent_llm_backoff_base: float = 1.0
    agent_llm_backoff_max: float = 8.0
    agent_llm_price_input: float = 0.0
    agent_llm_price_output: float = 0.0

    # Operator access (fail-closed when unset).
    agent_basic_auth_user: str | None = None
    agent_basic_auth_password: str | None = None
    agent_operators: str = ""

    # Retention and backup.
    agent_retention_days: int = 90
    agent_encryption_key: str | None = None

    # Pilot operability / budget guardrails (fail-closed/alerting support).
    agent_max_cost_per_conversation_usd: float = 0.0  # 0 = disabled
    agent_max_input_tokens_per_conversation: int = 0  # 0 = disabled
    agent_max_output_tokens_per_conversation: int = 0  # 0 = disabled
    agent_alert_latency_ms_p95: int = 3000
    agent_alert_error_rate: float = 0.2
    agent_alert_doubt_rate: float = 0.3

    # Product surface.
    agent_public_demo: bool = False
    agent_domain: str = "localhost"

    # WhatsApp channel (Meta Cloud API). Off when token/phone_id are empty.
    agent_whatsapp_token: str | None = None
    agent_whatsapp_phone_id: str | None = None
    agent_whatsapp_verify_token: str | None = None
    agent_whatsapp_api_version: str = "v21.0"

    @property
    def operators(self) -> set[str]:
        """Comma-separated operator identifiers parsed into a set."""
        return {item.strip() for item in self.agent_operators.split(",") if item.strip()}

    @property
    def llm_enabled(self) -> bool:
        """Whether an LLM provider is fully configured."""
        return bool(self.agent_llm_model and self.agent_llm_base_url)


@lru_cache
def get_settings() -> Settings:
    """Return a process-wide cached :class:`Settings` instance."""
    return Settings()
