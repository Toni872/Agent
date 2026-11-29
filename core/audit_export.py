"""Export redacted conversation audit records for operator review.

Usage:
    uv run python -m core.audit_export --db sqlite+aiosqlite:///data/agent.db --out audit.jsonl
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import json
from pathlib import Path

from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from core.models import MessageRow


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export Agent Core audit messages")
    parser.add_argument("--db", required=True, help="Database URL, e.g. sqlite+aiosqlite:///data/agent.db")
    parser.add_argument("--out", required=True, help="Output path (.jsonl or .csv)")
    parser.add_argument("--session-id", default=None, help="Optional session id filter")
    return parser.parse_args()


async def _load_rows(db_url: str, session_id: str | None) -> list[MessageRow]:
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


def _row_dict(row: MessageRow) -> dict[str, object]:
    return {
        "id": row.id,
        "created_at": row.created_at.isoformat(),
        "session_id": row.session_id,
        "role": row.role,
        "content": row.content,
        "escalated": row.escalated,
        "intent": row.intent,
        "guard": row.guard,
        "action": row.action,
        "doubt_registered": row.doubt_registered,
        "stopped": row.stopped,
        "retrieved_ids": row.retrieved_ids,
        "latency_ms": row.latency_ms,
        "input_tokens": row.input_tokens,
        "output_tokens": row.output_tokens,
        "cost_usd": row.cost_usd,
        "profile": row.profile,
    }


def _write(rows: list[MessageRow], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = [_row_dict(r) for r in rows]
    if out.suffix.lower() == ".csv":
        if payload:
            fieldnames = list(payload[0].keys())
        else:
            empty = MessageRow(session_id="", role="user", content="")
            fieldnames = list(_row_dict(empty).keys())
        with out.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(payload)
        return
    with out.open("w", encoding="utf-8") as fh:
        for item in payload:
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")


async def main() -> None:
    args = _parse_args()
    rows = await _load_rows(args.db, args.session_id)
    _write(rows, Path(args.out))
    print(f"exported={len(rows)} out={args.out}")


if __name__ == "__main__":
    asyncio.run(main())
