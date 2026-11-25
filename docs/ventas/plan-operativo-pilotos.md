# Plan operativo — 3 pilotos pagos (Agent Core)

> **Estado**: Propuesto — **NO APROBADO** como compromiso comercial hasta confirmación explícita del responsable.
> **Dependencias**: decisiones D1–D4 en `docs/decisiones-pendientes.md` (todas Propuesto — NO APROBADO).
> **Gate crítico**: D3 (legal/IP) bloquea cualquier carga de material real.

## Objetivo

Ejecutar **3 pilotos pagados** de 30 días, con alcance fijo, para validar el dolor, la operación del producto y la conversión a cuota mensual, sin ampliar alcance técnico.

## Principios operativos

- **Sin contenido real sin gate legal/IP**: no se carga KB real ni se reutiliza know-how de clientes anteriores hasta completar D3 con evidencia.
- **Alcance fijo**: 1 cliente = 1 perfil = 1 canal = 1 piloto. Sin multicanal ni integraciones custom no cotizadas.
- **Fail-closed**: el agente responde solo con contenido aprobado; temas sensibles/precio/financiación/temario se gestionan por guard/handoff.
- **Capacidad realista**: máximo 3 pilotos activos. Recomendado en oleadas para no comprometer calidad.
- **Medición antes que opinión**: baseline antes del día 1; métrica primaria acordada y no modificada durante el piloto.

## Secuenciación recomendada

| Piloto | Prospección / intake | Inicio piloto | Revisión día 30 | Estado |
|---|---|---|---|---|
| Piloto 1 | [PLACEHOLDER_FECHA] | [PLACEHOLDER_FECHA] | [PLACEHOLDER_FECHA] | No iniciado |
| Piloto 2 | [PLACEHOLDER_FECHA] | [PLACEHOLDER_FECHA] | [PLACEHOLDER_FECHA] | No iniciado |
| Piloto 3 | [PLACEHOLDER_FECHA] | [PLACEHOLDER_FECHA] | [PLACEHOLDER_FECHA] | No iniciado |

Regla: no iniciar Piloto N+1 hasta que Piloto N tenga gate D3 cerrado, KB aprobada y pilot gate en verde.

## Fases por piloto

| Fase | Duración objetivo | Responsable | Salida | Gate |
|---|---:|---|---|---|
| 0. Prospección | 2–3 días | Responsable comercial | Lead cualificado, llamada 15 min agendada | Dolor claro + interés en piloto pagado |
| 1. Intake | 1 llamada + 2 días | Responsable comercial + sponsor | Checklist completo, go/no-go | Sponsor con decisión y canal único |
| 2. Legal/IP + propuesta | 2–5 días | Responsable comercial/legal | D3 cerrado, propuesta aceptada, pago/PO confirmado | **Bloqueante**: sin D3 no hay KB real |
| 3. Build de perfil | 3–5 días | Responsable técnico | KB cargada, guards, handoff, eval + pilot gate en verde | Pilot gate en verde |
| 4. UAT / salida | 2 días | Técnico + sponsor | 10 casos críticos aceptados, canal en producción controlada | Aceptación escrita |
| 5. Piloto 30 días | 30 días | Técnico + sponsor | Reportes semanales, ajustes acotados de KB | Sin cambios de alcance |
| 6. Revisión día 30 | 1 reunión | Comercial + sponsor | Decisión: convertir / extender / cerrar | Métrica primaria evaluada |

## Checklist de intake (por piloto)

- [ ] Sponsor con capacidad de decisión identificado.
- [ ] Canal único donde vive la conversación: `[PLACEHOLDER_CANAL]`.
- [ ] Top 30–50 preguntas reales + respuestas aprobadas.
- [ ] Lista de temas prohibidos/sensibles (precio, condiciones, legales, garantías, etc.).
- [ ] Mensaje y destinatario de handoff humano; SLA humano definido.
- [ ] Política de retención/borrado y datos que no se deben pedir.
- [ ] Métrica primaria, métrica secundaria, baseline y fecha día 30.
- [ ] Acceso técnico/canal de despliegue confirmado.
- [ ] Gate D3 iniciado; no se carga material real antes del cierre.

**No-go**: el cliente quiere que el agente invente respuestas, no hay KB aprobada, no hay sponsor, no acepta piloto pagado o no cierra D3.

## Gate legal/IP (D3) — bloqueante

Antes de cargar KB real o contenido aprobado del cliente:

