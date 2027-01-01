#!/usr/bin/env python3
"""Tests für Newsletter-Entwurf, Qualitäts-Tor und Versand-Sperren (ohne Netz, ohne Schlüssel)."""
import contextlib
import datetime as dt
import io
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import news_aggregator as na  # noqa: E402
import newsletter_entwurf as e  # noqa: E402
import newsletter_gate as g  # noqa: E402
import newsletter_sperren as sp  # noqa: E402

n, fehler = 0, []


def ok(bed, text):
    global n
    n += 1
    if not bed:
        fehler.append(text)


U = ["https://a.example/2026/12/26/hilfe", "https://b.example/n", "https://c.example/n"]
ROH = "# KI-News-Rohmaterial\n" + "\n".join(f"- [ ] **[Meldung]({u})**  " for u in U) + "\nDas Tool Brief kostet 12 Dollar.\n"
SEITE = "Die neue Schreibhilfe hilft 100,000 Betrieben beim Schreiben von Briefen. " * 20


def update(i, url, zusatz=""):
    return (f"## Update {i}: Neue Schreibhilfe für kleine Betriebe\nUrteil: lohnt sich\nWas ist es? "
            + "Das Programm hilft beim Schreiben von kurzen Briefen an Kunden. " * 5 + zusatz
            + "\nWarum betrifft es mich? " + "Du sparst beim Schreiben von Offerten etwas Zeit im Büro. " * 3
            + "\nWas kann ich damit tun? " + "Öffne die Seite und probiere einen kurzen Brief aus. " * 2
            + f"\nBeispiel: Eine Schreinerei in Bern schreibt damit ihre Offerten.\nQuelle: {url}\n\n")


def ausgabe(updates=None, tool="Heute war kein Tool im Material. ", betreff="Briefe schneller schreiben"):
    updates = updates or [update(i + 1, u) for i, u in enumerate(U)]
    return (f"Betreff: {betreff}\n\n## Heute in 20 Sekunden\n" + "- Eine neue Hilfe für Briefe, sie lohnt sich.\n" * 3
            + "\n" + "".join(updates) + "## Tool des Tages, vorgestellt\n" + tool
            + "\n\n## Prompt des Tages\n⏱ Aufwand: ca. 5 Minuten · Anpassen: [Kunde]\n```\n"
            + "Schreibe einen freundlichen Brief an [Kunde] mit klaren kurzen Sätzen. " * 22
            + "\n```\nErwarteter Output: Ein kurzer Brief an deinen Kunden.\n\n---\n" + g.FUSSZEILE
            + "\nQuellen-Stand: drei Quellen, heute\n")


ALLE = ["A=success", "B=success", "C=success"]


def lauf(text, schritte=None, offline=False, seite=SEITE, stopp=False):
    """Tor und Sperren hintereinander, wie im Workflow. Liefert (durchgefallene Prüfungen, aktive Sperren)."""
    g.fetch_text = lambda url, timeout=12: (200, seite)
    with tempfile.TemporaryDirectory() as d:
        p, s = Path(d) / "e.md", Path(d) / "s.json"
        p.write_text(text, encoding="utf-8")
        st = g.pruefe(p, offline, ROH)
        s.write_text(json.dumps(st), encoding="utf-8")
        sys.argv = ["x", "--status", str(s)] + sum([["--schritt", x] for x in (ALLE if schritte is None else schritte)], [])
        sys.argv += ["--stopp"] if stopp else []
        with contextlib.redirect_stdout(io.StringIO()):
            sp.main()
        return [c["id"] for c in st["checks"] if c["status"] == "fail"], json.loads(s.read_text())["sperren_aktiv"]


ok(lauf(ausgabe()) == ([], []), f"gute Ausgabe muss durchkommen: {lauf(ausgabe())}")
FAELLE = [
    ("verbotenes Wort", dict(text=ausgabe(tool="Wir haben das Tool getestet. ")), 3, "S6"),
    ("erfundene Zahl in Meldung", dict(text=ausgabe([update(1, U[0], "Es spart 93 Prozent. "), update(2, U[1]), update(3, U[2])])), 7, "S4"),
    ("erfundener Toolpreis", dict(text=ausgabe(tool="Das Tool kostet 47 Franken im Monat. ")), 7, "S4"),
    ("erfundene Zahl im Betreff", dict(text=ausgabe(betreff="Spare 93 Prozent Zeit")), 7, "S4"),
    ("[FEHLT]", dict(text=ausgabe(tool="Preis: [FEHLT]. ")), 7, "S4"),
    ("fremder Link", dict(text=ausgabe(tool="Mehr unter https://boese.example/x jetzt. ")), 11, "S6"),
    ("dreimal dieselbe Quelle", dict(text=ausgabe([update(i, U[1]) for i in (1, 2, 3)])), 11, "S6"),
    ("nur zwei Meldungen", dict(text=ausgabe([update(1, U[0]), update(2, U[1])])), 2, "S2"),
    ("leere Quellseite", dict(text=ausgabe(), seite="Bitte Cookies annehmen"), 1, "S1"),
    ("falscher Abo-Preis", dict(text=ausgabe(tool="Das Abo von aban news kostet 12 € im Monat. ")), 9, "S6"),
    ("offline geprüft", dict(text=ausgabe(), offline=True), None, "S6"),
    ("Schritt übersprungen", dict(text=ausgabe(), schritte=["A=success", "B=skipped", "C=success"]), None, "S3"),
    ("Schritt nicht gemeldet", dict(text=ausgabe(), schritte=["A=success", "B=success"]), None, "S3"),
    ("Notbremse", dict(text=ausgabe(), stopp=True), None, "S5"),
]
for name, arg, pruefung, sperre in FAELLE:
    durch, aktiv = lauf(**arg)
    ok(sperre in aktiv, f"{name}: {sperre} fehlt, aktiv sind {aktiv}")
    ok(pruefung is None or pruefung in durch, f"{name}: Prüfung {pruefung} nicht durchgefallen, sondern {durch}")
