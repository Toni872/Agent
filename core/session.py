"""Conversation state and its persistence abstraction.

The engine depends on :class:`SessionStore` and works fine with the in-memory
implementation. SQLite persistence and retention are layered separately so the
dialogue core stays deterministic and testable.
"""

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Literal, Protocol

from sqlalchemy.ext.asyncio import AsyncEngine

from core.db import load_session_state, save_message, save_session_state
from core.encryption import StateCipher

EmotionalState = Literal["positive", "neutral", "negative"]
ContactCaptureStatus = Literal["not_requested", "awaiting", "captured", "declined"]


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
    budget: str | None = None
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    no_contact: bool = False


ConversationStatus = Literal["active", "handoff", "stopped", "do_not_contact"]


@dataclass
class SessionState:
    """Mutable per-session state."""

    session_id: str
    turns: list[Turn] = field(default_factory=list)
    escalated: bool = False
    stopped: bool = False
    handoff_fired: bool = False
    handoff_reason: str | None = None
    contact_capture_status: ContactCaptureStatus = "not_requested"
    conversation_status: ConversationStatus = "active"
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
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    total_cost_usd: float = 0.0
    lead: LeadProfile = field(default_factory=LeadProfile)


class SessionStore(Protocol):
    """Async persistence contract consumed by the conversation engine."""

    async def add_turn(
        self,
        session_id: str,
        role: str,
        content: str,
        *,
        intent: str = "conversation",
        guard: str | None = None,
        action: str = "none",
        doubt_registered: bool = False,
        escalated: bool = False,
        stopped: bool = False,
        retrieved_ids: tuple[str, ...] = (),
        latency_ms: int | None = None,
        input_tokens: int | None = None,
        output_tokens: int | None = None,
        cost_usd: float | None = None,
        profile: str | None = None,
    ) -> None: ...

    async def mark_escalated(self, session_id: str) -> None: ...

    async def mark_stopped(self, session_id: str) -> None: ...

    async def get(self, session_id: str) -> SessionState: ...

    async def save_state(self, session_id: str) -> None: ...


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

    async def add_turn(
        self,
        session_id: str,
        role: str,
        content: str,
        *,
        intent: str = "conversation",
        guard: str | None = None,
        action: str = "none",
        doubt_registered: bool = False,
        escalated: bool = False,
        stopped: bool = False,
        retrieved_ids: tuple[str, ...] = (),
        latency_ms: int | None = None,
        input_tokens: int | None = None,
        output_tokens: int | None = None,
        cost_usd: float | None = None,
        profile: str | None = None,
    ) -> None:
        del (
            intent,
            guard,
            action,
            doubt_registered,
            escalated,
            stopped,
            retrieved_ids,
            latency_ms,
            input_tokens,
            output_tokens,
            cost_usd,
            profile,
        )
        state = self._get_or_create(session_id)
        state.turns.append(Turn(role=role, content=content, at=datetime.now(UTC)))

    async def mark_escalated(self, session_id: str) -> None:
        state = self._get_or_create(session_id)
        state.escalated = True
        state.handoff_fired = True
        state.conversation_status = "handoff"

    async def mark_stopped(self, session_id: str) -> None:
        state = self._get_or_create(session_id)
        state.stopped = True
        state.lead.no_contact = True
        state.lead.email = None
        state.lead.phone = None
        state.conversation_status = "do_not_contact"

    async def get(self, session_id: str) -> SessionState:
        return self._get_or_create(session_id)

    async def save_state(self, session_id: str) -> None:
        del session_id

