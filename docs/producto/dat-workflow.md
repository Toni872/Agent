# Flujo DAT: versionado, aprobación e historial

> Estado: 2026-11-30. Datos demo/sintéticos; no implica cierre de D3 ni uso de material real de cliente.

## Campos de trazabilidad

Cada `profiles/<name>/knowledge/DAT-*.md` aprobado lleva metadata de versión y aprobación en el frontmatter:

```yaml
version: 1
approved_by: cliente
approved_at: 2026-11-29   # ISO date, obligatoria si está presente
```

Reglas de auditoría (`core/knowledge.py`):

- `approved_at` con formato no ISO → **error** (bloquea ingesta).
- Falta `version`, `approved_by` o `approved_at` en un pasaje aprobado → **warning**.
- `status` distinto de `approved` (draft/pending/review) no se ingesta.

## Historial

El historial es un log JSONL append-only en `profiles/<name>/knowledge/history.jsonl`.
Cada línea registra un cambio de aprobación:

```json
{"id": "DAT-05", "from_version": "0", "to_version": "1", "approved_by": "cliente",
 "approved_at": "2026-11-29", "message": "initial synthetic approval", "at": "..."}
```

No se ingesta como pasaje porque la carga solo lee `*.md`.

## Aprobar / promocionar una entrada

```bash
uv run python -m core.knowledge promote <profile> <id> --by <rol|persona> [--version N] [--message "..."]

# ejemplo
uv run python -m core.knowledge promote demo DAT-09 --by cliente --message "fecha confirmada"
```

Efecto: marca `approved: true` y `status: approved`, fija `version` (bump numérico si no se pasa `--version`),
`approved_by` y `approved_at` (hoy), y añade una línea al historial.

## Verificación en CI

`core/pilot_gate.py` genera `reports/dat-audit-report.json` con `records` (id, version, approved_by,
approved_at, status) y con `issues` (errores y warnings). El gate falla ante cualquier error de auditoría.

## Pendiente

- Aprobación con firma/identidad verificable del cliente (no solo texto `approved_by`).
- Cambios en `history.jsonl` de forma atómica y con bloqueo ante ediciones concurrentes.
- UI/reporte operativo de revisiones pendientes (`review_by` próximo).
