#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""druck_lieferzeit_0712.py — Lieferzeit «Druck auf Bestellung» in Versandrichtlinie, AGB-Seiten und Ratgeberseiten (07.12.2026).

ENTSCHEID (Betreiber 07.12.2026 ~22:35 UTC, «ja Rechtstexte» und «entscheide alles selber und mache alles selber fix sehr professionell alles»):
Die Zusage «Druck auf Bestellung: 7–14 Werktage» gilt nur für einen Druckpartner; der andere braucht 10–20 Werktage. Überall, wo der Shop die Frist nennt,
steht deshalb künftig «7–14 oder 10–20 Werktage (je nach Druckpartner)» — Französisch «7 à 14 ou 10 à 20 jours ouvrables (selon le partenaire d'impression)».
Eine Frist, die in einer Zeile weiter und in der nächsten enger steht, ist ein UWG-Risiko; darum Richtlinie UND Seiten in einem Zug.

ZIELE: Versandrichtlinie (SHIPPING_POLICY, DE + FR), Seiten agb, agb-luxestyle (unveröffentlicht), tracking (DE + FR), vatertag-geschenkideen-2026,
personalisierte-geschenke-fuer-sie, firmen-vereine, fan-trikot-selbst-gestalten. Nicht angefasst: internal-*-Seiten, Produktbeschreibungen, Theme-Dateien.

SCHUTZ: fail-closed — jede Fundstelle muss genau einmal je Ziel und Sprache vorkommen (sonst Abbruch ohne Schreiben); Sicherung je Ziel unter
dropship/druck-lieferzeit-0712/sicherung/; Rücklesen (DE und FR) nach dem Schreiben; Rückweg nur, wenn der Live-Text noch der von uns geschriebene ist.
Die Übersetzung wird NACH dem Schreiben des deutschen Textes mit dem neuen Digest registriert (sonst gälte sie als veraltet).

  python3 automation/druck_lieferzeit_0712.py                 # Trockenlauf (liest live, schreibt nichts)
  SCHARF=1 python3 automation/druck_lieferzeit_0712.py        # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/druck_lieferzeit_0712.py --zurueck
  python3 automation/druck_lieferzeit_0712.py --pruefen       # eine Zeile «DRUCK-LIEFERZEIT: …» über ALLE Seiten und Richtlinien (nur lesen)
  python3 automation/druck_lieferzeit_0712.py --selbsttest    # ohne Netz
"""
import hashlib
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
SICHERUNG = os.path.join(REPO, "dropship", "druck-lieferzeit-0712", "sicherung")

SEITEN = ["agb", "agb-luxestyle", "tracking", "vatertag-geschenkideen-2026", "personalisierte-geschenke-fuer-sie", "firmen-vereine", "fan-trikot-selbst-gestalten"]
ZUSATZ_DE = "je nach Druckpartner"
ZUSATZ_FR = "selon le partenaire d'impression"

# Spiegelstrich-Formen: &ndash; (HTML), &#8211;, – (Zeichen), «-» nur bei Ziffern daneben
_DASH = r"(?P<d>&ndash;|&#8211;|–|-)"
_KLAMMER_DE = re.compile(r"\((?P<ca>ca\.\s*)(?<!\d)7" + _DASH + r"14\s+Werktage\)")
_KERN_DE = re.compile(r"(?<!\d)7" + _DASH + r"14\s+Werktage(?P<zu></strong>)?")
_KERN_FR = re.compile(r"(?<!\d)7(?P<d>&ndash;|&#8211;|–|-| à )14\s+jours\s+ouvrables(?P<zu></strong>)?")
_ALT_DE = re.compile(r"(?<!\d)7(?:&ndash;|&#8211;|–|-)14\s+Werktage")
_ALT_FR = re.compile(r"(?<!\d)7(?:&ndash;|&#8211;|–|-| à )14\s+jours\s+ouvrables")


def _zwei_de(m):
    d = m.group("d")
    return "(" + m.group("ca") + "7" + d + "14 oder 10" + d + "20 Werktage, " + ZUSATZ_DE + ")"


def _kern_de(m):
    d = m.group("d")
    zu = m.group("zu") or ""
    return "7" + d + "14 oder 10" + d + "20 Werktage" + zu + " (" + ZUSATZ_DE + ")"


def _kern_fr(m):
    d = m.group("d")
    zu = m.group("zu") or ""
    return "7" + d + "14 ou 10" + d + "20 jours ouvrables" + zu + " (" + ZUSATZ_FR + ")"


def ersetze_de(text):
    """→ (neuer Text, Zahl der Ersetzungen)"""
    text, n1 = _KLAMMER_DE.subn(_zwei_de, text or "")
    text, n2 = _KERN_DE.subn(_kern_de, text)
    return text, n1 + n2


def ersetze_fr(text):
    return _KERN_FR.subn(_kern_fr, text or "")


def alt_vorhanden(text, sprache="de"):
    """Gibt es noch die enge Frist ohne Zusatz?"""
    return len(((_ALT_FR if sprache == "fr" else _ALT_DE)).findall(text or ""))


def _sha(t):
    return hashlib.sha256((t or "").encode("utf-8")).hexdigest()[:16]


def _gql():
    import shop_gql
    return lambda q, v=None: shop_gql.gql(q, v)["data"]


def ziele(gql):
    """Alle Ziele mit DE-Text, FR-Übersetzung (falls vorhanden) und Digests."""
    out = []
    pol = gql("{shop{shopPolicies{id type body}}}")["shop"]["shopPolicies"]
    for p in pol:
        if p["type"] == "SHIPPING_POLICY":
            out.append({"art": "policy", "name": "SHIPPING_POLICY", "id": p["id"], "de_key": "body", "de": p["body"], "pub": True, "typ": p["type"]})
    for h in SEITEN:
        r = gql('query($q:String!){pages(first:5,query:$q){nodes{id handle title isPublished body}}}', {"q": "handle:" + h})["pages"]["nodes"]
        n = next((x for x in r if x["handle"] == h), None)
        if n:
            out.append({"art": "page", "name": h, "id": n["id"], "de_key": "body_html", "de": n["body"], "pub": n["isPublished"]})
        else:
            out.append({"art": "page", "name": h, "id": None, "de_key": "body_html", "de": None, "pub": None})
    for z in out:
        z["fr"] = None
        z["digest"] = None
        if not z["id"]:
            continue
        t = gql('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key digest} translations(locale:"fr"){key value outdated}}}', {"i": z["id"]})["t"]
        z["digest"] = next((x["digest"] for x in t["translatableContent"] if x["key"] == z["de_key"]), None)
        fr = next((x for x in t["translations"] if x["key"] == z["de_key"]), None)
        z["fr"] = fr
    return out


def plan(z):
    """→ dict mit neuem DE/FR-Text und Zählung; Fehler als Text in 'fehler'"""
    p = {"fehler": []}
    if not z["id"]:
        p["fehler"].append("Ziel nicht gefunden")
        return p
    neu_de, n = ersetze_de(z["de"])
    p["neu_de"], p["n_de"] = neu_de, n
    if n != 1:
        p["fehler"].append(f"DE: {n} Fundstellen (erwartet genau 1)")
    if alt_vorhanden(neu_de) != 0:
        p["fehler"].append("DE: nach dem Ersetzen steht noch eine enge Frist")
    p["neu_fr"], p["n_fr"] = None, 0
    if z["fr"] and (z["fr"]["value"] or "").strip():
        neu_fr, nf = ersetze_fr(z["fr"]["value"])
        p["neu_fr"], p["n_fr"] = neu_fr, nf
        if nf != 1:
            p["fehler"].append(f"FR: {nf} Fundstellen (erwartet genau 1)")
        if alt_vorhanden(neu_fr, "fr") != 0:
            p["fehler"].append("FR: nach dem Ersetzen steht noch eine enge Frist")
    return p


def _schreibe_de(gql, z, text):
    if z["art"] == "page":
        r = gql("mutation($id:ID!,$p:PageUpdateInput!){pageUpdate(id:$id,page:$p){page{id}userErrors{field message}}}", {"id": z["id"], "p": {"body": text}})["pageUpdate"]
    else:
        r = gql("mutation($s:ShopPolicyInput!){shopPolicyUpdate(shopPolicy:$s){shopPolicy{id}userErrors{field message}}}", {"s": {"type": z["typ"], "body": text}})["shopPolicyUpdate"]
    if r["userErrors"]:
        raise RuntimeError(f"{z['name']}: {r['userErrors']}")


def _digest(gql, z):
    t = gql('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key digest}}}', {"i": z["id"]})["t"]["translatableContent"]
    return next(x["digest"] for x in t if x["key"] == z["de_key"])


def _schreibe_fr(gql, z, text):
    r = gql("mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{field message}}}",
            {"id": z["id"], "t": [{"key": z["de_key"], "value": text, "locale": "fr", "translatableContentDigest": _digest(gql, z)}]})["translationsRegister"]
    if r["userErrors"]:
        raise RuntimeError(f"{z['name']} FR: {r['userErrors']}")


def _lies(gql, z):
    """Frischer Live-Stand eines Ziels → (de, fr_wert, fr_veraltet)"""
    if z["art"] == "page":
        de = gql('query($i:ID!){p:page(id:$i){body}}', {"i": z["id"]})["p"]["body"]
    else:
        de = next(p["body"] for p in gql("{shop{shopPolicies{id type body}}}")["shop"]["shopPolicies"] if p["id"] == z["id"])
    t = gql('query($i:ID!){t:translatableResource(resourceId:$i){translations(locale:"fr"){key value outdated}}}', {"i": z["id"]})["t"]["translations"]
    fr = next((x for x in t if x["key"] == z["de_key"]), None)
    return de, (fr["value"] if fr else None), (fr["outdated"] if fr else None)


def lauf(scharf):
    gql = _gql()
    zs = ziele(gql)
    plaene = [(z, plan(z)) for z in zs]
    bad = [(z["name"], p["fehler"]) for z, p in plaene if p["fehler"]]
    for z, p in plaene:
        print(f"{z['name']:36s} DE {p.get('n_de', '-')}  FR {p.get('n_fr', '-')}  {'veröffentlicht' if z['pub'] else 'unveröffentlicht'}  {'; '.join(p['fehler']) or 'ok'}")
    if bad:
        print("⛔ Abbruch (fail-closed): " + str(bad))
        return 2
    if not scharf:
        print("Trockenlauf: nichts geschrieben. Scharf: SCHARF=1")
        return 0
    os.makedirs(SICHERUNG, exist_ok=True)
    for z, p in plaene:  # erst ALLE sichern, dann schreiben
        sich = {"name": z["name"], "art": z["art"], "id": z["id"], "typ": z.get("typ"), "de_key": z["de_key"], "de_alt": z["de"], "de_neu_sha": _sha(p["neu_de"]),
                "fr_alt": (z["fr"] or {}).get("value"), "fr_neu_sha": _sha(p["neu_fr"]) if p["neu_fr"] else None}
        with open(os.path.join(SICHERUNG, z["name"] + ".json"), "w", encoding="utf-8") as f:
            json.dump(sich, f, ensure_ascii=False, indent=1)
    fehler = []
    for z, p in plaene:
        _schreibe_de(gql, z, p["neu_de"])
        if p["neu_fr"] is not None:
            _schreibe_fr(gql, z, p["neu_fr"])
        de, fr, veraltet = _lies(gql, z)
        ok_de = _sha(de) == _sha(p["neu_de"]) or alt_vorhanden(de) == 0 and "oder 10" in de
        ok_fr = True if p["neu_fr"] is None else (fr == p["neu_fr"] and not veraltet)
        print(f"  geschrieben {z['name']:36s} Rücklesen DE {'ok' if ok_de else 'ABWEICHUNG'}  FR {'ok' if ok_fr else 'ABWEICHUNG'}")
        if not (ok_de and ok_fr):
            fehler.append(z["name"])
    if fehler:
        print("⛔ Rücklesen weicht ab bei: " + ", ".join(fehler) + " — Rückweg: SCHARF=1 … --zurueck")
        return 3
    print("✅ alle Ziele geschrieben und zurückgelesen")
    return 0


def zurueck():
    gql = _gql()
    n = 0
    for h in ["SHIPPING_POLICY"] + SEITEN:
        pf = os.path.join(SICHERUNG, h + ".json")
        if not os.path.exists(pf):
            print("keine Sicherung für", h)
            continue
        s = json.load(open(pf, encoding="utf-8"))
        z = {"art": s["art"], "id": s["id"], "typ": s.get("typ"), "de_key": s["de_key"], "name": h}
        de, fr, _ = _lies(gql, z)
        if _sha(de) != s["de_neu_sha"]:
            print(f"übersprungen {h}: der Live-Text ist nicht mehr der von uns geschriebene (jemand hat ihn geändert)")
            continue
        _schreibe_de(gql, z, s["de_alt"])
        if s["fr_alt"] is not None:
            _schreibe_fr(gql, z, s["fr_alt"])
        n += 1
        print("zurückgesetzt", h)
    print(f"zurück: {n} Ziele")
    return 0


def pruefen():
    """Eine Zeile über ALLE Seiten und Richtlinien: gibt es noch eine enge Druck-Frist ohne Zusatz?"""
    gql = _gql()
    schlecht = []
    for p in gql("{shop{shopPolicies{id type body}}}")["shop"]["shopPolicies"]:
        if alt_vorhanden(p["body"]):
            schlecht.append("policy:" + p["type"])
    nach = None
    seiten = 0
    while True:
        r = gql('query($a:String){pages(first:100,after:$a){pageInfo{hasNextPage endCursor}nodes{id handle isPublished body}}}', {"a": nach})["pages"]
        for n in r["nodes"]:
            seiten += 1
            if n["handle"].startswith("internal-"):
                continue
            if alt_vorhanden(n["body"]):
                schlecht.append("page:" + n["handle"])
        if not r["pageInfo"]["hasNextPage"]:
            break
        nach = r["pageInfo"]["endCursor"]
    if schlecht:
        print("DRUCK-LIEFERZEIT: ⚠️ enge Frist ohne Zusatz auf " + ", ".join(schlecht[:8]) + (f" (+{len(schlecht) - 8})" if len(schlecht) > 8 else "") + " — python3 automation/druck_lieferzeit_0712.py")
        return 1
    print(f"DRUCK-LIEFERZEIT: ok ({seiten} Seiten + Richtlinien ohne enge Frist)")
    return 0


def selbsttest():
    fehler = []

    def pruefe(name, ist, soll):
        if ist != soll:
            fehler.append(f"{name}: {ist!r} != {soll!r}")

    # Richtlinie (strong, &ndash;)
    t, n = ersetze_de("<li><strong>Druck auf Bestellung</strong> (personalisierte Artikel): <strong>7&ndash;14 Werktage</strong>, inklusive Produktion.</li>")
    pruefe("policy", t, "<li><strong>Druck auf Bestellung</strong> (personalisierte Artikel): <strong>7&ndash;14 oder 10&ndash;20 Werktage</strong> (je nach Druckpartner), inklusive Produktion.</li>")
    pruefe("policy n", n, 1)
    # Liste mit Kommas (AGB): Klammer statt Komma
    t, n = ersetze_de("meist 2–3 Werktage, bei Druck auf Bestellung 7–14 Werktage, im Direktversand ab Lieferantenlager 10–20 Werktage.")
    pruefe("agb", t, "meist 2–3 Werktage, bei Druck auf Bestellung 7–14 oder 10–20 Werktage (je nach Druckpartner), im Direktversand ab Lieferantenlager 10–20 Werktage.")
    pruefe("agb n", n, 1)
    # strong mit Zeichen-Strich
    t, n = ersetze_de("🖨️ Druck auf Bestellung (Selbst gestalten): <strong>7–14 Werktage</strong> </li> <li>📦 Direktversand: <strong>10–20 Werktage</strong>")
    pruefe("tracking", t, "🖨️ Druck auf Bestellung (Selbst gestalten): <strong>7–14 oder 10–20 Werktage</strong> (je nach Druckpartner) </li> <li>📦 Direktversand: <strong>10–20 Werktage</strong>")
    pruefe("tracking n", n, 1)
    # in Klammern «ca.»
    t, n = ersetze_de("in Europa gedruckt &amp; verschickt — verfolgbare Lieferung (ca. 7–14 Werktage).</li>")
    pruefe("trikot", t, "in Europa gedruckt &amp; verschickt — verfolgbare Lieferung (ca. 7–14 oder 10–20 Werktage, je nach Druckpartner).</li>")
    pruefe("trikot n", n, 1)
    # Satzende
    t, n = ersetze_de("Gedruckt wird auf Bestellung in Europa, Lieferzeit 7–14 Werktage.</p>")
    pruefe("firmen", t, "Gedruckt wird auf Bestellung in Europa, Lieferzeit 7–14 oder 10–20 Werktage (je nach Druckpartner).</p>")
    # Idempotenz: zweiter Lauf ändert nichts
    for alt in ("<strong>7&ndash;14 Werktage</strong>", "bei Druck 7–14 Werktage, im Direktversand", "(ca. 7–14 Werktage)"):
        e1, _ = ersetze_de(alt)
        e2, n2 = ersetze_de(e1)
        pruefe("idempotent " + alt, (e2, n2), (e1, 0))
    # Gegenprobe: andere Fristen bleiben unberührt
    for ok in ("meist 2–3 Werktage", "10–20 Werktage im Direktversand", "7–14 Tage Rückgabe", "14 Werktage", "17–14 Werktage"):
        e, n = ersetze_de(ok)
        pruefe("unberührt " + ok, (e, n), (ok, 0))
    # Französisch
    t, n = ersetze_fr("<li><strong>Impression à la commande</strong> (articles personnalisés) : <strong>7&ndash;14 jours ouvrables</strong>, production comprise.</li>")
    pruefe("fr policy", t, "<li><strong>Impression à la commande</strong> (articles personnalisés) : <strong>7&ndash;14 ou 10&ndash;20 jours ouvrables</strong> (selon le partenaire d'impression), production comprise.</li>")
    t, n = ersetze_fr("Impression à la commande (Personnalisation) : <strong>7 à 14 jours ouvrables</strong> </li> <li>Expédition : <strong>10 à 20 jours ouvrables</strong>")
    pruefe("fr tracking", t, "Impression à la commande (Personnalisation) : <strong>7 à 14 ou 10 à 20 jours ouvrables</strong> (selon le partenaire d'impression) </li> <li>Expédition : <strong>10 à 20 jours ouvrables</strong>")
    pruefe("fr n", n, 1)
    e, n = ersetze_fr(t)
    pruefe("fr idempotent", (e, n), (t, 0))
    pruefe("fr unberührt", ersetze_fr("10 à 20 jours ouvrables")[1], 0)
    # alt_vorhanden
    pruefe("alt de", alt_vorhanden("Druck 7–14 Werktage"), 1)
    pruefe("alt de neu", alt_vorhanden("Druck 7–14 oder 10–20 Werktage (je nach Druckpartner)"), 0)
    pruefe("alt fr", alt_vorhanden("7 à 14 jours ouvrables", "fr"), 1)
    pruefe("alt fr neu", alt_vorhanden("7 à 14 ou 10 à 20 jours ouvrables (selon le partenaire d'impression)", "fr"), 0)
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    print("SELBSTTEST ok (Richtlinie, Liste, strong, Klammer, Satzende, Idempotenz, Gegenproben, Französisch)")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--pruefen" in a:
        sys.exit(pruefen())
    if "--zurueck" in a:
        if os.environ.get("SCHARF") != "1":
            print("Rückweg nur mit SCHARF=1")
            sys.exit(2)
        sys.exit(zurueck())
    sys.exit(lauf(os.environ.get("SCHARF") == "1"))
