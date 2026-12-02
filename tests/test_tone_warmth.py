"""Tone regressions: keep the model's own warm wording and the profile voice."""

from core.agent import ConversationEngine
from core.loader import load_profile
from core.session import InMemorySessionStore


def test_profile_voice_is_used_in_system_prompt() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    voice = profile.prompts.system.strip()
    assert voice, "script9 must own its voice in prompts.system"
    assert voice[:60] in engine._system_prompt
    assert "plazos de entrega" in engine._system_prompt


async def test_shape_reply_preserves_warm_single_question() -> None:
    profile = load_profile("script9")
    store = InMemorySessionStore()
    engine = ConversationEngine(profile, store=store)
    state = await store.get("s")
    warm = (
        "Qué bien que quieras quitarte la facturación de encima; se nota que te está "
        "comiendo tiempo. ¿Lo llevas tú solo o lo ve con alguien más del equipo?"
    )
    out = engine._shape_reply(warm, False, state)
    assert out == warm


async def test_shape_reply_adds_question_when_missing() -> None:
    profile = load_profile("script9")
    store = InMemorySessionStore()
    engine = ConversationEngine(profile, store=store)
    state = await store.get("s")
    out = engine._shape_reply(
        "Tiene sentido, la facturación manual se come muchas horas.", False, state
    )
    assert out.startswith("Tiene sentido")
    assert out.count("?") == 1


async def test_shape_reply_keeps_one_question() -> None:
    profile = load_profile("script9")
    store = InMemorySessionStore()
    engine = ConversationEngine(profile, store=store)
    state = await store.get("s")
    out = engine._shape_reply("Claro. ¿Prefieres A? ¿O prefieres B?", False, state)
    assert out.count("?") == 1


async def test_shape_reply_swaps_premature_call_for_follow_up() -> None:
    profile = load_profile("script9")
    store = InMemorySessionStore()
    engine = ConversationEngine(profile, store=store)
    state = await store.get("s")
    raw = (
        "Pasar facturas a mano te come horas. "
        "¿Te parece bien reservar 15 min con Antonio?"
    )
    out = engine._shape_reply(raw, False, state)
    assert out.startswith("Pasar facturas a mano te come horas")
    assert "reservar" not in out.lower()
    assert out.count("?") == 1
