"""Tests for the database URL normalization and engine construction."""

from core.db import normalize_database_url


def test_sqlite_url_is_left_untouched() -> None:
    url = "sqlite+aiosqlite:///./agent.db"
    normalized, connect_args = normalize_database_url(url)
    assert normalized == url
    assert connect_args == {}


def test_postgresql_url_swaps_to_asyncpg() -> None:
    url = "postgresql://user:pass@host:5432/db"
    normalized, connect_args = normalize_database_url(url)
    assert normalized.startswith("postgresql+asyncpg://")
    assert "prepared_statement_cache_size=0" in normalized
    assert connect_args["ssl"] is True
    assert connect_args["statement_cache_size"] == 0


def test_postgres_short_scheme_drops_sslmode() -> None:
    url = "postgres://user:pass@host/db?sslmode=require"
    normalized, _ = normalize_database_url(url)
    assert normalized.startswith("postgresql+asyncpg://")
    assert "sslmode" not in normalized
    assert "prepared_statement_cache_size=0" in normalized
