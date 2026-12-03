#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pc_gaming_regel_0312.py — die Kollektion «PC-Gaming» zeigt nur noch Gaming-Ware (03.12.2026, Top-Landeseiten-QA, Bündel B29, Wurzel statt Pflaster).

BEFUND (Prüfer, am Live-Stand nachgestellt und von der Sitzung an den Titeln gegengelesen): `/collections/pc-gaming` (ChatGPT-Landeseite) war eine Smart-Collection mit der Regel «Titel enthält RGB» (ODER-verknüpft mit fünf Gaming-Titelregeln und dem Tag
`pc-gaming`, das nie ein Produkt trug). 54 der 155 aktiven Mitglieder waren NUR wegen «RGB» drin: 33 davon sind Wand- und Tischlampen, LED-Streifen, Lautsprecher, Nachtlichter, ein Diffusor, eine Wanduhr, ein Auto-Ladegerät, eine Skibrille («Be-RGB-rille»).
Auf Platz 8 und 9 standen eine Tischlampe (Titelbild: schlafendes Kind) und das Dock einer Konsole; der Kopftext verspricht «Mäuse, Tastaturen, Mikrofone und Headsets». Die Sortierung ist MANUAL: jedes neue «RGB»-Produkt landet oben.

WAS ES TUT (zwei Schritte, beide umkehrbar):
  1. Die 22 Gaming-nahen Produkte, die nur über «RGB» drin waren (RGB-Tastaturen/-Mäuse/-Mikrofone, Gamepads, Controller, PS5-/Xbox-Zubehör, CPU-Lüfter, Kopfhörerständer, ARGB-Streamer, Dock für Streaming-Handheld), bekommen das Tag `pc-gaming`
     — die Regel «Tag = pc-gaming» gab es schon, sie trug bisher nur kein Produkt.
  2. Die Regel «Titel enthält RGB» fällt weg; dafür enge Titelregeln für künftige Gaming-Ware (RGB-Tastatur, RGB-Maus, RGB-Mikrofon, Gamepad, Gaming-Controller, Gaming-Mikrofon, Gaming-Headset). Lampen, Streifen und Lautsprecher bleiben in ihren
     eigenen Kollektionen, verlassen nur diese. Die fünf alten Gaming-Titelregeln und die Tag-Regel bleiben.
Fail-closed: Die Regeln müssen genau dem erwarteten Altstand entsprechen; die Vorhersage der Mitgliedschaft (nach den neuen Regeln) muss die erwartete Menge der 32 Weggehenden EXAKT treffen — sonst Abbruch ohne Schreiben. Rückweg `--zurueck`
(Regeln zurück, die 22 Tags wieder weg); Ledger `dropship/pc-gaming-regel-0312.json`.

  python3 automation/pc_gaming_regel_0312.py               # Trockenlauf mit Vorhersage
  SCHARF=1 python3 automation/pc_gaming_regel_0312.py      # Tags, Regeln, Rücklesen
  SCHARF=1 python3 automation/pc_gaming_regel_0312.py --zurueck
  python3 automation/pc_gaming_regel_0312.py --selbsttest
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "pc-gaming-regel-0312.json")
HANDLE = "pc-gaming"
TAG = "pc-gaming"

ALT = [("TITLE", "CONTAINS", "Gaming-Maus"), ("TITLE", "CONTAINS", "Gaming Maus"), ("TITLE", "CONTAINS", "Gaming-Tastatur"), ("TITLE", "CONTAINS", "Gaming Headset"),
       ("TITLE", "CONTAINS", "Mauspad"), ("TITLE", "CONTAINS", "RGB"), ("TAG", "EQUALS", "pc-gaming")]
