"""Verbindliche Shopdaten und lokal einstellbare Kennzahlen."""

import os
from decimal import Decimal
from typing import Annotated, ClassVar, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, ValidationError

RateTarget = Annotated[Decimal, Field(gt=0, le=1, allow_inf_nan=False)]
ENV_FIELDS = {
    "MIN_MARGE": "min_marge",
    "ZIEL_KONVERSIONSRATE": "conversion_target",
    "ZIEL_WARENKORBWERT": "aov_target",
    "ZIEL_OPTIN_RATE": "optin_target",
    "ZIEL_WIEDERKAUFQUOTE": "repeat_target",
}


class Settings(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", hide_input_in_errors=True)

    shop: Literal["luxestyle-ch"] = "luxestyle-ch"
    domain: Literal["luxestyle.ch"] = "luxestyle.ch"
    locale: Literal["de-CH"] = "de-CH"
    currency: Literal["CHF"] = "CHF"
    countries: tuple[Literal["CH"], Literal["LI"]] = ("CH", "LI")
    contact: ClassVar[str] = "info@luxestyle.ch"
    owner: ClassVar[str] = "Alleng Chour, 3123 Belp"
    return_days: ClassVar[int] = 30
    min_marge: Decimal = Field(default=Decimal("0.00"), ge=0, lt=1, allow_inf_nan=False)

    conversion_target: RateTarget = Decimal("0.02")
    aov_target: Decimal = Field(default=Decimal(50), gt=0, allow_inf_nan=False)
    optin_target: RateTarget = Decimal("0.05")
    repeat_target: RateTarget = Decimal("0.20")

    @classmethod
    def from_env(cls) -> Self:
        values = {
            field: os.environ[name] for name, field in ENV_FIELDS.items() if name in os.environ
        }
        try:
            return cls.model_validate(values)
        except ValidationError as exc:
            invalid = {entry["loc"][0] for entry in exc.errors(include_input=False) if entry["loc"]}
            keys = ", ".join(name for name, field in ENV_FIELDS.items() if field in invalid)
            raise ValueError(f"Ungültiger Zahlenwert in {keys}.") from None


def delivery_window(country: str, swiss_stock: bool) -> str:
    if country == "LI":
        return "15–45 Tage"
    if country == "CH":
        return "1–2 Werktage" if swiss_stock else "7–20 Werktage"
    raise ValueError("Lieferung nur in die Schweiz und nach Liechtenstein.")
