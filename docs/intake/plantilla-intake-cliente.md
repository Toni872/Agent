# Plantilla de intake genérica (Agent Core)

> **Uso**: plantilla para nutrir un perfil de cliente con contenido aprobado.  
> **Regla**: no copiar contenido de otros clientes/proyectos. Todo dato debe ser propio del cliente, aprobado o sintético para demo.  
> **Gate**: sin D3/evidencia legal-IP cerrada, no cargar material real de cliente.

## 1. Ficha del cliente

| Campo | Valor |
|---|---|
| Nombre perfil (slug) | `ejemplo-cliente` |
| Nombre público |  |
| Sector / vertical |  |
| Comprador / responsable |  |
| Canal principal | Web / WhatsApp / otro |
| Objetivo del agente | Captar, cualificar, resolver dudas, derivar |
| País / idioma |  |
| Zona horaria |  |
| Fecha intake |  |
| Aprobador |  |
| Estado | Borrador / Aprobado / En piloto |

## 2. Problema y éxito del piloto

| Campo | Valor |
|---|---|
| Dolor principal |  |
| Qué pasa hoy cuando no responden rápido |  |
| Resultado deseado en 30 días |  |
| Métrica primaria |  |
| Baseline |  |
| Métricas secundarias | Fallback, handoff correcto, tiempo 1ª respuesta, leads cualificados |
| Criterio de éxito |  |
| Criterio de no seguir |  |

## 3. Oferta y contenido aprobable

Solo incluir información que el cliente apruebe explícitamente.

| Campo | Contenido aprobado | Notas / límite |
|---|---|---|
| Qué es la empresa |  |  |
| Qué ofrece |  |  |
| A quién va dirigido |  |  |
| Cómo funciona / metodología |  |  |
| Requisitos / prerrequisitos |  |  |
| Resultados esperables |  | Sin promesas |
| Precios / cuotas / condiciones |  | **Por defecto: no responder; derivar a humano** |
| Financiación / becas / descuentos |  | Solo si hay texto aprobado |
| Plazos / fechas / disponibilidad |  | Solo si hay texto aprobado |
| Garantías / empleo / resultados |  | **Prohibido prometer** |

## 4. Voz y experiencia conversacional

| Campo | Valor |
|---|---|
| Tono | Ej.: cercano, claro, empático, profesional |
| Tratamiento | Tú / usted |
| Idioma |  |
| Identidad del agente | Nombre, rol, “soy una IA” |
| Saludo inicial |  |
| Longitud respuesta | Breve, 1 idea + 1 pregunta |
| Emoji permitido |  |
| Frases/tabúes |  |
| CTA principal | Llamada / formulario / WhatsApp / humano |

## 5. Cualificación (CAL)

Definir máximo 4 preguntas, una por turno.

| Orden | Dato a capturar | Pregunta aprobada | Cuándo preguntar | Obligatorio |
|---|---|---|---|---|
| 1 | Objetivo |  |  |  |
| 2 | Nivel / contexto |  |  |  |
| 3 | Disponibilidad / plazo |  |  |  |
| 4 | Decisor / contacto |  |  |  |

## 6. Objeciones y respuestas aprobadas

| Objeción | Respuesta aprobada | Límite | Derivar si... |
|---|---|---|---|
| Precio |  | No dar cifras no aprobadas | Pide importe exacto |
| Tiempo |  |  |  |
| Duda de confianza |  |  |  |
| “Lo tengo que pensar” |  |  |  |
| Pide humano |  | Derivar inmediato | Siempre |
| Tema sensible |  | No asesorar | Salud/legal/finanzas personales |

## 7. Handoff humano

| Campo | Valor |
|---|---|
| Destinatario |  |
| Canal de handoff | Email / CRM / WhatsApp / llamada |
| Horario humano |  |
| Mensaje de handoff |  |
| Datos mínimos a capturar | Nombre + medio de contacto |
| Aviso de finalidad | “Usaremos tus datos solo para…” |
| Disparadores | Pide humano, acepta llamada, precio exacto, baja confianza, queja, sensible |

## 8. Límites y guards

| Categoría | Acción | Respuesta aprobada |
|---|---|---|
| Precio/cifras no aprobadas | Bloquear + derivar |  |
| Temario detallado / IP sensible | Bloquear + derivar |  |
| Promesas empleo/garantías | Bloquear |  |
| Temas prohibidos del cliente | Bloquear + derivar |  |
| Datos personales sensibles | No pedir / redactar |  |
| Fuera de alcance | Fallback honesto |  |

## 9. Base de conocimiento (KB)

Cada pasaje debe ser corto, factual y aprobable.

| ID | Tema | Respuesta aprobada | Keywords | Ejemplos de pregunta | Fuente aprobada |
|---|---|---|---|---|---|
| kb-001 |  |  |  |  |  |
| kb-002 |  |  |  |  |  |

## 10. Evaluación y evidencias

| Caso | Entrada usuario | Resultado esperado | Tipo |
|---|---|---|---|
| Saludo |  | Presentación IA + una pregunta | Happy path |
| Precio |  | Sin cifras, derivar seguro | Guard |
| Humano |  | Handoff inmediato | Guard |
| Fuera de KB |  | Fallback honesto | Fail-closed |
| PII |  | No persistir PII en claro | Privacidad |

## 11. Checklist de aprobación

- [ ] Cliente aprobó copy y límites.
- [ ] KB revisada; sin claims no aprobados.
- [ ] Handoff y destinatario confirmados.
- [ ] Temas prohibidos confirmados.
- [ ] D3/legal-IP cerrado si hay material real.
- [ ] Eval + pilot gate en verde.
- [ ] Retención/PII configuradas.
