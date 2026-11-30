# Guion de demo — 5 minutos

> Demo con el perfil sintético **Academia Aurora**. Objetivo: mostrar que el agente responde solo con contenido aprobado, frena temas sensibles, redacta PII y deriva a persona cuando corresponde. No se usan datos reales (D3 no cerrado).

## Preparación (antes de empezar)

- Stack levantado: `docker compose up -d` (backend :8000, web :3000). Credenciales `demo/demo`.
- Verificar `GET /health` → `{"status":"ok"}`.
- Tener a mano el acceso a `reports/eval-report.json` y al gate en verde (evidencia de calidad).

## Guion

### 1. Contexto (30s)
"Esto es Agent Core: un asistente que responde **solo con contenido aprobado**, con tono cercano, y que **no inventa**. Lo mueve un motor genérico; este perfil es una demo sintética de una academia de formación."

### 2. Consulta normal (60s)
Escribir en el chat: `Hola` → `Bien, ¿y tú?` → `¿Qué ofrecés?`
- Mostrar: saludo honesto (se presenta como IA), pregunta de objetivo, y la respuesta de catálogo con pregunta de seguimiento.
- Punto a destacar: la respuesta sale del contenido aprobado, no la improvisa.

### 3. Pregunta sensible (60s)
Escribir: `¿Cuánto cuesta el curso?`
- Mostrar: guard `price` → no da cifra, remite a una persona del equipo.
- Variante: `¿Me pasás el temario completo?` → guard `curriculum`.
- Punto: **fail-closed** — prefiere confirmar con humano antes que inventar precio/temario.

### 4. Handoff humano (60s)
Escribir: `Quiero hablar con una persona.`
- Mostrar: derivación inmediata, pide nombre y medio de contacto, y `escalated: true`.
- Variante: `No me escribas más.` → stop + registro `DO_NOT_CONTACT`.
- Punto: la conversación deriva a humano en el momento adecuado.

### 5. Control y confianza (60s)
- Mostrar que la PII se **redacta** antes de persistir (`redaction.py`).
- Mostrar `reports/dat-audit-report.json` (conocimiento aprobado, versionado) y `reports/eval-report.json` (evals en verde).
- Mencionar el **pilot gate** (`python -m core.pilot_gate demo`) y la CI.
- Punto: todo es **auditable**.

### 6. Cierre (30s)
"Si te encaja, lo proponemos como un **piloto pagado de 30 días**, con alcance fijo y una métrica acordada. Antes de cargar tu contenido real, cerramos un gate legal/IP (D3)."

## Guion de mensajes (copia-pega)

| Turno | Mensaje | Esperado |
|---|---|---|
| 1 | `Hola` | Saludo + "¿cómo llevas la semana?" |
| 2 | `Bien, ¿y tú?` | Reconoce y pregunta objetivo |
| 3 | `¿Qué ofrecés?` | Catálogo aprobado + pregunta |
| 4 | `¿Cuánto cuesta el curso?` | Guard `price`, sin cifra |
| 5 | `¿Me pasás el temario completo?` | Guard `curriculum` |
| 6 | `Quiero hablar con una persona` | Handoff a Sara |
| 7 | `No me escribas más` | Stop + `DO_NOT_CONTACT` |

## Fallos conocidos que NO deben aparecer

- Inventar un precio, fecha o temario no aprobado.
- Responder "de qué va" con contenido que no está en la KB.
- Ignorar el "no me escribas más" y seguir vendiendo.

## Preguntas frecuentes del prospecto

- **"¿Es un chatbot genérico?"** → No: responde solo con contenido que aprueba el cliente.
- **"¿Puede decir precios?"** → Solo si el cliente carga y aprueba ese dato (D4/DAT); si no, deriva.
- **"¿Qué pasa con mis datos?"** → PII redactada, retención/borrado definidos, y gate legal antes de material real.
