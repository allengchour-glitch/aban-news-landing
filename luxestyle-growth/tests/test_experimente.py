from datetime import date, timedelta

import pytest
from pydantic import ValidationError
from typer.testing import CliRunner

from luxestyle_growth.analyse import experimente as ex
from luxestyle_growth.ausgabe import Plan
from luxestyle_growth.cli import app
from luxestyle_growth.undo import Journal, JournalError

START = date(2026, 12, 10)
END = date(2026, 12, 16)
AFTER = END + timedelta(days=1)


def trial():
    return ex.Trial(
        key="begriffe",
        hypothesis="Verbessert Begriff B die Opt-in-Quote?",
        a="Begriff A",
        b="Begriff B",
        metric="opt-in",
        minimum=100,
        start=START,
        end=END,
    )


def counts(a=20, b=40, n=200, through=END):
    return ex.Counts(visitors_a=n, events_a=a, visitors_b=n, events_b=b, through=through)


def save(journal: Journal, plan: Plan):
    return journal.apply(
        plan.files, state=plan.state, expected_state=plan.expected_state, count=plan.count
    )


def test_reference_z_interval_and_symmetry():
    result = ex.evaluate(trial(), counts(), AFTER)
    assert result.status.startswith("Variante B")
    # 20/200 gegen 40/200: gepoolte Quote 0.15, z = 2.800560168...
    assert result.p_value == pytest.approx(0.005101400, abs=1e-8)
    assert result.effect_pp == pytest.approx(10)
    lo, hi = result.interval_pp
    assert 2 < lo < 4
    assert 16 < hi < 18
    reverse = ex.evaluate(trial(), counts(a=40, b=20), AFTER)
    assert reverse.status.startswith("Variante A")
    assert reverse.p_value == result.p_value
    assert reverse.interval_pp == pytest.approx((-hi, -lo))
    equal = ex.evaluate(trial(), counts(a=30, b=30), AFTER)
    assert equal.status.startswith("Kein statistisch")
    assert equal.p_value == 1


@pytest.mark.parametrize(
    ("numbers", "day"),
    [
        (counts(), END),
        (counts(through=START), AFTER),
        (counts(n=99), AFTER),
        (counts(a=1, b=2), AFTER),
        (counts(a=0, b=0), AFTER),
    ],
)
def test_no_inference_early_small_or_sparse(numbers, day):
    result = ex.evaluate(trial(), numbers, day)
    assert result.status.startswith("keine Aussage")
    assert result.effect_pp is result.p_value is result.interval_pp is None


def test_dates_counts_and_variants():
    for day in (START - timedelta(days=1), END + timedelta(days=1)):
        with pytest.raises(ValueError):
            ex.evaluate(trial(), counts(through=day), AFTER)
    with pytest.raises(ValueError):
        ex.evaluate(trial(), counts(), START)
    for data in ({"end": START - timedelta(days=1)}, {"b": "BEGRIFF A"}):
        with pytest.raises(ValidationError):
            ex.Trial(**(trial().model_dump() | data))
    with pytest.raises(ValidationError):
        counts(a=201)


def test_freeze_conflict_consent_and_undo(tmp_path):
    journal = Journal(tmp_path)
    first = ex.register(journal, trial(), START)
    assert list(tmp_path.iterdir()) == []
    with pytest.raises(ValueError, match="Rückwirkende"):
        ex.register(journal, trial(), END)
    with pytest.raises(ValueError, match="unbekannt"):
        ex.evaluation_plan(journal, "anders", counts(), AFTER, consent=True)
    save(journal, first)
    assert save(journal, ex.register(journal, trial(), START)) is None
    with pytest.raises(ValueError):
        ex.register(journal, trial().model_copy(update={"minimum": 1}), START)
    with pytest.raises(ValueError, match="Einwilligung"):
        ex.evaluation_plan(journal, "begriffe", counts(), AFTER, consent=False)
    premature, _ = ex.evaluation_plan(journal, "begriffe", counts(), END, consent=True)
    assert save(journal, premature) is None
    plan, _ = ex.evaluation_plan(journal, "begriffe", counts(), AFTER, consent=True)
    final = save(journal, plan)
    with pytest.raises(JournalError):
        save(journal, plan)
    with pytest.raises(ValueError, match="festgehalten"):
        ex.evaluation_plan(journal, "begriffe", counts(b=50), AFTER, consent=True)
    repeat, _ = ex.evaluation_plan(journal, "begriffe", counts(), AFTER, consent=True)
    assert save(journal, repeat) is None
    assert ex.experiment_summary(journal, START - timedelta(days=1)) == []
    assert ex.experiment_summary(journal, END)[0].status == "Laufend"
    assert ex.experiment_summary(journal, AFTER)[0].p_value < 0.05
    journal.revert(final, apply=True)
    assert ex.experiment_summary(journal, AFTER)[0].status == "Zur Auswertung bereit"
    future = trial().model_copy(update={"key": "spaeter", "start": END})
    save(journal, ex.register(journal, future, START))
    assert ex.experiment_summary(journal, START)[1].status == "Geplant"


def test_cli_trial_and_result(tmp_path, monkeypatch):
    runner = CliRunner()
    args = ["--arbeitsordner", str(tmp_path)]
    new = [
        "experiment",
        "neu",
        "--id",
        "begriffe",
        "--hypothese",
        "Steigt die Quote?",
        "--variante-a",
        "Alt",
        "--variante-b",
        "Neu",
        "--metrik",
        "opt-in",
        "--mindestens",
        "100",
        "--start",
        str(START),
        "--ende",
        str(END),
    ]
    monkeypatch.setattr(ex, "today", lambda: START)
    assert runner.invoke(app, args + new).exit_code == 0
    assert list(tmp_path.iterdir()) == []
    assert runner.invoke(app, args + ["--apply"] + new).exit_code == 0
    command = [
        "experiment",
        "auswerten",
        "--id",
        "begriffe",
        "--einwilligung-bestaetigt",
        "--besucher-a",
        "200",
        "--besucher-b",
        "200",
        "--erfolge-a",
        "20",
        "--erfolge-b",
        "40",
        "--daten-bis",
        str(END),
    ]
    monkeypatch.setattr(ex, "today", lambda: AFTER)
    result = runner.invoke(app, args + ["--apply"] + command)
    assert result.exit_code == 0, result.exception
    assert "95%-KI" in result.stdout
    assert "Variante B" in result.stdout
