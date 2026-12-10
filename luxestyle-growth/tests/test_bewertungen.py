import sqlite3
from datetime import date, datetime, timedelta

import pytest

from luxestyle_growth.ausgabe import Plan
from luxestyle_growth.daten import Snapshot, load_snapshot
from luxestyle_growth.kanaele.bewertungen import (
    BCC_PATH,
    KEY,
    Register,
    bewertungsplan,
    faellig_ab,
    vermerk,
    vertrauen,
)
from luxestyle_growth.undo import Journal, JournalError


def _save(journal: Journal, plan: Plan) -> str | None:
    return journal.apply(
        plan.files, state=plan.state, expected_state=plan.expected_state, count=plan.count
    )


def _register(journal: Journal) -> Register:
    value = journal.get(KEY)
    assert value
    return Register.model_validate_json(value)


@pytest.mark.parametrize(
    ("country", "variants", "expected"),
    [
        ("CH", ["99001"], date(2026, 9, 29)),
        ("CH", ["99001", "unbekannt"], date(2026, 10, 23)),
        ("LI", ["99001"], date(2026, 11, 9)),
    ],
)
def test_regionale_fristen_mit_wochenenden(
    country: str, variants: list[str], expected: date
) -> None:
    data = load_snapshot()
    template = data.orders[0]
    order = template.model_copy(
        update={
            "created_at": datetime.fromisoformat("2026-09-18T15:00:00+00:00"),
            "delivered_at": date(2026, 9, 21),
            "country": country,
            "lines": [template.lines[0].model_copy(update={"variant_id": key}) for key in variants],
        }
    )
    assert faellig_ab(order, {p.variant_id: p for p in data.products}) == expected
    late = order.model_copy(update={"delivered_at": date(2026, 11, 20)})
    assert faellig_ab(late, {}) == date(2026, 11, 27)


def test_auswahl_und_private_bcc_abfrage(tmp_path) -> None:
    journal = Journal(tmp_path)
    data = load_snapshot()
    ref = data.orders[0]
    valid = ref.model_copy(update={"id": "bestellt", "refund": ref.net_total})
    excluded = []
    for name, updates in {
        "test": {"test": True},
        "unbezahlt": {"paid": False},
        "storno": {"cancelled": True},
        "ausland": {"country": "AT"},
        "waehrung": {"currency": "USD"},
        "unterwegs": {"delivered_at": None},
        "noch-zu-frueh": {"delivered_at": data.as_of},
        "abmeldung": {
            "marketing_consent": ref.marketing_consent.model_copy(update={"opted_out": True})
        },
        "ohne-quelle": {
            "marketing_consent": ref.marketing_consent.model_copy(update={"source": None})
        },
        "ohne-doi": {
            "marketing_consent": ref.marketing_consent.model_copy(update={"double_opt_in": False})
        },
        "spaeter-doi": {
            "marketing_consent": ref.marketing_consent.model_copy(
                update={"confirmed_at": datetime.fromisoformat("2027-01-31T13:11:00+00:00")}
            )
        },
    }.items():
        excluded.append(ref.model_copy(update={"id": name, "customer_key": name, **updates}))
    subset = data.model_copy(update={"orders": [valid, *excluded]})
    plan = bewertungsplan(subset, journal)
    assert not journal.private.exists()
    assert _save(journal, plan)
    gate = _register(journal)
    assert set(gate.einladungen) == {"bestellt"}
    query = plan.files[BCC_PATH].split("```sql\n")[1].split("```")[0]
    with sqlite3.connect(journal.db.as_uri() + "?mode=ro", uri=True) as db:
        assert db.execute(query).fetchall() == [
            (gate.einladungen["bestellt"].referenz, "bestellt", "2026-10-01"),
        ]
    assert all(
        "bestellt" not in content and valid.customer_key not in content
        for content in plan.files.values()
    )


def test_planung_widerruf_vermerk_konkurrenz_und_wiederholung(tmp_path) -> None:
    data = load_snapshot()
    record = data.orders[0]
    subset = data.model_copy(update={"orders": [record]})
    journal = Journal(tmp_path)
    plan1 = bewertungsplan(subset, journal)
    competing = bewertungsplan(subset, journal)
    assert _save(journal, plan1)
    with pytest.raises(JournalError, match="Zustand"):
        _save(journal, competing)
    assert _save(journal, bewertungsplan(subset, journal)) is None
    entry = _register(journal).einladungen[record.id]
    assert entry.status == "offen"
    withdraw = record.model_copy(
        update={
            "marketing_consent": record.marketing_consent.model_copy(update={"opted_out": True})
        }
    )
    assert _save(journal, bewertungsplan(subset.model_copy(update={"orders": [withdraw]}), journal))
    assert _register(journal).einladungen[record.id].status == "widerrufen"
    with pytest.raises(ValueError, match="erneute Prüfung"):
        vermerk(journal, entry.referenz)
    with pytest.raises(ValueError, match="Unbekannte"):
        vermerk(journal, "unbekannt")
    with pytest.raises(ValueError, match="vor dem letzten"):
        bewertungsplan(subset.model_copy(update={"as_of": date(2026, 9, 25)}), journal)
    assert _save(journal, bewertungsplan(subset, journal)) is None
    assert _register(journal).einladungen[record.id].status == "widerrufen"
    morgen = data.as_of + timedelta(days=1)
    new_consent = record.marketing_consent.model_copy(
        update={"confirmed_at": datetime.fromisoformat(f"{morgen}T09:00:00+01:00")}
    )
    subset = data.model_copy(
        update={
            "as_of": morgen,
            "orders": [
                record.model_copy(update={"marketing_consent": new_consent}),
            ],
        }
    )
    assert _save(journal, bewertungsplan(subset, journal))
    assert _save(journal, vermerk(journal, entry.referenz))
    assert _save(journal, vermerk(journal, entry.referenz)) is None
    assert _save(journal, bewertungsplan(subset, journal)) is None
    assert _register(journal).einladungen[record.id].status == "erledigt"
    assert "Offene Einladungen: 0" in (tmp_path / BCC_PATH).read_text()


