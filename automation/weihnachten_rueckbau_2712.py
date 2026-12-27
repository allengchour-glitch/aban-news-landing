#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""weihnachten_rueckbau_2712.py — überholte Weihnachtssätze durch zeitlosen Text ersetzen (27.12.2026).

ANLASS: vier Einmal-Termine vom 25.12. liefen, während die Sitzung stand. Am 27.12. sagten Seiten noch «kommt jetzt erst nach
Weihnachten an», «vor dem 24. Dezember», «unter dem Baum». `vor_weihnachten_chlager_1612.py --zurueck` ist KEIN Ersatz: es
stellt den Titel «… das vor Weihnachten ankommt» und «bis etwa 17. Dezember» wieder her (Sicherung vom 16.12.) = noch falscher.

Regel: nur WÖRTLICHE Sätze ersetzen (jeder Satz genau 1×, sonst Abbruch für dieses Objekt), vorher sichern, danach zurücklesen.
  python3 automation/weihnachten_rueckbau_2712.py               # Trockenlauf
  SCHARF=1 python3 automation/weihnachten_rueckbau_2712.py      # schreiben
  SCHARF=1 python3 automation/weihnachten_rueckbau_2712.py --zurueck
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql

SICH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dropship", "_weihnachten_rueckbau_2712_vorher.json")
GK = '<a href="/products/luxestyle-gutschein">'
KOLL = {
    "687523266945": {"titel": None, "de": [
        ('Die genaue Lieferzeit steht auf jeder Produktseite. Der Direktversand kommt jetzt erst nach Weihnachten an. Sofort da ist die ' + GK + 'Geschenkkarte per E-Mail</a>.',
         'Rechne im Direktversand mit 10–20 Werktagen; die genaue Lieferzeit steht auf jeder Produktseite. Am schnellsten ist die ' + GK + 'Geschenkkarte per E-Mail</a>.')], "fr": []},
    "761723027847": {"titel": None, "de": [
        (' Ob es vor dem 24. Dezember ankommt, zeigt dir die Kasse, bevor du bezahlst. Das genaue Lieferdatum siehst du bei jedem Artikel und an der Kasse.',
         ' Das genaue Lieferdatum siehst du bei jedem Artikel und an der Kasse, bevor du bezahlst.'),
        ('<a href="/collections/weihnachten-2026">Weihnachten</a>', '<a href="/collections/geschenke-fuer-kinder">Geschenke für Kinder</a>')], "fr": []},
    "762153795975": {"titel": ("🎄 Schnell da: Geschenke ab Schweizer Lager 🇨🇭", "Schnell da: Geschenke ab Schweizer Lager 🇨🇭"), "de": [
        ('<strong>Diese Artikel liegen in unserem Lager in der Schweiz.</strong>', '<strong>Diese Artikel kommen ab Lager in der Schweiz.</strong>'),
        ('Ob ein Geschenk vor dem 24. Dezember ankommt, siehst du in der Kasse – ein früheres Datum, als sie anzeigt, versprechen wir nicht. Sicher rechtzeitig ist die ' + GK + 'Geschenkkarte per E-Mail</a>.',
         'Soll ein Geschenk an einem bestimmten Tag da sein, schau auf das Lieferdatum in der Kasse – ein früheres versprechen wir nicht. Am schnellsten ist die ' + GK + 'Geschenkkarte per E-Mail</a>.'),
        ('<a href="/collections/weihnachten-2026">Weihnachten</a>', '<a href="/collections/premium-geschenke">Alle Geschenkideen</a>')], "fr": []},
    "687937323393": {"titel": None, "de": [
        ('<h3>Kommt ein Geschenk vor Weihnachten an?</h3><p>Eine Lieferung vor Weihnachten ist im Direktversand nicht garantiert; das voraussichtliche',
         '<h3>Kommt ein Geschenk zu einem bestimmten Tag an?</h3><p>Ein festes Lieferdatum ist im Direktversand nicht garantiert; das voraussichtliche')],
        "fr": [('<h3>Un cadeau arrivera-t-il avant Noël ?</h3><p>Une livraison avant Noël n’est pas garantie en expédition directe ; la fenêtre',
                '<h3>Un cadeau arrivera-t-il à une date précise ?</h3><p>Une date de livraison fixe n’est pas garantie en expédition directe ; la fenêtre')]},
    # Silvester: «rechtzeitig für den 31. Dezember, wenn du bis etwa 24. Dezember bestellst» war ab dem 25.12. falsch; «2–3 Werktage» deckt
    # keine der drei bisherigen Fortura-Bestellungen (#1027 storniert, #1031 ~7 Tage, #1059 nach 19 Tagen offen). Versand ab CH-Lager = gratis.
    "687539487105": {"titel": None, "de": [
        ('🇨🇭 <strong>Alles hier kommt aus unserem Lager in der Schweiz</strong> und ist in der Regel in 2–3 Werktagen bei dir – rechtzeitig für den 31. Dezember, wenn du bis etwa 24. Dezember bestellst.',
         '🇨🇭 <strong>Alles hier kommt ab Lager in der Schweiz.</strong> Das voraussichtliche Lieferdatum zeigt dir die Kasse, bevor du bezahlst – ein früheres versprechen wir nicht.'),
        ('Versand CHF 4.90, in der Schweiz gratis ab CHF 50 ·', 'Warenkorb nur mit Artikeln ab Schweizer Lager: Versand gratis ·')], "fr": []},
    "754049941895": {"titel": None, "de": [
        ('Im Direktversand rechnest du mit 10–20 Werktagen, eine Lieferung vor Weihnachten ist damit nicht garantiert, das voraussichtliche', 'Im Direktversand rechnest du mit 10–20 Werktagen, das voraussichtliche')],
        "fr": [('comptez 10 à 20 jours ouvrables, une livraison avant Noël n’est donc pas garantie, la date', 'comptez 10 à 20 jours ouvrables, la date')]},
    "755407913351": {"titel": None, "de": [
        ('mit 10–20 Werktagen, eine Lieferung vor Weihnachten ist damit nicht garantiert, das voraussichtliche', 'mit 10–20 Werktagen, das voraussichtliche')],
        "fr": [('comptez 10 à 20 jours ouvrables, une livraison avant Noël n’est donc pas garantie, la date', 'comptez 10 à 20 jours ouvrables, la date')]},
    "755407978887": {"titel": None, "de": [
        ('im Direktversand in 10–20 Werktagen, eine Lieferung vor Weihnachten ist damit nicht garantiert.', 'im Direktversand in 10–20 Werktagen.')],
        "fr": [('en 10 à 20 jours ouvrables, une livraison avant Noël n’est donc pas garantie.', 'en 10 à 20 jours ouvrables.')]},
}
SEITE = {"698005782913": {"de": [
    ('<h2>Kurz vor Weihnachten noch ein Geschenk?</h2>', '<h2>Kurzfristig ein Geschenk gesucht?</h2>'),
    ('<strong>Sofort da:</strong>', '<strong>Am schnellsten:</strong>'),
    ('Alles andere kommt im Direktversand in 10–20 Werktagen und damit erst nach Weihnachten. Schön für später, zum Beispiel mit einer Karte unter dem Baum.',
     'Alles andere kommt im Direktversand in 10–20 Werktagen. Bestell früh genug, wenn das Geschenk an einem bestimmten Tag da sein soll.')], "fr": []},
    "697998901633": {"de": [('aber nicht für jeden Artikel und nicht garantiert vor dem 24. Dezember.', 'aber nicht für jeden Artikel und ohne festes Datum.')],
                     "fr": [('Cette sélection ne garantit pas une livraison avant le 24 décembre pour chaque article.', 'Cette sélection ne garantit pas de date de livraison fixe.')]},
    "767570477447": {"de": [('<h3>Kommt die Geschenkkarte noch vor Weihnachten an?</h3>', '<h3>Kommt die Geschenkkarte rechtzeitig an?</h3>'),
                            ('braucht im Direktversand 10 bis 20 Werktage und kommt für Weihnachten nicht mehr sicher an.', 'braucht im Direktversand 10 bis 20 Werktage.')], "fr": []}}


