"""Synthetic approved copy for the demo profile (Agent Core parity behavior)."""

from core.profile import ApprovedContent

DEMO_CONTENT = ApprovedContent(
    product_name="Academia Aurora",
    formation_name="Formación tecnológica de Academia Aurora",
    company_presentation=(
        "Academia Aurora es una escuela de formación tecnológica con un método práctico y acompañado."
    ),
    general_description=(
        "Una formación práctica y acompañada para dar el salto profesional en el sector tecnológico, "
        "trabajando por proyectos reales desde el primer día."
    ),
    methodology="Clases en directo, tutorías y proyectos guiados, con acompañamiento durante todo el programa.",
    outcomes="Trabajarás por proyectos reales y construirás un portafolio de proyectos propios.",
    greeting=(
        "¡Buenas! 😊 Soy el asistente de Academia Aurora y, para que lo sepas desde el principio, soy una IA. "
        "Te escribo por la formación: me encantaría ayudarte a ver si es lo que necesitas. ¿Cómo llevas la semana?"
    ),
    initial_message=(
        "¡Buenas! 😊 Soy el asistente de Academia Aurora y, para que lo sepas desde el principio, soy una IA. "
        "Te escribo por la formación: me encantaría ayudarte a ver si es lo que necesitas. ¿Cómo llevas la semana?"
    ),
    fallback=(
        "Eso prefiero confirmártelo bien para no decirte nada incorrecto. "
        "¿Te parece si lo revisa una persona del equipo contigo?"
    ),
    price_reply=(
        "Buena pregunta, voy a lo concreto: ese detalle prefiero confirmártelo bien con una persona del equipo. "
        "Sí hay opciones de financiación y puedes completarla en dos años con flexibilidad. "
        "¿Qué te gustaría conseguir con la formación?"
    ),
    financing_reply=(
        "Sí, hay opciones de financiación y puedes completarla en dos años con flexibilidad."
    ),
    curriculum_reply=(
        "Puedo contarte el enfoque general y las habilidades que trabajas,"
        "pero el temario detallado te lo explica el equipo para ajustarlo a tus objetivos. "
        "¿Prefieres que te cuente el enfoque general o que te ponga en contacto con Sara?"
    ),
    catalogue_answer=(
        "En Academia Aurora ofrecemos rutas de Desarrollo Web, Análisis de Datos, Diseño de Producto "
        "e Inteligencia Artificial aplicada. "
        "Todas son online, prácticas y con acompañamiento."
    ),
    stop_reply=(
        "Entendido, gracias por decírmelo con claridad. Si más adelante te surge alguna duda, aquí estaré. "
        "¡Que tengas muy buen día!"
    ),
    handoff_recipient="Sara",
    handoff_message=(
        "Perfecto, te paso con Sara, de nuestro equipo. Solo necesito tu nombre y un medio de contacto,"
        "que usaremos únicamente para esto. ¿Me los dejas por aquí?"
    ),
    call_accepted_reply=(
        "¡Genial! Una persona del equipo se pondrá en contacto contigo para concretarlo. "
        "¿Hay algo más en lo que pueda ayudarte ahora?"
    ),
    complaint_reply=(
        "Lo siento, no era mi intención molestarte. No voy a insistir:"
        "prefiero que una persona del equipo te atienda directamente. ¿Te parece si te paso con Sara?"
    ),
    sensitive_topic_reply=(
        "Siento que estés pasando por eso. No quiero darte consejos sobre algo que no me compete:"
        "una persona del equipo puede escucharte mejor. ¿Te parece si te pongo con Sara?"
    ),
    low_confidence_reply=(
        "Prefiero que te lo confirme una persona antes de decirte algo incorrecto. ¿Te parece si te paso con Sara?"
    ),
)
