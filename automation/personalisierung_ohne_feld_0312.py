#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""personalisierung_ohne_feld_0312.py — Produkte, die ausdrücklich Foto/Namen/Gravur der Kundin versprechen, obwohl der Shop keinen Eingabeweg hat, bis zur Klärung auf DRAFT (03.12.2026, Top-Landeseiten-QA, Bündel B04).

BEFUND (Prüfer + unabhängige Nachstellung, Admin-API, 03.12. ~09:40 UTC): CJ führt diese Ware als Personalisierungsprodukte (`productType DIY_PRODUCT` / `customizationVersion 2`), die alten Importer lassen DIY absichtlich durch (MOQ-Wache vom 11.07., Kundenangaben waren damals
kein Thema). Der Shop hat KEIN Eingabefeld (keine Line-Item-Property, kein Upload, kein Warenkorb-Notizfeld, keine App), und `cj_order_engine.py` gibt keinen Kundenwunsch an CJ weiter. Wer «Lade dein Lieblingsfoto hoch», «mit 1, 2 oder 3 Namen personalisieren»
oder «Buchstaben von A bis Z wählbar» liest und bestellt, kann den Wunsch nirgends angeben — und personalisierte Ware ist laut Rückgaberichtlinie von der Rückgabe ausgeschlossen. GEMESSEN: 0 Bestellungen dieser Produkte (alle 50 Bestellungen gelesen).
Dasselbe hatte ich am Morgen für das «Personalisierte Boho Foto-Wandbild» getan (DRAFT + Tag `personalisierung-ohne-upload-0312`, steht in `cj_versand_ch_revive.RISIKO`, kein Rückholer reaktiviert es).

WAS ES TUT: die 14 Produkte der Liste PLAN (Text oder Titel verlangt ausdrücklich Foto/Namen/Gravur/Buchstaben; per Hand an Titel + Beschreibung gelesen) → DRAFT + Tag `personalisierung-ohne-upload-0312`. Nicht in der Liste (bewusst): Fotorahmen und Foto-Halter
(«Lieblingsfoto» = das Foto, das man selbst einlegt), Geräte mit «hochladen» (Smartwatch, Übersetzungsstift, Hologramm-Display), «Malen nach Zahlen»-Sets mit fester Vorlage (auch wenn der CJ-Text «Lieblingsfotos» sagt), «Personalisierbar durch eigenes Handanlegen»,
Herzfotoanhänger (Foto-Medaillon). Die breitere Klasse (≈ 206 aktive CJ-Artikel mit Personalisierungswort im Titel, u. a. 62 «Personalisierte Armbänder», 39 Ringe, 31 Ketten, «Gravur»-Welt) ist ein Sortiments-Entscheid des Betreibers (siehe Bericht).
Vorher-Zustand je Produkt im Ledger `dropship/personalisierung-ohne-feld-0312.json`.

  python3 automation/personalisierung_ohne_feld_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/personalisierung_ohne_feld_0312.py      # DRAFT + Tag, liest per nodes(ids:) zurück
  SCHARF=1 python3 automation/personalisierung_ohne_feld_0312.py --zurueck
  python3 automation/personalisierung_ohne_feld_0312.py --pruefen     # eine Zeile «PERSONALISIERUNG-OHNE-FELD: …» (nur lesen)
  python3 automation/personalisierung_ohne_feld_0312.py --selbsttest
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "personalisierung-ohne-feld-0312.json")
TAG = "personalisierung-ohne-upload-0312"

# (Handle, was der Text/Titel verlangt)
PLAN = [
    ("pailletten-kissenbezug-mit-wunschfoto-a62575", "«dein Lieblingsfoto hochzuladen»"),
    ("individuelles-kissen-mit-haustierfoto-bad75c", "«Lade einfach dein Lieblingsfoto hoch»"),
    ("personalisiertes-pailletten-kissen-mit-foto-325cf4", "«Einfach ein Bild vom Handy hochladen»"),
    ("individuelles-3d-kissen-mit-foto-266880", "«Kontaktiere unseren Kundendienst für eine persönliche Offerte» (Titel: mit Foto)"),
    ("individuelles-foto-kissen-972864", "«mit einem eigenen Foto personalisiert»"),
    ("personalisierte-photo-sequenz-kissenbezug-gold-650112", "«Personalisierbar mit deiner eigenen Photo»"),
    ("digitales-olgemalde-nach-foto-524800", "«Verwandle deine Lieblingsfotos …» (Handle: nach Foto)"),
    ("digitales-olgemalde-nach-foto-individuell-580160", "«Individuelles Ölgemälde nach deinem eigenen Foto»"),
    ("edelstahl-armband-mit-buchstaben-603400", "«mit einem, zwei oder drei Namen personalisieren lassen»"),
    ("rhinestone-buchstaben-armband-637300", "«Strass-Buchstaben von A bis Z wählbar»"),
    ("armreif-mit-personalisierbarem-namen-630900", "«Mit Gravur personalisierbar» (Titel: personalisierbarem Namen)"),
    ("herrenarmband-aus-leder-mit-gravur-633600", "«Mit Gravur personalisierbar»"),
    ("familienstammbaum-leinwandbild-mit-wunschnamen-639744", "«Personalisierbar mit Wunschnamen»"),
    ("besticktes-pluschhaschen-mit-wunschnamen-622500", "Titel: mit Wunschnamen"),
]

