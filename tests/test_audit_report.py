from core.audit_report import build_audit_report
from core.models import MessageRow


def test_build_audit_report_includes_operability_fields() -> None:
    rows = [
        MessageRow(session_id="s1", role="user", content="hola", profile="demo"),
        MessageRow(
            session_id="s1", role="assistant", content="hola", intent="conversation", action="none",
            profile="demo", latency_ms=100, input_tokens=10, output_tokens=20, cost_usd=0.01,
        ),
        MessageRow(
            session_id="s1", role="assistant", content="duda", intent="conversation", action="none",
            profile="demo", doubt_registered=True, latency_ms=4000, guard="fallback",
        ),
    ]
    report = build_audit_report(rows)
    assert report["assistant_turns"] == 2
    assert report["tokens"]["total"] == 30
    assert report["cost_usd"] == 0.01
    assert report["doubt_rate"] == 0.5
    assert any(a["type"] == "doubt_rate" for a in report["alerts"])
    assert any(a["type"] == "latency_p95" for a in report["alerts"])
