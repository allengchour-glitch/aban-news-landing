#!/usr/bin/env python3
"""aban news — Qualitäts-Tor des Newsletter-Automaten (Weg B, Job C).

Prüft einen Automat-Entwurf (automation/entwurf-automat-JJJJ-MM-TT.md) gegen
die festen Regeln aus PLAN.md Phase 1 / AUTOMATION-KONZEPT.md §5 und schreibt
ein sichtbares Prüf-Protokoll + eine Status-JSON. VERSENDET NIE.

Checks (Pflicht = Tor fällt bei Verletzung):
  1  Quellen-Link pro Meldung vorhanden UND abrufbar (HTTP 200)
  2  Mindest-Anzahl: ≥3 Meldungen (nach Check 1 noch ≥3 übrig)
  3  Keine Alt-Versprechen («getestet», «von einem Menschen kuratiert», …)
  4  Format-Regeln: Betreff (≤60 Zeichen), «Heute in 20 Sekunden», Urteile,
     Tool-Abschnitt, Kennzeichnungs-Fusszeile, keine Produktions-Notizen
  5  Längen: Ausgabe 600–900 Wörter, Meldung ≤140 Wörter, Satz-Ø ≤18 Wörter
  6  Prompt vorhanden: Code-Block, [Platzhalter], Erwarteter Output,
     Aufwand- und Anpassen-Zeile
  7  Zahlen: jede Zahl einer Meldung steht in ihrer Quelle, jede Zahl in Betreff,
     Kurzbox und Tool-Abschnitt in einer der Quellen oder im Rohmaterial
     ([FEHLT] = Verstoss). GRENZE: Geprüft werden Ziffern und Links, nicht der
     Sinn der Sätze. Eine falsche Aussage ohne Zahl findet dieses Tor nicht.
  8  Fachbegriffe bei Erstnennung erklärt (Begriffsliste, ≤10-Wörter-Regel
     wird über Erklärungs-Muster im selben Satz geprüft)
  9  Preis-Check (aban-Preise falsch = Verstoss)
 11  Links: jeder Link der Ausgabe steht im Rohmaterial von heute, und die drei
     Meldungen haben verschiedene Quellen
Zusatz (nur Warnung):
     Preis-Check, Rest: €-Beträge neben Abo-Worten müssen €0/9/89/19/190/69 sein;
     andere €-Beträge werden zur Sichtung gelistet (Tool-Preise sind erlaubt)
 10  Dubletten-Check: Titel-Ähnlichkeit zu den Archiv-Ausgaben (archive/*.html)

Exit-Codes: 0 = Tor gelaufen (Ergebnis steht in der Status-JSON, auch bei
Sperre) · 1 = Tor selbst fehlerhaft (kein Entwurf, Datei unlesbar → S3).

    python3 automation/newsletter_gate.py [--entwurf PFAD] [--offline]
        [--out-status PFAD] [--out-protokoll PFAD]
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent

FUSSZEILE = ("Diese Ausgabe wurde mit KI recherchiert und geschrieben. "
             "Jede Meldung verlinkt ihre Quelle — prüfe alles gern selbst nach. "
             "Verantwortet von Allen Chour, Belp (Schweiz).")

ALT_VERSPRECHEN = [
    r"getestet",
    r"von einem menschen kuratiert",
    r"von hand kuratiert",
    r"handverlesen",
    r"ich lese jede quelle",
    r"selbst getestet",
    r"ehrlich getestet",
]

FACHBEGRIFFE = ["GPAI", "LLM", "Reasoning", "Inference", "Agent", "Token", "API",
                "Machine Learning", "Deep Learning", "Neuronales Netz"]

MIN_QUELLTEXT = 500  # Zeichen
PREISE_OK = {"0", "9", "89", "19", "190", "69"}
URTEILE = ("lohnt sich", "abwarten", "ignorieren")


# ---------------------------------------------------------------- Entwurf lesen
def parse_entwurf(text: str) -> dict:
    betreff = ""
    m = re.search(r"^Betreff:\s*(.+)$", text, re.M)
    if m:
        betreff = m.group(1).strip()
    updates = []
    for block in re.split(r"^## Update\s+\d+:\s*", text, flags=re.M)[1:]:
        teil = block.split("\n## ", 1)[0]
        titel = teil.splitlines()[0].strip() if teil.splitlines() else ""
        quelle = ""
        qm = re.search(r"^Quelle:\s*(https?://\S+)", teil, re.M)
        if qm:
            quelle = qm.group(1).strip().rstrip(").,")
        urteil = ""
        um = re.search(r"^Urteil:\s*(.+)$", teil, re.M)
        if um:
            urteil = um.group(1).strip().lower()
        updates.append({"titel": titel, "text": teil, "quelle": quelle,
                        "urteil": urteil,
                        "beispiel": bool(re.search(r"^Beispiel:", teil, re.M))})
    return {
        "betreff": betreff,
        "updates": updates,
        "box": "## Heute in 20 Sekunden" in text,
        "tool": bool(re.search(r"^## Tool des Tages, vorgestellt", text, re.M)),
        "prompt_abschnitt": bool(re.search(r"^## Prompt des Tages", text, re.M)),
        "fusszeile": FUSSZEILE in text,
        "quellen_stand": bool(re.search(r"^Quellen-Stand:", text, re.M)),
    }


def leser_text(text: str) -> str:
    """Text ohne interne Kopfzeilen (für Wort-/Satz-Messung)."""
    zeilen = [z for z in text.splitlines()
              if not z.startswith("# aban news — ENTWURF")
              and not z.startswith("> ")]
    return "\n".join(zeilen)


def woerter(s: str) -> int:
    return len(re.findall(r"\S+", s))


def satz_schnitt(s: str) -> float:
    saetze = [x for x in re.split(r"[.!?…]+", s) if len(x.split()) >= 3]
    if not saetze:
        return 0.0
    return sum(len(x.split()) for x in saetze) / len(saetze)


def zahlen(s: str) -> set[str]:
    """Zahlen normalisiert, Links zählen nicht mit: 100'000 = 100.000 = 100,000; 2,5 = 2.5."""
    s = re.sub(r"https?://\S+", " ", s)
    s = re.sub(r"(?<=\d)['’.,\u00a0\u202f](?=\d{3}(?!\d))", "", s)
    return {z.replace(",", ".") for z in re.findall(r"\d+(?:[.,]\d+)?", s)}


