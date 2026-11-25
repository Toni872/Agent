"""Async persistence layer: engine, schema creation and message queries."""

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlmodel import SQLModel, select
from sqlmodel.ext.asyncio.session import AsyncSession

from core.config import Settings
from core.models import MessageRow


def build_engine(settings: Settings) -> AsyncEngine:
    """Build an async SQLAlchemy engine from the configured database URL."""
    return create_async_engine(settings.database_url, echo=False)


async def create_schema(engine: AsyncEngine) -> None:
    """Create every table declared on ``SQLModel.metadata``."""
    async with engine.begin() as connection:
        await connection.run_sync(SQLModel.metadata.create_all)


async def get_session(engine: AsyncEngine) -> AsyncIterator[AsyncSession]:
    """Yield an async session scoped to a single request."""
    async with AsyncSession(engine) as session:
        yield session


async def save_message(
    engine: AsyncEngine, session_id: str, role: str, content: str, escalated: bool = False
) -> None:
    """Persist one redacted conversation turn."""
    async with AsyncSession(engine) as session:
        session.add(
            MessageRow(
                session_id=session_id, role=role, content=content, escalated=escalated
            )
        )
        await session.commit()


async def load_messages(engine: AsyncEngine, session_id: str) -> list[MessageRow]:
    """Return every stored turn for ``session_id``, oldest first."""
    async with AsyncSession(engine) as session:
        statement = select(MessageRow).where(MessageRow.session_id == session_id)
        result = await session.exec(statement)
        rows = list(result.all())
        rows.sort(key=lambda row: row.created_at)
        return rows
