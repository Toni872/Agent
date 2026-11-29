"""BM25 retrieval over profile knowledge-base passages.

Behavior-parity retrieval adapted to Agent Core's profile-driven architecture.
The core owns ranking, thresholds, forbidden-topic gate, and Spanish tokenization.
Profiles may add forbidden topics but can never relax the global ones.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from re import Pattern
from typing import Literal

from core.profile import KbPassage
from core.text import tokenize_es

BM25_K1 = 1.5
BM25_B = 0.75
MIN_BM25_SCORE = 1.0
MIN_TERM_COVERAGE = 0.5
RAG_TOP_K = 4

RetrievalRefusal = Literal["forbidden-topic", "below-threshold"] | None

# Topics that must always escalate/register doubt. Patterns are tested against
# folded accent-free Spanish text.
FORBIDDEN_TOPIC_PATTERNS: tuple[tuple[str, Pattern[str]], ...] = (
        (
        "price",
        re.compile(
            r"\b(cuesta|cuestan|coste|costos|precio|precios|importe|importes|euros?|tarifas?|valor de|pagar|pago|caro|"
            r"barato|carisimo|gratis|gratuita|gratuito|presupuesto|mas barato|dinero)\b"
        ),
    ),
    (
        "compensation",
        re.compile(
            r"\b(cobr\w*|pagan|pagas|remunera\w*|retribu\w*|sueldo|nominas?|salario\w*)\b"
        ),
    ),
        (
        "financing",
        re.compile(
            r"\b(financia\w*|financiar(?:se)?|cuotas?|mensualidades?|a plazos|pago a plazos|condiciones?"
            r"de pago|forma de pago|intereses?|aplaz\w*|becas?|subvencion\w*|descuentos?|promocion\w*|"
            r"sin intereses|interes cero|plan de pago)\b"
        ),
    ),
    (
        "course-duration",
        re.compile(
            r"\b(cuanto dura|cuanto duran|cuanto tiempo|duracion|cuantos meses|cuantas semanas|meses|semanas)\b"
        ),
    ),
    ("course-hours", re.compile(r"\b(?:cuantas horas|cuantos horas|horas lectivas|horas)\b")),
    (
        "start-dates-and-schedule",
        re.compile(
            "\b(cuando empieza|cuando comienza|cuando hay|fecha de inicio|fecha de comienzo|convocatorias?|calendario"
            "|dedicacion|empezar el|empieza el|empieza la|empezar la|arranque)\b"
        ),
    ),
    (
        "refunds",
        re.compile(r"\b(devolucion|devolver|devuelvo|devuelven|devuelves|reembolso|me devuelven)\b"),
    ),
    (
        "physical-location",
        re.compile(
            r"\b(sede|oficina|direccion|ubicacion|local fisico|donde esta la academia|"
            r"donde queda la academia|donde se encuentra)\b"
        ),
    ),
    (
        "detailed-syllabus",
        re.compile(
            "\b(temario|temarios|modulos|unidades|plan de estudios|programa de estudios|syllabus|que se estudia|que s"
            "e da|contenido detallado|programa detallado)\b"
        ),
    ),
    (
        "entry-requirements",
        re.compile(
            "\b(requisitos de acceso|requisitos tecnicos|que equipo necesito|que ordenador|que necesito para entrar|e"
            "quipo necesario|portatil)\b"
        ),
    ),
    (
        "internship-conditions",
        re.compile(
            "\b(cuanto duran las practicas|cuanto pagan|cuanto cobra|remuneracion|remunerado|cuanto me pagan|donde ha"
            "go las practicas|empresa donde hago|condiciones del convenio|condiciones de las practicas|condiciones del acuerdo)\b"  # noqa: E501
        ),
    ),
)

STOPWORDS: frozenset[str] = frozenset(
    {
        "a", "al", "algo", "algun", "alguna", "algunas", "alguno", "algunos", "alla",
        "ante", "antes", "aqui", "asi", "aun", "aunque", "bajo", "bien", "cada", "casi",
        "como", "con", "contra", "cual", "cuales", "cualquier", "cuando", "cuanto",
        "cuanta", "cuantos", "cuantas", "de", "del", "demas", "dentro", "desde", "despues",
        "dice", "dicho", "donde", "dos", "el", "ella", "ellas", "ello", "ellos", "en",
        "entonces", "entre", "era", "eran", "eres", "es", "esa", "esas", "ese", "eso",
        "esos", "esta", "estaba", "estan", "estar", "estas", "este", "esto", "estos",
        "estoy", "fue", "fueron", "ha", "habia", "han", "hasta", "hay", "haya", "he",
        "haces", "hacia", "igual", "incluso", "la", "las", "le", "les", "lo", "los",
        "mas", "me", "mediante", "menos", "mi", "mis", "mientras", "mucho", "muy", "nada",
        "ni", "no", "nos", "nuestra", "nuestro", "o", "os", "otra", "otras", "otro",
        "otros", "para", "pero", "poco", "por", "porque", "puede", "pueden", "puedes",
        "puedo", "que", "quien", "quienes", "se", "segun", "ser", "si", "sido", "sin",
        "sobre", "solo", "soy", "su", "sus", "tal", "tampoco", "tengo", "tienes", "tiene",
        "todo", "todos", "tras", "tu", "tus", "un", "una", "uno", "unos", "unas", "usted",
        "va", "vamos", "van", "ver", "vez", "y", "ya", "yo", "anda", "dame", "dime",
        "diras", "diria", "dar", "daria", "dan", "digo", "dijiste", "hace", "haci",
        "hacen", "pasa", "pasas", "pues", "quedo", "quiere", "quieren", "quieres",
        "quiero", "sabe", "saben", "saber", "sepas", "sigo", "somos", "suelen", "tenga",
        "tienen", "vengo", "cuentame", "contame", "porfa", "favor", "gracias", "vale", "ok",
        "okey", "claro", "perfecto", "hola", "buenas", "buenos", "oye", "adios", "chao",
        "luego", "ahora", "siempre", "nunca", "tambien", "mismo", "misma", "aquellos",
        "aquel", "aquella", "alli", "ahi", "tales", "dicha",
    }
)


@dataclass(frozen=True)
class RetrievalHit:
    passage: KbPassage
    score: float
    term_coverage: float


@dataclass(frozen=True)
class RetrievalOutcome:
    match: RetrievalHit | None
    best: RetrievalHit | None
    refusal: RetrievalRefusal


def _stem(token: str) -> str:
    value = token
    if len(value) > 4 and value.endswith(("ces", "ses", "xes", "zes")):
        value = value[:-2]
    if len(value) > 3 and value.endswith("s"):
        value = value[:-1]
    return value


def content_tokens(text: str) -> list[str]:
    tokens: list[str] = []
    for raw in tokenize_es(text):
        token = _stem(raw)
        if token and token not in STOPWORDS:
            tokens.append(token)
    return tokens


def _same_term(a: str, b: str) -> bool:
    if a == b:
        return True
    shortest = min(len(a), len(b))
    if shortest < 6 or abs(len(a) - len(b)) > 3:
        return False
    common = 0
    while common < shortest and a[common] == b[common]:
        common += 1
    return common >= 6


class BM25Index:
    """BM25 scorer over profile passages."""

    def __init__(self, passages: tuple[KbPassage, ...], k1: float = BM25_K1, b: float = BM25_B) -> None:
        self._passages = passages
        self._k1 = k1
        self._b = b
        self._docs = [content_tokens(passage.retrieval_text) for passage in passages]
        self._avg_dl = sum(len(doc) for doc in self._docs) / len(self._docs) if self._docs else 0.0
        self._doc_freq: dict[str, int] = {}
        for doc in self._docs:
            for token in set(doc):
                self._doc_freq[token] = self._doc_freq.get(token, 0) + 1
        self._n = len(self._docs)

    def score(self, query: str) -> list[RetrievalHit]:
        terms = list(dict.fromkeys(content_tokens(query)))
        if not terms or self._n == 0:
            return []
        hits: list[RetrievalHit] = []
        for doc, passage in zip(self._docs, self._passages, strict=True):
            doc_len = len(doc)
            total = 0.0
            matched = 0
            for term in terms:
                tf = sum(1 for token in doc if _same_term(token, term))
                if tf == 0:
                    continue
                matched += 1
                df = sum(1 for token, freq in self._doc_freq.items() if _same_term(token, term) for _ in [0])
                # df above double-counts by term keys; compute properly
                df = 0
                for other in self._docs:
                    if any(_same_term(t, term) for t in set(other)):
                        df += 1
                idf = math.log(1 + (self._n - df + 0.5) / (df + 0.5))
                denominator = tf + self._k1 * (1 - self._b + self._b * doc_len / self._avg_dl)
                total += idf * ((tf * (self._k1 + 1)) / denominator)
            if matched == 0:
                continue
            hits.append(RetrievalHit(passage=passage, score=total, term_coverage=matched / len(terms)))
        hits.sort(key=lambda hit: (hit.score, hit.term_coverage), reverse=True)
        return hits


def is_forbidden_topic(query: str, extra_patterns: tuple[str, ...] = ()) -> str | None:
    from core.text import normalize_es

    folded = normalize_es(query)
    asks_completion_window = bool(
        re.search(r"\b(completar|terminar|finalizar|acabar)\b", folded)
        and re.search(r"\b(cuanto|cuantos|cuantas|tiempo|plazo|duracion|ano|anos|meses|semanas)\b", folded)
    )
    for name, pattern in FORBIDDEN_TOPIC_PATTERNS:
        if pattern.search(folded) and not (name == "course-duration" and asks_completion_window):
            return name
    for extra in extra_patterns:
        if re.search(extra, folded, re.IGNORECASE):
            return "profile-forbidden"
    return None


def retrieve(
    index: BM25Index,
    query: str,
    *,
    min_score: float = MIN_BM25_SCORE,
    min_coverage: float = MIN_TERM_COVERAGE,
    top_k: int = RAG_TOP_K,
    extra_forbidden: tuple[str, ...] = (),
) -> RetrievalOutcome:
    forbidden = is_forbidden_topic(query, extra_forbidden)
    hits = index.score(query)
    best = hits[0] if hits else None
    if forbidden is not None:
        return RetrievalOutcome(match=None, best=best, refusal="forbidden-topic")
    filtered = [hit for hit in hits if hit.score >= min_score and hit.term_coverage >= min_coverage]
    match = filtered[0] if filtered else None
    return RetrievalOutcome(
        match=match,
        best=best,
        refusal=None if match is not None else "below-threshold",
    )


def retrieve_top_k(
    index: BM25Index,
    query: str,
    k: int = RAG_TOP_K,
    extra_forbidden: tuple[str, ...] = (),
) -> list[RetrievalHit]:
    if is_forbidden_topic(query, extra_forbidden) is not None:
        return []
    hits = index.score(query)
    filtered = [hit for hit in hits if hit.score >= MIN_BM25_SCORE and hit.term_coverage >= MIN_TERM_COVERAGE]
    return filtered[:k]
