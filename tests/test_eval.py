"""Tests for the evaluation harness."""

from core.agent import ConversationEngine
from core.eval import EvalCase, Expectation, run_eval
from core.loader import load_eval_dataset, load_profile
from core.profile import Profile


async def test_demo_dataset_all_pass() -> None:
    engine = ConversationEngine(load_profile("demo"))
    dataset = load_eval_dataset("demo")
    report = await run_eval(engine, dataset)
    assert report.all_passed, [r.detail for r in report.results if not r.passed]


async def test_retrieval_expectation(sample_profile: Profile) -> None:
    engine = ConversationEngine(sample_profile)
    case = EvalCase(id="x1", message="we teach web development", expectation=Expectation.RETRIEVED)
    report = await run_eval(engine, (case,))
    assert report.all_passed


async def test_report_counts(sample_profile: Profile) -> None:
    engine = ConversationEngine(sample_profile)
    cases = (
        EvalCase(id="x2", message="we teach web development", expectation=Expectation.RETRIEVED),
        EvalCase(id="x3", message="quantum physics", expectation=Expectation.FALLBACK),
    )
    report = await run_eval(engine, cases)
    assert report.passed == 2
    assert report.failed == 0
