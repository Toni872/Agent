"""Contact key extraction for cross-channel DO_NOT_CONTACT."""

from __future__ import annotations

import re
from dataclasses import dataclass

_EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", re.IGNORECASE)
_PHONE_RE = re.compile(r"(?:\+34|0034)?[679](?:[ .-]?\d){8}")


@dataclass(frozen=True)
class ContactDetails:
    email: str | None = None
    phone: str | None = None


def extract_contact_details(text: str) -> ContactDetails:
    email_match = _EMAIL_RE.search(text)
    phone_match = _PHONE_RE.search(text)
    phone = None
    if phone_match is not None:
        digits = re.sub(r"\D", "", phone_match.group(0))
        if digits.startswith("0034"):
            digits = digits[4:]
        elif digits.startswith("34") and len(digits) == 11:
            digits = digits[2:]
        phone = f"+34{digits}"
    return ContactDetails(
        email=email_match.group(0).lower() if email_match is not None else None,
        phone=phone,
    )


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
