#!/usr/bin/env python3
"""kanarien_bauen.py — baut data/erotik_kanarien.json aus ECHTEN Titeln (21.12.2026, einmalig).

Quellen:
  korpus        alle Korpus-Urteile (Messen A, 939) + 2 Korrekturen: Titel/Typ/Tags aus dem Bulk-Export 18:07 UTC, soll = ERWACHSENEN-WARE
  katalog       weitere echte Katalogtitel (nicht im Urteil, also unverdächtig) als Schutz-Kanarien: Massageöl ohne «intim»,
                Latex ohne Maske, Intim ohne Ausdauer … — nur, wo die Mutationsprobe sie braucht
  cj-log        echte englische CJ-Namen aus den Runner-Logs (/tmp/*.log, «relevant:/irrelevant:»): die 12 Erwachsenen-Namen (soll true)
                + Namen mit Risikowörtern, die Mode/harmlos sind (soll false)
  einzel-ohne-tag  Titel eines Einzelurteils OHNE dessen Tag (soll false) — bewacht die Tag-Bedingung des Einzelurteils
Tags werden auf die Tags reduziert, die die Regel lesen kann (tags_any der Einzelurteile)."""
import json, re, sys

B = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/erotik-2112"
REPO = "/home/user/aban-news-landing"
REGEL = json.load(open(REPO + "/data/erotik_regel.json"))
TAG_FELDER = sorted({t for e in REGEL["einzel"] for t in e.get("tags_any", [])})

urt = json.load(open(B + "/korpus_urteil.json"))
korr = json.load(open(REPO + "/dropship/erotik-tor-2112/urteil_korrekturen.json"))["korrekturen"]
ex = {}
with open(B + "/export_2112.jsonl") as f:
    for z in f:
        x = json.loads(z)
        ex[x["id"]] = x


def tags(x):
    return [t for t in (x.get("tags") or []) if t in TAG_FELDER]


kan = []
for u in urt:
    x = ex[u["gid"]]
    kan.append({"t": x["title"], "typ": x["productType"] or "", "tags": tags(x), "soll": u["urteil"] == "ERWACHSENEN-WARE",
                "q": "korpus", "u": u["urteil"], "gid": u["gid"].rsplit("/", 1)[-1]})
for k in korr:
    x = ex[k["gid"]]
    kan.append({"t": x["title"], "typ": x["productType"] or "", "tags": tags(x), "soll": True, "q": "korpus-korrektur",
                "u": "ERWACHSENEN-WARE", "gid": k["gid"].rsplit("/", 1)[-1]})

# echte Katalogtitel als Schutz-Kanarien (nicht im Urteil = unverdächtig; gid zur Nachprüfung)
EXTRA_KATALOG = [g.strip() for g in sys.argv[1].split(",")] if len(sys.argv) > 1 and sys.argv[1] else []
for g in EXTRA_KATALOG:
    x = ex["gid://shopify/Product/" + g]
    kan.append({"t": x["title"], "typ": x["productType"] or "", "tags": tags(x), "soll": False, "q": "katalog", "u": "—", "gid": g})

# echte CJ-Namen aus den Runner-Logs
ADULT_CJ = {
    "Alien Liquid Silicone Butt Plug", "Baoers Squirting Bullet Vibrator - Liquid Silicone Adult Toy",
    "CONDOMERIE - HANDPAINTED NOVELTY CONDOMS MACE", "Expandable Alien Liquid Silicone Butt Plug", "Fantasy Liquid Silicone Butt Plug",
    "Faux Leather Pet Collar With Metal Chain - Adult Role Play Choker For BDSM Training", "Liquid Silicone Butt Plug For Men & Women",
    "Liquid Silicone Butt Plug For Men & Women - Soft Unisex Anal Masturbator & Adult Toy",
    "Liquid Silicone Butt Plug For Men & Women, Ultra-Soft Unisex A Nal A Dult Toy",
    "Patent Leather Nose Hook Dog Leash Alloy Metal BDSM Bondage Restraint Toy For Adults",
    "Realistic Silicone Phallus Gag Adult BDSM Fetish Toy For Roleplay And Training",
    "Silicone Ball Gag Double Dildo - BDSM Bondage Restraint Adult Sex Toy for Couples"}
RISIKO = re.compile(r"(?i)erotic|seduct|nipple|nude|naked|(?<![a-z])lust|kinky|role ?play|adult toy|latex|harness|(?<![a-z])gag|(?<![a-z])plug|"
                    r"vibrat|(?<![a-z])wand|intimate|bondage|bdsm|fetish|dildo|condom|penis|prostat|bullet|whip|spank|pheromon|delay|enlarg|"
                    r"orgasm|g-?spot|(?<![a-z])maid|bunny|lingerie|choker|sexy")
cj = [z.rstrip("\n") for z in open(B + "/bau/cj_namen_logs.txt") if z.strip()]
for n in cj:
    if n in ADULT_CJ:
        kan.append({"t": n, "typ": "", "tags": [], "soll": True, "q": "cj-log", "u": "ERWACHSENEN-WARE (Name)"})
    elif RISIKO.search(n):
        kan.append({"t": n, "typ": "", "tags": [], "soll": False, "q": "cj-log", "u": "harmlos/Mode (Name)"})
fehlend = ADULT_CJ - set(cj)
assert not fehlend, fehlend

# Einzelurteile ohne ihren Tag: müssen false sein
for e in REGEL["einzel"]:
    if e.get("tags_any"):
        x = ex["gid://shopify/Product/" + e["gid"]]
        kan.append({"t": x["title"], "typ": x["productType"] or "", "tags": [], "soll": False, "q": "einzel-ohne-tag",
                    "u": "Tag-Bedingung", "gid": e["gid"]})

out = {"_": "Kanarien der Erotik-Regel (data/erotik_regel.json), 21.12.2026 — NUR echte Titel: «korpus» = alle Korpus-Urteile vom "
            "21.12. (Messen A, Bulk-Export 18:07 UTC, Bildsichtung; soll = ERWACHSENEN-WARE, GRENZFALL und HARMLOS = false) + 2 Korrekturen "
            "(dropship/erotik-tor-2112/urteil_korrekturen.json); «katalog» = weitere echte Katalogtitel als Schutz-Kanarien (gid zur "
            "Nachprüfung); «cj-log» = echte englische CJ-Namen aus den Runner-Logs (12 Erwachsenen-Namen = true, Mode/Harmloses mit "
            "Risikowörtern = false); «einzel-ohne-tag» = Titel eines Einzelurteils ohne seinen Tag (= false, bewacht die Tag-Bedingung). "
            "Tags auf die von der Regel lesbaren reduziert (tag_felder). Gebaut mit dropship/erotik-tor-2112/kanarien_bauen.py (Quellen: Bulk-Export 21.12. 18:07 UTC, Korpus-Urteil, Runner-Logs — liegen im Scratchpad der Sitzung).",
       "tag_felder": TAG_FELDER, "kanarien": kan}
with open(REPO + "/data/erotik_kanarien.json", "w", encoding="utf-8") as f:   # eine Zeile je Kanarienvogel (lesbar, diff-freundlich)
    f.write('{"_": ' + json.dumps(out["_"], ensure_ascii=False) + ',\n "tag_felder": ' + json.dumps(TAG_FELDER, ensure_ascii=False) + ',\n "kanarien": [\n')
    f.write(",\n".join("  " + json.dumps(k, ensure_ascii=False) for k in kan))
    f.write("\n ]\n}\n")
from collections import Counter
print(len(kan), Counter((k["q"], k["soll"]) for k in kan))
