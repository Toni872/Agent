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


class DoNotContactRow(SQLModel, table=True):
    """Persistent cross-channel do-not-contact registry."""

    __tablename__ = "do_not_contact"

    id: int | None = Field(default=None, primary_key=True)
    contact_key: str = Field(index=True, unique=True)
    reason: str = "stop"
    source_session_id: str | None = Field(default=None, index=True)
    profile: str | None = Field(default=None, index=True)
    active: bool = True
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)
