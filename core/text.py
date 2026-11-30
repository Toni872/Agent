"""Locale-neutral and Spanish text normalisation helpers."""

import re
import unicodedata

_WHITESPACE = re.compile(r"\s+")
_PUNCTUATION = re.compile(r"[¿?¡!.,;:()\"'\u201c\u201d\u00ab\u00bb\[\]]")
_NON_ALNUM = re.compile(r"[\W_]+", re.UNICODE)


def strip_accents(text: str) -> str:
    """Remove combining diacritical marks so ``á`` becomes ``a``."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def normalize(text: str) -> str:
    """Lowercase, unify whitespace and normalise Unicode forms."""
    return _WHITESPACE.sub(" ", unicodedata.normalize("NFKC", text).strip().lower())


def normalize_es(text: str) -> str:
    """Fold Spanish input to a comparable form (accent-free, lowercase)."""
    lowered = strip_accents(text).lower()
    spaced = _PUNCTUATION.sub(" ", lowered)
    return _WHITESPACE.sub(" ", spaced).strip()


def tokenize(text: str) -> list[str]:
    """Split ``text`` into accent-insensitive lowercase tokens."""
    return normalize(strip_accents(text)).split()


def tokenize_es(text: str) -> list[str]:
    """Tokenize Spanish text for retrieval; punctuation becomes spaces."""
    folded = _NON_ALNUM.sub(" ", normalize_es(text)).strip()
    return [token for token in folded.split() if token]
