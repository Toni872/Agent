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
from core.encryption import StateCipher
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


async def _run(profile_name: str) -> int:
    import tempfile
    from pathlib import Path

    from cryptography.fernet import Fernet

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

    from core.eval_report import eval_report_to_dict, retrieval_report_to_dict, write_json
    from core.knowledge import audit_knowledge_dir
    from core.retrieval_eval import load_retrieval_golden, run_retrieval_golden

    ka = audit_knowledge_dir(Path("profiles") / profile_name / "knowledge")
    k_ok = ka.ok
    checks.append(k_ok)
    err_count = len([i for i in ka.issues if i.severity == "error"])
    dat_report = {
        "ok": ka.ok,
        "approved_ids": list(ka.approved_ids),
        "drafts": list(ka.drafts),
        "issues": [{"path": i.path, "reason": i.reason, "severity": i.severity} for i in ka.issues],
        "records": [
            {
                "id": r.id,
                "version": r.version,
                "approved_by": r.approved_by,
                "approved_at": r.approved_at,
                "status": r.status,
            }
            for r in ka.records
        ],
    }
    write_json(Path("reports") / "dat-audit-report.json", dat_report)
    _report(
        "knowledge DAT audit",
        k_ok,
        f"approved={len(ka.approved)} drafts={len(ka.drafts)} errors={err_count}; report=reports/dat-audit-report.json",
    )

    ok = bool(profile.forbidden_topics)
    checks.append(ok)
    _report("profile declares extra forbidden topics", ok)

    with tempfile.TemporaryDirectory() as td:
        db_path = Path(td) / "pilot_gate.db"
        encryption_key = Fernet.generate_key().decode("ascii")
        settings = Settings(
            database_url=f"sqlite+aiosqlite:///{db_path.as_posix()}",
            agent_encryption_key=encryption_key,
        )
        db_engine = build_engine(settings)
        await create_schema(db_engine)
        store = SqliteSessionStore(db_engine, StateCipher(encryption_key))
        engine = ConversationEngine(profile, store=store)

        reply = await engine.handle("gate-smoke", "¿cuánto cuesta el curso?")
        checks.append(reply.guard == "price")
        _report("price guard active", checks[-1], f"guard={reply.guard}")


        dataset = load_eval_dataset(profile_name)
        report = await run_eval(engine, dataset)
        eval_payload = eval_report_to_dict(report)
        write_json(Path("reports") / "eval-report.json", eval_payload)
        checks.append(report.all_passed)
        _report(
            f"eval dataset ({len(dataset)} cases)",
            report.all_passed,
            f"{report.passed} passed, {report.failed} failed; report=reports/eval-report.json",
        )

        golden = Path("profiles") / profile_name / "evals" / "retrieval_golden.jsonl"
        cases = load_retrieval_golden(golden)
        retrieval_results = run_retrieval_golden(profile, cases)
        retrieval_payload = retrieval_report_to_dict(retrieval_results)
        write_json(Path("reports") / "retrieval-golden-report.json", retrieval_payload)
        retrieval_ok = all(r.passed for r in retrieval_results) if retrieval_results else False
        checks.append(retrieval_ok)
        _report("retrieval golden set", retrieval_ok, "report=reports/retrieval-golden-report.json")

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
