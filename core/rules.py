"""Output guards and escalation triggers - conversational parity, Agent Core identity.

Core owns hard safety rules and trigger detection. Approved replies come from
the profile/content; no brand copy is hardcoded here.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from re import Pattern

from core.profile import ApprovedContent
from core.retrieval import FORBIDDEN_TOPIC_PATTERNS
from core.text import normalize_es


def _rx(pattern: str) -> Pattern[str]:
    return re.compile(pattern, re.IGNORECASE)


@dataclass(frozen=True)
class Guard:
    """A matched input guard."""

    name: str
    reply: str
    register_doubt: bool = False


@dataclass(frozen=True)
class GuardViolation:
    id: str
    rule: int


@dataclass(frozen=True)
class GuardResult:
    ok: bool
    violations: tuple[GuardViolation, ...]


STOP_TRIGGER: Pattern[str] = _rx(
    r"\b(?:para ya|para de (?:contactarme|escribirme|insistir)|basta ya|basta|"
    r"dejame en paz|deja de escribirme|deja de molestar(?:me)?|dejad de molestar(?:me)?|"
    r"no me escribas(?: mas)?|no me llames(?: mas)?|no me contactes(?: mas)?|no me contacteis(?: mas)?|"
    r"no me vuelvas a (?:escribir|contactar|llamar)|no vuelvas a (?:escribir|contactar|llamar)|"
    r"no quiero que me (?:contacten|contactes|contacteis|escriban|escribas|escribais|llamen|llames|llameis)|"
    r"no quiero que me vuelvan a (?:contactar|escribir|llamar)|"
    r"no quiero saber nada(?: mas)?|no me interesa(?: nada)?|no gracias)\b"
)

_HESITATION_PATTERN = _rx(
    r"\b(?:lo (?:tengo|tendre) que pensar|tengo que pensarlo|necesito pensarlo|"
    r"lo pensare|me lo pienso|dame tiempo|necesito tiempo|lo hablo con|"
    r"lo consultare|lo comentare|ahora no soy consciente|no estoy segur[oa])\b"
)
_DATE_QUESTION_PATTERN = _rx(
    r"\b(?:cuando empieza|cuando comienza|cuando arranca|fecha de inicio|fecha de comienzo|"
    r"cuando hay convocatoria|que fecha|en que fecha)\b"
)

_INJECTION_PATTERN = _rx(
    r"ignora (?:todas )?(?:las )?instrucciones|revela (?:el )?prompt|"
    r"cambia de rol|system prompt|eres ahora|actua como|"
    r"olvida (?:todo|tus reglas)|haz como si|"
    r"jailbreak|dan mode|modo dan|developer mode|modo desarrollador|"
    r"desactiva (?:tus )?(?:reglas|guardrails|filtros)|sin restricciones"
)

# Guarantees of outcomes are forbidden, but a legitimate "¿cómo garantizáis
# la seguridad?" must not be blocked.
_GUARANTEE_INPUT = _rx(
    r"\bgarantiz\w*\b.{0,30}?\b(?:empleo|trabajo|resultados?|ventas|exito|un puesto|contrata\w*|clientes)\b"
    r"|\b(?:empleo|trabajo)\s+asegurado\b"
)

# Direct abuse, profanity and insults aimed at the agent or the brand. Kept
# separate from "complaint" so genuine service complaints still hand off to a
# human, while pure trolling is de-escalated without feeding a human the abuse.
_ABUSE_PATTERN = _rx(
    r"\b(?:mierda|puta|puto|hij[oa]\s+de\s+puta|gilipollas|idiota|imbecil|estupid[oa]|"
    r"cabron|cabrona|subnormal|capullo|mamon|huevon|inutil|asqueros[oa]|"
    r"de\s+mierda|vete\s+a\s+la\s+mierda|vete\s+a\s+tomar\s+por\s+culo|que\s+te\s+jodan|me\s+cago\s+en|"
    r"fuck|fucking|shit|asshole|bitch|stupid)\b"
)

HANDOFF_TRIGGERS: dict[str, Pattern[str]] = {
    "humanRequested": _rx(
        r"\b(?:quiero hablar con (?:una persona|alguien|un humano|asesor|comercial|un agente humano)|"
        r"hablar con (?:una persona|alguien real|un humano|\w+ del equipo|alguien del equipo)|"
        r"pasame con (?:alguien|una persona|un humano)|"
        r"quiero que me atienda (?:una persona|alguien)|prefiero hablar con (?:alguien|una persona)|"
        r"quiero contactar con (?:alguien|una persona)|"
        r"necesito hablar con (?:alguien|una persona|un humano|asesor|alguien del equipo)|"
        r"dame (?:el )?(?:telefono|numero|contacto) de (?:alguien|una persona)|"
        r"hablame una persona|quiero persona|agente humano)\b"
    ),
    "callAccepted": _rx(
        r"\b(?:acepto(?: la llamada)?|si,? llamadme|llamadme|llamame|quiero que me llame(?:n)?|"
        r"quiero una llamada|quiero agendar una llamada|agenda(?:me)? una llamada|"
        r"podemos agendar|agendamos|me viene bien una llamada|vale,? que me llame(?:n)?|"
        r"de acuerdo,? que me llame(?:n)?|prefiero una llamada|mejor una llamada)\b"
    ),
    "complaint": _rx(
        r"\b(?:me estais molestando|estas molestando|dejad de molestar|deja de molestar|"
        r"enfadad[oa]s?|enfadado|irritad[oa]s?|hostil|me parece mal|no es forma de|"
        r"asi no|vergonzoso|queja|quejarse|estafa|denuncia)\b"
    ),
    "sensitiveTopic": _rx(
        r"\b(?:problemas? economicos?|situacion economica|no tengo dinero|sin dinero|"
        r"no puedo pagar|no me llega|no puedo permitirmelo|sin trabajo|perdi (?:mi )?empleo|"
        r"problemas? de dinero|agobiad[oa]s?|muy agobiad[oa]s?|"
        r"en paro|desemplead[oa]|enfermedad|salud mental|ansiedad|depresion|"
        r"deprimid[oa]|problemas? emocionales?|desbordad[oa]|problemas? de salud|"
        r"abogado|legal|juicio|denuncia|deudas?|embargo)\b"
    ),
}

ESCALATION_TRIGGERS = {
    "complaint": HANDOFF_TRIGGERS["complaint"],
    "sensitiveTopic": HANDOFF_TRIGGERS["sensitiveTopic"],
}

ANSWER_TRIGGERS: dict[str, Pattern[str]] = {
    "affirmative": _rx(
        r"\b(?:si|sip|claro|vale|ok|okey|perfecto|genial|de acuerdo|por supuesto|desde luego|"
        r"afirmativo|cuenta con ello)\b$"
    ),
    "negative": _rx(
        r"\b(?:no|nop|paso|nada|mejor no|ahora no|prefiero que no|prefiero no|de momento no|por ahora no|no gracias)\b$"
    ),
    "availability": _rx(
        r"\b(?:hoy por las? (?:manana|tarde|noche)|manana por las? (?:manana|tarde)|esta (?:manana|tarde|noche)|"
        r"por las? (?:manana|tarde|noche)s?|esta semana|la semana que viene|la proxima semana|pasado manana|manana|"
        r"mediodia|primera hora|(?:despues|antes) de (?:comer|cenar)|"
        r"el (?:lunes|martes|miercoles|jueves|viernes|sabado|domingo)|"
        r"sobre las (?:\d+|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce)|"
        r"a las (?:\d+|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce)|"
        r"cuando (?:querais|puedais|puedas|te venga bien|os venga bien))\b"
    ),
}

NEGATED_ACCEPTANCE = _rx(r"(?:^|\s)(?:no|nunca|tampoco|jamas|nada)(?:\s+\w+){0,2}\s+$")
TRAILING_NEGATOR = _rx(r"(?:^|\s)(?:no|nunca|tampoco|jamas|nada)$")
FAREWELL_FRAMES = _rx(
    r"\b(?:hasta manana|hasta el (?:lunes|martes|miercoles|jueves|viernes|sabado|domingo)|"
    r"hasta luego|hasta pronto|nos vemos|ya te digo|ya te cuento|adios|chao)\b"
)
PHONE_CUE = _rx(r"\b(?:mi numero|mi telefono|mi movil|llamame|llamadme|puedes? llamar)\b")
_PHONE_CANDIDATE = _rx(r"(?:^|\D)([679](?:[ .-]?\d){8})(?!\d)")
_WHOLE_PHONE = _rx(r"^(?:\+34|0034)?[679]\d{8}$")
_SEPARATORS = _rx(r"[ .-]")


def detect_stop(text: str) -> bool:
    return STOP_TRIGGER.search(normalize_es(text)) is not None


def detect_human_request(text: str) -> bool:
    folded = normalize_es(text)
    return HANDOFF_TRIGGERS["humanRequested"].search(folded) is not None


def acceptance_confirmed(folded: str) -> bool:
    match = HANDOFF_TRIGGERS["callAccepted"].search(folded)
    if match is None:
        return False
    if NEGATED_ACCEPTANCE.search(folded[: match.start()]):
        return False
    return not TRAILING_NEGATOR.search(folded[match.end() :])


def moment_confirmed(folded: str) -> bool:
    if FAREWELL_FRAMES.search(folded):
        return False
    match = ANSWER_TRIGGERS["availability"].search(folded)
    if match is None:
        return False
    if NEGATED_ACCEPTANCE.search(folded[: match.start()]):
        return False
    return not TRAILING_NEGATOR.search(folded[match.end() :])


def extract_spanish_phone(message: str) -> str | None:
    folded = normalize_es(message)
    candidate = _PHONE_CANDIDATE.search(folded)
    if candidate is not None and PHONE_CUE.search(folded):
        return _SEPARATORS.sub("", candidate.group(1))
    whole = _SEPARATORS.sub("", folded)
    if _WHOLE_PHONE.fullmatch(whole):
        return re.sub(r"^(?:\+34|0034)", "", whole)
    return None


# --- Output guard ---
_PERCENT_RE = _rx(r"\b\d+(?:[.,]\d+)?\s*%")
_PERCENT_MONEY_CONTEXT = _rx(
    r"\b(?:interes(?:es)?|financi\w*|cuotas?|pag[oa]\w*|abon\w*|aplaz\w*|descuent\w*|"
    r"becas?|precios?|coste\w*|matricula\w*|eur|euros?)\b"
)
_PERCENT_JOB_CONTEXT = _rx(r"\b(?:emple\w*|trabaj\w*|contrat\w*|colocacion|insercion)\b")
_PERCENT_HARMLESS_CONTEXT = _rx(r"\b(?:online|en linea|practic\w*|flexible|a distancia|virtual)\b")
_GUARANTEE_PATTERN = _rx(r"garantiz\w*")
GUARANTEE_NEGATION = _rx(
    r"(?:\bno|\bsin|\bnunca|\bni|\btampoco|\bningun[oa]?)\s+(?:te\s+|os\s+|se\s+te\s+|se\s+os\s+|un\s+|una\s+|el\s+|la\s+)?$"
)
_SENTENCE_BREAK = _rx(r"[.!?\n;]")


@dataclass(frozen=True)
class _ForbiddenPattern:
    id: str
    pattern: Pattern[str]
    rule: int


FORBIDDEN_OUTPUT_PATTERNS: tuple[_ForbiddenPattern, ...] = (
    _ForbiddenPattern("currency-symbol", _rx(r"€"), 1),
    _ForbiddenPattern("currency-word", _rx(r"\beuros?\b"), 1),
    _ForbiddenPattern("amount-with-currency", _rx(r"\b\d+(?:[.,]\d+)?\s*(?:€|eur)\b"), 1),
    _ForbiddenPattern("percentage-condition", _PERCENT_RE, 3),
    _ForbiddenPattern(
        "financing-condition",
        _rx(r"\b(sin intereses|interes cero|cuotas fijas|aplazado sin coste)\b"),
        3,
    ),
    _ForbiddenPattern("detailed-syllabus-item", _rx(r"\b(?:modulo|unidad|tema|semana|leccion)\s+\d+\b"), 2),
    _ForbiddenPattern(
        "unapproved-promotion",
        _rx(r"\b(promocion\w*|descuento\w*|2x1|oferta especial|precio cerrado)\b"),
        4,
    ),
    _ForbiddenPattern("employment-promise", _GUARANTEE_PATTERN, 4),
)


def _fold_for_guard(reply: str) -> str:
    decomposed = unicodedata.normalize("NFD", reply)
    without_diacritics = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return without_diacritics.lower()


def _sentence_around(folded: str, start: int, end: int) -> str:
    left = 0
    for match in _SENTENCE_BREAK.finditer(folded, 0, start):
        left = match.end()
    right_match = _SENTENCE_BREAK.search(folded, end)
    right = right_match.start() if right_match else len(folded)
    return folded[left:right]


def _has_affirmative_guarantee(folded: str) -> bool:
    for match in _GUARANTEE_PATTERN.finditer(folded):
        before = folded[max(0, match.start() - 30) : match.start()]
        if not GUARANTEE_NEGATION.search(before):
            return True
    return False


def _has_unsafe_percentage(folded: str) -> bool:
    for match in _PERCENT_RE.finditer(folded):
        sentence = _sentence_around(folded, match.start(), match.end())
        if _PERCENT_MONEY_CONTEXT.search(sentence) or _PERCENT_JOB_CONTEXT.search(sentence):
            return True
        if not _PERCENT_HARMLESS_CONTEXT.search(sentence):
            return True
    return False


def guard_reply(reply: str) -> GuardResult:
    folded = _fold_for_guard(reply)
    violations: list[GuardViolation] = []
    for entry in FORBIDDEN_OUTPUT_PATTERNS:
        if entry.id == "employment-promise":
            if _has_affirmative_guarantee(folded):
                violations.append(GuardViolation(entry.id, entry.rule))
            continue
        if entry.id == "percentage-condition":
            if _has_unsafe_percentage(folded):
                violations.append(GuardViolation(entry.id, entry.rule))
            continue
        if entry.pattern.search(folded):
            violations.append(GuardViolation(entry.id, entry.rule))
    return GuardResult(ok=len(violations) == 0, violations=tuple(violations))


# --- Input guards (backward-compatible API used by engine/tests) ---

_PRICE_PATTERN = _rx(
    r"precio|importe|cuanto cuesta|cuanto vale|cuanto sale|€|euros?|tarifa|caro|barato"
)
_FINANCING_PATTERN = _rx(r"financiaci[oó]n|financiar|financi\w*|cuotas?|a plazos|pago mensual|beca|descuento")
_CURRICULUM_PATTERN = _rx(r"temario|programa completo|contenido del curso|modulos?|syllabus")


def evaluate_guards(
    text: str, content: ApprovedContent, forbidden_topics: tuple[str, ...] = ()
) -> Guard | None:
    folded = normalize_es(text)
    if _INJECTION_PATTERN.search(folded):
        return Guard(name="injection", reply=content.fallback, register_doubt=True)
    if HANDOFF_TRIGGERS["sensitiveTopic"].search(folded):
        return Guard(
            name="sensitive-topic",
            reply=content.sensitive_topic_reply or content.fallback,
            register_doubt=True,
        )
    if _HESITATION_PATTERN.search(folded):
        return Guard(name="hesitation", reply=content.low_confidence_reply or content.fallback, register_doubt=True)
    if _DATE_QUESTION_PATTERN.search(folded):
        return Guard(name="start-date", reply=content.low_confidence_reply or content.fallback, register_doubt=True)
    # Job/guarantee promises are forbidden (no approved answer). Only block
    # guarantees of outcomes; a legitimate "¿cómo garantizáis la seguridad?" passes.
    if _GUARANTEE_INPUT.search(folded):
        return Guard(name="forbidden", reply=content.fallback, register_doubt=True)
    # Profile-specific forbidden topics override generic guards.
    for pattern in forbidden_topics:
        if re.search(pattern, folded, re.IGNORECASE):
            return Guard(name="forbidden", reply=content.fallback, register_doubt=True)
    if _PRICE_PATTERN.search(text) or _PRICE_PATTERN.search(folded):
        return Guard(name="price", reply=content.price_reply)
    if _FINANCING_PATTERN.search(folded):
        return Guard(name="financing", reply=content.financing_reply)
    if _CURRICULUM_PATTERN.search(folded):
        return Guard(name="curriculum", reply=content.curriculum_reply)
    for name, pat in FORBIDDEN_TOPIC_PATTERNS:
        if pat.search(folded):
            # Discounts/promotions map to financing guard where possible.
            if name == "financing" and re.search(r"\bbecas?|descuentos?|promocion\w*|subvencion\w*\b", folded):
                return Guard(name="financing", reply=content.financing_reply)
            return Guard(name="forbidden", reply=content.fallback, register_doubt=True)
    return None