ok(lauf(ausgabe(tool="Das Tool Brief kostet 12 Dollar. "))[1] == [], "Toolpreis aus dem Rohmaterial ist erlaubt")
ok(lauf(ausgabe([update(1, U[0], "Es nutzen 100'000 Betriebe. "), update(2, U[1]), update(3, U[2])]))[1] == [],
   "100'000 in der Ausgabe entspricht 100,000 in der Quelle")

# Entwurf von gestern zählt nicht, Rohmaterial von gestern auch nicht
heute, gestern = dt.date.today(), dt.date.today() - dt.timedelta(days=1)
with tempfile.TemporaryDirectory() as d:
    g.ROOT = e.ROOT = Path(d)
    (g.ROOT / f"entwurf-automat-{gestern}.md").write_text(ausgabe(), encoding="utf-8")
    sys.argv = ["x"]
    with contextlib.redirect_stdout(io.StringIO()):
        g.main()
    st = json.loads((g.ROOT / f"automat-status-{heute}.json").read_text())
    ok(st["tor_bestanden"] is False and st.get("fehler"), "Entwurf von gestern darf nicht geprüft werden")
    roh = e.ROOT / "news-roh-aktuell.md"
    roh.write_text(f"# KI-News-Rohmaterial — {gestern}\nx", encoding="utf-8")
    ok(e.roh_von_heute() is None, "altes Rohmaterial darf nicht verwendet werden")
    roh.write_text(f"# KI-News-Rohmaterial — {heute}\nx", encoding="utf-8")
    ok(e.roh_von_heute() == roh, "heutiges Rohmaterial wird gefunden")
    for k in ("GCP_SA_KEY", "GEMINI_API_KEY"):
        os.environ.pop(k, None)
    with contextlib.redirect_stdout(io.StringIO()):
        rc = e.main()
    ok(rc == 0 and not (e.ROOT / f"entwurf-automat-{heute}.md").exists(), "ohne Schlüssel entsteht kein Entwurf")
jetzt = dt.datetime.now(dt.timezone.utc)
alt = jetzt - dt.timedelta(days=9)
for form in (lambda x: x.isoformat(), lambda x: x.strftime("%a, %d %b %Y %H:%M:%S GMT"), lambda x: x.strftime("%Y-%m-%dT%H:%M:%SZ")):
    ok(na.zu_alt(form(alt), 3) and not na.zu_alt(form(jetzt), 3), f"Alter der Meldung falsch gelesen: {form(alt)}")
ok(not na.zu_alt("", 3) and not na.zu_alt("irgendwann", 3), "ohne lesbares Datum bleibt die Meldung")
ok("\n```\n" in e.PROMPT and "\u200b" not in e.PROMPT, "Code-Block im Prompt ohne unsichtbare Zeichen")
ok(e.FUSSZEILE == g.FUSSZEILE, "Fusszeile in Entwurf und Tor gleich")

# Workflow: aus per Vorgabe, kein Versand, keine Schreibrechte
WF = (Path(__file__).resolve().parent.parent / ".github/workflows")
auto = (WF / "newsletter-automat.yml").read_text(encoding="utf-8")
ok("vars.NEWSLETTER_AUTOMAT == 'an'" in (WF / "tages-update.yml").read_text(encoding="utf-8"), "Schalter fehlt")
ok("contents: read" in auto and "write" not in auto and "git push" not in auto, "Automat darf nichts schreiben")
ok("beehiiv" not in auto.lower(), "Automat darf keinen Versand kennen")
ok("schedule:" not in auto, "kein eigener Zeitplan")

print(f"{n - len(fehler)} von {n} Prüfungen bestanden")
for f in fehler:
    print("FEHLER:", f)
sys.exit(1 if fehler else 0)
