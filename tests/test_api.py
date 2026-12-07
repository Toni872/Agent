"""Tests for the FastAPI surface."""

import pytest
from core.api.main import create_app
from core.config import Settings
from core.loader import load_profile
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient


@pytest.fixture
def settings(tmp_path, encryption_key: str) -> Settings:
    return Settings(
        agent_basic_auth_user="op",
        agent_basic_auth_password="secret",
        database_url=f"sqlite+aiosqlite:///{(tmp_path / 'api.db').as_posix()}",
        agent_encryption_key=encryption_key,
    )


@pytest.fixture
def app(settings: Settings) -> FastAPI:
    return create_app(load_profile("demo"), settings=settings)


async def test_health(app: FastAPI) -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def _auth() -> tuple[str, str]:
    return ("op", "secret")


async def test_chat_requires_auth_when_unconfigured() -> None:
    # Explicit None keeps the test independent of a developer's local .env.
    app = create_app(
        load_profile("demo"),
        settings=Settings(
            agent_basic_auth_user=None,
            agent_basic_auth_password=None,
            agent_encryption_key="MDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDA=",
        ),
    )
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/chat", json={"session_id": "s", "message": "hola"})
    assert response.status_code == 503


def test_api_requires_encryption_key() -> None:
    with pytest.raises(ValueError, match="AGENT_ENCRYPTION_KEY is required"):
        create_app(
            load_profile("demo"),
            settings=Settings(
                agent_encryption_key=None,
                agent_basic_auth_user="op",
                agent_basic_auth_password="secret",
            ),
        )


async def test_chat_rejects_invalid_auth(app: FastAPI) -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/chat",
            json={"session_id": "s", "message": "hola"},
            auth=("op", "wrong"),
        )
    assert response.status_code == 401


async def test_chat_price_guard(app: FastAPI) -> None:
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post(
                "/chat",
                json={"session_id": "api1", "message": "¿cuánto cuesta el curso?"},
                auth=_auth(),
            )
    assert response.status_code == 200
    body = response.json()
    assert body["guard"] == "price"
    assert body["escalated"] is False


async def test_chat_human_request_escalates(app: FastAPI) -> None:
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post(
                "/chat",
                json={"session_id": "api2", "message": "quiero hablar con una persona"},
                auth=_auth(),
            )
    assert response.status_code == 200
    assert response.json()["escalated"] is True


async def test_metrics_requires_auth_and_reports(app: FastAPI) -> None:
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            r_unauth = await client.get("/metrics")
            assert r_unauth.status_code == 401
            await client.post("/chat", json={"session_id": "m1", "message": "hola"}, auth=_auth())
            resp = await client.get("/metrics", auth=_auth())
    assert resp.status_code == 200
    body = resp.json()
    assert body["assistant_turns"] >= 1
    assert "cost_usd" in body
    assert "alerts" in body


async def test_chat_public_demo_skips_auth(tmp_path, encryption_key: str) -> None:
    app = create_app(
        load_profile("demo"),
        settings=Settings(
            agent_public_demo=True,
            agent_basic_auth_user=None,
            agent_basic_auth_password=None,
            database_url=f"sqlite+aiosqlite:///{(tmp_path / 'pub.db').as_posix()}",
            agent_encryption_key=encryption_key,
        ),
    )
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post("/chat", json={"session_id": "s", "message": "hola"})
    assert response.status_code == 200
    assert "reply" in response.json()


async def test_serves_static_frontend(app: FastAPI) -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Demo privada" in response.text
