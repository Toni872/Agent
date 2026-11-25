# Glosario del dominio

- **Perfil**: conjunto autocontenido de contenido aprobado, base de conocimiento, prompts, tema visual y reglas propias de un cliente. Vive en `profiles/<cliente>/` y nunca mezcla datos con otros perfiles.
- **Núcleo (`core`)**: motor reutilizable y agnóstico de cliente. No contiene copy ni datos de ningún cliente.
- **Guard**: regla dura de salida. Bloquea o redirige una categoría sensible (precios, financiación, temario, promesas) hacia una respuesta aprobada o hacia la derivación humana.
- **Tema prohibido**: categoría sin respuesta aprobada. Al detectarse, el agente registra la duda y propone contacto humano. Los temas prohibidos globales viven en el núcleo; cada perfil solo puede añadir los suyos.
- **Derivación / escalado**: transferencia del contacto a una persona. Se dispara cuando el lead pide hablar con un humano o acepta una llamada.
- **Handoff**: mensaje y destinatario con los que el agente comunica la derivación.
- **Retención**: política que fija cuánto tiempo se conservan los mensajes antes de su borrado automático.
- **Borrado**: eliminación explícita de todos los mensajes de una sesión.
- **Redacción de PII**: sustitución de datos personales (email, teléfono, documento) por marcadores genéricos antes de persistir o registrar.
- **Harness de evaluación**: conjunto de casos sintéticos y expectativas que verifican el comportamiento del agente.
- **Gate**: comprobación fail-closed que debe pasar antes de publicar.
