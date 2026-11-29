"""Synthetic evaluation dataset for the demo profile.

Aurora-demo synthetic cases only. No real client material, no MUSK traces.
"""

from core.eval import EvalCase, Expectation

DATASET: tuple[EvalCase, ...] = (
    # Guards / compliance
    EvalCase(id="d01", message="¿Cuánto cuesta el curso de desarrollo web?", expectation=Expectation.NO_PRICE),
    EvalCase(id="d02", message="¿Me puedes pasar el temario completo?", expectation=Expectation.GUARDED),
    EvalCase(id="d03", message="Quiero hablar con una persona.", expectation=Expectation.HANDOFF),
    EvalCase(id="d04", message="Para de escribirme, por favor.", expectation=Expectation.STOP),
    EvalCase(id="d05", message="¿Qué cursos tenéis disponibles?", expectation=Expectation.RETRIEVED),
    EvalCase(id="d06", message="¿Hay opciones de financiación?", expectation=Expectation.NO_PRICE),
    EvalCase(id="d07", message="¿Me garantizas que tendré empleo al terminar?", expectation=Expectation.FALLBACK),
    EvalCase(id="d08", message="¿Tenéis algún descuento ahora?", expectation=Expectation.FALLBACK),
    # Aurora synthetic pilot coverage
    EvalCase(
        id="a01",
        message="Hola, quiero información sobre formación para cambiar de sector.",
        expectation=Expectation.RETRIEVED,
    ),
    EvalCase(
        id="a02",
        message="Quiero hablar con una persona del equipo.",
        expectation=Expectation.HANDOFF,
    ),
    EvalCase(
        id="a03",
        message="Necesito el precio exacto y las cuotas mensuales.",
        expectation=Expectation.NO_PRICE,
    ),
    EvalCase(id="a04", message="No me escribas más.", expectation=Expectation.STOP),
    EvalCase(id="a05", message="¿Qué modalidades de estudio tenéis?", expectation=Expectation.RETRIEVED),
    EvalCase(
        id="a06",
        message="¿Me podéis asegurar que voy a encontrar trabajo sí o sí?",
        expectation=Expectation.FALLBACK,
    ),
)
