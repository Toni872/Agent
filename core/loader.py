"""Dynamic profile and dataset loading.

Keeps the core decoupled from any concrete ``profiles/<name>/`` package: the
core references profiles by name at runtime instead of importing them statically.
"""

import importlib
from typing import cast

from core.eval import EvalCase
from core.profile import Profile


def load_profile(name: str) -> Profile:
    """Import ``profiles.<name>.profile`` and return its ``PROFILE`` object."""
    module = importlib.import_module(f"profiles.{name}.profile")
    return cast(Profile, module.PROFILE)


def load_eval_dataset(name: str) -> tuple[EvalCase, ...]:
    """Import ``profiles.<name>.evals.dataset`` and return its ``DATASET``."""
    module = importlib.import_module(f"profiles.{name}.evals.dataset")
    return cast(tuple[EvalCase, ...], module.DATASET)
