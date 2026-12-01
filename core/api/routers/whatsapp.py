"""WhatsApp webhook router (Meta Cloud API)."""

from fastapi import APIRouter, Query, Request, Response

from core.agent import AgentReply, ConversationEngine
from core.whatsapp import WhatsAppClient, parse_webhook, verify_challenge

router = APIRouter()


@router.get("/whatsapp/webhook")
async def verify_webhook(
    request: Request,
    hub_mode: str = Query(default="", alias="hub.mode"),
    hub_verify_token: str = Query(default="", alias="hub.verify_token"),
    hub_challenge: str = Query(default="", alias="hub.challenge"),
) -> Response:
    expected = request.app.state.settings.agent_whatsapp_verify_token
    challenge = verify_challenge(hub_mode, hub_verify_token, hub_challenge, expected or "")
    if challenge is None:
        return Response(status_code=403)
    return Response(content=challenge, media_type="text/plain")


@router.post("/whatsapp/webhook")
async def receive_webhook(request: Request) -> Response:
    client: WhatsAppClient | None = request.app.state.whatsapp
    if client is None:
        return Response(status_code=503)
    engine: ConversationEngine = request.app.state.engine
    payload = await request.json()
    for msg in parse_webhook(payload):
        reply: AgentReply = await engine.handle(msg.sender, msg.text)
        await client.send_text(msg.sender, reply.text)
    return Response(status_code=200)
