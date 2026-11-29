"""Retrieval golden-set evaluation."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from core.profile import Profile
from core.retrieval import HybridIndex, retrieve


@dataclass(frozen=True)
class RetrievalEvalCase:
    query: str
    expected_id: str
    tipo: str | None = None
    etapa: str | None = None


@dataclass(frozen=True)
class RetrievalEvalResult:
    query: str
    expected_id: str
    got_id: str | None
    passed: bool


def load_retrieval_golden(path: str | Path) -> tuple[RetrievalEvalCase, ...]:
    p = Path(path)
    if not p.exists():
        return ()
    cases: list[RetrievalEvalCase] = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        obj = json.loads(line)
        cases.append(RetrievalEvalCase(
            query=str(obj["query"]),
            expected_id=str(obj["expected_id"]),
            tipo=obj.get("tipo"),
            etapa=obj.get("etapa"),
        ))
    return tuple(cases)


def run_retrieval_golden(profile: Profile, cases: tuple[RetrievalEvalCase, ...]) -> tuple[RetrievalEvalResult, ...]:
    index = HybridIndex(profile.passages)
    results: list[RetrievalEvalResult] = []
    for case in cases:
        out = retrieve(index, case.query, tipo=case.tipo, etapa=case.etapa)
        got = out.match.passage.id if out.match else None
        results.append(RetrievalEvalResult(case.query, case.expected_id, got, got == case.expected_id))
    return tuple(results)
