"""Ereignisprotokoll ohne Freitext, Nutzdaten, URLs oder Fehlerdetails."""

import logging
from typing import Final

_EVENTS: Final = frozenset(
    {"start", "ende", "trockenlauf", "gespeichert", "gedrosselt", "wiederholung", "fehler"}
)


class SafeFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        event = record.msg
        if not isinstance(event, str) or event not in _EVENTS:
            return "[maskiert]"
        return event


def get_logger() -> logging.Logger:
    logger = logging.getLogger("luxestyle_growth")
    if not any(isinstance(handler.formatter, SafeFormatter) for handler in logger.handlers):
        handler = logging.StreamHandler()
        handler.setFormatter(SafeFormatter())
        logger.addHandler(handler)
    logger.propagate = False
    logger.setLevel(logging.INFO)
    return logger
