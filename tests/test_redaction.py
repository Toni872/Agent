"""Tests for PII redaction."""

from core.redaction import redact


def test_redacts_email() -> None:
    assert redact("escríbeme a juan.perez@example.com") == "escríbeme a <email>"


def test_redacts_phone() -> None:
    assert redact("llama al 600 123 456") == "llama al <phone>"


def test_redacts_dni() -> None:
    assert redact("mi dni es 12345678A") == "mi dni es <document>"


def test_redacts_nie() -> None:
    assert redact("nie X1234567L") == "nie <document>"


def test_redacts_document_before_phone() -> None:
    assert redact("DNI 12345678A") == "DNI <document>"


def test_redacts_combined() -> None:
    text = "contacto: ana@correo.com, tel 611 223 344, dni 87654321Z"
    assert redact(text) == "contacto: <email>, tel <phone>, dni <document>"


def test_leaves_plain_text_untouched() -> None:
    assert redact("hola, ¿qué cursos tenéis?") == "hola, ¿qué cursos tenéis?"


def test_redacts_known_lead_name() -> None:
    assert redact("Hola Ana, gracias.", sensitive_values=("Ana",)) == "Hola <name>, gracias."
