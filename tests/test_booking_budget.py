from core.agent import _CAL_FIELD, AgentReply, ConversationEngine
from core.loader import load_profile
from core.session import InMemorySessionStore, LeadProfile


async def _reply(profile_name: str, message: str) -> AgentReply:
    profile = load_profile(profile_name)
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    return await engine.handle("s", message)


async def test_call_accepted_offers_booking_link() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    reply = await engine.handle("s", "Sí, quiero que me llame")
    assert reply.escalated is True
    assert profile.content.booking_url in reply.text


async def test_demo_call_accepted_has_no_booking_link() -> None:
    # Demo has no booking_url, so no link is appended (backward compatible).
    profile = load_profile("demo")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    reply = await engine.handle("s", "Sí, llamadme")
    assert reply.escalated is True
    assert "reservar tu hueco" not in reply.text.lower()


def test_budget_qualification_wiring() -> None:
    assert _CAL_FIELD["CAL-06"] == "budget"
    assert hasattr(LeadProfile(), "budget")
    profile = load_profile("script9")
    assert len(profile.content.follow_ups) == 6
    assert "presupuesto" in profile.content.follow_ups[-1].lower()
