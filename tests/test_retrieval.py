"""Tests for BM25 retrieval and thresholds."""

from core.profile import KbPassage
from core.retrieval import RAG_TOP_K, BM25Index, retrieve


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


def test_top_k_default() -> None:
    assert RAG_TOP_K == 4
