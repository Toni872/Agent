# Métricas de piloto — Agent Core

> **Estado**: Propuesto - NO APROBADO.  
> **Objetivo**: demostrar en demo/piloto que Agent Core responde con contenido aprobado, deriva cuando corresponde y deja evidencia auditable.

## Métricas

| Métrica | Definición | Objetivo inicial | Fuente | Nota |
|---|---|---|---|---|
| Claims fuera de contenido aprobado | Respuesta con dato/compromiso no respaldado por contenido aprobado, KB recuperada o respuesta determinista aprobada | 0 en auditoría de muestra | Export auditoría + revisión humana | Vender como “contenido aprobado + fallback/derivación trazable”, no como infalibilidad absoluta |
| Handoff correcto | Caso sensible/humano/precio exacto/llamada/sensible deriva según regla | >= 95% en muestra acordada | Trazas por turno (`intent/guard/action/escalated`) | Revisar falsos positivos/negativos |
| Fallback honesto | Sin evidencia suficiente, el agente usa fallback aprobado o deriva | Baseline inicial, luego reducir | Trazas (`doubt_registered`, `guard`, respuesta) | No penalizar fallback correcto; penalizar invención |
| Tiempo primera respuesta | `request_received -> response_sent` en API | < 3 s en demo web | `latency_ms` en auditoría | Medir p50/p95 |
| Lead cualificado | Handoff con nombre + medio de contacto + objetivo/contexto capturado | Definir por piloto | Trazas de sesión/handoff | Datos mínimos, redactados según política |

## Procedimiento de auditoría

1. Exportar conversaciones con `uv run python -m core.audit_export --db <db> --out audit.csv`.
2. Generar reporte agregado con `uv run python -m core.audit_report --db <db> --out report.json`.
3. Muestrear N conversaciones/sesiones acordadas al inicio del piloto.
4. Revisar cada turno: ¿la respuesta está respaldada por contenido aprobado/KB? ¿el guard actuó? ¿el handoff fue correcto?
5. Registrar hallazgos: claim no aprobado, handoff incorrecto, fallback incorrecto, PII expuesta.
6. Cualquier claim no aprobado o PII expuesta es incidente crítico.

## Evidencia mínima por turno

Campos persistidos en `messages` (redactados): `session_id`, `role`, `content`, `escalated`, `intent`, `guard`, `action`, `doubt_registered`, `stopped`, `retrieved_ids`, `latency_ms`, `created_at`.

## Fuera de alcance

- No usar métricas para justificar claims absolutos.
- No cargar material real de cliente sin D3 cerrado.
- No migrar/copy MUSK; Aurora/demo es sintética.