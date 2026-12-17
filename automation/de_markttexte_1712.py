#!/usr/bin/env python3
"""DE-Markttexte (17.12.2026): marktspezifische Fassung (Adaption) der Produkttexte für den
Markt «Deutschland (Test)» — der CH-Text bleibt unverändert.

Weg (Shopify-Doku «Manage translations of merchant-provided content», Schritt 6 «Adapt content
for a market»): translationsRegister mit locale = Hauptsprache des Shops («de») UND marketId.
Ohne marketId lehnt Shopify die Hauptsprache ab (INVALID_LOCALE_FOR_SHOP) — darum kann dieses
Werkzeug den CH-Text gar nicht überschreiben; es schreibt nie productUpdate.

Felder: body_html, meta_description (meta_title/title nur, falls dort CH-Sätze stehen).
Ersetzt werden NUR die CH-Sätze aus ERSETZUNGEN (Versand, Rückgabe, Schweizer Shop/🇨🇭, TWINT,
CHF-Beträge). Bleibt danach ein CH-Rest stehen, wird das Feld NICHT geschrieben (fail-closed).

Aufruf:
  python3 automation/de_markttexte_1712.py               # Trockenlauf (Standard), Diff von 3 Beispielen
  SCHARF=1 python3 automation/de_markttexte_1712.py      # schreiben + zurücklesen + CH-Hash vorher/nachher
  python3 automation/de_markttexte_1712.py --pruefen     # Adaptionen lesen: vorhanden, aktuell (outdated?), CH-Rest
  SCHARF=1 python3 automation/de_markttexte_1712.py --zurueck   # translationsRemove(locales [de], marketIds [DE])
  python3 automation/de_markttexte_1712.py --selbsttest
Exit 0 = ok, 2 = Befund, 1 = Fehler.
"""
import difflib
import hashlib
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
MARKT = "gid://shopify/Market/129884422535"     # «Deutschland (Test)», DRAFT
LOCALE = "de"                                   # Hauptsprache des Shops
TAG = "markt-de-test"
FELDER = ("body_html", "meta_description", "meta_title", "title")
PROTOKOLL = os.path.join(REPO, "dropship", "de-test-1712", "markttexte")

DE_VERSAND = "Versand 5,90 €, gratis ab 60 €"
DE_SHOP = "Shop aus der Schweiz, Lieferung nach Deutschland"

# Reihenfolge zählt: lange, spezifische Sätze zuerst, dann allgemeine Reste.
ERSETZUNGEN = [
    # Lieferkasten oben
    (r"(Lieferzeit</strong>\s*)Schweiz:", r"\1Deutschland:"),
    (r"Versand nur in die Schweiz und nach Liechtenstein", DE_SHOP),
    # Versand-Sätze
    (r"🇨🇭\s*Gratis-Versand in der Schweiz ab CHF\s*50", DE_VERSAND),
    (r"Versand CHF\s*\d+(?:[.,]\d+)?,\s*ab CHF\s*50 gratis", DE_VERSAND),
    (r"Versand in der Schweiz ab CHF\s*50 gratis", DE_VERSAND),
    (r"Gratis[- ]Versand ab CHF\s*50", DE_VERSAND),
    (r"🇨🇭\s*Schweiz\s*·\s*Lieferung", DE_SHOP + " · Lieferung"),
    # Rückgabe → Widerruf
    (r"30-Tage-Rückgaberecht", "14-tägige Widerrufsrecht"),
    (r"30 Tage Rückgaberecht", "14 Tage Widerrufsrecht"),
    (r"30 Tage Rückgabe", "14 Tage Widerrufsrecht"),
    # Schweizer Shop / Flagge
    (r"🇨🇭\s*Schweizer (?:Online-)?Shop", DE_SHOP),
    (r"Schweizer (?:Online-)?Shop, Lieferung (?:in die ganze Schweiz|CH &(?:amp;)? LI)", DE_SHOP),
    (r"bei LuxeStyle – Schweizer Online-Shop", "bei LuxeStyle – " + DE_SHOP),
    (r"bei LuxeStyle Schweiz", "bei LuxeStyle – " + DE_SHOP),
    # TWINT
    (r"💳\s*TWINT,\s*Karte (&amp;|&) Klarna", r"💳 Karte \1 Klarna"),
    (r"mit TWINT oder Klarna", "mit Karte oder Klarna"),
    (r"\s*·\s*TWINT (?:&amp;|&) Klarna", ""),
    # CHF-Beträge im Text (Preis steht in EUR an der Kasse)
    (r"CHF\s*\d+(?:[.,]\d+)?\s*·\s*Gratis Versand", DE_VERSAND),
    (r"CHF\s*\d+(?:[.,]\d+)?\s*·\s*", ""),
]
# Was danach NICHT mehr vorkommen darf (sonst Feld nicht schreiben).
REST = re.compile(r"CHF|TWINT|Twint|🇨🇭|Schweizer Shop|Schweizer Online|in die ganze Schweiz|Liechtenstein|"
                  r"30 Tage|30-Tage|Lieferzeit</strong>\s*Schweiz|Versand in der Schweiz")


