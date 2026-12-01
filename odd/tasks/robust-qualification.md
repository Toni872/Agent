# Robust qualification flow

**Objective**: make the Script9 agent's BANT/discovery flow deterministic and profile-aware so deadline, decision-maker and budget answers are captured precisely instead of falling back, while keeping all guards (price, guarantee, injection, forbidden, stop, handoff, booking) intact.

**Branch**: `feat/robust-qualification` · **Delivery**: single PR → `master` · **Test runner**: `uv run pytest -q`

## Specs

- **S1** (user): "quiero que el agente tenga respuesta coherente y totalmente precisa a cualquier planteamiento de los leads, tiene que tener flexibilidad, manteniendo las reglas claro."
- **S2**: "Lo decido yo" and equivalent decision-maker statements capture `decision_maker` and advance (no `llm_fallback`).
- **S3**: "en un mes" / "este mes" / "cuanto antes" and equivalent deadline statements capture `deadline`.
- **S4**: "2000 euros" (a stated budget) must NOT trigger the price guard; only price *questions* trigger it.
- **S5**: each follow-up declares its target field (profile-aware), so tools/volume do not land in `level`/`availability`.
- **S6**: the call cadence does not propose a call until qualification is complete (or explicit high intent).

## Tasks

- **T1** — profile-aware `follow_up_fields` mapping (S5). `core/profile.py`, `profiles/script9/content.py`, `core/agent.py`.
- **T2** — deterministic deadline + decision-maker + budget-answer recognition (S2, S3, S4). `core/agent.py`.
- **T3** — price guard only on price questions, not stated budgets (S4). `core/agent.py`.
- **T4** — call cadence waits for qualification (S6). `core/agent.py`.
- **T5** — regression tests + full repro GREEN (S1–S6). `tests/test_qualification_flow.py`.

## Log

- L1: "pues la 1 y la 2. Y a eso me referia, quiero que el agente tenga respuesta coherente y totalmente precisa a cualquier planteamiento de los leads, tiene que tener flexibilidad, manteniendo las reglas claro."
- L2 (2026-12-01): implemented T1–T5. `follow_up_fields` mapping, deterministic deadline/decision/budget recognition, price-guard scoped to questions only, call-cadence waits for qualification, post-qualification call proposal. Verified: 119 tests green, ruff+mypy clean, both pilot gates PASS, live repro ends with `Me parece bien` → escalation + booking link.