# ⚠️ Erste Fassung (V1) enthielt zusätzlich «Gamepad», «Gaming-Controller», «Gaming Controller»: im Katalog tragen 96 + 25 aktive Produkte diese Wörter (Handy-Trigger, Bluetooth-Controller) —
# die Kollektion wuchs von 155 auf 250 aktive Mitglieder und die Controller standen (MANUAL: neue Mitglieder oben) vor Mäusen und Tastaturen. Die Vorhersage prüfte nur die BESTEHENDEN Mitglieder,
# nicht die Zugänge aus dem ganzen Katalog. Fassung V2 nimmt nur Wörter, die im Katalog (57'613 Produkte) höchstens eine Handvoll Neuzugänge bringen; die Gamepads der BEHALTEN-Liste halten das Tag.
V1_ZUSATZ = ["Gamepad", "Gaming-Controller", "Gaming Controller"]
NEUE_TITELREGELN = ["RGB-Tastatur", "RGB Tastatur", "RGB-Keyboard", "RGB Keyboard", "RGB-Maus", "RGB Maus", "RGB-Mikrofon", "RGB Mikrofon", "Gaming-Mikrofon", "Gaming Mikrofon", "Gaming-Headset"]
BASIS = [r for r in ALT if r != ("TITLE", "CONTAINS", "RGB")]
NEU = BASIS + [("TITLE", "CONTAINS", t) for t in NEUE_TITELREGELN]
NEU_V1 = BASIS + [("TITLE", "CONTAINS", t) for t in NEUE_TITELREGELN[:8] + V1_ZUSATZ + NEUE_TITELREGELN[8:]]

BEHALTEN = [   # Handles der 22 Gaming-nahen Produkte (bekommen das Tag)
    "rgb-headset-600300", "rgb-gamepad-622100", "anpassbare-rgb-tastatur-fur-gaming-enthusiaste-3d4688", "rgb-kuhlbasis-fur-xbox-series-x-s-401408",
    "mini-wireless-tastatur-mit-touchpad-und-rgb-be-228096", "farbige-kabellose-gaming-rgb-maus-mit-mute-tas-4413da", "rgb-cpu-lufter-12-cm-mit-hydraulischem-lager-7142f8",
    "rgb-keyboard-mit-kabel-und-bluetooth-621800", "gaming-controller-mit-rgb-beleuchtung-604800", "ergonomische-kabelgebundene-maus-mit-rgb-298646",
    "rgb-desktop-mikrofon-mit-rauschunterdruckung-632100", "usb-mikrofon-rgb-fur-handy-pc-live-streaming-622100", "kondensator-mikrofon-mit-rgb-beleuchtung-567872",
    "rgb-usb-kondensator-mikrofon-mit-stimmungslich-685696", "gaming-mikrofon-mit-rgb-und-dsp-rauschunterdru-218624", "rgb-computer-mikrofon-fur-live-calls-und-gamin-322368",
    "ps5-portal-ladestation-mit-rgb-beleuchtung-623200", "lichtbasis-mit-rgb-umgebungslicht-fur-ps5-621200", "ladestation-fur-ps5-portal-controller-mit-rgb-626300",
    "ps5-wireless-controller-ladestation-mit-rgb-li-612400", "ladestation-fur-streaming-handheld-mit-rgb-lic-620200", "550-mm-argb-streamer-mit-synchronisation-949003",
]
RAUS = [       # Handles der 32 Produkte, die die Kollektion verlassen (nur über «RGB» drin, keine Gaming-Ware)
    "rgb-wandlampe-halo-kabellos-fernbedienung-ohne-bohren", "wasserdichter-rgb-led-streifen-12v-958464", "smarter-rgb-led-lichtstreifen-mit-wifi-steueru-489984",
    "rgb-smart-led-streifen-30-stuck-600000", "zylindrische-rgb-wandleuchte-mit-stoffschirm-632300", "wandmontierbarer-rgb-bluetooth-lautsprecher-608600",
    "led-blackboard-lampe-mit-fernbedienung-298688", "bluetooth-lautsprecher-mit-dual-horn-und-rgb-b-608800", "smart-lamp-mit-rgb-und-warmlicht-614600",
    "bluetooth-lautsprecher-mit-digitaluhr-und-rgb-608500", "rgbw-nachtlicht-mit-sprach-und-rhythmussteueru-617300", "donut-tischlampe-mit-touch-dimmung-und-rgb-lic-613100",
    "rgb-nachtlicht-mit-kabellosem-schnellladen-blu-079936", "led-glas-tischlampe-mit-rgb-licht-332032", "led-lichtband-rgb-30-stuck-m-15w-12v-808576",
    "rgb-symphony-tischlampe-nachtlicht-028288", "acrylkristall-led-nachttischlampe-rgb-touch-238016", "rgb-ambiente-nachtlicht-701632", "rgb-desktop-licht-mit-musiksteuerung-608064",
    "kleine-diamant-schreibtischlampe-mit-rgb-touch-422976", "rgb-stoffrunder-stehlampe-mit-app-steuerung-075520", "rgb-farbwechsel-remote-steuerung-bettlampe-510592",
    "usb-tischlampe-rgb-atmosphare-853568", "rgb-stehlampe-mit-fernbedienung-und-musikmodus-616192", "4-in-1-magnethalter-mit-rgb-licht-fur-iphone-a-153472",
    "rgb-flammen-aroma-diffusor-130ml-077120", "rgb-farbwechselnde-led-wanduhr-621300", "wi-fi-led-steuerung-fur-rgb-leds-969c24",
    "doppelschichtige-anti-beschlag-ski-und-bergbri-608800", "bluetooth-speaker-mit-rgb-lampe-tws-641200", "kabelloses-rgb-ladegerat-fur-s-auto-619200",
    "iridescent-rgb-stehleuchte-mit-mikrofon-622500",
]

