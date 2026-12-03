# Agent Core — motor conversacional genérico y reutilizable

Motor conversacional **genérico y reutilizable**, guiado por perfiles de cliente. El núcleo (`core/`) no contiene contenido de ningún cliente: todo el copy, la base de conocimiento, los prompts, el tema y los datasets de evaluación viven en un perfil (`profiles/<cliente>/`).

> **Estado**: prototipo. El nombre del producto y la licencia están **pendientes de decisión** (ver `docs/decisiones-pendientes.md`).

## Principios

- **Un deployment por perfil.** Al inicio cada cliente corre su propia instancia; el multitenant real queda para más adelante, reduciendo el riesgo de fuga entre cuentas.
- **Fail-closed.** Si no hay respuesta aprobada, el agente lo dice con honestidad y propone contacto humano. Nunca inventa información.
- **Privacidad desde el diseño.** Los mensajes persistidos redactan email/teléfono/documentos; los datos de contacto compartidos voluntariamente para un seguimiento se guardan en el estado del lead.

## Estructura

```text
core/                 # motor reutilizable (sin contenido de cliente)
  agent.py            # ConversationEngine (orquestación y ramas)
  rules.py            # guards de entrada/salida y disparadores
  retrieval.py        # híbrido BM25 + TF-IDF/coseno + RRF + rerank
  knowledge.py        # ingesta/auditoría/versionado de DAT-*.md
  contact.py          # extracción de datos de contacto y claves DNC
  redaction.py        # redacción de PII
  retention.py        # retención y borrado
  llm.py              # LLM opcional (OpenAI-compatible)
  config.py           # settings con prefijo AGENT_*
  session.py          # estado de sesión + persistencia
  models.py / db.py   # persistencia SQLModel + aiosqlite
  pdf.py              # informe de conversación (ReportLab)
  eval.py             # harness de evaluación
  retrieval_eval.py   # golden set de recuperación
  audit_report.py     # métricas agregadas
  audit_export.py     # export CSV de conversaciones
  text.py             # normalización (normalize_es)
  pilot_gate.py       # gate fail-closed pre-publicación
  api/                # superficie FastAPI, incluida la bandeja protegida de leads
profiles/
  demo/               # perfil 100 % sintético (ejemplo entregable)
    content.py  kb.py  prompts.py  theme.py  rules.py  profile.py
    evals/dataset.py
tests/
docs/
```

## Stack

Python >= 3.12 · FastAPI >= 0.115 · Uvicorn · Pydantic Settings · SQLModel + aiosqlite · structlog · ReportLab · uv · ruff · mypy strict · pytest (pytest-asyncio, pytest-cov).

## Requisitos

- Python >= 3.12
- [uv](https://docs.astral.sh/uv/)

## Instalación

```bash
uv sync
```

## Ejecutar el gate de verificación

Antes de publicar, ejecuta también la **comprobación anti-fuga**: no debe quedar en el repositorio ninguna marca ni identificador del cliente de origen (la lista concreta de cadenas a buscar vive en el mapa interno de extracción, no en este repositorio).

```bash
uv run ruff check .
uv run mypy core
uv run pytest -q
uv run python -m core.pilot_gate
```

## Levantar la API (perfil demo)

```powershell
$env:AGENT_BASIC_AUTH_USER="demo"
$env:AGENT_BASIC_AUTH_PASSWORD="demo"
uv run uvicorn core.api.app:app --host 127.0.0.1 --port 8000
```

El endpoint de chat es `POST /chat` con cuerpo `{"session_id": "...", "message": "..."}`. Requiere HTTP Basic Auth con las credenciales de operador configuradas (`AGENT_BASIC_AUTH_USER` / `AGENT_BASIC_AUTH_PASSWORD`); si no están configuradas, el endpoint responde `503` (fail-closed).

## Levantar el frontend demo

El frontend en `web/` usa assistant-ui y un proxy server-side a la API (las credenciales nunca llegan al browser).

```powershell
cd web
npm install
copy .env.example .env.local   # y ajustar credenciales si cambiaste las del backend
npm run dev
```

Abrir `http://localhost:3000`. Las credenciales de `web/.env.local` deben coincidir con las del backend.

## Bandeja de leads Script9

Abre `http://localhost:3000/leads` dentro de la misma aplicación. El navegador pide las credenciales Basic Auth del operador; el backend vuelve a validarlas. La bandeja muestra las conversaciones del perfil activo, permite exportar CSV y marca explícitamente los contactos con estado `No contactar`.

El agente solo solicita email o teléfono después de que la persona pide seguimiento humano; compartirlo es opcional y el aviso aparece antes de guardarlo. No hay integración automática con CRM. WhatsApp queda fuera del MVP actual.

La API requiere `AGENT_ENCRYPTION_KEY`: se usa Fernet para cifrar el estado persistido de las conversaciones y HMAC para guardar las claves `DO_NOT_CONTACT` sin exponer email/teléfono. Al arrancar, los estados antiguos se cifran y los nombres capturados se redactan de los mensajes guardados. La clave vive fuera del repositorio; perderla impide descifrar los estados. Genera una con `uv run python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"` y guárdala en `.env` o en un gestor de secretos.

El cifrado no sustituye HTTPS, credenciales de operador robustas, copias de seguridad protegidas ni una revisión de retención y obligaciones legales. No actives captación pública hasta configurar y validar esos controles.

## Variables de entorno

Ver `.env.example`. Todas las variables de producto usan el prefijo `AGENT_*`; `DATABASE_URL` mantiene su nombre convencional.

## Documentación

- `docs/arquitectura.md` — mapa de módulos, flujo de una petición, catálogo de guards, recuperación, sesión/DNC, evaluación y seguridad.
- `docs/glosario.md` — términos del dominio.
- `docs/decisiones-pendientes.md` — decisiones legales y comerciales abiertas (D1–D4).
- `docs/legal/d3-checklist-accionable.md` — evidencia concreta a juntar para cerrar el gate legal/IP.
- `docs/producto/evl-matriz.md` — cobertura EVL-01..18.
- `docs/producto/dat-workflow.md` — versionado/aprobación del conocimiento.
- `docs/ventas/guion-demo-5min.md` — guion de demo.
