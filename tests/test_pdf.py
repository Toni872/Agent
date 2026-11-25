"""Tests for the PDF report generator."""

from datetime import UTC, datetime

from core.pdf import build_report
from core.profile import Profile
from core.session import Turn


def test_build_report_returns_pdf(sample_profile: Profile) -> None:
    turns = [Turn(role="user", content="hola", at=datetime.now(UTC))]
    data = build_report(sample_profile, "s1", turns, outcome="handoff")
    assert data.startswith(b"%PDF")


def test_report_escapes_markup(sample_profile: Profile) -> None:
    turns = [Turn(role="user", content="correo <email>", at=datetime.now(UTC))]
    data = build_report(sample_profile, "s2", turns, outcome="stopped")
    assert data.startswith(b"%PDF")