Q_C = ('query($h:String!){ collectionByHandle(handle:$h){ id title sortOrder ruleSet{ appliedDisjunctively rules{ column relation condition } } } }')
Q_M = ('query($h:String!,$c:String){ collectionByHandle(handle:$h){ products(first:100, after:$c){ pageInfo{ hasNextPage endCursor } nodes{ id handle title status tags } } } }')
M_U = 'mutation($i:CollectionInput!){ collectionUpdate(input:$i){ collection{ id } userErrors{ field message } } }'
M_TA = 'mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id,tags:$t){ userErrors{ field message } } }'
M_TR = 'mutation($id:ID!,$t:[String!]!){ tagsRemove(id:$id,tags:$t){ userErrors{ field message } } }'
Q_P = 'query($q:String!){ products(first:50, query:$q){ nodes{ id handle title status tags } } }'


def regeln_von(c):
    return [(r["column"], r["relation"], r["condition"]) for r in c["ruleSet"]["rules"]]


def bleibt(titel, tags, regeln):
    """Vorhersage: bleibt das Produkt nach diesen (ODER-verknüpften) Regeln Mitglied?"""
    t = (titel or "").lower()
    for spalte, rel, bed in regeln:
        if spalte == "TITLE" and rel == "CONTAINS" and bed.lower() in t:
            return True
        if spalte == "TAG" and rel == "EQUALS" and bed in (tags or []):
            return True
    return False


