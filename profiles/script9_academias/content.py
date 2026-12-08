"""Contenido aprobado del perfil Script9 para academias (demo interna)."""

from core.profile import ApprovedContent

SCRIPT9_CONTENT = ApprovedContent(
    product_name="Script9",
    formation_name="Agente Comercial 360 para academias",
    agent_role="asistente de admisiones",
    company_presentation=(
        "Script9 instala un agente de admisiones en la web de academias. Responde con el contenido que la "
        "academia aprueba y deja los contactos cualificados en una bandeja manual. No atiende WhatsApp "
        "automáticamente, no escribe en el CRM ni agenda citas."
    ),
    general_description=(
        "Un agente en la web que responde dudas de cursos, horarios, precios y plazas, "
        "cualifica al interesado y te pasa el contacto para que respondas tú."
    ),
    methodology=(
        "Primero se aprueba el contenido de la academia. El agente responde solo con esa información, "
        "hace preguntas de admisión y deriva a una persona cuando toca."
    ),
    outcomes=(
        "Respuestas rápidas, contactos cualificados y contexto claro para que el equipo de admisiones responda."
    ),
    greeting=(
        "Hola. Soy el asistente de admisiones de esta academia de demostración, montado por Script9, y soy una IA. "
        "Puedo resolver dudas de cursos, horarios, precios, plazas y también del piloto de Script9. ¿Qué te interesa?"
    ),
    initial_message=(
        "Hola. Soy el asistente de admisiones de esta academia de demostración, montado por Script9, y soy una IA. "
        "Puedo resolver dudas de cursos, horarios, precios, plazas y también del piloto de Script9. ¿Qué te interesa?"
    ),
    fallback=(
        "Eso prefiero confirmártelo con el equipo para no decirte nada incorrecto. "
        "Si quieres, te pongo en contacto con una persona de admisiones."
    ),
    price_reply=(
        "No doy cifras por aquí. Ese detalle lo confirma un asesor de admisiones para darte la información exacta. "
        "¿Quieres que te pase con una persona?"
    ),
    financing_reply=(
        "Sí, hay opciones de pago según el curso y la confirma admisiones. "
        "¿Quieres que lo veas con una persona del equipo?"
    ),
    curriculum_reply=(
        "Puedo contarte el enfoque general y los datos aprobados del curso. "
        "El temario detallado lo confirma admisiones para ajustarlo a tu caso. ¿Qué curso te interesa?"
    ),
    catalogue_answer=(
        "La academia ofrece Inglés B2, Preparación de oposiciones administrativas y Marketing digital práctico. "
        "Todas las opciones son en modalidad presencial u online según convocatoria. ¿Cuál encaja contigo?"
    ),
    stop_reply=(
        "Entendido, no te escribo más. Si más adelante quieres retomar, aquí estaré."
    ),
    handoff_recipient="un asesor de admisiones",
    handoff_message=(
        "Perfecto, te pongo con un asesor de admisiones. Solo necesito tu nombre y un email o teléfono, "
        "y lo usaremos únicamente para este seguimiento. Si prefieres, también puedes no dejarlo."
    ),
    call_accepted_reply=(
        "Genial. Un asesor de admisiones te contactará para concretarlo. "
        "¿Hay algo más sobre cursos, horarios o precios que pueda resolver ahora?"
    ),
    complaint_reply=(
        "Siento la molestia. No voy a insistir. "
        "Si quieres, te paso con un asesor de admisiones para que lo revise una persona."
    ),
    sensitive_topic_reply=(
        "Siento que estés pasando por eso. No puedo darte consejo sobre ese tema. "
        "Si quieres, te pongo en contacto con una persona del equipo."
    ),
    low_confidence_reply=(
        "Prefiero no improvisar. Puedo confirmarlo con admisiones para darte una respuesta fiable. ¿Te parece?"
    ),
    timeline_reply=(
        "Las fechas de cada convocatoria las confirma admisiones para no darte una fecha a ciegas. "
        "Si preguntas por el piloto de Script9, suele estar configurado en menos de una semana tras aprobar "
        "el contenido. ¿Qué te interesa?"
    ),
    follow_ups=(
        "¿Para qué curso o área te interesa?",
        "¿Tienes fecha de inicio en mente?",
        "¿Cómo prefieres que te contacte el equipo: por email o por teléfono?",
    ),
    follow_up_fields=("objective", "deadline", "contact_channel"),
    contact_received_reply=(
        "Gracias. He dejado tus datos para que un asesor de admisiones te contacte. No los usaremos para nada más."
    ),
    contact_declined_reply=(
        "Sin problema, no hace falta dejar datos. Si quieres, puedo resolver otra duda sobre los cursos."
    ),
)
