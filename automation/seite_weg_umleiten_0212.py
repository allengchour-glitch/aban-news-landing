#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""seite_weg_umleiten_0212.py — veraltete Saison-Seite aus dem Online Store nehmen und umleiten (02.12.2026).

ANLASS: «mach alles sauber» — beim Prüfen des Black-Week-Rückbaus (30.11.) fiel auf, dass die Seite
`/pages/black-friday-2026-guide` («Black Friday 2026: Die echten Premium-Deals») als einzige Black-Friday-Seite noch
veröffentlicht war (die Seite `black-friday-2026` mit -40 %/BLACKFRIDAY40 und alle `intern*`-Seiten sind unveröffentlicht,
gemessen 02.12.). Inhalt: unbelegte Zusagen («Garantierter Mehrwert (Box-Wert 3x höher als Preis)», «Bei Mystery-Boxen …»; wir
verkaufen keine Mystery-Boxen mit Wertgarantie) und Zeitbezug («Optimal: Donnerstag vor Black Friday», «November 2026»);
Black Friday war am 27.11. Kein Menü-/Theme-Link auf die Seite (Theme-Scan 02.12.), keine Klicks in der Search Console.

Wie bei der Kollektion `black-week` (blackweek_aufraeumen_3011.py): Seite NICHT löschen, nur aus dem Online Store nehmen
(`isPublished=false`) und eine Weiterleitung /pages/black-friday-2026-guide → /collections/weihnachten-2026 anlegen.

  python3 automation/seite_weg_umleiten_0212.py              # Trockenlauf: zeigt, was geschehen würde
  SCHARF=1 python3 automation/seite_weg_umleiten_0212.py     # Sicherung, unveröffentlichen, umleiten, zurücklesen
  SCHARF=1 python3 automation/seite_weg_umleiten_0212.py --zurueck   # wieder veröffentlichen, Weiterleitung löschen
  python3 automation/seite_weg_umleiten_0212.py --selbsttest # ohne Netz
