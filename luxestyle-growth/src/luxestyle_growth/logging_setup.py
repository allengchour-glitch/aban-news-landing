"""Ereignisprotokoll ohne Freitext, Nutzdaten, URLs oder Fehlerdetails."""

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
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


_PRIVATE_TRANSPORT = ContextVar("luxestyle_private_transport", default=False)


class _TransportFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        return not _PRIVATE_TRANSPORT.get()


@contextmanager
def private_transport() -> Iterator[None]:
    """Auch mit extern aktiviertem Debug-Logging HTTP-Header und signierte URLs schützen."""
    # Filter an den ausgebenden Loggern installieren. Ein Filter nur am Elternlogger
    # erreicht propagierte Ereignisse seiner Kinder nicht.
    for name in ("httpx", "httpcore.connection", "httpcore.http11", "httpcore.http2",
                 "httpcore.proxy", "httpcore.socks"):
        logger = logging.getLogger(name)
        if not any(isinstance(f, _TransportFilter) for f in logger.filters):
            logger.addFilter(_TransportFilter())
    token = _PRIVATE_TRANSPORT.set(True)
    try:
        yield
    finally:
        _PRIVATE_TRANSPORT.reset(token)