def vorhersage(mitglieder, behalten_handles):
    """Aktive Mitglieder → (bleiben, gehen) nach den NEUEN Regeln, wenn die BEHALTEN-Produkte das Tag tragen. Rein."""
    bleiben, gehen = [], []
    for m in mitglieder:
        if m["status"] != "ACTIVE":
            continue
        tags = list(m.get("tags") or [])
        if m["handle"] in behalten_handles and TAG not in tags:
            tags.append(TAG)
        (bleiben if bleibt(m["title"], tags, NEU) else gehen).append(m["handle"])
    return bleiben, gehen


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")
    gleich("22 behalten, 32 raus", (len(BEHALTEN), len(RAUS)), (22, 32))
    gleich("keine Überschneidung", set(BEHALTEN) & set(RAUS), set())
    gleich("keine Handle doppelt", (len(set(BEHALTEN)), len(set(RAUS))), (22, 32))
    gleich("«RGB» steht nicht mehr allein in den neuen Regeln", ("TITLE", "CONTAINS", "RGB") in NEU, False)
    gleich("alle alten Regeln ausser «RGB» bleiben", [r for r in ALT if r != ("TITLE", "CONTAINS", "RGB")] == NEU[:6], True)
    gleich("Tag-Regel bleibt", ("TAG", "EQUALS", "pc-gaming") in NEU, True)
    gleich("V2 enthält nicht Gamepad/Controller (96 + 25 Katalog-Treffer)", [r for r in NEU if r[2] in V1_ZUSATZ], [])
    gleich("V1 (Zwischenstand) enthält sie", sorted(r[2] for r in NEU_V1 if r[2] in V1_ZUSATZ), sorted(V1_ZUSATZ))
    gleich("V1 und V2 unterscheiden sich nur um diese drei", [r for r in NEU_V1 if r not in NEU], [("TITLE", "CONTAINS", w) for w in V1_ZUSATZ])
    gleich("keine neue Regel ist ein Einzelwort, das Lampen trifft (Lampe, Licht, LED, Streifen, Lautsprecher)", [r for r in NEUE_TITELREGELN if any(w in r.lower() for w in ("lampe", "licht", "led", "streifen", "lautsprecher", "leuchte"))], [])

    def m(handle, titel, tags=(), st="ACTIVE"):
        return {"handle": handle, "title": titel, "tags": list(tags), "status": st}
    mit = [m("a", "Gaming-Maus 7200 DPI"), m("b", "Smart Lamp mit RGB- und Warmlicht"), m("c", "RGB-Kopfhörerständer", []), m("d", "Mauspad XXL"), m("e", "Draft Lampe RGB", st="DRAFT"),
           m("f", "RGB Mikrofon USB"), m("g", "RGB LED Streifen 5 m")]
    bl, ge = vorhersage(mit, {"c"})
    gleich("Vorhersage: bleibt = Maus, Kopfhörerständer (Tag), Mauspad, Mikrofon", sorted(bl), ["a", "c", "d", "f"])
    gleich("Vorhersage: geht = Lampe und Streifen; Entwurf zählt nicht", sorted(ge), ["b", "g"])
    gleich("ohne Tag würde der Kopfhörerständer gehen", sorted(vorhersage(mit, set())[1]), ["b", "c", "g"])
    gleich("Gross-/Kleinschreibung egal", bleibt("rgb-tastatur mini", [], NEU), True)
    gleich("Skibrille («Bergbrille») trifft keine neue Regel", bleibt("Doppelschichtige Anti-Beschlag Ski- und Bergbrille", [], NEU), False)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def mitglieder(gql):
    aus, cur = [], None
    while True:
        d = gql(Q_M, {"h": HANDLE, "c": cur})["collectionByHandle"]["products"]
        aus += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return aus
        cur = d["pageInfo"]["endCursor"]


