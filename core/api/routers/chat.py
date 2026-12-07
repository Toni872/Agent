"""Chat endpoint."""

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from core.agent import AgentReply, ConversationEngine
from core.api.auth import require_operator_or_public_demo

router = APIRouter()


class ChatRequest(BaseModel):
    """Incoming user message."""

    session_id: str = Field(default="default", min_length=1)
    message: str = Field(min_length=1)


class ChatLink(BaseModel):
    """A curated deep link rendered as a button next to the reply."""

    label: str
    url: str


class ChatResponse(BaseModel):
    """Guarded reply returned to the client."""

    reply: str
    escalated: bool
    stopped: bool
    guard: str | None = None
    doubt_registered: bool = False
    links: list[ChatLink] = Field(default_factory=list)


@router.post("/chat", response_model=ChatResponse, dependencies=[Depends(require_operator_or_public_demo)])
async def chat(request: Request, payload: ChatRequest) -> ChatResponse:
    """Process one message through the configured profile's engine."""
    engine: ConversationEngine = request.app.state.engine
    reply: AgentReply = await engine.handle(payload.session_id, payload.message)
    return ChatResponse(
        reply=reply.text,
        escalated=reply.escalated,
        stopped=reply.stopped,
        guard=reply.guard,
        doubt_registered=reply.doubt_registered,
        links=[ChatLink(label=link.label, url=link.url) for link in reply.links],
    )
