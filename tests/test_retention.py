"""Tests for persistence and retention."""

from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta

import pytest
from core.db import create_schema, load_messages, save_message
from core.models import MessageRow
from core.retention import delete_session, purge_expired
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession


@pytest.fixture
async def engine(tmp_path) -> AsyncIterator[AsyncEngine]:
    url = f"sqlite+aiosqlite:///{(tmp_path / 'test.db').as_posix()}"
    engine = create_async_engine(url)
    await create_schema(engine)
    yield engine
    await engine.dispose()


async def test_save_and_load(engine: AsyncEngine) -> None:
    await save_message(engine, "s1", "user", "hola")
    await save_message(engine, "s1", "assistant", "buenas")
    rows = await load_messages(engine, "s1")
    assert len(rows) == 2
    assert rows[0].role == "user"


async def test_delete_session_only_removes_target(engine: AsyncEngine) -> None:
    await save_message(engine, "s1", "user", "hola")
    await save_message(engine, "s2", "user", "hola")
    removed = await delete_session(engine, "s1")
    assert removed == 1
    assert await load_messages(engine, "s1") == []
    assert len(await load_messages(engine, "s2")) == 1


async def test_purge_expired_removes_only_old_rows(engine: AsyncEngine) -> None:
    old = datetime.now(UTC) - timedelta(days=120)
    async with AsyncSession(engine) as session:
        session.add(MessageRow(session_id="old", role="user", content="hola", created_at=old))
        session.add(MessageRow(session_id="new", role="user", content="hola"))
        await session.commit()
    removed = await purge_expired(engine, 90)
    assert removed == 1
    assert await load_messages(engine, "old") == []
    assert len(await load_messages(engine, "new")) == 1


async def test_purge_expired_rejects_negative_days(engine: AsyncEngine) -> None:
    with pytest.raises(ValueError):
        await purge_expired(engine, -1)
