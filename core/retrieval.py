"""Hybrid retrieval over profile knowledge-base passages.

Implements guide §7 pragmatically without new dependencies:
- Lexical BM25 index
- Lightweight local bag-of-words vector index (cosine) for hybrid fusion
- Reciprocal Rank Fusion (RRF) between lexical and vector rankings
- Simple reranker over top-N using fused score + term coverage + metadata fit
- Filters: tipo, etapa, vigencia/expiry
- Forbidden-topic gate and below-threshold refusal

Profiles may add forbidden topics but can never relax the global ones.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from datetime import date
from re import Pattern
from typing import Literal

from core.profile import KbPassage
from core.text import tokenize_es

BM25_K1 = 1.5
BM25_B = 0.75
MIN_BM25_SCORE = 1.0
MIN_TERM_COVERAGE = 0.5
RAG_TOP_K = 4
RAG_TOP_N = 20
RRF_K = 60
MIN_FUSED_SCORE = 0.01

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
            r"\b(cuando empieza|cuando comienza|cuando hay|fecha de inicio|fecha de comienzo|convocatorias?|calendario"
            r"|dedicacion|empezar el|empieza el|empieza la|empezar la|arranque)\b"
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
            r"\b(temario|temarios|modulos|unidades|plan de estudios|programa de estudios|syllabus|que se estudia|que s"
            r"e da|contenido detallado|programa detallado)\b"
        ),
    ),
    (
        "entry-requirements",
        re.compile(
            r"\b(requisitos de acceso|requisitos tecnicos|que equipo necesito|que ordenador|que necesito para entrar|e"
            r"quipo necesario|portatil)\b"
        ),
    ),
    (
        "internship-conditions",
        re.compile(
            r"\b(cuanto duran las practicas|cuanto pagan|cuanto cobra|remuneracion|remunerado|cuanto me pagan|donde ha"
            r"go las practicas|empresa donde hago|condiciones del convenio|condiciones de las practicas|condiciones del acuerdo)\b"  # noqa: E501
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
    lexical_score: float = 0.0
    vector_score: float = 0.0
    fused_score: float = 0.0


@dataclass(frozen=True)
class RetrievalOutcome:
    match: RetrievalHit | None
    best: RetrievalHit | None
    refusal: RetrievalRefusal
    hits: tuple[RetrievalHit, ...] = field(default_factory=tuple)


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



def _parse_iso_date(value: str) -> date | None:
    value = value.strip()
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def _is_expired(passage: KbPassage, *, today: date | None = None) -> bool:
    expires = _parse_iso_date(passage.expires_at)
    if expires is None:
        return False
    return expires < (today or date.today())


def _matches_filters(
    passage: KbPassage,
    *,
    tipo: str | tuple[str, ...] | None,
    etapa: str | tuple[str, ...] | None,
    idioma: str | None,
    today: date | None,
) -> bool:
    if _is_expired(passage, today=today):
        return False
    if tipo:
        tipos = (tipo,) if isinstance(tipo, str) else tipo
        if passage.tipo and passage.tipo not in tipos:
            return False
    if etapa:
        etapas = (etapa,) if isinstance(etapa, str) else etapa
        if passage.etapa and passage.etapa not in etapas:
            return False
    if idioma and passage.idioma and passage.idioma != idioma:
        return False
    return True


class BM25Index:
    """BM25 scorer over profile passages."""

    def __init__(self, passages: tuple[KbPassage, ...], k1: float = BM25_K1, b: float = BM25_B) -> None:
        self.passages = passages
        self._k1 = k1
        self._b = b
        self._docs = [content_tokens(passage.retrieval_text) for passage in passages]
        self._avg_dl = sum(len(doc) for doc in self._docs) / len(self._docs) if self._docs else 0.0
        self._n = len(self._docs)

    def score(self, query: str) -> list[RetrievalHit]:
        terms = list(dict.fromkeys(content_tokens(query)))
        if not terms or self._n == 0:
            return []
        hits: list[RetrievalHit] = []
        for doc, passage in zip(self._docs, self.passages, strict=True):
            doc_len = len(doc)
            total = 0.0
            matched = 0
            for term in terms:
                tf = sum(1 for token in doc if _same_term(token, term))
                if tf == 0:
                    continue
                matched += 1
                df = sum(1 for other in self._docs if any(_same_term(t, term) for t in set(other)))
                idf = math.log(1 + (self._n - df + 0.5) / (df + 0.5))
                denominator = tf + self._k1 * (1 - self._b + self._b * doc_len / self._avg_dl)
                total += idf * ((tf * (self._k1 + 1)) / denominator)
            if matched == 0:
                continue
            coverage = matched / len(terms)
            hits.append(RetrievalHit(passage=passage, score=total, term_coverage=coverage, lexical_score=total))
        hits.sort(key=lambda hit: (hit.score, hit.term_coverage), reverse=True)
        return hits


class VectorIndex:
    """Lightweight local lexical-vector index (TF * IDF, cosine)."""

    def __init__(self, passages: tuple[KbPassage, ...]) -> None:
        self.passages = passages
        self._docs = [content_tokens(p.retrieval_text) for p in passages]
        self._n = len(self._docs)
        self._df: dict[str, int] = {}
        for doc in self._docs:
            for tok in set(doc):
                self._df[tok] = self._df.get(tok, 0) + 1
        self._idf = {t: math.log(1 + (self._n - df + 0.5) / (df + 0.5)) for t, df in self._df.items()}
        self._doc_vecs = [self._vec(doc) for doc in self._docs]

    def _vec(self, tokens: list[str]) -> dict[str, float]:
        if not tokens:
            return {}
        tf: dict[str, int] = {}
        for t in tokens:
            tf[t] = tf.get(t, 0) + 1
        vec = {t: (c / len(tokens)) * self._idf.get(t, 0.0) for t, c in tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def score(self, query: str) -> list[RetrievalHit]:
        q_tokens = content_tokens(query)
        if not q_tokens or self._n == 0:
            return []
        q_vec = self._vec(q_tokens)
        terms = list(dict.fromkeys(q_tokens))
        hits: list[RetrievalHit] = []
        for doc, d_vec, passage in zip(self._docs, self._doc_vecs, self.passages, strict=True):
            # cosine over overlapping keys
            dot = sum(q_vec.get(t, 0.0) * d_vec.get(t, 0.0) for t in q_vec)
            if dot <= 0:
                continue
            matched = sum(1 for term in terms if any(_same_term(term, tok) for tok in doc))
            coverage = matched / len(terms) if terms else 0.0
            hits.append(RetrievalHit(passage=passage, score=dot, term_coverage=coverage, vector_score=dot))
        hits.sort(key=lambda hit: (hit.score, hit.term_coverage), reverse=True)
        return hits


class HybridIndex:
    """Hybrid retrieval: BM25 + local vector + RRF + rerank."""

    def __init__(self, passages: tuple[KbPassage, ...]) -> None:
        self.passages = passages
        self.bm25 = BM25Index(passages)
        self.vector = VectorIndex(passages)

    def score(
        self,
        query: str,
        *,
        top_n: int = RAG_TOP_N,
        top_k: int = RAG_TOP_K,
        min_score: float = MIN_BM25_SCORE,
        min_coverage: float = MIN_TERM_COVERAGE,
        min_fused: float = MIN_FUSED_SCORE,
        tipo: str | tuple[str, ...] | None = None,
        etapa: str | tuple[str, ...] | None = None,
        idioma: str | None = None,
        today: date | None = None,
    ) -> list[RetrievalHit]:
        lex_hits = self.bm25.score(query)
        vec_hits = self.vector.score(query)
        # filter metadata/vigencia
        lex_hits = [
            h for h in lex_hits
            if _matches_filters(h.passage, tipo=tipo, etapa=etapa, idioma=idioma, today=today)
        ]
        vec_hits = [
            h for h in vec_hits
            if _matches_filters(h.passage, tipo=tipo, etapa=etapa, idioma=idioma, today=today)
        ]
        by_id: dict[str, RetrievalHit] = {}
        fused: dict[str, float] = {}
        for rank, hit in enumerate(lex_hits, start=1):
            fused[hit.passage.id] = fused.get(hit.passage.id, 0.0) + 1 / (RRF_K + rank)
            by_id[hit.passage.id] = hit
        for rank, hit in enumerate(vec_hits, start=1):
            fused[hit.passage.id] = fused.get(hit.passage.id, 0.0) + 1 / (RRF_K + rank)
            prev = by_id.get(hit.passage.id)
            if prev is None:
                by_id[hit.passage.id] = hit
            else:
                by_id[hit.passage.id] = RetrievalHit(
                    passage=prev.passage,
                    score=max(prev.score, hit.score),
                    term_coverage=max(prev.term_coverage, hit.term_coverage),
                    lexical_score=prev.lexical_score or hit.lexical_score,
                    vector_score=hit.vector_score or prev.vector_score,
                    fused_score=fused[hit.passage.id],
                )
        merged: list[RetrievalHit] = []
        for pid, fscore in fused.items():
            base = by_id[pid]
            merged.append(RetrievalHit(
                passage=base.passage,
                score=base.lexical_score or base.score,
                term_coverage=base.term_coverage,
                lexical_score=base.lexical_score,
                vector_score=base.vector_score,
                fused_score=fscore,
            ))
        merged.sort(key=lambda h: (h.fused_score, h.term_coverage, h.lexical_score, h.vector_score), reverse=True)
        topn = merged[:top_n]
        # rerank: fused primary, then coverage/lexical/vector, small metadata boost
        reranked = sorted(
            topn,
            key=lambda h: (
                h.fused_score
                + (0.02 * h.term_coverage)
                + (0.001 * min(h.lexical_score, 20.0))
                + (0.01 * h.vector_score)
                + (0.002 if h.passage.contexto else 0.0),
                h.term_coverage,
            ),
            reverse=True,
        )
        filtered = [
            h for h in reranked
            if h.fused_score >= min_fused and (
                h.lexical_score >= min_score or h.vector_score >= 0.15 or h.term_coverage >= min_coverage
            )
        ]
        return filtered[:top_k]


def asks_completion_window(folded: str) -> bool:
    """True when the text asks about finishing or being ready in a time window."""
    return bool(
        re.search(
            r"\b(completar|terminar|finalizar|acabar|tener|tenerlo|tenerla|estar|"
            r"estaria|estarian|funcionando|listo|lista|entregar|entregarlo|"
            r"montar|montarlo|implementar|implementarlo)\b",
            folded,
        )
        and re.search(
            r"\b(cuanto|cuantos|cuantas|tiempo|plazo|duracion|ano|anos|meses|semanas|dias)\b",
            folded,
        )
    )


def is_forbidden_topic(query: str, extra_patterns: tuple[str, ...] = ()) -> str | None:
    from core.text import normalize_es

    folded = normalize_es(query)
    completion_window = asks_completion_window(folded)
    for name, pattern in FORBIDDEN_TOPIC_PATTERNS:
        if pattern.search(folded) and not (name == "course-duration" and completion_window):
            return name
    for extra in extra_patterns:
        if re.search(extra, folded, re.IGNORECASE):
            return "profile-forbidden"
    return None


def retrieve(
    index: BM25Index | HybridIndex,
    query: str,
    *,
    min_score: float = MIN_BM25_SCORE,
    min_coverage: float = MIN_TERM_COVERAGE,
    top_k: int = RAG_TOP_K,
    top_n: int = RAG_TOP_N,
    extra_forbidden: tuple[str, ...] = (),
    tipo: str | tuple[str, ...] | None = None,
    etapa: str | tuple[str, ...] | None = None,
    idioma: str | None = None,
    today: date | None = None,
) -> RetrievalOutcome:
    forbidden = is_forbidden_topic(query, extra_forbidden)
    if isinstance(index, HybridIndex):
        hits_all = index.score(
            query,
            top_n=top_n,
            top_k=top_n,
            min_score=min_score,
            min_coverage=min_coverage,
            tipo=tipo,
            etapa=etapa,
            idioma=idioma,
            today=today,
        )
        best = hits_all[0] if hits_all else None
        if forbidden is not None:
            return RetrievalOutcome(
                match=None, best=best, refusal="forbidden-topic", hits=tuple(hits_all[:top_k])
            )
        hits = hits_all[:top_k]
        match = hits[0] if hits else None
        return RetrievalOutcome(match=match, best=best, refusal=None if match else "below-threshold", hits=tuple(hits))
    # Backward compat: BM25Index
    hits_raw = index.score(query)
    hits_raw = [h for h in hits_raw if _matches_filters(h.passage, tipo=tipo, etapa=etapa, idioma=idioma, today=today)]
    best = hits_raw[0] if hits_raw else None
    if forbidden is not None:
        return RetrievalOutcome(match=None, best=best, refusal="forbidden-topic")
    filtered = [hit for hit in hits_raw if hit.score >= min_score and hit.term_coverage >= min_coverage]
    match = filtered[0] if filtered else None
    return RetrievalOutcome(
        match=match,
        best=best,
        refusal=None if match is not None else "below-threshold",
        hits=tuple(filtered[:top_k]),
    )


def retrieve_top_k(
    index: BM25Index | HybridIndex,
    query: str,
    k: int = RAG_TOP_K,
    extra_forbidden: tuple[str, ...] = (),
    **kwargs: object,
) -> list[RetrievalHit]:
    outcome = retrieve(index, query, top_k=k, extra_forbidden=extra_forbidden, **kwargs)  # type: ignore[arg-type]
    return list(outcome.hits)
