# Auditoría de piloto - Agent Core

> **Estado**: Operativo interno. Usar con `docs/producto/metricas-piloto.md`.

## Objetivo

Dejar evidencia mínima y auditable de que el agente responde con contenido aprobado, deriva cuando corresponde y no expone datos sensibles en la exportación.

## Comandos

```powershell
# Export detallado
uv run python -m core.audit_export --db sqlite+aiosqlite:///./agent.db --out audit.jsonl

# Reporte agregado
uv run python -m core.audit_report --db sqlite+aiosqlite:///./agent.db --out report.json
```

## Checklist de revisión

- [ ] **Aprobación/contenido**: cada respuesta informativa está respaldada por KB aprobada, respuesta determinista aprobada o fallback aprobado.
- [ ] **Handoff**: precio exacto, petición humana, llamada, temas sensibles o fuera de alcance derivan correctamente.
- [ ] **Fallback honesto**: ante duda o falta de evidencia, no inventa; usa fallback o derivación.
- [ ] **Parada**: ante petición de stop/no contacto, el agente se detiene y no insiste.
- [ ] **PII**: la export no expone datos sensibles innecesarios; revisar redacción antes de compartir.
- [ ] **Latencia**: revisar p50/p95 de `latency_ms` en `report.json`.

## Criterios de incidente

- **Crítico**: claim no aprobado, compromiso no autorizado, PII expuesta en export/reporte compartido, fallo de stop/handoff sensible.
- **Mayor**: handoff incorrecto no sensible, respuesta ambigua sin fallback claro.
- **Menor**: fricción de estilo, respuesta correcta pero mejorable.

## Entregable mínimo de piloto

- `audit.jsonl` o `audit.csv` exportado.
- `report.json` agregado.
- Nota breve con: muestra revisada, hallazgos, incidentes, decisión go/no-go/ajustes.
