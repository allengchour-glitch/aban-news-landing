from datetime import timedelta
from pathlib import Path

from luxestyle_growth.analyse.wochenplanung import planungsstand
from luxestyle_growth.daten import load_snapshot
from luxestyle_growth.kanaele.feeds import build_feeds
from luxestyle_growth.kanaele.social import STATE_KEY, social_plan
from luxestyle_growth.undo import Journal


def test_forecast_from_fixture_is_read_only(tmp_path: Path) -> None:
    data = load_snapshot()
    journal = Journal(tmp_path)
    report = planungsstand(data, tmp_path, journal)
    assert [row["name"] for row in report.feeds] == ["google", "microsoft", "tiktok"]
    assert all(
        "Feedplan im Speicher" in row["status"] and "ausgeschlossen" in row["status"]
        for row in report.feeds
    )
    assert report.feed_errors == 0
    assert str(data.as_of + timedelta(days=6)) in report.social
    assert "10 inaktive Mailvorlagen" in report.email and "Versandzahl unbekannt" in report.email
    assert report.social_gaps == 0 and "Instagram 7, TikTok 7" in report.social
    assert list(tmp_path.iterdir()) == []


def test_saved_feed_precedes_generated_plan_and_defects_stay_visible(tmp_path: Path) -> None:
    data = load_snapshot()
    feeds = build_feeds(data, "alle")
    files = {k: v for k, v in feeds.files.items() if k.startswith("feeds/google/")}
    files["feeds/google/CH.xml"] = "<unlesbar>"
    journal = Journal(tmp_path)
    journal.apply(files, count=3)
    result = planungsstand(data, tmp_path, journal)
    assert result.feed_errors == 7
    assert "1 Prüfbefund" in result.feeds[0]["status"]
    assert all("gespeicherte Feeddateien" in row["status"] for row in result.feeds)


def test_existing_reservations_reduce_next_week_and_stay_intact(tmp_path: Path) -> None:
    data = load_snapshot()
    journal = Journal(tmp_path)
    previous = social_plan(data, 7).state
    journal.apply({}, state=previous, count=1)
    later = data.model_copy(update={"as_of": data.as_of + timedelta(days=7)})
    report = planungsstand(later, tmp_path, journal)
    assert report.social_gaps > 0
    assert journal.get(STATE_KEY) == previous[STATE_KEY]
