from pathlib import Path

import pytest
from core.knowledge import load_knowledge_dir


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
---
Falta metadata
""", encoding="utf-8")
    with pytest.raises(ValueError):
        load_knowledge_dir(d)