def umschreiben(text):
    neu = text or ""
    for muster, ersatz in ERSETZUNGEN:
        neu = re.sub(muster, ersatz, neu)
    return neu


def rest(text):
    return sorted(set(m.group(0) for m in REST.finditer(text or "")))


def sha(s):
    return hashlib.sha256((s or "").encode()).hexdigest()


# ---------- Netz ----------
def _gql():
    sys.path.insert(0, HIER)
    from seo_autopilot import gql
    return gql


Q_PRODUKTE = """query($a:String){products(first:100, after:$a, query:"tag:markt-de-test"){
  nodes{id handle} pageInfo{hasNextPage endCursor}}}"""
# product(id:) liegt nicht unter translatableResource → getrennt abfragen
Q_RES = """query($id:ID!,$m:ID!){
  translatableResource(resourceId:$id){
    translatableContent{key value digest locale}
    translations(locale:"de", marketId:$m){key value outdated market{id}}}
  product(id:$id){descriptionHtml title seo{title description}}}"""
M_REG = """mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id, translations:$t){
  userErrors{field message code} translations{key locale market{id}}}}"""
M_DEL = """mutation($id:ID!,$k:[String!]!,$l:[String!]!,$m:[ID!]){translationsRemove(resourceId:$id,
  translationKeys:$k, locales:$l, marketIds:$m){userErrors{field message code} translations{key}}}"""


def produkte():
    gql, out, a = _gql(), [], None
    while True:
        r = gql(Q_PRODUKTE, {"a": a})["products"]
        out += r["nodes"]
        if not r["pageInfo"]["hasNextPage"]:
            return out
        a = r["pageInfo"]["endCursor"]


def lesen(pid):
    return _gql()(Q_RES, {"id": pid, "m": MARKT})


def ch_fingerabdruck(r):
    """Hash über den CH-Text (Quelle = Original, nicht die Adaption)."""
    tc = {c["key"]: c["value"] or "" for c in r["translatableResource"]["translatableContent"]}
    p = r["product"]
    teile = [tc.get(k, "") for k in FELDER] + [p["descriptionHtml"] or "", p["title"] or "",
                                                (p["seo"] or {}).get("title") or "", (p["seo"] or {}).get("description") or ""]
    return sha("\x1f".join(teile))


def plan_fuer(r):
    """[(key, digest, alt, neu, reste)] nur für Felder, die sich ändern."""
    out = []
    for c in r["translatableResource"]["translatableContent"]:
        if c["key"] not in FELDER or not c["value"]:
            continue
        neu = umschreiben(c["value"])
        if neu != c["value"] or rest(neu):
            out.append((c["key"], c["digest"], c["value"], neu, rest(neu)))
    return out


def diff_zeigen(handle, key, alt, neu, zeilen=40):
    a = re.sub(r"(</(?:p|li|h4|ul|div)>)", r"\1\n", alt).splitlines()
    b = re.sub(r"(</(?:p|li|h4|ul|div)>)", r"\1\n", neu).splitlines()
    d = [z for z in difflib.unified_diff(a, b, lineterm="", n=0) if not z.startswith(("---", "+++"))]
    print(f"--- {handle} · {key} ---")
    for z in d[:zeilen]:
        print(z[:400])


