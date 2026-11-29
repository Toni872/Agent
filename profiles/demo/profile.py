"""Assembled demo profile."""

from pathlib import Path

from core.knowledge import load_knowledge_dir
from core.profile import Profile

from profiles.demo.content import DEMO_CONTENT
from profiles.demo.kb import DEMO_PASSAGES
from profiles.demo.prompts import DEMO_PROMPTS
from profiles.demo.rules import DEMO_FORBIDDEN_TOPICS
from profiles.demo.theme import DEMO_THEME

_KNOWLEDGE_DIR = Path(__file__).resolve().parent / "knowledge"
_KB_PASSAGES = load_knowledge_dir(_KNOWLEDGE_DIR) or DEMO_PASSAGES

PROFILE = Profile(
    name="demo",
    content=DEMO_CONTENT,
    passages=_KB_PASSAGES,
    prompts=DEMO_PROMPTS,
    theme=DEMO_THEME,
    forbidden_topics=DEMO_FORBIDDEN_TOPICS,
)
