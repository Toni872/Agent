from core.audit_report import build_audit_report
from core.models import MessageRow


def test_build_audit_report_counts_and_completeness() -> None:
    rows = [
        MessageRow(session_id="s1", role="user", content="hola"),
        MessageRow(
            session_id="s1",
            role="assistant",
            content="respuesta",
            intent="greeting",
            guard=None,
            action="reply",
            doubt_registered=False,
            stopped=False,
            retrieved_ids="[]",
            latency_ms=120,
            profile="demo",
        ),
        MessageRow(
            session_id="s1",
            role="assistant",
            content="derivado",
            escalated=True,
            intent="handoff",
            guard="human_requested",
            action="handoff",
            doubt_registered=False,
            stopped=False,
            retrieved_ids="[]",
            latency_ms=80,
            profile="demo",
        ),
    ]
    report = build_audit_report(rows)
    assert report["assistant_turns"] == 2
    assert report["escalations"] == 1
    assert report["audit_complete"] is True
    assert report["latency_ms"]["p50"] in (80, 120)
