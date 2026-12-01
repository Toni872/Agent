"""Tests for the profile schema and the demo profile assembly."""

from core.loader import load_profile
from core.profile import ApprovedContent, KbPassage, Profile, PromptSet, Theme


def test_profile_schema_is_self_contained() -> None:
    profile = Profile(
        name="test",
        content=ApprovedContent(
            product_name="X",
            greeting="g",
            fallback="f",
            price_reply="p",
            curriculum_reply="c",
            financing_reply="fi",
            stop_reply="s",
            handoff_recipient="Sam",
            handoff_message="m",
        ),
        passages=(KbPassage(id="k", text="content"),),
        prompts=PromptSet(system="sys"),
        theme=Theme(name="neutral"),
    )
    assert profile.name == "test"
    assert profile.content.product_name == "X"


def test_demo_profile_loads() -> None:
    profile = load_profile("demo")
    assert profile.name == "demo"
    assert len(profile.passages) >= 5
    assert profile.content.handoff_recipient
    assert profile.forbidden_topics


def test_demo_profile_has_no_blank_required_fields() -> None:
    profile = load_profile("demo")
    for field in (
        "product_name",
        "greeting",
        "fallback",
        "price_reply",
        "curriculum_reply",
        "financing_reply",
        "stop_reply",
        "handoff_recipient",
        "handoff_message",
    ):
        assert getattr(profile.content, field), field


def test_script9_profile_includes_sales_methodology() -> None:
    profile = load_profile("script9")
    passage = next((p for p in profile.passages if p.id == "DAT-18"), None)
    assert passage is not None
    assert "BANT" in passage.retrieval_text
    assert "objeciones" in passage.retrieval_text.lower()
