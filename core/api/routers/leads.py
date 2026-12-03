"""Operator-only lead inbox."""

import json
import logging
from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel
from sqlalchemy import column, text
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from core.api.auth import require_operator
from core.models import MessageRow, SessionStateRow
from core.redaction import redact

logger = logging.getLogger(__name__)
router = APIRouter()

LeadStatus = Literal["active", "handoff", "do_not_contact"]
ContactStatus = Literal["not_requested", "awaiting", "captured", "declined"]


class LeadInboxItem(BaseModel):
    session_id: str
    last_activity: datetime
    status: LeadStatus
    contact_capture_status: ContactStatus
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    objective: str | None = None
    level: str | None = None
    availability: str | None = None
    deadline: str | None = None
    decision_maker: str | None = None
    budget: str | None = None
    last_message: str | None = None


class LeadInboxResponse(BaseModel):
    items: list[LeadInboxItem]


def _text_or_none(value: object) -> str | None:
    return value if isinstance(value, str) and value else None


def _lead_status(data: dict[str, object], lead: dict[str, object]) -> LeadStatus:
    value = data.get("conversation_status")
    if value == "do_not_contact" or data.get("stopped") is True or lead.get("no_contact") is True:
        return "do_not_contact"
    if value == "handoff" or data.get("handoff_fired") is True or data.get("escalated") is True:
        return "handoff"
    return "active"


@router.get(
    "/leads",
    response_model=LeadInboxResponse,
    dependencies=[Depends(require_operator)],
)
async def leads(request: Request, response: Response) -> LeadInboxResponse:
    """List recent conversations for the currently served profile."""
    response.headers["Cache-Control"] = "private, no-store"
    profile = request.app.state.profile.name
    async with AsyncSession(request.app.state.db_engine) as session:
        state_result = await session.exec(
            select(SessionStateRow).order_by(text("updated_at DESC"))
        )
        state_rows = list(state_result.all())
        session_ids = [row.session_id for row in state_rows]
        if not session_ids:
            return LeadInboxResponse(items=[])

        message_result = await session.exec(
            select(MessageRow)
            .where(
                MessageRow.profile == profile,
                column("session_id").in_(session_ids),
            )
            .order_by(text("created_at DESC, id DESC"))
        )
        message_rows = list(message_result.all())

    latest_messages: dict[str, MessageRow] = {}
    latest_user_messages: dict[str, MessageRow] = {}
    for message_row in message_rows:
        latest_messages.setdefault(message_row.session_id, message_row)
        if message_row.role == "user":
            latest_user_messages.setdefault(message_row.session_id, message_row)

    items: list[LeadInboxItem] = []
    for state_row in state_rows:
        latest = latest_messages.get(state_row.session_id)
        if latest is None:
            continue
        try:
            plaintext = request.app.state.state_cipher.decrypt_state_json(state_row.state_json)
            data = json.loads(plaintext)
        except json.JSONDecodeError:
            logger.warning("Skipping lead with invalid session state: %s", state_row.session_id)
            continue
        if not isinstance(data, dict):
            logger.warning("Skipping lead with non-object session state: %s", state_row.session_id)
            continue
        raw_lead = data.get("lead")
        lead = raw_lead if isinstance(raw_lead, dict) else {}
        status = _lead_status(data, lead)
        raw_contact_status = data.get("contact_capture_status")
        contact_status: ContactStatus = (
            raw_contact_status
            if raw_contact_status in {"not_requested", "awaiting", "captured", "declined"}
            else "not_requested"
        )
        last_user_message = latest_user_messages.get(state_row.session_id)
        items.append(
            LeadInboxItem(
                session_id=state_row.session_id,
                last_activity=state_row.updated_at,
                status=status,
                contact_capture_status=contact_status,
                name=_text_or_none(lead.get("name")),
                email=None if status == "do_not_contact" else _text_or_none(lead.get("email")),
                phone=None if status == "do_not_contact" else _text_or_none(lead.get("phone")),
                objective=_text_or_none(lead.get("objective")),
                level=_text_or_none(lead.get("level")),
                availability=_text_or_none(lead.get("availability")),
                deadline=_text_or_none(lead.get("deadline")),
                decision_maker=_text_or_none(lead.get("decision_maker")),
                budget=_text_or_none(lead.get("budget")),
                last_message=redact(last_user_message.content) if last_user_message else None,
            )
        )

    return LeadInboxResponse(items=items)
