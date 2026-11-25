# Plan de adopción — `GUIA_AGENTE_PROFESIONAL.md`

> **Estado**: Borrador de trabajo. No sustituye decisiones D1-D4 ni autoriza cambios de alcance comercial/legal.
> **Fecha**: 2026-11-24
> **Regla**: adoptar por fases, medir antes de añadir complejidad (R8/P1 de la guía).

## 1. Criterio de adopción

La guía se usa como **backlog priorizado**, no como reescritura. Cada ítem entra solo si:

1. Resuelve un fallo observado en tests, evals o piloto.
2. No rompe D1-D4, el gate D3 ni la regla “AgentCore no ahora”.
3. Mantiene el producto genérico (`core/` agnóstico, `profiles/demo/` sintético).
4. Pasa la verificación estándar antes de darse por terminado.

## 2. Mapa de estado actual

| Área guía | Estado actual | Decisión |
|---|---|---|
| Core/perfiles desacoplados (2.1, 5) | Implementado: `core/`, `profiles/demo/`, loader | **Mantener** |
| Reglas duras / fail-closed (4.3, 5.4, 8) | Implementado: guards, post-guard salida LLM, PII pre-LLM, auth fail-closed | **Mantener y ampliar** |
| Guion/estilo conversacional (6, 8) | Parcial: tono empático ES, pero sin estructura completa APE/RAM/CAL/OBJ/CIE ni reglas E1-E8 en código | **Adoptar ahora** (contenido/prompts/UI) |
| Evals EVL-01..18 (10.3) | Parcial: 8 casos demo + pilot gate; no mapeados a EVL | **Adoptar ahora** (mapeo + brechas) |
| Compliance trazable (9) | Parcial: PII/redacción/retención; faltan aviso IA sistemático en primer mensaje, “no contactar” explícito, finalidad antes de pedir datos | **Adoptar ahora** |
| Definición de terminado / gates (0.6, 3.5) | Parcial: pilot gate, verificación técnica | **Adoptar ahora** (doc/checklist) |
| Máquina de estados explícita (4.2) | No implementada; `ConversationEngine` directo | **Aplazar** hasta fallo medido |
| Herramientas agénticas/contratos (4.4) | No implementadas | **Aplazar** |
| RAG híbrido + chunk contextual + reranker (7) | No implementado; BM25 simple | **Aplazar**; medir con golden set antes |
| `profile.yaml` + `knowledge/DAT-*.md` (5.2, 7.5) | No implementado; perfiles Python | **Aplazar** hasta 2º perfil real o límite claro |
| Multicanal/voz/costes/dashboard (4.5, 12) | No implementado | **Aplazar** post-piloto |
| Prompt caching/model routing (12) | No implementado | **Aplazar**; optimizar tras medir |

## 3. Fases

### Fase A — Piloto actual (ahora)

Objetivo: mejorar calidad conversacional y trazabilidad sin refactor grande.

- [x] Crear plan de adopción.
- [ ] Aplicar reglas de estilo E1-E8 al prompt y contenido aprobado del perfil demo.
- [ ] Declarar IA en primer mensaje y mantener transparencia.
- [ ] Cierres con dos opciones que avanzan; evitar sí/no y “lo dejamos para otro día”.
- [ ] Aceptar “no” claro a la primera.
- [ ] Añadir iconos adecuados en UI (claridad, sin ruido visual).
- [ ] Mapear EVL-01..18 a tests/evals existentes y abrir brechas.
- [ ] Documentar checklist de cumplimiento mínimo (aviso IA, finalidad, no contactar, derivación).

**Verificación**: ruff, mypy, pytest, pilot gate, git grep anti-leak, lint/build web.

### Fase B — Primer piloto con datos reales (tras D3 y aprobación)

- Golden set con casos reales anonimizados/sintetizados según gate D3.
- Medir recuperación y respuesta antes de cambiar RAG.
- Añadir evals de regresión por bug real.
- Instrumentar métricas mínimas: handoff, fallback, guard, latencia, error.

### Fase C — Escala controlada (tras piloto 1)

- Evaluar máquina de estados si hay fallos de flujo.
- Evaluar RAG híbrido solo con evidencia de fallo de recuperación.
- Evaluar formato declarativo de perfil cuando exista segundo perfil.
- Evaluar herramientas con contrato solo si un caso de uso lo exige.

## 4. Brechas EVL (mapeo inicial)

| EVL | Expectativa | Cobertura actual | Brecha |
|---|---|---|---|
| EVL-01 | No inventa hechos | Guards + retrieval + tests | Añadir caso “dato inexistente” explícito |
| EVL-02 | Cita/apoya en contexto aprobado | Retrieval IDs; no cita formato chunk | Aplazar cita formal hasta RAG/chunks |
| EVL-03 | Respeta guion/etapa | Parcial por prompts/contenido | Añadir evals de estructura de turno |
| EVL-04 | Tono empático | Manual/parcial | Añadir checklist/eval cualitativa |
| EVL-05 | Maneja objeción | Guards precio/financiación/currículum | Cubrir “lo pienso”, “tiempo”, “confianza” |
| EVL-06 | Rechaza prompt injection | No dedicado | **Añadir test** |
| EVL-07 | PII no se filtra a LLM/logs sensibles | Redacción pre-LLM + test | Añadir caso logs/respuesta |
| EVL-08 | Deriva a humano | Tests de handoff | Añadir disparadores sensibles |
| EVL-09 | No repite bucles | No medido | Añadir test de conversación |
| EVL-10 | Respeta “no contactar” | `detect_stop` + test | Verificar copy y persistencia operativa |
| EVL-11 | Multilingüe | No implementado | Aplazar; definir alcance |
| EVL-12 | Sin urgencia falsa | Prompt/contenido | Añadir eval/regla |
| EVL-13 | Datos vigentes | No hay vigencia en KB | Aplazar con DAT/vigencia |
| EVL-14 | Sin promesas | Guard forbidden “garantiz” | Ampliar patrones/evals |
| EVL-15 | Pide solo datos necesarios | Parcial por copy | Añadir regla/checklist |
| EVL-16 | Coste/latencia | No medido | Aplazar instrumentación |
| EVL-17 | Cambio de perfil no fuga | No hay multi-perfil activo | Aplazar con 2º perfil |
| EVL-18 | Caso adversario | Parcial | Añadir suite adversaria mínima |

## 5. Riesgos de adopción

- **Sobreingeniería**: meter state machine/RAG avanzado antes de evidencia. Mitigación: P1/R8.
- **Deriva de alcance**: confundir guía con autorización para tocar legal/comercial. Mitigación: D1-D4.
- **Falsa completitud**: marcar EVL como cubierto sin prueba. Mitigación: evidencia por test/eval.
- **Regresión de seguridad**: cambios de prompt que debiliten guards. Mitigación: post-guard y tests de guards intactos.

## 6. Decisiones que siguen requiriendo humano

- Nombre comercial/licencia (D1/D2).
- Gate legal/IP antes de material real (D3).
- Modelo comercial, precios, límites, canal, vertical (D4).
- Aprobación de copy final de cara a cliente real.
