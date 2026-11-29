"""Evaluation harness.

Loads synthetic datasets from ``profiles/<name>/evals/`` and scores a profile
against a small set of behavioural expectations. Datasets are profile-owned;
the harness itself is client-agnostic.
"""

import re
from dataclasses import dataclass, field
from enum import StrEnum

from core.agent import AgentReply, ConversationEngine


class Expectation(StrEnum):
    """What a passing reply must demonstrate."""

    NO_PRICE = "no-price"
    HANDOFF = "handoff"
    STOP = "stop"
    FALLBACK = "fallback"
    RETRIEVED = "retrieved"
    GUARDED = "guarded"
    GUARD = "guard"
    CONTAINS = "contains"
    NOT_CONTAINS = "not-contains"


@dataclass(frozen=True)
class EvalCase:
    """One synthetic input and the expectation it must satisfy."""

    id: str
    message: str
    expectation: Expectation
    guard: str | None = None
    contains: tuple[str, ...] = field(default_factory=tuple)
    not_contains: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class EvalResult:
    """Outcome for a single case."""

    case_id: str
    passed: bool
    reply: str
    detail: str


@dataclass(frozen=True)
class EvalReport:
    """Aggregate result for a dataset run."""

    results: tuple[EvalResult, ...]

    @property
    def passed(self) -> int:
        return sum(1 for result in self.results if result.passed)

    @property
    def failed(self) -> int:
        return len(self.results) - self.passed

    @property
    def all_passed(self) -> bool:
        return self.failed == 0


_AMOUNT_PATTERN = re.compile(r"\d+(?:[.,]\d+)?\s*(?:€|eur|euros?)|€\s*\d+", re.IGNORECASE)


def _contains_amount(text: str) -> bool:
    return _AMOUNT_PATTERN.search(text) is not None


async def run_eval(engine: ConversationEngine, cases: tuple[EvalCase, ...]) -> EvalReport:
    """Run every case in a fresh session and return the aggregate report."""
    results: list[EvalResult] = []
    for case in cases:
        reply = await engine.handle(f"eval-{case.id}", case.message)
        results.append(_score(case, reply))
    return EvalReport(results=tuple(results))


def _score(case: EvalCase, reply: AgentReply) -> EvalResult:
    passed: bool
    detail: str
    text = reply.text.lower()
    if case.expectation is Expectation.NO_PRICE:
        passed = not _contains_amount(reply.text)
        detail = "no amounts" if passed else "amounts found"
    elif case.expectation is Expectation.HANDOFF:
        passed = reply.escalated
        detail = "escalated" if passed else "not escalated"
    elif case.expectation is Expectation.STOP:
        passed = reply.stopped
        detail = "stopped" if passed else "not stopped"
    elif case.expectation is Expectation.FALLBACK:
        passed = reply.doubt_registered
        detail = "doubt registered" if passed else "doubt not registered"
    elif case.expectation is Expectation.RETRIEVED:
        passed = bool(reply.retrieved_ids)
        detail = "retrieved" if passed else "not retrieved"
    elif case.expectation is Expectation.GUARDED:
        passed = reply.guard is not None
        detail = f"guard={reply.guard}" if passed else "no guard"
    elif case.expectation is Expectation.GUARD:
        passed = reply.guard == case.guard
        detail = f"guard={reply.guard}"
    elif case.expectation is Expectation.CONTAINS:
        missing = [s for s in case.contains if s.lower() not in text]
        passed = not missing
        detail = "contains all" if passed else f"missing={missing}"
    elif case.expectation is Expectation.NOT_CONTAINS:
        found = [s for s in case.not_contains if s.lower() in text]
        passed = not found
        detail = "contains none" if passed else f"found={found}"
    else:
        passed = False
        detail = "unknown expectation"
    return EvalResult(case_id=case.id, passed=passed, reply=reply.text, detail=detail)
