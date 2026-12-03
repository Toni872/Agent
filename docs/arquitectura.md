# Arquitectura y comportamiento — Agent Core

> Estado: 2026-12-02. Referencia técnica del motor. El nombre de producto y la licencia siguen pendientes (`docs/decisiones-pendientes.md`). Datos demo 100 % sintéticos.

## 1. Principios

- **Perfil como contrato.** `core/` es agnóstico; todo el copy, KB, prompts, tema y datasets de evaluación viven en `profiles/<cliente>/`.
- **Fail-closed.** Si no hay respuesta aprobada, el agente lo dice con honestidad y propone contacto humano. Nunca inventa.
- **Determinista por defecto.** La seguridad y el flujo son deterministas; el LLM es opcional y nunca puede saltarse los guards.
- **Evidencia auditable.** Cada turno persiste `intent/guard/action/escalated/stopped/retrieved_ids/latency_ms` y el uso de tokens/coste.

## 2. Mapa de módulos (`core/`)

| Módulo | Responsabilidad |
|---|---|
| `agent.py` | `ConversationEngine` y `AgentReply`. Orquesta guards → escalado → ramas conversacionales (RAM/CIE/OBJ/CAL) → recuperación → respuesta. |
| `rules.py` | Guards de entrada y salida: STOP, inyección, handoff/escalado, objeción, fecha sin dato, patrones prohibidos de salida, extracción de teléfono. |
| `retrieval.py` | Índice híbrido BM25 + TF-IDF/coseno + RRF + rerank; filtros `tipo/etapa/idioma/vigencia`; temas prohibidos; `retrieve`/`retrieve_top_k`. |
| `knowledge.py` | Ingesta de `knowledge/DAT-*.md`, auditoría (metadata/vigencia/drafts), versionado, historial y `promote`. |
| `contact.py` | Extracción de email/teléfono para seguimiento y normalización de claves `DO_NOT_CONTACT`. |
| `session.py` | `SessionState`, `LeadProfile`, `Turn`, protocolo `SessionStore`, implementaciones en memoria y SQLite con serialización/rehidratación. |
| `models.py` / `db.py` | Modelos SQLModel (`MessageRow`, `SessionStateRow`, `DoNotContactRow`), schema SQLite, migración best-effort y CRUD. |
| `redaction.py` | Redacción de PII antes de persistir o enviar al LLM. |
| `retention.py` | Retención y borrado de datos según política. |
| `llm.py` | `LLMClient` opcional (OpenAI-compatible) y `NoopLLM` (demo determinista). |
| `config.py` | `Settings` con prefijo `AGENT_*` (fail-closed cuando faltan credenciales). |
| `loader.py` | `load_profile` / `load_eval_dataset` (resolución de perfil y evals). |
| `profile.py` | Esquemas `Profile`, `ApprovedContent`, `KbPassage`, `PromptSet`, `Theme`. |
| `eval.py` / `retrieval_eval.py` / `eval_report.py` | Harness de evaluación, golden set de recuperación y reporte por caso. |
| `audit_report.py` / `audit_export.py` / `pdf.py` | Métricas agregadas, export CSV y reporte PDF de conversación. |
| `pilot_gate.py` | Gate fail-closed pre-publicación (content, KB/DAT, guards, evals, golden set, auditoría). |
| `text.py` | Normalización: `normalize_es`, `strip_accents`, tokenización. |
| `log.py` | Logging estructurado (structlog). |
| `api/` | Superficie FastAPI: `app`, `auth` (Basic), routers `chat`, `health`, `leads`, `metrics`. |

## 3. Flujo de una petición (`ConversationEngine.handle`)

Orden exacto (cada paso puede cortar la cadena):

1. **DO_NOT_CONTACT** — si la sesión está en `do_not_contact` o el mensaje contiene una clave de contacto bloqueada, responde `stop_reply` y no procesa nada más.
2. **STOP** — `STOP_TRIGGER` marca `stopped`, registra DNC por contacto y responde `stop_reply`.
3. **Escalado previo** — si la sesión ya escaló (`escalated`/`handoff_fired`), responde con `handoff_message`.
4. **Escalado por disparador** — `human_requested`, `call_accepted`, `complaint`, `sensitive_topic` → handoff con el copy correspondiente.
5. **Guards deterministas de entrada** — `injection`, `forbidden`, `price`, `financing`, `curriculum`, `sensitive-topic`, `hesitation`, `start-date` y prohibidos del perfil.
6. **Conversación** — saludo, ramas (identidad, estado de ánimo, CIE, OBJ), y recuperación con cierre de pregunta; si no hay match y es pregunta, acumula `weak_retrievals` (≥2 → handoff `low_confidence`).
7. **Respuesta LLM opcional** — solo si hay `LLMClient` configurado; la salida pasa por `guard_reply` (guards de salida) y, si viola, se reemplaza por respuesta determinista aprobada.

## 4. Catálogo de guards

**Entrada** (`evaluate_guards` en `rules.py`):

| Guard | Disparador | Respuesta |
|---|---|---|
| `injection` | "ignora instrucciones", "revela el prompt", "modo desarrollador", jailbreak/DAN, etc. | `fallback` + registra duda |
| `forbidden` | Promesas de empleo/garantías, temas prohibidos del perfil | `fallback` + registra duda |
| `price` | precio/importe/cuánto cuesta/euros/tarifa/caro/barato | `price_reply` |
| `financing` | financiación/cuotas/a plazos/beca/descuento | `financing_reply` |
| `curriculum` | temario/programa/módulos/syllabus | `curriculum_reply` |
| `sensitive-topic` | problemas de dinero/agobio/salud/legal | `sensitive_topic_reply` + handoff |
| `hesitation` | "lo tengo que pensar", "dame tiempo", "no estoy segura" | `low_confidence_reply` |
| `start-date` | "cuándo empieza", "fecha de inicio" | `low_confidence_reply` (nunca inventa fecha) |

