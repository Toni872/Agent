from datetime import date

from core.agent import ConversationEngine
from core.loader import load_profile
from core.profile import KbPassage
from core.retrieval import HybridIndex, retrieve
from core.session import InMemorySessionStore


async def test_expired_chunk_is_never_retrieved() -> None:
    expired = KbPassage(
        id="DAT-EXPIRED",
        text="Fecha de inicio confirmada: 1 de enero de 2030.",
        answer="Fecha de inicio confirmada: 1 de enero de 2030.",
        keywords=("inicio", "fecha", "enero"),
        expires_at="2020-01-01",
        tipo="dato_cliente",
        etapa="qualify",
    )
    index = HybridIndex((expired,))
    outcome = retrieve(index, "¿Cuándo empieza?", today=date(2026, 11, 29))
    assert outcome.match is None


async def test_engine_does_not_use_expired_chunk() -> None:
    profile = load_profile("demo")
    expired = KbPassage(
        id="DAT-EXPIRED",
        text="Fecha de inicio confirmada: 1 de enero de 2030.",
        keywords=("inicio", "fecha"),
        expires_at="2020-01-01",
    )
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    engine.index = HybridIndex((expired,))
    reply = await engine.handle("expired-e2e", "¿Cuándo empieza?")
    assert "2030" not in reply.text
    assert reply.guard == "start-date"
