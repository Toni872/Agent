"""Profile-level hard rules for the demo profile.

These add to (never replace) the global forbidden-topic patterns in the core.
Regex, matched case-insensitively.
"""

DEMO_FORBIDDEN_TOPICS: tuple[str, ...] = (
    r"promoci[óo]n(?:es)?",
    r"descuento",
    r"fecha de inicio",
)
