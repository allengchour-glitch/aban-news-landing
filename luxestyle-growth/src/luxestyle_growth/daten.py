"""Datenvertrag für anonyme Beispieldaten und private lokale Auswertungen."""

from __future__ import annotations

import re
import sqlite3
from contextlib import closing
from datetime import date
from decimal import Decimal
from importlib.resources import files
from ipaddress import ip_address
from pathlib import Path
from typing import Annotated, Literal, Self
from urllib.parse import parse_qsl, unquote, urlencode, urlsplit

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    ValidationError,
    field_validator,
    model_validator,
)

Money = Annotated[Decimal, Field(ge=0, allow_inf_nan=False, decimal_places=2)]
Slug = Annotated[str, Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=160)]
Key = Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]+$", max_length=160)]
NonEmpty = Annotated[str, Field(min_length=1, max_length=1500)]
Country = Annotated[str, Field(pattern=r"^[A-Z]{2}$")]
Count = Annotated[int, Field(ge=0, strict=True)]
UTM_KEYS = frozenset({"utm_source", "utm_medium", "utm_campaign", "utm_content"})


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True, str_strip_whitespace=True)


class Product(Record):
    """Ein Artikel in einer konkreten Ausführung. Preise und Stückkosten sind CHF."""

    id: Key
    variant_id: Key
    handle: Slug
    title: NonEmpty
    category: NonEmpty
    sku: str
    description: str | None = None
    tags: list[str] = Field(default_factory=list)
    active: StrictBool = False
    available: StrictBool | None = None
    tracked: StrictBool | None = None
    inventory_policy: Literal["deny", "continue"] | None = None
    stock: int | None = None
    image_url: str | None = None
    image_evidence: Key | None = None
    warehouse_evidence: Key | None = None
    ships_to: list[Country] = Field(default_factory=list)
    feed_targets: list[Literal["google", "microsoft", "tiktok"]] = Field(default_factory=list)
    price: Money
    cost: Money | None = None
    condition: Literal["new", "refurbished", "used"] | None = None
    supplier_in_stock: StrictBool | None = None
    gtin: str | None = None
    brand: str | None = None
    mpn: str | None = None
    identifiers_unassigned: StrictBool = False
    personalized: StrictBool = False
    is_gift_card: StrictBool = False

    @field_validator("image_url")
    @classmethod
    def validate_image(cls, value: str | None) -> str | None:
        if value is None:
            return None
        parts = urlsplit(value)
        if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
            raise ValueError("Ein Produktbild benötigt eine öffentliche HTTPS-Adresse.")
        host = parts.hostname.rstrip(".").lower()
        if "." not in host or host.endswith((".localhost", ".local", ".internal")):
            raise ValueError("Das Produktbild benötigt einen öffentlichen Domainnamen.")
        try:
            address = ip_address(host)
        except ValueError:
            address = None
        if address is not None and not address.is_global:
            raise ValueError("Private Netzadressen sind keine öffentlichen Bildquellen.")
        if parts.fragment or parts.port not in (None, 443) or "@" in unquote(parts.path):
            raise ValueError("Ungeeignete öffentliche Bildadresse.")
        # Signierte, verfolgte und personenbezogene URLs gehören nie in einen Export.
        # Öffentliche Shopify-CDN-Varianten dürfen nur dokumentierte Transformwerte tragen.
        image_parameters = {
            "v": r"[0-9]{1,20}", "width": r"[1-9][0-9]{0,3}",
            "height": r"[1-9][0-9]{0,3}", "scale": r"[1-3]",
            "crop": r"top|center|bottom|left|right", "format": r"jpg|jpeg|png|webp|avif|pjpg",
        }
        for key, parameter in parse_qsl(parts.query, strict_parsing=True, keep_blank_values=True):
            pattern = image_parameters.get(key)
            if pattern is None or not re.fullmatch(pattern, parameter):
                raise ValueError("Private oder unbekannte Parameter in der Bildadresse.")
        return value

    @property
    def url(self) -> str:
        return (
            f"https://luxestyle.ch/products/{self.handle}?{urlencode({'variant': self.variant_id})}"
        )

    @property
    def is_ch_stock(self) -> bool:
        return (
            bool(self.warehouse_evidence)
            or self.sku.casefold().startswith("fortura-")
            or any(tag.casefold() in {"fortura", "ch-lager"} for tag in self.tags)
        )

    @property
    def image_checked(self) -> bool:
        return bool(self.image_url and self.image_evidence)

    @property
    def deliverable(self) -> bool:
        if not self.active or self.available is not True or not self.ships_to:
            return False
        if not set(self.ships_to).issubset({"CH", "LI"}):
            return False
        if self.tracked is False:
            return True
        if self.tracked is None or self.inventory_policy is None:
            return False
        return self.inventory_policy == "continue" or (self.stock is not None and self.stock > 0)


