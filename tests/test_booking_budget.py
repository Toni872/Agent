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


async def test_explicit_booking_link_request_returns_url() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    reply = await engine.handle("s", "Envíame el link para reservar")
    assert profile.content.booking_url in reply.text
    assert "¿Hay algo más" not in reply.text


async def test_booking_link_request_after_handoff_returns_url() -> None:
    profile = load_profile("script9")
    store = InMemorySessionStore()
    engine = ConversationEngine(profile, store=store)
    await engine.handle("s", "Sí, llamadme")
    reply = await engine.handle("s", "Envíame el enlace para reservar")
    assert profile.content.booking_url in reply.text


async def test_generic_acceptance_after_call_proposal_escalates() -> None:
    profile = load_profile("script9")
    store = InMemorySessionStore()
    state = await store.get("s")
    state.call_proposed_last_turn = True
    engine = ConversationEngine(profile, store=store)
    reply = await engine.handle("s", "Me parece bien")
    assert reply.escalated is True
    assert profile.content.booking_url in reply.text
    assert "¿Hay algo más" not in reply.text


async def test_bare_number_is_accepted_as_qualification_answer() -> None:
    profile = load_profile("script9")
    store = InMemorySessionStore()
    state = await store.get("s")
    state.pending_qualification = "CAL-02"
    engine = ConversationEngine(profile, store=store)
    reply = await engine.handle("s", "200")
    assert "perdido" not in reply.text.lower()
    assert state.pending_qualification is None


async def test_price_guard_marks_call_proposal() -> None:
    profile = load_profile("script9")
    store = InMemorySessionStore()
    engine = ConversationEngine(profile, store=store)
    await engine.handle("s", "¿cuánto cuesta?")
    state = await store.get("s")
    assert state.call_proposed_last_turn is True


async def test_explicit_diagnostic_request_after_proposal_escalates() -> None:
    profile = load_profile("script9")
    store = InMemorySessionStore()
    state = await store.get("s")
    state.call_proposed_last_turn = True
    engine = ConversationEngine(profile, store=store)
    reply = await engine.handle("s", "quiero un diagnostico gratuito")
    assert reply.escalated is True
    assert profile.content.booking_url in reply.text


def test_budget_qualification_wiring() -> None:
    assert _CAL_FIELD["CAL-06"] == "budget"
    assert hasattr(LeadProfile(), "budget")
    profile = load_profile("script9")
    assert len(profile.content.follow_ups) == 6
    assert "presupuesto" in profile.content.follow_ups[-1].lower()
