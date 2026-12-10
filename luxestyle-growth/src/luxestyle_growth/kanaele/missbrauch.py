"""Private Vergleiche für den Betreiber. Eingaben bleiben im Arbeitsspeicher."""

import re
import unicodedata


def _email(value: str | None) -> str | None:
    if not value:
        return None
    address = unicodedata.normalize("NFKC", value).strip().casefold()
    if not re.fullmatch(r"[^@\s]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+", address):
        return None
    local, domain = address.split("@")
    # Plus-Varianten vorsichtig demselben Kontakt zuordnen.
    local = local.partition("+")[0]
    if domain in {"gmail.com", "googlemail.com"}:
        local = local.replace(".", "")
        domain = "gmail.com"
    if not local:
        return None
    return f"{local}@{domain}"


def _address(value: str | None) -> str | None:
    if not value:
        return None
    text = unicodedata.normalize("NFKC", value).casefold()
    text = text.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    text = re.sub(r"str\b\.?", "strasse", text)
    text = re.sub(r"\b(schweiz|suisse|svizzera|switzerland)\b", "ch", text)
    text = re.sub(r"\bliechtenstein\b", "li", text)
    # Das Programm unterstützt nur CH/LI. Optionale Länderkürzel am Ende neutralisieren.
    text = re.sub(r"\b(?:ch|li)\s*$", "", text)
    if not re.search(r"[a-z]", text) or not re.search(r"\d", text):
        return None
    return re.sub(r"[^a-z0-9]", "", text) or None


def referral_allowed(
    ref_email: str | None,
    new_email: str | None,
    ref_address: str | None,
    new_address: str | None,
) -> bool:
    """Gleiche oder unvollständige Kontaktnachweise benötigen manuelle Prüfung."""
    first, second = _email(ref_email), _email(new_email)
    home, destination = _address(ref_address), _address(new_address)
    return bool(
        first and second and home and destination and first != second and home != destination
    )
