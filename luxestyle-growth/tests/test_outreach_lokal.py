"""Ausschliesslich lokale Recherche- und Profilentwürfe."""

import csv
import io

import pytest
from typer.testing import CliRunner

from luxestyle_growth.config import Settings
from luxestyle_growth.kanaele.lokal import lokal_plan
from luxestyle_growth.kanaele.outreach import outreach_plan


def test_research_only_has_unfilled_organisation_slots():
    drafts = outreach_plan(Settings()).files
    listing = drafts["entwuerfe/outreach/recherche.csv"]
    rows = list(csv.DictReader(io.StringIO(listing)))
    assert len(rows) == len({r["Zielgruppe"] for r in rows}) == 5
    assert "@" not in listing and "E-Mail" not in listing
    for row in rows:
        assert not row["Organisation oder Publikation"] and not row["Öffentliche Website"]
        assert row["Freigabestand"] == "Recherche offen" and row["Auswahlkriterium"]
        mail = drafts[row["Entwurfsdatei"]]
        for required in (
            "Betreff",
            "Nein danke",
            "mailto:info@luxestyle.ch",
            "Impressum",
            "Alleng Chour",
            "3123 Belp",
            "Status: Entwurf",
        ):
            assert required in mail
    assert "zulässigen" in drafts["entwuerfe/outreach/pruefung.md"]


def test_local_eligibility_and_public_profile():
    files = lokal_plan(Settings()).files
    facts = files["entwuerfe/lokal/kurzprofil.md"]
    checklist = files["entwuerfe/lokal/checkliste.md"]
    assert "Berechtigung offen" in checklist and "reiner Online-Shop" in checklist
    assert "persönlich" in checklist and "3038177" in checklist
    for marker in ("Shopverzeichnisse", "local.ch", "kostenlosen Eintrag", "Trustpilot", "UID"):
        assert marker in checklist
    for marker in ("Belp BE", "info@luxestyle.ch", "Schweiz und nach Liechtenstein"):
        assert marker in facts
    assert "zertifiziert" not in facts and "Ladenlokal" not in facts


@pytest.mark.parametrize(
    "args,output",
    [
        (["outreach", "liste"], "entwuerfe/outreach/recherche.csv"),
        (["lokal"], "entwuerfe/lokal/kurzprofil.md"),
    ],
)
def test_cli_draft_requires_apply(args, output, tmp_path):
    import typer

    from luxestyle_growth.cli import configure
    from luxestyle_growth.kanaele import lokal, outreach

    app = typer.Typer(callback=configure)
    app.add_typer(outreach.app, name="outreach")
    app.add_typer(lokal.app, name="lokal")
    runner = CliRunner()
    assert runner.invoke(app, ["--arbeitsordner", str(tmp_path), *args]).exit_code == 0
    assert list(tmp_path.iterdir()) == []
    actual = runner.invoke(app, ["--apply", "--arbeitsordner", str(tmp_path), *args])
    assert actual.exit_code == 0, actual.exception
    assert (tmp_path / output).exists()
