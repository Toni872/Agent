"""Persistence schemas (SQLModel)."""

from datetime import UTC, datetime

from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    """Aware UTC timestamp for storage in the ``UTCDateTime`` column."""
    return datetime.now(UTC)


class MessageRow(SQLModel, table=True):
    """A redacted conversation turn, ready for retention policies."""

    __tablename__ = "messages"

    id: int | None = Field(default=None, primary_key=True)
    session_id: str = Field(index=True)
    role: str
    content: str
    escalated: bool = False
    intent: str = "conversation"
    guard: str | None = None
    action: str = "none"
    doubt_registered: bool = False
    stopped: bool = False
    retrieved_ids: str = "[]"
    latency_ms: int | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: float | None = None
    profile: str | None = None
    created_at: datetime = Field(default_factory=utcnow)


class SessionStateRow(SQLModel, table=True):
    """Serialized conversation state snapshot for session rehydration."""

    __tablename__ = "session_state"

    session_id: str = Field(primary_key=True)
    state_json: str = "{}"
    updated_at: datetime = Field(default_factory=utcnow)
