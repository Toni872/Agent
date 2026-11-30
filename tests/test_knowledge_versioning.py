
import pytest
from core.knowledge import (
    append_history,
    audit_knowledge_dir,
    load_history,
    promote_knowledge,
)


def _write(path, body: str) -> None:
    path.write_text(body, encoding="utf-8")


def _draft(id_: str, *, extra: str = "") -> str:
    return (
        "---\n"
        f"id: {id_}\n"
        "tipo: dato_cliente\n"
        "etapa: qualify\n"
        "fuente: cliente_aprobado\n"
        "vigencia: 2026-11-29\n"
        f"{extra}"
        "approved: false\n"
        "status: draft\n"
        "---\n"
        "Contenido borrador.\n"
    )


def test_promote_draft_sets_approval_and_bumps_version(tmp_path) -> None:
    _write(tmp_path / "DAT-01.md", _draft("DAT-01"))
    result = promote_knowledge(
        tmp_path, "DAT-01", approved_by="cliente", message="aprobado", today="2026-11-30"
    )
    assert result.from_version == "0"
    assert result.to_version == "1"
    assert result.approved_by == "cliente"
    assert result.approved_at == "2026-11-30"

    audit = audit_knowledge_dir(tmp_path)
    assert audit.ok
    assert audit.approved_ids == ("DAT-01",)
    record = audit.records[0]
    assert record.version == "1"
    assert record.approved_by == "cliente"
    assert record.approved_at == "2026-11-30"

    history = load_history(tmp_path)
    assert len(history) == 1
    assert history[0]["id"] == "DAT-01"
    assert history[0]["to_version"] == "1"
    assert history[0]["message"] == "aprobado"


def test_promote_bumps_existing_version(tmp_path) -> None:
    _write(
        tmp_path / "DAT-02.md",
        _draft("DAT-02", extra="version: 2\napproved: true\nstatus: approved\n"),
    )
    result = promote_knowledge(tmp_path, "DAT-02", approved_by="cliente")
    assert result.from_version == "2"
    assert result.to_version == "3"


def test_audit_reports_records_and_missing_traceability_warns(tmp_path) -> None:
    _write(
        tmp_path / "DAT-03.md",
        (
            "---\n"
            "id: DAT-03\n"
            "tipo: dato_cliente\n"
            "etapa: qualify\n"
            "fuente: cliente_aprobado\n"
            "vigencia: 2026-11-29\n"
            "approved: true\n"
            "status: approved\n"
            "version: 1\n"
            "approved_by: cliente\n"
            "approved_at: 2026-11-29\n"
            "---\n"
            "Aprobado con trazabilidad.\n"
        ),
    )
    _write(
        tmp_path / "DAT-04.md",
        (
            "---\n"
            "id: DAT-04\n"
            "tipo: dato_cliente\n"
            "etapa: qualify\n"
            "fuente: cliente_aprobado\n"
            "vigencia: 2026-11-29\n"
            "approved: true\n"
            "status: approved\n"
            "---\n"
            "Aprobado sin trazabilidad.\n"
        ),
    )
    audit = audit_knowledge_dir(tmp_path)
    assert audit.ok
    assert {r.id for r in audit.records} == {"DAT-03", "DAT-04"}
    missing = [
        i for i in audit.issues
        if i.severity == "warn" and i.reason.startswith("missing traceability field")
    ]
    assert len(missing) == 3  # version, approved_by, approved_at for DAT-04


def test_audit_invalid_approved_at_is_error(tmp_path) -> None:
    _write(
        tmp_path / "DAT-05.md",
        (
            "---\n"
            "id: DAT-05\n"
            "tipo: dato_cliente\n"
            "etapa: qualify\n"
            "fuente: cliente_aprobado\n"
            "vigencia: 2026-11-29\n"
            "approved: true\n"
            "status: approved\n"
            "version: 1\n"
            "approved_by: cliente\n"
            "approved_at: not-a-date\n"
            "---\n"
            "Fecha invalida.\n"
        ),
    )
    audit = audit_knowledge_dir(tmp_path)
    assert not audit.ok
    assert any("invalid date approved_at" in i.reason for i in audit.issues)


def test_history_roundtrip(tmp_path) -> None:
    assert load_history(tmp_path) == []
    append_history(tmp_path, {"id": "DAT-01", "to_version": "2"})
    append_history(tmp_path, {"id": "DAT-02", "to_version": "1"})
    history = load_history(tmp_path)
    assert [h["id"] for h in history] == ["DAT-01", "DAT-02"]
    assert history[0]["to_version"] == "2"


def test_promote_unknown_id_raises(tmp_path) -> None:
    with pytest.raises(ValueError):
        promote_knowledge(tmp_path, "NOPE", approved_by="cliente")
