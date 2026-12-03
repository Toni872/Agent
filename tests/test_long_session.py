from pathlib import Path

from core.agent import ConversationEngine
from core.config import Settings
from core.db import build_engine, create_schema
from core.encryption import StateCipher
from core.loader import load_profile
from core.session import SqliteSessionStore
from sqlalchemy.ext.asyncio import AsyncEngine

PROFILE = load_profile("demo")


async def _make_store(
    tmp_path: Path, encryption_key: str
) -> tuple[SqliteSessionStore, AsyncEngine]:
    settings = Settings(
        database_url=f"sqlite+aiosqlite:///{(tmp_path / 'long.db').as_posix()}",
        agent_encryption_key=encryption_key,
    )
    db = build_engine(settings)
    await create_schema(db)
    return SqliteSessionStore(db, StateCipher(encryption_key)), db


async def test_twenty_turns_persist_name_and_turns(tmp_path: Path, encryption_key: str) -> None:
    store, db = await _make_store(tmp_path, encryption_key)
    try:
        engine = ConversationEngine(PROFILE, store=store)
        sid = "s-long"
        await engine.handle(sid, "Hola, me llamo Ana")
        for i in range(19):
            await engine.handle(sid, f"¿Qué cursos tenéis? {i}")

        state = await store.get(sid)
        assert len(state.turns) == 40  # 20 user + 20 assistant
        assert state.lead.name == "Ana"
        assert state.conversation_status == "active"
    finally:
        await db.dispose()


async def test_model_switch_rehydrates_and_keeps_the_thread(
    tmp_path: Path, encryption_key: str
) -> None:
    store, db = await _make_store(tmp_path, encryption_key)
    try:
        engine = ConversationEngine(PROFILE, store=store)
        sid = "s-switch"
        await engine.handle(sid, "Hola, me llamo Ana")
        await engine.handle(sid, "Regulín")
        await engine.handle(sid, "¿Qué cursos tenéis?")

        # "Cambio de modelo": fresh engine + fresh store object over the same DB.
        store2 = SqliteSessionStore(db, StateCipher(encryption_key))
        engine2 = ConversationEngine(PROFILE, store=store2)
        state2 = await engine2.store.get(sid)
        assert state2.lead.name == "Ana"
        assert state2.lead.emotional_state == "neutral"
        assert len(state2.turns) == 6  # 3 user + 3 assistant

        # The rehydrated engine continues without restarting from the greeting.
        reply = await engine2.handle(sid, "¿Qué modalidades tenéis?")
        assert reply.text != PROFILE.content.greeting
        assert not reply.escalated
    finally:
        await db.dispose()
