"""Personally identifiable information redaction for storage and logging.

Markers are intentionally generic so they can be stored safely. The product
only ever sees the original text in memory, never in the transcript it keeps.
"""

import re

# Order matters: document identifiers are matched before phone numbers because
# an eight-digit DNI would otherwise be consumed by the phone pattern first.
_DOCUMENT_PATTERN = re.compile(r"\b(?:\d{8}[A-Za-z]|[XYZxyz]\d{7}[A-Za-z])\b")
_EMAIL_PATTERN = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
_PHONE_PATTERN = re.compile(r"\+?\d(?:[\s().-]*\d){7,14}")

REDACTED_EMAIL = "<email>"
REDACTED_PHONE = "<phone>"
REDACTED_DOCUMENT = "<document>"


def redact_document(text: str) -> str:
    """Replace Spanish ID and NIE numbers with a generic marker."""
    return _DOCUMENT_PATTERN.sub(REDACTED_DOCUMENT, text)


def redact_email(text: str) -> str:
    """Replace email addresses with a generic marker."""
    return _EMAIL_PATTERN.sub(REDACTED_EMAIL, text)


def redact_phone(text: str) -> str:
    """Replace phone-like digit runs with a generic marker."""
    return _PHONE_PATTERN.sub(REDACTED_PHONE, text)


def redact(text: str, *, sensitive_values: tuple[str, ...] = ()) -> str:
    """Redact common identifiers and any explicitly known personal values."""
    redacted = redact_phone(redact_email(redact_document(text)))
    for value in sensitive_values:
        if value.strip():
            pattern = re.compile(rf"(?<!\w){re.escape(value.strip())}(?!\w)", re.IGNORECASE)
            redacted = pattern.sub("<name>", redacted)
    return redacted
