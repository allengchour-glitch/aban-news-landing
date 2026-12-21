#!/usr/bin/env python3
"""Laufband bis Weihnachten (Betreiber 21.12.2026 «mach selbständig … ohne zu fragen» auf die Laufband-Frage):
CH-Lager-Werbung (Plüsch/Spielzeug, Kostüme) im Laufband aus, Geschenkkarte zuerst mit «Zu spät für die Post?».
Nur sections/header-group.json, nur bei unveränderter Live-Datei (md5). Rückweg: --zurueck (Sicherung).
Standard = Trockenlauf; SCHARF=1 schreibt."""
import hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
DATEI = "sections/header-group.json"
MD5_VOR = "1b0a18b10fa9f7ddb298b0151cc0504c"
SICH = os.path.join(os.path.dirname(__file__), "..", "dropship", "laufband-2112", "header-group.json.vor-laufband-2112")
NEU_GK = "🎁 Zu spät für die Post? Digitale Geschenkkarte ab CHF 25 – kommt sofort per E-Mail"
AUS = ["ls_announce_xmas", "ls_announce_4"]
REIHE = ["ls_announce_gk", "ls_announce_3", "ls_announce_1", "ls_announce_2", "ls_announce_5", "ls_announce_xmas", "ls_announce_4"]

def gql(q, v):
    from kaufwille_zeile import gql as g
    return g(q, v)

def theme():
    from main_theme import gid
    return gid()

def lesen(th):
    r = gql('query($id:ID!){theme(id:$id){files(filenames:["%s"]){nodes{checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}' % DATEI, {"id": th})
    n = r["theme"]["files"]["nodes"][0]
    return n["checksumMd5"], n["body"]["content"]

def patchen(raw):
    kopf, rest = raw.split("{", 1)[0], "{" + raw.split("{", 1)[1]
    d = json.loads(rest)
    s = d["sections"]["header_announcements_9jGBFp"]
    s["blocks"]["ls_announce_gk"]["settings"]["text"] = NEU_GK
    for b in AUS:
        s["blocks"][b]["disabled"] = True
    assert set(REIHE) == set(s["block_order"])
    s["block_order"] = REIHE
    return kopf + json.dumps(d, ensure_ascii=False, indent=2) + "\n"

def selbsttest():
    roh = open(SICH).read()
    neu = patchen(roh)
    d = json.loads("{" + neu.split("{", 1)[1])["sections"]["header_announcements_9jGBFp"]
    ok = (d["block_order"][0] == "ls_announce_gk" and all(d["blocks"][b].get("disabled") for b in AUS)
          and not d["blocks"]["ls_announce_3"].get("disabled") and d["blocks"]["ls_announce_gk"]["settings"]["text"] == NEU_GK
          and neu.startswith("/*"))
    # Gegenprobe: ohne Patch muss der Test scheitern
    d0 = json.loads("{" + roh.split("{", 1)[1])["sections"]["header_announcements_9jGBFp"]
    gegen = d0["block_order"][0] != "ls_announce_gk"
    print("SELBSTTEST", "ok" if ok and gegen else "FEHLER"); return ok and gegen

def main():
    if "--selbsttest" in sys.argv:
        sys.exit(0 if selbsttest() else 1)
    th = theme(); md5, raw = lesen(th)
    if "--zurueck" in sys.argv:
        neu = open(SICH).read()
    else:
        if md5 != MD5_VOR:
            print("ABBRUCH: Live-Datei geändert", md5); sys.exit(2)
        if not os.path.exists(SICH):
            open(SICH, "w").write(raw)
        neu = patchen(raw)
    if os.environ.get("SCHARF") != "1":
        print("TROCKEN: würde schreiben", len(neu), "Zeichen"); return
    r = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
            {"id": th, "files": [{"filename": DATEI, "body": {"type": "TEXT", "value": neu}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        print("FEHLER", r["userErrors"]); sys.exit(1)
    md5n, rawn = lesen(th)
    d = json.loads("{" + rawn.split("{", 1)[1])["sections"]["header_announcements_9jGBFp"]
    print("GESCHRIEBEN md5", md5n, "erste:", d["block_order"][0], "aus:", [b for b in d["block_order"] if d["blocks"][b].get("disabled")])

if __name__ == "__main__":
    main()
