"""Profile knowledge ingestion.

Loads approved knowledge chunks from `profiles/<name>/knowledge/*.md`.
Format: Markdown with simple YAML-like frontmatter (no external deps).
Only approved, non-draft chunks with required DAT metadata are ingested.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from core.profile import KbPassage

_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", re.DOTALL)
_REQUIRED = ("id", "tipo", "etapa", "fuente", "vigencia")
_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@dataclass(frozen=True)
class KnowledgeIssue:
    path: str
    reason: str
    severity: str = "error"  # error|warn


@dataclass(frozen=True)
class KnowledgeAudit:
    approved: tuple[KbPassage, ...]
    issues: tuple[KnowledgeIssue, ...] = field(default_factory=tuple)
    drafts: tuple[str, ...] = field(default_factory=tuple)
    approved_ids: tuple[str, ...] = field(default_factory=tuple)

    @property
    def ok(self) -> bool:
        return not any(i.severity == "error" for i in self.issues)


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
    if (v.startswith('"') and v.endswith('"')) or (v.startswith("'",) and v.endswith("'")):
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
    return v if isinstance(v, str) else str(v) if isinstance(v, (int, float)) else ""


def _as_tuple(data: dict[str, object], key: str) -> tuple[str, ...]:
    v = data.get(key, ())
    if isinstance(v, list):
        return tuple(str(x) for x in v if str(x).strip())
    if isinstance(v, str) and v.strip():
        return (v.strip(),)
    return ()


def _is_iso_date(value: str) -> bool:
    return bool(_ISO_DATE.match(value))


def _is_expired(expires_at: str, today: str) -> bool:
    return bool(expires_at and _is_iso_date(expires_at) and _is_iso_date(today) and expires_at < today)


def audit_knowledge_dir(path: str | Path, *, today: str | None = None) -> KnowledgeAudit:
    base = Path(path)
    if not base.exists():
        return KnowledgeAudit(approved=())
    today_s = today or datetime.now(UTC).date().isoformat()
    passages: list[KbPassage] = []
    issues: list[KnowledgeIssue] = []
    drafts: list[str] = []
    seen_ids: set[str] = set()

    for file in sorted(base.glob("*.md")):
        rel = str(file)
        try:
            data = parse_knowledge_markdown(file.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            issues.append(KnowledgeIssue(rel, f"parse: {exc}"))
            continue

        body = _as_str(data, "texto")
        missing = [k for k in _REQUIRED if not _as_str(data, k)]
        if not body:
            missing.append("texto")
        status = _as_str(data, "status").lower() or ("approved" if data.get("approved") is True else "draft")
        approved = data.get("approved") is True or status == "approved"
        if missing:
            issues.append(KnowledgeIssue(rel, f"missing: {','.join(missing)}"))
            continue
        if not approved or status in {"draft", "pending", "review"}:
            drafts.append(rel)
            continue

        pid = _as_str(data, "id")
        if pid in seen_ids:
            issues.append(KnowledgeIssue(rel, f"duplicate id: {pid}"))
            continue
        seen_ids.add(pid)

        vigencia = _as_str(data, "vigencia")
        review_by = _as_str(data, "review_by") or _as_str(data, "expires_at")
        for dk, dv in (("vigencia", vigencia), ("review_by", review_by)):
            if dv and not _is_iso_date(dv):
                issues.append(KnowledgeIssue(rel, f"invalid date {dk}: {dv}"))
        if review_by and _is_iso_date(review_by) and _is_expired(review_by, today_s):
            issues.append(KnowledgeIssue(rel, f"expired review_by: {review_by}", severity="warn"))

        passages.append(KbPassage(
            id=pid,
            text=body,
            answer=body,
            keywords=_as_tuple(data, "keywords"),
            terms=_as_tuple(data, "terms"),
            example_queries=_as_tuple(data, "example_queries"),
            source=_as_str(data, "fuente"),
            tipo=_as_str(data, "tipo"),
            etapa=_as_str(data, "etapa"),
            idioma=_as_str(data, "idioma") or "es-ES",
            vigencia=vigencia,
            expires_at=review_by,
            contexto=_as_str(data, "contexto"),
        ))

    return KnowledgeAudit(
        approved=tuple(passages),
        issues=tuple(issues),
        drafts=tuple(drafts),
        approved_ids=tuple(p.id for p in passages),
    )


def load_knowledge_dir(path: str | Path) -> tuple[KbPassage, ...]:
    audit = audit_knowledge_dir(path)
    errors = [i for i in audit.issues if i.severity == "error"]
    if errors:
        details = "; ".join(f"{e.path}: {e.reason}" for e in errors)
        raise ValueError(f"Knowledge ingestion errors: {details}")
    return audit.approved
