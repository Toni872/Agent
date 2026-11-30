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
            "Script9 es el agente comercial 360 para pymes B2B: capta cada lead por WhatsApp "
            "y web, lo cualifica y agenda la reunión en tu CRM."
        ),
        answer=(
            "Script9 es el agente comercial 360 para pymes B2B. Capta cada lead por WhatsApp y web, "
            "lo cualifica con tu cliente ideal y agenda la reunión directamente en tu CRM, en tu tono "
            "y sin que cambies de herramientas."
        ),
        keywords=("script9", "agente comercial", "pymes", "b2b", "whatsapp"),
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
            "Agente Comercial 360 en WhatsApp y web: capta, cualifica y agenda; motor de datos "
            "en Python e integración nativa con CRM."
        ),
        answer=(
            "En Script9 ponemos un agente comercial 360 en tu WhatsApp y tu web: capta cada lead, "
            "lo cualifica con tu cliente ideal y agenda la reunión en tu CRM. Debajo hay un motor "
            "de datos (scripts en Python para scraping, limpieza y documentos) y una integración "
            "nativa con tu CRM."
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
        contexto="Agente Comercial 360 (oferta estrella).",
        text=(
            "El Agente Comercial 360 capta cada lead por WhatsApp y web, lo cualifica con tu "
            "cliente ideal y agenda la reunión en tu CRM."
        ),
        answer=(
            "El Agente Comercial 360 capta cada lead por WhatsApp y web, lo cualifica con tu cliente "
            "ideal y agenda la reunión directamente en tu CRM. Tú cierras; el agente te pone la cita."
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
        contexto="Canales del Agente Comercial 360 (web y WhatsApp).",
        text=(
            "El Agente Comercial 360 habla con tus leads en WhatsApp y en tu web: cualifica "
            "a cada visitante y agenda citas en tu calendario."
        ),
        answer=(
            "El Agente Comercial 360 habla con tus leads en WhatsApp y en tu web. Interactúa "
            "con cada visitante, identifica su necesidad, lo cualifica y agenda una cita "
            "directamente en tu calendario."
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
