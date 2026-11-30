"""Assembled Script9 profile."""

from pathlib import Path

from core.knowledge import load_knowledge_dir
from core.profile import Profile

from profiles.script9.content import SCRIPT9_CONTENT
from profiles.script9.kb import SCRIPT9_PASSAGES
from profiles.script9.prompts import SCRIPT9_PROMPTS
from profiles.script9.rules import SCRIPT9_FORBIDDEN_TOPICS
from profiles.script9.theme import SCRIPT9_THEME

_KNOWLEDGE_DIR = Path(__file__).resolve().parent / "knowledge"
_KB_PASSAGES = load_knowledge_dir(_KNOWLEDGE_DIR) or SCRIPT9_PASSAGES

PROFILE = Profile(
    name="script9",
    content=SCRIPT9_CONTENT,
    passages=_KB_PASSAGES,
    prompts=SCRIPT9_PROMPTS,
    theme=SCRIPT9_THEME,
    forbidden_topics=SCRIPT9_FORBIDDEN_TOPICS,
)
