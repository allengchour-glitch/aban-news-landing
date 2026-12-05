#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""desinfektion_texte_0512.py — nimmt Keim-/Sterilisations-Aussagen aus den Texten von 12 Luftreiniger-Produkten (05.12.2026).

ANLASS (GEMESSEN 05.12. 15:30 UTC, Task «luftreiniger-klimageraete: Ozon/Sterilisation prüfen»): Von 55 aktiven Produkten der Kollektion
`luftreiniger-klimageraete` tragen 12 Aussagen wie «Eliminiert Bakterien, Schimmel und Viren» (Halskette-Ionisator), «sterilisiert die Luft»,
«Bakterien hemmt», «Reduziert Pestizidrückstände». Keine dieser Aussagen ist belegt (UWG), und «desinfiziert/tötet Keime» ist in der Schweiz eine
Biozid-/Heilmittel-Aussage (VBP). Kein Verkauf aus dieser Gruppe (38 verkaufte Produkte, keines in der Kollektion).

WAS ES TUT: ersetzt pro Produkt EXAKTE Textstellen (Satz oder Stichpunkt) durch eine Fassung ohne Wirkaussage. Titel bleiben (Titelregel =
google_sperrliste.ist_desinfektion → Produkt kaufbar, aber nicht in Google/Werbekanälen; Tag google-kanal-desinfektion). Bewusst NICHT in die globale
ERSATZ-Tabelle der heilversprechen_wache: ein Stichpunkt wie «Funktion: Sterilisation» steht auch bei UV-Boxen, deren Zweck genau das ist.

  python3 automation/desinfektion_texte_0512.py               # Trockenlauf: zeigt je Produkt, welche Stellen passen
  SCHARF=1 python3 automation/desinfektion_texte_0512.py      # sichern (dropship/desinfektion-texte-0512/vorher.json), schreiben, zurücklesen
  SCHARF=1 python3 automation/desinfektion_texte_0512.py --zurueck   # Rückweg aus der Sicherung (nur wenn der Text seit dem Schreiben unverändert ist)

Schreiben nur unter dem gemeinsamen Text-Schloss: flock /tmp/lock_produkttext.lock python3 automation/desinfektion_texte_0512.py
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from kaufwille_zeile import gql  # noqa: E402

REPO = os.path.dirname(HIER)
VERZ = os.path.join(REPO, "dropship", "desinfektion-texte-0512")
VORHER = os.path.join(VERZ, "vorher.json")

ENTRIES = {
    "ozon-luftreiniger-fur-kuhlschrank-322432": [
        ("der Gerüche reduziert und Bakterien hemmt.", "der Gerüche reduziert."),
    ],
    "ozon-generator-zur-sterilisation-geruchsentfer-618700": [
        ("<li>Effektive Sterilisation und Desinfektion</li>\n", ""),
    ],
    "halskette-mit-mini-luftreiniger-693cde": [
        ("Entwickelt, um die Luft in deiner unmittelbaren Umgebung zu sterilisieren, bietet sie eine diskrete Lösung für bessere Atemluft.",
         "Entwickelt für frischere Luft in deiner unmittelbaren Umgebung, bietet sie eine diskrete Lösung."),
        ("<li>Effektive Sterilisationsfunktion</li>\n", ""),
    ],
    "kuhlschrank-luftreiniger-mit-geruchsneutralisi-620700": [
        ("Er arbeitet mit einer Sterilisationsfunktion, die für ein hygienischeres Umfeld sorgt. ", ""),
        ("<li>Effektive Sterilisationsfunktion für mehr Hygiene</li>\n", ""),
    ],
    "kuhlschrank-geruchskiller-luftreiniger-200512": [
        ("effektiv durch Quellsterilisation und Desodorierung. Es trägt zudem zur Reduzierung von Pestizidrückständen bei und hilft,",
         "effektiv durch Desodorierung und hilft,"),
        ("<li>Intelligente Sterilisation und Desodorierung</li>", "<li>Intelligente Desodorierung</li>"),
        ("<li>Reduziert Pestizidrückstände</li>\n", ""),
    ],
    "solar-luftreiniger-furs-auto-mit-ionisator-594624": [
        ("<li>Neutralisiert Gerüche und sterilisiert die Luft (Ozon-Sterilisation)</li>", "<li>Neutralisiert Gerüche</li>"),
    ],
    "tragbarer-usb-mini-luftreiniger-als-halskette-9bd8c6": [
        ("Zudem werden schädliche Bakterien, Schimmelpilze und Viren eliminiert. ", ""),
        ("<li>Eliminiert Bakterien, Schimmel und Viren</li>\n", ""),
    ],
    "usb-luftreiniger-mit-ozon-negativ-ionen-386624": [
        ("<li>Funktion: Sterilisation</li>", "<li>Funktion: Luftreinigung</li>"),
    ],
    "ozon-desinfektionsgerat-fur-haushalt-fahrzeug-283584": [
        ("Dieses multifunktionale Desinfektionsgerät im kompakten Design bekämpft Bakterien und reinigt die Luft. "
         "Mit Ozonsterilisation, Ultraschall gegen Milben und negativen Ionen",
         "Dieses multifunktionale Gerät im kompakten Design reinigt die Luft. Mit Ozon, Ultraschall gegen Milben und negativen Ionen"),
        ("<li>Ozonsterilisation</li>", "<li>Ozon zur Luftreinigung</li>"),
    ],
    "mini-luftreiniger-gegen-rauch-keime-682112": [
        ("zu neutralisieren und die Luft zu sterilisieren.", "zu neutralisieren."),
        ("<li>Neutralisiert Gerüche und sterilisiert die Luft</li>", "<li>Neutralisiert Gerüche</li>"),
    ],
    "auto-luftreiniger-d6e66b": [
        ("sowie feine Partikel wie Mikroorganismen, Viren und PM2.5.", "sowie feine Partikel wie PM2.5."),
    ],
    "ozon-maschine-zur-luftreinigung-625100": [
        ("dient zur Luftreinigung und Sterilisation.", "dient zur Luftreinigung."),
        ("Zeitsteuerung, Geruchsbeseitigung, Formaldehyd-Entfernung, Desinfektion und Sterilisation</li>",
         "Zeitsteuerung, Geruchsbeseitigung und Formaldehyd-Entfernung</li>"),
    ],
}

