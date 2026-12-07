#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Selbsttest für google_behalten.py (reine Funktionen, kein Netz, kein Shopify).
Lauf: python3 automation/google_behalten_test.py   (oder: python3 automation/google_behalten.py --selbsttest)"""
import datetime as dt
import json
import os
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import google_behalten as g  # noqa: E402

ok = 0
fehler = 0


def pruef(name, ist, soll):
    global ok, fehler
    if ist == soll:
        ok += 1
    else:
        fehler += 1
        print(f"FAIL {name}\n     ist  {ist!r}\n     soll {soll!r}")


def gid(n):
    return f"gid://shopify/Product/{n}"


def main():
    global ok, fehler
    ok = fehler = 0

    # --- Konstanten: das Tag muss genau das sein, was die Schaufenster-Regel (PR #3331) liest
    pruef("Tag-Literale", [g.TAG, g.TAG_GOOGLE, g.TAG_ANLASS, g.MANUELL], ["google-behalten", "gb-google", "gb-anlass-", "gb-manuell"])
    pruef("Begründungs-Tags", [g.ist_begruendung(t) for t in ("gb-google", "gb-anlass-valentinstag", "gb-anlass-x", "gb-anlass-", "gb-anlass-Gross", "gb-manuell", "google-behalten", "gb-googlex")],
          [True, True, False, False, False, False, False, False])

    # --- Pfade → Handle
    for pfad, soll in [
        ("/products/rizinusol-wickel", "rizinusol-wickel"),
        ("/fr/products/rizinusol-wickel?utm_source=x", "rizinusol-wickel"),
        ("/de-ch/products/abc-123/", "abc-123"),
        ("/products/Gross-Klein", "gross-klein"),
        ("/products/mit%20leerzeichen", None),           # Leerzeichen: kein gültiger Handle
        ("/products/", None),
        ("/collections/x/products/y", "y"),
        ("/products/a/b", None),
        ("/pages/products", None),
        (None, None),
        ("", None),
        ("/products/ä", None),
    ]:
        pruef(f"handle_aus_pfad {pfad!r}", g.handle_aus_pfad(pfad), soll)

    # --- Besuche summieren: beide Quellen, Schwelle, Müll
    q1 = [{"landing_page_path": "/products/a", "sessions": "3"}, {"landing_page_path": "/products/b", "sessions": 1}, {"landing_page_path": "/x", "sessions": "9"}]
    q2 = [{"landing_page_path": "/fr/products/a", "sessions": "2"}, {"landing_page_path": "/products/c", "sessions": "kaputt"}, {"landing_page_path": "/products/d"}]
    pruef("besuche: Summe über Quellen und Sprachen, Müll ignoriert", g.besuche_summieren([q1, q2], 1), {"a": 5, "b": 1})
    pruef("besuche: Schwelle 2", g.besuche_summieren([q1, q2], 2), {"a": 5})
    pruef("besuche: leer / None", [g.besuche_summieren([], 1), g.besuche_summieren([None, []], 1)], [{}, {}])

    # --- Anlässe
    gut = {"id": "valentinstag", "von": "2026-12-28", "bis": "2027-01-14", "kollektionen": ["valentinstag-geschenke"]}
    pruef("Anlass gültig", g.anlass_gueltig(gut), (True, ""))
    for name, a in [("id zu kurz", {**gut, "id": "x"}), ("id Grossbuchstaben", {**gut, "id": "Valentin"}), ("Datum kaputt", {**gut, "von": "28.12.2026"}),
                    ("Fenster verkehrt", {**gut, "von": "2027-02-01"}), ("Fenster zu lang", {**gut, "bis": "2027-06-01"}), ("keine Kollektion", {**gut, "kollektionen": []}),
                    ("Kollektion kein Handle", {**gut, "kollektionen": ["Gross Klein"]}), ("max Text", {**gut, "max": "400"}), ("max 0", {**gut, "max": 0}),
                    ("max zu gross", {**gut, "max": 5000}), ("max bool", {**gut, "max": True}), ("kein Objekt", "x")]:
        pruef(f"Anlass ungültig: {name}", g.anlass_gueltig(a)[0], False)
    pruef("Anlass gültig mit max", g.anlass_gueltig({**gut, "max": 100})[0], True)
    von, bis = dt.date(2026, 12, 28), dt.date(2027, 1, 14)
    pruef("Fenster: Vortag, erster Tag, letzter Tag, Folgetag",
          [g.anlass_aktiv(gut, d) for d in (von - dt.timedelta(1), von, bis, bis + dt.timedelta(1))], [False, True, True, False])
    with tempfile.TemporaryDirectory() as t:
        pf = os.path.join(t, "a.json")
        pruef("Datei fehlt = keine Anlässe, keine Meldung", g.anlaesse_lesen(pf, von), ([], []))
        json.dump({"anlaesse": [gut, {**gut, "id": "muttertag", "von": "2027-04-20", "bis": "2027-05-10"}, {**gut, "id": "Kaputt!"}, {**gut}]}, open(pf, "w"))
        akt, meld = g.anlaesse_lesen(pf, dt.date(2027, 1, 1))
        pruef("Datei: aktiv nur Valentinstag, kaputter und doppelter Eintrag gemeldet",
              [[a["id"] for a in akt], len(meld), any("unzulässig" in m for m in meld), any("doppelt" in m for m in meld)], [["valentinstag"], 2, True, True])
        open(pf, "w").write("{ kaputt")
        pruef("Datei kaputt: keine Anlässe, eine Meldung", [g.anlaesse_lesen(pf, von)[0], len(g.anlaesse_lesen(pf, von)[1])], [[], 1])
        json.dump({"anlaesse": "kein Array"}, open(pf, "w"))
        pruef("Datei mit Text statt Liste: leer, genau eine Meldung (nicht je Buchstabe)", [g.anlaesse_lesen(pf, von)[0], len(g.anlaesse_lesen(pf, von)[1])], [[], 1])
        json.dump({"ohne": "anlaesse"}, open(pf, "w"))
        pruef("Datei ohne «anlaesse»: leer, ohne Meldung", g.anlaesse_lesen(pf, von), ([], []))

    # --- Plan: alle Zweige
    G = g.TAG_GOOGLE
    A = g.TAG_ANLASS + "valentinstag"
    T = g.TAG
    p = g.plan_berechnen({gid(1): {G}}, {})
    pruef("neu: Hauptmerkmal und Grund", p, {"add": {gid(1): sorted([T, G])}, "remove": {}})
    pruef("vollständig vorhanden: nichts zu tun", g.plan_berechnen({gid(1): {G}}, {gid(1): {T, G, "anderes"}}), {"add": {}, "remove": {}})
    pruef("Hauptmerkmal von Hand da, Grund fehlt: nur der Grund kommt dazu", g.plan_berechnen({gid(1): {G}}, {gid(1): {T}})["add"], {gid(1): [G]})
    pruef("zwei Gründe, einer da: der andere kommt dazu", g.plan_berechnen({gid(1): {G, A}}, {gid(1): {T, G}})["add"], {gid(1): [A]})
    pruef("Grund erloschen, ein anderer bleibt: nur der erloschene geht, das Hauptmerkmal bleibt", g.plan_berechnen({gid(1): {A}}, {gid(1): {T, G, A}}), {"add": {}, "remove": {gid(1): [G]}})
    pruef("letzter Grund erloschen: Grund UND Hauptmerkmal gehen", g.plan_berechnen({}, {gid(1): {T, G, "x"}})["remove"], {gid(1): sorted([T, G])})
    pruef("Hauptmerkmal ohne eigenen Grund (von Hand): nie angefasst", g.plan_berechnen({}, {gid(1): {T}}), {"add": {}, "remove": {}})
    pruef("gb-manuell hält das Hauptmerkmal, der erloschene Grund geht", g.plan_berechnen({}, {gid(1): {T, G, g.MANUELL}})["remove"], {gid(1): [G]})
    pruef("Grund ohne Hauptmerkmal (Tag von Hand entfernt) und Grund erloschen: nur der Grund geht", g.plan_berechnen({}, {gid(1): {G}})["remove"], {gid(1): [G]})
    pruef("Grund ohne Hauptmerkmal, Grund gilt weiter: das Hauptmerkmal kommt zurück", g.plan_berechnen({gid(1): {G}}, {gid(1): {G}})["add"], {gid(1): [T]})
    pruef("fremde Tags werden nie entfernt", g.plan_berechnen({}, {gid(1): {T, G, "nachfrage-liebling", "sort-x"}})["remove"][gid(1)], sorted([T, G]))
    pruef("Anlass-Tag eines beendeten Anlasses wird abgeräumt", g.plan_berechnen({}, {gid(1): {T, "gb-anlass-muttertag"}})["remove"], {gid(1): sorted([T, "gb-anlass-muttertag"])})
    # grosser Mix
    soll = {gid(i): {G} for i in range(1, 6)}
    ist = {gid(i): {T, G} for i in range(3, 9)}
    pl = g.plan_berechnen(soll, ist)
    pruef("Mix: neu 1,2; weg 6,7,8", [sorted(pl["add"]), sorted(pl["remove"])], [[gid(1), gid(2)], [gid(6), gid(7), gid(8)]])

    # --- Sicherungen
    leer = {"add": {}, "remove": {}}
    pruef("Quelle zu klein", [x.split(":")[0] for x in g.sicherungen(leer, g.QUELLE_MIN - 1, 100)], ["quelle-zu-klein"])
    pruef("Quelle genau an der Grenze: erlaubt", g.sicherungen(leer, g.QUELLE_MIN, 100), [])
    pruef("Quelle zu klein gilt auch mit FORCE", [x.split(":")[0] for x in g.sicherungen(leer, 5, 100, force=True)], ["quelle-zu-klein"])
    viel = {"add": {gid(i): [T] for i in range(g.MAX_ADD + 1)}, "remove": {}}
    pruef("zu viele neue", [x.split(":")[0] for x in g.sicherungen(viel, 100, 0)], ["zu-viele-neue"])
    pruef("genau MAX_ADD neue: erlaubt", g.sicherungen({"add": {gid(i): [T] for i in range(g.MAX_ADD)}, "remove": {}}, 100, 0), [])
    pruef("zu viele neue mit FORCE: erlaubt", g.sicherungen(viel, 100, 0, force=True), [])
    weg = {"add": {}, "remove": {gid(i): [T, G] for i in range(16)}}
    pruef("mehr als die Hälfte der eigenen Tags (16 von 30) fällt: Abbruch", [x.split(":")[0] for x in g.sicherungen(weg, 100, 30)], ["zu-viele-weg"])
    pruef("genau die Hälfte (15 von 30): erlaubt", g.sicherungen({"add": {}, "remove": {gid(i): [T, G] for i in range(15)}}, 100, 30), [])
    pruef("unter 30 eigenen Tags greift die Mengen-Sicherung nicht (3 von 4)", g.sicherungen({"add": {}, "remove": {gid(i): [T, G] for i in range(3)}}, 100, 4), [])
    pruef("entfernte Gründe ohne Hauptmerkmal zählen nicht als «weg»", g.sicherungen({"add": {}, "remove": {gid(i): [G] for i in range(20)}}, 100, 30), [])

    # --- soll_bauen
    def prod(n, handle, status="ACTIVE", titel="Schöne Vase", tags=None, google=True):
        return {"id": gid(n), "handle": handle, "title": titel, "status": status, "tags": tags or [], "aufGoogle": google}

    def keine_regel(titel, tags):
        return None

    def regel(titel, tags):
        return "Kostüm im Titel" if "cosplay" in titel.lower() else None

    nh = {"a": prod(1, "a"), "b": prod(2, "b", status="DRAFT"), "c": prod(3, "c", titel="Cosplay Handschuhe"), "d": prod(4, "d")}
    ng = {p["id"]: p for p in nh.values()}
    ng[gid(9)] = prod(9, "anlass-9")
    ng[gid(10)] = prod(10, "anlass-cosplay", titel="Cosplay Set")
    soll, uebers = g.soll_bauen({"a": 3, "b": 2, "c": 1, "x": 1, "d": 1}, {"valentinstag": [gid(9), gid(10), gid(1), gid(99)]}, nh, ng, regel)
    pruef("soll: aktiv und ohne Hausregel", {k: sorted(v) for k, v in soll.items()}, {gid(1): sorted([G, A]), gid(4): [G], gid(9): [A]})
    pruef("übersprungen mit Grund", sorted(uebers), sorted([("b", "nicht aktiv"), ("c", "Hausregel: Kostüm im Titel"), ("x", "nicht gefunden (gelöscht oder umbenannt)"), ("anlass-cosplay", "valentinstag: Hausregel: Kostüm im Titel")]))
    soll2, _ = g.soll_bauen({}, {}, nh, ng, keine_regel)
    pruef("soll leer", soll2, {})

    # --- die echte Hausregel erkennt die gemessenen Fälle (nur wenn google_kanal_luecke importierbar ist)
    try:
        hr = g.hausregel("Bunte Tierpfoten-Cosplay-Handschuhe", ["winter-kaelte"])
        pruef("Hausregel (echt): Cosplay-Handschuhe werden erkannt", bool(hr) and "Kostüm" in hr, True)
        pruef("Hausregel (echt): harmlose Vase bleibt", g.hausregel("Schöne Keramikvase", ["wohnen"]), None)
    except Exception as e:  # noqa: BLE001
        print(f"HINWEIS Hausregel nicht importierbar ({str(e)[:80]}): zwei Prüfungen übersprungen")

    # --- Regelstand auf main: nur wenn die Schaufenster-Regel das Tag liest, schreibt das Skript scharf
    pruef("Regel mit beiden Tags", g.regel_aus_text("export const NACHFRAGE_TAGS = ['nachfrage-liebling', 'google-behalten'];"), True)
    pruef("Regel nur mit nachfrage-liebling", g.regel_aus_text("export const NACHFRAGE_TAGS = ['nachfrage-liebling'];"), False)
    pruef("Regel ohne die Konstante (alte Fassung)", g.regel_aus_text("export const BEWAEHRT_MIN_ANZAHL = 3; // google-behalten in einem Kommentar"), False)
    pruef("Regel: Tag nur in einem Kommentar", g.regel_aus_text("// 'google-behalten'\nexport const NACHFRAGE_TAGS = [];"), False)
    pruef("Regel: leerer Text / None", [g.regel_aus_text(""), g.regel_aus_text(None)], [False, False])

    # --- Argumente (07.12.2026): ein erfundener Schalter (`--ampel`, `--help`) startete früher den SCHARFEN Lauf
    pruef("Argumente: keine oder nur --selbsttest = nichts Fremdes", [g.fremde_argumente(["x.py"]), g.fremde_argumente(["x.py", "--selbsttest"])], [[], []])
    pruef("Argumente: --ampel, --help, -h und ein Tippfehler sind fremd", g.fremde_argumente(["x.py", "--ampel", "--help", "-h", "--selbstest"]), ["--ampel", "--help", "-h", "--selbstest"])
    pruef("Argumente: neben dem erlaubten zählt nur das fremde", g.fremde_argumente(["x.py", "--selbsttest", "--dry"]), ["--dry"])
    import subprocess  # noqa: PLC0415
    # ⚠️ Der Test darf selbst NIE scharf laufen, auch wenn die Prüfung kaputt ist (die Mutationsprobe vom 07.12. startete sonst den echten Lauf):
    # DRY=1 + Wegwerf-Dateien für Bericht und Stand — im Fehlerfall wird nur gelesen, nichts geschrieben.
    with tempfile.TemporaryDirectory() as _t:
        _lauf = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "google_behalten.py"), "--ampel"],
                               capture_output=True, text=True, timeout=120,
                               env={**os.environ, "DRY": "1", "BERICHT": os.path.join(_t, "bericht.md"), "STAND": os.path.join(_t, "stand.json")})
    pruef("Argumente (echter Start): `--ampel` endet mit Exit 2, sagt «NICHTS geschrieben» und startet nicht (kein «START»)",
          [_lauf.returncode, "NICHTS geschrieben" in _lauf.stderr, "START" in _lauf.stdout], [2, True, False])

    # --- Ampelzeile (schaufenster_ampel.behalten_zeile)
    import schaufenster_ampel as am
    with tempfile.TemporaryDirectory() as t:
        pf = os.path.join(t, "stand.json")
        jetzt = dt.datetime(2026, 12, 5, 12, 0, tzinfo=dt.timezone.utc).timestamp()

        def zeile(stand):
            json.dump(stand, open(pf, "w"))
            return am.behalten_zeile(pf, jetzt)
        basis = {"stand": "2026-12-05T08:00Z", "soll": 194, "rueckkehr_offen": 88, "abbruch": []}
        pruef("Ampel: Datei fehlt = still", am.behalten_zeile(os.path.join(t, "gibt-es-nicht.json"), jetzt), "")
        pruef("Ampel: Regel noch nicht auf main = Hinweis auf den Merge", [("wartet auf den Merge" in zeile({**basis, "regel_auf_main": False})), "⚠️" in zeile({**basis, "regel_auf_main": False})], [True, False])
        pruef("Ampel: Regel auf main, Rückkehr offen = ⚠️ mit Handlungsanweisung", [x in zeile({**basis, "regel_auf_main": True}) for x in ("⚠️ 88 warten", "aufnehmen")], [True, True])
        pruef("Ampel: Regel auf main, nichts offen = still", zeile({**basis, "regel_auf_main": True, "rueckkehr_offen": 0}), "")
        pruef("Ampel: Regel auf main, Stand 3 Tage alt = ⚠️ Schreiber lief nicht", "lief nicht" in zeile({**basis, "regel_auf_main": True, "stand": "2026-12-02T08:00Z"}), True)
        pruef("Ampel: Abbruch des Schreibers = ⚠️", "bricht ab (quelle-zu-klein)" in zeile({**basis, "regel_auf_main": True, "abbruch": ["quelle-zu-klein"]}), True)
        pruef("Ampel: Regelstand unbekannt (None) = still", zeile({**basis, "regel_auf_main": None}), "")
        pruef("Ampel: Stand ohne Datum = ⚠️ unlesbar", "unlesbar" in zeile({"regel_auf_main": True}), True)
        open(pf, "w").write("{ kaputt")
        pruef("Ampel: kaputte Datei = still", am.behalten_zeile(pf, jetzt), "")

    print(f"{ok} ok, {fehler} Fehler")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
