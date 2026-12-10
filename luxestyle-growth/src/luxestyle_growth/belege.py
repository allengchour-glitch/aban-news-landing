"""Negativliste für belegbare Aussagen in redaktionellen Entwürfen."""

import re

UNBELEGTE_AUSSAGE = re.compile(
    r"Swiss[ -]?made|hergestellt in der Schweiz|heilt|Heilversprechen|klinisch bewiesen|"
    r"nur noch \d+|garantierter Erfolg|garantiert wirksam|fünf Sterne|"
    r"\b5[ -]Sterne\b|Fake-Countdown|Nr\.\s*1\b",
    re.IGNORECASE,
)
