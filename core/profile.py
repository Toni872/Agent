"""Profile schema: the contract every client profile must fulfil.

The core references only these shapes. Concrete copy, passages, prompts and
theme colours are provided by a ``profiles/<name>/`` package.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class KbPassage:
    """A single retrievable knowledge-base passage/chunk."""

    id: str
    text: str
    keywords: tuple[str, ...] = field(default_factory=tuple)
    # Optional retrieval aids and answer text for RAG-style profiles.
    answer: str = ""
    terms: tuple[str, ...] = field(default_factory=tuple)
    example_queries: tuple[str, ...] = field(default_factory=tuple)
    source: str = ""
    # DAT-* / RAG metadata (guide §7.4). All optional for backward compatibility.
    tipo: str = ""
    etapa: str = ""
    idioma: str = "es-ES"
    vigencia: str = ""  # review/approval date, YYYY-MM-DD
    expires_at: str = ""  # optional expiry date, YYYY-MM-DD; expired chunks are filtered
    contexto: str = ""  # 1-2 sentences situating the chunk in its document

    @property
    def retrieval_text(self) -> str:
        """Text used for indexing; includes contextualized content."""
        answer = self.answer or self.text
        parts = [
            self.contexto,
            self.text,
            answer,
            *self.keywords,
            *self.terms,
            *self.example_queries,
        ]
        return " ".join(part for part in parts if part)


@dataclass(frozen=True)
class PromptSet:
    """Prompt fragments owned by the profile, never hardcoded in the core."""

    system: str
    catalog: str = ""
    objections: str = ""
    call_text: str = ""


@dataclass(frozen=True)
class Theme:
    """Neutral visual identity used by the report generator."""

    name: str
    primary: str = "#2b6cb0"
    accent: str = "#2c5282"
    background: str = "#ffffff"
    font: str = "Helvetica"


@dataclass(frozen=True)
class ApprovedContent:
    """Approved copy and handoff targets, filled entirely by the profile."""

    product_name: str
    greeting: str
    fallback: str
    price_reply: str
    curriculum_reply: str
    financing_reply: str
    stop_reply: str
    handoff_recipient: str
    handoff_message: str
    # Optional parity/profile fields.
    formation_name: str = ""
    agent_role: str = ""
    company_presentation: str = ""
    general_description: str = ""
    methodology: str = ""
    outcomes: str = ""
    catalogue_answer: str = ""
    call_accepted_reply: str = ""
    complaint_reply: str = ""
    sensitive_topic_reply: str = ""
    low_confidence_reply: str = ""
    # Approved non-committal answer to delivery-timeline questions. Empty falls
    # back to ``fallback`` so other profiles keep their previous behaviour.
    timeline_reply: str = ""
    initial_message: str = ""
    abuse_reply: str = ""
    # Booking link (Calendly/Cal.com/Google Calendar) offered when a lead accepts a call.
    booking_url: str = ""
    # Profile-owned conversational questions (fall back to core defaults when empty).
    follow_ups: tuple[str, ...] = ()
    call_questions: tuple[str, ...] = ()
    # Target LeadProfile field for each follow_up (same length as follow_ups).
    # Empty string means "log the answer only". Empty tuple falls back to the
    # core course-centric mapping for backward compatibility.
    follow_up_fields: tuple[str, ...] = ()
    contact_received_reply: str = ""
    contact_declined_reply: str = ""


@dataclass(frozen=True)
class Profile:
    """A complete, self-contained client profile."""

    name: str
    content: ApprovedContent
    passages: tuple[KbPassage, ...]
    prompts: PromptSet
    theme: Theme
    forbidden_topics: tuple[str, ...] = field(default_factory=tuple)
