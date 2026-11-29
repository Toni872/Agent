"""Eval report helpers for CI/auditability."""

from __future__ import annotations

import json
from pathlib import Path

from core.eval import EvalReport
from core.retrieval_eval import RetrievalEvalResult


def eval_report_to_dict(report: EvalReport) -> dict[str, object]:
    return {
        "total": len(report.results),
        "passed": report.passed,
        "failed": report.failed,
        "all_passed": report.all_passed,
        "results": [
            {"id": r.case_id, "passed": r.passed, "detail": r.detail, "reply": r.reply}
            for r in report.results
        ],
    }


def retrieval_report_to_dict(results: tuple[RetrievalEvalResult, ...]) -> dict[str, object]:
    failed = [r for r in results if not r.passed]
    return {
        "total": len(results),
        "passed": len(results) - len(failed),
        "failed": len(failed),
        "all_passed": len(failed) == 0,
        "results": [
            {"query": r.query, "expected_id": r.expected_id, "got_id": r.got_id, "passed": r.passed}
            for r in results
        ],
    }


def write_json(path: str | Path, payload: dict[str, object]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