def ersetzen(text, paare):
    """Rein: (neuer Text, Probleme). Jeder alte Satz muss genau einmal da sein; ist der neue schon da, gilt der Punkt als erledigt."""
    prob = []
    for alt, neu in paare:
        n = text.count(alt)
        if n == 1:
            text = text.replace(alt, neu)
        elif n == 0 and neu in text:
            continue
        else:
            prob.append(f"{n}x: {alt[:70]}")
    return text, prob


def lesen():
    d = {"koll": {}, "seite": {}}
    for i in KOLL:
        c = gql('query($i:ID!){collection(id:$i){id handle title descriptionHtml translations(locale:"fr"){key value} } '
                'translatableResource(resourceId:$i){translatableContent{key digest}}}', {"i": f"gid://shopify/Collection/{i}"})
        k = c["collection"]
        d["koll"][i] = {"id": k["id"], "handle": k["handle"], "title": k["title"], "de": k["descriptionHtml"],
                        "fr": next((t["value"] for t in k["translations"] if t["key"] == "body_html"), None)}
    for i in SEITE:
        p = gql('query($i:ID!){page(id:$i){id handle title body translations(locale:"fr"){key value}}}', {"i": f"gid://shopify/Page/{i}"})["page"]
        d["seite"][i] = {"id": p["id"], "handle": p["handle"], "title": p["title"], "de": p["body"],
                         "fr": next((t["value"] for t in p["translations"] if t["key"] == "body_html"), None)}
    return d


