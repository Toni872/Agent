# Guía de configuración de WhatsApp Cloud API

> **Fuera del MVP actual de Script9.** Esta guía es material de referencia para una fase futura; WhatsApp no está implementado ni debe ofrecerse como canal disponible.

**Agente Comercial 360 — Script9**

Esta guía describe cómo dejar operativo un número de WhatsApp Business con la Cloud API de Meta y conectarlo al Agente Comercial 360. Está pensada para seguirse en orden, con el cliente y el equipo técnico trabajando cada uno en su parte. El objetivo es llegar a una prueba end-to-end verificada, sin errores de permisos ni tokens caducados.

**Versión:** 1.0 · **Fecha:** 2026-12-01

---

## Resumen ejecutivo

1. El cliente crea una app de Meta con el caso de uso **Conectar en WhatsApp** y selecciona su cartera empresarial.
2. El cliente crea un **usuario del sistema** en Business Settings, le asigna la app y la cuenta de mensajería con control total, y genera un **token permanente** con tres permisos.
3. El cliente verifica la empresa y registra su número de producción con OTP.
4. Script9 configura el webhook, las variables de entorno y el dominio HTTPS.
5. Se ejecuta la prueba de aceptación y se firma el checklist final.

> **Regla de oro:** el token temporal que Meta entrega en el asistente inicial caduca en unas horas y solo sirve para enviar el primer mensaje de prueba. Nunca se usa en producción ni se pasa a Script9.

---

## Quién hace qué

| Tarea | Responsable | Entorno |
| --- | --- | --- |
| Crear app de Meta y cartera empresarial | Cliente | Meta App Dashboard |
| Crear usuario del sistema y token permanente | Cliente | Meta Business Settings |
| Verificación de la empresa | Cliente | Meta Business Suite |
| Registrar número de producción y OTP | Cliente | WhatsApp Manager / Graph API |
| Obtener Phone Number ID y Messaging account ID | Cliente | App Dashboard → API Setup |
| Configurar webhook, variables y despliegue | Script9 | Servidor del agente |
| Prueba end-to-end y aceptación | Ambos | WhatsApp real |

---

## Antes de empezar

- [ ] Cuenta de Facebook del cliente con acceso de administrador a la cartera empresarial.
- [ ] Registro como desarrollador Meta completado.
- [ ] Cartera empresarial (`business.facebook.com`) creada a nombre del cliente.
- [ ] Número de teléfono **dedicado** al negocio: propio, con indicativo de país, capaz de recibir SMS o llamadas, y sin cuenta de WhatsApp activa previa.
- [ ] Dominio propio con certificado TLS válido para el webhook. No se aceptan certificados autofirmados.
- [ ] Dirección de correo de contacto y responsable de datos definidos.

> **Modelo de cuentas 2026:** Meta está migrando el antiguo WhatsApp Business Account (WABA) a dos contenedores: **WhatsApp account** (el número) y **Messaging account** (plantillas y facturación). La migración es automática y los IDs y endpoints existentes siguen funcionando. En la interfaz puede aparecer "Messaging account" donde antes decía "WABA". Guarda ambos identificadores cuando aparezcan.

---

## Fase 1 — Crear la app de Meta

1. Abre `developers.facebook.com/apps` y pulsa **Crear aplicación**.
2. Nombre: el del negocio del cliente. Correo: el de contacto del cliente.
3. Selecciona el caso de uso **Conectar con clientes a través de WhatsApp** y continúa.
4. Selecciona la cartera empresarial del cliente o crea una nueva.
5. Revisa los requisitos de publicación y confirma la creación.

Al terminar, la app queda en **Customize use case → Connect on WhatsApp → Quickstart**.

### Datos a guardar

| Dato | Dónde se ve | Para qué sirve |
| --- | --- | --- |
| App ID | Configuración de la app | Identificar la app ante Meta |
| Messaging account ID | API Setup | Plantillas, facturación y permisos |
| Phone Number ID | API Setup | Endpoint de envío de mensajes |

