# Propuesta de piloto Script9 — agente comercial web

El MVP actual de Script9 responde consultas web con información aprobada, ayuda a cualificar oportunidades y deja las solicitudes de seguimiento humano en una bandeja para revisión manual. No incluye WhatsApp, integración automática con CRM ni agenda automática. El despliegue para un cliente es una instancia independiente con su propio perfil y contenido.

> **Estado**: Propuesto — **NO APROBADO**.
> **Dependencias**: D1–D4 en `docs/decisiones-pendientes.md`.
> **Gate crítico**: D3 (legal/IP) bloquea cualquier carga de material real.
> **Moneda de referencia**: USD. En España, convertir a EUR antes de enviar la propuesta.

## Quick path

1. Confirmar que el lead cumple el ICP y que hay un sponsor con contenido aprobable.
2. Cerrar D3 y acordar la métrica primaria antes del día 1.
3. Probar primero con datos sintéticos; solo después de cerrar seguridad, privacidad y legal, ejecutar un piloto controlado con 1 perfil y 1 canal web.

## Details

| Tema | Decisión propuesta |
|---|---|
| Cliente objetivo | Negocios B2B con consultas entrantes por web y una persona responsable de revisar el seguimiento. |
| Promesa del MVP | “Respondemos consultas web con información aprobada, ayudamos a cualificar oportunidades y organizamos las solicitudes de seguimiento para que tu equipo las revise.” |
| No promete | Cierre automático, agenda automática, conexión CRM, WhatsApp, cobertura 24/7, ventas ni respuestas fuera de contenido aprobado. |
| Producto de entrada | Piloto web propuesto de 30 días con alcance fijo: 1 perfil, hasta 50 pasajes KB y hasta 3 iteraciones de KB. |
| Canal inicial | Chat web. WhatsApp queda fuera del MVP y no tiene fecha confirmada. |
| CRM | No hay escritura automática. Cualquier integración debe definirse, estimarse y validarse aparte. |
| Conversión | Si se cumple la métrica primaria al día 30, convertir a cuota mensual con mínimo de 3 meses. |
| Aislamiento | Un cliente = un perfil. El core no contiene contenido de ningún cliente. |

## ICP

| Incluye | Excluye |
|---|---|
| Agencias de marketing y consultorías comerciales. | E-commerce de bajo ticket. |
| Academias, formación, servicios B2B, inmobiliarias o clínicas estéticas con revisión legal. | Venta 100% automatizada. |
| Ticket medio/alto y decisión humana posterior. | Sectores regulados con promesas de salud, dinero o garantías. |
| Consultas web repetitivas y una persona disponible para atender las derivaciones. | Clientes que no quieran revisar y aprobar contenido. |
| Sponsor que aprueba KB, CTA y destinatario de handoff. | Empresas sin persona humana dispuesta a atender la derivación. |

## Piloto de 30 días

**Alcance**

- 1 perfil, 1 canal web, KB aprobada, guards estándar y prohibidos del cliente.
- Bandeja manual y handoff humano con mensaje y responsable definidos por el cliente.
- Eval + pilot gate en verde antes de salir a producción controlada.
- Reporte semanal de volumen, dudas nuevas, guards, handoffs e incidentes.

**No incluye**

- Multicanal.
- Escritura en CRM o agenda automática.
- WhatsApp.
- Promesas de revenue.
- Respuestas fuera de contenido aprobado.
- Carga de material real sin D3 cerrado.

## Métricas de éxito

| Métrica | Tipo | Objetivo orientativo | Medición |
|---|---|---|---|
| % de conversaciones resueltas con contenido aprobado | Primaria | +20 puntos sobre baseline | Etiquetado semanal de conversaciones |
| % de derivaciones correctas en casos sensibles | Secundaria | >= 95% en auditoría de 10 casos | Revisión de handoffs y guards |
| % de solicitudes de seguimiento revisadas por el equipo | Secundaria | Objetivo acordado en intake | Revisión semanal de la bandeja |

La métrica primaria se fija en intake y no se modifica después del día 1.

## Pricing hipótesis

| Concepto | Valor propuesto | Estado |
|---|---:|---|
| Setup / piloto 30 días | USD 700 - 1.500 | No aprobado |
| Acreditación si convierte | 50% del setup | No aprobado |
| Plan Starter | USD 149/mes, 500 conversaciones incluidas | No aprobado |
| Plan Growth | USD 399/mes, 2.000 conversaciones, 1 adaptador de CRM | No aprobado |
| Plan Scale | USD 899+/mes, multi-perfil y white-label | No aprobado |
| Mínimo de permanencia | 3 meses | No aprobado |
| Exceso de uso | Coste de canal + LLM + 20-30% de margen | No aprobado |
| Success fee | Opcional tras 60-90 días, por llamada cualificada | No aprobado |

Estos valores son hipótesis de validación, no precios cerrados. Deben revisarse con al menos cinco conversaciones de cliente antes de fijarlos en una propuesta comercial.

## Checklist antes de vender

- [ ] D3 cerrado con evidencia enlazada.
- [ ] KB, FAQ, CTA y destinatario humano aprobados por el cliente.
- [ ] Métrica primaria, baseline y fecha del día 30 acordados.
- [ ] Canal único confirmado y acceso técnico disponible.
- [ ] Clave de cifrado, credenciales robustas, HTTPS y política de retención/borrado verificados antes de datos reales.
- [ ] Prueba completa con datos sintéticos y comprobación de borrado.
- [ ] Alcance, exclusiones y precio aceptados por escrito.
- [ ] Ningún contenido de clientes anteriores reutilizado sin autorización.

## Next step

Usar este one-pager junto con `docs/ventas/kit-piloto.md` para el outreach, y completar los valores finales en `docs/decisiones-pendientes.md` bajo D4.
