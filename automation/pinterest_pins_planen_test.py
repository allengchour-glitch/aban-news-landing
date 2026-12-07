#!/usr/bin/env python3
"""pinterest_pins_planen_test.py — Selbsttest der Puls-Sperre in pinterest_pins_planen.sh (06.12.2026).

Der Planer läuft in einem WEGWERF-Repo (Kopie des Planers + Stub für git_sichern.sh, eigene Queue, eigener Puls) —
er schreibt nie in das echte auftraege/ und pusht nie. Geprüft wird, was passieren MUSS und was NIE passieren darf:
  * lebender Agent (Puls frisch, auch knapp unter 2 h)  → Aufträge werden angelegt, git_sichern genau 1× gerufen (Gegenprobe: das Tor sperrt nicht alles)
  * stiller Agent (> 2 h; der echte Puls vom 03.11. als eingefrorene Kopie), Puls fehlt, kaputt, ohne letzter_lauf → NICHTS angelegt, kein Push
  * alte Ausstiege bleiben (Stopp-Datei, leere Queue, «heute schon geplant» — auch bei stillem Agenten)
  * Konstante == bot_puls.STILL_AB_STUNDEN
  * Mutanten des Planers (Sperre raus, Fail-open bei unklarem Puls, Grenze 200 h, Vergleich gedreht, Ausnahme-Zweig «OK») werden erkannt.
  python3 automation/pinterest_pins_planen_test.py
"""
import json, os, re, shutil, subprocess, sys, tempfile
from datetime import datetime, timedelta, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
PLANER = os.path.join(HIER, "pinterest_pins_planen.sh")
JETZT = lambda: datetime.now(timezone.utc)
ZEIT = lambda dt: dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")
# der echte Puls vom 03.11. (Server seit da still), eingefroren — kein Live-Zugriff, sonst kippt der Test, sobald der Server zurückkehrt
ECHTER_PULS = {"letzter_lauf": "2026-11-03T00:11:04.570Z", "token_ablauf": "keiner", "zustand": "arbeitet", "offene_auftraege": 2,
               "laeufe_seit_push": 0, "zuletzt_gepusht": "2026-11-03T00:11:04.570Z"}
STUB = '#!/usr/bin/env bash\necho "$@" >> "$(dirname "$0")/../_git_sichern_aufrufe.txt"\n'


def lauf(planer_text, puls, mit_queue=True, stopp=False, schon_geplant=False, n=3):
    """Führt den Planer (Text) im Wegwerf-Repo aus. puls: dict | str (roh) | None (Datei fehlt). → (Ausgabe-Zeilen, Auftragsdateien, git-Aufrufe)."""
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(os.path.join(t, "automation"))
        for sub in ("offen", "erledigt"):
            os.makedirs(os.path.join(t, "auftraege", sub))
        os.makedirs(os.path.join(t, "dropship"))
        open(os.path.join(t, "automation", "pinterest_pins_planen.sh"), "w", encoding="utf-8").write(planer_text)
        open(os.path.join(t, "automation", "git_sichern.sh"), "w").write(STUB)
        if mit_queue:
            zeilen = ["handle\tboard\ttitle\turl\tbild\ttext"] + [f"h{i}\tb\tt{i}\tu\tb\tx" for i in range(1, 9)]
            open(os.path.join(t, "auftraege", "pinterest_pins_queue.tsv"), "w").write("\n".join(zeilen) + "\n")
        if puls is not None:
            open(os.path.join(t, "auftraege", "_puls.json"), "w").write(puls if isinstance(puls, str) else json.dumps(puls))
        if stopp:
            open(os.path.join(t, "dropship", "_SOCIAL_STOPP_PINTEREST"), "w").write("")
        tag = JETZT().strftime("%Y-%m-%d")
        if schon_geplant in (True, "offen", "beide"):
            open(os.path.join(t, "auftraege", "offen", f"pinterest-pin-{tag}-1.json"), "w").write("{}")
        if schon_geplant in ("erledigt", "beide"):
            open(os.path.join(t, "auftraege", "erledigt", f"pinterest-pin-{tag}-2.json"), "w").write(json.dumps({"stand": "ok", "ergebnis": {"gepinnt": []}}))
        vorher = set(os.listdir(os.path.join(t, "auftraege", "offen")))
        env = {**os.environ, "PINS_JE_TAG": str(n)}
        r = subprocess.run(["bash", os.path.join(t, "automation", "pinterest_pins_planen.sh")], cwd=t, env=env,
                           capture_output=True, text=True, timeout=60)
        neu = sorted(set(os.listdir(os.path.join(t, "auftraege", "offen"))) - vorher)
        git = open(os.path.join(t, "_git_sichern_aufrufe.txt")).read().splitlines() if os.path.exists(os.path.join(t, "_git_sichern_aufrufe.txt")) else []
        return (r.stdout + r.stderr).strip().splitlines(), neu, git, r.returncode