> El **Phone Number ID** es el que va en la URL `/{PHONE_NUMBER_ID}/messages`. No es el número visible, ni el ID de la app, ni el ID del usuario del sistema.

---

## Fase 2 — Número de prueba (solo validación técnica)

Esta fase sirve únicamente para comprobar que el pipeline técnico funciona. No se entrega al cliente como solución final.

1. En **Paso 1. Pruébala**, solicita el número de prueba de Meta.
2. Genera el token temporal y envía el mensaje `hello_world` a un número autorizado.
3. Usa el webhook de prueba de Meta para ver el payload entrante.

**Limitaciones del número de prueba:**

- El token temporal caduca en unas horas.
- No es adecuado para despliegues ni para reproducción real.
- Según el caso, operaciones como descarga de multimedia pueden fallar con error 100/subcódigo 33 aunque el token sea correcto.

Cuando esta fase falla con `Unsupported post request. Object with ID ... does not exist, cannot be loaded due to missing permissions` (código 100, subcódigo 33), **no se pierde tiempo depurando el payload**: significa que la identidad del token no tiene asignada la cuenta de mensajería. Pasa directamente a la Fase 3.

---

## Fase 3 — Usuario del sistema y token permanente (paso crítico)

Aquí es donde se produce la mayoría de los errores de integración. El permiso otorgado en la UI no basta: el usuario del sistema debe tener **asignados los assets**.

### 3.1 Crear el usuario del sistema

1. Entra en `business.facebook.com/latest/settings` con la cuenta administradora del cliente.
2. En el menú lateral, **Usuarios → Usuarios del sistema**.
3. Pulsa **Añadir**, pon un nombre descriptivo (por ejemplo `Agente Comercial 360 — API`) y elige rol **Administrador**.
4. Crea el usuario.

> Se recomienda Administrador. Si se usa Empleado, hay que asignar acceso explícito tanto a la app como a la cuenta de WhatsApp y a la de mensajería; la API puede propagar el permiso de una a otra, pero Meta Business Suite no lo hace.

### 3.2 Asignar assets

Selecciona el usuario recién creado y pulsa **Asignar assets**:

| Asset | Permiso a marcar | Nivel |
| --- | --- | --- |
| App de Meta | *Manage app* | Control total |
| Cuenta de WhatsApp / WABA | *Manage WhatsApp Business accounts* | Control total |
| Cuenta de mensajería | *Admin* o control total | Según aparezca en la UI |

Guarda los cambios y recarga la página: la propagación puede tardar unos minutos. No generes el token hasta que el usuario muestre los assets asignados.

### 3.3 Generar el token

1. Con el usuario seleccionado, pulsa **Generar token**.
2. Selecciona la app correcta.
3. Caducidad: **Nunca** (o la opción permanente disponible).
4. Marca exactamente estos tres permisos:

| Permiso | Para qué |
| --- | --- |
| `business_management` | Lectura de la estructura de negocio |
| `whatsapp_business_management` | Gestión de la cuenta, número y plantillas |
| `whatsapp_business_messaging` | Envío y recepción de mensajes |

5. Copia el token y guárdalo en un gestor de secretos. No se pega en correos, chats, repositorios ni documentos.

### 3.4 Verificar el acceso antes de continuar

Sustituye los marcadores y ejecuta estas tres comprobaciones. La segunda es la decisiva:

```bash
# (a) La identidad del token es la esperada
curl "https://graph.facebook.com/v23.0/me?fields=id,name&access_token=<TOKEN>"

# (b) El número es legible y está conectado → esperado: status CONNECTED
curl "https://graph.facebook.com/v23.0/<PHONE_NUMBER_ID>?fields=display_phone_number,verified_name,status,account_mode&access_token=<TOKEN>"

# (c) La cuenta de mensajería existe y la empresa está verificada
curl "https://graph.facebook.com/v23.0/<MESSAGING_ACCOUNT_ID>?fields=name,account_review_status,business_verification_status&access_token=<TOKEN>"
```

**Criterio de aceptación:** la consulta (b) devuelve `status: CONNECTED`. Si devuelve código 100 / subcódigo 33, vuelve al paso 3.2: al usuario del sistema le falta la cuenta asignada. Un token nuevo no arregla una asignación ausente.

