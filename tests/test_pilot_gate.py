"""Tests for the fail-closed pilot gate."""

from core.pilot_gate import _run


async def test_gate_passes_for_demo() -> None:
    assert await _run("demo") == 0
