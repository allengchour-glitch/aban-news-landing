#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""blackweek_aufraeumen_3011.py — Black Week zurückbauen (30.11.2026 23:10 UTC, Routine «Black Week aufräumen»).

Der Rabatt «Black Week: 15 % ab CHF 80» endete automatisch am 30.11. 22:59 UTC. Dieses Skript nimmt die Spuren weg:
  1) Live-Theme, sections/header-group.json: Block `ls_announce_bw` samt Eintrag in block_order entfernen;
     in `ls_announce_4` (Kostüme) «im November» streichen (November ist vorbei). Rest der Datei bleibt (kopf + json.dumps wie die Vorgänger-Skripte).
  2) Kollektion `black-week` aus dem Online Store nehmen (NICHT löschen) und eine Weiterleitung
     /collections/black-week → /collections/weihnachten-2026 anlegen, damit alte Links (Klaviyo, Metricool, Google) nicht ins Leere laufen.

  python3 automation/blackweek_aufraeumen_3011.py            # Trockenlauf
  SCHARF=1 python3 automation/blackweek_aufraeumen_3011.py   # sichern, schreiben, zurücklesen
Rückweg: Sicherung theme_backup/sections__header-group.json.vor-blackweek-aufraeumen-3011 per themeFilesUpsert zurückschreiben;
Kollektion wieder im Online Store veröffentlichen (publishablePublish) und die Weiterleitung löschen.
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from kaufwille_zeile import gql  # noqa: E402
from main_theme import gid  # noqa: E402

HG = "sections/header-group.json"
SICH = os.path.join(HIER, "..", "theme_backup", "sections__header-group.json.vor-blackweek-aufraeumen-3011")
SEK, BW, K4 = "header_announcements_9jGBFp", "ls_announce_bw", "ls_announce_4"
ALT_K4 = "für Partys im November und die Fasnacht ab 11.11."
NEU_K4 = "für Partys und die Fasnacht ab 11.11."
ONLINE_STORE = "gid://shopify/Publication/301970915713"
VON, NACH = "/collections/black-week", "/collections/weihnachten-2026"


def lesen(th):
    n = gql('query($i:ID!){theme(id:$i){files(filenames:["%s"]){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}' % HG, {"i": th})["theme"]["files"]["nodes"][0]
    return n["body"]["content"], n["checksumMd5"]


def zerlegen(raw):
    i = raw.find("{", raw.find("*/") if "*/" in raw else 0)
    return raw[:i], json.loads(raw[i:])


def neu_inhalt(raw):
    """Rein: (neuer Dateiinhalt, Meldungen). Ändert nur ls_announce_bw (weg) und den Text von ls_announce_4."""
    kopf, j = zerlegen(raw)
    s = j["sections"][SEK]
    meld = []
    if BW in s["blocks"]:
        del s["blocks"][BW]
        meld.append(f"{BW} entfernt")
    if BW in s["block_order"]:
        s["block_order"].remove(BW)
    t = s["blocks"][K4]["settings"]["text"]
    if ALT_K4 in t:
        s["blocks"][K4]["settings"]["text"] = t.replace(ALT_K4, NEU_K4)
        meld.append(f"{K4}: «im November» gestrichen")
    return kopf + json.dumps(j, ensure_ascii=False, indent=2), meld


def schreiben(th, inhalt):
    r = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
            {"id": th, "files": [{"filename": HG, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {r['userErrors']}")


def selbsttest():
    probe = ('/* kopf */\n{"sections":{"%s":{"type":"header-announcements","blocks":{"%s":{"settings":{"text":"BW"}},"%s":{"settings":{"text":"Kostüme – %s (Lieferdatum)"}},"ls_announce_1":{"settings":{"text":"x"}}},'
             '"block_order":["%s","ls_announce_1","%s"]}}}' % (SEK, BW, K4, ALT_K4, BW, K4))
    neu, meld = neu_inhalt(probe)
    kopf, j = zerlegen(neu)
    s = j["sections"][SEK]
    f = []
    if BW in s["blocks"] or BW in s["block_order"]:
        f.append("BW noch da")
    if s["block_order"] != ["ls_announce_1", K4] or "ls_announce_1" not in s["blocks"]:
        f.append(f"Reihenfolge {s['block_order']}")
    if "im November" in s["blocks"][K4]["settings"]["text"] or "Lieferdatum" not in s["blocks"][K4]["settings"]["text"]:
        f.append("K4-Text")
    if not neu.startswith("/* kopf */"):
        f.append("Kopf weg")
    neu2, meld2 = neu_inhalt(neu)
    if meld2:
        f.append(f"zweiter Lauf ändert noch: {meld2}")
    print("SELBSTTEST " + ("FEHLER: " + "; ".join(f) if f else "OK (4 Prüfungen)"))
    return 1 if f else 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    scharf = os.environ.get("SCHARF") == "1"
    th = gid(frisch=True)
    raw, md5 = lesen(th)
    neu, meld = neu_inhalt(raw)
    print("Theme", th, "| Datei md5", md5, "|", "; ".join(meld) or "Header nichts zu tun")
    redirects = gql('{urlRedirects(first:5, query:"path:%s"){nodes{id path target}}}' % VON)["urlRedirects"]["nodes"]
    col = gql('{collectionByHandle(handle:"black-week"){id title}}')["collectionByHandle"]
    print("Kollektion:", col, "| vorhandene Weiterleitung:", redirects)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    ok = True
    if meld:
        open(SICH, "w", encoding="utf-8").write(raw)
        schreiben(th, neu)
        for _ in range(6):
            time.sleep(3)
            raw2, md5_2 = lesen(th)
            if BW not in raw2:
                break
        good = BW not in raw2
        print("Header: " + ("RÜCKGELESEN ✓" if good else "⚠️ RÜCKLESEN FEHLT") + f" md5 {md5} → {md5_2}")
        ok &= good
    if col and not redirects:
        r = gql("mutation($i:UrlRedirectInput!){urlRedirectCreate(urlRedirect:$i){urlRedirect{id path target} userErrors{field message}}}", {"i": {"path": VON, "target": NACH}})["urlRedirectCreate"]
        print("Weiterleitung:", r["urlRedirect"], r["userErrors"])
        ok &= not r["userErrors"]
    if col:
        u = gql("mutation($id:ID!,$in:[PublicationInput!]!){publishableUnpublish(id:$id,input:$in){userErrors{field message}}}",
                {"id": col["id"], "in": [{"publicationId": ONLINE_STORE}]})["publishableUnpublish"]
        print("Online Store:", "abgenommen" if not u["userErrors"] else u["userErrors"])
        ok &= not u["userErrors"]
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
