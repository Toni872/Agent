"""Knowledge-base fallback for the Script9 profile (primary source is knowledge/DAT-*.md)."""

from core.profile import KbPassage

SCRIPT9_PASSAGES: tuple[KbPassage, ...] = (
    KbPassage(
        id="DAT-01",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-11-30",
        contexto="Descripción general de Script9.",
        text=(
            "Script9 ayuda a academias a responder y cualificar consultas web de admisión. En el MVP, "
            "las solicitudes de seguimiento humano quedan en una bandeja; no hay CRM ni WhatsApp conectados."
        ),
        answer=(
            "Script9 ayuda a academias y centros de formación a responder consultas de admisión y cualificar "
            "oportunidades que llegan por su web. En esta versión, las solicitudes de seguimiento humano quedan "
            "en una bandeja para que el equipo las revise. No hay conexión automática con CRM ni canal WhatsApp activo."
        ),
        keywords=("script9", "agente comercial", "academias", "admision", "web"),
        terms=("que es script9", "que hace script9", "agente comercial 360"),
        example_queries=("¿Qué es Script9?", "¿Qué hacéis?"),
        source="propia",
    ),
    KbPassage(
        id="DAT-02",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-11-30",
        contexto="Catálogo de servicios de Script9.",
        text=(
            "Agente comercial web con respuestas aprobadas, cualificación de consultas y bandeja manual "
            "para seguimiento humano. Las integraciones CRM se definen por proyecto; WhatsApp no está activo."
        ),
        answer=(
            "La versión actual responde consultas por web con información aprobada, ayuda a cualificar "
            "oportunidades y deja las solicitudes de seguimiento humano en una bandeja. No conecta con CRM "
            "ni agenda reuniones automáticamente. Las integraciones se definen para cada proyecto."
        ),
        keywords=("servicios", "catalogo", "agente comercial", "motor de datos", "crm"),
        terms=("que servicios ofreceis", "que ofreceis", "catalogo"),
        example_queries=("¿Qué servicios ofrecéis?", "¿Qué ofrece Script9?"),
        source="propia",
    ),
    KbPassage(
        id="DAT-03",
        tipo="dato_cliente",
        etapa="value",
        idioma="es-ES",
        vigencia="2026-11-30",
        contexto="Cómo funciona Script9 en tres pasos.",
        text=(
            "El agente responde a consultas web, ayuda a cualificar la oportunidad y deja el seguimiento "
            "humano en una bandeja de revisión."
        ),
        answer=(
            "El agente responde con información aprobada, hace preguntas para entender la consulta y, "
            "si la persona pide seguimiento humano, deja la conversación en una bandeja para que el equipo "
            "la revise. No agenda ni escribe en un CRM automáticamente."
        ),
        keywords=("como funciona", "captura", "cualifica", "agenda", "proceso"),
        terms=("como funciona script9", "proceso", "tres pasos"),
        example_queries=("¿Cómo funciona?", "¿Cómo es el proceso?"),
        source="propia",
    ),
    KbPassage(
        id="DAT-04",
        tipo="dato_cliente",
        etapa="value",
        idioma="es-ES",
        vigencia="2026-11-30",
        contexto="Agente Comercial 360 (oferta estrella).",
        text=(
            "El agente comercial web responde consultas, ayuda a cualificar oportunidades y permite "
            "revisión humana de las solicitudes de seguimiento."
        ),
        answer=(
            "El agente comercial web responde con información aprobada y ayuda a entender cada oportunidad. "
            "Cuando alguien pide seguimiento, el equipo puede revisar la conversación en la bandeja. "
            "La conexión con CRM o calendarios no está activa en esta versión."
        ),
        keywords=("agente comercial", "agente comercial 360", "captacion", "agendado", "whatsapp"),
        terms=("que es el agente comercial", "agente comercial 360", "captacion de leads", "agendado"),
        example_queries=("¿Qué es el Agente Comercial 360?", "¿Qué incluye el agente?"),
        source="propia",
    ),
    KbPassage(
        id="DAT-05",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-11-30",
        contexto="Disponibilidad de canales del Agente Comercial 360.",
        text=(
            "La versión actual está disponible por web. WhatsApp no está implementado."
        ),
        answer=(
            "Ahora mismo esta versión funciona por web. WhatsApp no está implementado y las reuniones "
            "no se agendan automáticamente."
        ),
        keywords=("agente comercial", "whatsapp", "web", "canales", "chatbot"),
        terms=("agente en whatsapp", "agente en web", "canales", "chatbot"),
        example_queries=("¿Funciona en WhatsApp y web?", "¿Tenéis agente en WhatsApp?"),
        source="propia",
    ),
    KbPassage(
        id="DAT-06",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-11-30",
        contexto="Scripts a medida y data mining en Python.",
        text=(
            "Escribimos scripts en Python para scraping, limpieza de datos y generación "
            "de documentos, ejecutados en servidores propios."
        ),
        answer=(
            "Escribimos scripts a medida en Python para web scraping y monitorización, "
            "limpieza masiva de datos y generación de documentos dinámicos. Se ejecutan "
            "en nuestros servidores de alto rendimiento."
        ),
        keywords=("scripts", "python", "scraping", "limpieza de datos", "data mining"),
        terms=("scripts a medida", "python", "scraping", "limpieza de datos"),
        example_queries=("¿Hacéis scripts a medida?", "¿Hacéis scraping?"),
        source="propia",
    ),
    KbPassage(
        id="DAT-07",
        tipo="dato_cliente",
        etapa="value",
        idioma="es-ES",
        vigencia="2026-11-30",
        contexto="Integración nativa con CRM y seguridad.",
        text=(
            "La versión actual no está conectada a un CRM. Las integraciones, controles de acceso, "
            "protección y conservación de datos se definen y verifican según el alcance de cada proyecto."
        ),
        answer=(
            "La versión actual no está conectada a un CRM. Podemos estudiar la integración que necesite "
            "cada proyecto, junto con sus requisitos de acceso, protección y conservación de datos."
        ),
        keywords=("crm", "hubspot", "salesforce", "pipedrive", "gdpr", "seguridad"),
        terms=("integracion crm", "hubspot", "seguridad", "gdpr"),
        example_queries=("¿Con qué CRM os integráis?", "¿Es seguro?"),
        source="propia",
    ),
    KbPassage(
        id="DAT-08",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-11-30",
        contexto="Proceso de implementación y diagnóstico.",
        text=(
            "El alcance y el plazo de implementación dependen del caso. Se puede empezar con un "
            "diagnóstico gratuito de 15 minutos."
        ),
        answer=(
            "El plazo depende del alcance, los sistemas y los requisitos de cada proyecto; no damos "
            "una fecha sin revisarlo. Podemos empezar con un diagnóstico gratuito de 15 minutos."
        ),
        keywords=("implementacion", "proceso", "diagnostico", "plazos"),
        terms=("cuanto tarda", "implementacion", "diagnostico", "plazo"),
        example_queries=("¿Cuánto tarda la implementación?", "¿Cómo empezamos?"),
        source="propia",
    ),
)
