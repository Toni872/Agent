# Decisiones pendientes

Estas decisiones son **legales o comerciales** y no se asumen como aprobadas. El código y la documentación las tratan como abiertas hasta confirmación explícita del responsable.

> **Regla**: cada decisión de este documento está en estado **Propuesto — NO APROBADO**. Ninguna se considera vigente hasta que el responsable la confirme explícitamente.

## D1. Nombre del producto

- **Estado**: Propuesto — **NO APROBADO**.
- **Propuesta concreta**: adoptar **“Agent Core”** como nombre de producto, manteniendo la referencia técnica ya usada en repositorio, documentación y UI.
- **Impacto**: título de la app, marca en README, frontend y artefactos públicos/comerciales.
- **Justificación**: ya está presente en el proyecto; reduce coste de renombrado y comunica la propuesta de valor (“núcleo/motor agnóstico”).
- **Condiciones antes de aprobar**:
  - [ ] Comprobar disponibilidad de marca/nombre comercial en los territorios objetivo.
  - [ ] Comprobar disponibilidad de dominio/handle si habrá presencia pública.
  - [ ] Si hay conflicto, definir nombre alternativo antes de publicar material comercial.
- **Acción tras aprobación explícita**: marcar D1 como aprobada con fecha, normalizar marca en artefactos públicos y registrar la evidencia de comprobación.

## D2. Licencia

- **Estado**: Propuesto — **NO APROBADO**.
- **Propuesta concreta**: licencia **propietaria, “All Rights Reserved”** (todos los derechos reservados). No se distribuye el código como open source en esta fase.
- **Impacto**: archivo `LICENSE`, aviso de copyright, términos de entrega y modelo de distribución.
- **Regla actual**: **no se añade ningún archivo `LICENSE`** hasta que esta decisión sea aprobada explícitamente.
- **Justificación**: el producto se vende como servicio/piloto gestionado con despliegue por perfil; una licencia permisiva en esta fase expondría el core sin validar tracción comercial.
- **Condiciones antes de aprobar**:
  - [ ] Confirmar que el cliente recibe acceso al servicio, no al código fuente, salvo acuerdo explícito.
  - [ ] Validar legalmente el texto de licencia/aviso de copyright.
  - [ ] Confirmar la política para repositorio privado/público y para entregables a clientes.
- **Acción tras aprobación explícita**: crear `LICENSE` propietario, añadir aviso de copyright y reflejar la decisión en README/docs.

## D3. Revisión legal/IP previa (GATE CRÍTICO)

- **Estado**: Propuesto — **NO APROBADO** (recomendado como obligatorio).
- **Propuesta concreta**: establecer un **gate legal/IP bloqueante** antes de reutilizar know-how, contenido, prompts, reglas, glosario o artefactos procedentes de cualquier cliente, y antes de usar material real en un piloto.
- **Regla**: sin evidencia de cierre legal/IP, **no entra material real** ni se reutiliza know-how de cliente. El material de clientes anteriores se trata como referencia de riesgo, no como fuente reutilizable.
- **Actualizaci�n 2026-11-29 (autorizaci�n expl�cita del responsable en conversaci�n)**: se autoriza avanzar con el desbloqueo D3/IP para **publicar/vender el copy derivado de paridad MUSK**. Esta autorizaci�n **no** cierra el gate legal/IP completo: sigue bloqueada la carga de material real de cliente, y el checklist D3.1�D3.6 con evidencia sigue siendo obligatorio antes de usar KB/material real o reutilizar know-how de clientes.
- **Checklist mínimo de cierre (evidencia requerida)**:
  - [ ] Contrato/SOW revisado: titularidad de código, entregables y know-how.
  - [ ] Confidencialidad/NDA vigente y alcance claro.
  - [ ] Confirmación escrita de que el contenido/KB aportado por el piloto es propio o tiene derecho a usarlo.
  - [ ] Acuerdo de tratamiento de datos (roles, retención, borrado, subencargados si aplica).
  - [ ] Lista de “no reutilizar”: nombres, marcas, datos, reglas, prompts o ejemplos de clientes anteriores.
  - [ ] Aprobación explícita (email/documento) antes de cargar KB real.
- **Acción tras aprobación explícita**: activar el gate en el proceso operativo; ningún piloto pasa a “KB real cargada” sin checklist completo y evidencia enlazada.

## D4. Modelo comercial

- **Estado**: Propuesto — **NO APROBADO**.
- **Propuesta concreta**: **un despliegue por perfil** (1 cliente = 1 instancia/perfil) + **piloto pagado de 30 días con alcance fijo**, convertible a **cuota mensual** si se cumple la métrica acordada. Multitenant queda fuera de alcance hasta validar repetibilidad.
- **Estructura propuesta (valores hipótesis, no aprobados; detalle en `docs/ventas/one-pager-oferta.md`)**:
  - **Setup/Piloto 30 días**: 1 canal, 1 perfil, KB aprobada, guards, handoff, eval + pilot gate en verde, reporte semanal. Precio: USD 700 - 1.500.
  - **Acreditación**: 50% del setup acreditable si convierte.
  - **Conversión mensual**: mínimo 3 meses. Planes: USD 149/mes (Starter, 500 conversaciones), USD 399/mes (Growth, 2.000 conversaciones y 1 adaptador de CRM) o USD 899+/mes (Scale, multi-perfil y white-label). Exceso: coste de canal + LLM + 20-30% de margen.
  - **Success fee**: opcional tras 60-90 días, por llamada cualificada; no incluido en el precio base.
  - **Exclusiones**: multicanal, integraciones custom no cotizadas, promesas de revenue, respuestas fuera de contenido aprobado.
  - **Condición de venta**: sin gate legal/IP cerrado (D3) y sin KB aprobada, no se inicia implementación.
- **Condiciones antes de aprobar**:
  - [ ] Confirmar moneda final; USD es la referencia de hipótesis y EUR se usa en propuestas para España.
  - [ ] Validar rangos/precios con al menos cinco conversaciones de cliente.
  - [ ] Definir límite de alcance final (pasajes KB, iteraciones, canal soportado).
  - [ ] Validar legalmente la propuesta/contrato y la cláusula if/then de conversión.
  - **Acción tras aprobación explícita**: actualizar `docs/ventas/kit-piloto.md` y la plantilla de propuesta con valores finales.
