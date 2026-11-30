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
            "Script9 es una ingeniería de automatización para negocios digitales: "
            "diseña sistemas a medida que capturan, cualifican y agendan reuniones con leads."
        ),
        answer=(
            "Script9 es una ingeniería de automatización para negocios digitales. Diseñamos sistemas "
            "a medida que capturan, cualifican y agendan reuniones con tus leads de alto valor, "
            "integrados con tu CRM y sin que cambies de herramientas."
        ),
        keywords=("script9", "automatizacion", "negocios", "digitales", "b2b"),
        terms=("que es script9", "que hace script9", "automatizacion comercial"),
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
            "Servicios: LeadFlow 360, agente de ventas (AI SDR), scripts a medida en Python "
            "e integración nativa con CRM."
        ),
        answer=(
            "En Script9 hacemos LeadFlow 360 (captura y agendado de leads), un agente de ventas "
            "(AI SDR) para web y WhatsApp, scripts a medida en Python (scraping, limpieza de datos, "
            "documentos) e integración nativa con tu CRM."
        ),
        keywords=("servicios", "catalogo", "leadflow", "ai sdr", "scripts"),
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
            "El sistema captura el lead, lo cualifica contra tu cliente ideal y agenda la reunión "
            "en tu calendario."
        ),
        answer=(
            "Funciona en tres pasos: captura el lead en cuanto llega, lo enriquece y lo filtra "
            "contra tu cliente ideal, y agenda la reunión directamente en tu calendario. "
            "Tu equipo solo ve lo importante."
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
        contexto="Oferta estrella LeadFlow 360.",
        text=(
            "LeadFlow 360 es el sistema llave en mano: captura, enriquecimiento, enrutamiento "
            "y agendado de leads en menos de 2 minutos."
        ),
        answer=(
            "LeadFlow 360 es un sistema llave en mano que intercepta los leads de tu negocio, "
            "cualifica su perfil, los enruta al comercial adecuado y agenda la reunión en menos "
            "de 2 minutos, sincronizado con tu CRM."
        ),
        keywords=("leadflow", "leadflow 360", "sistema", "llave en mano"),
        terms=("que es leadflow", "sistema de captacion", "agendado"),
        example_queries=("¿Qué es LeadFlow 360?", "¿Qué incluye el sistema?"),
        source="propia",
    ),
    KbPassage(
        id="DAT-05",
        tipo="dato_cliente",
        etapa="qualify",
        idioma="es-ES",
        vigencia="2026-11-30",
        contexto="Agente de ventas (AI SDR).",
        text=(
            "El AI SDR es un agente de ventas que se instala en tu web y WhatsApp, cualifica "
            "a cada visitante y agenda citas en tu calendario."
        ),
        answer=(
            "El AI SDR es un agente de ventas que se instala en tu web y WhatsApp. Interactúa "
            "con cada visitante, identifica su necesidad, lo cualifica y agenda una cita "
            "directamente en tu calendario."
        ),
        keywords=("ai sdr", "sdr", "agente de ventas", "lead bot", "whatsapp"),
        terms=("agente de ventas", "ai sdr", "lead bot"),
        example_queries=("¿Qué es el AI SDR?", "¿Tenéis un agente de ventas?"),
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
            "Se integra con tu CRM actual (HubSpot, Salesforce, Pipedrive, Supabase) sin que "
            "cambies de herramientas, con datos cifrados y cumplimiento GDPR."
        ),
        answer=(
            "Nos integramos con tu CRM actual (HubSpot, Salesforce, Pipedrive o bases de datos "
            "SQL/Supabase) sin que cambies de herramientas. Tus datos van cifrados y cumplimos "
            "GDPR; no usamos tus datos para entrenar modelos públicos."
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
            "Implementación en 4 semanas (auditoría, desarrollo, integración y puesta en producción) "
            "y diagnóstico gratuito de 15 minutos."
        ),
        answer=(
            "La implementación es en 4 semanas: auditoría y mapeo, desarrollo, integración con tu "
            "CRM y calendarios, y puesta en producción. Empezamos con un diagnóstico gratuito de "
            "15 minutos para ver por dónde se te escapan los leads."
        ),
        keywords=("implementacion", "proceso", "diagnostico", "4 semanas", "plazos"),
        terms=("cuanto tarda", "implementacion", "diagnostico", "plazo"),
        example_queries=("¿Cuánto tarda la implementación?", "¿Cómo empezamos?"),
        source="propia",
    ),
)
