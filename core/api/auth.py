"""HTTP Basic auth dependency, fail-closed when operator credentials are unset."""

import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from core.config import Settings

_security = HTTPBasic(auto_error=False)


async def require_operator(
    request: Request,
    credentials: Annotated[HTTPBasicCredentials | None, Depends(_security)],
) -> str:
    """Allow access only to configured operators; fail closed when unset."""
    settings: Settings = request.app.state.settings
    expected_user = settings.agent_basic_auth_user
    expected_password = settings.agent_basic_auth_password
    if not expected_user or not expected_password:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Operator authentication is not configured.",
        )
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Basic"},
        )
    user_ok = secrets.compare_digest(credentials.username, expected_user)
    password_ok = secrets.compare_digest(credentials.password, expected_password)
    if not (user_ok and password_ok):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials.",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


async def require_operator_or_public_demo(
    request: Request,
    credentials: Annotated[HTTPBasicCredentials | None, Depends(_security)],
) -> str:
    """Allow chat access on a public demo, otherwise require operator auth.

    ``agent_public_demo`` is an explicit, opt-in switch used only for the
    demo surface (the static frontend talks to the same origin and cannot hide
    credentials). Every other route keeps ``require_operator``.
    """
    settings: Settings = request.app.state.settings
    if settings.agent_public_demo:
        return "public"
    return await require_operator(request, credentials)
