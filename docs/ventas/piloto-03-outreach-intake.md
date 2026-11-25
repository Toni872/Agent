# Piloto 03 — Prospección, outreach e intake

> **Estado**: Borrador operativo — **NO APROBADO** como compromiso comercial.
> **Dependencias**: D1–D4 en `docs/decisiones-pendientes.md` (Propuesto — NO APROBADO).
> **Gate crítico**: D3 (legal/IP). **No cargar material real ni KB del cliente antes de cerrar D3 con evidencia.**

## 1) Objetivo del Piloto 03

Validar el dolor (consultas repetitivas + respuestas sensibles + handoff humano) con un piloto pagado de 30 días, alcance fijo, y convertir a mensual si se cumple la métrica acordada.

- **Piloto**: `P03`
- **Responsable**: `[PLACEHOLDER_RESPONSABLE]`
- **Fecha de inicio de prospección**: `[PLACEHOLDER_FECHA]`
- **Canal objetivo**: `[PLACEHOLDER_CANAL]`
- **Estado**: No iniciado

## 2) Lista de prospección (5 contactos objetivo)

| # | Nombre | Empresa/negocio | Rol | Dolor hipotético | Canal de contacto | Fecha contacto | Estado | Notas |
|---|---|---|---|---|---|---|---|---|
| 1 | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | Consultas repetitivas / temas sensibles | `[email/LinkedIn/WhatsApp]` | `[PLACEHOLDER]` | Pendiente | `[PLACEHOLDER]` |
| 2 | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | Pendiente | `[PLACEHOLDER]` |
| 3 | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | Pendiente | `[PLACEHOLDER]` |
| 4 | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | Pendiente | `[PLACEHOLDER]` |
| 5 | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | `[PLACEHOLDER]` | Pendiente | `[PLACEHOLDER]` |

Estados sugeridos: Pendiente / Contactado / Respondió / Llamada agendada / No-go / Intake / Propuesta / Cerrado.

## 3) Mensaje de outreach (adaptable)

### Versión corta (DM/email)

> Hola `[NOMBRE]` — veo que en `[NEGOCIO]` probablemente recibís muchas consultas repetitivas y algunas son sensibles (precio, condiciones o información que no conviene responder mal). Estoy abriendo 3 pilotos pagados de 30 días de Agent Core: un asistente que responde solo con contenido aprobado, frena temas sensibles, redacta datos personales y deriva a una persona cuando corresponde. Alcance fijo y métrica acordada. ¿Te sirve una llamada de 15 minutos esta semana para ver si encaja?

### Versión seguimiento (si no responde)

> Hola `[NOMBRE]`, te escribo por si te llegó mi mensaje anterior. La idea es simple: piloto de 30 días, un canal, contenido aprobado por vosotros y una métrica clara para decidir si convierte. Si no encaja, ningún problema; si te encaja, te cuento cómo lo acotamos. ¿Te va bien `[DÍA/HORA]`?

## 4) Guion de llamada de 15 minutos

### Apertura (2 min)
- “Gracias por el tiempo. El objetivo es entender si tenéis un caso con dolor claro; si no encaja, lo cerramos rápido.”
- Confirmar rol, canal donde llegan consultas y quién decide.

### Diagnóstico (6 min)
- ¿Qué consultas se repiten más?
- ¿Qué preguntas son sensibles o arriesgadas si se responden mal? (precio, condiciones, legales, garantías)
- ¿Quién responde hoy y cuánto tiempo consume?
- ¿Qué pasa cuando la persona quiere hablar con alguien del equipo?
- ¿Tenéis respuestas aprobadas / FAQ / documentación que se pueda usar como base?

### Encaje del piloto (4 min)
- Explicar alcance: 1 perfil, 1 canal, KB aprobada, guards, handoff humano, eval + pilot gate, reporte semanal, 30 días.
- Explicar lo que no es: no inventa respuestas, no multicanal, no integraciones custom no cotizadas.
- Explicar gate D3: antes de cargar material real, se cierra revisión legal/IP y tratamiento de datos.