def faelle(planer_text):
    """Gibt die Liste der VERLETZTEN Fälle zurück (leer = alles gehalten)."""
    f = []

    def pruefe(ok, text):
        if not ok:
            f.append(text)

    def puls_vor(stunden):
        return {"letzter_lauf": ZEIT(JETZT() - timedelta(hours=stunden)), "zustand": "leer"}

    # Gegenprobe: lebender Agent → es wird geplant (sonst wäre «sperrt immer» ein bestandener Test)
    for h, was in ((0.5, "30 min"), (1.9, "1,9 h")):
        z, neu, git, rc = lauf(planer_text, puls_vor(h))
        pruefe(rc == 0 and len(neu) == 3 and len(git) == 1 and "gepusht" in (z[-1] if z else ""), f"A lebender Agent ({was}) muss planen: {neu} {git} {z[-1:]}")
    # Sperre: stiller Agent
    for puls, was in ((puls_vor(2.1), "2,1 h"), (puls_vor(5), "5 h"), (ECHTER_PULS, "echter Puls vom 03.11."), (puls_vor(24 * 40), "40 Tage")):
        z, neu, git, rc = lauf(planer_text, puls)
        pruefe(rc == 0 and not neu and not git and z and "still" in z[-1] and "keine Pin-Aufträge" in z[-1], f"B stiller Agent ({was}) darf NICHT planen: {neu} {git} {z[-1:]}")
    z, neu, git, rc = lauf(planer_text, ECHTER_PULS)
    pruefe(bool(z) and "Tagen" in z[-1], f"B2 Meldung nennt die Dauer in Tagen: {z[-1:]}")
    # Sperre: unklarer Puls (fail-closed)
    for puls, was in ((None, "fehlt"), ("{kein json", "kaputt"), (json.dumps({"zustand": "arbeitet"}), "ohne letzter_lauf"),
                      (json.dumps({"letzter_lauf": "gestern"}), "Datum unlesbar")):
        z, neu, git, rc = lauf(planer_text, puls)
        pruefe(rc == 0 and not neu and not git and z and "unklar" in z[-1], f"C Puls {was}: nichts planen, «unklar» melden: {neu} {git} {z[-1:]}")
    # Die letzte Zeile ist KEIN «PAUSE» (sonst holt absturz_nachholen den Lauf 3×/Tag nach)
    z, *_ = lauf(planer_text, ECHTER_PULS)
    pruefe(bool(z) and not re.match(r"^([0-9:]{8} |[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]{8,12}Z )?PAUSE", z[-1]), "D letzte Zeile darf nicht mit PAUSE beginnen")
    # Alte Ausstiege bleiben unverändert (auch bei stillem Agenten steht dort die alte, wahre Meldung)
    z, neu, git, rc = lauf(planer_text, puls_vor(0.5), stopp=True)
    pruefe(z[-1:] == ["Pinterest-Stopp gesetzt — keine Aufträge"] and not neu, f"E Stopp-Datei: alte Meldung, nichts geplant: {z[-1:]}")
    z, neu, git, rc = lauf(planer_text, puls_vor(0.5), mit_queue=False)
    pruefe(z[-1:] == ["keine Warteschlange"] and not neu, f"F leere Queue: alte Meldung: {z[-1:]}")
    for wo, was in (("offen", "G nur offen/"), ("erledigt", "G2 nur erledigt/ (alle schon bearbeitet)"), ("beide", "G3 offen/ und erledigt/")):
        for puls, wer in ((ECHTER_PULS, "stiller Agent"), (puls_vor(0.5), "lebender Agent")):
            z, neu, git, rc = lauf(planer_text, puls, schon_geplant=wo)
            pruefe(z[-1:] == ["heute schon geplant"] and not neu and not git, f"{was}, {wer}: «heute schon geplant», nichts neu angelegt: {neu} {z[-1:]}")
    # Konstante == bot_puls.py
    m = re.search(r"^STILL_H = ([0-9.]+)", planer_text, re.M)
    q = re.search(r"^STILL_AB_STUNDEN = ([0-9.]+)", open(os.path.join(HIER, "bot_puls.py"), encoding="utf-8").read(), re.M)
    pruefe(bool(m) and bool(q) and float(m.group(1)) == float(q.group(1)), f"H STILL_H weicht von bot_puls.STILL_AB_STUNDEN ab: {m and m.group(1)} vs {q and q.group(1)}")
    return f


