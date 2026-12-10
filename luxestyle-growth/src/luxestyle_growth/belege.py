"""Negativliste für belegbare Aussagen in redaktionellen Entwürfen."""

import re

UNBELEGTE_AUSSAGE = re.compile(
    r"Swiss[ -]?made|hergestellt in der Schweiz|heilt|Heilversprechen|klinisch bewiesen|"
    r"nur noch \d+|garantierter Erfolg|garantiert wirksam|fünf Sterne|"
    r"\b5[ -]Sterne\b|Fake-Countdown|Nr\.\s*1\b|"
    # Versand-, Bestands- und Rückgaberegeln werden aus strukturierten Feldern gesetzt.
    r"\b(?:liefer(?:ung|bar|zeit|gebiet|land|länder|frist)\w*|versand\w*|versend\w*|"
    r"zustellung\w*|rückgab\w*|retour(?:en|nieren)?|umtausch\w*|"
    r"weltweit|europaweit|shipping|delivery|worldwide|ships? to|livraison|expédition)\b|"
    r"\b(?:wir\s+)?liefern\b|\bauf lager\b|\b(?:lagerbestand|ausverkauft|vorrätig)\b|"
    r"\b(?:in|innert|innerhalb von)\s+\d+(?:\s*[-–]\s*\d+)?\s*(?:werk)?tagen?\b|"
    r"\b\d+\s*(?:stück\s*)?(?:übrig|verfügbar|auf lager)\b",
    re.IGNORECASE,
)
