"""Verbindliche Shopdaten und lokal einstellbare Kennzahlen."""

import os
from decimal import Decimal
from typing import ClassVar, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, ValidationError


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

    @classmethod
    def from_env(cls) -> Self:
        try:
            return cls.model_validate({"min_marge": os.environ.get("MIN_MARGE", "0.00")})
        except ValidationError:
            raise ValueError("MIN_MARGE muss eine Dezimalzahl ab 0 und unter 1 sein.") from None


def delivery_window(country: str, swiss_stock: bool) -> str:
    if country == "LI":
        return "15–45 Tage"
    if country == "CH":
        return "1–2 Werktage" if swiss_stock else "7–20 Werktage"
    raise ValueError("Lieferung nur in die Schweiz und nach Liechtenstein.")
