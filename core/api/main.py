"""FastAPI application factory."""

from fastapi import FastAPI

from core.agent import ConversationEngine
from core.config import Settings, get_settings
from core.profile import Profile


def create_app(profile: Profile, settings: Settings | None = None) -> FastAPI:
    """Build the ASGI app for a single profile (one deployment per profile)."""
    resolved = settings or get_settings()
    engine = ConversationEngine(profile)

    app = FastAPI(title=profile.content.product_name, version="0.1.0")
    app.state.engine = engine
    app.state.profile = profile
    app.state.settings = resolved

    from core.api.routers import chat, health

    app.include_router(health.router)
    app.include_router(chat.router)
    return app
