#!/usr/bin/env python3
"""aban news — Versand-Sperren S1–S6 des Newsletter-Automaten (Weg B, Job D).

Wertet die Tor-Status-JSON (newsletter_gate.py) + die Schritt-Ergebnisse des
Workflow-Laufs aus und schreibt das Endergebnis ins Prüf-Protokoll und in die
Status-JSON. REGEL: Greift eine Sperre, geht NICHTS raus. In diesem Paket gibt
es ohnehin keinen Versand (Job F ist deaktiviert) — die Sperren entscheiden,
ob der Entwurf als versandfähiger Kandidat archiviert wird oder als
gesperrter Entwurf mit Begründung.

  S1 Quellen-Sperre       — eine Meldung ohne funktionierenden Quellen-Link
  S2 Mengen-Sperre        — weniger als 3 belastbare Meldungen nach allen Checks
  S3 Fehler-Sperre        — irgendein Schritt (A/B/C) endete mit Fehler
  S4 Plausibilitäts-Sperre — Selbstcheck/Tor fand nicht belegbare Aussagen
                            (Zahlen-Verstösse oder [FEHLT]-Markierungen)
  S6 Tor-Sperre           — das Qualitäts-Tor ist nicht bestanden, egal warum
  S5 Stopp-Sperre         — Notbremse aktiv: Datei automation/VERSAND-STOP
                            existiert (oder --stopp gesetzt)

Exit 0 auch bei aktiver Sperre (die Sperre ist ein Ergebnis, kein Crash).

    python3 automation/newsletter_sperren.py \
        --status automation/automat-status-JJJJ-MM-TT.json \
        --protokoll automation/pruef-protokoll-JJJJ-MM-TT.md \
        --schritt A=erfolg --schritt B=erfolg --schritt C=erfolg [--stopp]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STOPP_DATEI = ROOT / "VERSAND-STOP"

OK_WERTE = {"erfolg", "success"}
PFLICHT_SCHRITTE = ("A", "B", "C")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--status", required=True, help="Tor-Status-JSON (wird ergänzt)")
    ap.add_argument("--protokoll", default=None, help="Prüf-Protokoll (wird ergänzt)")
    ap.add_argument("--schritt", action="append", default=[],
                    help="Schritt-Ergebnis, z. B. A=erfolg (mehrfach)")
    ap.add_argument("--stopp", action="store_true",
                    help="Notbremse aktiv (vom Workflow-Schritt S5 gemeldet)")
    args = ap.parse_args()

    status_pfad = Path(args.status)
    sperren: list[dict] = []

    def sperre(sid: str, aktiv: bool, grund: str):
        sperren.append({"id": sid, "aktiv": aktiv, "grund": grund})

    # S5 zuerst — sie dominiert alle anderen Auswertungen
    stopp_aktiv = args.stopp or STOPP_DATEI.exists()
    sperre("S5", stopp_aktiv,
           "Stopp-Datei automation/VERSAND-STOP vorhanden" if stopp_aktiv
           else "keine Stopp-Datei")

    # Tor-Status laden; fehlt sie, ist das selbst ein Fehler (S3)
    status = None
    if status_pfad.exists():
        try:
            status = json.loads(status_pfad.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            status = None

    schritte = {}
    for eintrag in args.schritt:
        if "=" in eintrag:
            name, wert = eintrag.split("=", 1)
            schritte[name.strip().upper()] = wert.strip().lower()

    # S3 — alles, was nicht ausdrücklich gelungen ist, zählt als Fehler
    # (auch übersprungen, abgebrochen oder gar nicht gemeldet)
    fehler_schritte = [f"{n}={w}" for n, w in schritte.items() if w not in OK_WERTE]
    fehler_schritte += [f"{n}=nicht gemeldet" for n in PFLICHT_SCHRITTE if n not in schritte]
    if status is None:
        fehler_schritte.append("Tor-Status fehlt/unlesbar")
    if status is not None and status.get("fehler"):
        fehler_schritte.append(f"Tor: {status['fehler']}")
    sperre("S3", bool(fehler_schritte),
           "; ".join(fehler_schritte) if fehler_schritte
           else "alle Schritte ohne Fehler")

    if status is None:
        status = {"datum": dt.date.today().isoformat(), "entwurf": None,
                  "checks": [], "updates_gesamt": 0, "updates_mit_quelle_ok": 0,
                  "zahlen_verstoesse": 0, "tor_bestanden": False}

    checks = {c.get("id"): c.get("status") for c in status.get("checks", [])}

    # S1 — Quellen
    sperre("S1", checks.get(1) == "fail",
           "mindestens eine Meldung ohne funktionierenden Quellen-Link"
           if checks.get(1) == "fail" else "alle Meldungen mit Quelle")

    # S2 — Menge
    ok = status.get("updates_mit_quelle_ok", 0)
    sperre("S2", ok < 3,
           f"nur {ok} belastbare Meldungen (Minimum 3)" if ok < 3
           else f"{ok} belastbare Meldungen")

    # S4 — Plausibilität
    verst = status.get("zahlen_verstoesse", 0)
    sperre("S4", checks.get(7) == "fail" or verst > 0,
           f"{verst} nicht belegbare Zahlen/Aussagen" if verst
           else ("Zahlen-Check des Tors nicht bestanden"
                 if checks.get(7) == "fail" else "Zahlen in den Quellen gefunden"))

    # S6 — das Tor als Ganzes: jede durchgefallene Prüfung sperrt
    durch = [str(c.get("id")) for c in status.get("checks", []) if c.get("status") == "fail"]
    tor = status.get("tor_bestanden") is True
    sperre("S6", not tor, "Tor bestanden" if tor else
           "Tor nicht bestanden" + (f" (Prüfung {', '.join(durch)})" if durch else ""))

    aktiv = [s for s in sperren if s["aktiv"]]
    status["sperren"] = sperren
    status["sperren_aktiv"] = [s["id"] for s in aktiv]
    status["ergebnis"] = ("SPERRE — Entwurf wird NICHT versendet "
                          "(gesperrt archiviert)" if aktiv else
                          "KEINE SPERRE — Entwurf als Kandidat archiviert "
                          "(Versand bleibt deaktiviert, Job F fehlt)")
    status["versand"] = "deaktiviert (Job F nicht aktiv — beehiiv Pro fehlt)"
    status_pfad.write_text(json.dumps(status, ensure_ascii=False, indent=2),
                           encoding="utf-8")

    if args.protokoll:
        p = Path(args.protokoll)
        with p.open("a", encoding="utf-8") as f:
            f.write("\n## Versand-Sperren S1–S6 (Job D)\n\n")
            for s in sperren:
                f.write(f"- **{s['id']}**: {'AKTIV ⛔' if s['aktiv'] else 'offen'} "
                        f"— {s['grund']}\n")
            f.write(f"\n**Ergebnis: {status['ergebnis']}**\n")

    print("Sperren aktiv: " + (", ".join(status["sperren_aktiv"]) or "keine"))
    print(f"Ergebnis: {status['ergebnis']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
