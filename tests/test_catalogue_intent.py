from core.agent import AgentReply, ConversationEngine
from core.loader import load_profile
from core.session import InMemorySessionStore

PROFILE = load_profile("demo")


async def _reply(message: str) -> AgentReply:
    engine = ConversationEngine(PROFILE, store=InMemorySessionStore())
    return await engine.handle("catalogue", message)


async def test_catalogue_intent_variants_answered_without_doubt() -> None:
    for message in (
        "¿Qué ofreces?",
        "¿Qué tienes?",
        "¿Qué tenéis?",
        "Bien, ¿qué ofreces?",
        "¿Qué ofrecen?",
        "¿Qué ofrecéis?",
        "¿Qué cursos tenéis?",
    ):
        reply = await _reply(message)
        assert "rutas de desarrollo web" in reply.text.lower(), message
        assert reply.doubt_registered is False, message
        assert reply.guard is None, message
