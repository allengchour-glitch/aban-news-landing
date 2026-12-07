#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""manuell_tausch.py — drei Wearable-Hauptbilder, bei denen das Werkzeug kein (oder ein falsches) Ersatzbild fand (07.12.2026).

WARUM VON HAND: `automation/bild_heilversprechen.py` verwirft Ersatzbilder mit zu vielen Wörtern (WORTGRENZE) und liest nur
Englisch. Gesichtet am Kontaktbogen (07.12. 06:30 UTC):
  - multifunktions-smartwatch-fur-kinder-604700: Hauptbild «Uric acid 218 / Blood lipids 3.28», Vorschlag Bild 10 trug chinesisch
    «血压 · 正在测量» (Blutdruck wird gemessen) — die OCR sieht kein Chinesisch. Gewählt: Bild 3 (Stahlarmband, nur «Health Monitoring»).
  - outdoor-smartwatch-mit-gesundheitsfunktionen-600300: Bilder 1–3/5/9 listen Blood oxygen/Blood Pressure; Bild 4 zeigt nur Armband +
    «127+ sports modes · GPS · Sleep Monitoring». Gewählt: Bild 4.
  - smartwatch-fur-sport-und-gesundheitsuberwachun-917696: Bilder 1–3/5/6 tragen den Banner «Blood lipids · Blood pressure · Blood sugar»
    und das Abzeichen «ECG+PPG»; Bild 4 hat weder Banner noch Abzeichen (nur Anzeigewert auf dem Zifferblatt). Gewählt: Bild 4.

WAS ES TUT: productReorderMedia (Medium an Position 0), liest featuredMedia zurück und schreibt die Ledger-Zeile im Format des Werkzeugs
(`handle \t GETAUSCHT:<grund> \t zeit \t alt->neu`) — der Rückweg ist derselbe wie dort: productReorderMedia(id=alt, newPosition 0).
Idempotent (ist das Wunschbild schon Hauptbild, passiert nichts). Die alten KEIN-ERSATZ-Zeilen derselben Handles werden ersetzt,
damit ein Handle genau einen Zustand hat. Sicherung der Reihenfolge: sicherung_medienreihenfolge.json (gleicher Ordner).
Eimer-Etikette über `gql` aus kollektion_accessoires_fix (ruft eimer_etikette.nachlauf).

  python3 dropship/bild-heilversprechen-wearable-0712/manuell_tausch.py            # Trockenlauf (zeigt nur)
  SCHARF=1 python3 dropship/bild-heilversprechen-wearable-0712/manuell_tausch.py   # schreibt, liest zurück
"""
import datetime
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(ROOT, "automation"))

SCHARF = os.environ.get("SCHARF") == "1"
LEDGER = os.path.join(ROOT, "dropship", "_bild_heilversprechen_wearable.txt")
SICHERUNG = os.path.join(HIER, "sicherung_medienreihenfolge.json")

# handle -> (Position des gewünschten Bildes, 1-basiert wie im Bericht, Grund)
WAHL = {
    "multifunktions-smartwatch-fur-kinder-604700": (3, "manuell:uric acid,blood glucose,blood lipids"),
    "outdoor-smartwatch-mit-gesundheitsfunktionen-600300": (4, "manuell:blood oxygen,blood pressure"),
    "smartwatch-fur-sport-und-gesundheitsuberwachun-917696": (4, "manuell:ecg,blood pressure,blood sugar"),
}


def plan(sich):
    """Rein: [(handle, produkt_id, alt_id, neu_id, grund)] aus der Sicherung. Bricht ab, wenn die Position nicht existiert."""
    aus = []
    for h, (pos, grund) in WAHL.items():
        p = sich["produkte"][h]
        if not (1 <= pos <= len(p["medien"])) or p["medien"][pos - 1]["typ"] != "IMAGE":
            raise SystemExit(f"{h}: Position {pos} ist kein Bild in der Sicherung")
        aus.append((h, p["id"], p["hauptbild"], p["medien"][pos - 1]["id"], grund))
    return aus


def ledger_neu(zeilen, neue):
    """Rein: ersetzt vorhandene Zeilen der Handles in `neue` (dict handle -> Zeile) und hängt fehlende an. Reihenfolge der übrigen bleibt."""
    aus, gesehen = [], set()
    for z in zeilen:
        h = z.split("\t")[0]
        if h in neue:
            if h not in gesehen:
                aus.append(neue[h])
                gesehen.add(h)
            continue
        aus.append(z)
    for h, z in neue.items():
        if h not in gesehen:
            aus.append(z)
    return aus


def main():
    from kollektion_accessoires_fix import gql
    sich = json.load(open(SICHERUNG, encoding="utf-8"))
    neue = {}
    for h, pid, alt, neu, grund in plan(sich):
        ist = ((gql("query($id:ID!){ product(id:$id){ featuredMedia{id} } }", {"id": pid})["product"] or {}).get("featuredMedia") or {}).get("id")
        if ist == neu:
            print("schon Hauptbild:", h)
            neue[h] = "\t".join((h, "GETAUSCHT:" + grund, f"{datetime.datetime.utcnow():%Y-%m-%dT%H:%MZ}", f"{alt}->{neu}"))
            continue
        if ist != alt:
            print("⚠️ Hauptbild weder alt noch neu — nichts angefasst:", h)
            continue
        if not SCHARF:
            print("DRY: würde", neu, "an Position 0 setzen:", h)
            continue
        r = gql("mutation($id:ID!,$m:[MoveInput!]!){ productReorderMedia(id:$id, moves:$m){ job{id} mediaUserErrors{message} } }",
                {"id": pid, "m": [{"id": neu, "newPosition": "0"}]})
        ue = r["productReorderMedia"]["mediaUserErrors"]
        jetzt = None
        for _ in range(6):
            time.sleep(2)
            jetzt = ((gql("query($id:ID!){ product(id:$id){ featuredMedia{id} } }", {"id": pid})["product"] or {}).get("featuredMedia") or {}).get("id")
            if jetzt == neu:
                break
        if ue or jetzt != neu:
            print("⚠️ FEHLER", h, ue or f"zurückgelesen {jetzt}")
            continue
        print("✅ getauscht + zurückgelesen:", h)
        neue[h] = "\t".join((h, "GETAUSCHT:" + grund, f"{datetime.datetime.utcnow():%Y-%m-%dT%H:%MZ}", f"{alt}->{neu}"))
    if SCHARF and neue:
        zeilen = [z.rstrip("\n") for z in open(LEDGER, encoding="utf-8")] if os.path.exists(LEDGER) else []
        with open(LEDGER, "w", encoding="utf-8") as f:
            f.write("\n".join(ledger_neu(zeilen, neue)) + "\n")
        print("Ledger:", len(neue), "Zeilen gesetzt/ersetzt")


if __name__ == "__main__":
    main()
