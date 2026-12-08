"""Pasajes de respaldo del perfil Inspectium (demo privada).

Los pasajes reales se cargan de ``knowledge/*.md``. Este módulo existe para que
el perfil siga funcionando si la carpeta de conocimiento no estuviera disponible.
"""

from core.profile import KbPassage

INSPECTIUM_PASSAGES: tuple[KbPassage, ...] = (
    KbPassage(
        id="kb-cursos",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-12-07",
        contexto="Catálogo público de cursos de Inspectium Oposiciones.",
        text=(
            "Inspectium prepara Inspectores de Educación, programación didáctica de Formación Profesional, "
            "Inglés de Secundaria y Administración de Empresas."
        ),
        answer=(
            "Inspectium prepara Inspectores de Educación, programación didáctica de Formación Profesional, "
            "Inglés de Secundaria y Administración de Empresas. ¿Cuál encaja contigo?"
        ),
        keywords=("cursos", "catalogo", "oposiciones", "inspectores", "ingles", "formacion profesional"),
        terms=("que cursos", "que preparais", "especialidades"),
        example_queries=("¿Qué cursos tenéis?", "¿Qué oposiciones preparáis?"),
    ),
    KbPassage(
        id="kb-modalidad",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-12-07",
        contexto="Modalidad de las clases de Inspectium Oposiciones.",
        text=(
            "Las clases son presenciales en Sevilla y Granada, y online en directo para quien no puede "
            "desplazarse."
        ),
        answer=(
            "Las clases son presenciales en Sevilla y Granada, y online en directo para quien no puede "
            "desplazarse."
        ),
        keywords=("modalidad", "online", "presencial", "directo", "sevilla", "granada"),
        terms=("es online", "es presencial", "como son las clases"),
        example_queries=("¿Es online o presencial?", "¿Puedo hacer las clases online?"),
    ),
    KbPassage(
        id="kb-plazas",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-12-07",
        contexto="Reserva de plaza y previsión de plazas publicada por Inspectium.",
        text=(
            "La reserva de plaza está abierta para el curso 2026-2027. Para 2027, Inspectium publica la "
            "previsión de plazas por especialidad en su web."
        ),
        answer=(
            "La reserva de plaza está abierta para el curso 2026-2027. Para 2027, Inspectium publica la "
            "previsión de plazas por especialidad en su web."
        ),
        keywords=("plazas", "vacantes", "convocatoria", "reserva", "2027"),
        terms=("quedan plazas", "hay plazas", "cuantas plazas"),
        example_queries=("¿Quedan plazas?", "¿Cuántas plazas hay para 2027?"),
    ),
)
