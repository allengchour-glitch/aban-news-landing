from datetime import date, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from luxestyle_growth.analyse.kennzahlen import Kpi, kpi_summary, measurement_issue
from luxestyle_growth.config import Settings
from luxestyle_growth.daten import FunnelBasis, load_snapshot


@pytest.mark.parametrize(
    ("value", "color"),
    [
        (None, "unbekannt"),
        ("0", "rot"),
        ("0.07999", "rot"),
        ("0.08", "gelb"),
        ("0.09999", "gelb"),
        ("0.1", "grün"),
        ("0.15", "grün"),
    ],
)
def test_target_boundaries(value: str | None, color: str) -> None:
    result = Kpi("kpi", "Testziel", Decimal(value) if value else None, Decimal("0.1"), "%", "Test")
    assert result.color == color
    assert result.target_display == "10.0 %"
    assert result.display == ("unbekannt" if value is None else f"{Decimal(value) * 100:.1f} %")


def test_configurable_chf_and_rates(monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in {
        "ZIEL_KONVERSIONSRATE": "0.025",
        "ZIEL_WARENKORBWERT": "19.90",
        "ZIEL_OPTIN_RATE": "0.03",
        "ZIEL_WIEDERKAUFQUOTE": "0.35",
    }.items():
        monkeypatch.setenv(name, value)
    settings = Settings.from_env()
    assert settings.conversion_target == Decimal("0.025")
    assert settings.aov_target == Decimal("19.90")
    assert settings.optin_target == Decimal("0.03")
    assert settings.repeat_target == Decimal("0.35")
    for invalid in ("0", "NaN", "1.5"):
        monkeypatch.setenv("ZIEL_KONVERSIONSRATE", invalid)
        with pytest.raises(ValueError, match="ZIEL_KONVERSIONSRATE"):
            Settings.from_env()


def test_metrics_share_cohort_and_order_period() -> None:
    data = load_snapshot()
    start = data.as_of - timedelta(days=6)
    weekly = {k.key: k for k in kpi_summary(data, Settings(), start)}
    assert weekly["conversion"].value == Decimal(data.funnel["purchases"]) / data.funnel["visitors"]
    assert weekly["optin"].value == Decimal(29) / 190
    assert weekly["aov"].display == "CHF 43.00"
    assert weekly["repeat"].value == Decimal(2) / 5
    assert "5 zuordenbaren Kunden" in weekly["repeat"].basis
    all_periods = {k.key: k for k in kpi_summary(data, Settings())}
    assert all_periods["aov"].value != weekly["aov"].value
    assert all_periods["repeat"] == weekly["repeat"]
    with pytest.raises(ValueError):
        kpi_summary(data, Settings(), data.as_of + timedelta(days=1))
    unavailable = {k.key: k.value for k in kpi_summary(data, Settings(), start - timedelta(days=1))}
    assert unavailable["optin"] is None


def test_missing_counts_evidence_and_invalid_cohorts() -> None:
    data = load_snapshot()
    assert data.funnel_basis is not None
    for field in ("consent_only", "unique_visitors", "same_cohort"):
        base = data.funnel_basis.model_copy(update={field: False})
        assert measurement_issue(data.model_copy(update={"funnel_basis": base}), None)
    assert measurement_issue(data.model_copy(update={"funnel_basis": None}), None)
    for counts in (
        {"visitors": 0, "purchases": 1},
        {"purchases": 3, "repeat": 4},
        {"visitors": 20, "optins": 2, "purchases": 3},
    ):
        assert measurement_issue(data.model_copy(update={"funnel": counts}), None)
    for counts in (
        {"visitors": None, "optins": 2},
        {"visitors": 0, "optins": 0},
        {"visitors": 10, "optins": None},
    ):
        values = kpi_summary(data.model_copy(update={"funnel": counts}), Settings())
        assert values[2].color == "unbekannt"
    counts = {"visitors": 10, "optins": 0}
    assert kpi_summary(data.model_copy(update={"funnel": counts}), Settings())[2].display == "0.0 %"


def test_period_validation() -> None:
    data = load_snapshot()
    assert data.funnel_basis is not None
    proof = data.funnel_basis.model_dump()
    with pytest.raises(ValidationError):
        FunnelBasis.model_validate(proof | {"start": data.as_of + timedelta(days=1)})
    for change in (
        {"metrics_start": date(2100, 1, 1)},
        {"funnel_basis": proof | {"end": date(2100, 1, 1)}},
    ):
        with pytest.raises(ValidationError):
            type(data).model_validate(data.model_dump() | change)