class Consent(Record):
    double_opt_in: StrictBool = False
    confirmed_at: AwareDatetime | None = None
    source: Key | None = None
    opted_out: StrictBool = False

    @property
    def valid(self) -> bool:
        return self.double_opt_in and bool(self.confirmed_at and self.source) and not self.opted_out

    def valid_at(self, day: date) -> bool:
        return self.valid and self.confirmed_at is not None and self.confirmed_at.date() <= day


class Line(Record):
    variant_id: Key
    quantity: Annotated[int, Field(gt=0, strict=True)]
    unit_price: Money
    unit_cost: Money | None = None


class Order(Record):
    id: Key
    customer_key: Key | None = None
    created_at: AwareDatetime
    delivered_at: date | None = None
    country: Country
    currency: Annotated[str, Field(pattern=r"^[A-Z]{3}$")] = "CHF"
    paid: StrictBool = False
    test: StrictBool = False
    cancelled: StrictBool = False
    discount: Money = Decimal(0)
    refund: Money = Decimal(0)
    lines: list[Line] = Field(min_length=1)
    marketing_consent: Consent = Field(default_factory=Consent)
    tracking_consent: StrictBool = False
    landing_path: str | None = None
    referrer: str | None = None

    @field_validator("landing_path")
    @classmethod
    def clean_landing(cls, value: str | None) -> str | None:
        if not value:
            return None
        parts = urlsplit(value)
        if parts.netloc and (parts.hostname != "luxestyle.ch" or parts.scheme != "https"):
            raise ValueError("Eine Landingpage muss zu LuxeStyle gehören.")
        if not re.fullmatch(r"/(?:[A-Za-z0-9/_-]*)", parts.path):
            raise ValueError("Ungültiger Landingpage-Pfad.")
        pairs = [
            (key, term)
            for key, term in parse_qsl(parts.query)
            if key in UTM_KEYS and re.fullmatch(r"[\w-]{1,120}", term, flags=re.ASCII)
        ]
        return parts.path + ("?" + urlencode(pairs) if pairs else "")

    @field_validator("referrer")
    @classmethod
    def clean_referrer(cls, value: str | None) -> str | None:
        if not value:
            return None
        parsed = urlsplit(value if "://" in value else "//" + value)
        host = parsed.hostname or ""
        if parsed.username or parsed.password or not re.fullmatch(r"[a-z0-9.-]+", host):
            raise ValueError("Referrer benötigt einen öffentlichen Hostnamen.")
        return host

    @model_validator(mode="after")
    def check_order(self) -> Self:
        if self.delivered_at is not None and self.delivered_at < self.created_at.date():
            raise ValueError("Zustellung liegt vor der Bestellung.")
        if not self.tracking_consent:
            self.landing_path = self.referrer = None
        return self

    @property
    def net_total(self) -> Decimal:
        gross = sum((item.quantity * item.unit_price for item in self.lines), Decimal(0))
        return max(Decimal(0), gross - self.discount - self.refund)

    @property
    def qualifies(self) -> bool:
        return (
            self.paid
            and not self.test
            and not self.cancelled
            and self.currency == "CHF"
            and self.country in {"CH", "LI"}
            and self.net_total > 0
        )


