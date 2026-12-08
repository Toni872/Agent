"""ConversationEngine: conversational behavior parity, Agent Core identity.

Profile-driven: all brand/copy comes from Profile/ApprovedContent. Safety and
flow mechanics are deterministic; LLM is optional and never bypasses guards.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Any

from core.config import Settings, get_settings
from core.contact import extract_contact_details, extract_contact_keys
from core.llm import LLMClient, NoopLLM
from core.profile import Profile, ProfileLink
from core.redaction import redact
from core.retrieval import (
    RAG_TOP_K,
    HybridIndex,
    RetrievalHit,
    is_forbidden_topic,
    retrieve,
    retrieve_top_k,
)
from core.rules import (
    ESCALATION_TRIGGERS,
    HANDOFF_TRIGGERS,
    STOP_TRIGGER,
    acceptance_confirmed,
    extract_spanish_phone,
    guard_reply,
    moment_confirmed,
    strip_timeline_claims,
)
from core.session import InMemorySessionStore, SessionStore
from core.text import normalize_es

logger = logging.getLogger(__name__)

_HISTORY_WINDOW = 16  # 8 turns
_MAX_CAL_QUESTIONS = 4
_CALL_CADENCE_TURNS = 5
_GENERIC_BRIDGE = "Claro, te cuento. ¿Qué es lo que más te gustaría saber ahora?"
_GENERIC_FOLLOW_UP = "¿Hay algo más en lo que te pueda ayudar?"

_CAL_IDS = ("CAL-01", "CAL-02", "CAL-03", "CAL-04", "CAL-05", "CAL-06")
_CAL_FIELD = {
    "CAL-01": "objective",
    "CAL-02": "level",
    "CAL-03": "availability",
    "CAL-04": "deadline",
    "CAL-05": "decision_maker",
    "CAL-06": "budget",
}
_FOLLOW_UP_QUESTIONS = (
    "¿Qué te gustaría conseguir con la formación?",
    "¿Vienes de este mundo o estarías empezando de cero?",
    "¿Cómo lo ves de tiempo, más por las mañanas o por las tardes?",
    "¿Tienes pensado empezar pronto o es algo más para más adelante?",
    "¿Esto lo decides tú o lo comentarías con alguien más?",
)
_CALL_QUESTIONS = (
    "Por lo que me cuentas, creo que esto puede encajarte. "
    "¿Prefieres que te envíe toda la información por aquí o que alguien del equipo te llame unos minutos?",
    "¿Prefieres que lo veamos por aquí con calma o que una persona del equipo te lo cuente en una llamada corta?",
    "Cuando quieras avanzar, ¿te lo cuento por aquí o prefieres que te contacte alguien del equipo?",
)

_CALL_INTENT = re.compile(
    r"\b(?:precios?|cuanto (?:cuesta|cuestan|cobra|vale)|costes?|pagos?|financi\w*|"
    r"cuotas?|becas?|descuentos?|matricula\w*|fechas?|inicio|empieza\w*|comienzo|"
    r"horarios?|apunt\w*|inscrib\w*|plazas?|reservar|"
    r"quiero (?:apuntarme|inscribirme|empezar|matricularme)|"
    r"me (?:quiero|gustaria) (?:apuntar|inscribir|matricular))\b"
)
_GENERIC_CALL_ACCEPTANCE = re.compile(
    r"^(?:si(?:\s*,?\s*(?:me parece bien|perfecto|vale|claro|por supuesto))?|"
    r"vale|de acuerdo|me parece bien|me parece perfecto|perfecto|genial|claro|"
    r"por supuesto|esta bien|bueno)[.!]?$"
)
_EXPLICIT_CALL_REQUEST = re.compile(
    r"\b(?:quiero|vamos a|hagamos|me interesa|acepto|dale)\b[^?]*"
    r"\b(?:diagnostic\w*|llamad\w*|revision gratuita|hablar con)\b"
)
_BOOKING_LINK_REQUEST = re.compile(
    r"\b(?:link|enlace|url|cal\.com)\b|\breservar\b|\breserva\b|"
    r"\bagendar (?:la )?cita\b|\bdonde (?:reservo|agendo)\b",
    re.IGNORECASE,
)
_DECISION_MAKER_STATEMENT = re.compile(
    r"\b(?:lo decido yo|decido yo|yo decido|soy yo quien decide|depende de m[ií]|"
    r"(?:la )?decisi[oó]n (?:la )?(?:tomo|toma) yo|tomo (?:yo )?(?:la )?decisi[oó]n|"
    r"(?:la )?decisi[oó]n es m[ií]a|"
    r"lo decido sol[oa]|mi socio y yo|lo decidimos(?: los dos| entre los dos| en equipo| mi socio y yo| juntos)?|"
    r"lo comentar[eé] con mi (?:socio|jefe|equipo|pareja)|decidirlo en equipo)\b",
    re.IGNORECASE,
)
_DEADLINE_STATEMENT = re.compile(
    r"\b(?:en un mes|este mes|el mes que viene|"
    r"en (?:una|dos|tres|un par de|\d+) seman\w*|"
    r"en (?:un|dos|tres|cuatro|cinco|seis|un par de|\d+) mes(?:es)?|"
    r"en unos? (?:pocos )?mes(?:es)?|"
    r"en (?:unos )?(?:\d+ )?d[ií]as|cuanto antes|lo antes posible|ya quiero|urgente|"
    r"este (?:trimestre|a[ñn]o)|antes de fin de (?:a[ñn]o|mes))\b",
    re.IGNORECASE,
)
_BUDGET_ANSWER = re.compile(
    r"\b\d[\d.,]*\s*(?:€|euros?|d[oó]lares?|\$)\b|"
    r"\b(?:un|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|\d+) mil\s+(?:euros?|d[oó]lares?)\b|"
    r"\bpresupuesto\s+(?:de|es|ronda|sobre)\b",
    re.IGNORECASE,
)
_SKIP_ANSWER = re.compile(
    r"^(?:no se|no lo se|ni idea|da igual|me da igual|no quiero contestar(?:te)?|"
    r"prefiero no (?:decirlo|contestarlo)|no quiero decir(?:te)?lo|paso|siguiente(?: pregunta)?)[\s.!]*$",
    re.IGNORECASE,
)
_HIGH_INTENT = re.compile(
    r"\b(?:cuanto antes|lo antes posible|pronto|esta semana|este mes|ya quiero|"
    r"quiero empezar ya|plazo corto|tengo prisa|lo decido yo|decido yo|yo decido|soy quien decide|sin consultar)\b"
)
_SELF_DECISION = re.compile(r"\b(?:yo|mio|propio|yo solo|yo sola)\b")
_NAME_RE = re.compile(
    r"\b(?:me llamo|soy|mi nombre es)\s+([A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+(?:\s+[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+){0,3})",
    re.IGNORECASE,
)
# Tokens that belong to the next sentence ("y mi email…") rather than the name.
_NAME_TRAILING_CONNECTORS = frozenset(
    {
        "y",
        "e",
        "mi",
        "mis",
        "el",
        "la",
        "los",
        "las",
        "correo",
        "email",
        "e-mail",
        "telefono",
        "teléfono",
        "movil",
        "móvil",
        "numero",
        "número",
        "es",
        "tambien",
        "también",
    }
)


def _extract_name(message: str) -> str | None:
    """Return the lead's name without trailing contact connectors."""
    match = _NAME_RE.search(message)
    if match is None:
        return None
    parts = match.group(1).split()
    while parts and parts[-1].lower() in _NAME_TRAILING_CONNECTORS:
        parts.pop()
    return " ".join(parts) or None
