"""WhatsApp Cloud API channel adapter.

Receives Meta webhook payloads and sends replies through the WhatsApp Cloud API
(``graph.facebook.com``). No third-party dependency: plain ``httpx``.
"""

from dataclasses import dataclass
from typing import Any

import httpx

from core.config import Settings

META_GRAPH = "https://graph.facebook.com"


@dataclass(frozen=True)
class WhatsAppMessage:
    """A single inbound WhatsApp text message."""

    sender: str
    name: str
    text: str
    phone_id: str


def parse_webhook(payload: dict[str, Any]) -> list[WhatsAppMessage]:
    """Extract inbound text messages from a Meta webhook payload."""
    messages: list[WhatsAppMessage] = []
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            if value.get("messaging_product") != "whatsapp":
                continue
            contacts: dict[str, str] = {}
            for contact in value.get("contacts", []):
                wa_id = contact.get("wa_id", "")
                profile = contact.get("profile") or {}
                contacts[wa_id] = profile.get("name", "")
            phone_id = (value.get("metadata") or {}).get("phone_number_id", "")
            for msg in value.get("messages", []):
                if msg.get("type") != "text":
                    continue
                body = (msg.get("text") or {}).get("body", "").strip()
                sender = msg.get("from", "")
                if not body or not sender:
                    continue
                messages.append(
                    WhatsAppMessage(sender=sender, name=contacts.get(sender, ""), text=body, phone_id=phone_id)
                )
    return messages


def verify_challenge(mode: str, verify_token: str, challenge: str, expected: str) -> str | None:
    """Return the challenge when the verification handshake is valid, else ``None``."""
    if mode == "subscribe" and expected and verify_token == expected:
        return challenge
    return None


class WhatsAppClient:
    """Minimal WhatsApp Cloud API sender."""

    def __init__(
        self,
        token: str,
        phone_id: str,
        api_version: str = "v21.0",
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._token = token
        self._phone_id = phone_id
        self._client = client or httpx.AsyncClient(timeout=30.0)
        self._url = f"{META_GRAPH}/{api_version}/{phone_id}/messages"

    @classmethod
    def from_settings(cls, settings: Settings) -> "WhatsAppClient | None":
        if not (settings.agent_whatsapp_token and settings.agent_whatsapp_phone_id):
            return None
        return cls(
            settings.agent_whatsapp_token,
            settings.agent_whatsapp_phone_id,
            settings.agent_whatsapp_api_version,
        )

    async def send_text(self, to: str, text: str) -> None:
        body: dict[str, Any] = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": text},
        }
        response = await self._client.post(
            self._url, json=body, headers={"Authorization": f"Bearer {self._token}"}
        )
        response.raise_for_status()

    async def aclose(self) -> None:
        await self._client.aclose()
