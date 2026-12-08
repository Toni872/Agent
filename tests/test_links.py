"""Tests for curated deep links on replies (URLs never come from the LLM)."""

from core.agent import ConversationEngine
from core.loader import load_profile
from core.profile import ApprovedContent, KbPassage, Profile, ProfileLink, PromptSet, Theme
from core.retrieval import RetrievalHit
from core.session import InMemorySessionStore


def _engine() -> ConversationEngine:
    return ConversationEngine(load_profile("inspectium_demo"))


async def test_catalogue_reply_returns_course_links() -> None:
    engine = _engine()
    reply = await engine.handle("s", "¿qué cursos tenéis?")
    urls = {link.url for link in reply.links}
    assert "https://inspectium.es/inspectores/" in urls
    assert "https://inspectium.es/curso-programacion-didactica-fp/" in urls
    assert "https://inspectium.es/especialidad-ingles/" in urls
    assert "https://inspectium.es/administracion-de-empresas/" in urls


async def test_price_guard_returns_contact_link() -> None:
    engine = _engine()
    reply = await engine.handle("s", "¿cuánto cuesta el curso?")
    assert reply.guard == "price"
    assert {link.url for link in reply.links} == {"https://inspectium.es/contacto/"}


async def test_retrieval_reply_returns_single_top_match_link() -> None:
    engine = _engine()
    reply = await engine.handle("s", "¿cuáles son los requisitos para inspectores?")
    # The top match is the requisitos passage; only its curated link is shown.
    assert {link.url for link in reply.links} == {"https://inspectium.es/inspectores/"}


def test_passage_links_are_matched_by_id_not_generated() -> None:
    """Passage links resolve only from the curated map, never from reply text."""
    content = ApprovedContent(
        product_name="Test",
        greeting="Hello.",
        fallback="No info.",
        price_reply="On a call.",
        curriculum_reply="On a call.",
        financing_reply="Options exist.",
        stop_reply="Stopping.",
        handoff_recipient="Sam",
        handoff_message="Connect with Sam.",
        links=(
            ProfileLink("Schedule", "https://example.com/schedule", when="passage", passage_ids=("k2",)),
            ProfileLink("Contact", "https://example.com/contact", when="contact"),
        ),
    )
    passages = (
        KbPassage(id="k1", text="We teach web development.", keywords=("courses",)),
        KbPassage(id="k2", text="Classes run on weekday afternoons.", keywords=("schedule",)),
    )
    profile = Profile(
        name="links",
        content=content,
        passages=passages,
        prompts=PromptSet(system="You are a test assistant."),
        theme=Theme(name="test"),
    )
    engine = ConversationEngine(profile, store=InMemorySessionStore())

    hit = RetrievalHit(passage=passages[1], score=0.9, term_coverage=0.9)
    assert [link.url for link in engine._links_for("passage", [hit])] == [
        "https://example.com/schedule"
    ]

    # An unrelated passage produces no links.
    other = RetrievalHit(passage=passages[0], score=0.1, term_coverage=0.1)
    assert engine._links_for("passage", [other]) == ()

    # Contact links are selected by reply context.
    assert [link.url for link in engine._links_for("contact")] == ["https://example.com/contact"]