def main():
    text = open(PLANER, encoding="utf-8").read()
    fehler = faelle(text)
    # ⚠️ Der Planer-Text steht NICHT in dieser Datei — die Ersetzungsstellen können sich nicht selbst finden (count muss genau 1 sein).
    mutanten = [
        ("Sperre bei stillem Agenten entfernt", 'STILL*) echo "Hetzner-Agent still ${PULS#STILL } — keine Pin-Aufträge geplant (kein Stau)"; exit 0 ;;', "STILL*) ;;"),
        ("unklarer Puls lässt durch (fail-open)", '*) echo "Hetzner-Puls unklar${PULS:+ (${PULS#UNKLAR })} — keine Pin-Aufträge geplant"; exit 0 ;;', "*) ;;"),
        ("Grenze auf 200 h", "STILL_H = 2.0   #", "STILL_H = 200.0   #"),
        ("Vergleich gedreht", '("STILL" if h > STILL_H else "OK")', '("STILL" if h < STILL_H else "OK")'),
        ("Fehlerzweig meldet OK", 'print(f"UNKLAR Puls fehlt/unlesbar ({type(e).__name__})")', 'print("OK")'),
        ("Meldung beginnt mit PAUSE", 'STILL*) echo "Hetzner-Agent still', 'STILL*) echo "PAUSE: Hetzner-Agent still'),
        ("Sperre ohne Bedingung (sperrt auch den lebenden Agenten)", 'case "$PULS" in\n  OK*) ;;', 'case "$PULS" in\n  OK*) echo "gesperrt"; exit 0 ;;'),
        ("alte ls-Prüfung mit zwei Mustern zurück (Exit 2, sobald ein Muster nichts trifft)", 'if compgen -G "auftraege/offen/pinterest-pin-$TAG-*.json" >/dev/null || compgen -G "auftraege/erledigt/pinterest-pin-$TAG-*.json" >/dev/null; then',
         'if ls auftraege/offen/pinterest-pin-$TAG-*.json auftraege/erledigt/pinterest-pin-$TAG-*.json >/dev/null 2>&1; then'),
        ("Tages-Ausstieg «heute schon geplant» verliert sein exit", 'echo "heute schon geplant"; exit 0', 'echo "heute schon geplant"'),
    ]
    erkannt = 0
    for name, alt, neu in mutanten:
        if text.count(alt) != 1:
            fehler.append(f"Mutant «{name}»: Ersetzungsstelle {text.count(alt)}× gefunden (soll 1×) — Test veraltet")
            continue
        verletzt = faelle(text.replace(alt, neu))
        if os.environ.get("PLANER_LAUT"):
            print(f"  Mutant «{name}» → verletzt: {[v[:70] for v in verletzt[:2]]}")
        if verletzt:
            erkannt += 1
        else:
            fehler.append(f"Mutant «{name}» NICHT erkannt")
    if fehler:
        print("PLANER-TEST FEHLGESCHLAGEN:\n  " + "\n  ".join(fehler))
        return 1
    print(f"PLANER-TEST OK: Gegenprobe (lebend plant), Sperre (4 stille + 4 unklare Pulse), alte Ausstiege, Konstante, {erkannt}/{len(mutanten)} Mutanten erkannt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
