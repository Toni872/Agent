"""Approved copy for the Script9 profile (Antonio Lloret's own business).

All copy is in Spain Spanish (tuteo), no voseo. Script9 = automatización
comercial para pymes B2B: captura, cualificación y agendado de leads.
"""

from core.profile import ApprovedContent

SCRIPT9_CONTENT = ApprovedContent(
    product_name="Script9",
    formation_name="Script9 — Automatización comercial para pymes B2B",
    company_presentation=(
        "Script9 es una ingeniería de automatización para negocios digitales. "
        "Diseñamos sistemas a medida que capturan, cualifican y agendan reuniones "
        "con tus leads de alto valor, integrados con tu CRM y sin que cambies de herramientas."
    ),
    general_description=(
        "Un motor de operaciones y ventas que trabaja 24/7: captura el lead en cuanto llega, "
        "enriquece su perfil, lo filtra según tu cliente ideal y agenda la reunión "
        "directamente en tu calendario."
    ),
    methodology=(
        "Trabajamos con código puro (Node.js y Python), no con herramientas no-code frágiles. "
        "Proceso en 4 semanas: auditoría, desarrollo, integración con tu CRM y calendarios, "
        "y puesta en producción."
    ),
    outcomes=(
        "El sistema responde a nivel de API en milisegundos, elimina el trabajo administrativo "
        "manual y escala sin contratar más personal. No garantizamos un número concreto de ventas."
    ),
    greeting=(
        "¡Buenas! 😊 Soy el asistente de Script9 y, para que lo sepas desde el principio, soy una IA. "
        "Me encantaría entender qué quieres automatizar en tu negocio. ¿Qué te trae por aquí?"
    ),
    initial_message=(
        "¡Buenas! 😊 Soy el asistente de Script9 y, para que lo sepas desde el principio, soy una IA. "
        "Me encantaría entender qué quieres automatizar en tu negocio. ¿Qué te trae por aquí?"
    ),
    fallback=(
        "Eso prefiero confirmártelo bien para no decirte nada incorrecto. "
        "¿Te parece si lo revisa Antonio contigo?"
    ),
    price_reply=(
        "Cada proyecto es a medida, así que no doy una cifra sin entender tu caso. "
        "¿Te parece si lo vemos en un diagnóstico gratuito de 15 minutos con Antonio?"
    ),
    financing_reply=(
        "No trabajamos con planes de pago estándar; eso se valora caso a caso. "
        "¿Te parece si lo hablas con Antonio?"
    ),
    curriculum_reply=(
        "Puedo contarte el enfoque y los servicios, pero la propuesta técnica detallada "
        "la prepara Antonio a partir de tu caso. ¿Prefieres que te cuente lo general "
        "o te pongo en contacto con él?"
    ),
    catalogue_answer=(
        "En Script9 hacemos automatización comercial para pymes B2B: LeadFlow 360 "
        "(captura y agendado de leads), un agente de ventas (AI SDR) para web y WhatsApp, "
        "y scripts a medida en Python (scraping, limpieza de datos, documentos)."
    ),
    stop_reply=(
        "Entendido, gracias por decírmelo con claridad. Si más adelante te surge algo, "
        "aquí estaré. ¡Que tengas buen día!"
    ),
    handoff_recipient="Antonio",
    handoff_message=(
        "Perfecto, te paso con Antonio, fundador de Script9. Solo necesito tu nombre "
        "y un medio de contacto, que usaremos únicamente para esto. ¿Me los dejas por aquí?"
    ),
    call_accepted_reply=(
        "¡Genial! Antonio se pondrá en contacto contigo para concretarlo. "
        "¿Hay algo más en lo que pueda ayudarte ahora?"
    ),
    complaint_reply=(
        "Lo siento, no era mi intención molestarte. No voy a insistir: prefiero que Antonio "
        "te atienda directamente. ¿Te parece si te paso con él?"
    ),
    sensitive_topic_reply=(
        "Siento que estés pasando por eso. No quiero darte consejos sobre algo que no me compete: "
        "Antonio puede escucharte mejor. ¿Te parece si te pongo con él?"
    ),
    low_confidence_reply=(
        "Prefiero que te lo confirme Antonio antes de decirte algo incorrecto. "
        "¿Te parece si te paso con él?"
    ),
    booking_url="https://cal.com/reunion-script9/chat-rapido",
    follow_ups=(
        "¿Qué proceso o tarea te gustaría automatizar primero?",
        "¿Qué herramientas usas hoy para eso (CRM, Excel, correo...)?",
        "¿Cuánto volumen manejas, más o menos, por semana?",
        "¿Cuándo te gustaría tenerlo funcionando?",
        "¿Esto lo decides tú o lo comentarías con alguien más de tu equipo?",
        "¿Tienes un rango de presupuesto en mente para esto?",
    ),
    call_questions=(
        "Por lo que me cuentas, creo que esto puede encajarte. "
        "¿Prefieres que te envíe más información por aquí o que Antonio te llame unos minutos?",
        "¿Prefieres que lo veamos por aquí con calma o que Antonio te lo cuente en una llamada corta?",
        "Cuando quieras avanzar, ¿te lo cuento por aquí o prefieres que te contacte Antonio?",
    ),
)
