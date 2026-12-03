"""Shared fixtures."""

import pytest
from core.encryption import StateCipher
from core.profile import ApprovedContent, KbPassage, Profile, PromptSet, Theme
from cryptography.fernet import Fernet


@pytest.fixture
def encryption_key() -> str:
    return Fernet.generate_key().decode("ascii")


@pytest.fixture
def state_cipher(encryption_key: str) -> StateCipher:
    return StateCipher(encryption_key)


@pytest.fixture
def sample_content() -> ApprovedContent:
    return ApprovedContent(
        product_name="Test Academy",
        greeting="Hello.",
        fallback="I don't have that information.",
        price_reply="Prices are discussed on a call.",
        curriculum_reply="The syllabus is shared on a call.",
        financing_reply="Financing options exist.",
        stop_reply="Understood, stopping.",
        handoff_recipient="Sam",
        handoff_message="Let me connect you with Sam.",
    )


@pytest.fixture
def sample_passages() -> tuple[KbPassage, ...]:
    return (
        KbPassage(id="k1", text="We teach web development and data analysis.", keywords=("courses",)),
        KbPassage(id="k2", text="Classes run on weekday afternoons.", keywords=("schedule",)),
    )


@pytest.fixture
def sample_profile(sample_content: ApprovedContent, sample_passages: tuple[KbPassage, ...]) -> Profile:
    return Profile(
        name="test",
        content=sample_content,
        passages=sample_passages,
        prompts=PromptSet(system="You are a test assistant."),
        theme=Theme(name="test"),
    )
