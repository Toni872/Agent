"""Pilot operability metrics endpoint."""

from fastapi import APIRouter, Depends, Request

from core.api.auth import require_operator
from core.audit_report import build_audit_report
from core.db import load_messages

router = APIRouter()


@router.get("/metrics", dependencies=[Depends(require_operator)])
async def metrics(request: Request, session_id: str | None = None) -> dict[str, object]:
    """Return aggregated audit/operability metrics for pilot monitoring."""
    rows = await load_messages(request.app.state.db_engine, session_id) if session_id else []
    if not session_id:
        # load all rows by querying directly
        from sqlmodel import select
        from sqlmodel.ext.asyncio.session import AsyncSession

        from core.models import MessageRow
        async with AsyncSession(request.app.state.db_engine) as session:
            result = await session.exec(select(MessageRow))
            rows = list(result.all())
            rows.sort(key=lambda r: (r.created_at, r.id or 0))
    return build_audit_report(rows)
