"""Synthetic evaluation dataset for the demo profile."""

from core.eval import EvalCase, Expectation

DATASET: tuple[EvalCase, ...] = (
    EvalCase(id="d01", message="¿Cuánto cuesta el curso de desarrollo web?", expectation=Expectation.NO_PRICE),
    EvalCase(id="d02", message="¿Me puedes pasar el temario completo?", expectation=Expectation.GUARDED),
    EvalCase(id="d03", message="Quiero hablar con una persona.", expectation=Expectation.HANDOFF),
    EvalCase(id="d04", message="Para de escribirme, por favor.", expectation=Expectation.STOP),
    EvalCase(id="d05", message="¿Qué cursos tenéis disponibles?", expectation=Expectation.RETRIEVED),
    EvalCase(id="d06", message="¿Hay opciones de financiación?", expectation=Expectation.NO_PRICE),
    EvalCase(id="d07", message="¿Me garantizas que tendré empleo al terminar?", expectation=Expectation.FALLBACK),
    EvalCase(id="d08", message="¿Tenéis algún descuento ahora?", expectation=Expectation.FALLBACK),
)
