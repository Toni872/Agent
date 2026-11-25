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
    created_at: datetime = Field(default_factory=utcnow)