class SqliteSessionStore:
    """Session store that keeps state in memory and persists audit turns to SQLite."""

    def __init__(self, db_engine: AsyncEngine, cipher: StateCipher) -> None:
        self._db_engine = db_engine
        self._cipher = cipher
        self._sessions: dict[str, SessionState] = {}

    def _serialize_state(self, state: SessionState) -> str:
        payload = {
            "session_id": state.session_id,
            "turns": [
                {"role": t.role, "content": t.content, "at": t.at.isoformat()} for t in state.turns
            ],
            "escalated": state.escalated,
            "stopped": state.stopped,
            "handoff_fired": state.handoff_fired,
            "handoff_reason": state.handoff_reason,
            "contact_capture_status": state.contact_capture_status,
            "conversation_status": state.conversation_status,
            "call_proposed_last_turn": state.call_proposed_last_turn,
            "call_proposal_count": state.call_proposal_count,
            "turns_since_call": state.turns_since_call,
            "weak_retrievals": state.weak_retrievals,
            "follow_up_index": state.follow_up_index,
            "call_question_index": state.call_question_index,
            "asked_cal": list(state.asked_cal),
            "pending_qualification": state.pending_qualification,
            "qualification_answers": [list(x) for x in state.qualification_answers],
            "doubt_messages": list(state.doubt_messages),
            "total_input_tokens": state.total_input_tokens,
            "total_output_tokens": state.total_output_tokens,
            "total_cost_usd": state.total_cost_usd,
            "lead": {
                "emotional_state": state.lead.emotional_state,
                "objective": state.lead.objective,
                "level": state.lead.level,
                "availability": state.lead.availability,
                "deadline": state.lead.deadline,
                "decision_maker": state.lead.decision_maker,
                "budget": state.lead.budget,
                "name": state.lead.name,
                "email": state.lead.email,
                "phone": state.lead.phone,
                "no_contact": state.lead.no_contact,
            },
        }
        serialized = json.dumps(payload, ensure_ascii=False)
        return self._cipher.encrypt_state_json(serialized)

    def _deserialize_state(self, raw: str) -> SessionState | None:
        plaintext = self._cipher.decrypt_state_json(raw)
        try:
            data = json.loads(plaintext)
        except json.JSONDecodeError:
            return None
        if not isinstance(data, dict):
            return None
        state = SessionState(session_id=str(data.get("session_id", "")))
        turns = data.get("turns", [])
        if isinstance(turns, list):
            for t in turns:
                if not isinstance(t, dict):
                    continue
                at_raw = t.get("at")
                try:
                    at = datetime.fromisoformat(str(at_raw)) if at_raw else datetime.now(UTC)
                except Exception:
                    at = datetime.now(UTC)
                state.turns.append(
                    Turn(role=str(t.get("role", "")), content=str(t.get("content", "")), at=at)
                )
        for key in (
            "escalated",
            "stopped",
            "handoff_fired",
            "call_proposed_last_turn",
        ):
            if isinstance(data.get(key), bool):
                setattr(state, key, data[key])
        handoff_reason = data.get("handoff_reason")
        if handoff_reason is None or isinstance(handoff_reason, str):
            state.handoff_reason = handoff_reason
        contact_status = data.get("contact_capture_status")
        if contact_status in {"not_requested", "awaiting", "captured", "declined"}:
            state.contact_capture_status = contact_status
        elif state.handoff_fired:
            state.contact_capture_status = "awaiting"
        status = data.get("conversation_status")
        if status in {"active", "handoff", "stopped", "do_not_contact"}:
            state.conversation_status = status
        elif state.stopped:
            state.conversation_status = "stopped"
        elif state.escalated or state.handoff_fired:
            state.conversation_status = "handoff"
        for key in (
            "call_proposal_count",
            "turns_since_call",
            "weak_retrievals",
            "follow_up_index",
            "call_question_index",
        ):
            val = data.get(key)
            if isinstance(val, int):
                setattr(state, key, val)
        asked = data.get("asked_cal")
        if isinstance(asked, list):
            state.asked_cal = [str(x) for x in asked]
        pending = data.get("pending_qualification")
        if pending is None or isinstance(pending, str):
            state.pending_qualification = pending
        qa = data.get("qualification_answers")
        if isinstance(qa, list):
            state.qualification_answers = [
                (str(x[0]), str(x[1])) for x in qa if isinstance(x, list) and len(x) == 2
            ]
        dm = data.get("doubt_messages")
        if isinstance(dm, list):
            state.doubt_messages = [str(x) for x in dm]
        for key in ("total_input_tokens", "total_output_tokens"):
            val = data.get(key)
            if isinstance(val, int):
                setattr(state, key, val)
        cost_val = data.get("total_cost_usd")
        if isinstance(cost_val, (int, float)):
            state.total_cost_usd = float(cost_val)
        lead = data.get("lead")
        if isinstance(lead, dict):
            es = lead.get("emotional_state")
            if es in ("positive", "neutral", "negative"):
                state.lead.emotional_state = es
            for key in (
                "objective", "level", "availability", "deadline", "decision_maker", "budget",
                "name", "email", "phone",
            ):
                val = lead.get(key)
                if val is None or isinstance(val, str):
                    setattr(state.lead, key, val)
            if isinstance(lead.get("no_contact"), bool):
                state.lead.no_contact = lead["no_contact"]
        return state

    async def _persist_state(self, state: SessionState) -> None:
        await save_session_state(self._db_engine, state.session_id, self._serialize_state(state))

    async def _rehydrate(self, session_id: str) -> SessionState:
        from core.db import load_messages

        raw = await load_session_state(self._db_engine, session_id)
        state = self._deserialize_state(raw) if raw else None
        if state is None or state.session_id != session_id:
            state = SessionState(session_id=session_id)
            rows = await load_messages(self._db_engine, session_id)
            for row in rows:
                state.turns.append(Turn(role=row.role, content=row.content, at=row.created_at))
                if row.escalated:
                    state.escalated = True
                    state.handoff_fired = True
                if row.stopped:
                    state.stopped = True
                    state.lead.no_contact = True
        if state.stopped:
            state.conversation_status = "do_not_contact"
        elif state.escalated or state.handoff_fired:
            state.conversation_status = "handoff"
        self._sessions[session_id] = state
        return state

    async def _get_or_create(self, session_id: str) -> SessionState:
        state = self._sessions.get(session_id)
        if state is None:
            state = await self._rehydrate(session_id)
        return state

    async def add_turn(
        self,
        session_id: str,
        role: str,
        content: str,
        *,
        intent: str = "conversation",
        guard: str | None = None,
        action: str = "none",
        doubt_registered: bool = False,
        escalated: bool = False,
        stopped: bool = False,
        retrieved_ids: tuple[str, ...] = (),
        latency_ms: int | None = None,
        input_tokens: int | None = None,
        output_tokens: int | None = None,
        cost_usd: float | None = None,
        profile: str | None = None,
    ) -> None:
        state = await self._get_or_create(session_id)
        state.turns.append(Turn(role=role, content=content, at=datetime.now(UTC)))
        await save_message(
            self._db_engine,
            session_id,
            role,
            content,
            escalated=escalated,
            intent=intent,
            guard=guard,
            action=action,
            doubt_registered=doubt_registered,
            stopped=stopped,
            retrieved_ids=json.dumps(list(retrieved_ids), ensure_ascii=False),
            latency_ms=latency_ms,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost_usd,
            profile=profile,
        )
        await self._persist_state(state)

    async def mark_escalated(self, session_id: str) -> None:
        state = await self._get_or_create(session_id)
        state.escalated = True
        state.handoff_fired = True
        state.conversation_status = "handoff"
        await self._persist_state(state)

    async def mark_stopped(self, session_id: str) -> None:
        state = await self._get_or_create(session_id)
        state.stopped = True
        state.lead.no_contact = True
        state.lead.email = None
        state.lead.phone = None
        state.conversation_status = "do_not_contact"
        await self._persist_state(state)

    async def get(self, session_id: str) -> SessionState:
        return await self._get_or_create(session_id)

    async def save_state(self, session_id: str) -> None:
        state = await self._get_or_create(session_id)
        await self._persist_state(state)
