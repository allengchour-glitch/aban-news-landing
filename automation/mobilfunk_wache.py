#!/usr/bin/env python3
"""mobilfunk_wache.py — Uhren, Tracker, Telefone und Alarmanlagen, die nur 2G oder 3G können, aus dem Verkauf (28.12.2026).

BEFUND (GEMESSEN 28.12.): aktive Smartwatches, Alarmanlagen und ein Tischtelefon warben mit Telefonie über GSM oder 3G («für Kinder, die unterwegs erreichbar sein sollen»). Das 2G-Netz ist in der Schweiz
abgeschaltet (BAKOM 01.12.2025), 3G bei Swisscom und Sunrise auch. Die Hauptfunktion geht hier also nicht. Frei: Ware mit genanntem 4G/LTE/5G, reine Bluetooth-Geräte, Tag `mobilfunk-geprueft`.

REGEL in data/mobilfunk_regel.json, dieselbe sperrt neue Importe (lib/neuware_tore.mjs, mobilfunkTor). Nennt ein Gerät eine SIM-Karte, aber kein Netz, oder ist es eine reine China-Fassung (Menü chinesisch,
Alipay, Full Netcom ohne andere Sprache): im Bestand «ansehen», im Import gesperrt. Seit 29.12. auch Geräte für Fernsehen über Antenne (DVB-T ist hier seit 2019 abgeschaltet). Entscheide nach Blick auf Bild und Lieferantentext stehen unter «hand».
    python3 automation/mobilfunk_wache.py --selbsttest
    python3 automation/mobilfunk_wache.py                    # Trockenlauf über den Export
    SCHARF=1 CAP=20 python3 automation/mobilfunk_wache.py    # Aufseher täglich: Entwurf + Tag mobilfunk-nicht-live
    python3 automation/mobilfunk_wache.py --zurueck ID,ID    # nur wenn 4G belegt ist (und im Text steht): aktiv, Tag mobilfunk-geprueft
Ledger dropship/_mobilfunk.tsv. Letzte Zeile = «MOBILFUNK: …».
"""
import json
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from fuellstoff_wache import lauf, nackt  # noqa: E402

SPERRTAG, FREITAG = "mobilfunk-nicht-live", "mobilfunk-geprueft"
REGEL = json.load(open(os.path.join(HIER, "data", "mobilfunk_regel.json"), encoding="utf-8"))
NEU, ALT, SIM = (re.compile(REGEL[k]) for k in ("neu", "alt", "sim"))
NEIN, AUSLAND, GERAET = (re.compile(REGEL[k], re.I) for k in ("frei", "ausland", "geraet"))
CHINA = re.compile(REGEL["china"])
TV, TV_FREI = (re.compile(REGEL[k], re.I) for k in ("tv", "tv_frei"))


def mobilfunk(titel, text=""):
    """→ ('alt', Fundstelle) nur 2G/3G genannt · ('china', …) reine China-Fassung · ('unbekannt', …) SIM-Karte ohne Netzangabe · ('', '')."""
    t = (titel or "") + " | " + nackt(text)
    tv = not NEIN.search(titel or "") and TV.search(titel or "")
    if tv and not TV_FREI.search(t):
        return "alt", f"TV-Empfang über Antenne ({tv[0]})"
    c = not NEIN.search(titel or "") and GERAET.search(titel or "") and not AUSLAND.search(t) and CHINA.search(t)
    if c:
        return "china", c[0]
    if NEIN.search(titel or "") or NEU.search(t):
        return "", ""
    a, s = ALT.search(t), SIM.search(t)
    return ("alt", a[0]) if a else ("unbekannt", s[0]) if s else ("", "")


def urteil(p, art="alt"):
    h = REGEL["hand"].get(str(p.get("id") or "").split("/")[-1])
    k, f = ("", "") if FREITAG in (p.get("tags") or []) else ("alt", h) if h else mobilfunk(p["title"], p.get("descriptionHtml"))
    return f if k == art else ""


def selbsttest():
    K, fehler = REGEL["kanarien"], []
    faelle = [(art, t) for art in ("alt", "china", "unbekannt", "frei") for t in K[art]]
    fehler += [f"{art} erwartet: {t} → {mobilfunk(*t)}" for art, t in faelle if (mobilfunk(*t)[0] or "frei") != art]
    p = {"title": "Kinderuhr", "descriptionHtml": "<p>GSM 850/900/1800/1900 MHz</p>", "tags": []}
    if not urteil(p) or urteil({**p, "tags": [FREITAG]}) or urteil(p, "unbekannt") or not urteil({**p, "descriptionHtml": "<p>SIM-Karte einlegen</p>"}, "unbekannt"):
        fehler.append("urteil: Tag oder Art falsch")
    h = {"id": "gid://shopify/Product/" + next(iter(REGEL["hand"])), "title": "GPS-Halsband", "tags": []}
    if not urteil(h) or urteil(h, "unbekannt") or urteil({**h, "tags": [FREITAG]}) or urteil({**h, "id": "gid://shopify/Product/1"}):
        fehler.append("urteil: Handentscheid falsch")
    js = ("import('" + os.path.join(HIER, "lib", "neuware_tore.mjs") + "').then(m=>{let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.stringify(JSON.parse(s).map(([t,x])=>m.mobilfunkTor(t,x)))))})")
    try:
        node = "/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else "node"
        aus = json.loads(subprocess.run([node, "-e", js], input=json.dumps([t for _, t in faelle]), capture_output=True, text=True, timeout=30).stdout)
        fehler += [f"JS weicht ab: {t} «{j}»" for (art, t), j in zip(faelle, aus) if bool(j) != (art != "frei")]
    except Exception as e:
        fehler.append(f"JS nicht prüfbar: {str(e)[:80]}")
    n = len(faelle) * 2 + 2
    print(f"mobilfunk_wache Selbsttest: {n - len(fehler)}/{n}")
    for x in fehler:
        print("  FAIL", x)
    return not fehler


if __name__ == "__main__":
    sys.exit(lauf("MOBILFUNK", urteil, selbsttest, SPERRTAG, FREITAG, os.path.join(os.path.dirname(HIER), "dropship", "_mobilfunk.tsv"), lambda p: urteil(p, "unbekannt") or urteil(p, "china")))