REST = re.compile(r"steril|desinfek|bakter|\bviren\b|keim|mikroorganism|schimmel|pestizid", re.I)
Q_LESEN = "query($h:String!){productByHandle(handle:$h){id title status descriptionHtml}}"
Q_SCHREIBEN = "mutation($i:ProductInput!){productUpdate(input:$i){product{descriptionHtml} userErrors{message}}}"


def anwenden(html, paare):
    """Rein: wendet die Paare der Reihe nach an. → (neu, nicht_gefunden)"""
    neu, fehlt = html, []
    for alt, ersatz in paare:
        if alt in neu:
            neu = neu.replace(alt, ersatz)
        else:
            fehlt.append(alt[:70])
    return neu, fehlt


def selbsttest():
    f = []
    h = "<p>A. Er filtert und Bakterien hemmt. B.</p><ul>\n<li>X</li>\n<li>Effektive Sterilisationsfunktion</li>\n<li>Y</li>\n</ul>"
    neu, fehlt = anwenden(h, [("Bakterien hemmt", "reinigt"), ("<li>Effektive Sterilisationsfunktion</li>\n", "")])
    if neu != "<p>A. Er filtert und reinigt. B.</p><ul>\n<li>X</li>\n<li>Y</li>\n</ul>" or fehlt:
        f.append("anwenden: Ersatz/Entfernen falsch: " + repr(neu))
    _, fehlt = anwenden("nichts", [("abc", "d")])
    if fehlt != ["abc"]:
        f.append("anwenden: nicht gefundene Stelle wird nicht gemeldet")
    for hd, paare in ENTRIES.items():
        for alt, ersatz in paare:
            if REST.search(ersatz):
                f.append(f"{hd}: Ersatz trägt selbst ein Keimwort: {ersatz[:60]}")
            if not alt.strip():
                f.append(f"{hd}: leere Suchzeichenfolge")
    print(f"FERTIG: Selbsttest {sum(len(p) for p in ENTRIES.values())} Paare in {len(ENTRIES)} Produkten, {len(f)} Fehler")
    for x in f:
        print("  FEHLER:", x)
    return 1 if f else 0


def lesen(handle):
    r = gql(Q_LESEN, {"h": handle})
    return (r.get("data", r) or {}).get("productByHandle")


def main():
    scharf = os.environ.get("SCHARF") == "1"
    zurueck = "--zurueck" in sys.argv
    os.makedirs(VERZ, exist_ok=True)
    vorher = json.load(open(VORHER, encoding="utf-8")) if os.path.exists(VORHER) else {}
    fehler = 0
    for handle, paare in ENTRIES.items():
        p = lesen(handle)
        time.sleep(0.4)
        if not p:
            print("⛔ nicht gefunden:", handle)
            fehler += 1
            continue
        html = p["descriptionHtml"] or ""
        if zurueck:
            v = vorher.get(handle)
            if not v:
                print("– keine Sicherung:", handle)
                continue
            if html != v["nachher"]:
                print("⚠️ Text seit dem Schreiben geändert — nicht zurückgespielt:", handle)
                continue
            print(("↩︎ " if scharf else "(trocken) ↩︎ ") + handle)
            if scharf:
                r = gql(Q_SCHREIBEN, {"i": {"id": p["id"], "descriptionHtml": v["html"]}})
                pu = (r.get("data", r) or {}).get("productUpdate") or {}
                if pu.get("userErrors") or (pu.get("product") or {}).get("descriptionHtml") != v["html"]:
                    print("   ⛔ Rückweg nicht geschrieben", pu.get("userErrors"))
                    fehler += 1
            continue
        neu, fehlt = anwenden(html, paare)
        if handle in vorher and html == vorher[handle]["nachher"]:
            print("= schon erledigt:", handle)
            continue
        rest = sorted(set(m.group(0).lower() for m in REST.finditer(re.sub(r"<[^>]+>", " ", neu))))
        print(f"{'✔' if neu != html else '·'} {handle[:58]:58} Stellen {len(paare) - len(fehlt)}/{len(paare)}"
              + (f" | NICHT GEFUNDEN: {fehlt}" if fehlt else "") + (f" | Rest-Wörter: {rest}" if rest else ""))
        if neu == html or not scharf:
            continue
        vorher[handle] = {"id": p["id"], "html": html, "nachher": neu, "zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        json.dump(vorher, open(VORHER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        r = gql(Q_SCHREIBEN, {"i": {"id": p["id"], "descriptionHtml": neu}})
        pu = (r.get("data", r) or {}).get("productUpdate") or {}
        if pu.get("userErrors") or (pu.get("product") or {}).get("descriptionHtml") != neu:
            print("   ⛔ nicht geschrieben / Rücklesen weicht ab", pu.get("userErrors"))
            fehler += 1
    print(f"FERTIG: {'scharf' if scharf else 'Trockenlauf'}{' (zurück)' if zurueck else ''}, {fehler} Fehler")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main())