def links(s: str) -> set[str]:
    return {u.rstrip(").,;*_»\"'") for u in re.findall(r"https?://[^\s<>\]]+", s)}


def fetch_text(url: str, timeout: int = 12) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": "aban-news-bot/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        roh = r.read(600_000)
        status = r.status
    txt = roh.decode("utf-8", "replace")
    txt = re.sub(r"<script.*?</script>|<style.*?</style>", " ", txt, flags=re.S | re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    return status, re.sub(r"\s+", " ", html.unescape(txt))


# ---------------------------------------------------------------- Checks
def pruefe(entwurf_pfad: Path, offline: bool, roh: str = "") -> dict:
    text = entwurf_pfad.read_text(encoding="utf-8")
    d = parse_entwurf(text)
    checks: list[dict] = []

    def add(cid, name, status, details):
        checks.append({"id": cid, "name": name, "status": status,
                       "details": details})

    # 1 — Quellen vorhanden + abrufbar
    det1, quellen_ok, seiten = [], 0, {}
    for i, u in enumerate(d["updates"], 1):
        if not u["quelle"]:
            det1.append(f"Update {i} ({u['titel'][:40]}): KEIN Quellen-Link")
            continue
        if offline:
            quellen_ok += 1
            det1.append(f"Update {i}: Link vorhanden (offline — Abruf übersprungen)")
            continue
        try:
            status, inhalt = fetch_text(u["quelle"])
            seiten[u["quelle"]] = inhalt
            if status == 200 and len(inhalt.strip()) < MIN_QUELLTEXT:
                det1.append(f"Update {i}: {u['quelle']} → kaum Text (Cookie-Wand oder leere Seite?)")
            elif status == 200:
                quellen_ok += 1
                det1.append(f"Update {i}: {u['quelle']} → HTTP 200")
            else:
                det1.append(f"Update {i}: {u['quelle']} → HTTP {status}")
        except Exception as ex:  # noqa: BLE001
            det1.append(f"Update {i}: {u['quelle']} → nicht abrufbar ({ex})")
    add(1, "Quellen-Link pro Meldung (vorhanden + HTTP 200)",
        "pass" if d["updates"] and quellen_ok == len(d["updates"]) else "fail", det1)

    # 2 — Mindest-Anzahl
    add(2, "Mindestens 3 belastbare Meldungen",
        "pass" if quellen_ok >= 3 else "fail",
        [f"{quellen_ok} von {len(d['updates'])} Meldungen mit funktionierender Quelle "
         f"(Minimum: 3)"])

    # 3 — Alt-Versprechen
    det3 = []
    for muster in ALT_VERSPRECHEN:
        for treffer in re.finditer(muster, text, re.I):
            start = max(0, treffer.start() - 30)
            det3.append(f"«{muster}»: …{text[start:treffer.end()+20].strip()}…")
    add(3, "Keine Alt-Versprechen-Formulierungen",
        "fail" if det3 else "pass", det3 or ["keine Treffer"])

    # 4 — Format
    det4 = []
    if not d["betreff"]:
        det4.append("Betreff fehlt")
    elif len(d["betreff"]) > 60:
        det4.append(f"Betreff zu lang: {len(d['betreff'])} Zeichen (max. 60)")
    elif len(d["betreff"]) > 55:
        det4.append(f"Hinweis: Betreff {len(d['betreff'])} Zeichen (Formel: ~55)")
    if not d["box"]:
        det4.append("«Heute in 20 Sekunden»-Box fehlt")
    for i, u in enumerate(d["updates"], 1):
        if u["urteil"] not in URTEILE:
            det4.append(f"Update {i}: Urteil fehlt/ungültig («{u['urteil']}»)")
        if not u["beispiel"]:
            det4.append(f"Update {i}: Pflicht-Beispielsatz fehlt")
    if not d["tool"]:
        det4.append("Abschnitt «Tool des Tages, vorgestellt» fehlt")
    if not d["fusszeile"]:
        det4.append("Kennzeichnungs-Fusszeile fehlt oder Wortlaut abweichend")
    if not d["quellen_stand"]:
        det4.append("Zeile «Quellen-Stand:» fehlt (nur Hinweis)")
    kopf = "\n".join(text.splitlines()[:15])
    if re.search(r"^(Status|Topic-Mix|Format):", kopf, re.M):
        det4.append("Produktions-Notizen am Anfang (Status/Format/Topic-Mix) — verboten")
    pflicht4 = [x for x in det4 if not x.startswith("Hinweis") and "nur Hinweis" not in x]
    add(4, "Format-Regeln (Betreff, Box, Urteile, Tool, Fusszeile)",
        "fail" if pflicht4 else "pass", det4 or ["alle Format-Punkte erfüllt"])

    # 5 — Längen
    lt = leser_text(text)
    gesamt = woerter(lt)
    schnitt = satz_schnitt(lt)
    det5 = [f"Ausgabe: {gesamt} Wörter (Ziel 600–900)",
            f"Satzlänge Ø {schnitt:.1f} Wörter (Ziel ≤15, Grenze 18)"]
    ok5 = 600 <= gesamt <= 900 and schnitt <= 18
    for i, u in enumerate(d["updates"], 1):
        w = woerter(u["text"])
        det5.append(f"Update {i}: {w} Wörter (Ziel ≤120, Grenze 140)")
        if w > 140:
            ok5 = False
    add(5, "Längen (Ausgabe, Meldung, Sätze)", "pass" if ok5 else "fail", det5)

    # 6 — Prompt
    det6 = []
    abschnitt = ""
    m = re.search(r"^## Prompt des Tages(.*?)(?=^## |\Z)", text, re.M | re.S)
    if m:
        abschnitt = m.group(1)
    if not d["prompt_abschnitt"]:
        det6.append("Abschnitt «Prompt des Tages» fehlt")
    else:
        if "```" not in abschnitt:
            det6.append("Kein kopierbarer Code-Block")
        if not re.search(r"\[[^\]]+\]", abschnitt):
            det6.append("Keine [Platzhalter] im Prompt")
        for pflicht in ("Erwarteter Output:", "Aufwand:", "Anpassen:"):
            if pflicht not in abschnitt:
                det6.append(f"Zeile «{pflicht}» fehlt")
    add(6, "Prompt vorhanden (Block, Platzhalter, 3 Pflicht-Zeilen)",
        "fail" if det6 else "pass", det6 or ["Prompt vollständig"])

    # 7 — Zahlen gegen Quellen + [FEHLT]
    det7, verstoss = [], 0
    if "[FEHLT]" in text:
        verstoss += 1
        det7.append("[FEHLT]-Markierung im Entwurf (nicht belegbare Aussage)")
    for i, u in enumerate(d["updates"], 1):
        if offline:
            det7.append(f"Update {i}: Zahlen-Abgleich offline übersprungen")
            continue
        inhalt = seiten.get(u["quelle"])
        if inhalt is None:
            det7.append(f"Update {i}: Quelle nicht abrufbar — kein Abgleich möglich")
            verstoss += 1
            continue
        quell_zahlen = zahlen(inhalt)
        for z in sorted(zahlen(u["text"])):
            if z not in quell_zahlen:
                verstoss += 1
                det7.append(f"Update {i}: Zahl «{z}» steht NICHT in der Quelle")
    # Betreff, Kurzbox und Tool-Abschnitt: Zahlen müssen in einer Quelle oder im Rohmaterial stehen
    if not offline:
        erlaubt = zahlen(roh).union(*[zahlen(x) for x in seiten.values()])
        rest = d["betreff"]
        for kopf in ("Heute in 20 Sekunden", "Tool des Tages, vorgestellt"):
            km = re.search(rf"^## {kopf}(.*?)(?=^## |\Z)", text, re.M | re.S)
            rest += "\n" + (km.group(1) if km else "")
        for z in sorted(zahlen(rest) - erlaubt):
            verstoss += 1
            det7.append(f"Betreff, Kurzbox oder Tool: Zahl «{z}» steht in keiner Quelle")
    add(7, "Zahlen stehen in den Quellen",
        "fail" if verstoss else "pass", det7 or ["alle Zahlen in den Quellen gefunden"])

    # 11 — Links nur aus dem Rohmaterial, drei verschiedene Quellen
    bekannt = links(roh)
    det11 = [f"Link nicht im Rohmaterial: {u}" for u in sorted(links(text) - bekannt)]
    if len({u["quelle"] for u in d["updates"] if u["quelle"]}) < len(d["updates"]):
        det11.append("Mehrere Meldungen mit derselben Quelle")
    add(11, "Links aus dem Rohmaterial, verschiedene Quellen",
        "fail" if det11 else "pass", det11 or ["alle Links bekannt"])

    # 8 — Fachbegriffe erklärt
    det8 = []
    for begriff in FACHBEGRIFFE:
        m = re.search(rf"\b{re.escape(begriff)}\b", text)
        if not m:
            continue
        satz_start = text.rfind(".", 0, m.start()) + 1
        satz = text[satz_start:text.find(".", m.end()) + 1] if "." in text[m.end():] \
            else text[satz_start:]
        rest = satz[m.start() - satz_start:]
        erklaert = ("(" in rest[:60] or re.search(
            r"(heisst|heißt|bedeutet|also ein|also eine|kurz gesagt)", rest, re.I))
        det8.append(f"«{begriff}»: {'erklärt' if erklaert else 'NICHT erklärt'} "
                    "bei Erstnennung")
    add(8, "Fachbegriffe bei Erstnennung erklärt",
        "fail" if any("NICHT erklärt" in x for x in det8) else "pass",
        det8 or ["keine Begriffe aus der Liste verwendet"])

    # 9 — Preise (Warnung; Fail nur bei Abo-Kontext)
    det9, fail9 = [], False
    for m in re.finditer(r"(\d+(?:[.,]\d+)?)\s*€|€\s*(\d+(?:[.,]\d+)?)", text):
        betrag = (m.group(1) or m.group(2)).replace(",", ".").split(".")[0]
        kontext = text[max(0, m.start() - 60):m.end() + 30]
        if betrag in PREISE_OK:
            continue
        if re.search(r"(Premium|Pro-Abo|Founding|aban news|Abo)", kontext):
            fail9 = True
            det9.append(f"€{betrag} im Abo-Kontext — kein gültiger aban-Preis!")
        else:
            det9.append(f"€{betrag} (kein aban-Preis — vermutlich Tool-Preis, sichten)")
    add(9, "Preis-Check (aban-Preise exakt)", "fail" if fail9 else "pass",
        det9 or ["keine auffälligen €-Beträge"])

    # 10 — Dubletten (nur Warnung)
    det10 = []
    archiv = REPO / "archive"
    if archiv.exists():
        alte_titel = []
        for f in glob.glob(str(archiv / "*.html")):
            mm = re.match(r"\d+-\d{4}-\d{2}-\d{2}-(.+)\.html", Path(f).name)
            if mm:
                alte_titel.append(set(mm.group(1).split("-")))
        for u in d["updates"]:
            worte = set(re.findall(r"[a-zäöü]{4,}", u["titel"].lower()))
            for alt in alte_titel:
                if worte and len(worte & alt) / max(1, len(worte)) >= 0.6:
                    det10.append(f"«{u['titel'][:50]}» ähnelt einer Archiv-Ausgabe")
                    break
    add(10, "Dubletten-Check (Archiv, nur Warnung)", "pass",
        det10 or ["keine auffällige Titel-Ähnlichkeit"])

    if offline:
        checks[0]["details"].append("offline: Quellen nicht geprüft, Tor kann nicht bestehen")
    tor = not offline and all(c["status"] == "pass" for c in checks if c["id"] != 10)
    return {
        "datum": dt.date.today().isoformat(),
        "entwurf": entwurf_pfad.name,
        "checks": checks,
        "updates_gesamt": len(d["updates"]),
        "updates_mit_quelle_ok": quellen_ok,
        "zahlen_verstoesse": verstoss,
        "tor_bestanden": tor,
        "versand": "deaktiviert (Job F nicht aktiv — beehiiv Pro fehlt)",
    }


def protokoll(status: dict) -> str:
    zeilen = [f"# Prüf-Protokoll — Newsletter-Automat {status['datum']}",
              "",
              f"Entwurf: `{status['entwurf']}` · "
              f"Tor: **{'BESTANDEN' if status['tor_bestanden'] else 'NICHT BESTANDEN'}** · "
              f"Versand: {status['versand']}",
              ""]
    for c in status["checks"]:
        zeilen.append(f"## Check {c['id']}: {c['name']} — {c['status'].upper()}")
        for einzel in c["details"]:
            zeilen.append(f"- {einzel}")
        zeilen.append("")
    return "\n".join(zeilen)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--entwurf", default=None,
                    help="Pfad zum Entwurf (sonst der von heute)")
    ap.add_argument("--roh", default=None,
                    help="Rohmaterial (sonst news-roh-aktuell.md)")
    ap.add_argument("--offline", action="store_true",
                    help="keine Link-Abrufe (Trockenlauf ohne Netz)")
    ap.add_argument("--out-status", default=None)
    ap.add_argument("--out-protokoll", default=None)
    args = ap.parse_args()

    if args.entwurf:
        pfad = Path(args.entwurf)
    else:
        # Nur der Entwurf von heute: ein alter dürfte nie als heutige Ausgabe durchgehen
        pfad = ROOT / f"entwurf-automat-{dt.date.today().isoformat()}.md"
    today = dt.date.today().isoformat()
    status_pfad = Path(args.out_status) if args.out_status \
        else ROOT / f"automat-status-{today}.json"
    protokoll_pfad = Path(args.out_protokoll) if args.out_protokoll \
        else ROOT / f"pruef-protokoll-{today}.md"

    if not pfad or not pfad.exists():
        status = {"datum": today, "entwurf": None, "checks": [],
                  "updates_gesamt": 0, "updates_mit_quelle_ok": 0,
                  "zahlen_verstoesse": 0, "tor_bestanden": False,
                  "fehler": "Kein Entwurf vorhanden (Job B ohne Ergebnis)",
                  "versand": "deaktiviert (Job F nicht aktiv — beehiiv Pro fehlt)"}
        status_pfad.write_text(json.dumps(status, ensure_ascii=False, indent=2),
                               encoding="utf-8")
        protokoll_pfad.write_text(
            f"# Prüf-Protokoll — Newsletter-Automat {today}\n\n"
            "**FEHLER:** Kein Entwurf vorhanden — Job B hat nichts erzeugt "
            "(z. B. kein Gemini-Schlüssel). Tor nicht bestanden, Sperre S2/S3.\n",
            encoding="utf-8")
        print("::warning::Kein Entwurf — Status + Protokoll mit Fehlervermerk geschrieben.")
        return 0

    roh_pfad = Path(args.roh) if args.roh else ROOT / "news-roh-aktuell.md"
    roh = roh_pfad.read_text(encoding="utf-8") if roh_pfad.exists() else ""
    status = pruefe(pfad, args.offline, roh)
    status_pfad.write_text(json.dumps(status, ensure_ascii=False, indent=2),
                           encoding="utf-8")
    protokoll_pfad.write_text(protokoll(status), encoding="utf-8")
    print(f"Tor: {'BESTANDEN' if status['tor_bestanden'] else 'NICHT BESTANDEN'} — "
          f"Protokoll: {protokoll_pfad.name}, Status: {status_pfad.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
