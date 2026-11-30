# Proceso cuando el cliente acepta — runbook

> Qué hacer, en orden, desde el "sí" del prospecto hasta la decisión del día 30. Para no ir a ciegas.
> Regla de oro: **no se carga material real ni se reutiliza know-how hasta cerrar D3 (legal/IP).**

## Paso 0 — El prospecto dijo que quiere el piloto

- Puedes mostrar la **demo sintética** (Aurora) todo lo que quieras.
- **No** cargues aún ningún contenido del cliente, ni su KB, ni ejemplos reales.
- Objetivo de este momento: pasar de "interés" a **intake + llamada de diagnóstico**.

## Paso 1 — Intake (1 llamada + checklist)

Rellena `docs/intake/plantilla-intake-cliente.md`. Lo mínimo imprescindible:

- **Sponsor/decisor** identificado (nombre, rol, email).
- **Canal único** donde vive la conversación (web / WhatsApp / CRM).
- **Top 30–50 preguntas reales** + respuestas que el cliente aprueba.
- **Temas prohibidos/sensibles** (precio, condiciones, legales, garantías…).
- **Handoff humano**: destinatario, canal y horario.
- **Métrica primaria + baseline** (qué se mide y desde dónde parte).
- **Go/no-go**: sin sponsor, sin KB, sin disposición a piloto pagado o sin canal único → **no-go**.

## Paso 2 — Legal/IP (D3) — BLOQUEANTE

Antes de tocar material real, junta la evidencia de `docs/legal/d3-checklist-accionable.md`:

- D3.1 Contrato/SOW (titularidad de código, entregables, know-how).
- D3.2 NDA firmado.
- D3.3 Confirmación escrita de derecho de uso del contenido.
- D3.4 Acuerdo de tratamiento de datos (retención, borrado, subencargados).
- D3.5 Lista "no reutilizar" (marcas/datos/prompts/ejemplos de otros clientes).
- D3.6 Aprobación explícita para cargar la KB real.

**Sin D3.1–D3.6 completo con evidencia, no se carga KB real ni se inicia el build.**

## Paso 3 — Propuesta + pago

- Rellena la plantilla de propuesta (`plan-operativo-pilotos.md`, sección "Plantilla de propuesta").
- Alcance fijo: 1 perfil, 1 canal, hasta 50 pasajes KB, hasta 3 iteraciones, guards + prohibidos del cliente, handoff, eval + pilot gate, reporte semanal.
- Métrica primaria acordada y **no modificable** después del día 1.
- Confirmar pago/PO antes de empezar el build. Precio setup/piloto: **hipótesis** USD 700–1.500 (no aprobado; confirma primero).

## Paso 4 — Build del perfil

Crea `profiles/<cliente>/` con el contenido aprobado del intake:

- KB en `knowledge/DAT-*.md` (solo texto aprobado; versionado y con `approved_by`/`approved_at`).
- Copy, handoff, temas prohibidos y evals específicos del cliente.
- Guards estándar + prohibidos del cliente.
- Corre `uv run ruff check .`, `uv run mypy core`, `uv run pytest -q` y `uv run python -m core.pilot_gate <cliente>`.
- **Gate**: pilot gate en verde antes de salir.

## Paso 5 — UAT / salida (aceptación escrita)

- 10 casos críticos acordados con el sponsor (saludo, precio, temario, handoff, "no me escribas", etc.).
- El sponsor valida y firma/confirma por escrito la aceptación.
- Despliegue en canal controlado (1 canal).

## Paso 6 — Piloto de 30 días

- Reporte semanal: volumen, resueltas con contenido aprobado, guards disparados, handoffs, dudas nuevas, incidentes.
- Ajustes de KB **acotados** (hasta 3 iteraciones) y solo contenido aprobado.
- **Sin cambios de alcance** sin addendum.

## Paso 7 — Revisión día 30

- Se evalúa la métrica primaria (no se cambia a posteriori).
- Decisión: **convertir** (si cumple + D3 vigente + sponsor confirma) / **extender** / **cerrar** (documentar aprendizaje).

## No-go (detenerse y no seguir)

- No hay sponsor con decisión.
- No hay KB aprobada o el cliente quiere que el agente invente.
- No acepta piloto pagado.
- No cierra D3 antes de material real.
- Pide multicanal o integraciones custom no cotizadas.

## Mapa de documentos (qué rellenar en cada paso)

| Paso | Documento |
|---|---|
| 1 | `docs/intake/plantilla-intake-cliente.md` |
| 2 | `docs/legal/d3-checklist-accionable.md` + `docs/legal/ip-gate-checklist.md` |
| 3 | `docs/ventas/plan-operativo-pilotos.md` (plantilla de propuesta) |
| 4 | `docs/producto/dat-workflow.md` (KB/versionado) + perfil `profiles/<cliente>/` |
| 5–7 | `docs/ventas/piloto-0N-outreach-intake.md` (registro de métricas) |

## Si tienes dudas en algún paso

Detente y pregunta antes de continuar. Es mejor parar en un gate que cargar material real sin D3 o aceptar un alcance que no puedes cumplir.