def lauf(scharf):
    ps = produkte()
    print(f"Produkte mit Tag {TAG}: {len(ps)} · Markt {MARKT} · locale {LOCALE} · {'SCHARF' if scharf else 'TROCKEN'}")
    os.makedirs(PROTOKOLL, exist_ok=True)
    gezeigt, felder_plan, felder_rest, geschrieben, fehler, ch_bruch = 0, 0, 0, 0, [], []
    log = []
    for p in ps:
        r = lesen(p["id"])
        vorher = ch_fingerabdruck(r)
        plan = plan_fuer(r)
        ok = [x for x in plan if not x[4]]
        for key, _, alt, neu, reste in plan:
            if reste:
                felder_rest += 1
                print(f"REST {p['handle']} · {key}: {reste} → nicht geschrieben")
        felder_plan += len(ok)
        if gezeigt < 3 and ok:
            for key, _, alt, neu, _ in ok:
                diff_zeigen(p["handle"], key, alt, neu)
            gezeigt += 1
        eintrag = {"id": p["id"], "handle": p["handle"], "ch_sha_vorher": vorher,
                   "felder": {k: {"alt_sha": sha(a), "neu": n} for k, _, a, n, _ in ok}}
        if scharf and ok:
            t = [{"locale": LOCALE, "key": k, "value": n, "translatableContentDigest": dg, "marketId": MARKT}
                 for k, dg, _, n, _ in ok]
            res = _gql()(M_REG, {"id": p["id"], "t": t})["translationsRegister"]
            if res["userErrors"]:
                fehler.append((p["handle"], res["userErrors"]))
                print(f"FEHLER {p['handle']}: {res['userErrors']}")
                if any(e.get("code") in ("MARKET_CUSTOM_CONTENT_NOT_ALLOWED", "INVALID_LOCALE_FOR_SHOP") for e in res["userErrors"]):
                    print("Abbruch: Shopify erlaubt die Adaption hier nicht.")
                    break
                continue
            time.sleep(0.3)
            r2 = lesen(p["id"])
            nachher = ch_fingerabdruck(r2)
            ist = {t2["key"]: t2 for t2 in r2["translatableResource"]["translations"]}
            for k, _, _, n, _ in ok:
                if k not in ist or ist[k]["value"] != n or (ist[k]["market"] or {}).get("id") != MARKT:
                    fehler.append((p["handle"], f"zurücklesen {k} weicht ab"))
                else:
                    geschrieben += 1
            if nachher != vorher:
                ch_bruch.append(p["handle"])
            eintrag["ch_sha_nachher"] = nachher
        log.append(eintrag)
    print(f"\nFelder geplant: {felder_plan} · mit CH-Rest (nicht geschrieben): {felder_rest}")
    if scharf:
        with open(os.path.join(PROTOKOLL, "geschrieben.json"), "w") as f:
            json.dump(log, f, ensure_ascii=False, indent=1)
        print(f"geschrieben+zurückgelesen: {geschrieben} · Fehler: {len(fehler)} · CH-Hash geändert: {len(ch_bruch)} {ch_bruch}")
        return 0 if not fehler and not ch_bruch and geschrieben == felder_plan else 2
    with open(os.path.join(PROTOKOLL, "trockenlauf.json"), "w") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
    return 0 if felder_rest == 0 else 2


def pruefen():
    ps = produkte()
    mit, outdated, reste, ohne_noetig = 0, [], [], []
    for p in ps:
        r = lesen(p["id"])
        ist = {t["key"]: t for t in r["translatableResource"]["translations"]}
        plan = plan_fuer(r)
        for key, _, _, neu, _ in plan:
            if key not in ist:
                ohne_noetig.append(f"{p['handle']}·{key}")
        for k, t in ist.items():
            mit += 1
            if t["outdated"]:
                outdated.append(f"{p['handle']}·{k}")
            if rest(t["value"]):
                reste.append(f"{p['handle']}·{k}:{rest(t['value'])}")
    print(f"PRUEFEN {len(ps)} Produkte · DE-Adaptionen {mit} · outdated {len(outdated)} · CH-Rest {len(reste)} · fehlend {len(ohne_noetig)}")
    for x in (outdated + reste + ohne_noetig)[:30]:
        print("  ", x)
    return 0 if not outdated and not reste and not ohne_noetig else 2


def zurueck(scharf):
    ps = produkte()
    n = 0
    for p in ps:
        r = lesen(p["id"])
        keys = [t["key"] for t in r["translatableResource"]["translations"]
                if (t["market"] or {}).get("id") == MARKT]
        if not keys:
            continue
        n += len(keys)
        if scharf:
            res = _gql()(M_DEL, {"id": p["id"], "k": keys, "l": [LOCALE], "m": [MARKT]})["translationsRemove"]
            if res["userErrors"]:
                print(f"FEHLER {p['handle']}: {res['userErrors']}")
        else:
            print(f"TROCKEN würde entfernen {p['handle']}: {keys}")
    print(f"{'entfernt' if scharf else 'zu entfernen'}: {n} Adaptionen (nur Markt {MARKT})")
    return 0