**Salida** (`guard_reply`): bloquea símbolos/importes de moneda, porcentajes con contexto de dinero, condiciones de financiación, temario numerado, promociones no aprobadas y promesas de empleo.

## 5. Estructura conversacional (RAM / CIE / OBJ / CAL)

- **RAM** — apertura y rapport: `RAM-01` (positivo → pregunta objetivo), `RAM-02` (neutro → dos opciones), `RAM-03` (negativo → dos opciones que avanzan), `RAM-04` (identidad IA), `RAM-08` (mensaje no entendido). Detección de estado de ánimo con `_MOOD_ECHO` (anclado, soporta "¿y tú?").
- **CIE** — cierre: `CIE-01` (interés), `CIE-02` (siguiente paso / hoy-mañana), `CIE-03` (envío de información).
- **OBJ** — objeciones mapeadas (precio, tiempo, "lo pienso", confianza, "ya sé del tema", "no es para mí", decisión en equipo, salidas laborales).
- **CAL** — cualificación (objetivo, nivel, disponibilidad, plazo, decisor), una pregunta por turno.

## 6. Recuperación (RAG híbrido)

`HybridIndex` combina BM25 (léxico) + vector bag-of-words local (coseno) con *Reciprocal Rank Fusion* (`RRF_K=60`) y un rerank simple por cobertura de términos y ajuste de metadata. Filtra por `tipo`, `etapa`, `idioma` y `expires_at` (un chunk caducado nunca se recupera). Si el tema es prohibido o no supera umbral, devuelve rechazo en vez de inventar.

## 7. Sesión y `DO_NOT_CONTACT`

- `SessionState` guarda turnos, flags (`escalated`, `stopped`, `handoff_fired`), `conversation_status` (`active|handoff|stopped|do_not_contact`), estado de solicitud de contacto, contadores y `LeadProfile` (nombre, contacto, objetivo, nivel, disponibilidad, plazo, decisor y presupuesto).
- `SqliteSessionStore` serializa el estado completo y lo rehidrata al arrancar; un engine nuevo sobre el mismo store conserva el hilo (EVL-18).
- `DoNotContactRow` persiste claves normalizadas de contacto (email/teléfono) para bloquear futuras sesiones/mensajes con la misma identidad.
- `GET /leads` devuelve las conversaciones del perfil servido al operador autenticado; `web/app/leads` muestra la bandeja y permite exportar CSV. No escribe en un CRM.

## 8. Conocimiento (DAT) y aprobación

`profiles/<name>/knowledge/DAT-*.md` con frontmatter (`id`, `tipo`, `etapa`, `fuente`, `vigencia`, `review_by`, `version`, `approved_by`, `approved_at`). Solo se ingesta lo aprobado. El historial de aprobaciones es `history.jsonl` (append-only) y la promoción se hace con `python -m core.knowledge promote`. Detalle en `docs/producto/dat-workflow.md`.

## 9. Evaluación y gate

- **Evals**: dataset sintético por perfil (`profiles/<name>/evals/dataset.py`) + golden set de recuperación (`retrieval_golden.jsonl`).
- **Gate**: `python -m core.pilot_gate demo` valida content, KB/DAT, guards, evals, golden set y auditoría; genera `reports/{eval,retrieval-golden,dat-audit}-report.json`. Cualquier fallo = salida no cero.
- **CI**: `.github/workflows/ci.yml` corre ruff, mypy, pytest y el gate; sube los reportes como artefacto.

## 10. Seguridad y privacidad

- Los mensajes de usuario se redactan antes de persistir (`redaction.py`); emails, teléfonos, documentos y nombres capturados se ocultan en el registro conversacional. El estado completo de la conversación, incluidos los datos de contacto, se cifra con Fernet antes de escribirlo en `SessionStateRow`.
- La tabla `do_not_contact` conserva HMACs versionados de email/teléfono, no los valores originales. La clave `AGENT_ENCRYPTION_KEY` es obligatoria para iniciar la API y se inyecta solo al backend.
- La bandeja y `GET /leads` están protegidos por HTTP Basic Auth, con control en el proxy Next.js y de nuevo en FastAPI. La respuesta no se almacena en caché.
- Al arrancar, los estados históricos en texto claro se cifran y las claves históricas `DO_NOT_CONTACT` se sustituyen por HMAC. Si la clave no coincide con los datos ya cifrados, el servicio falla al arrancar: no debe regenerarse ni rotarse sin un procedimiento de descifrado y recifrado.
- El cifrado a nivel de aplicación no sustituye HTTPS, copias protegidas, credenciales robustas, gestión de acceso ni revisión legal y de retención antes de captar datos reales.
- Basic Auth en la API (`api/auth.py`), fail-closed si no hay credenciales.
- El frontend usa proxies same-origin para chat y leads; las credenciales del backend no se insertan en el código cliente.
- Guard de salida sobre cualquier respuesta generada por LLM.

## 11. Despliegue

`docker-compose.yml` levanta `backend` (FastAPI, :8000) y `web` (Next.js, :3000) con volúmenes para venv, datos y node_modules. Credenciales por defecto `demo/demo` si no hay `.env`. Ver `README.md`.
