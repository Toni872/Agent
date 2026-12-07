"""FastAPI application factory."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from core.agent import ConversationEngine
from core.config import Settings, get_settings
from core.db import build_engine, create_schema, protect_persisted_contact_data
from core.encryption import StateCipher
from core.llm import OpenAICompatProvider
from core.profile import Profile
from core.session import SqliteSessionStore
from core.whatsapp import WhatsAppClient


def create_app(profile: Profile, settings: Settings | None = None) -> FastAPI:
    """Build the ASGI app for a single profile (one deployment per profile)."""
    resolved = settings or get_settings()
    if not resolved.agent_encryption_key:
        raise ValueError("AGENT_ENCRYPTION_KEY is required to persist conversation and contact data")
    cipher = StateCipher(resolved.agent_encryption_key)
    db_engine = build_engine(resolved)
    session_store = SqliteSessionStore(db_engine, cipher)
    llm = OpenAICompatProvider.from_settings(resolved)
    engine = ConversationEngine(profile, store=session_store, settings=resolved, llm=llm)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        try:
            await create_schema(db_engine)
            await protect_persisted_contact_data(db_engine, cipher)
            yield
        finally:
            await db_engine.dispose()

    app = FastAPI(title=profile.content.product_name, version="0.1.0", lifespan=lifespan)
    app.state.engine = engine
    app.state.profile = profile
    app.state.settings = resolved
    app.state.state_cipher = cipher
    app.state.db_engine = db_engine
    app.state.session_store = session_store
    app.state.whatsapp = WhatsAppClient.from_settings(resolved)

    from core.api.routers import chat, health, leads, metrics, whatsapp

    app.include_router(health.router)
    app.include_router(chat.router)
    app.include_router(leads.router)
    app.include_router(metrics.router)
    app.include_router(whatsapp.router)

    static_dir = Path(__file__).parent / "static"
    if static_dir.exists():
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
    return app