---

## Fase 4 — Verificación de empresa y número de producción

### 4.1 Verificación de la empresa

En Meta Business Suite, completa la verificación de la identidad legal del cliente. Aporta los documentos que Meta solicite y asegúrate de que los datos coincidan con los de la app.

Beneficios operativos:
- Hasta 6.000 plantillas por cuenta de mensajería (250 sin verificar).
- Posibilidad de aprobar el nombre visible del número.
- Acceso a las funciones de producción.

### 4.2 Registrar el número

1. Añade el número en WhatsApp Manager, entrando primero por la cuenta de mensajería.
2. Verifica la titularidad con el código SMS o de voz.
3. Registra el número para uso con la API:

```bash
curl -X POST "https://graph.facebook.com/v23.0/<PHONE_NUMBER_ID>/register" \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"messaging_product":"whatsapp","pin":"123456"}'
```

El parámetro `pin` sigue siendo obligatorio en la llamada aunque Meta esté retirando el PIN de 2FA en números elegibles; envía cualquier PIN de 6 dígitos cuando no exista uno previo.

**Criterio de aceptación:** el número aparece con estado `connected`.

---

## Fase 5 — Webhook del Agente Comercial 360

### 5.1 Endpoint

El agente expone un único endpoint:

| Método | Ruta | Función |
| --- | --- | --- |
| `GET` | `/whatsapp/webhook` | Verificación del handshake de Meta |
| `POST` | `/whatsapp/webhook` | Recepción de mensajes y respuesta automática |

La verificación GET sigue el contrato oficial: `hub.mode=subscribe`, `hub.verify_token` y `hub.challenge`. Si el token coincide, el servidor devuelve el challenge con HTTP 200; si no, devuelve 403.

### 5.2 Configuración en Meta

1. En la app: **Casos de uso → Personalizar → Configuración** (o **WhatsApp → Configuración**).
2. Callback URL: `https://<dominio-del-cliente>/whatsapp/webhook`.
3. Verify token: una cadena larga y aleatoria, elegida por Script9 y guardada en el servidor.
4. Guardar. Meta hará un GET de verificación.
5. Suscribir el campo **`messages`**.

> Un túnel temporal como `trycloudflare.com` sirve solo para la prueba inicial. Su URL cambia al reiniciar y no debe configurarse en producción.

### 5.3 Seguridad y fiabilidad

| Requisito | Estado recomendado |
| --- | --- |
| TLS válido | Obligatorio, sin certificados autofirmados |
| Firma `X-Hub-Signature-256` | Verificar HMAC-SHA256 con el App Secret antes de procesar |
| Deduplicación | Meta reintenta hasta 7 días; registrar el ID `wamid.*` procesado |
| Respuesta rápida | Devolver 200 en cuanto se acepte el payload |

> **Brecha conocida de la versión actual del agente:** el adaptador implementa el handshake GET y el envío de texto, pero **no valida todavía la firma HMAC ni deduplica mensajes**. Antes de poner en producción un cliente real hay que cerrar esos dos puntos. Queda registrado como trabajo pendiente.

---

## Fase 6 — Variables de entorno del agente

| Variable | Contenido | Ejemplo |
| --- | --- | --- |
| `AGENT_WHATSAPP_TOKEN` | Token permanente del usuario del sistema | `EAA...` (secreto) |
| `AGENT_WHATSAPP_PHONE_ID` | Phone Number ID del número de producción | `1234567890123456` |
| `AGENT_WHATSAPP_VERIFY_TOKEN` | Cadena elegida para el handshake | `cliente-verificacion-2026` |
| `AGENT_WHATSAPP_API_VERSION` | Versión de Graph API | `v23.0` |

Las cuatro variables se pasan al contenedor desde `docker-compose.yml`. Después de cambiarlas:

```bash
docker compose up -d backend
curl "https://<dominio>/whatsapp/webhook?hub.mode=subscribe&hub.verify_token=<VERIFY_TOKEN>&hub.challenge=12345"
```

