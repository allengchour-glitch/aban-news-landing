"""Gemeinsame Konvention für belegbare, anonyme Kampagnenlinks."""

import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

FIELDS = ("utm_source", "utm_medium", "utm_campaign", "utm_content")
SLUG = re.compile(r"[a-z0-9][a-z0-9_-]{0,119}")


def campaign_url(url: str, *, source: str, medium: str, campaign: str, content: str) -> str:
    """Interne HTTPS-Ziele und geprüfte Kampagnenkennungen zusammensetzen."""
    parts = urlsplit(url)
    values = (source, medium, campaign, content)
    if (parts.scheme, parts.netloc) != ("https", "luxestyle.ch"):
        raise ValueError("Kampagnenlinks benötigen eine LuxeStyle-Adresse.")
    if not all(SLUG.fullmatch(value) for value in values):
        raise ValueError("UTM-Werte müssen anonyme Kleinbuchstaben-Kennungen sein.")
    query = [(k, v) for k, v in parse_qsl(parts.query) if k not in FIELDS]
    query.extend(zip(FIELDS, values, strict=True))
    return urlunsplit(parts._replace(path=parts.path or "/", query=urlencode(query)))
