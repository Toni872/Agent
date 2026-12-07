# Roadmap de ventas — Script9

**Estado:** propuesto, no aprobado. **Fecha:** 4 de diciembre de 2026. **Marca:** Script9.
**Uso:** documento interno para usar el agente como comercial de entrada y convertir conversaciones en auditorías, pilotos y proyectos.

> Agent Core es el motor interno. Script9 es la marca. El cliente compra el agente comercial de Script9, no "Agent Core".

## 1. Posicionamiento

Script9 instala en la web de un negocio B2B un comercial digital que responde con información aprobada, cualifica las oportunidades y deja el lead con contexto para que una persona decida el siguiente paso.

No promete cierre automático, agenda automática, CRM, WhatsApp, cobertura 24/7 ni ventas garantizadas. La versión actual responde por web, cualifica y deriva a una bandeja manual.

## 2. El embudo

```text
Contenido / LinkedIn / web / referidos
              |
              v
Web de Script9 con una oferta clara
              |
              v
Agente Script9: responde, cualifica y deriva
              |
              v
Bandeja de leads: tú revisas el contexto
              |
              v
Auditoría remota (30-45 min)
              |
              v
Propuesta: piloto / automatización / sistema
              |
              v
Implementación + mantenimiento
```

El agente no sustituye la venta. Evita perder tiempo con curiosos y entrega conversaciones con contexto.

## 3. Script9 como cliente #0

Script9 debe ser el primer cliente, no solo una demo técnica. Se le aplica el mismo proceso que a un cliente real: ICP, contenido aprobado, handoff, métricas y revisión.

### ICP inicial

| Incluye | Excluye |
|---|---|
| Pymes B2B de servicios con consultas entrantes por web. | E-commerce de bajo ticket. |
| Ticket medio/alto y decisión humana posterior. | Venta 100% automatizada. |
| Una persona disponible para revisar y atender derivaciones. | Empresas sin humano dispuesto a atender. |
| Contenido que el negocio pueda revisar y aprobar. | Sectores regulados con promesas de salud, dinero o garantías. |
| Consultas repetitivas y proceso comercial mejorable. | Clientes que no quieran aprobar contenido. |

Ejemplos: agencias, consultoras, academias, inmobiliarias, clínicas privadas y servicios profesionales.

## 4. Escalera de oferta

| Oferta | Qué es | Papel en el embudo |
|---|---|---|
| Auditoría remota | Diagnóstico de web, captación y seguimiento. | Entrada de bajo riesgo. |
| Piloto agente web | Agente + KB + bandeja + handoff durante 30 días. | Producto central. |
| Automatización | Seguimiento, avisos, documentos y conexiones. | Upsell. |
| Sistema a medida | Panel, herramienta interna o integración específica. | Proyecto de mayor ticket. |
| Mantenimiento | KB, revisión, informe y soporte. | Ingreso recurrente. |

La auditoría abre la puerta. El piloto demuestra valor. El sistema a medida captura el ticket alto. El mantenimiento construye recurrencia.

### Precio de validación

No fijar precios definitivos todavía. Para los primeros pilotos, usar rangos y validar con clientes:

- Auditoría remota: 300-500 EUR, o gratuita para leads muy cualificados.
- Piloto de 30 días: 1.000-1.500 EUR de setup + 200-300 EUR/mes.
- Mantenimiento: 200-400 EUR/mes.
- Automatización o sistema a medida: presupuesto aparte, nunca incluido en la cuota del agente.

La hipótesis documentada actual (700-1.500 USD de setup y planes de 149/399/899 USD/mes) sirve como referencia, pero debe revisarse antes de enviar una propuesta.

## 5. Configuración del agente

La KB debe cubrir todo lo que Script9 vende. Si el agente solo describe el agente web, no podrá ofrecer automatización, webs o sistemas.

Contenido mínimo aprobado:

- Qué es Script9.
- Servicios exactos y para quién son.
- Proceso: auditoría, propuesta, piloto, implementación y mantenimiento.
- Rangos de precio o criterio de presupuesto.
- Preguntas frecuentes.
- Objeciones habituales.
- Cuándo derivar a una persona.
- Qué no promete Script9.

### Handoff

El agente debe dejar en la bandeja:

- objetivo;
- nivel de necesidad;
- presupuesto;
- plazo;
- decisor;
- disponibilidad;
- último mensaje.

La bandeja muestra estados `active`, `handoff` y `do_not_contact`, además del estado de captura de contacto. No es un CRM: es una cola de revisión humana.

## 6. Rutina operativa

### Diaria

1. Abrir `/leads`.
2. Revisar primero los `handoff`.
3. Priorizar por presupuesto, plazo y decisor.
4. Responder con contexto, no con un "hola, ¿en qué te ayudo?".
5. Actualizar el estado del lead.
6. Anotar la objeción o duda nueva.

