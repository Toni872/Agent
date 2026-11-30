"""Profile-level hard rules for the Script9 profile.

These add to (never replace) the global forbidden-topic patterns in the core.
Regex, matched case-insensitively.
"""

SCRIPT9_FORBIDDEN_TOPICS: tuple[str, ...] = (
    r"descuento",
    r"promoci[óo]n(?:es)?",
    r"revender|white ?label|marca blanca",
)