_CONTACT_DECLINE = re.compile(
    r"^(?:no(?:[, ]+gracias)?|mejor no|paso|prefiero no(?:\s+(?:compartir(?:lo|la)?|"
    r"dejar(?:lo|la)?|dar(?:lo|la)?))?|no quiero (?:compartir|dejar|dar)(?:lo|la)?)(?:[.! ]*)$",
    re.IGNORECASE,
)
_RAM_BOT_ASK = re.compile(
    r"\b(eres (una )?(persona|humano|bot|robot|ia|inteligencia artificial)|"
    r"hablo con (una )?(persona|humano|bot|robot|ia)|eres real|eres un (bot|robot)|eres una (persona|ia)|quien eres)\b"
)
_RAM_POSITIVE = re.compile(
    r"\b(bien|genial|de lujo|muy bien|estupendo|fenomenal|perfecto|content[oa]|alegre|bastante bien)\b"
)
_RAM_NEUTRAL = re.compile(
    r"\b(regular|regulin|regularcill[oa]|tirando|normal|asi asi|ni bien ni mal|"
    r"ahi voy|ahi vamos|aqui andamos|voy tirando)\b"
)
# Anchored mood answers to the opening "how are you" (may echo "¿y tú?").
# These run before the "?"/length guard so a short "Bien, ¿y tú?" is not dropped.
_MOOD_ECHO: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "positive",
        re.compile(
            r"^(?:pues\s+)?(?:muy\s+|bastante\s+)?"
            r"(?:bien|genial|de lujo|estupendo|fenomenal|perfecto|content[oa]|alegre)"
            r"(?:\s+(?:y\s+tu(?:\s+que)?|tu\s+que|gracias(?:\s+de\s+preguntar)?))?$",
            re.IGNORECASE,
        ),
    ),
    (
        "neutral",
        re.compile(
            r"^(?:pues\s+)?(?:regular|regulin|regularcill[oa]|tirando|normal|"
            r"asi\s+asi|ni\s+bien\s+ni\s+mal|ahi\s+voy|ahi\s+vamos|aqui\s+andamos|voy\s+tirando)"
            r"(?:\s+(?:y\s+tu(?:\s+que)?|tu\s+que))?$",
            re.IGNORECASE,
        ),
    ),
    (
        "negative",
        re.compile(
            r"^(?:pues\s+)?(?:estoy\s+|ando\s+)?(?:fatal|muy\s+mal|no\s+muy\s+bien|mal\s+dia|"
            r"liad[oa]s?|liadisim[oa]s?|agobiad[oa]s?|estresad[oa]s?|cansad[oa]s?)"
            r"(?:\s+(?:y\s+tu(?:\s+que)?|tu\s+que))?$",
            re.IGNORECASE,
        ),
    ),
)
_RAM_NEGATIVE = re.compile(
    r"\b(fatal|mal|liad[oa]s?|liadisim[oa]s?|ocupad[oa]s?|con prisa|estresad[oa]s?|"
    r"cansad[oa]s?|agobiad[oa]s?|no muy bien|mal dia)\b"
)
_CATALOGUE_INTENT = re.compile(
    r"\b(que (ofreces|ofreceis|ofrece|ofrecen|tienes|teneis|tienen|hay|cursos?|formacion(?:es)?|programas?)|"
    r"cuales son.*(cursos?|formacion(?:es)?|programas?|oferta)|"
    r"(cursos?|formacion(?:es)?|programas?).*(ofreces|ofreceis|ofrecen|tienes|teneis|tienen|impartis|imparte|da|dais|hay)|"
    r"informacion.*(cursos?|formacion(?:es)?|programas?|oferta))\b"
)


@dataclass(frozen=True)
class AgentReply:
    """Normalised response produced by the engine."""

    text: str
    escalated: bool = False
    stopped: bool = False
    retrieved_ids: tuple[str, ...] = field(default_factory=tuple)
    guard: str | None = None
    doubt_registered: bool = False
    intent: str = "conversation"
    action: str = "none"
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    links: tuple[ProfileLink, ...] = field(default_factory=tuple)


