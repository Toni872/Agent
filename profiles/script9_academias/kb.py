"""Base de conocimiento del perfil Script9 academias."""

from core.profile import KbPassage

SCRIPT9_PASSAGES: tuple[KbPassage, ...] = (
    KbPassage(
        id="kb-cursos",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-12-07",
        contexto="Catálogo aprobado de cursos de la academia demo.",
        text="Cursos disponibles: Inglés B2, Preparación de oposiciones administrativas y Marketing digital práctico.",
        answer=(
            "La academia ofrece Inglés B2, Preparación de oposiciones administrativas y Marketing digital práctico. "
            "Todas son en modalidad presencial u online según convocatoria. ¿Cuál encaja contigo?"
        ),
        keywords=("cursos", "catalogo", "oferta", "ingles", "oposiciones", "marketing"),
        terms=("que cursos", "que ofreceis", "formaciones"),
        example_queries=("¿Qué cursos tenéis?", "¿Qué formación ofrecéis?"),
        source="script9_demo",
    ),
    KbPassage(
        id="kb-modalidad",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-12-07",
        contexto="Modalidad de los cursos.",
        text="Los cursos pueden cursarse en modalidad presencial u online según la convocatoria.",
        answer=(
            "Los cursos pueden hacerse en modalidad presencial u online, según la convocatoria. "
            "¿Qué modalidad te encaja mejor?"
        ),
        keywords=("modalidad", "presencial", "online", "hibrido"),
        terms=("es online", "es presencial", "modalidad"),
        example_queries=("¿Es online o presencial?", "¿Qué modalidad tiene?"),
        source="script9_demo",
    ),
    KbPassage(
        id="kb-horarios",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-12-07",
        contexto="Horarios orientativos aprobados.",
        text=(
            "Horarios orientativos: Inglés B2 tarde, oposiciones mañana, marketing tarde-noche. "
            "El horario final se confirma con admisiones."
        ),
        answer=(
            "Horarios orientativos: Inglés B2 en turno de tarde, oposiciones en turno de mañana y "
            "marketing en tarde-noche. El horario final se confirma con admisiones. ¿Qué curso te interesa?"
        ),
        keywords=("horario", "horarios", "turno", "tarde", "mañana"),
        terms=("que horario", "cuando son las clases"),
        example_queries=("¿Qué horario tiene?", "¿Cuándo son las clases?"),
        source="script9_demo",
    ),
    KbPassage(
        id="kb-precio",
        tipo="dato_cliente",
        etapa="objection",
        idioma="es-ES",
        vigencia="2026-12-07",
        contexto="Política de precio aprobada sin cifra pública cerrada.",
        text=(
            "El precio depende del curso y la convocatoria. Hay opciones de pago. "
            "La cifra exacta la confirma admisiones."
        ),
        answer=(
            "El precio depende del curso y la convocatoria, y hay opciones de pago. "
            "La cifra exacta te la confirma un asesor de admisiones. ¿Qué curso te interesa?"
        ),
        keywords=("precio", "cuesta", "pago", "cuota"),
        terms=("cuanto cuesta", "precio", "pagar"),
        example_queries=("¿Cuánto cuesta?", "¿Se puede pagar a plazos?"),
        source="script9_demo",
    ),
    KbPassage(
        id="kb-plazas",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-12-07",
        contexto="Disponibilidad de plazas.",
        text="Las plazas dependen de la convocatoria y se confirman con admisiones.",
        answer=(
            "Las plazas dependen de la convocatoria y se confirman con admisiones. "
            "Si quieres, te pongo en contacto para revisarlo. ¿Qué curso te interesa?"
        ),
        keywords=("plazas", "disponibilidad", "hueco"),
        terms=("quedan plazas", "hay sitio"),
        example_queries=("¿Quedan plazas?", "¿Hay sitio?"),
        source="script9_demo",
    ),
    KbPassage(
        id="kb-requisitos",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-12-07",
        contexto="Requisitos generales por curso.",
        text=(
            "Inglés B2 requiere nivel B1 orientativo. Oposiciones y marketing no requieren experiencia previa, "
            "pero se revisa el caso en admisiones."
        ),
        answer=(
            "Para Inglés B2 se recomienda un nivel B1 orientativo. Para oposiciones y marketing no hace falta "
            "experiencia previa, aunque admisiones revisa tu caso. ¿Qué curso te interesa?"
        ),
        keywords=("requisitos", "nivel", "experiencia", "previa"),
        terms=("necesito experiencia", "requisitos"),
        example_queries=("¿Qué requisitos hay?", "¿Necesito experiencia previa?"),
        source="script9_demo",
    ),
    KbPassage(
        id="kb-piloto",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-12-07",
        contexto="Piloto fundador de Script9 para academias.",
        text=(
            "Script9 instala un agente de admisiones en la web de la academia. Piloto fundador: 30 días, "
            "3 cupos, sin permanencia y precio cerrado antes de empezar que se explica en una llamada de "
            "15 minutos. Incluye agente en la web, contenido aprobado, bandeja manual de leads y exportación "
            "a CSV. No incluye WhatsApp automático, escritura en CRM ni agenda automática."
        ),
        answer=(
            "Script9 monta un agente de admisiones en tu web con el contenido que apruebas. El piloto fundador "
            "son 30 días, 3 cupos, sin permanencia y precio cerrado antes de empezar que se explica en una "
            "llamada de 15 minutos. No atiende WhatsApp automáticamente, no escribe en tu CRM ni agenda citas. "
            "¿Quieres que lo veamos en una llamada?"
        ),
        keywords=(
            "piloto",
            "script9",
            "whatsapp",
            "crm",
            "agenda",
            "csv",
            "bandeja",
            "permanencia",
            "cupos",
        ),
        terms=(
            "que es script9",
            "que incluye el piloto",
            "atendeis whatsapp",
            "escribis en mi crm",
            "agendais citas",
        ),
        example_queries=("¿Qué es el piloto de Script9?", "¿Atendéis WhatsApp?", "¿Escribís en mi CRM?"),
        source="script9_demo",
    ),
)
