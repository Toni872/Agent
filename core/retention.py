"""Retention and deletion for stored conversation data."""

from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncEngine
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from core.models import MessageRow, SessionStateRow


async def purge_expired(
    engine: AsyncEngine, retention_days: int, *, now: datetime | None = None
) -> int:
    """Delete expired message and session-state rows; return the number of messages removed."""
    if retention_days < 0:
        raise ValueError("retention_days must be non-negative")
    reference = now or datetime.now(UTC)
    cutoff = reference - timedelta(days=retention_days)
    async with AsyncSession(engine) as session:
        statement = select(MessageRow).where(MessageRow.created_at < cutoff)
        result = await session.exec(statement)
        rows = list(result.all())
        for row in rows:
            await session.delete(row)
        states_result = await session.exec(
            select(SessionStateRow).where(SessionStateRow.updated_at < cutoff)
        )
        for state in states_result.all():
            await session.delete(state)
        await session.commit()
        return len(rows)


async def delete_session(engine: AsyncEngine, session_id: str) -> int:
    """Delete every message belonging to ``session_id`` and return the count."""
    async with AsyncSession(engine) as session:
        statement = select(MessageRow).where(MessageRow.session_id == session_id)
        result = await session.exec(statement)
        rows = list(result.all())
        for row in rows:
            await session.delete(row)
        state = await session.get(SessionStateRow, session_id)
        if state is not None:
            await session.delete(state)
        await session.commit()
        return len(rows)
