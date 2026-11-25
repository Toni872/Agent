"""Structured logging setup (structlog)."""

import structlog


def configure_logging(debug: bool = False) -> None:
    """Configure process-wide structured logging."""
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer() if not debug else structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            "DEBUG" if debug else "INFO"
        ),
    )


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """Return a namespaced bound logger."""
    return structlog.stdlib.get_logger(name)
