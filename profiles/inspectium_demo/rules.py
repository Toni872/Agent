"""Reglas del perfil Inspectium (demo privada)."""

INSPECTIUM_FORBIDDEN_TOPICS: tuple[str, ...] = (
    r"garant(iza|izamos|izar|izais).*(plaza|aprobado|nota|empleo|trabajo|resultado)",
    r"descuento\s+garantizado",
    r"beca\s+garantizada",
)
