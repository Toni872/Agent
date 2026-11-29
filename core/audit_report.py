"""Generate a simple pilot audit report from exported audit rows.

Usage:
    uv run python -m core.audit_report --db sqlite+aiosqlite:///./agent.db --out report.json
"""
from __future__ import annotations

import argparse
import asyncio
import json
from collections import Counter
from pathlib import Path

from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from core.models import MessageRow


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build pilot audit report from Agent Core DB")
    parser.add_argument("--db", required=True, help="Database URL")
    parser.add_argument("--out", required=True, help="Output JSON path")
    parser.add_argument("--session-id", default=None, help="Optional session id filter")
    return parser.parse_args()


async def load_rows(db_url: str, session_id: str | None = None) -> list[MessageRow]:
    engine = create_async_engine(db_url, echo=False)
    try:
        async with AsyncSession(engine) as session:
            stmt = select(MessageRow)
            if session_id:
                stmt = stmt.where(MessageRow.session_id == session_id)
            result = await session.exec(stmt)
            rows = list(result.all())
            rows.sort(key=lambda r: (r.created_at, r.id or 0))
            return rows
    finally:
        await engine.dispose()


def build_audit_report(rows: list[MessageRow]) -> dict[str, object]:
    assistant = [r for r in rows if r.role == "assistant"]
    user = [r for r in rows if r.role == "user"]
    latencies = [r.latency_ms for r in assistant if isinstance(r.latency_ms, int)]
    intents = Counter(r.intent for r in assistant)
    guards = Counter(r.guard for r in assistant if r.guard)
    actions = Counter(r.action for r in assistant)
    escalations = sum(1 for r in assistant if r.escalated)
    stops = sum(1 for r in assistant if r.stopped)
    doubts = sum(1 for r in assistant if r.doubt_registered)
    missing_audit = [
        r.id
        for r in assistant
        if not r.intent or not r.action or r.profile is None or r.retrieved_ids is None
    ]
    p50 = None
    p95 = None
    if latencies:
        ordered = sorted(latencies)
        p50 = ordered[len(ordered) // 2]
        p95 = ordered[max(0, int(len(ordered) * 0.95) - 1)]
    return {
        "total_rows": len(rows),
        "user_turns": len(user),
        "assistant_turns": len(assistant),
        "escalations": escalations,
        "stops": stops,
        "doubt_registered": doubts,
        "latency_ms": {"count": len(latencies), "p50": p50, "p95": p95},
        "intents": dict(intents),
        "guards": dict(guards),
        "actions": dict(actions),
        "missing_audit_rows": missing_audit,
        "audit_complete": len(missing_audit) == 0,
    }


async def main() -> None:
    args = _parse_args()
    rows = await load_rows(args.db, args.session_id)
    report = build_audit_report(rows)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"report_out={out} assistant_turns={report['assistant_turns']}")


if __name__ == "__main__":
    asyncio.run(main())