Q_H = 'query($h:String!){ productByHandle(handle:$h){ id handle title status tags } }'
Q_N = 'query($i:[ID!]!){ nodes(ids:$i){ ... on Product{ id handle status tags } } }'
M_U = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id } userErrors{ field message } } }'
M_TA = 'mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id,tags:$t){ userErrors{ field message } } }'
M_TR = 'mutation($id:ID!,$t:[String!]!){ tagsRemove(id:$id,tags:$t){ userErrors{ field message } } }'


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")
    handles = [h for h, _ in PLAN]
    gleich("14 Produkte", len(PLAN), 14)
    gleich("Handles eindeutig", len(set(handles)), len(handles))
    gleich("kein Selbst-gestalten-/Editor-Produkt in der Liste", [h for h in handles if "selbst-gestalten" in h or "selbstgestalten" in h or "zum-selbst" in h], [])
    gleich("kein Fotorahmen/Foto-Halter in der Liste", [h for h in handles if re.search(r"rahmen|halter|anhanger|smartwatch", h)], [])
    gleich("kein Rizinus-Produkt in der Liste", [h for h in handles if "rizinus" in h], [])
    try:
        revive = open(os.path.join(HIER, "cj_versand_ch_revive.py"), encoding="utf-8").read()
        gleich("Tag steht in cj_versand_ch_revive.RISIKO (kein Rückholer reaktiviert)", TAG in revive, True)
    except OSError:
        f.append("cj_versand_ch_revive.py nicht lesbar")
    gleich("Tag-Name", TAG, "personalisierung-ohne-upload-0312")
    gleich("jede Zeile nennt, was verlangt wird", all(len(w) > 8 for _, w in PLAN), True)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    prod = []
    for h, wort in PLAN:
        p = (gql(Q_H, {"h": h}) or {}).get("productByHandle")
        if not p:
            print(f"{h}: nicht gefunden — übersprungen")
            continue
        prod.append((p, wort))
    if "--pruefen" in argv:
        aktiv = [p["handle"][:36] for p, _ in prod if p["status"] == "ACTIVE"]
        print("PERSONALISIERUNG-OHNE-FELD: " + (f"alle {len(prod)} Produkte mit ausdrücklichem Versprechen sind aus dem Verkauf" if not aktiv else f"{len(aktiv)} noch aktiv: " + ", ".join(aktiv)))
        return 1 if aktiv else 0
    ledger = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
    rc = 0
    ids = []
    for p, wort in prod:
        if rueck:
            if p["status"] == "ACTIVE" and TAG not in p["tags"]:
                print(f"{p['handle'][:48]}: schon ACTIVE ohne Tag — nichts zu tun")
                continue
            print(f"{p['handle'][:48]}: {p['status']} → ACTIVE, Tag weg" + ("" if scharf else "  (TROCKEN)"))
        else:
            if p["status"] != "ACTIVE" and TAG in p["tags"]:
                print(f"{p['handle'][:48]}: schon DRAFT + Tag — nichts zu tun")
                ids.append(p["id"])
                continue
            if p["status"] != "ACTIVE":
                print(f"{p['handle'][:48]}: Status {p['status']} (nicht aktiv) — nicht angefasst")
                continue
            print(f"{p['handle'][:48]}: ACTIVE → DRAFT + Tag · Versprechen {wort}" + ("" if scharf else "  (TROCKEN)"))
        if not scharf:
            continue
        if not rueck:
            ledger[p["handle"]] = {"id": p["id"], "status_vorher": p["status"], "tags_vorher": p["tags"], "versprechen": wort}
            json.dump(ledger, open(LEDGER, "w"), ensure_ascii=False, indent=1)
        r = gql(M_U, {"p": {"id": p["id"], "status": "ACTIVE" if rueck else "DRAFT"}})["productUpdate"]
        if r["userErrors"]:
            print("  FEHLER productUpdate", r["userErrors"])
            rc = rc or 2
            continue
        r = gql(M_TR if rueck else M_TA, {"id": p["id"], "t": [TAG]})["tagsRemove" if rueck else "tagsAdd"]
        if r["userErrors"]:
            print("  FEHLER Tag", r["userErrors"])
            rc = rc or 2
            continue
        ids.append(p["id"])
    if scharf and ids:
        ok = False
        for _ in range(8):
            time.sleep(2.5)
            nodes = gql(Q_N, {"i": ids})["nodes"]
            ok = all((n["status"] == ("ACTIVE" if rueck else "DRAFT")) and ((TAG not in n["tags"]) if rueck else (TAG in n["tags"])) for n in nodes if n)
            if ok:
                break
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{len(ids)} Produkte per nodes(ids:)")
        rc = rc or (0 if ok else 2)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
