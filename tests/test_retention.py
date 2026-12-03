"""Tests for persistence and retention."""

from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta

import pytest
from core.agent import ConversationEngine
from core.audit_export import _row_dict
from core.db import create_schema, load_messages, save_message
from core.encryption import StateCipher
from core.loader import load_profile
from core.models import MessageRow, SessionStateRow
from core.retention import delete_session, purge_expired
from core.session import SqliteSessionStore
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
    await save_message(
        engine,
        "s1",
        "user",
        "hola",
        intent="greeting",
        guard=None,
        action="reply",
        doubt_registered=False,
        stopped=False,
        retrieved_ids='["CAL-01"]',
        latency_ms=12,
        profile="demo",
    )
    await save_message(engine, "s1", "assistant", "buenas", intent="greeting", action="reply")
    rows = await load_messages(engine, "s1")
    assert len(rows) == 2
    assert rows[0].role == "user"
    assert rows[0].intent == "greeting"
    assert rows[0].action == "reply"
    assert rows[0].retrieved_ids == '["CAL-01"]'
    assert rows[0].latency_ms == 12
    assert rows[0].profile == "demo"


async def test_delete_session_only_removes_target(engine: AsyncEngine) -> None:
    await save_message(engine, "s1", "user", "hola")
    await save_message(engine, "s2", "user", "hola")
    async with AsyncSession(engine) as session:
        session.add(SessionStateRow(session_id="s1", state_json='{"lead":{"email":"a@example.com"}}'))
        session.add(SessionStateRow(session_id="s2", state_json='{"lead":{"email":"b@example.com"}}'))
        await session.commit()
    removed = await delete_session(engine, "s1")
    assert removed == 1
    assert await load_messages(engine, "s1") == []
    assert len(await load_messages(engine, "s2")) == 1
    async with AsyncSession(engine) as session:
        assert await session.get(SessionStateRow, "s1") is None
        assert await session.get(SessionStateRow, "s2") is not None


async def test_purge_expired_removes_only_old_rows(engine: AsyncEngine) -> None:
    now = datetime.now(UTC)
    old = now - timedelta(days=120)
    async with AsyncSession(engine) as session:
        session.add(MessageRow(session_id="old", role="user", content="hola", created_at=old))
        session.add(MessageRow(session_id="new", role="user", content="hola"))
        session.add(SessionStateRow(session_id="old", state_json="{}", updated_at=old))
        session.add(SessionStateRow(session_id="new", state_json="{}", updated_at=now))
        await session.commit()
    removed = await purge_expired(engine, 90, now=now)
    assert removed == 1
    assert await load_messages(engine, "old") == []
    assert len(await load_messages(engine, "new")) == 1
    async with AsyncSession(engine) as session:
        assert await session.get(SessionStateRow, "old") is None
        assert await session.get(SessionStateRow, "new") is not None


async def test_purge_expired_rejects_negative_days(engine: AsyncEngine) -> None:
    with pytest.raises(ValueError):
        await purge_expired(engine, -1)

async def test_sqlite_session_store_persists_audit_metadata(
    engine: AsyncEngine, state_cipher: StateCipher
) -> None:
    store = SqliteSessionStore(engine, state_cipher)
    agent = ConversationEngine(load_profile("demo"), store=store)
    reply = await agent.handle("audit-s1", "Hola, quiero informarme")
    assert reply.text

    rows = await load_messages(engine, "audit-s1")
    assert len(rows) >= 2
    assistant = [r for r in rows if r.role == "assistant"][-1]
    assert assistant.profile == "demo"
    assert assistant.intent
    assert assistant.action
    assert assistant.latency_ms is None or assistant.latency_ms >= 0
    export_row = _row_dict(assistant)
    assert export_row["session_id"] == "audit-s1"
    assert "content" in export_row

async def test_sqlite_session_store_rehydrates_from_db(
    engine: AsyncEngine, state_cipher: StateCipher
) -> None:
    store = SqliteSessionStore(engine, state_cipher)
    agent = ConversationEngine(load_profile("demo"), store=store)
    await agent.handle("rehydrate-s1", "Hola")
    await agent.handle("rehydrate-s1", "quiero hablar con una persona")

    fresh_store = SqliteSessionStore(engine, state_cipher)
    state = await fresh_store.get("rehydrate-s1")
    assert len(state.turns) >= 4
    assert state.escalated is True
    assert state.handoff_fired is True


async def test_sqlite_session_store_rehydrates_full_state(
    engine: AsyncEngine, state_cipher: StateCipher
) -> None:
    store = SqliteSessionStore(engine, state_cipher)
    agent = ConversationEngine(load_profile("demo"), store=store)
    session_id = "rehydrate-full"
    await agent.handle(session_id, "Hola, me llamo Ana")
    await agent.handle(session_id, "Quiero mejorar mi empleabilidad")
    # capture in-memory state
    state = await store.get(session_id)
    state.call_proposal_count = 2
    state.turns_since_call = 3
    state.follow_up_index = 2
    state.call_question_index = 1
    state.asked_cal = ["CAL-01", "CAL-02"]
    state.pending_qualification = "CAL-03"
    state.qualification_answers = [("CAL-01", "mejorar")]
    state.doubt_messages = ["duda"]
    state.lead.objective = "mejorar"
    state.lead.name = "Ana"
    await store.save_state(session_id)

    fresh = SqliteSessionStore(engine, state_cipher)
    restored = await fresh.get(session_id)
    assert restored.call_proposal_count == 2
    assert restored.turns_since_call == 3
    assert restored.follow_up_index == 2
    assert restored.call_question_index == 1
    assert restored.asked_cal == ["CAL-01", "CAL-02"]
    assert restored.pending_qualification == "CAL-03"
    assert restored.qualification_answers == [("CAL-01", "mejorar")]
    assert restored.doubt_messages == ["duda"]
    assert restored.lead.objective == "mejorar"
    assert restored.lead.name == "Ana"