El comando debe devolver exactamente `12345`.

> El valor por defecto del código es `v21.0`. Alinearlo con una versión soportada vigente indicada en la documentación de Meta al momento del despliegue.

---

## Fase 7 — Plantillas y ventana de atención

- **Ventana de atención al cliente:** 24 horas desde el último mensaje del usuario. Dentro de esa ventana se pueden enviar mensajes de texto libres.
- **Fuera de la ventana:** solo se pueden enviar plantillas aprobadas.
- Las plantillas se revisan automáticamente; la revisión puede tardar hasta 24 horas.
- Estado `APPROVED` es obligatorio para enviar. Estados como `PAUSED` o `DISABLED` bloquean el envío.
- El nombre visible del número debe aprobarse para evitar restricciones de calidad.

El agente responde con texto libre, por lo que la operación normal depende de que el cliente escriba primero. Para campañas o primer contacto hay que crear plantillas aprobadas previamente.

---

## Fase 8 — Prueba de aceptación

- [ ] Consulta (b) de la Fase 3 devuelve el número con `status: CONNECTED`.
- [ ] El handshake GET devuelve el challenge exacto.
- [ ] Suscripción al campo `messages` activa en la app.
- [ ] Mensaje de texto enviado al número de producción y recibido por el agente.
- [ ] Respuesta del agente recibida en WhatsApp en menos de 10 segundos.
- [ ] La conversación queda registrada con el teléfono del remitente como identificador de sesión.
- [ ] El flujo comercial (BANT, presupuesto y enlace de reserva) se completa sin errores.
- [ ] No aparecen errores 100/subcódigo 33, 190 ni 429 en los logs.

---

## Resolución de problemas

| Síntoma | Causa probable | Acción |
| --- | --- | --- |
| `100 / subcódigo 33` al leer o escribir el número | El usuario del sistema no tiene asignada la cuenta de mensajería | Asignar la cuenta con control total y regenerar el token desde ese usuario |
| `100 / subcódigo 33` con token correcto en número de prueba | Limitación del número sandbox de Meta | Usar número de producción verificado |
| Error `190` | Token caducado o revocado | Generar uno nuevo desde el usuario del sistema con los tres permisos |
| `(#100) Missing Permission` al listar negocios | Falta `business_management` | Añadir el permiso al token |
| El webhook no se verifica | Verify token distinto o URL no pública | Igualar la cadena y comprobar HTTPS desde fuera |
| El agente recibe pero no responde | Token sin permiso de envío o número no `connected` | Repetir Fases 3 y 4 |
| Respuestas 429 | Límite de tasa de la API o del proveedor del modelo | Reintentos con retroceso; considerar plan superior |
| Plantilla rechazada | Contenido o categoría incorrectos | Revisar las directrices de plantillas de Meta |

---

## Seguridad y mantenimiento

- El App Secret y los tokens se guardan solo en el gestor de secretos del servidor. Nunca en el repositorio ni en entregables para el cliente.
- Si un token se expone en un chat o correo, se revoca y se regenera de inmediato.
- Rotar el token al menos cada 90 días y al cambiar de responsable técnico.
- Registrar los IDs de mensaje procesados para deduplicar reintentos.
- Revisar periódicamente el estado de las plantillas y el nivel de calidad del número.
- Verificar la firma HMAC de los webhook antes de procesarlos.

---

## Fuentes oficiales

- *WhatsApp Cloud API Get Started* — `developers.facebook.com/documentation/business-messaging/whatsapp/get-started`
- *Access Tokens Guide* — `developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens`
- *Create a webhook endpoint* — `developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/create-webhook-endpoint`
- *Business phone numbers* — `developers.facebook.com/documentation/business-messaging/whatsapp/business-phone-numbers/phone-numbers`
- *Message Template Guidelines* — `developers.facebook.com/docs/whatsapp/message-templates/guidelines/`
- *Updates to WhatsApp Business accounts* — `developers.facebook.com/documentation/business-messaging/whatsapp/account-model-evolution`
