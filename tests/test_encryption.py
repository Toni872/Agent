import json

import pytest
from core.db import create_schema, is_do_not_contact, protect_persisted_contact_data
from core.encryption import StateCipher
from core.models import DoNotContactRow, MessageRow, SessionStateRow
from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession


def test_state_cipher_authenticates_encrypted_state(encryption_key: str) -> None:
    cipher = StateCipher(encryption_key)
    encrypted = cipher.encrypt_state_json('{"lead":{"email":"lead@example.invalid"}}')

    assert encrypted.startswith("enc:v1:")
    assert "lead@example.invalid" not in encrypted
    assert cipher.decrypt_state_json(encrypted) == '{"lead":{"email":"lead@example.invalid"}}'
    with pytest.raises(ValueError, match="Could not decrypt"):
        StateCipher("MDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDA=").decrypt_state_json(
            encrypted
        )


async def test_migration_encrypts_state_redacts_names_and_hashes_dnc(
    tmp_path, encryption_key: str
) -> None:
    engine = create_async_engine(f"sqlite+aiosqlite:///{(tmp_path / 'migration.db').as_posix()}")
    await create_schema(engine)
    state_data = {"session_id": "legacy", "lead": {"name": "Ana", "email": "ana@example.invalid"}}
    async with AsyncSession(engine) as session:
        session.add(
            SessionStateRow(session_id="legacy", state_json=json.dumps(state_data))
        )
        session.add(
            MessageRow(session_id="legacy", role="user", content="Soy Ana y mi correo es <email>")
        )
        session.add(
            DoNotContactRow(
                contact_key="email:ana@example.invalid",
                source_session_id="legacy",
            )
        )
        await session.commit()

    cipher = StateCipher(encryption_key)
    await protect_persisted_contact_data(engine, cipher)
    async with AsyncSession(engine) as session:
        stored_state = await session.get(SessionStateRow, "legacy")
        stored_message = (await session.exec(
            select(MessageRow).where(MessageRow.session_id == "legacy")
        )).one()
        stored_dnc = (await session.exec(select(DoNotContactRow))).one()

    assert stored_state is not None
    assert stored_state.state_json.startswith("enc:v1:")
    assert "ana@example.invalid" not in stored_state.state_json
    assert stored_message.content == "Soy <name> y mi correo es <email>"
    assert stored_dnc.contact_key.startswith("hmac:v1:")
    assert "ana@example.invalid" not in stored_dnc.contact_key
    assert await is_do_not_contact(engine, cipher.hash_contact_key("email:ana@example.invalid"))
    await engine.dispose()