class ConversationEngine:
    """Profile-driven conversation engine."""

    def __init__(
        self,
        profile: Profile,
        *,
        store: SessionStore | None = None,
        llm: LLMClient | None = None,
        settings: Settings | None = None,
    ) -> None:
        self.profile = profile
        self.settings = settings or get_settings()
        self.store: SessionStore = store or InMemorySessionStore()
        self.index = HybridIndex(profile.passages)
        self._turn_started: float | None = None
        self.llm: LLMClient = llm or NoopLLM()
        self._system_prompt = self._build_system_prompt()

    async def handle(self, session_id: str, text: str) -> AgentReply:
        self._turn_started = __import__("time").perf_counter()
        state = await self.store.get(session_id)
        message = text.strip()
        folded = normalize_es(message)

        blocked = await self._is_do_not_contact(session_id, message, state)
        if blocked or state.conversation_status == "do_not_contact":
            reply = self.profile.content.stop_reply
            state.stopped = True
            state.conversation_status = "do_not_contact"
            await self.store.mark_stopped(session_id)
            await self._record(
                session_id, message, reply,
                intent="do_not_contact", action="do_not_contact", guard="do_not_contact",
                stopped=True, latency_ms=self._latency_ms(),
            )
            return AgentReply(
                text=reply, stopped=True, intent="do_not_contact", action="do_not_contact", guard="do_not_contact"
            )

        if state.stopped or STOP_TRIGGER.search(folded):
            reply = self.profile.content.stop_reply
            await self.store.mark_stopped(session_id)
            await self._register_do_not_contact(session_id, message)
            latency_ms = self._latency_ms()
            await self._record(
                session_id,
                message,
                reply,
                intent="stop",
                action="stop",
                stopped=True,
                latency_ms=latency_ms,
            )
            return AgentReply(text=reply, stopped=True, intent="stop", action="stop")

        booking_reply = self._booking_link_reply(folded)
        if booking_reply is not None:
            booking_response = AgentReply(
                text=booking_reply,
                intent="booking",
                action="booking_link",
                guard="booking_link",
            )
            state.turns_since_call = 0
            await self._record(session_id, message, booking_response)
            return booking_response

        if state.handoff_fired or state.escalated:
            return await self._after_handoff(session_id, message, state)

        # Escalation/handoff triggers
        escalation = self._detect_escalation(folded, message, state)
        if escalation is not None:
            return await self._fire_handoff(session_id, escalation, message, state)

        # Deterministic BANT answer capture (deadline / decision-maker / budget).
        qual_reply = self._qualification_answer(message, folded, state)
        if qual_reply is not None:
            r = AgentReply(text=qual_reply, intent="conversation", guard="qualification")
            await self._record(session_id, message, r)
            self._mark_call(r.text, state)
            return r

        # Deterministic approved answers for sensitive/high-risk topics
        guard_hit = self._input_guard_reply(message, folded)
        if guard_hit is not None:
            guard_reply_text, guard_name, register_doubt = guard_hit
            if register_doubt:
                state.doubt_messages.append(message)
            state.turns_since_call = 0
            self._mark_call(guard_reply_text, state)
            await self._record(
                session_id,
                message,
                guard_reply_text,
                guard=guard_name,
                doubt_registered=register_doubt,
                intent='conversation',
                latency_ms=self._latency_ms(),
            )
            return AgentReply(
                text=guard_reply_text,
                guard=guard_name,
                doubt_registered=register_doubt,
                intent="conversation",
                links=self._links_for("contact") if guard_name in {"price", "financing", "curriculum"} else (),
            )

        return await self._converse(session_id, message, folded, state)

    async def _after_handoff(self, session_id: str, message: str, state: Any) -> AgentReply:
        content = self.profile.content
        contact_flow_enabled = bool(content.contact_received_reply and content.contact_declined_reply)
        if not contact_flow_enabled:
            if state.lead.name is None:
                state.lead.name = _extract_name(message) or state.lead.name
            reply = content.handoff_message
        elif state.contact_capture_status == "awaiting":
            details = extract_contact_details(message)
            if details.email or details.phone:
                if state.lead.name is None:
                    state.lead.name = _extract_name(message) or state.lead.name
                state.lead.email = details.email or state.lead.email
                state.lead.phone = details.phone or state.lead.phone
                state.contact_capture_status = "captured"
                reply = content.contact_received_reply
            elif _CONTACT_DECLINE.fullmatch(normalize_es(message)):
                state.contact_capture_status = "declined"
                reply = content.contact_declined_reply
            else:
                if state.lead.name is None:
                    state.lead.name = _extract_name(message) or state.lead.name
                reply = content.handoff_message
        elif state.contact_capture_status == "captured":
            reply = content.contact_received_reply
        elif state.contact_capture_status == "declined":
            reply = content.contact_declined_reply
        elif state.handoff_reason in {"complaint", "sensitive_topic", "low_confidence"}:
            folded = normalize_es(message).strip()
            if _GENERIC_CALL_ACCEPTANCE.fullmatch(folded):
                state.contact_capture_status = "awaiting"
                reply = content.handoff_message
            elif _CONTACT_DECLINE.fullmatch(folded):
                state.contact_capture_status = "declined"
                reply = content.contact_declined_reply
            elif state.handoff_reason == "complaint":
                reply = content.complaint_reply or content.handoff_message
            elif state.handoff_reason == "sensitive_topic":
                reply = content.sensitive_topic_reply or content.handoff_message
            else:
                reply = content.low_confidence_reply or content.handoff_message
        else:
            state.contact_capture_status = "awaiting"
            reply = content.handoff_message
        r=AgentReply(text=reply, escalated=True, intent="handoff", action="handoff", links=self._links_for("contact"))
        await self._record(session_id, message, r)
        return r

    def _detect_escalation(self, folded: str, message: str, state: Any) -> str | None:
        if HANDOFF_TRIGGERS["humanRequested"].search(folded):
            return "human_requested"
        if self._mentions_handoff_recipient(folded):
            return "human_requested"
        if acceptance_confirmed(folded) or moment_confirmed(folded) or extract_spanish_phone(message):
            return "call_accepted"
        if state.call_proposed_last_turn and (
            _GENERIC_CALL_ACCEPTANCE.match(folded.strip())
            or _EXPLICIT_CALL_REQUEST.search(folded)
        ):
            return "call_accepted"
        if ESCALATION_TRIGGERS["complaint"].search(folded):
            return "complaint"
        if ESCALATION_TRIGGERS["sensitiveTopic"].search(folded):
            return "sensitive_topic"
        return None

    def _mentions_handoff_recipient(self, folded: str) -> bool:
        recipient = normalize_es(self.profile.content.handoff_recipient)
        if not recipient:
            return False
        r = re.escape(recipient)
        return bool(
            re.search(
                rf"\b(?:hablar|hablo|habla|pasame|ponme|atendeme|contactar|llamar|llamame)\b[^\n]{{0,40}}\b{r}\b"
                rf"|\b{r}\b[^\n]{{0,40}}\b(?:hablar|llamar|contactar|atender)\b",
                folded,
            )
        )

    async def _fire_handoff(self, session_id: str, reason: str, message: str, state: Any) -> AgentReply:
        templates = {
            "human_requested": self.profile.content.handoff_message,
            "call_accepted": self._call_accepted_reply(),
            "complaint": self.profile.content.complaint_reply or self.profile.content.handoff_message,
            "sensitive_topic": self.profile.content.sensitive_topic_reply or self.profile.content.handoff_message,
            "low_confidence": self.profile.content.low_confidence_reply or self.profile.content.fallback,
        }
        reply = templates.get(reason, self.profile.content.handoff_message)
        state.handoff_fired = True
        state.escalated = True
        state.handoff_reason = reason
        content = self.profile.content
        if content.contact_received_reply and content.contact_declined_reply and reason in {
            "human_requested", "call_accepted",
        }:
            if state.lead.name is None:
                state.lead.name = _extract_name(message) or state.lead.name
            details = extract_contact_details(message)
            if details.email or details.phone:
                state.lead.email = details.email or state.lead.email
                state.lead.phone = details.phone or state.lead.phone
                state.contact_capture_status = "captured"
                reply = content.contact_received_reply
            else:
                state.contact_capture_status = "awaiting"
                if reason == "human_requested":
                    reply = content.handoff_message
                else:
                    reply = self._call_accepted_reply() or content.handoff_message
        await self.store.mark_escalated(session_id)
        r = AgentReply(
            text=reply,
            escalated=True,
            intent="handoff",
            action="handoff",
            guard=reason,
            links=self._links_for("contact"),
        )
        await self._record(session_id, message, r)
        return r

    def _call_accepted_reply(self) -> str:
        base = self.profile.content.call_accepted_reply or self.profile.content.handoff_message
        booking = self.profile.content.booking_url.strip()
        if booking:
            base += f" Puedes reservar tu hueco aquí: {booking}"
        return base

    def _booking_link_reply(self, folded: str) -> str | None:
        booking = self.profile.content.booking_url.strip()
        if not booking or not _BOOKING_LINK_REQUEST.search(folded):
            return None
        return f"Claro, aquí tienes el enlace para reservar la llamada de 15 min: {booking}"

    def _field_for(self, cal_id: str) -> str | None:
        fields = self.profile.content.follow_up_fields
        if fields:
            try:
                idx = _CAL_IDS.index(cal_id)
            except ValueError:
                return _CAL_FIELD.get(cal_id)
            return fields[idx] or None
        return _CAL_FIELD.get(cal_id)

    def _is_budget_answer(self, folded: str) -> bool:
        return bool(_BUDGET_ANSWER.search(folded))

    def _qualification_ack(self, field: str, message: str, folded: str, updating: bool) -> str:
        if updating:
            return "Anotado, lo actualizo. Gracias por afinarlo."
        if field == "decision_maker":
            if _SELF_DECISION.search(folded):
                return "Perfecto, entonces la decisión es tuya; así lo vemos directo contigo."
            return "Claro, tiene todo el sentido decidirlo en equipo."
        if field == "deadline":
            return "Perfecto, así sé con qué margen contamos."
        if field == "budget":
            return "Gracias por compartirlo, me ayuda a ajustar la propuesta a algo realista."
        return "Gracias por contármelo, me ayuda a entenderte mejor."

    def _qualification_answer(self, message: str, folded: str, state: Any) -> str | None:
        """Deterministic capture of BANT answers regardless of the pending field."""
        if self._looks_like_question(message, folded):
            return None
        if _SKIP_ANSWER.fullmatch(folded.strip()):
            state.pending_qualification = None
            return self._with_closing("Sin problema, no pasa nada.", False, state)
        captured: list[tuple[str, str, bool]] = []
        dm = _DECISION_MAKER_STATEMENT.search(message)
        if dm:
            captured.append(("decision_maker", dm.group(0), bool(state.lead.decision_maker)))
        dl = _DEADLINE_STATEMENT.search(message)
        if dl:
            captured.append(("deadline", dl.group(0), bool(state.lead.deadline)))
        bm = _BUDGET_ANSWER.search(message)
        if bm:
            captured.append(("budget", bm.group(0), bool(state.lead.budget)))
        if not captured:
            return None
        for field_name, value, _ in captured:
            setattr(state.lead, field_name, value)
            state.qualification_answers.append((field_name, value))
        state.pending_qualification = None
        if len(captured) == 1:
            field_name, value, updating = captured[0]
            ack = self._qualification_ack(field_name, value, folded, updating)
        else:
            ack = "Perfecto, lo anoto todo."
        return self._with_closing(ack, False, state)

    def _input_guard_reply(self, message: str, folded: str) -> tuple[str, str, bool] | None:
        """Return (reply, guard_name, register_doubt) for deterministic input guards."""
        from core.rules import _ABUSE_PATTERN, _GUARANTEE_INPUT, _INJECTION_PATTERN, evaluate_guards

        guard = evaluate_guards(message, self.profile.content, self.profile.forbidden_topics)
        if guard is not None and guard.name in {
            "sensitive-topic",
            "hesitation",
            "start-date",
            "timeline-question",
        }:
            return guard.reply, guard.name, guard.register_doubt
        if _INJECTION_PATTERN.search(folded):
            return self.profile.content.fallback, "injection", True
        if _ABUSE_PATTERN.search(folded):
            return (
                self.profile.content.abuse_reply
                or "Prefiero que hablemos con respeto y calma. Estoy aquí para ayudarte con "
                f"{self.profile.content.product_name}; si algo te ha molestado, cuéntamelo y lo revisamos.",
                "abuse",
                False,
            )
        if _GUARANTEE_INPUT.search(folded):
            return self.profile.content.fallback, "forbidden", True
        if self._is_price_question(folded) and not self._is_budget_answer(folded):
            return self._approved_call_reply(self.profile.content.price_reply), "price", False
        if self._is_financing_question(folded):
            return self._approved_call_reply(self.profile.content.financing_reply), "financing", False
        if re.search(r"\b(temario|programa completo|contenido del curso|modulos?|syllabus)\b", folded):
            return self._approved_call_reply(self.profile.content.curriculum_reply), "curriculum", False
        import re as _re
        for pattern in self.profile.forbidden_topics:
            if _re.search(pattern, folded, _re.IGNORECASE):
                return self.profile.content.fallback, "forbidden", True
        forbidden = is_forbidden_topic(message, self.profile.forbidden_topics)
        if forbidden is not None and forbidden not in {"financing", "price"}:
            return self.profile.content.fallback, "forbidden", True
        return None

    async def _converse(self, session_id: str, message: str, folded: str, state: Any) -> AgentReply:
        state.turns_since_call += 1
        numeric_qualification = (
            state.pending_qualification is not None and self._is_numeric_answer(message)
        )
        self._capture_qualification(message, folded, state)
        if state.lead.name is None:
            state.lead.name = _extract_name(message) or state.lead.name

        if self._is_greeting(folded):
            reply = self.profile.content.greeting
            reply = self._ensure_one_question(reply, self._next_follow_up(state))
            r=AgentReply(text=reply, intent="conversation")
            await self._record(session_id, message, r)
            self._mark_call(r.text, state)
            return r

        branch = self._branch_reply(message, folded, state, numeric_qualification)
        if branch is not None:
            r=AgentReply(text=branch, intent="conversation")
            await self._record(session_id, message, r)
            self._mark_call(r.text, state)
            return r

        # Retrieval and low-confidence escalation
        outcome = retrieve(self.index, message, extra_forbidden=self.profile.forbidden_topics)
        ranked = retrieve_top_k(self.index, message, RAG_TOP_K, extra_forbidden=self.profile.forbidden_topics)
        ranked = self._with_overview(ranked)
        links = (
            self._links_for("catalogue")
            if self._is_catalogue_question(folded)
            else self._links_for("passage", ranked[:1])
        )
        is_unanswered_question = (
            outcome.match is None
            and self._looks_like_question(message, folded)
            and not self._is_catalogue_question(folded)
        )
        if is_unanswered_question:
            state.weak_retrievals += 1
            state.doubt_messages.append(message)
            if state.weak_retrievals >= 2:
                return await self._fire_handoff(session_id, "low_confidence", message, state)
        elif outcome.match is not None:
            state.weak_retrievals = 0

        wants_call = self._looks_like_question(message, folded) and self._should_propose_call(folded, state)
        if self.llm.__class__.__name__ == "NoopLLM":
            reply = self._deterministic_reply(message, folded, outcome, wants_call, state)
            doubt_registered = bool(state.doubt_messages) and outcome.match is None
            r = AgentReply(
                text=reply,
                retrieved_ids=tuple(h.passage.id for h in ranked),
                doubt_registered=doubt_registered,
                links=links,
            )
            await self._record(session_id, message, r)
            self._mark_call(r.text, state)
            return r

        try:
            raw, in_tok, out_tok, cost = await self._complete_llm(message, ranked, state)
        except Exception:
            logger.exception("llm_failed_fallback")
            reply = self._deterministic_reply(message, folded, outcome, wants_call, state)
            r = AgentReply(
                text=reply,
                retrieved_ids=tuple(h.passage.id for h in ranked),
                guard="llm_fallback",
                links=links,
            )
            await self._record(session_id, message, r)
            self._mark_call(r.text, state)
            return r

        state.total_input_tokens += in_tok
        state.total_output_tokens += out_tok
        state.total_cost_usd += cost
        raw = self._clean_reply(raw)
        raw, timeline_stripped = strip_timeline_claims(raw)
        if not raw:
            reply = self._deterministic_reply(message, folded, outcome, wants_call, state)
            r=AgentReply(text=reply, retrieved_ids=tuple(h.passage.id for h in ranked), guard="llm_empty", links=links)
            await self._record(session_id, message, r)
            self._mark_call(r.text, state)
            return r

        reply = self._shape_reply(raw, wants_call, state)
        g = guard_reply(reply)
        guard_name: str | None = "timeline" if timeline_stripped else None
        doubt_registered = False
        if not g.ok:
            from core.rules import evaluate_guards

            output_guard = evaluate_guards(reply, self.profile.content, self.profile.forbidden_topics)
            if output_guard is not None:
                reply = output_guard.reply
                guard_name = output_guard.name
                doubt_registered = output_guard.register_doubt
            else:
                reply = self._deterministic_reply(message, folded, outcome, wants_call, state)
                g2 = guard_reply(reply)
                if not g2.ok:
                    reply = self.profile.content.fallback
                    guard_name = "output"
        budget_guard = self._budget_guard(state)
        if budget_guard is not None:
            guard_name = guard_name or budget_guard
        r = AgentReply(
            text=reply,
            retrieved_ids=tuple(h.passage.id for h in ranked),
            guard=guard_name,
            doubt_registered=doubt_registered,
            input_tokens=in_tok,
            output_tokens=out_tok,
            cost_usd=cost,
            links=links,
        )
        await self._record(session_id, message, r)
        self._mark_call(r.text, state)
        return r

    def _shape_reply(self, raw: str, wants_call: bool, state: Any) -> str:
        reply = raw
        questions = reply.count("?")
        if questions > 1:
            # Keep a single question, as the conversation contract requires.
            question = self._next_call_question(state) if wants_call else self._next_follow_up(state)
            return self._collapse_to_question(reply, question)
        if questions == 1:
            if not wants_call and self._offers_call(reply):
                # The model jumped to a call before the deterministic cadence
                # allows it. Keep its reasoning and swap only that question for
                # the next consultative one.
                return self._collapse_to_question(reply, self._next_follow_up(state))
            # The model already asked its own (warmer) question: keep it verbatim
            # instead of truncating it, but keep the call cadence moving.
            self._advance_follow_up_tracking(state)
            return reply
        if wants_call and self._proposes_call(reply):
            return reply
        question = self._next_call_question(state) if wants_call else self._next_follow_up(state)
        return self._collapse_to_question(reply, question)

    def _advance_follow_up_tracking(self, state: Any) -> None:
        """Count a model-asked question as a qualification slot for the cadence.

        The model may ask its own, warmer question. We still mark the slot as
        covered so the call can eventually be proposed, but we deliberately do
        not set ``pending_qualification``: that would mislabel the next answer.
        """
        follow_ups = self._follow_ups()
        if len(state.asked_cal) >= len(follow_ups):
            return
        idx: int = state.follow_up_index % len(follow_ups)
        state.follow_up_index += 1
        cal_id = _CAL_IDS[idx]
        if cal_id not in state.asked_cal:
            state.asked_cal.append(cal_id)

    async def _complete_llm(self, message: str, ranked: list[RetrievalHit], state: Any) -> tuple[str, int, int, float]:
        passages = "\n".join(f"- {(hit.passage.answer or hit.passage.text)}" for hit in ranked) or "(ninguno)"
        history_lines = []
        for turn in state.turns[-_HISTORY_WINDOW:]:
            role = "Usuario" if turn.role == "user" else "Asistente"
            history_lines.append(f"{role}: {redact(turn.content)}")
        history = "\n".join(history_lines)
        context = (
            f"Perfil del lead: {self._lead_summary(state)}\n"
            f"Pasajes relevantes:\n{passages}\n\n"
            f"Historial reciente:\n{history}\n\n"
            f"Mensaje actual: {redact(message)}"
        )
        result = await self.llm.complete(self._system_prompt, redact(message), context)
        return result.text, int(result.input_tokens), int(result.output_tokens), float(result.cost)

    def _deterministic_reply(self, message: str, folded: str, outcome: Any, wants_call: bool, state: Any) -> str:
        if self._is_catalogue_question(folded):
            return self._with_closing(
                self.profile.content.catalogue_answer or self.profile.content.fallback, wants_call, state
            )
        if outcome.match is not None:
            answer = outcome.match.passage.answer or outcome.match.passage.text
            return self._with_closing(answer, wants_call, state)
        # No approved match: register doubt and give safe fallback.
        state.doubt_messages.append(message)
        return self.profile.content.fallback

    def _with_closing(self, base: str, wants_call: bool, state: Any) -> str:
        closing = self._next_call_question(state) if wants_call else self._next_follow_up(state)
        base = re.sub(r"\s+", " ", base).strip()
        if not base:
            return closing
        if base.endswith("?") and base.count("?") == 1:
            return base
        if base[-1] not in ".!?":
            base += "."
        return f"{base} {closing}"

    def _branch_reply(
        self, message: str, folded: str, state: Any, numeric_qualification: bool = False
    ) -> str | None:
        # RAM identity
        if _RAM_BOT_ASK.search(folded):
            return self._RAM("RAM-04", state)
        if self._is_confused_message(message, folded) and not numeric_qualification:
            return self._RAM("RAM-08", state)
        # Short mood answer to the opening question (may echo "¿y tú?").
        mood = self._mood_echo_key(folded)
        if mood is not None:
            state.lead.emotional_state = mood
            return self._RAM(
                {"positive": "RAM-01", "neutral": "RAM-02", "negative": "RAM-03"}[mood],
                state,
            )
        # CIE
        if re.search(r"\b(me interesa\w*|me encaja|podria encajar|creo que si|me gustaria saber mas)\b", folded):
            return self._CIE("CIE-01", state)
        if re.search(r"\b(siguiente paso|dar el paso|como apuntarse|como me apunto|quiero avanzar)\b", folded):
            return self._CIE("CIE-02", state)
        if re.search(r"\b(resumen|informacion por aqui|por correo|mandamelo|enviamelo)\b", folded):
            return self._CIE("CIE-03", state)
        # OBJ
        obj = self._obj_reply(folded)
        if obj is not None:
            return obj
        # Don't override deterministic catalogue/price/financing or long questions
        if (
            self._is_catalogue_question(folded)
            or self._is_price_question(folded)
            or self._is_financing_question(folded)
        ):
            return None
        if len(folded.split()) > 8 or "?" in message:
            return None
        if _RAM_NEGATIVE.search(folded):
            state.lead.emotional_state = "negative"
            return self._RAM("RAM-03", state)
        if _RAM_NEUTRAL.search(folded):
            state.lead.emotional_state = "neutral"
            return self._RAM("RAM-02", state)
        if _RAM_POSITIVE.search(folded):
            state.lead.emotional_state = "positive"
            return self._RAM("RAM-01", state)
        return None

    def _mood_echo_key(self, folded: str) -> str | None:
        for key, pattern in _MOOD_ECHO:
            if pattern.match(folded):
                return key
        return None

    def _RAM(self, key: str, state: Any) -> str:
        c = self.profile.content
        replies = {
            "RAM-01": (
                f"¡Qué bien, me alegro! Pues mira, para ver si {c.product_name} te encaja de verdad, "
                "¿qué te gustaría conseguir?"
            ),
            "RAM-02": (
                "Te entiendo, hay semanas así. Te lo pongo fácil: "
                "¿buscas formarte para tu trabajo actual o para cambiar de rumbo?"
            ),
            "RAM-03": (
                "Vaya, ánimo, y gracias por contestar igualmente. Te lo dejo en una sola pregunta: "
                "¿prefieres que te cuente en dos líneas de qué va o que te mande un resumen para mirarlo cuando puedas?"
            ),
            "RAM-04": (
                "Soy una IA, sí, pero estoy aquí para resolverte las dudas igual de bien. "
                "¿Seguimos o prefieres que te ponga con alguien del equipo?"
            ),
            "RAM-08": (
                "Creo que me he perdido un poquito. ¿Me lo cuentas con otras palabras? "
                f"Estoy aquí para ayudarte con lo de {c.product_name}."
            ),
        }
        reply = replies[key]
        if key == "RAM-01":
            state.lead.emotional_state = "positive"
        elif key == "RAM-02":
            state.lead.emotional_state = "neutral"
        elif key == "RAM-03":
            state.lead.emotional_state = "negative"
        return reply

    def _CIE(self, key: str, state: Any) -> str:
        replies = {
            "CIE-01": (
                "Por lo que me cuentas, creo que esto puede encajarte. "
                "¿Prefieres que te envíe toda la información por aquí o que alguien del equipo te llame unos minutos?"
            ),
            "CIE-02": (
                "Si te parece, el siguiente paso es que una persona del equipo te lo cuente con calma. "
                "¿Lo hacemos hoy o prefieres que te deje el resumen y lo miramos mañana?"
            ),
            "CIE-03": (
                "Te dejo lo importante en un mensaje corto y, si te surge cualquier duda, me escribes. "
                "¿Te lo mando por aquí o por correo?"
            ),
        }
        reply = replies[key]
        if "llame" in reply.lower() or "equipo" in reply.lower():
            self._mark_call(reply, state)
        return reply

    def _obj_reply(self, folded: str) -> str | None:
        c = self.profile.content
        patterns = [
            (
                r"\b(es caro|caro|precio alto|demasiado caro|no puedo pagar)\b",
                "Tiene sentido que mires bien el precio, es una decisión importante. "
                f"{c.financing_reply} ¿Qué te preocupa más, encajarlo en tu presupuesto "
                "o conocer mejor lo que hacemos?",
            ),
            (
                r"\b(no tengo tiempo|sin tiempo|no me da tiempo|tiempo escaso)\b",
                "Te entiendo, el tiempo es lo más escaso. "
                f"{c.methodology or c.general_description} ¿Te encajaría mejor por la mañana o por la tarde?",
            ),
            (
                r"\b(lo tengo que pensar|lo pensare|necesito pensarlo|darle una vuelta)\b",
                "Por supuesto, conviene pensarlo. Para que lo pienses con toda la información, "
                "¿qué es lo que más dudas te genera ahora mismo?",
            ),
            (
                r"\b(es de fiar|es fiable|es serio|es un timo|estafa)\b",
                "Haces muy bien en preguntarlo. Te cuento lo que puedo respaldar con datos: "
                f"{c.company_presentation or c.product_name}. {c.methodology or ''} "
                "¿Quieres que te ponga con alguien del equipo para resolverte cualquier duda en persona?",
            ),
            (
                r"\b(ya se del tema|ya hice algo parecido|ya se programar|tengo experiencia)\b",
                "¡Genial, entonces partes con ventaja! Cuéntame qué has hecho y qué te faltó, "
                "y te digo con sinceridad si esto te aporta algo nuevo.",
            ),
            (
                r"\b(no se si es para mi|no es para mi|no encaja|no me veo)\b",
                f"Es una duda muy normal. {c.general_description} ¿Te reconoces en eso o te encaja más otra cosa?",
            ),
            (
                r"\b(lo hablo con mi pareja|lo hablo con mi jefe|lo comento con|decidirlo en equipo)\b",
                "Claro, es mejor decidirlo en equipo. ¿Te preparo un resumen claro para que se lo enseñes, "
                "o prefieres que alguien del equipo lo comente con vosotros?",
            ),
            (
                r"\b(salida laboral|garantiza resultados|garantiza empleo|salidas profesionales)\b",
                "Prefiero ser honesto contigo: solo te puedo decir lo que está confirmado. "
                f"{c.outcomes} No garantizamos un puesto de trabajo. ¿Qué necesitas saber para decidir?",
            ),
        ]
        for pattern, reply in patterns:
            if re.search(pattern, folded):
                return reply
        return None

    # --- helpers ---
    def _is_greeting(self, folded: str) -> bool:
        return bool(
            re.fullmatch(
                r"(?:hola|buenas|buenos dias|buenas tardes|buenas noches|hey|ey|que tal|hola que tal|buen dia)[!. ]*",
                folded.strip(),
            )
        )

    def _is_confused_message(self, message: str, folded: str) -> bool:
        letters = re.sub(r"[\W\d_]+", "", message.strip(), flags=re.UNICODE)
        return not letters and len(message.strip()) <= 12

    def _is_numeric_answer(self, message: str) -> bool:
        return bool(re.fullmatch(r"[\d.,\s]+", message.strip()))

    def _is_price_question(self, folded: str) -> bool:
        return bool(re.search(r"\b(precio|precios|cuesta|cuestan|cuanto cuesta|cuanto vale|coste|costar|costaria|costarian|costes|importe|importes|tarifa|tarifas|saldria|saldrian|vale|valen|caro|barato|carisimo|euros?|presupuesto|dinero)\b", folded))  # noqa: E501

    def _is_financing_question(self, folded: str) -> bool:
        if re.search(
            r"\b(beca|becas|descuento|descuentos|promocion|promociones|subvencion|subvenciones|"
            r"gratis|gratuita|gratuito)\b",
            folded,
        ):
            return False
        return bool(
            re.search(
                r"\b(financia\w*|cuota\w*|plazo\w*|mensualidad\w*|intereses?\b|aplaz\w*|"
                r"pago a plazos|pagar a plazos|formas? de pago)\b",
                folded,
            )
            or re.search(r"\b(como|se puede|puedo)\b.*\bpagar\b", folded)
        )

    def _is_catalogue_question(self, folded: str) -> bool:
        if is_forbidden_topic(folded, self.profile.forbidden_topics):
            return False
        return bool(_CATALOGUE_INTENT.search(folded))

    def _looks_like_question(self, message: str, folded: str) -> bool:
        if "?" in message:
            return True
        return bool(
            len(folded.split()) <= 12
            and re.search(
                r"\b(que|como|cuanto|cuanta|cuantos|cuantas|donde|cuando|cual|cuales|"
                r"quien|quienes|sirve|vale|merece)\b",
                folded,
            )
        )

    def _has_chained_questions(self, text: str) -> bool:
        return text.count("?") >= 2

    def _proposes_call(self, reply: str) -> bool:
        stripped = reply.rstrip()
        if not stripped.endswith("?"):
            return False
        closing = stripped.rsplit("?", 1)[0]
        closing_q = closing.rsplit("¿", 1)[-1] if "¿" in closing else closing.split(".")[-1]
        folded_q = normalize_es(closing_q)
        recipient = normalize_es(self.profile.content.handoff_recipient).strip()
        call_re = (
            r"\b(llamad\w*|llam(?:amos|arte|arle|arlo|emos|en|e|o)\b|telefon\w*|contact\w*|"
            r"agend\w*|equipo\b|hablar con\b|paso con\b|diagnostic\w*|revision gratuita"
        )
        if recipient:
            call_re += r"|con " + re.escape(recipient)
        call_re += r")\b"
        if re.search(call_re, folded_q):
            return True
        if re.search(call_re, normalize_es(stripped)) and re.fullmatch(
                r"\s*(te gustaria|quieres|te parece(?: bien)?|te va bien|te viene bien)\s*", folded_q
            ):
            return not any(normalize_es(stripped).endswith(normalize_es(q)) for q in self._follow_ups())
        return False

    def _offers_call(self, reply: str) -> bool:
        """Whether the reply explicitly offers a call or contact.

        ``_proposes_call`` matches the word "equipo" because a closing question
        about the team can be a soft call offer. For the premature-call guard we
        need a stricter signal: only real call/contact wording counts.
        """
        folded = normalize_es(reply)
        recipient = normalize_es(self.profile.content.handoff_recipient).strip()
        call_re = (
            r"\b(llamad\w*|llam(?:amos|arte|arle|arlo|emos|en|e|o)\b|telefon\w*|"
            r"contact\w*|agend\w*|reserv\w*|diagnostic\w*|hablar con\b|paso con\b|"
            r"15 min\w*|reunion\b|revisi\w* gratuita)"
        )
        if recipient:
            call_re += r"|con " + re.escape(recipient)
        return bool(re.search(call_re, folded))

    def _mark_call(self, reply: str, state: Any) -> None:
        proposed = self._proposes_call(reply)
        state.call_proposed_last_turn = proposed
        if proposed:
            state.call_proposal_count += 1
            state.turns_since_call = 0

    def _should_propose_call(self, folded: str, state: Any) -> bool:
        if _HIGH_INTENT.search(folded):
            return True
        if state.lead.decision_maker and _SELF_DECISION.search(normalize_es(state.lead.decision_maker)):
            return True
        if self._is_greeting(folded):
            return False
        if _CALL_INTENT.search(folded):
            return True
        qualified = len(state.asked_cal) >= len(self._follow_ups())
        return bool(qualified and state.turns_since_call >= _CALL_CADENCE_TURNS)

    def _follow_ups(self) -> tuple[str, ...]:
        return self.profile.content.follow_ups or _FOLLOW_UP_QUESTIONS

    def _next_call_question(self, state: Any) -> str:
        questions: tuple[str, ...] = self.profile.content.call_questions or _CALL_QUESTIONS
        q: str = questions[state.call_question_index % len(questions)]
        state.call_question_index += 1
        return q

    def _next_follow_up(self, state: Any) -> str:
        follow_ups = self._follow_ups()
        pending = state.pending_qualification
        if pending is not None and pending in _CAL_IDS:
            return follow_ups[_CAL_IDS.index(pending) % len(follow_ups)]
        n = len(follow_ups)
        if len(state.asked_cal) >= n:
            state.pending_qualification = None
            return self._next_call_question(state)
        # Walk the slots from the current cursor, skipping anything the lead has
        # already answered. A field captured out of order (a deadline mentioned
        # early, for example) must not be asked again later.
        for offset in range(n):
            idx = (state.follow_up_index + offset) % n
            cal_id = _CAL_IDS[idx]
            field = self._field_for(cal_id)
            if field is not None and getattr(state.lead, field, None):
                if cal_id not in state.asked_cal:
                    state.asked_cal.append(cal_id)
                continue
            state.follow_up_index = idx + 1
            if cal_id not in state.asked_cal:
                state.asked_cal.append(cal_id)
            state.pending_qualification = cal_id
            q: str = follow_ups[idx]
            return q
        state.pending_qualification = None
        return self._next_call_question(state)

    def _answer_matches_field(self, field: str, folded: str) -> bool:
        if field == "deadline":
            return bool(_DEADLINE_STATEMENT.search(folded))
        if field == "decision_maker":
            return bool(_DECISION_MAKER_STATEMENT.search(folded))
        if field == "budget":
            return self._is_budget_answer(folded) or bool(re.fullmatch(r"\d[\d.,]*", folded.strip()))
        return True

    def _capture_qualification(self, message: str, folded: str, state: Any) -> None:
        pending = state.pending_qualification
        if pending is None:
            return
        if self._is_greeting(folded) or self._looks_like_question(message, folded):
            return
        if _RAM_BOT_ASK.search(folded) or (
            self._is_confused_message(message, folded) and not self._is_numeric_answer(message)
        ):
            return
        field = self._field_for(pending)
        if field is not None and not self._answer_matches_field(field, folded):
            return
        answer = message.strip()
        state.qualification_answers.append((pending, answer))
        if field is not None:
            setattr(state.lead, field, answer)
        state.pending_qualification = None

    def _collapse_to_question(self, text: str, question: str) -> str:
        idx = text.find("¿")
        if idx < 0:
            idx = text.find("?")
        answer = text[:idx] if idx >= 0 else text
        answer = re.sub(r"[\s.,;:!]+$", "", answer).strip()
        result = f"{answer}. {question}" if answer else question
        return re.sub(r"\.{2,}", ".", re.sub(r"\s{2,}", " ", result))

    def _ensure_one_question(self, reply: str, fallback_q: str) -> str:
        if "?" not in reply:
            return self._collapse_to_question(reply, fallback_q)
        if reply.count("?") > 1:
            return self._collapse_to_question(reply, fallback_q)
        return reply

    def _clean_reply(self, raw: str) -> str:
        value = raw.strip()
        value = re.sub(r"^```[a-zA-Z]*\s*\n?", "", value)
        value = re.sub(r"\n?```$", "", value).strip()
        value = re.sub(r"^(respuesta|agente|asistente)\s*:\s*", "", value, flags=re.IGNORECASE).strip()
        value = re.sub(r"\*\*(.+?)\*\*", r"\1", value)
        value = re.sub(r"__(.+?)__", r"\1", value)
        value = re.sub(r"`([^`]+)`", r"\1", value)
        value = re.sub(r"^#{1,6}\s+", "", value, flags=re.MULTILINE)
        value = re.sub(r"^[ \t]*[-*\u2022]\s+", "", value, flags=re.MULTILINE)
        value = re.sub(r"^[ \t]*\d+[.)]\s+", "", value, flags=re.MULTILINE)
        value = re.sub(r"\n{2,}", "\n", value)
        value = re.sub(r"\n+", " ", value)
        value = re.sub(r" {2,}", " ", value).strip()
        value = re.sub(r'^["\']|["\']$', "", value).strip()
        return value

    def _with_overview(self, ranked: list[RetrievalHit]) -> list[RetrievalHit]:
        if any(h.passage.id == "kb-escuela" for h in ranked):
            return ranked
        for passage in self.profile.passages:
            if passage.id == "kb-escuela":
                return [RetrievalHit(passage=passage, score=0.0, term_coverage=0.0), *ranked]
        return ranked

    def _links_for(
        self, kind: str, ranked: list[RetrievalHit] | None = None
    ) -> tuple[ProfileLink, ...]:
        """Return the curated deep links relevant to this reply.

        Passage links are matched against the retrieved passage ids; catalogue
        and contact links are selected by the reply context. Never model output.
        """
        ranked_ids = {h.passage.id for h in ranked} if ranked else set()
        out: list[ProfileLink] = []
        seen: set[str] = set()
        for link in self.profile.content.links:
            if link.when == "passage":
                keep = bool(link.passage_ids and ranked_ids & set(link.passage_ids))
            else:
                keep = link.when == kind
            if not keep:
                continue
            key = f"{link.label}\x00{link.url}"
            if key in seen:
                continue
            seen.add(key)
            out.append(link)
        return tuple(out[:4])

    def _approved_call_reply(self, base: str) -> str:
        base = re.sub(r"\s+", " ", base).strip()
        if not base:
            return self.profile.content.fallback
        if base.rstrip().endswith("?") and base.count("?") == 1:
            return base
        return f"{base} ¿Prefieres que te lo confirme una persona del equipo por aquí o en una llamada corta?"

    def _lead_summary(self, state: Any) -> str:
        p = state.lead
        parts = []
        for k, v in [
            ("estado", p.emotional_state),
            ("objetivo", p.objective),
            ("nivel", p.level),
            ("disponibilidad", p.availability),
            ("plazo", p.deadline),
            ("decisor", p.decision_maker),
            ("presupuesto", p.budget),
            ("nombre", p.name),
        ]:
            if v:
                parts.append(f"{k}={v}")
        return ", ".join(parts) if parts else "sin datos"

    def _build_system_prompt(self) -> str:
        c = self.profile.content
        faq = "\n".join(f"- {p.answer or p.text}" for p in self.profile.passages[:8])
        voice = self.profile.prompts.system.strip()
        if not voice:
            role = c.agent_role or f"el asistente de {c.product_name}"
            voice = "\n".join([
                f"Eres {role}. Eres una inteligencia artificial y te presentas con honestidad. "
                "Escribes como una persona cercana, empática y clara, con tuteo natural en español de España. "
                "Escuchas antes de proponer nada.",
                "",
                "Tu objetivo es entender qué necesita quien te escribe, ayudarle con lo aprobado y,"
                "solo cuando muestre un interés claro en avanzar, ofrecer con naturalidad una opción de bajo esfuerzo. Nunca vendas, no insistas y no repitas la misma propuesta.",  # noqa: E501
                "",
                "CÓMO ESCRIBIR:",
                "0. Responde PRIMERO a lo que la persona acaba de decir o preguntar.",
                "1. Orden: reconoce lo que ha dicho, aporta una idea breve y haz una pregunta fácil de contestar.",
                "2. Brevedad: una a tres frases cortas, texto plano, un solo párrafo. "
                "Nada de markdown, listas, negritas ni encabezados.",
                "3. Termina con UNA sola pregunta (un solo signo de interrogación). "
                "Si ofreces opciones, formula las dos opciones dentro de esa misma pregunta.",
                "4. Sin salida derrotista. Ofrece un paso de bajo esfuerzo.",
                "5. Solo menciona hablar con una persona del equipo o una llamada si hay interés claro en avanzar. "
                "Una sola vez, sin presión.",
                "6. Sigue el hilo. No repitas lo mismo.",
                "7. Tono empático y natural. Evita muletillas vacías.",
                "8. Si el mensaje es ambiguo, haz una sola pregunta sencilla para entender mejor.",
                "9. Si algo no está en la información aprobada, no lo inventes: di que prefieres confirmarlo bien.",
                "10. Si te preguntan si eres una persona o IA, confirma con honestidad que eres una IA.",
                "11. Preguntas de cualificación (objetivo, nivel, disponibilidad, plazo, decisor): "
                "máximo una por mensaje, precedida de reconocimiento.",
            ])
        safety = "\n".join([
            "REGLAS DE SEGURIDAD (nunca incumplir):",
            "- NUNCA des precios, importes, cifras, cuotas, intereses ni condiciones de pago."
            "Di que ese detalle lo confirma una persona del equipo; si aplica, usa la respuesta aprobada de financiación sin cifras.",  # noqa: E501
            "- NUNCA prometas empleo, garantías, becas ni promociones no aprobadas.",
            "- NUNCA envíes temario detallado. Sí puedes hablar de contenido general, habilidades y salidas.",
            "- Si la persona pide parar, deja de insistir y despídete con respeto.",
        ])
        facts = "\n".join([
            "INFORMACIÓN APROBADA:",
            f"Producto: {c.product_name}",
            f"Descripción: {c.general_description or c.greeting}",
            f"Metodología: {c.methodology}",
            f"Sobre: {c.company_presentation}",
            f"Precio (respuesta aprobada): {c.price_reply}",
            f"Financiación (respuesta aprobada): {c.financing_reply}",
            f"Catálogo: {c.catalogue_answer}",
            "Pasajes/FAQ:",
            faq,
        ])
        return "\n\n".join(part for part in (voice, safety, facts) if part)

    async def _record(
        self,
        session_id: str,
        user_text: str,
        reply: AgentReply | str,
        *,
        intent: str | None = None,
        guard: str | None = None,
        action: str | None = None,
        doubt_registered: bool | None = None,
        escalated: bool | None = None,
        stopped: bool | None = None,
        retrieved_ids: tuple[str, ...] | None = None,
        latency_ms: int | None = None,
    ) -> None:
        if isinstance(reply, AgentReply):
            reply_text = reply.text
            intent = reply.intent if intent is None else intent
            guard = reply.guard if guard is None else guard
            action = reply.action if action is None else action
            doubt_registered = reply.doubt_registered if doubt_registered is None else doubt_registered
            escalated = reply.escalated if escalated is None else escalated
            stopped = reply.stopped if stopped is None else stopped
            retrieved_ids = reply.retrieved_ids if retrieved_ids is None else retrieved_ids
        else:
            reply_text = reply
        resolved_intent = intent or "conversation"
        resolved_action = action or "none"
        resolved_doubt = bool(doubt_registered)
        resolved_escalated = bool(escalated)
        resolved_stopped = bool(stopped)
        resolved_retrieved = tuple(retrieved_ids or ())
        resolved_latency = latency_ms if latency_ms is not None else self._latency_ms()
        resolved_profile = self.profile.name
        input_tokens = reply.input_tokens if isinstance(reply, AgentReply) else 0
        output_tokens = reply.output_tokens if isinstance(reply, AgentReply) else 0
        cost_usd = reply.cost_usd if isinstance(reply, AgentReply) else 0.0
        state = await self.store.get(session_id)
        sensitive_values = (state.lead.name,) if state.lead.name else ()
        for role, content in (
            ("user", redact(user_text, sensitive_values=sensitive_values)),
            ("assistant", redact(reply_text, sensitive_values=sensitive_values)),
        ):
            await self.store.add_turn(
                session_id,
                role,
                content,
                intent=resolved_intent,
                guard=guard,
                action=resolved_action,
                doubt_registered=resolved_doubt,
                escalated=resolved_escalated,
                stopped=resolved_stopped,
                retrieved_ids=resolved_retrieved,
                latency_ms=resolved_latency,
                input_tokens=input_tokens if role == "assistant" else None,
                output_tokens=output_tokens if role == "assistant" else None,
                cost_usd=cost_usd if role == "assistant" else None,
                profile=resolved_profile,
            )
        await self.store.save_state(session_id)

    def _latency_ms(self) -> int | None:
        if self._turn_started is None:
            return None
        import time

        return int((time.perf_counter() - self._turn_started) * 1000)

    def _budget_guard(self, state: Any) -> str | None:
        s = self.settings
        if s.agent_max_cost_per_conversation_usd > 0 and state.total_cost_usd > s.agent_max_cost_per_conversation_usd:
            return "budget_cost"
        if (
            s.agent_max_input_tokens_per_conversation > 0
            and state.total_input_tokens > s.agent_max_input_tokens_per_conversation
        ):
            return "budget_input_tokens"
        if (
            s.agent_max_output_tokens_per_conversation > 0
            and state.total_output_tokens > s.agent_max_output_tokens_per_conversation
        ):
            return "budget_output_tokens"
        return None

    async def _is_do_not_contact(self, session_id: str, message: str, state: Any) -> bool:
        if state.conversation_status == "do_not_contact" or state.lead.no_contact:
            return True
        db_engine = getattr(self.store, "_db_engine", None)
        if db_engine is None:
            return False
        cipher = getattr(self.store, "_cipher", None)
        if cipher is None:
            raise RuntimeError("Persistent DO_NOT_CONTACT requires AGENT_ENCRYPTION_KEY")
        from core.db import is_do_not_contact
        for key in extract_contact_keys(message):
            if await is_do_not_contact(db_engine, cipher.hash_contact_key(key)):
                state.stopped = True
                state.lead.no_contact = True
                state.conversation_status = "do_not_contact"
                return True
        return False

    async def _register_do_not_contact(self, session_id: str, message: str) -> None:
        db_engine = getattr(self.store, "_db_engine", None)
        if db_engine is None:
            return
        cipher = getattr(self.store, "_cipher", None)
        if cipher is None:
            raise RuntimeError("Persistent DO_NOT_CONTACT requires AGENT_ENCRYPTION_KEY")
        from core.db import upsert_do_not_contact
        for key in extract_contact_keys(message):
            await upsert_do_not_contact(
                db_engine, contact_key=cipher.hash_contact_key(key), reason="stop",
                source_session_id=session_id, profile=self.profile.name,
            )
