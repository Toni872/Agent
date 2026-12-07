"""Async persistence layer: engine, schema creation and message queries."""

import json
from collections.abc import AsyncIterator
from typing import Any

from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlmodel import SQLModel, select
from sqlmodel.ext.asyncio.session import AsyncSession

from core.config import Settings
from core.encryption import StateCipher
from core.models import DoNotContactRow, MessageRow, SessionStateRow
from core.redaction import redact


def normalize_database_url(url: str) -> tuple[str, dict[str, Any]]:
    """Map a hosted Postgres URL to the asyncpg dialect.

    Neon (and Heroku) hand out ``postgresql://.?sslmode=require``, which SQLAlchemy
    would route to psycopg2. asyncpg does not understand ``sslmode`` or
    ``channel_binding``, so those are dropped and SSL is enabled explicitly. Neon's
    ``-pooler`` host runs PgBouncer in transaction mode, which forbids cached
    prepared statements, so both caches are disabled.
    """
    if url.startswith("postgres://"):
        url = "postgresql+asyncpg://" + url[len("postgres://") :]
    elif url.startswith("postgresql://"):
        url = "postgresql+asyncpg://" + url[len("postgresql://") :]
    if not url.startswith("postgresql+asyncpg://"):
        return url, {}
    parsed = make_url(url)
    query = {
        key: value
        for key, value in parsed.query.items()
        if key not in {"sslmode", "channel_binding", "ssl", "prepared_statement_cache_size"}
    }
    query["prepared_statement_cache_size"] = "0"
    normalized = parsed.set(query=query).render_as_string(hide_password=False)
    return normalized, {"ssl": True, "statement_cache_size": 0, "timeout": 10}


def build_engine(settings: Settings) -> AsyncEngine:
    """Build an async SQLAlchemy engine from the configured database URL."""
    url, connect_args = normalize_database_url(settings.database_url)
    return create_async_engine(url, echo=False, pool_pre_ping=True, connect_args=connect_args)


async def create_schema(engine: AsyncEngine) -> None:
    """Create every table declared on ``SQLModel.metadata``."""
    async with engine.begin() as connection:
        await connection.run_sync(SQLModel.metadata.create_all)
        # The column backfill below is SQLite-only (PRAGMA + ALTER TABLE). Postgres
        # creates the full schema through ``create_all`` and needs no migration.
        if engine.dialect.name == "sqlite":
            await _ensure_message_columns(connection)


async def protect_persisted_contact_data(engine: AsyncEngine, cipher: StateCipher) -> None:
    """Encrypt legacy session snapshots and hash legacy do-not-contact identifiers."""
    async with AsyncSession(engine) as session:
        state_result = await session.exec(select(SessionStateRow))
        state_rows = list(state_result.all())
        for state_row in state_rows:
            plaintext = cipher.decrypt_state_json(state_row.state_json)
            if not cipher.is_encrypted_state(state_row.state_json):
                try:
                    state_data = json.loads(plaintext)
                except json.JSONDecodeError:
                    state_data = {}
                lead = state_data.get("lead") if isinstance(state_data, dict) else None
                name = lead.get("name") if isinstance(lead, dict) else None
                if isinstance(name, str) and name:
                    message_result = await session.exec(
                        select(MessageRow).where(MessageRow.session_id == state_row.session_id)
                    )
                    for message_row in message_result.all():
                        message_row.content = redact(
                            message_row.content, sensitive_values=(name,)
                        )
                state_row.state_json = cipher.encrypt_state_json(plaintext)

        dnc_result = await session.exec(select(DoNotContactRow))
        for dnc_row in dnc_result.all():
            if not cipher.is_hashed_contact_key(dnc_row.contact_key):
                dnc_row.contact_key = cipher.hash_contact_key(dnc_row.contact_key)
        await session.commit()


