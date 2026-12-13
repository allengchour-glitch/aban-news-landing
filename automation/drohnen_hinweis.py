#!/usr/bin/env python3
"""drohnen_hinweis.py — Hinweisblock «Vor dem Kauf: Drohne» an die Beschreibung aller aktiven Drohnen-Produkte (13.12.2026).

ANLASS: Kunde rief an (#1060/#1061): Registrierung? Versicherung? Alter? Lieferung vor Weihnachten? Die Produktseiten sagten nichts dazu.
QUELLEN: BAZL (bazl.admin.ch/de/registrierung-drohnenbetreiber, faq-drohnen), ch.ch/de/sicherheit-und-recht/drohnen, Mobiliar-Ratgeber
(Registrierung ab 250 g ODER mit Kamera/Mikrofon; Haftpflicht ab 250 g mit mind. CHF 1 Mio.). Keine erfundenen Alters- oder Leistungswerte.

    python3 automation/drohnen_hinweis.py            # Trockenlauf: zeigt Kandidaten, schreibt nichts
    python3 automation/drohnen_hinweis.py --schreiben  # schreibt, Sicherung vorher nach dropship/_drohnen_hinweis_sicherung.jsonl, liest zurück
    python3 automation/drohnen_hinweis.py --zurueck    # stellt die Originalbeschreibungen aus der Sicherung wieder her
Idempotent über die Marke <!--lx-drohnen-hinweis-->.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SICHERUNG = os.path.join(REPO, "dropship", "_drohnen_hinweis_sicherung.jsonl")
MARKE = "<!--lx-drohnen-hinweis-->"
HINWEIS = (MARKE +
 '<div class="lx-drohnen-hinweis" style="margin:18px 0;padding:14px 16px;border:1px solid #ddd;border-radius:8px;font-size:0.95em">'
 '<p><strong>Vor dem Kauf: Drohnen in der Schweiz</strong></p><ul>'
 '<li><strong>Registrierung:</strong> Wer in der Schweiz eine Drohne fliegt, registriert sich als Betreiber beim BAZL '
 '(<a href="https://www.dlis.bazl.admin.ch/" rel="noopener" target="_blank">dlis.bazl.admin.ch</a>). '
 'Das gilt für Drohnen über 250 g und für Drohnen mit Kamera.</li>'
 '<li><strong>Versicherung:</strong> Ab 250 g ist eine Haftpflichtversicherung mit mindestens CHF 1 Mio. Deckung Pflicht. '
 'Viele private Haftpflichtversicherungen schliessen Drohnen ein. Frag vor dem ersten Flug bei deiner Versicherung nach.</li>'
 '<li><strong>Alter:</strong> Achte auf die Altersangabe des Modells. Drohnen mit Kamera sind meist nicht für kleine Kinder gedacht.</li>'
 '<li><strong>Lieferzeit:</strong> 10 bis 20 Werktage. Eine Lieferung bis zu einem bestimmten Datum, auch vor Weihnachten, können wir nicht garantieren.</li>'
 '</ul></div>')
ZUBEHOER = re.compile(r"ladeger|rucksack|ständer|stander|lautsprecher|abwurf|halterung|akku-|ersatz|propeller|tasche|koffer(?!-design)|landeplatz|fernbedienung für|gimbal-halter|warnleucht|messenger|bag\b|rotorbl|megaphon|für dji|schutz|display-st", re.I)
DROHNE = re.compile(r"drohne|drone|quadcopter|quadrocopter|\buav\b|selfie-drohne", re.I)


def kandidaten():
    out, cur = [], None
    while True:
        q = '{products(first:100,query:"status:active AND (tag:sort-drohnen-mit-kamera-4k OR tag:sort-kameradrohnen-quadrocopter OR tag:mini-drohne OR title:*Drohne* OR title:*Quadcopter* OR title:*Quadrocopter* OR title:*UAV* OR title:*Drone*)"%s){pageInfo{hasNextPage endCursor} nodes{id handle title descriptionHtml}}}' % (',after:"%s"' % cur if cur else "")
        r = gql(q)["products"]
        out += r["nodes"]
        if not r["pageInfo"]["hasNextPage"]:
            break
        cur = r["pageInfo"]["endCursor"]
    sel = [p for p in out if DROHNE.search(p["title"]) and not ZUBEHOER.search(p["title"])]
    return sel


def main():
    zu, schreiben = "--zurueck" in sys.argv, "--schreiben" in sys.argv
    if zu:
        n = 0
        for l in open(SICHERUNG, encoding="utf-8"):
            d = json.loads(l)
            r = gql('mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}', {"i": {"id": d["id"], "descriptionHtml": d["descriptionHtml"]}})
            n += 1
        print("zurückgestellt:", n)
        return
    sel = kandidaten()
    neu = [p for p in sel if MARKE not in (p["descriptionHtml"] or "")]
    print("Kandidaten:", len(sel), "· noch ohne Hinweis:", len(neu))
    for p in sel[:80]:
        print(("  NEU " if p in neu else "  ok  ") + p["title"][:70])
    if not schreiben:
        return
    with open(SICHERUNG, "a", encoding="utf-8") as f:
        for p in neu:
            f.write(json.dumps({"id": p["id"], "handle": p["handle"], "descriptionHtml": p["descriptionHtml"]}, ensure_ascii=False) + "\n")
    fehler = 0
    for p in neu:
        r = gql('mutation($i:ProductInput!){productUpdate(input:$i){product{id descriptionHtml} userErrors{message}}}', {"i": {"id": p["id"], "descriptionHtml": (p["descriptionHtml"] or "") + HINWEIS}})
        e = r["productUpdate"]["userErrors"]
        if e or MARKE not in (r["productUpdate"]["product"] or {}).get("descriptionHtml", ""):
            fehler += 1
            print("FEHLER", p["handle"], e)
    print("geschrieben:", len(neu) - fehler, "Fehler:", fehler)


if __name__ == "__main__":
    main()