Sicherung: dropship/seiten-sicherung/black-friday-2026-guide.json (id, title, body, publishedAt).
"""
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

HANDLE = "black-friday-2026-guide"
VON = "/pages/black-friday-2026-guide"
NACH = "/collections/weihnachten-2026"
SICH = os.path.join(HIER, "..", "dropship", "seiten-sicherung", HANDLE + ".json")


def plan(seite, weiterleitungen, zurueck=False):
    """Rein: Liste der Schritte. seite = {id,isPublished,...} oder None; weiterleitungen = [{id,path,target}, …] für den Pfad VON."""
    if not seite:
        return ["Seite nicht gefunden — nichts tun"]
    gleich = [r for r in weiterleitungen if r["path"] == VON]
    schritte = []
    if zurueck:
        if not seite["isPublished"]:
            schritte.append("veröffentlichen")
        schritte += [f"Weiterleitung löschen ({r['id']})" for r in gleich if r["target"] == NACH]
        return schritte or ["schon zurückgesetzt — nichts tun"]
    if seite["isPublished"]:
        schritte.append("unveröffentlichen")
    if not gleich:
        schritte.append(f"Weiterleitung {VON} → {NACH} anlegen")
    elif any(r["target"] != NACH for r in gleich):
        schritte.append("⚠️ Weiterleitung mit anderem Ziel vorhanden — nicht überschreiben, von Hand prüfen")
    return schritte or ["schon erledigt — nichts tun"]


def selbsttest():
    s_an = {"id": "gid://x/1", "isPublished": True}
    s_aus = {"id": "gid://x/1", "isPublished": False}
    r_ok = [{"id": "gid://r/1", "path": VON, "target": NACH}]
    r_fremd = [{"id": "gid://r/2", "path": VON, "target": "/collections/anderes"}]
    erg = [
        ("frisch: unveröffentlichen + umleiten", plan(s_an, []) == ["unveröffentlichen", f"Weiterleitung {VON} → {NACH} anlegen"]),
        ("zweiter Lauf: nichts mehr zu tun", plan(s_aus, r_ok) == ["schon erledigt — nichts tun"]),
        ("nur Weiterleitung fehlt", plan(s_aus, []) == [f"Weiterleitung {VON} → {NACH} anlegen"]),
        ("fremdes Weiterleitungsziel wird nicht überschrieben", any("nicht überschreiben" in x for x in plan(s_an, r_fremd))),
        ("Seite fehlt", plan(None, []) == ["Seite nicht gefunden — nichts tun"]),
        ("zurück: veröffentlichen + eigene Weiterleitung löschen", plan(s_aus, r_ok, zurueck=True) == ["veröffentlichen", "Weiterleitung löschen (gid://r/1)"]),
        ("zurück: fremde Weiterleitung bleibt", plan(s_aus, r_fremd, zurueck=True) == ["veröffentlichen"]),
        ("zurück zweiter Lauf: nichts mehr", plan(s_an, [], zurueck=True) == ["schon zurückgesetzt — nichts tun"]),
        ("Ziel ist die Weihnachts-Kollektion (nicht die Startseite)", NACH == "/collections/weihnachten-2026" and VON.endswith(HANDLE)),
    ]
    ok = 0
    for name, gut in erg:
        ok += bool(gut)
        print(f"  {'ok ' if gut else 'FEHLER'} {name}")
    print(f"SELBSTTEST {'OK' if ok == len(erg) else 'FEHLER'}: {ok}/{len(erg)}")
    return ok == len(erg)


def main():
    args = sys.argv[1:]
    if args == ["--selbsttest"]:
        return 0 if selbsttest() else 1
    if args not in ([], ["--zurueck"]):   # nie still live arbeiten (Lehre 5)
        print(f"unbekannter Schalter {args} — erlaubt: --zurueck, --selbsttest", file=sys.stderr)
        return 2
    zurueck = args == ["--zurueck"]
    scharf = os.environ.get("SCHARF") == "1"
    from kaufwille_zeile import gql
    n = gql('query($q:String!){pages(first:2, query:$q){nodes{id handle title body isPublished publishedAt}}}', {"q": f"handle:{HANDLE}"})["pages"]["nodes"]
    seite = next((p for p in n if p["handle"] == HANDLE), None)
    rl = gql('query($q:String!){urlRedirects(first:5, query:$q){nodes{id path target}}}', {"q": f"path:{VON}"})["urlRedirects"]["nodes"]
    schritte = plan(seite, rl, zurueck)
    print(f"Seite {HANDLE}: {'veröffentlicht' if seite and seite['isPublished'] else 'nicht veröffentlicht' if seite else 'fehlt'} | Weiterleitungen: {rl}")
    print("Schritte:", "; ".join(schritte))
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    if not seite or any(s.startswith(("schon", "Seite nicht", "⚠️")) for s in schritte):
        return 0 if seite else 1
    ok = True
    if not zurueck:
        os.makedirs(os.path.dirname(SICH), exist_ok=True)
        if not os.path.exists(SICH):   # die erste Sicherung bleibt (Zustand VOR dem Eingriff)
            json.dump(seite, open(SICH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for s in schritte:
        if s in ("unveröffentlichen", "veröffentlichen"):
            r = gql("mutation($id:ID!,$p:PageUpdateInput!){pageUpdate(id:$id,page:$p){page{id isPublished} userErrors{field message}}}",
                    {"id": seite["id"], "p": {"isPublished": s == "veröffentlichen"}})["pageUpdate"]
            print(" ", s, "→", r["page"], r["userErrors"])
            ok &= not r["userErrors"]
        elif s.startswith("Weiterleitung") and "anlegen" in s:
            r = gql("mutation($i:UrlRedirectInput!){urlRedirectCreate(urlRedirect:$i){urlRedirect{id path target} userErrors{field message}}}",
                    {"i": {"path": VON, "target": NACH}})["urlRedirectCreate"]
            print(" ", s, "→", r["urlRedirect"], r["userErrors"])
            ok &= not r["userErrors"]
        elif s.startswith("Weiterleitung löschen"):
            rid = s.split("(")[1].rstrip(")")
            r = gql("mutation($id:ID!){urlRedirectDelete(id:$id){deletedUrlRedirectId userErrors{field message}}}", {"id": rid})["urlRedirectDelete"]
            print(" ", s, "→", r)
            ok &= not r["userErrors"]
    # zurücklesen
    n2 = gql('query($q:String!){pages(first:2, query:$q){nodes{handle isPublished}}}', {"q": f"handle:{HANDLE}"})["pages"]["nodes"]
    rl2 = gql('query($q:String!){urlRedirects(first:5, query:$q){nodes{id path target}}}', {"q": f"path:{VON}"})["urlRedirects"]["nodes"]
    pub = next((p["isPublished"] for p in n2 if p["handle"] == HANDLE), None)
    gut = (pub == zurueck) and (any(r["target"] == NACH for r in rl2) != zurueck)
    print(("RÜCKGELESEN ✓ " if gut else "⚠️ RÜCKLESEN ABWEICHEND ") + f"isPublished={pub} | Weiterleitungen={rl2}")
    return 0 if (ok and gut) else 1


if __name__ == "__main__":
    sys.exit(main())