def test_geschaedigtes_register_wird_nie_zurueckgesetzt(tmp_path) -> None:
    journal = Journal(tmp_path)
    journal.apply({}, state={KEY: "beschädigt"})
    with pytest.raises(ValueError, match="unlesbar"):
        bewertungsplan(load_snapshot(), journal)
    assert journal.get(KEY) == "beschädigt"


def test_vertrauenscheck_aus_sitemap_und_shopfakten() -> None:
    data = Snapshot(as_of=date(2026, 12, 1), sitemap=["/policies/privacy-policy"])
    files = vertrauen(data)
    check = files["bewertungen/vertrauenscheck.md"]
    assert "Pfad im Datenstand: /policies/privacy-policy" in check
    assert check.count("Kein passender Pfad") == 3
    assert "Inhalt und Erreichbarkeit offen" in check
    draft = files["bewertungen/warum-luxestyle.md"]
    for proof in (
        "15–45 Tage",
        "7–20 Werktage",
        "1–2 Werktage",
        "30 Tage",
        "Selbst gestaltete Artikel",
        "Alleng Chour, 3123 Belp",
        "info@luxestyle.ch",
    ):
        assert proof in draft


def test_cli_dry_run_und_bestaetigung_privater_referenz(tmp_path, monkeypatch) -> None:
    from typer.testing import CliRunner

    from luxestyle_growth.cli import app, global_options

    monkeypatch.chdir(tmp_path)
    run = CliRunner()
    dry = run.invoke(app, ["bewertungen", "planen"])
    assert dry.exit_code == 0, dry.exception
    assert not list(tmp_path.iterdir())
    publish = run.invoke(app, global_options(["bewertungen", "planen", "--apply"]))
    assert publish.exit_code == 0, publish.exception
    invites = _register(Journal(tmp_path)).einladungen
    key, invite = next(iter(invites.items()))
    for path in (tmp_path / "bewertungen").glob("*.md"):
        assert key not in path.read_text() and invite.referenz not in path.read_text()
    assert key not in dry.output and invite.referenz not in publish.output
    args = global_options(["bewertungen", "vermerken", invite.referenz, "--apply"])
    marked = run.invoke(app, args)
    assert marked.exit_code == 0, marked.exception
    assert _register(Journal(tmp_path)).einladungen[key].status == "erledigt"
    assert key not in marked.output and invite.referenz not in marked.output


@pytest.mark.parametrize("reverse", (True, False))
def test_optout_eines_kunden_sperrt_alle_seine_offenen_referenzen(tmp_path, reverse) -> None:
    data = load_snapshot()
    first = data.orders[0]
    twice = first.model_copy(update={"id": "zweite"})
    done = first.model_copy(update={"id": "bereits-quittiert"})
    guest = first.model_copy(update={"id": "unabhaengig", "customer_key": None})
    withdrawn = first.model_copy(
        update={
            "id": "optout",
            "paid": False,
            "marketing_consent": first.marketing_consent.model_copy(update={"opted_out": True}),
        }
    )
    separate_guest = withdrawn.model_copy(update={"id": "anderer-gast", "customer_key": None})
    journal = Journal(tmp_path)
    planned = data.model_copy(update={"orders": [first, twice, done, guest]})
    first_run = _save(journal, bewertungsplan(planned, journal))
    assert first_run
    settled = _register(journal).einladungen[done.id]
    _save(journal, vermerk(journal, settled.referenz))
    # Zweite Bestellung fehlt im Folgesnapshot, kann aber aus dem Register zugeordnet werden.
    orders = [withdrawn, first, guest, separate_guest]
    if reverse:
        orders.reverse()
    update = planned.model_copy(update={"orders": orders})
    revised = bewertungsplan(update, journal)
    assert _save(journal, revised)
    reg = _register(journal)
    assert reg.einladungen[first.id].status == "widerrufen"
    assert reg.einladungen[twice.id].status == "widerrufen"
    assert reg.einladungen[done.id].status == "erledigt"
    assert reg.einladungen[guest.id].status == "offen"
    assert len(reg.widerrufe) == 2
    assert first_run in journal.runs()
    with pytest.raises(ValueError, match="erneute Prüfung"):
        vermerk(journal, reg.einladungen[first.id].referenz)
    sql = revised.files[BCC_PATH].split("```sql\n")[1].split("```")[0]
    with sqlite3.connect(journal.db.as_uri() + "?mode=ro", uri=True) as db:
        assert [row[1] for row in db.execute(sql)] == [guest.id]
    assert _save(journal, bewertungsplan(update, journal)) is None
    # Auch ein späterer unvollständiger Datenstand ohne Widerrufszeile bleibt gesperrt.
    short = data.model_copy(update={"as_of": data.as_of + timedelta(days=4), "orders": [twice]})
    _save(journal, bewertungsplan(short, journal))
    assert _register(journal).einladungen[twice.id].status == "widerrufen"
    assert "Offene Einladungen: 0" in (tmp_path / BCC_PATH).read_text()
