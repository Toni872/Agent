"""Contact key extraction for cross-channel DO_NOT_CONTACT."""

from __future__ import annotations

import re

_EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", re.IGNORECASE)
_PHONE_RE = re.compile(r"(?:\+34|0034)?[679](?:[ .-]?\d){8}")


def extract_contact_keys(text: str) -> tuple[str, ...]:
    keys: list[str] = []
    for m in _EMAIL_RE.finditer(text):
        keys.append("email:" + m.group(0).lower())
    for m in _PHONE_RE.finditer(text):
        digits = re.sub(r"\D", "", m.group(0))
        if digits.startswith("0034"):
            digits = digits[4:]
        if digits.startswith("34") and len(digits) == 11:
            digits = digits[2:]
        keys.append("phone:" + digits)
    seen: set[str] = set()
    out: list[str] = []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return tuple(out)
