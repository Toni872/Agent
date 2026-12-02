"""Regression tests for the deterministic qualification flow."""

from core.agent import _CAL_IDS, ConversationEngine
from core.loader import load_profile
from core.session import InMemorySessionStore


async def test_decision_maker_statement_captured() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    await engine.handle("s", "Hola")
    reply = await engine.handle("s", "Lo decido yo")
    state = await engine.store.get("s")
    assert state.lead.decision_maker == "Lo decido yo"
    assert reply.guard == "qualification"
    assert "confirmártelo" not in reply.text


async def test_deadline_statement_captured() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    await engine.handle("s", "Hola")
    reply = await engine.handle("s", "en un mes")
    state = await engine.store.get("s")
    assert state.lead.deadline == "en un mes"
    assert reply.guard == "qualification"


async def test_deadline_par_de_meses_captured() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    await engine.handle("s", "Hola")
    reply = await engine.handle("s", "en un par de meses")
    state = await engine.store.get("s")
    assert state.lead.deadline == "en un par de meses"
    assert reply.guard == "qualification"


async def test_captured_deadline_is_not_asked_again() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    await engine.handle("s", "Hola")
    reply = await engine.handle("s", "en un par de meses")
    deadline_question = profile.content.follow_ups[3]
    assert deadline_question not in reply.text


async def test_decision_maker_phrase_captured() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    await engine.handle("s", "Hola")
    reply = await engine.handle("s", "La decisión la tomo yo")
    state = await engine.store.get("s")
    assert state.lead.decision_maker == "La decisión la tomo yo"
    assert reply.guard == "qualification"


async def test_budget_answer_is_not_price_guard() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    await engine.handle("s", "Hola")
    reply = await engine.handle("s", "2000 euros")
    state = await engine.store.get("s")
    assert reply.guard == "qualification"
    assert state.lead.budget == "2000 euros"
    assert "no doy cifra" not in reply.text


async def test_price_question_still_guarded() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    reply = await engine.handle("s", "¿cuánto cuesta?")
    assert reply.guard == "price"


async def test_call_cadence_waits_for_qualification() -> None:
    profile = load_profile("script9")
    store = InMemorySessionStore()
    state = await store.get("s")
    engine = ConversationEngine(profile, store=store)
    state.turns_since_call = 10
    assert engine._should_propose_call("bueno", state) is False
    state.asked_cal = list(_CAL_IDS)
    assert engine._should_propose_call("bueno", state) is True


def test_script9_follow_up_fields_mapping() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    assert engine._field_for("CAL-01") == "objective"
    assert engine._field_for("CAL-02") is None  # tools -> log only
    assert engine._field_for("CAL-03") is None  # volume -> log only
    assert engine._field_for("CAL-04") == "deadline"
    assert engine._field_for("CAL-05") == "decision_maker"
    assert engine._field_for("CAL-06") == "budget"


async def test_follow_up_completion_proposes_call() -> None:
    profile = load_profile("script9")
    store = InMemorySessionStore()
    state = await store.get("s")
    engine = ConversationEngine(profile, store=store)
    state.asked_cal = list(_CAL_IDS)
    q = engine._next_follow_up(state)
    assert "¿Hay algo más" not in q
    assert "llame" in q.lower() or "antonio" in q.lower()


async def test_acceptance_after_qualified_proposal_escalates() -> None:
    profile = load_profile("script9")
    store = InMemorySessionStore()
    engine = ConversationEngine(profile, store=store)
    state = await store.get("s")
    state.asked_cal = list(_CAL_IDS)
    state.pending_qualification = None
    reply1 = await engine.handle("s", "2000 euros")
    assert reply1.guard == "qualification"
    assert state.call_proposed_last_turn is True
    reply2 = await engine.handle("s", "Me parece bien")
    assert reply2.escalated is True
    assert profile.content.booking_url in reply2.text


async def test_skip_answer_advances_without_capture() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    await engine.handle("s", "Hola")
    reply = await engine.handle("s", "no sé")
    state = await engine.store.get("s")
    assert "Sin problema" in reply.text
    assert state.lead.objective is None


async def test_budget_update_overwrites() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    await engine.handle("s", "Hola")
    await engine.handle("s", "2000 euros")
    state = await engine.store.get("s")
    assert state.lead.budget == "2000 euros"
    reply = await engine.handle("s", "en realidad 3000 euros")
    assert state.lead.budget == "3000 euros"
    assert "actualizo" in reply.text


async def test_multi_answer_message_captures_all() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    await engine.handle("s", "Hola")
    reply = await engine.handle("s", "Mi socio y yo, en un mes, 5000 euros")
    state = await engine.store.get("s")
    assert state.lead.decision_maker == "Mi socio y yo"
    assert state.lead.deadline == "en un mes"
    assert state.lead.budget == "5000 euros"
    assert "anoto" in reply.text
