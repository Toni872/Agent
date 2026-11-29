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


def _percentile(values: list[int], pct: float) -> int | None:
    if not values:
        return None
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round(pct * (len(ordered) - 1)))))
    return ordered[idx]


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
    input_tokens = sum(r.input_tokens for r in assistant if isinstance(r.input_tokens, int))
    output_tokens = sum(r.output_tokens for r in assistant if isinstance(r.output_tokens, int))
    cost_usd = sum(r.cost_usd for r in assistant if isinstance(r.cost_usd, (int, float)))
    missing_audit = [
        r.id
        for r in assistant
        if not r.intent or not r.action or r.profile is None or r.retrieved_ids is None
    ]
    session_ids = {r.session_id for r in rows}
    per_session: dict[str, dict[str, object]] = {}
    for sid in sorted(session_ids):
        s_rows = [r for r in rows if r.session_id == sid]
        s_ass = [r for r in s_rows if r.role == "assistant"]
        s_lat = [r.latency_ms for r in s_ass if isinstance(r.latency_ms, int)]
        per_session[sid] = {
            "turns": len(s_ass),
            "escalations": sum(1 for r in s_ass if r.escalated),
            "stops": sum(1 for r in s_ass if r.stopped),
            "doubt_registered": sum(1 for r in s_ass if r.doubt_registered),
            "cost_usd": round(sum(r.cost_usd for r in s_ass if isinstance(r.cost_usd, (int, float))), 6),
            "input_tokens": sum(r.input_tokens for r in s_ass if isinstance(r.input_tokens, int)),
            "output_tokens": sum(r.output_tokens for r in s_ass if isinstance(r.output_tokens, int)),
            "latency_p95_ms": _percentile(s_lat, 0.95),
        }
    alerts: list[dict[str, object]] = []
    assistant_n = max(len(assistant), 1)
    doubt_rate = doubts / assistant_n
    if doubt_rate > 0.3:
        alerts.append({"type": "doubt_rate", "severity": "warn", "value": round(doubt_rate, 3), "threshold": 0.3})
    p95 = _percentile(latencies, 0.95)
    if p95 is not None and p95 > 3000:
        alerts.append({"type": "latency_p95", "severity": "warn", "value": p95, "threshold": 3000})
    if cost_usd > 0 and len(session_ids) > 0:
        avg_cost = cost_usd / len(session_ids)
        alerts.append({"type": "avg_cost_per_session_usd", "severity": "info", "value": round(avg_cost, 6)})
    return {
        "total_rows": len(rows),
        "user_turns": len(user),
        "assistant_turns": len(assistant),
        "sessions": len(session_ids),
        "escalations": escalations,
        "stops": stops,
        "doubt_registered": doubts,
        "doubt_rate": round(doubt_rate, 4),
        "latency_ms": {"count": len(latencies), "p50": _percentile(latencies, 0.5), "p95": p95},
        "tokens": {"input": input_tokens, "output": output_tokens, "total": input_tokens + output_tokens},
        "cost_usd": round(float(cost_usd), 6),
        "intents": dict(intents),
        "guards": dict(guards),
        "actions": dict(actions),
        "missing_audit_rows": missing_audit,
        "audit_complete": len(missing_audit) == 0,
        "alerts": alerts,
        "per_session": per_session,
    }


async def main() -> None:
    args = _parse_args()
    rows = await load_rows(args.db, args.session_id)
    report = build_audit_report(rows)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    alerts = report.get("alerts", [])
    n_alerts = len(alerts) if isinstance(alerts, list) else 0
    print(f"report_out={out} assistant_turns={report['assistant_turns']} alerts={n_alerts}")


if __name__ == "__main__":
    asyncio.run(main())