async def _ensure_message_columns(connection) -> None:  # type: ignore[no-untyped-def]
    """Best-effort SQLite migration for audit fields on existing DBs."""
    rows = await connection.execute(text("PRAGMA table_info(messages)"))
    existing = {row[1] for row in rows}
    columns = {
        "intent": "ALTER TABLE messages ADD COLUMN intent VARCHAR NOT NULL DEFAULT 'conversation'",
        "guard": "ALTER TABLE messages ADD COLUMN guard VARCHAR",
        "action": "ALTER TABLE messages ADD COLUMN action VARCHAR NOT NULL DEFAULT 'none'",
        "doubt_registered": "ALTER TABLE messages ADD COLUMN doubt_registered BOOLEAN NOT NULL DEFAULT 0",
        "stopped": "ALTER TABLE messages ADD COLUMN stopped BOOLEAN NOT NULL DEFAULT 0",
        "retrieved_ids": "ALTER TABLE messages ADD COLUMN retrieved_ids VARCHAR NOT NULL DEFAULT '[]'",
        "latency_ms": "ALTER TABLE messages ADD COLUMN latency_ms INTEGER",
        "input_tokens": "ALTER TABLE messages ADD COLUMN input_tokens INTEGER",
        "output_tokens": "ALTER TABLE messages ADD COLUMN output_tokens INTEGER",
        "cost_usd": "ALTER TABLE messages ADD COLUMN cost_usd FLOAT",
        "profile": "ALTER TABLE messages ADD COLUMN profile VARCHAR",
    }
    for name, ddl in columns.items():
        if name not in existing:
            await connection.execute(text(ddl))


async def get_session(engine: AsyncEngine) -> AsyncIterator[AsyncSession]:
    """Yield an async session scoped to a single request."""
    async with AsyncSession(engine) as session:
        yield session


async def save_message(
    engine: AsyncEngine,
    session_id: str,
    role: str,
    content: str,
    *,
    escalated: bool = False,
    intent: str = "conversation",
    guard: str | None = None,
    action: str = "none",
    doubt_registered: bool = False,
    stopped: bool = False,
    retrieved_ids: str = "[]",
    latency_ms: int | None = None,
    input_tokens: int | None = None,
    output_tokens: int | None = None,
    cost_usd: float | None = None,
    profile: str | None = None,
) -> None:
    """Persist one redacted conversation turn with audit metadata."""
    async with AsyncSession(engine) as session:
        session.add(
            MessageRow(
                session_id=session_id,
                role=role,
                content=content,
                escalated=escalated,
                intent=intent,
                guard=guard,
                action=action,
                doubt_registered=doubt_registered,
                stopped=stopped,
                retrieved_ids=retrieved_ids,
                latency_ms=latency_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost_usd=cost_usd,
                profile=profile,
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

async def save_session_state(engine: AsyncEngine, session_id: str, state_json: str) -> None:
    """Upsert a serialized session state snapshot."""
    async with AsyncSession(engine) as session:
        row = await session.get(SessionStateRow, session_id)
        if row is None:
            row = SessionStateRow(session_id=session_id, state_json=state_json)
            session.add(row)
        else:
            row.state_json = state_json
            row.updated_at = MessageRow.__table__.c.created_at.default.arg() if False else row.updated_at
        from core.models import utcnow
        row.updated_at = utcnow()
        await session.commit()


async def load_session_state(engine: AsyncEngine, session_id: str) -> str | None:
    """Load a serialized session state snapshot if present."""
    async with AsyncSession(engine) as session:
        row = await session.get(SessionStateRow, session_id)
        return row.state_json if row else None


async def upsert_do_not_contact(
    engine: AsyncEngine,
    *,
    contact_key: str,
    reason: str,
    source_session_id: str | None,
    profile: str | None,
) -> None:
    from core.models import utcnow
    async with AsyncSession(engine) as session:
        stmt = select(DoNotContactRow).where(DoNotContactRow.contact_key == contact_key)
        row = (await session.exec(stmt)).first()
        if row is None:
            session.add(DoNotContactRow(
                contact_key=contact_key, reason=reason, source_session_id=source_session_id,
                profile=profile, active=True,
            ))
        else:
            row.active = True
            row.reason = reason
            row.source_session_id = source_session_id
            row.profile = profile
            row.updated_at = utcnow()
        await session.commit()


async def is_do_not_contact(engine: AsyncEngine, contact_key: str) -> bool:
    async with AsyncSession(engine) as session:
        stmt = select(DoNotContactRow).where(DoNotContactRow.contact_key == contact_key, DoNotContactRow.active == True)  # noqa: E712
        row = (await session.exec(stmt)).first()
        return row is not None
