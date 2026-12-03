# Kit de venta mínimo (sin nicho)

> Usar sin elegir industria todavía. La cuña es el **dolor**: consultas repetitivas + respuestas sensibles + riesgo si se responde mal + necesidad de handoff humano.

## One-pager (para enviar o leer en 60s)

**Problema**: equipos respondiendo las mismas consultas, con riesgo de inventar precios/condiciones o tardar demasiado.
**Solución MVP actual**: agente web por perfil que responde **solo con contenido aprobado**, ayuda a cualificar consultas y deja las solicitudes de seguimiento humano en una bandeja protegida. La revisión y el contacto los hace una persona.
**No es**: un chatbot genérico que “se inventa” respuestas.
**Resultado del piloto (30 días)**: baseline vs después en 1-2 métricas acordadas (tiempo de primera respuesta, % resueltas con contenido aprobado, % derivaciones correctas, leads/handoff capturados).
**Cómo se entrega**: 1 canal web, 1 perfil, KB aprobada, eval + pilot gate en verde, bandeja manual y export CSV.
**Condición**: piloto pago con alcance fijo; si se cumple la métrica, convierte a plan mensual.

## Checklist de intake (antes de armar el perfil)

- [ ] Sponsor con decisión y canal donde vive la conversación.
- [ ] Top 30-50 preguntas reales + respuestas aprobadas.
- [ ] Lista de temas prohibidos / sensibles (precio, condiciones, legales, garantías).
- [ ] Mensaje y destinatario de handoff humano.
- [ ] Política de retención/borrado y datos que no se deben pedir.
- [ ] Clave de cifrado configurada fuera del repositorio, HTTPS y credenciales de operador no predeterminadas.
- [ ] Prueba con datos sintéticos y verificación del borrado antes de captar datos reales.
- [ ] Métrica de éxito, baseline y fecha de revisión (día 30).
- [ ] Responsable que recibirá export/reportes de auditoría (JSONL/CSV/JSON) y criterio de revisión.
- [ ] Acceso/canal técnico de despliegue (web, WhatsApp, CRM, etc.).

## Plantilla de propuesta de piloto (30 días)

**Alcance**: 1 perfil, 1 canal web, hasta 50 pasajes KB, hasta 3 iteraciones de KB, guards estándar + prohibidos del cliente, handoff humano, bandeja manual y reporte semanal.

**No incluye**: WhatsApp, escritura automática en CRM, agenda automática, multicanal, integraciones custom no cotizadas, promesas de revenue ni respuestas fuera de contenido aprobado.

**Métrica de éxito**: ___ (baseline ___ → objetivo ___).

**Precio hipótesis**: USD 700 - 1.500 setup/piloto, acreditable 50% si convierte.

**If/then**: si al día 30 se cumple ___, se convierte a USD 149 / 399 / 899+/mes (mínimo 3 meses) con 500 / 2.000 conversaciones incluidas según plan; exceso a coste de canal + LLM + 20-30% de margen.

**Legal/IP**: cerrar revisión legal/IP, confidencialidad y tratamiento de datos antes de usar material real.

## Script de outreach (DM/email corto)

> Hola [Nombre] — vi que en [negocio] reciben muchas consultas repetitivas y algunas son sensibles (precio/condiciones). Armé un agente que responde solo con contenido aprobado, frena temas sensibles, redacta datos personales y deriva a humano cuando corresponde. Estoy abriendo 3 pilotos pagos de 30 días con alcance fijo y métrica acordada. ¿Te sirve una llamada de 15 min esta semana para ver si calza?
