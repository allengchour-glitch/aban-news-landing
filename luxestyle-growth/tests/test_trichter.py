from datetime import timedelta
from decimal import Decimal

from luxestyle_growth.analyse.kennzahlen import Kpi, funnel_summary, kpi_score
from luxestyle_growth.daten import load_snapshot


def test_same_visitor_cohort_and_week() -> None:
    data = load_snapshot()
    summary = funnel_summary(data)
    assert summary.reliable
    assert "2026-12-04 bis 2026-12-10" in summary.basis
    assert "Europe/Zurich" in summary.basis
    assert [s.label for s in summary.stages] == [
        "Besucher",
        "Opt-in",
        "Warenkorb",
        "Kauf",
        "Wiederkauf",
    ]
    visitors, optins, carts, paid, repeat = summary.stages
    assert visitors.count == 190 and visitors.step_rate is None
    assert visitors.visitor_rate == 1
    assert optins.step_rate == Decimal(29) / 190
    assert carts.visitor_rate == Decimal(17) / 190 and carts.step_rate == Decimal(17) / 29
    assert paid.step_rate == Decimal(1) / 17
    assert repeat.count == 0 and repeat.step_rate == 0


def test_independent_events_do_not_imply_progression() -> None:
    data = load_snapshot()
    assert data.funnel_basis
    proof = data.funnel_basis.model_copy(update={"sequential": False})
    data = data.model_copy(
        update={"funnel_basis": proof, "funnel": {"visitors": 10, "carts": 7, "optins": 2}}
    )
    summary = funnel_summary(data)
    assert summary.reliable and all(stage.step_rate is None for stage in summary.stages)
    assert summary.stages[2].visitor_rate == Decimal("0.7")


def test_missing_and_zero_are_distinct_and_no_bridging_gaps() -> None:
    data = load_snapshot().model_copy(
        update={"funnel": {"visitors": 30, "optins": None, "carts": 3, "purchases": 0, "repeat": 0}}
    )
    summary = funnel_summary(data)
    assert summary.stages[1].count is None
    assert summary.stages[2].step_rate is None
    assert summary.stages[3].count == 0 and summary.stages[3].step_rate == 0
    assert summary.stages[4].step_rate is None
    for invalid in (
        funnel_summary(data, data.as_of - timedelta(days=7)),
        funnel_summary(data.model_copy(update={"funnel_basis": None})),
        funnel_summary(data.model_copy(update={"funnel": {"visitors": 1, "optins": 2}})),
    ):
        assert not invalid.reliable
        assert all(s.count is None for s in invalid.stages)
        assert invalid.basis


def test_composite_score_excludes_missing_limits_overperformance_and_rounds() -> None:
    def k(value: Decimal | None) -> Kpi:
        return Kpi("key", "Label", value, Decimal(100), "CHF", "Test")

    assert kpi_score([]) == (None, 0)
    assert kpi_score([k(None)]) == (None, 0)
    assert kpi_score([k(Decimal(150)), k(Decimal(0)), k(None)]) == (50, 2)
    assert kpi_score([k(Decimal("12.5"))]) == (13, 1)
