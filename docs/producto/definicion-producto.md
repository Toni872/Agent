# Definición de producto — Agent Core

> **Estado**: Borrador — **NO APROBADO**.
> **Dependencias**: D1–D4 en `docs/decisiones-pendientes.md` (Propuesto — NO APROBADO).
> **Regla**: no reutilizar know-how, contenido, prompts, reglas o datos de clientes anteriores hasta cerrar D3 (gate legal/IP).

## 1) Problema y señales de dolor

**Problema central**: equipos que reciben consultas repetitivas, con preguntas sensibles (precio, condiciones, legales, garantías) donde responder mal genera riesgo, y con necesidad de derivar a una persona en el momento adecuado.

**Señales de dolor** (sin cerrar nicho):
- Alto volumen de preguntas repetidas por los mismos canales.
- Respuestas inconsistentes entre personas o turnos.
- Riesgo de prometer precios, condiciones, plazos o garantías no aprobadas.
- Tiempo de primera respuesta alto o fuera de horario.
- Leads o consultas que se pierden por falta de seguimiento/handoff.
- Conocimiento disperso en documentos, chats o personas clave.

## 2) Cliente objetivo inicial

**Perfil inicial (hipótesis, no aprobada)**: negocio o equipo pequeño/mediano que atiende consultas por un canal digital, con contenido que puede aprobarse y un responsable capaz de decidir.

- **Decisor**: dueño, responsable comercial/operaciones o responsable de atención al cliente.
- **Usuario interno**: persona/equipo que hoy responde consultas.
- **Usuario final**: persona que escribe con una duda o intención de compra.
- **Dónde vive el dolor**: web, WhatsApp, CRM o bandeja de consultas. Para el piloto: **un solo canal**.

## 3) Propuesta de valor

**En una frase**: Agent Core es un asistente conversacional por perfil que responde solo con contenido aprobado, bloquea temas sensibles, protege datos personales y deriva a una persona cuando corresponde.

**Mensaje de 60 segundos**:
> Muchas empresas pierden tiempo respondiendo las mismas consultas, y cuando la pregunta es sensible, responder mal puede salir caro. Agent Core es un asistente entrenado con contenido aprobado por ti: responde con claridad y cercanía, no inventa, frena temas como precios o condiciones cuando no debe responderlos, redacta datos personales y pasa la conversación a una persona cuando hace falta. Lo proponemos como un piloto pagado de 30 días, con alcance fijo y una métrica acordada, para comprobar si realmente te ahorra tiempo y mejora la atención.

## 4) Qué es / qué no es

| Es | No es |
|---|---|
| Un motor conversacional controlado por perfil y contenido aprobado. | Un chatbot genérico que improvisa respuestas. |
| Un sistema con guardrails, redacción de PII, handoff y evaluación. | Un sustituto total del equipo humano. |
| Un piloto acotado, medible y convertible a mensual. | Una implementación multicanal/compleja desde el día 1. |
| Un producto con despliegue por perfil/cliente. | Una solución multitenant en esta fase. |

## 5) Alcance del piloto

Basado en `docs/ventas/kit-piloto.md` y `docs/ventas/plan-operativo-pilotos.md`:

- **Duración**: 30 días.
- **Alcance**: 1 perfil, 1 canal, KB aprobada, guards estándar + prohibidos del cliente, handoff humano, eval + pilot gate en verde, reporte semanal.
- **Capacidad**: hasta 50 pasajes KB, hasta 3 iteraciones, 1 canal soportado (WhatsApp Cloud API).
- **Exclusiones**: multicanal, integraciones custom no cotizadas, promesas de revenue, respuestas fuera de contenido aprobado.
- **Condición previa**: gate D3 cerrado y KB aprobada antes de cargar material real.

## 6) Guion de demo (5 minutos)

Demo actual: frontend `web/` + backend FastAPI con perfil sintético “Academia Aurora”.

1. **Contexto (30s)**: “Esto es Agent Core: responde solo con contenido aprobado, con tono cercano y controlado.”
2. **Consulta normal (60s)**: preguntar por un curso/formación. Mostrar respuesta clara y útil.
3. **Pregunta sensible (60s)**: preguntar por precio/financiación/temario. Mostrar guardrail: no inventa, redirige a llamada/humano.
4. **Handoff humano (60s)**: pedir hablar con una persona. Mostrar derivación clara.
5. **Control y confianza (60s)**: explicar PII redactada, reglas, eval/pilot gate, y que el contenido lo aprueba el cliente.
6. **Cierre (30s)**: proponer piloto de 30 días con métrica acordada. Si encaja, pasar a intake + D3.

## 7) Límites, riesgos y condiciones

- **Contenido aprobado**: el agente no debe responder fuera de la KB/reglas aprobadas.
- **Legal/IP (D3)**: gate bloqueante antes de material real o reutilización de know-how de clientes anteriores.
- **Privacidad**: no pedir datos innecesarios; PII redactada; retención/borrado definidos.
- **Sin promesas**: no prometer revenue, cobertura total ni comportamiento fuera de alcance.
- **Riesgo operativo**: KB incompleta o sin responsable de aprobación; mitigación: intake con sponsor y checklist D3.
- **Riesgo técnico**: despliegue simple actual (SQLite local/Basic Auth) adecuado para piloto controlado; no migrar a AgentCore ahora.

## 8) Hipótesis de packaging/precio (no aprobadas)

Detalle y rationale en `docs/ventas/one-pager-oferta.md`.

| Concepto | Valor propuesto | Estado |
|---|---|---|
| Setup/piloto 30 días | USD 700 - 1.500 | No aprobado |
| Acreditación si convierte | 50% del setup | No aprobado |
| Cuota mensual | USD 149 / 399 / 899 según plan | No aprobado |
| Mínimo meses | 3 | No aprobado |
| Límite de uso incluido | 500 / 2.000 conversaciones según plan | No aprobado |
| Exceso | Coste de canal + LLM + 20-30% de margen | No aprobado |
| Success fee | Opcional tras 60-90 días | No aprobado |

## 9) Próximos pasos

1. Confirmar/revisar esta definición de producto.
2. Usarla como base para demo y outreach, junto con `docs/ventas/one-pager-oferta.md`.
3. Rellenar P01 con contactos reales (sin inventar).
4. Antes de KB real de cualquier cliente: cerrar D3.