"""Tests for the WhatsApp channel adapter."""

import httpx
from core.whatsapp import WhatsAppClient, parse_webhook, verify_challenge


def test_parse_webhook_extracts_text_messages() -> None:
    payload = {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messaging_product": "whatsapp",
                            "metadata": {"phone_number_id": "12345"},
                            "contacts": [{"wa_id": "34687723287", "profile": {"name": "Ana"}}],
                            "messages": [
                                {"from": "34687723287", "type": "text", "text": {"body": "Hola, quiero información"}},
                                {"from": "34687723287", "type": "image", "image": {}},
                            ],
                        }
                    }
                ]
            }
        ],
    }
    messages = parse_webhook(payload)
    assert len(messages) == 1
    assert messages[0].sender == "34687723287"
    assert messages[0].name == "Ana"
    assert messages[0].text == "Hola, quiero información"
    assert messages[0].phone_id == "12345"


def test_parse_webhook_ignores_non_whatsapp_and_empty() -> None:
    assert parse_webhook({}) == []
    assert parse_webhook({"entry": [{"changes": [{"value": {"messaging_product": "instagram"}}]}]}) == []


def test_verify_challenge() -> None:
    assert verify_challenge("subscribe", "tok", "123", "tok") == "123"
    assert verify_challenge("subscribe", "wrong", "123", "tok") is None
    assert verify_challenge("other", "tok", "123", "tok") is None
    assert verify_challenge("subscribe", "tok", "123", "") is None


async def test_send_text_posts_cloud_api() -> None:
    captured: dict[str, str] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["body"] = request.content.decode()
        captured["auth"] = request.headers.get("authorization", "")
        return httpx.Response(200, json={"messaging_product": "whatsapp"})

    client = WhatsAppClient(
        "tok", "12345", client=httpx.AsyncClient(transport=httpx.MockTransport(handler))
    )
    await client.send_text("34687723287", "Hola")
    assert "/12345/messages" in captured["url"]
    assert "34687723287" in captured["body"]
    assert "Hola" in captured["body"]
    assert captured["auth"] == "Bearer tok"
    await client.aclose()
