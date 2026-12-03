import pytest
from core.api.main import create_app
from core.config import Settings
from core.loader import load_profile
from httpx import ASGITransport, AsyncClient


@pytest.fixture
def settings(tmp_path, encryption_key: str):
    return Settings(
        agent_basic_auth_user="op",
        agent_basic_auth_password="secret",
        database_url=f"sqlite+aiosqlite:///{(tmp_path / 'dnc.db').as_posix()}",
        agent_encryption_key=encryption_key,
    )


async def test_stop_persists_do_not_contact_across_sessions(settings) -> None:
    app = create_app(load_profile("demo"), settings=settings)
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            auth = ("op", "secret")
            r1 = await client.post(
                "/chat",
                json={"session_id": "s1", "message": "Para, no me contactes más. Mi email es test@example.com"},
                auth=auth,
            )
            assert r1.status_code == 200
            assert r1.json()["stopped"] is True
            r2 = await client.post(
                "/chat",
                json={"session_id": "s2", "message": "Hola, soy test@example.com"},
                auth=auth,
            )
            assert r2.status_code == 200
            body = r2.json()
            assert body["stopped"] is True
            assert body["guard"] == "do_not_contact"