def koll_schreiben(cid, **felder):
    r = gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{field message}}}', {"i": {"id": cid, **felder}})
    if r["collectionUpdate"]["userErrors"]:
        raise SystemExit(r["collectionUpdate"]["userErrors"])


def fr_schreiben(cid, html):
    tc = gql('query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest}}}', {"i": cid})["translatableResource"]["translatableContent"]
    dg = next(t["digest"] for t in tc if t["key"] == "body_html")
    r = gql('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}',
            {"i": cid, "t": [{"key": "body_html", "locale": "fr", "value": html, "translatableContentDigest": dg}]})
    if r["translationsRegister"]["userErrors"]:
        raise SystemExit(r["translationsRegister"]["userErrors"])


def seite_schreiben(pid, body):
    r = gql('mutation($i:ID!,$p:PageUpdateInput!){pageUpdate(id:$i,page:$p){userErrors{field message}}}', {"i": pid, "p": {"body": body}})
    if r["pageUpdate"]["userErrors"]:
        raise SystemExit(r["pageUpdate"]["userErrors"])


def main():
    scharf, zur = os.environ.get("SCHARF") == "1", "--zurueck" in sys.argv
    ist = lesen()
    if zur:
        s = json.load(open(SICH, encoding="utf-8"))
        for i, k in s["koll"].items():
            print("zurück", k["handle"])
            if scharf:
                koll_schreiben(k["id"], title=k["title"], descriptionHtml=k["de"])
                if k["fr"]:
                    fr_schreiben(k["id"], k["fr"])
        for i, p in s["seite"].items():
            print("zurück", p["handle"])
            if scharf:
                seite_schreiben(p["id"], p["de"])
                if p.get("fr"):
                    fr_schreiben(p["id"], p["fr"])
        return 0
    if not os.path.exists(SICH):
        json.dump({"stand": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), **ist}, open(SICH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    schlecht = 0
    for i, regel in KOLL.items():
        k = ist["koll"][i]
        de, p1 = ersetzen(k["de"], regel["de"])
        fr, p2 = ersetzen(k["fr"], regel["fr"]) if (k["fr"] and regel["fr"]) else (k["fr"], [])
        titel = regel["titel"][1] if regel["titel"] and k["title"] == regel["titel"][0] else k["title"]
        if p1 or p2:
            schlecht += 1
            print(f"⚠️ {k['handle']}: übersprungen {p1 + p2}")
            continue
        aend = (de != k["de"], titel != k["title"], fr != k["fr"])
        print(f"{k['handle']}: DE {'neu' if aend[0] else '='} · Titel {'neu' if aend[1] else '='} · FR {'neu' if aend[2] else '='}")
        if scharf:
            if aend[0] or aend[1]:
                koll_schreiben(k["id"], title=titel, descriptionHtml=de)
            if k["fr"] and (aend[0] or aend[2]):
                fr_schreiben(k["id"], fr)      # auch ohne FR-Änderung: neuer Digest, sonst gilt die Übersetzung als veraltet
    for i, regel in SEITE.items():
        k = ist["seite"][i]
        de, p1 = ersetzen(k["de"], regel["de"])
        fr, p2 = ersetzen(k["fr"], regel["fr"]) if (k["fr"] and regel["fr"]) else (k["fr"], [])
        if p1 or p2:
            schlecht += 1
            print(f"⚠️ {k['handle']}: übersprungen {p1 + p2}")
            continue
        print(f"{k['handle']}: DE {'neu' if de != k['de'] else '='} · FR {'neu' if fr != k['fr'] else '='}")
        if scharf and de != k["de"]:
            seite_schreiben(k["id"], de)
        if scharf and k["fr"] and (de != k["de"] or fr != k["fr"]):
            fr_schreiben(k["id"], fr)
    if scharf:
        time.sleep(2)
        neu = lesen()
        offen = [k["handle"] for i, k in neu["koll"].items() if any(a in k["de"] for a, _ in KOLL[i]["de"])
                 or (KOLL[i]["titel"] and k["title"] == KOLL[i]["titel"][0]) or any(a in (k["fr"] or "") for a, _ in KOLL[i]["fr"])]
        offen += [k["handle"] for i, k in neu["seite"].items() if any(a in k["de"] for a, _ in SEITE[i]["de"])]
        print("ZURÜCKGELESEN:", "alles ersetzt" if not offen else f"⚠️ noch alt: {offen}")
    else:
        print("TROCKEN — SCHARF=1 schreibt")
    return 1 if schlecht else 0


if __name__ == "__main__":
    sys.exit(main())
