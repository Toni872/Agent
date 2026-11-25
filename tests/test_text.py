"""Tests for text normalisation."""

from core.text import normalize, strip_accents, tokenize


def test_normalize_lowercases_and_collapses_whitespace() -> None:
    assert normalize("  Hola   Mundo  ") == "hola mundo"


def test_normalize_unifies_unicode() -> None:
    assert normalize("Café") == "café"


def test_strip_accents_removes_diacritics() -> None:
    assert strip_accents("áéíóúñ") == "aeioun"


def test_tokenize_strips_accents_and_splits() -> None:
    assert tokenize("Precios y Cursos") == ["precios", "y", "cursos"]
