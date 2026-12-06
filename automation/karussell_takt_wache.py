#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""karussell_takt_wache.py — hält das Instagram-Karussell seinen Tagestakt? (06.12.2026)

ANLASS (GEMESSEN 06.12.2026): Betreiber 01.12. «auch gute Karussells sind in Ordnung» (Ersatz für die Bild-Beiträge), Soll = 1 Karussell je Tag
(`KARUSSELL_ABSTAND` in social_autopilot.sh). Metricool-Planer 03.–06.12.: 1 Karussell in 3,5 Tagen; social/ig_karussell.csv: Posts an 9 von 14 Tagen
seit 23.11. (Lücken 27.11., 29.11., 03.12., 05.12.; Abstände 49,5 / 48 / 30 / 48 h). Ursache: ig_karussell_post.mjs beendete «Kein postbares Karussell»
(Warengruppen-Pause, Jury ohne Urteil) mit Exit 0, der Autopilot setzte die 24-h-Marke — der nächste Versuch kam erst einen Tag später. Im Poster
behoben (Exit 3 → Wiederholung in 2 h). Diese Wache sorgt dafür, dass die NÄCHSTE Lücke dieser Klasse nicht erst nach Tagen auffällt: REEL-KADENZ und
REEL-VORRAT messen nur Reels, SOCIAL-FORMAT nur verbotene Formate — für das Karussell las niemand den Takt.

  python3 automation/karussell_takt_wache.py              → still, wenn im Takt; sonst «⚠️ KARUSSELL-TAKT: letzter Post vor 41.2 h (Takt 24 h, Schwelle 36 h) · …»
  python3 automation/karussell_takt_wache.py --alle       → immer eine Zeile
  python3 automation/karussell_takt_wache.py --test       → Kanarienvögel (rein, ohne Netz, ohne echte Dateien zu schreiben)
  python3 automation/karussell_takt_wache.py --mutationen → jede Schutzbedingung einzeln ausgebaut; der Test MUSS jedes Mal rot werden