### Semanal

- Leer las 10 últimas conversaciones.
- Detectar 2-3 huecos de KB.
- Actualizar contenido aprobado.
- Contar conversaciones, leads válidos y auditorías.
- Publicar contenido que ataque la objeción más repetida.

### Mensual

- Conversaciones.
- Leads cualificados.
- Auditorías agendadas.
- Pilotos vendidos.
- Tiempo de respuesta.
- Coste de API y hosting por lead.
- Servicio más demandado.

## 7. Uso en una venta

No presentar "un chatbot". Mostrar:

1. El agente en vivo en la web de Script9.
2. La bandeja con un lead real: objetivo, presupuesto, plazo y decisor.
3. Los guardrails: no promete lo no aprobado y deriva cuando toca.
4. La prueba propia: "Este es el mismo agente que uso para Script9".

El agente debe vender la auditoría y el piloto, no improvisar presupuestos de sistemas a medida.

## 8. Caso de estudio

Antes de lanzar, registrar el baseline:

- consultas al mes;
- tiempo medio de respuesta;
- leads cualificados;
- auditorías;
- pilotos;
- tiempo dedicado a responder.

A los 30-60 días, comparar. Publicar solo datos reales:

> "Script9 pasó de responder en X horas a hacerlo en segundos; de Y consultas, Z fueron cualificadas; se agendaron N auditorías."

Sin métricas inventadas. El caso de Script9 es la primera prueba comercial del producto.

## 9. Qué falta para usarlo de verdad

- Desplegar el agente con HTTPS en un dominio o subdominio, por ejemplo `agente.script-9.com`.
- Enlazarlo desde `www.script-9.com` con un CTA claro.
- Configurar credenciales fuertes para `/leads`.
- Definir política de privacidad, retención y borrado.
- Cerrar el gate legal/IP antes de cargar material real de clientes.
- Resolver el aviso de nuevos leads: hoy la bandeja es manual.
- Añadir instrumentación si se quieren métricas automáticas.

## 10. Plan de 30 días

### Semana 1

- Cerrar ICP y oferta.
- Actualizar la KB con todos los servicios.
- Configurar handoff y tono.
- Probar 20 conversaciones sintéticas.

### Semana 2

- Desplegar en subdominio.
- Enlazar desde la web principal.
- Lanzar a LinkedIn y contactos.
- Revisar la bandeja dos veces al día.

### Semana 3

- Hacer 5 auditorías remotas.
- Ajustar la KB con objeciones reales.
- Medir leads y tiempo de respuesta.

### Semana 4

- Cerrar 2-3 pilotos.
- Documentar el caso Script9.
- Decidir qué parte productizar.

## 11. Métricas

| Métrica | Qué mide | Objetivo inicial |
|---|---|---|
| Conversaciones | Volumen de entrada. | Establecer baseline. |
| Leads cualificados | Objetivo, presupuesto, plazo y decisor. | 20-30% de conversaciones. |
| Handoffs | Casos que necesitan humano. | Revisar el 100%. |
| Auditorías | Paso a conversación comercial. | 5 en el primer mes. |
| Pilotos | Validación de pago. | 2-3 en 60 días. |
| Tiempo de respuesta | Velocidad comercial. | Menos de 2 horas laborables. |
| Coste por lead | API + hosting + tiempo. | Medir antes de escalar. |

## 12. Riesgos y límites

- **Scope creep:** aceptar cualquier proyecto convierte a Script9 en agencia artesanal. Definir qué entra y qué no.
- **Soporte:** un cliente con mucho volumen puede comerse el margen de una cuota baja.
- **Legal/IP:** no cargar material real sin permiso y sin revisar privacidad, retención y borrado.
- **Expectativas:** no vender CRM, WhatsApp, agenda automática ni cierre automático como parte del MVP.
- **Dependencia del fundador:** si todo pasa por Antonio, el negocio no escala.
- **Precio:** no vender sistemas a medida a precio de chatbot.

## 13. Frase de posicionamiento

> Script9 instala en tu web un comercial digital que responde con información aprobada, cualifica las oportunidades y te pasa el lead con contexto para que cierres tú.

Y para Script9 como cliente #0:

> El agente capta, tú auditas, y lo que aprendes se convierte en el producto que vendes.

## Documentos de ventas relacionados

- `docs/ventas/script9-posicionamiento.md`
- `docs/ventas/one-pager-oferta.md`
- `docs/ventas/kit-piloto.md`
- `docs/ventas/guion-demo-5min.md`
- `docs/ventas/outreach-primer-contacto.md`
- `docs/ventas/plan-operativo-pilotos.md`
- `docs/ventas/proceso-cuando-cliente-acepta.md`
- `docs/ventas/piloto-01-outreach-intake.md`
