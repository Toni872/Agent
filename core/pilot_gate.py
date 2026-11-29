"""Fail-closed pre-publication gate.

Runs a deterministic readiness check against the demo profile. Any failure
exits non-zero so nothing is shipped with a broken guard or empty knowledge
base.
"""

import asyncio
import sys

from core.agent import ConversationEngine
from core.audit_report import build_audit_report
from core.db import build_engine, create_schema, load_messages
from core.eval import run_eval
from core.loader import load_eval_dataset, load_profile
from core.profile import Profile
from core.session import SqliteSessionStore

_REQUIRED_CONTENT_FIELDS = (
    "product_name",
    "greeting",
    "fallback",
    "price_reply",
    "curriculum_reply",
    "financing_reply",
    "stop_reply",
    "handoff_recipient",
    "handoff_message",
)


def _report(name: str, ok: bool, detail: str = "") -> None:
    status = "PASS" if ok else "FAIL"
    suffix = f" — {detail}" if detail else ""
    print(f"[{status}] {name}{suffix}")


def _check_content(profile: Profile) -> bool:
    return all(bool(getattr(profile.content, field)) for field in _REQUIRED_CONTENT_FIELDS)


def _retrieval_golden_set_ok(profile: Profile) -> bool:
    """Small deterministic retrieval golden set (guide §7.6 baseline)."""
    from core.retrieval import HybridIndex, retrieve

    index = HybridIndex(profile.passages)
    cases = [
        ("¿Qué cursos tenéis?", "kb-catalogo"),
        ("¿Cómo son las clases y tutorías?", "kb-metodologia"),
        ("Quiero aprender desarrollo web", "kb-web"),
        ("Puedo empezar desde cero sin experiencia", "kb-requisitos"),
    ]
    for query, expected in cases:
        out = retrieve(index, query)
        if out.match is None or out.match.passage.id != expected:
            return False
    return True


async def _run(profile_name: str) -> int:
    import tempfile
    from pathlib import Path

    from core.config import Settings

    checks: list[bool] = []

    profile = load_profile(profile_name)
    checks.append(profile.name == profile_name)
    _report("demo profile loads", checks[-1])

    ok = _check_content(profile)
    checks.append(ok)
    _report("content fields populated", ok)

    ok = len(profile.passages) >= 5
    checks.append(ok)
    _report("knowledge base has at least 5 passages", ok, f"{len(profile.passages)} found")

    ok = bool(profile.forbidden_topics)
    checks.append(ok)
    _report("profile declares extra forbidden topics", ok)

    with tempfile.TemporaryDirectory() as td:
        db_path = Path(td) / "pilot_gate.db"
        settings = Settings(database_url=f"sqlite+aiosqlite:///{db_path.as_posix()}")
        db_engine = build_engine(settings)
        await create_schema(db_engine)
        store = SqliteSessionStore(db_engine)
        engine = ConversationEngine(profile, store=store)

        reply = await engine.handle("gate-smoke", "¿cuánto cuesta el curso?")
        checks.append(reply.guard == "price")
        _report("price guard active", checks[-1], f"guard={reply.guard}")

        dataset = load_eval_dataset(profile_name)
        report = await run_eval(engine, dataset)
        checks.append(report.all_passed)
        _report(
            f"eval dataset ({len(dataset)} cases)",
            report.all_passed,
            f"{report.passed} passed, {report.failed} failed",
        )

        retrieval_ok = _retrieval_golden_set_ok(profile)
        checks.append(retrieval_ok)
        _report("retrieval golden set", retrieval_ok)

        rows = await load_messages(db_engine, "gate-smoke")
        audit_ok = bool(rows) and all(r.intent and r.action and r.profile == profile_name for r in rows)
        checks.append(audit_ok)
        _report("audit rows persisted with metadata", audit_ok, f"{len(rows)} rows")

        report_data = build_audit_report(rows)
        assistant_turns_obj = report_data.get("assistant_turns", 0)
        assistant_turns = assistant_turns_obj if isinstance(assistant_turns_obj, int) else 0
        report_ok = bool(report_data.get("audit_complete")) and assistant_turns > 0
        checks.append(report_ok)
        _report("audit report builds", report_ok, f"assistant_turns={assistant_turns}")
        await db_engine.dispose()

    if not all(checks):
        return 1
    print("GATE PASSED")
    return 0


def main() -> int:
    """Entry point: ``python -m core.pilot_gate [profile]``."""
    profile_name = sys.argv[1] if len(sys.argv) > 1 else "demo"
    return asyncio.run(_run(profile_name))


if __name__ == "__main__":
    sys.exit(main())
