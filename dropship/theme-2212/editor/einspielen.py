#!/usr/bin/env python3
"""einspielen.py: Gestalter-Korrekturen vom 22.12.2026 ins Live-Theme (zwei neue Assets + ein Block im Kopf von layout/theme.liquid).

  python3 dropship/theme-2212/editor/einspielen.py                      Trockenlauf (liest live, schreibt nichts)
  SCHARF=1 python3 dropship/theme-2212/editor/einspielen.py             Assets schreiben + zurücklesen, dann theme.liquid
  SCHARF=1 python3 dropship/theme-2212/editor/einspielen.py --anker     wie oben, wenn theme.liquid inzwischen anderswo geändert wurde: setzt nur den Block in die LIVE-Fassung ein
  SCHARF=1 python3 dropship/theme-2212/editor/einspielen.py --zurueck   nimmt nur den Block wieder heraus (Assets bleiben liegen, ohne Block wirkungslos)

Vorbedingung: Prüfsumme der Live-Datei = alt/layout__theme.liquid, sonst Abbruch (Exit 2). Sicherung der Live-Fassung vor jedem Schreiben nach alt/.
"""
import hashlib
import os
import sys
import time

H = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(H, "..", "..", ".."))
sys.path[:0] = [H, os.path.join(REPO, "automation")]
from bauen import KOPF_ALT, KOPF_NEU, V640, TASSE  # noqa: E402,F401
from seo_autopilot import gql  # noqa: E402

LAYOUT = "layout/theme.liquid"
ASSETS = ["lspod-designer-v6-6.4.0-lx1.js", "lspod-designer-v6-6.4.0-tasse1-lx1.js"]


def datei(p):
    return open(os.path.join(H, p), encoding="utf-8", newline="").read()


def sha(t):
    return hashlib.sha256(t.encode()).hexdigest()


def md5(t):
    return hashlib.md5(t.encode()).hexdigest()


def frage(q, v=None):
    r = gql(q, v or {})
    return r.get("data") or r


def lesen(th, namen):
    r = frage("query($i:ID!,$n:[String!]!){theme(id:$i){role files(filenames:$n,first:5){nodes{filename checksumMd5 size body{... on OnlineStoreThemeFileBodyText{content}}}}}}", {"i": th, "n": namen})["theme"]
    if r["role"] != "MAIN":
        raise SystemExit("Theme ist nicht MAIN")
    return {n["filename"]: n for n in r["files"]["nodes"]}


def schreiben(th, name, text):
    r = frage("mutation($i:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$i,files:$f){upsertedThemeFiles{filename} userErrors{field message}}}",
              {"i": th, "f": [{"filename": name, "body": {"type": "TEXT", "value": text}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"{name}: {r['userErrors']}")
    for _ in range(10):
        time.sleep(3)
        n = lesen(th, [name]).get(name)
        if n and (n["checksumMd5"] == md5(text) or (n["body"] or {}).get("content") == text):
            print(f"  geschrieben und zurückgelesen: {name} ({len(text.encode())} Bytes)")
            return
    raise SystemExit(f"RÜCKLESEN FEHLT: {name}")


def main():
    scharf, zurueck, anker = os.environ.get("SCHARF") == "1", "--zurueck" in sys.argv, "--anker" in sys.argv
    th = frage('{themes(first:1,roles:MAIN){nodes{id name}}}')["themes"]["nodes"][0]
    print(th["name"], th["id"])
    live = lesen(th["id"], [LAYOUT])[LAYOUT]["body"]["content"]
    drin, frei = live.count(KOPF_NEU), live.count(KOPF_ALT)
    print(f"  live {LAYOUT}: sha256 {sha(live)[:16]}, erwartet {sha(datei('alt/layout__theme.liquid'))[:16]}, Block drin: {bool(drin)}")
    if zurueck:
        if drin != 1:
            print("  Block nicht (genau einmal) vorhanden: nichts zu tun" if not drin else "  Block mehrfach: Abbruch")
            return 0 if not drin else 2
        ziel = live.replace(KOPF_NEU, KOPF_ALT)
    else:
        if drin:
            print("  schon eingespielt")
            return 0
        if frei != 1:
            print("  Anker fehlt oder mehrfach: Abbruch")
            return 2
        if sha(live) != sha(datei("alt/layout__theme.liquid")) and not anker:
            print("  Live-Datei wurde seit der Vorlage geändert: Abbruch. Nach Durchsicht mit --anker nur den Block einsetzen.")
            return 2
        ziel = live.replace(KOPF_ALT, KOPF_NEU)
    if not scharf:
        print(f"  TROCKEN: {LAYOUT} {len(live)} → {len(ziel)} Zeichen" + ("" if zurueck else f", dazu {len(ASSETS)} Assets"))
        return 0
    open(os.path.join(H, "alt", "layout__theme.liquid.live-" + time.strftime("%Y%m%d-%H%M%S")), "w", encoding="utf-8", newline="").write(live)
    if not zurueck:
        for a in ASSETS:
            schreiben(th["id"], "assets/" + a, datei("neu/" + a))
    if lesen(th["id"], [LAYOUT])[LAYOUT]["body"]["content"] != live:
        print("  Live-Datei änderte sich während des Laufs: Abbruch vor dem Layout")
        return 2
    schreiben(th["id"], LAYOUT, ziel)
    print("FERTIG. Prüfen: node dropship/theme-2212/editor/test.mjs live kurz shirt-zum-selbstgestalten")
    return 0


if __name__ == "__main__":
    sys.exit(main())
