from pathlib import Path

import pytest
from core.api.main import create_app
from core.config import Settings
from core.db import save_message
from core.loader import load_profile
from core.models import MessageRow, SessionStateRow
from core.session import SqliteSessionStore
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession


@pytest.fixture
def app(tmp_path: Path, encryption_key: str) -> FastAPI:
    settings = Settings(
        agent_basic_auth_user="op",
        agent_basic_auth_password="secret",
        database_url=f"sqlite+aiosqlite:///{(tmp_path / 'leads.db').as_posix()}",
        agent_llm_api_key=None,
        agent_llm_base_url=None,
        agent_llm_model=None,
        agent_encryption_key=encryption_key,
    )
    return create_app(load_profile("script9"), settings=settings)


def _auth() -> tuple[str, str]:
    return "op", "secret"


async def test_leads_require_operator_auth(app: FastAPI) -> None:
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/leads")

    assert response.status_code == 401


async def test_leads_show_captured_contact_and_redacted_message(app: FastAPI) -> None:
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            first = await client.post(
                "/chat",
                json={"session_id": "lead-1", "message": "Hola, me llamo Ana"},
                auth=_auth(),
            )
            handoff = await client.post(
                "/chat",
                json={"session_id": "lead-1", "message": "Quiero hablar con una persona"},
                auth=_auth(),
            )
            contact = await client.post(
                "/chat",
                json={"session_id": "lead-1", "message": "ana@example.com y 612 345 678"},
                auth=_auth(),
            )
            response = await client.get("/leads", auth=_auth())

        assert first.status_code == 200
        assert handoff.status_code == 200
        assert handoff.json()["reply"] == app.state.profile.content.handoff_message
        assert contact.status_code == 200
        assert contact.json()["reply"] == app.state.profile.content.contact_received_reply
        assert response.status_code == 200
        assert response.headers["cache-control"] == "private, no-store"
        items = response.json()["items"]
        assert len(items) == 1
        assert items[0]["session_id"] == "lead-1"
        assert items[0]["status"] == "handoff"
        assert items[0]["contact_capture_status"] == "captured"
        assert items[0]["name"] == "Ana"
        assert items[0]["email"] == "ana@example.com"
        assert items[0]["phone"] == "+34612345678"
        assert "<email>" in items[0]["last_message"]
        assert "<phone>" in items[0]["last_message"]

        state = await app.state.session_store.get("lead-1")
        assert state.lead.email == "ana@example.com"
        assert state.lead.phone == "+34612345678"
        assert state.contact_capture_status == "captured"
        restored = await SqliteSessionStore(
            app.state.db_engine, app.state.state_cipher
        ).get("lead-1")
        assert restored.lead.email == "ana@example.com"
        assert restored.lead.phone == "+34612345678"
        assert restored.contact_capture_status == "captured"
        async with AsyncSession(app.state.db_engine) as session:
            stored_state = await session.get(SessionStateRow, "lead-1")
            stored_messages = list((await session.exec(
                select(MessageRow).where(MessageRow.session_id == "lead-1")
            )).all())
        assert stored_state is not None
        assert stored_state.state_json.startswith("enc:v1:")
        assert "ana@example.com" not in stored_state.state_json
        assert "+34612345678" not in stored_state.state_json
        assert all("Ana" not in message.content for message in stored_messages)

        async with AsyncSession(app.state.db_engine) as session:
            session.add(SessionStateRow(session_id="other-profile", state_json='{"lead":{"name":"Other"}}'))
            await session.commit()
        await save_message(
            app.state.db_engine,
            "other-profile",
            "user",
            "Other profile lead",
            profile="demo",
        )
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/leads", auth=_auth())
        assert [item["session_id"] for item in response.json()["items"]] == ["lead-1"]


async def test_contact_can_be_declined_without_saving_it(app: FastAPI) -> None:
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            await client.post(
                "/chat",
                json={"session_id": "lead-declined", "message": "Quiero hablar con una persona"},
                auth=_auth(),
            )
            response = await client.post(
                "/chat",
                json={"session_id": "lead-declined", "message": "Prefiero no compartirlo"},
                auth=_auth(),
            )
            after_decline = await client.post(
                "/chat",
                json={"session_id": "lead-declined", "message": "ana@example.com"},
                auth=_auth(),
            )
            inbox = await client.get("/leads", auth=_auth())

    assert response.status_code == 200
    assert response.json()["reply"] == app.state.profile.content.contact_declined_reply
    assert after_decline.status_code == 200
    item = next(item for item in inbox.json()["items"] if item["session_id"] == "lead-declined")
    assert item["contact_capture_status"] == "declined"
    assert item["email"] is None
    assert item["phone"] is None


async def test_sensitive_handoff_does_not_request_contact_until_accepted(app: FastAPI) -> None:
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            await client.post(
                "/chat",
                json={"session_id": "sensitive-handoff", "message": "Tengo problemas de dinero"},
                auth=_auth(),
            )
            state = await app.state.session_store.get("sensitive-handoff")
            assert state.contact_capture_status == "not_requested"

            accepted = await client.post(
                "/chat",
                json={"session_id": "sensitive-handoff", "message": "Sí"},
                auth=_auth(),
            )
            assert accepted.json()["reply"] == app.state.profile.content.handoff_message
            assert state.contact_capture_status == "awaiting"


async def test_lead_name_is_captured_when_sent_with_contact(app: FastAPI) -> None:
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            await client.post(
                "/chat",
                json={"session_id": "lead-name", "message": "Quiero hablar con una persona"},
                auth=_auth(),
            )
            contact = await client.post(
                "/chat",
                json={
                    "session_id": "lead-name",
                    "message": "Me llamo Ana Pérez, mi email es ana@example.com",
                },
                auth=_auth(),
            )
            inbox = await client.get("/leads", auth=_auth())

    assert contact.status_code == 200
    item = next(item for item in inbox.json()["items"] if item["session_id"] == "lead-name")
    assert item["name"] == "Ana Pérez"
    assert item["email"] == "ana@example.com"


async def test_lead_name_stops_before_contact_connectors(app: FastAPI) -> None:
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            await client.post(
                "/chat",
                json={"session_id": "lead-name-no-comma", "message": "Quiero hablar con una persona"},
                auth=_auth(),
            )
            contact = await client.post(
                "/chat",
                json={
                    "session_id": "lead-name-no-comma",
                    "message": "Me llamo Ana Pérez y mi email es ana@example.com",
                },
                auth=_auth(),
            )
            inbox = await client.get("/leads", auth=_auth())

    assert contact.status_code == 200
    item = next(
        item for item in inbox.json()["items"] if item["session_id"] == "lead-name-no-comma"
    )
    assert item["name"] == "Ana Pérez"
    assert item["email"] == "ana@example.com"
