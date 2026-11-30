"""Runnable ASGI entrypoint.

Builds the FastAPI app for a single profile so the demo can be served with a
plain uvicorn invocation::

    AGENT_BASIC_AUTH_USER=demo AGENT_BASIC_AUTH_PASSWORD=demo \
        uv run uvicorn core.api.app:app --host 0.0.0.0 --port 8000

The served profile is selected with ``AGENT_PROFILE`` (defaults to ``demo``).
"""

from core.api.main import create_app
from core.config import get_settings
from core.loader import load_profile

_settings = get_settings()
app = create_app(load_profile(_settings.agent_profile), settings=_settings)
