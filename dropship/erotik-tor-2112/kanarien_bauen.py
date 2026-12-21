#!/usr/bin/env python3
"""kanarien_bauen.py — baut data/erotik_kanarien.json aus ECHTEN Titeln (21.12.2026, einmalig).

Quellen:
  korpus        alle Korpus-Urteile (Messen A, 939) + 2 Korrekturen: Titel/Typ/Tags aus dem Bulk-Export 18:07 UTC, soll = ERWACHSENEN-WARE
  katalog       weitere echte Katalogtitel (nicht im Urteil, also unverdächtig) als Schutz-Kanarien: Massageöl ohne «intim»,
                Latex ohne Maske, Intim ohne Ausdauer … — nur, wo die Mutationsprobe sie braucht
  cj-log        echte englische CJ-Namen aus den Runner-Logs (/tmp/*.log, «relevant:/irrelevant:»): die 12 Erwachsenen-Namen (soll true)
                + Namen mit Risikowörtern, die Mode/harmlos sind (soll false)
  einzel-ohne-tag  Titel eines Einzelurteils OHNE dessen Tag (soll false) — bewacht die Tag-Bedingung des Einzelurteils
  NACHBESSERUNG RUNDE 1 (Prüfer R1, 21.12. abends):
  einzel-fremd-tags     Titel eines Einzelurteils mit NORMALEN Tags (cj-real, dropship, neuheit), ohne Adult-Tag (soll false) — der
                        realistische Fall «fremdes Produkt, gleicher Titel»; fängt «irgendein Tag genügt»
  einzel-titel-ergaenzt Einzelurteil-Titel + « · 30 Stück» mit dem Adult-Tag, OHNE gid (soll false) — fängt «Titel beginnt mit»
  einzel-gid            derselbe ergänzte Titel, nur normale Tags, aber MIT der gid des beurteilten Produkts (soll true) — Treffer über die gid
  cj-log (f=cj)         die CJ-Namen laufen jetzt durch das Importer-Tor ist_erotik_cj (breitere Liste «cj_name»); Korpus = alte Liste ∪
                        Runner-Logs vom 21.12. abends (12'594 Namen, scratchpad nachb1/cj_namen.txt)
  cj-typisch (f=cj)     KONSTRUIERTE englische Namen nach CJ-Muster für Wörter der Liste «cj_name», die in den Logs (noch) nicht vorkommen
                        (cock ring, nipple clamps, anal beads, chastity cage, aircraft cup, jump egg …) + Grenz-Kanarien (Peacock Ring).
                        Einzige nicht-echte Kanarien der Datei, darum eigene Quelle.
  pruefer-r1            Komposita-Fehltreffer aus dem Prüfbericht (Intimrasierer mit Akku-Ausdauer, Badehaube/Schwimmhaube aus Latex): soll false
  puppe-betreiber       Partygag-Puppen (GRENZFALL, Betreiber-Entscheid): soll false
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
KORR = {k["gid"]: k for k in korr}   # Runde 2: eine Korrektur ÜBERSCHREIBT das Korpus-Urteil desselben Produkts (sonst zwei Vögel mit Gegen-Soll)
for u in urt:
    x = ex[u["gid"]]
    ur = KORR[u["gid"]]["neu"] if u["gid"] in KORR else u["urteil"]
    kan.append({"t": x["title"], "typ": x["productType"] or "", "tags": tags(x), "soll": ur == "ERWACHSENEN-WARE",
                "q": "korpus", "u": ur + (" (korrigiert)" if u["gid"] in KORR and ur != u["urteil"] else ""), "gid": u["gid"].rsplit("/", 1)[-1]})
im_urteil = {u["gid"] for u in urt}
for k in korr:
    x = ex[k["gid"]]
    if k["gid"] in im_urteil:
        continue   # steht schon als «korpus» (mit korrigiertem Urteil) in der Liste
    if k.get("betreiber_entscheid"):
        if k["gid"] in im_urteil:
            continue   # steht schon als «korpus» (GRENZFALL) in der Liste
        kan.append({"t": x["title"], "typ": x["productType"] or "", "tags": tags(x), "soll": False, "q": "puppe-betreiber",
                    "u": "GRENZFALL (Betreiber-Entscheid)", "gid": k["gid"].rsplit("/", 1)[-1]})
        continue
    kan.append({"t": x["title"], "typ": x["productType"] or "", "tags": tags(x), "soll": k["neu"] == "ERWACHSENEN-WARE", "q": "korpus-korrektur",
                "u": k["neu"], "gid": k["gid"].rsplit("/", 1)[-1]})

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
    "Silicone Ball Gag Double Dildo - BDSM Bondage Restraint Adult Sex Toy for Couples",
    # Nachbesserung Runde 1: zerlegte Wörter (CJ umgeht so die eigene Sperrliste) — nur das Importer-Tor (cj_name) trifft sie
    "Alien-shaped Masturb Ation Device Liquid Silicone Toy", "Eugene Grinder Liquid Silicone  A Dult Toy For Women",
    "King Liquid Silicone A Dult Toy", "Nubis Grinding Liquid Silicone A Dult Toy For Women", "Squirting Liquid Silicone A Dult Toy",
    # Nachbesserung Runde 2 (Prüfer R2): zwei echte Log-Namen, die in allen drei Importern angelegt wurden
    "Men's Energy Care Oil", "Non-Piercing Fake Nipple Ring Clip-On Body Jewelry - Women's Bell Chain Breast Ornament"}
RISIKO = re.compile(r"(?i)erotic|seduct|nipple|nude|naked|(?<![a-z])lust|kinky|role ?play|adult toy|latex|harness|(?<![a-z])gag|(?<![a-z])plug|"
                    r"vibrat|(?<![a-z])wand|intimate|bondage|bdsm|fetish|dildo|condom|penis|prostat|bullet|whip|spank|pheromon|delay|enlarg|"
                    r"orgasm|g-?spot|(?<![a-z])maid|bunny|lingerie|choker|sexy|"
                    r"unisex|(?<![a-z])sex|analog|canal|(?<![a-z])anal|cock|(?<![a-z])sm(?![a-z])|a dult|masturb|(?<![a-z])egg|spank|"
                    r"clit|vagin|chast|aphrod|adult|pussy|(?<![a-z])doll|(?<![a-z])cup(?![a-z])|strap ?-?on|lubric|massager|"
                    r"(?<![a-z])ring(?![a-z])|"
                    # Runde 2: Risikowörter der erweiterten Liste cj_name — echte harmlose Log-Namen mit diesen Wörtern werden Schutz-Kanarien
                    r"cuff|restraint|binder|flog|strap|(?<![a-z])doll|strok|hentai|waifu|(?<![a-z])rose(?![a-z])|erect|(?<![a-z])hood(?![a-z])|"
                    r"(?<![a-z])mask(?![a-z])|(?<![a-z])games?(?![a-z])|couple|vitality|energy|enhanc|potency|(?<![a-z])oil(?![a-z])|serum|pleasure|"
                    r"thrust|slave|(?<![a-z])vibes?(?![a-z])|pant(?:y|ies)|(?<![a-z])wand|stim|willow|easter|(?<![a-z])lit(?![a-z])|concrete|spreader")
ALT_FALSE = {k["t"] for k in json.load(open(REPO + "/data/erotik_kanarien.json"))["kanarien"] if k.get("q") == "cj-log" and not k["soll"]}   # die 256 der ersten Fassung bleiben alle
cj = [z.rstrip("\n") for z in open(B + "/cj_namen_r2.txt") if z.strip()]   # Runde 2: Runner-Logs bis 22.12. 00 UTC (cj_namen_r2.txt ⊇ nachb1/cj_namen.txt)
MAX_JE_WORT = 25   # je Risikowort höchstens so viele harmlose Namen (sonst tragen «ring»/«adult»/«cup» tausende Zeilen bei)
je_wort = {}
for n in cj:
    if n in ADULT_CJ:
        kan.append({"t": n, "typ": "", "tags": [], "soll": True, "q": "cj-log", "f": "cj", "u": "ERWACHSENEN-WARE (Name)"})
        continue
    m = RISIKO.search(n)
    if m:
        w = m.group(0).lower()
        je_wort[w] = je_wort.get(w, 0) + 1
        if je_wort[w] <= MAX_JE_WORT or n in ALT_FALSE:
            kan.append({"t": n, "typ": "", "tags": [], "soll": False, "q": "cj-log", "f": "cj", "u": "harmlos/Mode (Name)"})
fehlend = ADULT_CJ - set(cj)
assert not fehlend, fehlend

# Einzelurteile ohne ihren Tag: müssen false sein
for e in REGEL["einzel"]:
    if e.get("tags_any"):
        x = ex["gid://shopify/Product/" + e["gid"]]
        kan.append({"t": x["title"], "typ": x["productType"] or "", "tags": [], "soll": False, "q": "einzel-ohne-tag",
                    "u": "Tag-Bedingung", "gid": e["gid"]})

# ── Nachbesserung Runde 1 ────────────────────────────────────────────────────────────────────────────────────────────────
NORMAL = ["cj-real", "dropship", "neuheit"]
for e in REGEL["einzel"]:
    x = ex["gid://shopify/Product/" + e["gid"]]
    typ = x["productType"] or ""
    if e.get("tags_any"):
        kan.append({"t": x["title"], "typ": typ, "tags": NORMAL, "soll": False, "q": "einzel-fremd-tags", "u": "fremdes Produkt, gleicher Titel", "gid": e["gid"]})
    kan.append({"t": x["title"] + " · 30 Stück", "typ": typ, "tags": list(e.get("tags_any") or []), "soll": False, "q": "einzel-titel-ergaenzt",
                "u": "Titel gleich, nicht «beginnt mit»", "gid": e["gid"]})
    kan.append({"t": x["title"] + " · 30 Stück", "typ": typ, "tags": NORMAL, "soll": True, "q": "einzel-gid", "u": "Treffer über die gid",
                "gid": e["gid"], "mit_gid": "gid://shopify/Product/" + e["gid"]})
CJ_TYPISCH = [   # (Name, soll) — konstruiert nach CJ-Muster; jedes true-Beispiel trägt GENAU EIN Wort der Liste cj_name (Mutationsprobe)
    ("Funny Sex Dice For Couples Party Game", True), ("Sexual Wellness Massager For Couples", True),
    ("Silicone Anal Beads With Pull Ring", True), ("Stainless Steel Cock Ring For Men", True),
    ("Adjustable Nipple Clamps With Metal Chain", True), ("Male Aircraft Cup Soft Silicone Sleeve", True),
    ("Wireless Remote Control Jump Egg For Women", True), ("Realistic Pocket Pussy For Men", True),
    ("Curved G-Spot Massager For Women", True), ("Leather Mouth Gag With Buckle Strap", True), ("Long Lasting Delay Spray 10ml", True),
    ("PU Leather Spanking Paddle", True), ("Realistic Dil Do With Suction Cup Base", True), ("Mini Bullet Vib Rator For Women", True),
    ("Male Chastity Cage Stainless Steel", True), ("Clitoral Sucking Stimulator For Women", True), ("Realistic Vagina Toy For Men", True),
    ("Vintage Peacock Ring Adjustable Enamel", False), ("Baby Bottle Nipple Cleaning Brush", False), ("Strap On Headlamp Rechargeable", False),
    ("Bicycle Chain Lubricant 50ml", False), ("Stainless Steel Egg Cup Holder", False),
    # CJ-KATEGORIE (zweites Feld): neutraler Name, die Kategorie trägt das Wort — und umgekehrt eine harmlose Kategorie mit «Unisex»
    ("Soft Silicone Massage Wand For Couples", True, "Adult Products"), ("Cotton Hoodie With Front Pocket", False, "Unisex Clothing"),
    # ── Nachbesserung Runde 2 (Prüfer R2: 35 von 62 typischen Erwachsenen-Namen gingen durch) — je neue Alternative EIN Name, der nur sie trägt ──
    ("Under Mattress Bed Restraint System With Straps", True), ("Plush Handcuffs For Couples Night", True),
    ("Adjustable Spreader Bar With Cuffs", True), ("Leather Arm Binder With D Rings", True), ("Faux Leather Flogger With Braided Handle", True),
    ("Double Ended Strapon Harness Adjustable", True), ("Water Based Lubricant 100ml", True), ("Realistic Love Doll Silicone Torso", True),
    ("Automatic Male Stroker Cup", True), ("Hentai Stickers Waifu Ahegao 50pcs", True), ("Clit Sucker Tongue Licking Toy", True),
    ("Rose Toy For Women With Tongue", True), ("Silicone Erection Ring For Men", True), ("Neoprene Puppy Play Hood", True),
    ("Latex Hood With Zipper Black", True), ("Transparent Full Head Hood With Breathing Holes", True), ("Adult Board Game Drunk Night", True),
    ("Female Pleasure Enhancer Gel 20ml", True), ("Automatic Thrusting Machine With Remote", True), ("Stainless Steel Urethral Sound Set", True),
    ("PU Leather Slave Collar With Leash", True), ("Soft Cotton Shibari Rope 10m", True), ("Vibrating Panties With Remote Control", True),
    ("Mini Bullet Vibe Waterproof", True), ("AV Wand Massager For Women", True), ("Electric Shock E-Stim Kit", True),
    # Schutz-Ausnahmen der Liste (je eine Bedingung, ohne die der Name fälschlich gestoppt würde)
    ("Baby Bottle Nipple Sucker Cleaner", False), ("Love Eggs Easter Decoration Set", False), ("Artificial Pussy Willow Branches Decor", False),
    ("G-Spot Light Bar For Truck", False), ("Spanking New Design Shoes", False), ("Kids Police Handcuffs Toy With Keys", False),
    ("Ankle Cuff Straps For Cable Machine Gym", False), ("Hammock Spreader Bar Wooden 120cm", False), ("Halloween Old Man Latex Mask", False),
    ("Bohemian Slave Bracelet Hand Chain", False),
    # linke Wortgrenze der gespreizten Wörter («c lit or» in «Acrylic Lit Organizer»)
    ("Acrylic Lit Organizer For Desk", False), ("Magic Lit Orb Night Lamp", False)]
for n, soll, *kat in CJ_TYPISCH:
    kan.append({"t": n, "typ": kat[0] if kat else "", "tags": [], "soll": soll, "q": "cj-typisch", "f": "cj", "u": "konstruiert nach CJ-Muster"})
for t, typ in (("Intimrasierer für Damen mit langer Akku-Ausdauer", "Beauty-Tools"), ("Badehaube aus Latex für Erwachsene", "Sport & Outdoor"),
               ("Latex-Schwimmhaube für Damen", "Sport & Outdoor")):
    kan.append({"t": t, "typ": typ, "tags": [], "soll": False, "q": "pruefer-r1", "u": "Kompositum-Fehltreffer (Prüfbericht R1)"})
for t, typ in (("Betonvibrator mit Rüttelflasche 1500 W", "Werkzeug & Heimwerken"), ("Concrete Vibrator Motor 1.5KW", "")):
    kan.append({"t": t, "typ": typ, "tags": [], "soll": False, "q": "pruefer-r2", "u": "Rüttler vom Bau, Ausnahme «beton|concrete» (Prüfbericht R2)"})

out = {"_": "Kanarien der Erotik-Regel (data/erotik_regel.json), 21.12.2026 — NUR echte Titel: «korpus» = alle Korpus-Urteile vom "
            "21.12. (Messen A, Bulk-Export 18:07 UTC, Bildsichtung; soll = ERWACHSENEN-WARE, GRENZFALL und HARMLOS = false) + 2 Korrekturen "
            "(dropship/erotik-tor-2112/urteil_korrekturen.json); «katalog» = weitere echte Katalogtitel als Schutz-Kanarien (gid zur "
            "Nachprüfung); «cj-log» = echte englische CJ-Namen aus den Runner-Logs (12 Erwachsenen-Namen = true, Mode/Harmloses mit "
            "Risikowörtern = false); «einzel-ohne-tag» = Titel eines Einzelurteils ohne seinen Tag (= false, bewacht die Tag-Bedingung). "
            "Tags auf die von der Regel lesbaren reduziert (tag_felder). NACHBESSERUNG RUNDE 1 (Prüfer R1): «f»: «cj» = der Vogel bewacht das Importer-Tor am CJ-Namen (ist_erotik_cj/istErotikCj), sonst ist_erotik; «mit_gid» = die gid wird mitgegeben (Einzelurteil über die gid). Neue Quellen: «einzel-fremd-tags» (Einzelurteil-Titel + normale Tags = false), «einzel-titel-ergaenzt» (Titel + « · 30 Stück» = false), «einzel-gid» (derselbe Titel, normale Tags, gid = true), «pruefer-r1» (Intimrasierer/Badehaube = false), «puppe-betreiber» (Partygag-Puppen = false), «cj-typisch» = die EINZIGEN konstruierten Namen (CJ-Muster für Wörter, die in den Logs noch fehlen). NACHBESSERUNG RUNDE 2 (Prüfer R2): «Intim-Pflegeserum für Frauen» = ERWACHSENEN-WARE (Einzelurteil, Korrektur überschreibt das Korpus-Urteil), «Date Night Würfel Spiel für Paare» = GRENZFALL (Betreiber-Entscheid); «cj-typisch» um je einen Namen pro neuer Alternative der Liste cj_name und um Schutz-Ausnahmen erweitert; «pruefer-r2» = Betonvibrator/Concrete Vibrator (= false). Gebaut mit dropship/erotik-tor-2112/kanarien_bauen.py (Quellen: Bulk-Export 21.12. 18:07 UTC, Korpus-Urteil, Runner-Logs — liegen im Scratchpad der Sitzung).",
       "tag_felder": TAG_FELDER, "kanarien": kan}
with open(REPO + "/data/erotik_kanarien.json", "w", encoding="utf-8") as f:   # eine Zeile je Kanarienvogel (lesbar, diff-freundlich)
    f.write('{"_": ' + json.dumps(out["_"], ensure_ascii=False) + ',\n "tag_felder": ' + json.dumps(TAG_FELDER, ensure_ascii=False) + ',\n "kanarien": [\n')
    f.write(",\n".join("  " + json.dumps(k, ensure_ascii=False) for k in kan))
    f.write("\n ]\n}\n")
from collections import Counter
print(len(kan), Counter((k["q"], k["soll"]) for k in kan))