def regel_eingabe(regeln):
    return {"appliedDisjunctively": True, "rules": [{"column": c, "relation": r, "condition": b} for c, r, b in regeln]}


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    c = gql(Q_C, {"h": HANDLE})["collectionByHandle"]
    if not c or c["sortOrder"] != "MANUAL":
        print(f"ABBRUCH: Kollektion fehlt oder Sortierung nicht MANUAL ({c and c['sortOrder']})")
        return 3
    regeln = regeln_von(c)
    ledger = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
    if rueck:
        if not ledger:
            print("kein Ledger — nichts zurückzustellen")
            return 0
        print(f"Rückweg: Regeln zurück ({len(ALT)}), Tag {TAG} von {len(ledger['getaggt'])} Produkten weg" + ("" if scharf else "  (TROCKEN)"))
        if not scharf:
            return 0
        r = gql(M_U, {"i": {"id": c["id"], "ruleSet": regel_eingabe([tuple(x) for x in ledger["regeln_alt"]])}})["collectionUpdate"]
        if r["userErrors"]:
            print("FEHLER Regeln", r["userErrors"])
            return 2
        for pid in ledger["getaggt"]:
            e = gql(M_TR, {"id": pid, "t": [TAG]})["tagsRemove"]["userErrors"]
            if e:
                print("FEHLER tagsRemove", pid, e)
        print("zurückgestellt — Mitgliedschaft rechnet Shopify gleich neu")
        return 0
    if regeln == NEU:
        print("Regeln stehen schon im Zielzustand — nichts zu tun")
        return 0
    if regeln == NEU_V1:
        print("Zwischenstand V1 (zu breite Regeln Gamepad/Controller) → auf V2 korrigieren" + ("" if scharf else "  (TROCKEN)"))
        if not scharf:
            return 0
        r = gql(M_U, {"i": {"id": c["id"], "ruleSet": regel_eingabe(NEU)}})["collectionUpdate"]
        if r["userErrors"]:
            print("FEHLER Regeln", r["userErrors"])
            return 2
        ok = False
        for _ in range(18):
            time.sleep(5)
            c2 = gql(Q_C, {"h": HANDLE})["collectionByHandle"]
            handles = {x["handle"] for x in mitglieder(gql) if x["status"] == "ACTIVE"}
            ok = regeln_von(c2) == NEU and not (handles & set(RAUS)) and set(BEHALTEN) <= handles
            if ok:
                break
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"V2: aktive Mitglieder jetzt {len(handles)}, von den 32 noch drin: {len(handles & set(RAUS))}, von den 22 drin: {len(set(BEHALTEN) & handles)}")
        return 0 if ok else 2
    if regeln != ALT:
        print("ABBRUCH: die Regeln der Kollektion sind weder Alt- noch Neustand:", regeln)
        return 3
    mit = mitglieder(gql)
    bl, ge = vorhersage(mit, set(BEHALTEN))
    aktiv = [m for m in mit if m["status"] == "ACTIVE"]
    print(f"Mitglieder gesamt {len(mit)}, aktiv {len(aktiv)} → nach den neuen Regeln bleiben {len(bl)}, gehen {len(ge)}")
    fehlt_b = [h for h in BEHALTEN if h not in {m['handle'] for m in aktiv}]
    if fehlt_b:
        print("ABBRUCH: BEHALTEN-Produkte nicht (mehr) aktives Mitglied:", fehlt_b)
        return 3
    if set(ge) != set(RAUS):
        print("ABBRUCH (fail-closed): die vorhergesagte Menge der Weggehenden weicht von der gesichteten ab")
        print("   zusätzlich gehen:", sorted(set(ge) - set(RAUS))[:12])
        print("   gehen NICHT mehr:", sorted(set(RAUS) - set(ge))[:12])
        return 3
    print(f"Vorhersage = gesichtete Menge ({len(RAUS)} gehen, {len(BEHALTEN)} bekommen das Tag, {len(bl) - len(BEHALTEN)} bleiben über die Titelregeln/vorhandenes Tag)")
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    ids = {m["handle"]: m["id"] for m in aktiv}
    ledger = {"regeln_alt": [list(x) for x in ALT], "getaggt": [], "raus": RAUS, "behalten": BEHALTEN}
    json.dump(ledger, open(LEDGER, "w"), ensure_ascii=False, indent=1)
    for h in BEHALTEN:
        e = gql(M_TA, {"id": ids[h], "t": [TAG]})["tagsAdd"]["userErrors"]
        if e:
            print("FEHLER tagsAdd", h, e)
            return 2
        ledger["getaggt"].append(ids[h])
        json.dump(ledger, open(LEDGER, "w"), ensure_ascii=False, indent=1)
    r = gql(M_U, {"i": {"id": c["id"], "ruleSet": regel_eingabe(NEU)}})["collectionUpdate"]
    if r["userErrors"]:
        print("FEHLER Regeln", r["userErrors"])
        return 2
    ok = False
    for _ in range(18):
        time.sleep(5)
        c2 = gql(Q_C, {"h": HANDLE})["collectionByHandle"]
        mit2 = mitglieder(gql)
        handles = {m["handle"] for m in mit2 if m["status"] == "ACTIVE"}
        ok = regeln_von(c2) == NEU and not (handles & set(RAUS)) and set(BEHALTEN) <= handles
        if ok:
            break
    print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT (Shopify rechnet die Mitgliedschaft noch?) ") + f"Regeln neu, aktive Mitglieder jetzt {len(handles)}, von den 32 noch drin: {len(handles & set(RAUS))}, von den 22 drin: {len(set(BEHALTEN) & handles)}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
