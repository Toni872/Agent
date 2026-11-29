"""Profile knowledge ingestion.

Loads approved knowledge chunks from `profiles/<name>/knowledge/*.md`.
Format: Markdown with simple YAML-like frontmatter (no external deps).
Only approved chunks with required metadata are ingested. Expired chunks can be
filtered at retrieval time via KbPassage.expires_at.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from core.profile import KbPassage

_REQUIRED = {"id", "tipo", "etapa", "fuente", "vigencia", "texto"}
_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", re.DOTALL)


@dataclass(frozen=True)
class KnowledgeLoadError:
    path: str
    reason: str


def _parse_scalar(value: str) -> str | bool | list[str]:
    v = value.strip()
    if v.lower() in {"true", "yes"}:
        return True
    if v.lower() in {"false", "no"}:
        return False
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        if not inner:
            return []
        parts = [p.strip().strip("'\"") for p in inner.split(",")]
        return [p for p in parts if p]
    if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
        return v[1:-1]
    return v


def parse_knowledge_markdown(text: str) -> dict[str, object]:
    m = _FRONTMATTER_RE.match(text)
    if not m:
        raise ValueError("missing frontmatter")
    fm_text, body = m.group(1), m.group(2).strip()
    data: dict[str, object] = {}
    for raw in fm_text.splitlines():
        line = raw.rstrip()
        if not line or line.lstrip().startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        data[key.strip()] = _parse_scalar(val)
    data["texto"] = body
    return data


def _as_str(data: dict[str, object], key: str) -> str:
    v = data.get(key, "")
    return v if isinstance(v, str) else ""


def _as_tuple(data: dict[str, object], key: str) -> tuple[str, ...]:
    v = data.get(key, ())
    if isinstance(v, list):
        return tuple(str(x) for x in v if str(x).strip())
    if isinstance(v, str) and v.strip():
        return (v.strip(),)
    return ()


def load_knowledge_dir(path: str | Path) -> tuple[KbPassage, ...]:
    base = Path(path)
    if not base.exists():
        return ()
    passages: list[KbPassage] = []
    errors: list[KnowledgeLoadError] = []
    for file in sorted(base.glob("*.md")):
        try:
            data = parse_knowledge_markdown(file.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            errors.append(KnowledgeLoadError(str(file), str(exc)))
            continue
        missing = [k for k in ("id","tipo","etapa","fuente","vigencia") if not _as_str(data, k)]
        body = _as_str(data, "texto")
        if not body:
            missing.append("texto")
        if missing:
            errors.append(KnowledgeLoadError(str(file), f"missing: {','.join(missing)}"))
            continue
        if data.get("approved") is False:
            continue
        passages.append(KbPassage(
            id=_as_str(data, "id"),
            text=body,
            answer=body,
            keywords=_as_tuple(data, "keywords"),
            terms=_as_tuple(data, "terms"),
            example_queries=_as_tuple(data, "example_queries"),
            source=_as_str(data, "fuente"),
            tipo=_as_str(data, "tipo"),
            etapa=_as_str(data, "etapa"),
            idioma=_as_str(data, "idioma") or "es-ES",
            vigencia=_as_str(data, "vigencia"),
            expires_at=_as_str(data, "review_by") or _as_str(data, "expires_at"),
            contexto=_as_str(data, "contexto"),
        ))
    if errors:
        details = "; ".join(f"{e.path}: {e.reason}" for e in errors)
        raise ValueError(f"Knowledge ingestion errors: {details}")
    return tuple(passages)
