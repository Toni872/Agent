"""Conversation state and its persistence abstraction.

The engine depends on :class:`SessionStore` and works fine with the in-memory
implementation. SQLite persistence and retention are layered separately so the
dialogue core stays deterministic and testable.
"""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Literal, Protocol

EmotionalState = Literal["positive", "neutral", "negative"]


@dataclass(frozen=True)
class Turn:
    """A single stored utterance, already redacted."""

    role: str
    content: str
    at: datetime


@dataclass
class LeadProfile:
    """Qualification/profile captured during conversation."""

    emotional_state: EmotionalState | None = None
    objective: str | None = None
    level: str | None = None
    availability: str | None = None
    deadline: str | None = None
    decision_maker: str | None = None
    name: str | None = None
    no_contact: bool = False


@dataclass
class SessionState:
    """Mutable per-session state."""

    session_id: str
    turns: list[Turn] = field(default_factory=list)
    escalated: bool = False
    stopped: bool = False
    handoff_fired: bool = False
    call_proposed_last_turn: bool = False
    call_proposal_count: int = 0
    turns_since_call: int = 0
    weak_retrievals: int = 0
    follow_up_index: int = 0
    call_question_index: int = 0
    asked_cal: list[str] = field(default_factory=list)
    pending_qualification: str | None = None
    qualification_answers: list[tuple[str, str]] = field(default_factory=list)
    doubt_messages: list[str] = field(default_factory=list)
    lead: LeadProfile = field(default_factory=LeadProfile)


class SessionStore(Protocol):
    """Async persistence contract consumed by the conversation engine."""

    async def add_turn(self, session_id: str, role: str, content: str) -> None: ...

    async def mark_escalated(self, session_id: str) -> None: ...

    async def mark_stopped(self, session_id: str) -> None: ...

    async def get(self, session_id: str) -> SessionState: ...


class InMemorySessionStore:
    """Process-local store; the default for tests and the demo app."""

    def __init__(self) -> None:
        self._sessions: dict[str, SessionState] = {}

    def _get_or_create(self, session_id: str) -> SessionState:
        state = self._sessions.get(session_id)
        if state is None:
            state = SessionState(session_id=session_id)
            self._sessions[session_id] = state
        return state

    async def add_turn(self, session_id: str, role: str, content: str) -> None:
        state = self._get_or_create(session_id)
        state.turns.append(Turn(role=role, content=content, at=datetime.now(UTC)))

    async def mark_escalated(self, session_id: str) -> None:
        state = self._get_or_create(session_id)
        state.escalated = True
        state.handoff_fired = True

    async def mark_stopped(self, session_id: str) -> None:
        state = self._get_or_create(session_id)
        state.stopped = True
        state.lead.no_contact = True

    async def get(self, session_id: str) -> SessionState:
        return self._get_or_create(session_id)
