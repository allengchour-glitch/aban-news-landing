"""Gemeinsame Freigabegrenzen für lokale Schreibvorgänge und Shopify-Abfragen."""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Final

DEFAULT_MAX: Final = 250
PROTECTED_TAGS: Final = frozenset(
    {
        "fortura",
        "ch-lager",
        "set-bundle",
        "bild-ok",
        "printful_personalized_product",
        "pod-shirt",
        "fertig-shirt",
        "auto-entwurf-0926",
    }
)
_ALLOWED_OPERATIONS: Final = frozenset(
    {"shop_identity", "bulk_products", "bulk_orders", "bulk_status"}
)


class SafetyError(ValueError):
    """Der Vorgang verletzt eine fachliche oder technische Schutzgrenze."""


@dataclass(frozen=True)
class ApplyGate:
    apply: bool = False
    maximum: int = DEFAULT_MAX

    def __post_init__(self) -> None:
        if self.maximum < 1:
            raise SafetyError("--max muss mindestens 1 sein.")

    def authorize(self, count: int) -> None:
        """Vor dem ersten Schreibzugriff einmal über die gesamte Menge prüfen."""
        if not self.apply:
            raise SafetyError("Zum Schreiben ist --apply erforderlich.")
        if count < 0 or count > self.maximum:
            raise SafetyError("Die Elementzahl liegt ausserhalb der Laufgrenze.")


def protected_tags(tags: Iterable[str]) -> frozenset[str]:
    """Liefert Originalwerte für den exakten Vorher-Nachher-Vergleich."""
    return frozenset(tag for tag in tags if tag.strip().casefold() in PROTECTED_TAGS)


def assert_tags_unchanged(before: Iterable[str], after: Iterable[str]) -> None:
    if protected_tags(before) != protected_tags(after):
        raise SafetyError("Geschützte Tags müssen unverändert bleiben.")


def require_operation(name: str) -> None:
    if name not in _ALLOWED_OPERATIONS:
        raise SafetyError("Diese API-Operation ist nicht freigegeben.")