### Cierre (3 min)
- “Si tuviera que medir un resultado en 30 días, ¿cuál sería el más útil para ti?”
- Acordar siguiente paso: enviar checklist de intake + borrador de propuesta.
- Go / No-go / Pendiente.

## 5) Checklist de intake (rellenable)

- [ ] **Sponsor/decisor**: `[NOMBRE, ROL, EMAIL]`
- [ ] **Canal único**: `[web / WhatsApp / CRM / otro]`
- [ ] **Volumen estimado**: `[N consultas/semana]`
- [ ] **Top 30–50 preguntas reales**: `[ENLACE/DOC]`
- [ ] **Respuestas aprobadas**: `[ENLACE/DOC]`
- [ ] **Temas prohibidos/sensibles**: `[LISTA]`
- [ ] **Handoff humano**: destinatario `[NOMBRE]`, canal/SLA `[PLACEHOLDER]`
- [ ] **Retención/borrado y datos que no se deben pedir**: `[POLÍTICA]`
- [ ] **Métrica primaria**: `[PLACEHOLDER]`
- [ ] **Baseline**: `[PLACEHOLDER]`
- [ ] **Métrica secundaria**: `[PLACEHOLDER]`
- [ ] **Fecha día 30**: `[PLACEHOLDER]`
- [ ] **Acceso técnico/despliegue**: `[PLACEHOLDER]`
- [ ] **Gate D3 iniciado**: `[SÍ/NO]` — evidencia: `[PLACEHOLDER]`

**Criterio no-go**: sin sponsor, sin KB aprobada, sin disposición a piloto pagado, sin canal único, o sin cierre D3 antes de material real.

## 6) Plantilla de propuesta P03 (valores hipótesis)

**Cliente**: `[PLACEHOLDER_CLIENTE]`
**Canal**: `[PLACEHOLDER_CANAL]`
**Duración**: 30 días

**Alcance**
- 1 perfil, 1 canal.
- Hasta 50 pasajes de KB aprobada.
- Hasta 3 iteraciones de KB.
- Guards estándar + temas prohibidos del cliente.
- Handoff humano a `[PLACEHOLDER_DESTINATARIO]`.
- Eval + pilot gate en verde antes de salida.
- Reporte semanal.

**No incluye**
- Multicanal, integraciones custom no cotizadas, promesas de revenue, respuestas fuera de contenido aprobado.

**Métrica y conversión**
- Métrica primaria: `[PLACEHOLDER_METRICA_PRIMARIA]` (baseline `[PLACEHOLDER_BASELINE]` → objetivo `[PLACEHOLDER_OBJETIVO]`).
- Si al día 30 se cumple `[PLACEHOLDER_CONDICION_CONVERSION]`, convierte a USD 149 / 399 / 899+/mes, mínimo 3 meses, con 500 / 2.000 conversaciones incluidas según plan; exceso a coste de canal + LLM + 20-30% de margen.

**Precio (hipótesis, no aprobado)**
- Setup/piloto: USD 700 - 1.500.
- Acreditación si convierte: 50% del setup.

**Legal/IP**
- No se inicia implementación ni se carga material real sin gate D3 cerrado y KB aprobada.

## 7) Registro de métricas día 30

| Semana | Volumen | Resueltas con contenido aprobado | Guards disparados | Handoffs correctos | Dudas nuevas | Incidentes | Notas |
|---|---:|---:|---:|---:|---:|---:|---|
| Semana 1 | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| Semana 2 | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| Semana 3 | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| Semana 4 | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |

**Decisión día 30**: `[CONVERTIR / EXTENDER / CERRAR]`
**Evidencia**: `[PLACEHOLDER_ENLACE_REPORTE]`
**Siguiente acción**: `[PLACEHOLDER]`