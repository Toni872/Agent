"""Tests for BM25 retrieval and thresholds."""

from datetime import date

import pytest
from core.profile import KbPassage
from core.retrieval import RAG_TOP_K, BM25Index, HybridIndex, is_forbidden_topic, retrieve


def test_bm25_ranks_relevant_passage_first() -> None:
    passages = (
        KbPassage(id="a", text="we teach web development and data analysis", keywords=("courses", "web")),
        KbPassage(id="b", text="classes run on weekday afternoons", keywords=("schedule",)),
    )
    index = BM25Index(passages)
    outcome = retrieve(index, "web development courses", top_k=1)
    assert outcome.match is not None
    assert outcome.match.passage.id == "a"


def test_threshold_filters_irrelevant_terms() -> None:
    passages = (
        KbPassage(id="a", text="we teach web development and data analysis"),
        KbPassage(id="b", text="classes run on weekday afternoons"),
    )
    index = BM25Index(passages)
    outcome = retrieve(index, "quantum physics of black holes")
    assert outcome.match is None


def test_empty_query_returns_nothing() -> None:
    index = BM25Index((KbPassage(id="a", text="some passage here"),))
    assert index.score("   ") == []


def test_forbidden_topic_returns_refusal() -> None:
    passages = (KbPassage(id="a", text="curso de desarrollo web con proyectos"),)
    index = BM25Index(passages)
    outcome = retrieve(index, "cuánto cuesta el curso")
    assert outcome.refusal == "forbidden-topic"
    assert outcome.match is None


@pytest.mark.parametrize(
    ("query", "expected_topic"),
    (
        ("¿Cuándo empieza la convocatoria?", "start-dates-and-schedule"),
        ("¿Me pasas el temario detallado?", "detailed-syllabus"),
        ("¿Qué equipo necesito?", "entry-requirements"),
        ("¿Dónde hago las prácticas?", "internship-conditions"),
    ),
)
def test_forbidden_topic_patterns_classify_blocked_questions(query: str, expected_topic: str) -> None:
    assert is_forbidden_topic(query) == expected_topic

    index = BM25Index((KbPassage(id="approved", text="información aprobada"),))
    outcome = retrieve(index, query)
    assert outcome.refusal == "forbidden-topic"


def test_top_k_default() -> None:
    assert RAG_TOP_K == 4


def test_hybrid_filters_expired_and_by_tipo_etapa() -> None:
    passages = (
        KbPassage(
            id="fresh",
            text="curso de desarrollo web con proyectos",
            tipo="dato_cliente",
            etapa="qualify",
            vigencia="2026-11-01",
        ),
        KbPassage(
            id="expired",
            text="curso de desarrollo web antiguo",
            tipo="dato_cliente",
            etapa="qualify",
            vigencia="2024-01-01",
            expires_at="2025-01-01",
        ),
        KbPassage(
            id="legal",
            text="curso de desarrollo web legal",
            tipo="legal",
            etapa="qualify",
            vigencia="2026-11-01",
        ),
    )
    index = HybridIndex(passages)
    out = retrieve(
        index,
        "curso desarrollo web",
        today=date(2026, 11, 29),
        tipo="dato_cliente",
        etapa="qualify",
    )
    ids = {h.passage.id for h in out.hits}
    assert "fresh" in ids
    assert "expired" not in ids
    assert "legal" not in ids


def test_hybrid_rrf_prefers_lexical_exact_match() -> None:
    passages = (
        KbPassage(
            id="exact",
            text="precio especial DAT-99 referencia ABC123",
            answer="referencia exacta ABC123",
            keywords=("abc123",),
        ),
        KbPassage(
            id="semantic",
            text="información general sobre formación y rutas de aprendizaje",
            answer="contenido general formativo",
        ),
    )
    index = HybridIndex(passages)
    out = retrieve(index, "ABC123", extra_forbidden=())
    assert out.match is not None
    assert out.match.passage.id == "exact"
