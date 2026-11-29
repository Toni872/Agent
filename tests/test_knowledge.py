from pathlib import Path

import pytest
from core.knowledge import audit_knowledge_dir, load_knowledge_dir


def test_load_knowledge_dir_parses_frontmatter(tmp_path: Path) -> None:
    d = tmp_path / "knowledge"
    d.mkdir()
    (d / "DAT-01.md").write_text(
        """---
id: DAT-01
tipo: dato_cliente
etapa: qualify
idioma: es-ES
fuente: cliente_aprobado
vigencia: 2026-11-29
review_by: 2027-05-29
contexto: "Contexto"
keywords: [a, b]
terms: [c]
example_queries: ["q"]
approved: true
status: approved
---
Texto aprobado.
""",
        encoding="utf-8",
    )
    passages = load_knowledge_dir(d)
    assert len(passages) == 1
    p = passages[0]
    assert p.id == "DAT-01"
    assert p.tipo == "dato_cliente"
    assert p.expires_at == "2027-05-29"
    assert p.contexto == "Contexto"


def test_load_knowledge_dir_rejects_missing_required(tmp_path: Path) -> None:
    d = tmp_path / "knowledge"
    d.mkdir()
    (d / "bad.md").write_text("""---
id: DAT-X
tipo: dato_cliente
approved: true
status: approved
---
Falta metadata
""", encoding="utf-8")
    with pytest.raises(ValueError):
        load_knowledge_dir(d)


def test_audit_marks_draft_and_expired(tmp_path: Path) -> None:
    d = tmp_path / "knowledge"
    d.mkdir()
    (d / "draft.md").write_text("""---
id: DAT-D
tipo: dato_cliente
etapa: qualify
fuente: cliente_aprobado
vigencia: 2026-01-01
review_by: 2027-01-01
approved: false
status: draft
---
Borrador
""", encoding="utf-8")
    (d / "expired.md").write_text("""---
id: DAT-E
tipo: dato_cliente
etapa: qualify
fuente: cliente_aprobado
vigencia: 2024-01-01
review_by: 2025-01-01
approved: true
status: approved
---
Caducado
""", encoding="utf-8")
    audit = audit_knowledge_dir(d, today="2026-11-29")
    assert len(audit.drafts) == 1
    assert any(i.severity == "warn" and "expired" in i.reason for i in audit.issues)
    assert len(audit.approved) == 1
    assert audit.approved_ids == ("DAT-E",)
