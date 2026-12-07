"""Vercel ASGI entrypoint.

Vercel's Python runtime imports a top-level ``app`` from a supported filename;
this module re-exports the FastAPI application defined in ``core/api/app.py``.
"""

from core.api.app import app

__all__ = ["app"]
