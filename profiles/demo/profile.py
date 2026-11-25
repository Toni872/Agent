"""Assembled demo profile."""

from core.profile import Profile

from profiles.demo.content import DEMO_CONTENT
from profiles.demo.kb import DEMO_PASSAGES
from profiles.demo.prompts import DEMO_PROMPTS
from profiles.demo.rules import DEMO_FORBIDDEN_TOPICS
from profiles.demo.theme import DEMO_THEME

PROFILE = Profile(
    name="demo",
    content=DEMO_CONTENT,
    passages=DEMO_PASSAGES,
    prompts=DEMO_PROMPTS,
    theme=DEMO_THEME,
    forbidden_topics=DEMO_FORBIDDEN_TOPICS,
)
