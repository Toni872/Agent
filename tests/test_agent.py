"""Tests for the conversation engine (integration with the demo profile)."""

import pytest
from core.agent import ConversationEngine
from core.llm import LLMResult
from core.loader import load_profile
from core.profile import ApprovedContent, KbPassage, Profile, PromptSet, Theme
from core.session import InMemorySessionStore


@pytest.fixture
def engine() -> ConversationEngine:
    return ConversationEngine(load_profile("demo"))


async def test_price_question_is_guarded(engine: ConversationEngine) -> None:
    reply = await engine.handle("s1", "¿cuánto cuesta el curso?")
    assert reply.guard == "price"
    assert reply.doubt_registered is False
    assert "equipo" in reply.text.lower()


async def test_human_request_escalates(engine: ConversationEngine) -> None:
    reply = await engine.handle("s2", "quiero hablar con una persona")
    assert reply.escalated is True
    assert "sara" in reply.text.lower()


async def test_stop_request_stops(engine: ConversationEngine) -> None:
    reply = await engine.handle("s3", "para de escribirme")
    assert reply.stopped is True


async def test_retrieval_returns_passage(engine: ConversationEngine) -> None:
    reply = await engine.handle("s4", "¿qué cursos tenéis disponibles?")
    assert reply.retrieved_ids or "desarrollo web" in reply.text.lower() or "rutas" in reply.text.lower()


async def test_unknown_question_registers_doubt(engine: ConversationEngine) -> None:
    reply = await engine.handle("s5", "¿cuál es la fórmula de la relatividad?")
    assert reply.doubt_registered is True or "confirm" in reply.text.lower()


async def test_turns_are_stored_redacted(engine: ConversationEngine) -> None:
    await engine.handle("s6", "mi correo es ana@example.com")
    state = await engine.store.get("s6")
    assert any("<email>" in turn.content for turn in state.turns)


async def test_one_question_per_reply(engine: ConversationEngine) -> None:
    reply = await engine.handle("s7", "hola")
    assert reply.text.count("?") <= 1


class _EchoLLM:
    def __init__(self, text: str) -> None:
        self.text = text
        self.calls: list[tuple[str, str, str]] = []

    async def complete(self, system: str, user: str, context: str) -> LLMResult:
        self.calls.append((system, user, context))
        return LLMResult(text=self.text)


class _SpyLLM:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, str]] = []

    async def complete(self, system: str, user: str, context: str) -> LLMResult:
        self.calls.append((system, user, context))
        return LLMResult(text="respuesta ok ¿Qué te gustaría saber?")


def _profile() -> Profile:
    return Profile(
        name="test",
        content=ApprovedContent(
            product_name="Demo",
            greeting="hola, ¿en qué te ayudo?",
            fallback="no sé, te paso con humano",
            price_reply="precio por humano",
            curriculum_reply="temario por humano",
            financing_reply="financiación por humano",
            stop_reply="parado",
            handoff_recipient="Sara",
            handoff_message="te paso con Sara",
            catalogue_answer="ofrecemos web y datos",
        ),
        passages=(
            KbPassage(
                id="k1",
                text="Formación práctica en análisis de datos con proyectos reales.",
                keywords=("datos",),
                answer="Formación práctica en análisis de datos con proyectos reales.",
            ),
            KbPassage(
                id="k2",
                text="Metodología online con tutorías personalizadas.",
                keywords=("metodología",),
                answer="Metodología online con tutorías personalizadas.",
            ),
        ),
        prompts=PromptSet(system="sé útil"),
        theme=Theme(name="t"),
        forbidden_topics=(r"garant",),
    )


async def test_llm_output_is_guarded_before_return() -> None:
    engine = ConversationEngine(_profile(), llm=_EchoLLM("Cuesta 500€ y te garantizo empleo"))
    reply = await engine.handle("s1", "¿qué incluye la formación en análisis de datos?")
    assert "500" not in reply.text
    assert "€" not in reply.text


async def test_unapproved_timeline_is_removed_before_return() -> None:
    engine = ConversationEngine(
        _profile(),
        llm=_EchoLLM("Podemos tenerlo listo en solo 4 semanas. ¿Te encaja?"),
    )
    reply = await engine.handle("s1", "¿qué incluye la formación en análisis de datos?")
    assert "4 semanas" not in reply.text
    assert reply.guard == "timeline"


async def test_pii_is_redacted_before_llm_call() -> None:
    store = InMemorySessionStore()
    llm = _SpyLLM()
    engine = ConversationEngine(_profile(), store=store, llm=llm)
    await engine.handle("s2", "mi correo es ana@example.com y quiero info sobre formación en datos")
    assert llm.calls
    _, user_sent, context = llm.calls[0]
    assert "ana@example.com" not in user_sent
    assert "ana@example.com" not in context
    assert "<email>" in context or "<email>" in user_sent
    state = await store.get("s2")
    assert any("<email>" in turn.content for turn in state.turns if turn.role == "user")
