"""Regression tests for abuse/troll handling."""

from core.agent import ConversationEngine
from core.loader import load_profile
from core.session import InMemorySessionStore


async def test_insult_deescalates_without_escalation() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    reply = await engine.handle("s", "eres un gilipollas")
    assert reply.guard == "abuse"
    assert reply.escalated is False
    assert "respeto" in reply.text.lower()


async def test_profanity_deescalates() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    reply = await engine.handle("s", "esto es una mierda")
    assert reply.guard == "abuse"


async def test_genuine_complaint_still_handsoff() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    reply = await engine.handle("s", "esto es una estafa, me habéis engañado")
    assert reply.escalated is True
