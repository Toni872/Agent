"""Synthetic knowledge base for the demo profile."""

from core.profile import KbPassage

DEMO_PASSAGES: tuple[KbPassage, ...] = (
    KbPassage(
        id="kb-escuela",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-11-29",
        contexto="Descripción general de Academia Aurora para leads que preguntan qué es la escuela.",
        text=(
            "Academia Aurora es una escuela de formación tecnológica online, "
            "con acompañamiento y proyectos prácticos."
        ),
        answer=(
            "Academia Aurora es una escuela de formación tecnológica online, con acompañamiento y proyectos prácticos. "
            "Aprendes con práctica guiada y apoyo del equipo."
        ),
        keywords=("academia", "aurora", "escuela", "online", "formacion"),
        terms=("que es academia aurora", "como funciona", "escuela", "acompanamiento"),
        example_queries=("¿qué es Academia Aurora?", "¿cómo funciona la formación?"),
        source="demo",
    ),
    KbPassage(
        id="kb-catalogo",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-11-29",
        contexto="Catálogo de rutas formativas disponibles en Academia Aurora.",
        text=(
            "Ofrecemos rutas de Desarrollo Web, Análisis de Datos, Diseño de Producto "
            "e Inteligencia Artificial aplicada."
        ),
        answer=(
            "Ofrecemos rutas de Desarrollo Web, Análisis de Datos, Diseño de Producto "
            "e Inteligencia Artificial aplicada. Todas son online, prácticas y con acompañamiento."
        ),
        keywords=("cursos", "catalogo", "oferta", "programas", "rutas"),
        terms=("que cursos teneis", "que ofreceis", "catalogo", "formaciones"),
        example_queries=("¿qué cursos tenéis?", "¿qué ofrece la academia?"),
        source="demo",
    ),
    KbPassage(
        id="kb-metodologia",
        tipo="dato_cliente",
        etapa="value",
        idioma="es-ES",
        vigencia="2026-11-29",
        contexto="Metodología de aprendizaje y acompañamiento de Academia Aurora.",
        text="La metodología es práctica: proyectos reales, tutorías en vivo y acompañamiento personalizado.",
        answer=(
            "La metodología es práctica: trabajas con proyectos reales, "
            "tutorías en vivo y acompañamiento personalizado durante todo el proceso."
        ),
        keywords=("metodologia", "practica", "tutorias", "acompanamiento"),
        terms=("como se aprende", "metodo", "clases", "tutores"),
        example_queries=("¿cómo se aprende?", "¿cómo son las clases?"),
        source="demo",
    ),
    KbPassage(
        id="kb-web",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-11-29",
        contexto="Detalle de la ruta de Desarrollo Web.",
        text="La ruta de Desarrollo Web cubre fundamentos de programación, frontend y backend con proyectos guiados.",
        answer=(
            "La ruta de Desarrollo Web trabaja fundamentos de programación, "
            "frontend y backend con proyectos guiados para construir un portafolio propio."
        ),
        keywords=("desarrollo web", "frontend", "backend", "programacion"),
        terms=("curso web", "aprender web", "frontend backend"),
        example_queries=("¿de qué va desarrollo web?", "quiero aprender web"),
        source="demo",
    ),
    KbPassage(
        id="kb-datos",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-11-29",
        contexto="Detalle de la ruta de Análisis de Datos.",
        text=(
            "La ruta de Análisis de Datos trabaja hojas de cálculo, SQL y visualización con casos prácticos."
        ),
        answer=(
            "La ruta de Análisis de Datos se centra en hojas de cálculo, SQL y visualización, "
            "aplicándolo en casos prácticos."
        ),
        keywords=("datos", "analisis", "sql", "visualizacion"),
        terms=("curso datos", "analitica", "data"),
        example_queries=("¿qué aprendo en datos?", "curso de análisis de datos"),
        source="demo",
    ),
    KbPassage(
        id="kb-ia",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-11-29",
        contexto="Detalle de la ruta de Inteligencia Artificial aplicada.",
        text="La ruta de Inteligencia Artificial aplicada enseña a usar IA en flujos reales con criterio y práctica.",
        answer=(
            "La ruta de Inteligencia Artificial aplicada te enseña a usar IA en flujos reales con criterio, "
            "práctica y acompañamiento."
        ),
        keywords=("inteligencia artificial", "ia", "aplicada"),
        terms=("curso ia", "aprender ia", "inteligencia artificial"),
        example_queries=("¿tenéis IA?", "quiero aprender IA aplicada"),
        source="demo",
    ),
    KbPassage(
        id="kb-requisitos",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-11-29",
        contexto="Requisitos de acceso y perfil de inicio en Academia Aurora.",
        text="No se requiere experiencia previa para empezar: hay acompañamiento inicial y nivelación.",
        answer=(
            "No necesitas experiencia previa para empezar. Hay acompañamiento inicial y nivelación para que puedas "
            "avanzar con seguridad."
        ),
        keywords=("experiencia", "principiantes", "desde cero", "requisitos"),
        terms=("puedo empezar desde cero", "sin experiencia"),
        example_queries=("¿puedo empezar desde cero?", "¿necesito saber programar?"),
        source="demo",
    ),
    KbPassage(
        id="kb-salidas",
        tipo="dato_cliente",
        etapa="objection",
        idioma="es-ES",
        vigencia="2026-11-29",
        contexto="Resultados y salidas formativas; no promete empleo.",
        text="Al terminar construyes un portafolio de proyectos propios y base para especializarte en el área elegida.",
        answer=(
            "Al terminar construyes un portafolio de proyectos propios y una base sólida para especializarte en el "
            "área que elijas. No garantizamos un puesto de trabajo."
        ),
        keywords=("salidas", "portafolio", "empleo", "trabajo"),
        terms=("salida laboral", "garantiza empleo", "portafolio"),
        example_queries=("¿qué salidas tiene?", "¿me garantiza empleo?"),
        source="demo",
    ),
)