class FunnelBasis(Record):
    """Messbeleg für aggregierte Trichterdaten in der Zeitzone Europe/Zurich."""

    start: date
    end: date
    source: Key
    consent_only: StrictBool
    unique_visitors: StrictBool
    same_cohort: StrictBool
    sequential: StrictBool = False

    @model_validator(mode="after")
    def ordered_period(self) -> Self:
        if self.start > self.end:
            raise ValueError("Start der Trichtermessung liegt nach ihrem Ende.")
        return self


class Snapshot(Record):
    history_complete: StrictBool = False
    as_of: date
    is_fixture: StrictBool = False
    products: list[Product] = Field(default_factory=list)
    orders: list[Order] = Field(default_factory=list)
    collections: dict[Slug, list[Slug]] = Field(default_factory=dict)
    sitemap: list[str] = Field(default_factory=list)
    metrics_start: date | None = None
    funnel_basis: FunnelBasis | None = None
    funnel: dict[Key, Count | None] = Field(default_factory=dict)
    costs: dict[Key, Money | None] = Field(default_factory=dict)
    content_consent_only: StrictBool = False
    content_views: dict[str, Count] = Field(default_factory=dict)

    @model_validator(mode="after")
    def unique_records(self) -> Self:
        if self.metrics_start is not None and self.metrics_start > self.as_of:
            raise ValueError("Start der Kennzahlen liegt nach dem Stichtag.")
        if self.funnel_basis is not None and self.funnel_basis.end > self.as_of:
            raise ValueError("Trichterzeitraum liegt nach dem Stichtag.")
        if len({p.variant_id for p in self.products}) != len(self.products):
            raise ValueError("Varianten-ID ist im Datenstand doppelt.")
        if len({o.id for o in self.orders}) != len(self.orders):
            raise ValueError("Bestell-ID ist im Datenstand doppelt.")
        if any(o.created_at.date() > self.as_of for o in self.orders):
            raise ValueError("Bestellung liegt nach dem Stichtag.")
        for path in (*self.sitemap, *self.content_views):
            if not re.fullmatch(r"/(?:[a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]*", path):
                raise ValueError("Inhaltsstatistik und Sitemap benötigen relative Shop-Pfade.")
        return self


def _private_payload(path: Path) -> str:
    """Öffnet einen vorhandenen Snapshot schreibgeschützt, ohne Protokolldaten."""
    uri = path.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        rows = db.execute("SELECT payload FROM growth_snapshot LIMIT 2").fetchall()
    if len(rows) != 1 or not isinstance(rows[0][0], str):
        raise ValueError("SQLite benötigt genau einen Datenstand in growth_snapshot(payload).")
    return rows[0][0]


def load_snapshot(path: Path | None = None) -> Snapshot:
    """Lädt integrierte Beispieldaten, explizite Test-JSON oder eine lokale SQLite."""
    try:
        if path is None:
            raw = files("luxestyle_growth").joinpath("fixtures", "katalog.json").read_text("utf-8")
        elif path.suffix.lower() == ".json":
            raw = path.read_text(encoding="utf-8")
        elif path.suffix.lower() in {".sqlite", ".sqlite3", ".db"}:
            raw = _private_payload(path)
        else:
            raise ValueError("Erwartet werden Test-JSON oder eine lokale SQLite-Datei.")
        if re.search(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}", raw):
            raise ValueError("Der Datenstand enthält eine E-Mail-Adresse.")
        data = Snapshot.model_validate_json(raw)
        if (path is None or path.suffix.lower() == ".json") and not data.is_fixture:
            raise ValueError(
                "JSON-Dateien sind ausschliesslich für synthetische Fixtures bestimmt."
            )
        return data
    except (OSError, sqlite3.Error, ValidationError, UnicodeError):
        raise ValueError("Datenstand unlesbar oder Datenvertrag verletzt.") from None
