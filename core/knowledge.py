"""Profile knowledge ingestion.

Loads approved knowledge chunks from `profiles/<name>/knowledge/*.md`.
Format: Markdown with simple YAML-like frontmatter (no external deps).
Only approved, non-draft chunks with required DAT metadata are ingested.
"""

from __future__ import annotations

import json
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
class KnowledgeRecord:
    """Version/approval traceability for one DAT entry."""

    id: str
    path: str
    status: str
    version: str
    approved_by: str
    approved_at: str
    vigencia: str
    review_by: str


@dataclass(frozen=True)
class KnowledgeAudit:
    approved: tuple[KbPassage, ...]
    issues: tuple[KnowledgeIssue, ...] = field(default_factory=tuple)
    drafts: tuple[str, ...] = field(default_factory=tuple)
    approved_ids: tuple[str, ...] = field(default_factory=tuple)
    records: tuple[KnowledgeRecord, ...] = field(default_factory=tuple)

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
    records: list[KnowledgeRecord] = []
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

        version = _as_str(data, "version")
        approved_by = _as_str(data, "approved_by")
        approved_at = _as_str(data, "approved_at")
        if approved_at and not _is_iso_date(approved_at):
            issues.append(KnowledgeIssue(rel, f"invalid date approved_at: {approved_at}"))
        for field_name in ("version", "approved_by", "approved_at"):
            if not _as_str(data, field_name):
                issues.append(
                    KnowledgeIssue(rel, f"missing traceability field: {field_name}", severity="warn")
                )

        records.append(KnowledgeRecord(
            id=pid,
            path=rel,
            status=status,
            version=version,
            approved_by=approved_by,
            approved_at=approved_at,
            vigencia=vigencia,
            review_by=review_by,
        ))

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
        records=tuple(records),
    )


def load_knowledge_dir(path: str | Path) -> tuple[KbPassage, ...]:
    audit = audit_knowledge_dir(path)
    errors = [i for i in audit.issues if i.severity == "error"]
    if errors:
        details = "; ".join(f"{e.path}: {e.reason}" for e in errors)
        raise ValueError(f"Knowledge ingestion errors: {details}")
    return audit.approved


# --- Versioning, approval history and promotion ---------------------------------


def _history_path(path: str | Path) -> Path:
    return Path(path) / "history.jsonl"


def load_history(path: str | Path) -> list[dict[str, str]]:
    """Read the append-only approval history (one JSON object per line)."""
    hp = _history_path(path)
    if not hp.exists():
        return []
    out: list[dict[str, str]] = []
    for line in hp.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(entry, dict):
            out.append({str(k): str(v) for k, v in entry.items()})
    return out


def append_history(path: str | Path, record: dict[str, str]) -> None:
    hp = _history_path(path)
    hp.parent.mkdir(parents=True, exist_ok=True)
    with hp.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def _quote_scalar(value: str) -> str:
    if re.fullmatch(r"[A-Za-z0-9_.\-]+", value):
        return value
    return json.dumps(value, ensure_ascii=False)


def _apply_frontmatter_updates(fm: list[str], updates: dict[str, str]) -> list[str]:
    out = fm
    for key, value in updates.items():
        pattern = re.compile(rf"^({re.escape(key)}\s*:)(.*)$")
        replaced = False
        for i, line in enumerate(out):
            if pattern.match(line):
                out[i] = f"{key}: {value}"
                replaced = True
                break
        if not replaced:
            out.append(f"{key}: {value}")
    return out


def rewrite_knowledge_file(path: str | Path, updates: dict[str, str]) -> None:
    """Apply field updates to a markdown file's frontmatter, preserving the body."""
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    lines = text.split("\n")
    close = None
    seen = 0
    for i, line in enumerate(lines):
        if line.strip() == "---":
            seen += 1
            if seen == 2:
                close = i
                break
    if close is None:
        raise ValueError("missing closing frontmatter")
    fm = _apply_frontmatter_updates(lines[1:close], updates)
    p.write_text("\n".join([lines[0], *fm, *lines[close:]]), encoding="utf-8")


def _bump_version(current: str) -> str:
    if current.isdigit():
        return str(int(current) + 1)
    return "1"


@dataclass(frozen=True)
class PromoteResult:
    id: str
    path: str
    from_version: str
    to_version: str
    approved_by: str
    approved_at: str


def promote_knowledge(
    profile_dir: str | Path,
    data_id: str,
    *,
    approved_by: str,
    version: str | None = None,
    message: str = "",
    today: str | None = None,
) -> PromoteResult:
    """Approve a DAT entry: set approved fields, bump version, append history."""
    base = Path(profile_dir)
    if not base.exists():
        raise FileNotFoundError(str(base))

    target: Path | None = None
    for file in sorted(base.glob("*.md")):
        data = parse_knowledge_markdown(file.read_text(encoding="utf-8"))
        if _as_str(data, "id") == data_id:
            target = file
            break
    if target is None:
        raise ValueError(f"no knowledge file with id {data_id}")

    data = parse_knowledge_markdown(target.read_text(encoding="utf-8"))
    current = _as_str(data, "version") or "0"
    new_version = version or _bump_version(current)
    approved_at = today or datetime.now(UTC).date().isoformat()

    rewrite_knowledge_file(target, {
        "approved": "true",
        "status": "approved",
        "version": _quote_scalar(new_version),
        "approved_by": _quote_scalar(approved_by),
        "approved_at": approved_at,
    })
    append_history(base, {
        "id": data_id,
        "from_version": current,
        "to_version": new_version,
        "approved_by": approved_by,
        "approved_at": approved_at,
        "message": message,
        "at": datetime.now(UTC).isoformat(),
    })
    return PromoteResult(
        id=data_id,
        path=str(target),
        from_version=current,
        to_version=new_version,
        approved_by=approved_by,
        approved_at=approved_at,
    )


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Manage DAT knowledge entries.")
    sub = parser.add_subparsers(dest="command", required=True)
    promote = sub.add_parser("promote", help="Approve a DAT entry and bump its version.")
    promote.add_argument("profile", help="Profile name (profiles/<name>/knowledge).")
    promote.add_argument("id", help="DAT id to promote.")
    promote.add_argument("--by", required=True, dest="approved_by", help="Who approved (role/person).")
    promote.add_argument("--version", help="Explicit version; defaults to a numeric bump.")
    promote.add_argument("--message", default="", help="Optional change note for history.")
    args = parser.parse_args(argv)

    if args.command == "promote":
        result = promote_knowledge(
            Path("profiles") / args.profile / "knowledge",
            args.id,
            approved_by=args.approved_by,
            version=args.version,
            message=args.message,
        )
        print(
            f"promoted {result.id}: {result.from_version} -> {result.to_version} "
            f"by {result.approved_by} on {result.approved_at}"
        )
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
