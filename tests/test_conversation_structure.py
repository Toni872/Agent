from core.agent import AgentReply, ConversationEngine
from core.loader import load_profile
from core.session import InMemorySessionStore
from core.text import normalize_es

PROFILE = load_profile("demo")


async def _reply(message: str, session: str = "struct") -> AgentReply:
    engine = ConversationEngine(PROFILE, store=InMemorySessionStore())
    return await engine.handle(session, message)


def test_normalize_es_strips_inverted_punctuation() -> None:
    assert normalize_es("Bien, ¿y tú?") == "bien y tu"
    assert normalize_es("¡Hola!") == "hola"
    assert normalize_es("¿Estás bien?") == "estas bien"


async def test_mood_echo_positive_asks_objective() -> None:
    reply = await _reply("Bien, ¿y tú?")
    assert not reply.doubt_registered
    assert "me alegro" in reply.text.lower()
    assert "conseguir" in reply.text.lower()


async def test_mood_echo_neutral_offers_two_options() -> None:
    reply = await _reply("Regulín")
    assert not reply.doubt_registered
    assert "te entiendo" in reply.text.lower()
    assert "cambiar de rumbo" in reply.text.lower()


async def test_mood_echo_negative_advances_without_dropping() -> None:
    reply = await _reply("Estoy muy liada")
    assert not reply.doubt_registered
    assert "prefieres" in reply.text.lower()
    assert "resumen" in reply.text.lower()


async def test_real_question_is_not_mistaken_for_mood() -> None:
    reply = await _reply("¿Estás bien?")
    assert reply.doubt_registered
