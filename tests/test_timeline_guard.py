"""Output guard: unapproved delivery-timeline claims are removed, not shipped."""

from core.agent import ConversationEngine
from core.loader import load_profile
from core.retrieval import is_forbidden_topic
from core.rules import evaluate_guards, strip_timeline_claims
from core.session import InMemorySessionStore


def test_removes_timeline_claim_and_keeps_warm_text() -> None:
    raw = (
        "Los presupuestos te comen horas. Con Script9 podemos sincronizarlos con tu "
        "CRM en solo unas semanas. ¿Lo llevas con Excel o con un CRM?"
    )
    cleaned, removed = strip_timeline_claims(raw)
    assert removed
    assert "semanas" not in cleaned
    assert "te comen horas" in cleaned
    assert "¿Lo llevas con Excel o con un CRM?" in cleaned


def test_removes_numeric_month_claim() -> None:
    raw = "Podemos tener el agente funcionando en 3 meses. ¿Te encaja?"
    cleaned, removed = strip_timeline_claims(raw)
    assert removed
    assert "3 meses" not in cleaned
    assert "¿Te encaja?" in cleaned


def test_removes_standalone_timeline_sentence() -> None:
    raw = "Podemos automatizarlo. En solo 4 semanas. ¿Te encaja?"
    cleaned, removed = strip_timeline_claims(raw)
    assert removed
    assert "4 semanas" not in cleaned
    assert "¿Te encaja?" in cleaned


def test_keeps_approved_call_duration() -> None:
    raw = "¿Te parece si lo vemos en un diagnóstico gratuito de 15 minutos con Antonio?"
    cleaned, removed = strip_timeline_claims(raw)
    assert not removed
    assert cleaned == raw


def test_keeps_echoed_user_deadline() -> None:
    raw = (
        "Como me comentaste, quieres tenerlo en un par de meses. "
        "¿Lo decides tú o lo ves con tu equipo?"
    )
    cleaned, removed = strip_timeline_claims(raw)
    assert not removed
    assert cleaned == raw


def test_leaves_ordinary_reply_untouched() -> None:
    raw = "El agente te ayuda con las facturas. ¿Prefieres A o B?"
    cleaned, removed = strip_timeline_claims(raw)
    assert not removed
    assert cleaned == raw


def test_removes_duration_claim_without_preposition() -> None:
    raw = "Tu sistema llevaria unas 4 semanas. ¿Te encaja?"
    cleaned, removed = strip_timeline_claims(raw)
    assert removed
    assert "4 semanas" not in cleaned
    assert "¿Te encaja?" in cleaned


def test_keeps_approved_process_duration() -> None:
    raw = (
        "Normalmente el proceso completo lleva unas 4 semanas. "
        "¿Qué parte te gustaría automatizar primero?"
    )
    cleaned, removed = strip_timeline_claims(raw)
    assert not removed
    assert cleaned == raw


def test_timeline_question_gets_approved_reply() -> None:
    profile = load_profile("script9")
    guard = evaluate_guards("¿En cuánto tiempo tendría el sistema funcionando?", profile.content)
    assert guard is not None
    assert guard.name == "timeline-question"
    assert guard.reply == profile.content.timeline_reply
    assert "fecha a ciegas" in guard.reply


def test_timeline_question_does_not_false_positive() -> None:
    profile = load_profile("script9")
    guard = evaluate_guards("¿Cuánto tiempo lleváis en el sector?", profile.content)
    assert guard is None or guard.name != "timeline-question"


async def test_engine_answers_timeline_question_with_approved_reply() -> None:
    profile = load_profile("script9")
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    reply = await engine.handle("timeline-e2e", "¿En cuánto tiempo tendría el sistema funcionando?")
    assert reply.guard == "timeline-question"
    assert reply.text == profile.content.timeline_reply


def test_delivery_deadline_question_gets_approved_reply() -> None:
    profile = load_profile("script9")
    guard = evaluate_guards("¿Me lo podéis tener funcionando en solo dos semanas?", profile.content)
    assert guard is not None
    assert guard.name == "timeline-question"


def test_deadline_statement_is_not_blocked() -> None:
    profile = load_profile("script9")
    guard = evaluate_guards("Necesito tenerlo en dos semanas", profile.content)
    assert guard is None


def test_deadline_mention_is_not_a_course_duration_topic() -> None:
    assert is_forbidden_topic("Necesito tenerlo en dos semanas") is None
    assert is_forbidden_topic("¿Cuánto dura el curso?") == "course-duration"