def selbsttest():
    f = []

    def t(name, bed):
        if not bed:
            f.append(name)
    kasten = ('📦 <strong>Lieferzeit</strong> Schweiz: <strong>10–20 Werktage</strong> <span>· Direktversand ab '
              'Lieferantenlager · Versand nur in die Schweiz und nach Liechtenstein</span>')
    n = umschreiben(kasten)
    t("kasten", "Deutschland:" in n and DE_SHOP in n and not rest(n))
    leiste = "✅ Geprüfte Angaben · 🚚 Lieferung 10–20 Werktage · 🔄 30 Tage Rückgabe · 🇨🇭 Schweizer Shop · 💳 TWINT, Karte &amp; Klarna"
    n = umschreiben(leiste)
    t("leiste", n == "✅ Geprüfte Angaben · 🚚 Lieferung 10–20 Werktage · 🔄 14 Tage Widerrufsrecht · "
      + DE_SHOP + " · 💳 Karte &amp; Klarna")
    t("versand7", umschreiben("<li>Versand CHF 7, ab CHF 50 gratis.</li>") == f"<li>{DE_VERSAND}.</li>")
    t("versand490", umschreiben("Versand CHF 4.90, ab CHF 50 gratis.") == f"{DE_VERSAND}.")
    t("versandCH", umschreiben("Versand in der Schweiz ab CHF 50 gratis.") == f"{DE_VERSAND}.")
    t("flagge-versand", umschreiben("🇨🇭 Gratis-Versand in der Schweiz ab CHF 50 · WELCOME10 –10%") == f"{DE_VERSAND} · WELCOME10 –10%")
    t("meta1", umschreiben("Uhr bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe.")
      == f"Uhr bei LuxeStyle – {DE_SHOP}. {DE_VERSAND}, 14 Tage Widerrufsrecht.")
    t("meta2", umschreiben("Kleid, S–XL. CHF 49.90 · Gratis Versand · 30 Tage Rückgabe.") == f"Kleid, S–XL. {DE_VERSAND} · 14 Tage Widerrufsrecht.")
    t("meta3", umschreiben("8 Muster. CHF 39.90 · 30 Tage Rückgabe · TWINT & Klarna.") == "8 Muster. 14 Tage Widerrufsrecht.")
    t("meta4", umschreiben("luftig. Schweizer Shop, Lieferung CH & LI. -10%") == f"luftig. {DE_SHOP}. -10%")
    t("meta5", umschreiben("Ring – bei LuxeStyle Schweiz. X") == f"Ring – bei LuxeStyle – {DE_SHOP}. X")
    t("produktdetail", umschreiben("<strong>Versand:</strong> 🇨🇭 Schweiz · Lieferung 10–20 Werktage")
      == f"<strong>Versand:</strong> {DE_SHOP} · Lieferung 10–20 Werktage")
    t("rueckgabe-recht", umschreiben("im Zweifel hilft dir das 30-Tage-Rückgaberecht") == "im Zweifel hilft dir das 14-tägige Widerrufsrecht")
    t("twint-oder", umschreiben("Bezahlen bequem mit TWINT oder Klarna") == "Bezahlen bequem mit Karte oder Klarna")
    # Kanarien: unbeteiligter Text bleibt Byte für Byte
    neutral = '<p>Grösse M, <a href="https://luxestyle.ch/collections/kleider">Kleider</a> · Edelstahl 316L</p>'
    t("neutral", umschreiben(neutral) == neutral)
    t("rest-erkannt", rest("Preis CHF 12") == ["CHF"])
    t("rest-leer", rest(umschreiben(leiste)) == [])
    # unbekannter CH-Satz bleibt stehen → wird als Rest gemeldet (fail-closed)
    t("unbekannt-failclosed", rest(umschreiben("Lieferung nur innerhalb der Schweiz, Porto CHF 9")) != [])
    # Hash: gleicher Inhalt gleicher Hash
    t("hash", sha("a") == sha("a") and sha("a") != sha("b"))
    gesamt = 19
    print(f"SELBSTTEST {gesamt - len(f)}/{gesamt}" + (f" rot: {f}" if f else ""))
    return 0 if not f else 1


def main():
    a = sys.argv[1:]
    scharf = os.environ.get("SCHARF") == "1"
    if "--selbsttest" in a:
        return selbsttest()
    if "--pruefen" in a:
        return pruefen()
    if "--zurueck" in a:
        return zurueck(scharf)
    return lauf(scharf)


if __name__ == "__main__":
    sys.exit(main())
