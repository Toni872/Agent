"""Perfil Inspectium Oposiciones (demo privada, solo información pública)."""

from pathlib import Path

from core.knowledge import load_knowledge_dir
from core.profile import Profile

from profiles.inspectium_demo.content import INSPECTIUM_CONTENT
from profiles.inspectium_demo.kb import INSPECTIUM_PASSAGES
from profiles.inspectium_demo.prompts import INSPECTIUM_PROMPTS
from profiles.inspectium_demo.rules import INSPECTIUM_FORBIDDEN_TOPICS
from profiles.inspectium_demo.theme import INSPECTIUM_THEME

_KNOWLEDGE_DIR = Path(__file__).resolve().parent / "knowledge"
_KB_PASSAGES = load_knowledge_dir(_KNOWLEDGE_DIR) or INSPECTIUM_PASSAGES

PROFILE = Profile(
    name="inspectium_demo",
    content=INSPECTIUM_CONTENT,
    passages=_KB_PASSAGES,
    prompts=INSPECTIUM_PROMPTS,
    theme=INSPECTIUM_THEME,
    forbidden_topics=INSPECTIUM_FORBIDDEN_TOPICS,
)
