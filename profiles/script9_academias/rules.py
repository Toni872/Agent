"""Reglas del perfil Script9 academias."""

SCRIPT9_FORBIDDEN_TOPICS: tuple[str, ...] = (
    r"garant(iza|izamos|izar).*(plaza|aprobado|nota|empleo|trabajo)",
    r"descuento\s+garantizado",
    r"beca\s+garantizada",
)