- [ ] Contrato/SOW revisado (titularidad código/entregables/know-how).
- [ ] NDA/confidencialidad vigente.
- [ ] Confirmación escrita de derecho de uso sobre KB/contenido.
- [ ] Acuerdo de tratamiento de datos (roles, retención, borrado, subencargados).
- [ ] Lista “no reutilizar” de clientes anteriores revisada.
- [ ] Aprobación explícita para cargar KB real.

Evidencia: `[PLACEHOLDER_ENLACE_EVIDENCIA_D3]`.

## Plantilla de propuesta (valores hipótesis, no aprobados)

- **Cliente**: `[PLACEHOLDER_CLIENTE]`
- **Alcance**: 1 perfil, 1 canal (`[PLACEHOLDER_CANAL]`), hasta 50 pasajes KB, hasta 3 iteraciones de KB, guards estándar + prohibidos del cliente, handoff humano, reporte semanal.
- **No incluye**: multicanal, integraciones custom no cotizadas, promesas de revenue, respuestas fuera de contenido aprobado.
- **Métrica primaria**: `[PLACEHOLDER_METRICA_PRIMARIA]` — baseline `[PLACEHOLDER_BASELINE]` → objetivo `[PLACEHOLDER_OBJETIVO]`.
- **Métrica secundaria**: `[PLACEHOLDER_METRICA_SECUNDARIA]`.
- **Precio setup/piloto**: USD 700 - 1.500.
- **Acreditación si convierte**: 50% del setup.
- **Conversión if/then**: si al día 30 se cumple `[PLACEHOLDER_CONDICION_CONVERSION]`, convierte a USD 149 / 399 / 899+/mes, mínimo 3 meses, con 500 / 2.000 conversaciones incluidas según plan; exceso a coste de canal + LLM + 20-30% de margen.
- **Legal/IP**: la implementación no inicia sin gate D3 cerrado y KB aprobada.

## Métricas día 30 (elegir 1 primaria + 1 secundaria)

| Métrica | Baseline | Objetivo | Medición |
|---|---|---|---|
| % resueltas con contenido aprobado | `[PLACEHOLDER]` | `[PLACEHOLDER]` | Etiquetado semanal de conversaciones |
| % derivaciones correctas | `[PLACEHOLDER]` | `[PLACEHOLDER]` | Auditoría de casos sensibles/handoff |
| Tiempo a primera respuesta | `[PLACEHOLDER]` | `[PLACEHOLDER]` | Timestamps del canal |
| % bloqueos correctos por guard en casos críticos | `[PLACEHOLDER]` | `[PLACEHOLDER]` | Eval + revisión semanal |

Regla: la métrica primaria se acuerda en intake y no se modifica después del día 1.

## Cadencia semanal

- **Reporte**: volumen, resueltas con contenido aprobado, dudas nuevas, guards disparados, handoffs, fallos/incidentes.
- **Decisión**: aprobar/rechazar nuevas entradas de KB (solo contenido aprobado).
- **Control de alcance**: cualquier cambio fuera de alcance requiere addendum y valoración.

## Criterios de conversión a mensual

**Convierte si**:
- Métrica primaria cumplida al día 30.
- Gate D3 vigente y sin incidencias legales abiertas.
- Sponsor confirma continuidad operativa.

**No convierte si**:
- No hay baseline fiable, no se cargó KB aprobada, o el fallo es por causas fuera de alcance acordado. Documentar aprendizaje y cerrar sin extender alcance.

## Plan mensual (post-conversión, valores hipótesis)

- 1 perfil, 1 canal.
- Mantenimiento de KB acotado: hasta 3 iteraciones/mes.
- Monitoreo de guards/handoffs y reporte: semanal.
- Soporte: canal único acordado con el sponsor; sin SLA propio hasta Scale.
- Exceso: coste de canal + LLM + 20-30% de margen.
- Mínimo: 3 meses.

## Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Cargar material real sin D3 | Legal/IP alto | Gate D3 bloqueante; no iniciar build sin evidencia |
| Alcance creeping | Margen/tiempo | Alcance fijo, addendum para cambios |
| Sin baseline | No se puede medir conversión | Baseline obligatorio en intake |
| KB incompleta/aprobación lenta | Piloto no arranca | Responsable de aprobaciones identificado en intake |
| 3 pilotos simultáneos saturan operación | Calidad baja | Oleadas y límite de 3 activos |