Messung: letzter `posted_at` einer Zeile mit Status `posted-ig…` in social/ig_karussell.csv (Autopilot-Weg: Planungszeit ≈ Sendezeit, gemessen: Zeile
04.12. 21:44:46 ↔ Metricool-Planer 21:48). Der Takt kommt aus der Vorgabe in social_autopilot.sh (autopilot_takt.vorgabe_sekunden), nicht aus einer vierten
Abschrift. Schwelle = 1,5 × Takt (36 h bei 24 h) — Gleichmass vom 23.–26.11. (24–25 h) bleibt still, Lücken ab 30 h nach dem Soll melden sich.
Umgebung: KARUSSELL_TAKT_REPO=<ordner> lenkt das Repo um (Test), KARUSSELL_TAKT_AUTOPILOT=<datei> die Vorgabe.
"""
import csv
import datetime
import os
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import autopilot_takt  # noqa: E402  (eine Quelle für die Vorgaben von social_autopilot.sh)

SCHWELLE = 1.5          # × Takt
STANDARD_H = 24         # nur Rückfall, wenn die Vorgabe nicht lesbar ist (Stand 06.12.2026); `quelle` sagt es dann


def _repo():
    return os.environ.get("KARUSSELL_TAKT_REPO") or os.path.dirname(HIER)


def _autopilot():
    return os.environ.get("KARUSSELL_TAKT_AUTOPILOT") or autopilot_takt.AUTOPILOT


def _zeit(s):
    """'2026-12-04T21:44:46.077Z' → aware UTC-datetime; alles andere → None."""
    s = (s or "").strip()
    if not s:
        return None
    try:
        t = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


def lesen(pfad):
    """(letzter Post | None, Zahl ready, Zahl Zeilen) aus der Karussell-Queue; wirft OSError, wenn sie fehlt."""
    with open(pfad, encoding="utf-8", newline="") as f:
        zeilen = list(csv.DictReader(f))
    letzter, ready = None, 0
    for r in zeilen:
        st = (r.get("status") or "").strip()
        if st == "ready":
            ready += 1
        if st.startswith("posted-ig"):
            t = _zeit(r.get("posted_at"))
            if t and (letzter is None or t > letzter):
                letzter = t
    return letzter, ready, len(zeilen)


def takt_stunden():
    """(Stunden, Quelle) — die Vorgabe KARUSSELL_ABSTAND aus social_autopilot.sh, sonst STANDARD_H."""
    sek = autopilot_takt.vorgabe_sekunden("KARUSSELL_ABSTAND", _autopilot())
    if sek:
        h = sek / 3600
        return (int(h) if h == int(h) else round(h, 2)), "Datei"
    return STANDARD_H, "Rückfall"


def urteil(letzter, ready, takt_h, jetzt, quelle="Datei"):
    """→ (alarm: bool, Text). Rein: gleiche Eingabe, gleiche Antwort."""
    schwelle_h = takt_h * SCHWELLE
    rueck = " (Takt aus Rückfall — Vorgabe in social_autopilot.sh nicht lesbar)" if quelle != "Datei" else ""
    if letzter is None:
        return True, f"⚠️ KARUSSELL-TAKT: kein Karussell-Post in der Queue gefunden (Takt {takt_h} h) · ready {ready}{rueck}"
    age = (jetzt - letzter).total_seconds() / 3600
    kopf = f"KARUSSELL-TAKT: letzter Post vor {age:.1f} h (Takt {takt_h} h, Schwelle {schwelle_h:g} h) · ready {ready}"
    if age > schwelle_h:
        if ready == 0:
            hinweis = " · Vorrat leer → tiktok_karussell.py FORMAT=ig / IG-Karussell-VORRAT im Aufseher prüfen"
        else:
            hinweis = f" · {ready} Set(s) warten (Warengruppen-Pause oder Jury ohne Urteil?) → grep 'Kein postbares' /tmp/social_autopilot.log"
        return True, "⚠️ " + kopf + hinweis + rueck
    return False, kopf + rueck


def messen(jetzt=None):
    jetzt = jetzt or datetime.datetime.now(datetime.timezone.utc)
    pfad = os.path.join(_repo(), "social", "ig_karussell.csv")
    try:
        letzter, ready, _ = lesen(pfad)
    except OSError as e:
        return True, f"KARUSSELL-TAKT: unklar (Queue nicht lesbar: {e.strerror or e})"
    h, quelle = takt_stunden()
    return urteil(letzter, ready, h, jetzt, quelle)


# ----------------------------------------------------------------------------------------------------------------------------------- Test
def test(stumm=False):
    """→ Liste der Fehler (leer = bestanden). Die Prüfungen sind so gebaut, dass jede Mutation in MUTATIONEN genau hier rot wird."""
    f, n = [], [0]
    utc = datetime.timezone.utc

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")

    jetzt = datetime.datetime(2026, 12, 6, 12, 0, 0, tzinfo=utc)
    vor = lambda h: jetzt - datetime.timedelta(hours=h)
    # 1. Schwelle: 1,5 × Takt, scharfe Kante (genau 36,0 h = noch im Takt; 36,1 h = Alarm)
    gleich("10 h → still", urteil(vor(10), 3, 24, jetzt)[0], False)
    gleich("36,0 h → still (Kante gehört zum Takt)", urteil(vor(36.0), 3, 24, jetzt)[0], False)
    gleich("36,1 h → Alarm", urteil(vor(36.1), 3, 24, jetzt)[0], True)
    gleich("48 h → Alarm", urteil(vor(48), 3, 24, jetzt)[0], True)
    gleich("Takt 12 h → Schwelle 18 h: 20 h Alarm", urteil(vor(20), 3, 12, jetzt)[0], True)
    gleich("Takt 12 h → Schwelle 18 h: 17 h still", urteil(vor(17), 3, 12, jetzt)[0], False)
    gleich("Post in der Zukunft (geplant) → still", urteil(vor(-5), 3, 24, jetzt)[0], False)
    gleich("Post 40 h in der Zukunft (Uhrenversatz) → still, nicht als Lücke gelesen", urteil(vor(-40), 3, 24, jetzt)[0], False)
    # 2. Text: Hinweis nach Vorrat
    gleich("ready 0 → Vorrat-Hinweis", "Vorrat leer" in urteil(vor(40), 0, 24, jetzt)[1], True)
    gleich("ready 2 → «Set(s) warten»", "2 Set(s) warten" in urteil(vor(40), 2, 24, jetzt)[1], True)
    gleich("ready 2 → kein Vorrat-Hinweis", "Vorrat leer" in urteil(vor(40), 2, 24, jetzt)[1], False)
    gleich("Zeile trägt das Stichwort", urteil(vor(40), 2, 24, jetzt)[1].startswith("⚠️ KARUSSELL-TAKT:"), True)
    gleich("Alter im Text", "vor 40.0 h" in urteil(vor(40), 2, 24, jetzt)[1], True)
    gleich("kein Post bekannt → Alarm", urteil(None, 1, 24, jetzt)[0], True)
    gleich("Rückfall wird gesagt", "Rückfall" in urteil(vor(40), 2, 24, jetzt, "Rückfall")[1], True)
    gleich("Datei-Takt sagt nichts über Rückfall", "Rückfall" in urteil(vor(40), 2, 24, jetzt, "Datei")[1], False)
    # 3. Queue lesen: nur `posted-ig…` zählt; mehrzeilige Captions; Müll-Zeitstempel
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "social"))
        q = os.path.join(d, "social", "ig_karussell.csv")
        with open(q, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["slug", "modus", "slides", "ordner", "produkte", "caption", "status", "posted_at", "post_url"])
            w.writerow(["a", "produkt", "6", "o/a", "a", "Zeile 1\nZeile 2, mit Komma", "posted-ig", "2026-12-01T10:00:00.000Z", "x"])
            w.writerow(["b", "produkt", "6", "o/b", "b", "b", "posted-ig-fb", "2026-12-03T09:30:00Z", "x"])
            w.writerow(["c", "produkt", "6", "o/c", "c", "c", "posted-dup-produkt", "2026-12-05T11:00:00Z", ""])    # kein Post: Wache hat abgelehnt
            w.writerow(["d", "produkt", "6", "o/d", "d", "d", "jury-skip", "2026-12-06T08:00:00Z", ""])            # kein Post
            w.writerow(["e", "produkt", "6", "o/e", "e", "e", "posted-ig", "kein-datum", "x"])                      # Müll-Zeitstempel zählt nicht
            w.writerow(["g", "produkt", "6", "o/g", "g", "g", "ready", "", ""])
            w.writerow(["h", "produkt", "6", "o/h", "h", "h", "ready", "", ""])
        letzter, ready, zeilen = lesen(q)
        gleich("letzter Post = posted-ig-fb vom 03.12. (nicht das dup/jury-skip vom 05./06.12.)", letzter, datetime.datetime(2026, 12, 3, 9, 30, tzinfo=utc))
        gleich("ready gezählt", ready, 2)
        gleich("Zeilen (mehrzeilige Caption = 1 Zeile)", zeilen, 7)
        # 4. Ende-zu-Ende über messen(): Repo und Vorgabe umgelenkt (die echten Dateien bleiben unberührt)
        a = os.path.join(d, "autopilot.sh")
        open(a, "w").write("KARUSSELL_ABSTAND=${KARUSSELL_ABSTAND:-43200}   # 12 h\n")
        alt = (os.environ.get("KARUSSELL_TAKT_REPO"), os.environ.get("KARUSSELL_TAKT_AUTOPILOT"))
        os.environ["KARUSSELL_TAKT_REPO"], os.environ["KARUSSELL_TAKT_AUTOPILOT"] = d, a
        try:
            gleich("messen: Takt 12 h aus Datei → 3 T nach dem letzten Post Alarm", messen(datetime.datetime(2026, 12, 6, 9, 30, tzinfo=utc))[0], True)
            gleich("messen: Takt 12 h → 10 h nach dem letzten Post still", messen(datetime.datetime(2026, 12, 3, 19, 30, tzinfo=utc))[0], False)
            gleich("messen: Takt-Zahl im Text", "Takt 12 h" in messen(datetime.datetime(2026, 12, 6, 9, 30, tzinfo=utc))[1], True)
            open(a, "w").write("# Vorgabe fehlt\n")
            gleich("messen: Vorgabe fehlt → Rückfall 24 h und der Text sagt es", ("Rückfall" in messen(datetime.datetime(2026, 12, 6, 9, 30, tzinfo=utc))[1], "Takt 24 h" in messen(datetime.datetime(2026, 12, 6, 9, 30, tzinfo=utc))[1]), (True, True))
            os.environ["KARUSSELL_TAKT_REPO"] = os.path.join(d, "gibtsnicht")
            gleich("messen: Queue fehlt → «unklar», nie still «ok»", messen(jetzt), (True, messen(jetzt)[1]))
            gleich("messen: Queue fehlt → Text beginnt mit KARUSSELL-TAKT: unklar", messen(jetzt)[1].startswith("KARUSSELL-TAKT: unklar"), True)
        finally:
            for k, v in zip(("KARUSSELL_TAKT_REPO", "KARUSSELL_TAKT_AUTOPILOT"), alt):
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
    # 5. Die echten Dateien: Vorgabe muss lesbar sein (sonst liest ein Umbau des Autopiloten still den Rückfall) und die Queue muss sich lesen lassen
    gleich("echte Vorgabe KARUSSELL_ABSTAND in social_autopilot.sh", takt_stunden()[1], "Datei")
    try:
        letzter, ready, zeilen = lesen(os.path.join(_repo(), "social", "ig_karussell.csv"))
        gleich("echte Queue: mindestens ein Post mit lesbarer Zeit", letzter is not None, True)
        gleich("echte Queue: Zeilen vorhanden", zeilen > 0, True)
    except OSError:
        gleich("echte Queue lesbar", "nicht lesbar", "lesbar")
    if not stumm:
        print("TEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"BESTANDEN ({n[0]} Prüfungen)"))
    return f


# Jede Schutzbedingung einzeln ausgebaut — der Test MUSS dabei rot werden (Skill messgeraet-zuerst).
MUTATIONEN = [
    ("Status-Präfix zu weit: posted-dup/… zählt als Post", 'st.startswith("posted-ig")', 'st.startswith("posted")'),
    ("Status-Präfix fehlt ganz (jede Zeile mit Datum zählt)", 'if st.startswith("posted-ig"):', "if True:"),
    ("Schwelle zu hoch (3 × Takt)", "SCHWELLE = 1.5 ", "SCHWELLE = 3.0 "),
    ("Schwelle = Takt (kein Spielraum)", "SCHWELLE = 1.5 ", "SCHWELLE = 1.0 "),
    ("Kante: >= statt >", "if age > schwelle_h:", "if age >= schwelle_h:"),
    ("Kein-Post-Fall still", "if letzter is None:\n        return True,", "if letzter is None:\n        return False,"),
    ("Müll-Zeitstempel wirft statt None", "    except ValueError:\n        return None\n    return t if", "    except KeyError:\n        return None\n    return t if"),
    ("Neuester Post wird nicht gewählt (erster zählt)", "if t and (letzter is None or t > letzter):", "if t and letzter is None:"),
    ("ready nicht gezählt", '        if st == "ready":\n            ready += 1\n', "        pass\n"),
    ("Vorrat-Hinweis immer", "if ready == 0:\n            hinweis", "if True:\n            hinweis"),
    ("Rückfall wird verschwiegen", 'if quelle != "Datei" else ""', 'if False else ""'),
    ("Queue-Fehler wird als ok gemeldet", 'return True, f"KARUSSELL-TAKT: unklar', 'return False, f"KARUSSELL-TAKT: unklar'),
    ("Takt fest 24 h (Vorgabe ignoriert)", "    if sek:\n        h = sek / 3600", "    if False:\n        h = sek / 3600"),
    ("Zukunft zählt als Alarm (Betrag statt Vorzeichen)", "age = (jetzt - letzter).total_seconds() / 3600", "age = abs((jetzt - letzter).total_seconds()) / 3600"),
]


PROBEN_MARKE = "# Jede Schutzbedingung einzeln ausgebaut"


def mutationen():
    # Nur der Teil VOR der Probenliste wird mutiert: die Liste selbst enthält die Suchtexte, und der Rest ist der Aufruf-Teil.
    quelltext = open(os.path.abspath(__file__), encoding="utf-8").read().split(PROBEN_MARKE)[0]
    ungefangen = []
    for name, alt, neu in MUTATIONEN:
        if quelltext.count(alt) != 1:
            ungefangen.append(f"{name}: Ersetzungsstelle kommt {quelltext.count(alt)}× vor (muss genau 1× stehen — die Probe ist selbst kaputt)")
            continue
        ns = {"__name__": "mutant", "__file__": os.path.abspath(__file__)}
        try:
            code = compile(quelltext.replace(alt, neu), "mutant", "exec")
        except SyntaxError as e:     # ein Mutant, der nicht einmal übersetzt, beweist nichts — die Probe ist kaputt
            ungefangen.append(f"{name}: Mutant ist kein gültiger Code ({e.msg}) — die Probe ist selbst kaputt")
            continue
        try:
            exec(code, ns)
            fehler = ns["test"](stumm=True)
        except Exception as e:   # eine Mutation, die den Test zur Laufzeit sprengt, ist «gefangen»
            fehler = [f"Ausnahme {type(e).__name__}"]
        print(("  gefangen   " if fehler else "  UNGEFANGEN ") + name + (f"  ({fehler[0][:70]})" if fehler else ""))
        if not fehler:
            ungefangen.append(name)
    print(f"MUTATIONEN: {len(MUTATIONEN) - len(ungefangen)}/{len(MUTATIONEN)} gefangen" + ("" if not ungefangen else " — UNGEFANGEN: " + "; ".join(ungefangen)))
    return 1 if ungefangen else 0


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(1 if test() else 0)
    if "--mutationen" in sys.argv:
        sys.exit(mutationen())
    alarm, text = messen()
    if alarm or "--alle" in sys.argv:
        print(text)
