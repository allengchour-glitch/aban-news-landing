#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""druck_lieferzeit_0612.py — Lieferzeit der Druck-Ware («Selbst gestalten») ehrlich machen (06.12.2026, Landeseiten-QA E6, Betreiber-Standard «Ja»).

BEFUND (gemessen 06.12. 23:30 UTC, Admin-API + WebFetch):
 • Pauschal «7–14 Werktage» für Druck auf Bestellung steht auf /pages/versand-lieferung (1×), /pages/faq (4× = 2 Sätze, je zweimal), /pages/faq-versand-lieferung (1×), in der Kollektion
   selbst-gestalten (1×) und im Hilfe-Assistenten (2×) — jeweils mit französischem Gegenstück. Die Kasse rechnet aber nur für 47 Produkte im Druck-Profil (Shop-Metafeld luxe.druck_profil_ids)
   mit 6–13 (+1) Werktagen; alle übrigen Druck-Produkte (z. B. Tasse, Hoodie, Hardcase, Notizbuch) laufen im Allgemein-Tarif mit 10–20 Werktagen.
 • Der gelbe Hinweis «Lieferung vor Weihnachten nicht garantiert» (Block lux_anlass_hinweis) schliesst Druck-Ware im Code aus (Text «Direktversand aus Asien»). Das Shirt zeigt am 06.12.
   «Lieferung voraussichtlich 16. Dez. – 28. Dez.» OHNE Hinweis (WebFetch 06.12.): Hausregel «kein Weihnachts-Liefertermin versprochen» verletzt.

WAS ES TUT (Standard: «7–14 oder 10–20 Werktage, je nach Druckpartner; genaues Datum beim Artikel» — keine Zahl kürzer, FR mitgeführt):
 1. Theme (Live-Theme MAIN): in product.json / product.lxszene.json / product.viele-varianten.json eine Druck-Variante des Weihnachtshinweises im Block lux_anlass_hinweis (Marke LX-DRUCK-WEIHNACHT-0612):
    «Lieferung vor Weihnachten (Do, 24. Dez.) nicht garantiert – Druck auf Bestellung.» bzw. «Kommt erst nach Weihnachten (…) an – Druck auf Bestellung.»; Zeitfenster und Anlass kommen aus
    dem Metafeld luxe.anlass_hinweis (Eintrag Anlass «Weihnachten»), das Lieferdatum wird wie in der Lieferbox gerechnet (Druck-Profil 6–13, sonst 9–19 Werktage, Annahmeschluss 12 Uhr,
    25.12./01.01. zählen nicht): Hinweis nur, solange das SPÄTESTE Datum nach dem Anlass liegt; liegt schon das FRÜHESTE danach, heisst es «Kommt erst nach …». Die bestehende deutsche Ausgabe
    für alle anderen Ware bleibt Byte für Byte gleich (Ruby-Liquid-Test), die französische Fassung steckt im Text selbst (die Kette fr_anlass_hinweis_0312 bleibt unverändert).
 2. Hilfe-Assistent (sections/lux-assistent.liquid + Repo-Quelle automation/theme/lux-assistent.liquid): zwei Sätze «7–14 Werktage» → «7–14 Werktage oder 10–20 Werktage, je nach Druckpartner …»
    (Begründung, Stand 08.12.2026: lux_assistent.FAKTEN prüft die DOPPELANGABE «7–14 oder 10–20 Werktage» gegen die Versandrichtlinie und gegen beide Antworten des Assistenten —
    «Lieferzeit»: «7–14 Werktage oder 10–20 Werktage», «Personalisiert»: «7–14 oder 10–20 Werktagen»; bis 07.12. prüfte FAKTEN nur die Einzelwendung «7–14 Werktage».
    Der erste Satz behält «7–14 Werktage» wörtlich, weil sie Teil dieser Doppelangabe ist.)
 3. Seiten + Kollektion (DE und FR): feste Satzpaare, je Paar genau die erwartete Zahl an Fundstellen, sonst Abbruch VOR dem ersten Schreiben.
NICHT angefasst (Rechtstext / eigene Schreiber, siehe Ergebnis): AGB-Seiten und Versandrichtlinie («bei Druck auf Bestellung 7–14 Werktage»), die ~500 Produkt-Beschreibungen mit dem Kopfblock
«📦 Lieferzeit Schweiz: 7–14 Werktage» (JSON-LD-description; Schreiber versand_jenachland.py / versandaussagen_wahrheit.py halten den Satz täglich fest) und das Metafeld custom.lieferzeit.

  python3 automation/druck_lieferzeit_0612.py                 # Trockenlauf (liest live, schreibt nichts)
  SCHARF=1 python3 automation/druck_lieferzeit_0612.py        # sichern, schreiben, zurücklesen (Theme zuerst, dann Seiten/Kollektion, dann FR)
  SCHARF=1 python3 automation/druck_lieferzeit_0612.py --zurueck
  python3 automation/druck_lieferzeit_0612.py --pruefen       # eine Zeile «DRUCK-LIEFERZEIT: …» (nur lesen)
  python3 automation/druck_lieferzeit_0612.py --selbsttest    # ohne Netz (Ruby-Liquid-Test getrennt: ruby automation/druck_weihnacht_liquid_test.rb)
Rückweg ohne Skript: dropship/alle-aufgaben-0612/qa_e6_lieferzeit_druck/vorher_theme/<Datei> per themeFilesUpsert zurück; Seiten/Kollektion aus vorher.json.
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
ORDNER = os.path.join(REPO, "dropship", "alle-aufgaben-0612", "qa_e6_lieferzeit_druck")
VORHER = os.path.join(ORDNER, "vorher.json")
VORHER_THEME = os.path.join(ORDNER, "vorher_theme")
LEDGER = os.path.join(ORDNER, "ledger.json")
SHOP = "au3j0y-hq.myshopify.com"

MARKE = "LX-DRUCK-WEIHNACHT-0612"
BLOCK_MARKE = "LUX-ANLASS-HINWEIS"
VORLAGEN = ["templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json"]
ASSISTENT = "sections/lux-assistent.liquid"
ASSISTENT_QUELLE = os.path.join(REPO, "automation", "theme", "lux-assistent.liquid")

ANKER = "{%- endunless -%}\n{%- endunless -%}\n{%- endif -%}\n{%- endcapture -%}"
VOR_ANKER = "{%- endunless -%}\n{%- endunless -%}\n"
NACH_ANKER = "{%- endif -%}\n{%- endcapture -%}"

BLOCK = r'''{%- comment -%} LX-DRUCK-WEIHNACHT-0612 (06.12.2026, Landeseiten-QA E6, Betreiber-Standard «Druck-Variante des Hinweises ohne Direktversand aus Asien»): Druck-Ware (Tag selbst-gestalten, printful_personalized_product oder prodigi_personalized_product; nie Lager- oder EU-Ware) bekam bisher nie einen Weihnachtshinweis, obwohl die Lieferbox bis in die Woche nach Weihnachten reicht. Zeitfenster und Anlass aus dem Metafeld (Eintrag Anlass Weihnachten, alle Einträge teilen Datum und Beginn). Das Lieferdatum wird wie in der Lieferbox lux_delivery gerechnet (Druck-Profil luxe.druck_profil_ids 6 bis 13, sonst 9 bis 19 Werktage, Mo bis Fr, Annahmeschluss 12 Uhr, 25.12. und 01.01. zählen nicht). Hinweis nur, solange das späteste Datum nach dem Anlass liegt; liegt schon das früheste danach: Kommt erst nach. Keine neue Zusage, kein neues Datum. Französisch steckt hier im Text (die Kette LX-FR-ANLASS-0312 bleibt unverändert). Rückweg: automation/druck_lieferzeit_0612.py --zurueck. {%- endcomment -%}
{%- if lx_pt contains 'selbst-gestalten' or lx_pt contains 'printful_personalized_product' or lx_pt contains 'prodigi_personalized_product' -%}
{%- unless closest.product.gift_card? or lx_pt contains 'fortura' or lx_pt contains 'ch-lager' or lx_pt contains 'blitzversand' or lx_pt contains 'profil-ch-lager' or lx_pt contains 'eu-lager-de-geprueft' -%}
{%- assign lx_heute = 'now' | date: '%Y%m%d' | plus: 0 -%}
{%- for lx_h in lx_ah.hinweise -%}
{%- assign lx_hd = lx_h.datum | plus: 0 -%}{%- assign lx_hab = lx_h.ab | plus: 0 -%}
{%- if lx_h.anlass == 'Weihnachten' and lx_heute >= lx_hab and lx_heute <= lx_hd -%}
{%- assign lx_dk_min = 9 -%}{%- assign lx_dk_max = 19 -%}
{%- assign lx_dk_key = ',' | append: closest.product.id | append: ',' -%}
{%- if shop.metafields.luxe.druck_profil_ids.value contains lx_dk_key -%}{%- assign lx_dk_min = 6 -%}{%- assign lx_dk_max = 13 -%}{%- endif -%}
{%- assign lx_dk_s = 'now' | date: '%s' | plus: 0 -%}
{%- assign lx_dk_h = 'now' | date: '%H' | plus: 0 -%}
{%- assign lx_dk_w = 'now' | date: '%w' | plus: 0 -%}
{%- assign lx_dk_von = 1 | plus: lx_dk_min -%}
{%- if lx_dk_h >= 12 or lx_dk_w == 0 or lx_dk_w == 6 -%}{%- assign lx_dk_von = lx_dk_von | plus: 1 -%}{%- endif -%}
{%- assign lx_dk_bis = lx_dk_von | plus: lx_dk_max | minus: lx_dk_min -%}
{%- assign lx_dk_t = lx_dk_h | times: -3600 | plus: 43200 | plus: lx_dk_s -%}
{%- assign lx_dk_n = 0 -%}{%- assign lx_dk_fr = 0 -%}{%- assign lx_dk_sp = 0 -%}
{%- for lx_dk_i in (1..40) -%}
{%- assign lx_dk_t = lx_dk_t | plus: 86400 -%}
{%- assign lx_dk_wt = lx_dk_t | date: '%w' | plus: 0 -%}{%- assign lx_dk_id = lx_dk_t | date: '%m-%d' -%}
{%- unless lx_dk_wt == 0 or lx_dk_wt == 6 or lx_dk_id == '12-25' or lx_dk_id == '01-01' -%}
{%- assign lx_dk_n = lx_dk_n | plus: 1 -%}
{%- if lx_dk_n == lx_dk_von -%}{%- assign lx_dk_fr = lx_dk_t | date: '%Y%m%d' | plus: 0 -%}{%- endif -%}
{%- if lx_dk_n == lx_dk_bis -%}{%- assign lx_dk_sp = lx_dk_t | date: '%Y%m%d' | plus: 0 -%}{%- break -%}{%- endif -%}
{%- endunless -%}
{%- endfor -%}
{%- if lx_dk_sp > lx_hd -%}
<div class="lux-anlass-hinweis" style="display:flex;align-items:flex-start;gap:.5rem;margin:.2rem 0 .6rem;padding:.6rem .8rem;background:#fff6e5;border:1px solid #f0d49b;border-radius:8px;font-size:.9rem;line-height:1.4;color:#6b4a0f;">
<span style="font-size:1.1rem;" aria-hidden="true">⏰</span>
<span>{%- if lx_dk_fr > lx_hd -%}<strong>Kommt erst nach {{ lx_h.anlass }} ({{ lx_h.datum_text }}){% if request.locale.iso_code != 'fr' %} an{% endif %}</strong> &ndash; {% if request.locale.iso_code == 'fr' %}impression à la commande{% else %}Druck auf Bestellung{% endif %}.{%- else -%}<strong>Lieferung vor {{ lx_h.anlass }} ({{ lx_h.datum_text }}) {% if request.locale.iso_code == 'fr' %}non garantie{% else %}nicht garantiert{% endif %}</strong> &ndash; {% if request.locale.iso_code == 'fr' %}impression à la commande{% else %}Druck auf Bestellung{% endif %}.{%- endif -%}
<br><a href="/products/luxestyle-gutschein" style="color:#6b4a0f;font-weight:600;text-decoration:underline;">Oder die Geschenkkarte &ndash; kommt sofort per E-Mail &rarr;</a>
</span>
</div>
{%- endif -%}
{%- break -%}
{%- endif -%}
{%- endfor -%}
{%- endunless -%}
{%- endif -%}
'''

# ---------------------------------------------------------------- Satzpaare (ALT, NEU, erwartete Anzahl)
ASSISTENT_PAARE = [
    ("LI('<b>Druck auf Bestellung</b> (personalisierte Artikel, Poster, Textilien): 7–14 Werktage')",
     "LI('<b>Druck auf Bestellung</b> (personalisierte Artikel, Poster, Textilien): 7–14 Werktage oder 10–20 Werktage, je nach Druckpartner (das genaue Datum steht beim Artikel)')", 1),
    ("rechnest du mit <b>7–14 Werktagen</b> inklusive Produktion.",
     "rechnest du je nach Druckpartner mit <b>7–14 oder 10–20 Werktagen</b> inklusive Produktion (das genaue Datum steht beim Artikel).", 1),
]

ZIELE = [
    {"art": "page", "handle": "versand-lieferung",
     "de": [("<li>🖨️ <strong>Druck auf Bestellung (Selbst gestalten):</strong> 7–14 Werktage</li>",
             "<li>🖨️ <strong>Druck auf Bestellung (Selbst gestalten):</strong> 7–14 oder 10–20 Werktage, je nach Druckpartner; das genaue Datum steht beim Artikel</li>", 1)],
     "fr": [("<li>🖨️ <strong>Impression à la commande (Personnalisation) :</strong> 7 à 14 jours ouvrables</li>",
             "<li>🖨️ <strong>Impression à la commande (Personnalisation) :</strong> 7 à 14 ou 10 à 20 jours ouvrables, selon le partenaire d'impression ; la date exacte figure sur l'article</li>", 1)]},
    {"art": "page", "handle": "faq",
     "de": [("bei Druck auf Bestellung 7–14 Werktage, im Direktversand ab Lieferantenlager 10–20 Werktage;",
             "bei Druck auf Bestellung je nach Druckpartner 7–14 oder 10–20 Werktage, im Direktversand ab Lieferantenlager 10–20 Werktage;", 2),
            ("Druck-auf-Bestellung-Artikel in 7–14 Werktagen und Ware im Direktversand",
             "Druck-auf-Bestellung-Artikel je nach Druckpartner in 7–14 oder 10–20 Werktagen und Ware im Direktversand", 2)],
     "fr": [("pour l'impression à la commande 7–14 jours ouvrables, en expédition directe",
             "pour l'impression à la commande, selon le partenaire d'impression, 7–14 ou 10–20 jours ouvrables, en expédition directe", 2),
            ("les articles imprimés à la commande en 7–14 jours ouvrables et la marchandise",
             "les articles imprimés à la commande, selon le partenaire d'impression, en 7–14 ou 10–20 jours ouvrables et la marchandise", 2)]},
    {"art": "page", "handle": "faq-versand-lieferung",
     "de": [("brauchen <strong>7–14 Werktage</strong> inklusive Produktion.",
             "brauchen je nach Druckpartner <strong>7–14 oder 10–20 Werktage</strong> inklusive Produktion; das genaue Datum steht beim Artikel.", 1)],
     "fr": [("nécessitent <strong>7–14 jours ouvrables</strong>, production comprise.",
             "nécessitent, selon le partenaire d'impression, <strong>7–14 ou 10–20 jours ouvrables</strong>, production comprise ; la date exacte figure sur l'article.", 1)]},
    {"art": "coll", "handle": "selbst-gestalten",
     "de": [("Rechne mit 7–14 Werktagen inklusive Produktion.",
             "Rechne je nach Druckpartner mit 7–14 oder 10–20 Werktagen inklusive Produktion; das genaue Datum steht beim Artikel.", 1)],
     "fr": [("est de 7 à 14 jours ouvrables.",
             "est de 7 à 14 ou de 10 à 20 jours ouvrables, selon le partenaire d’impression ; la date exacte figure sur l’article.", 1)]},
]


# ---------------------------------------------------------------- reine Teile
def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def json_teil(raw):
    return json.loads(re.sub(r"^\s*(?:/\*.*?\*/\s*)+", "", raw, count=1, flags=re.S))


def esc(s):
    return json.dumps(s, ensure_ascii=False)[1:-1]


def block_einstellung(raw):
    j = json_teil(raw)
    try:
        bl = j["sections"]["main"]["blocks"]["product-details"]["blocks"]["lux_anlass_hinweis"]["settings"]
    except KeyError as e:
        raise ValueError(f"Block lux_anlass_hinweis nicht gefunden ({e})")
    treffer = [(k, v) for k, v in bl.items() if isinstance(v, str) and BLOCK_MARKE in v]
    if len(treffer) != 1:
        raise ValueError(f"{len(treffer)} Einstellungen mit {BLOCK_MARKE} statt 1")
    return treffer[0]


def vorlage_patchen(raw):
    """(neu, meldung|None). Fail-closed: Anker genau einmal, Rohdatei trägt den Block genau einmal, Ergebnis ist gültiges JSON mit genau einer Marke."""
    k, alt = block_einstellung(raw)
    if MARKE in alt:
        if alt.count(MARKE) != 1 or BLOCK not in alt:
            raise ValueError("Marke vorhanden, aber der Block hat nicht die erwartete Form — Datei prüfen")
        return raw, None
    if alt.count(ANKER) != 1:
        raise ValueError(f"Anker {alt.count(ANKER)}× statt 1× im Block")
    neu_alt = alt.replace(ANKER, VOR_ANKER + BLOCK + NACH_ANKER, 1)
    if raw.count(esc(alt)) != 1:
        raise ValueError(f"Block-Text steht {raw.count(esc(alt))}× statt 1× in der Rohdatei")
    neu = raw.replace(esc(alt), esc(neu_alt), 1)
    json_teil(neu)
    if neu.count(MARKE) != 1:
        raise ValueError("Marke nach dem Einbau nicht genau einmal")
    return neu, "Druck-Variante des Weihnachtshinweises eingebaut"


def vorlage_entpatchen(raw):
    k, alt = block_einstellung(raw)
    if MARKE not in alt:
        return raw, None
    if alt.count(VOR_ANKER + BLOCK + NACH_ANKER) != 1:
        raise ValueError("Block nicht genau in der eingebauten Form — Rückweg nur per Sicherung")
    alt0 = alt.replace(VOR_ANKER + BLOCK + NACH_ANKER, ANKER, 1)
    if raw.count(esc(alt)) != 1:
        raise ValueError("Block-Text nicht genau einmal in der Rohdatei")
    neu = raw.replace(esc(alt), esc(alt0), 1)
    json_teil(neu)
    return neu, "Druck-Variante entfernt"


def paare_anwenden(text, paare, rueck=False):
    """(neu, anzahl_geaendert). Je Paar: ALT genau n× → ersetzen; NEU genau n× und ALT 0× → schon erledigt; sonst ValueError."""
    geaendert = 0
    for alt, neu, n in paare:
        a, b = (neu, alt) if rueck else (alt, neu)
        ca, cb = text.count(a), text.count(b)
        if ca == n:
            text = text.replace(a, b)
            geaendert += 1
        elif ca == 0 and cb == n:
            continue
        else:
            raise ValueError(f"Satz {ca}× (und Zielsatz {cb}×) statt {n}×: {a[:70]}…")
    return text, geaendert


# ---------------------------------------------------------------- Shopify
def _gql():
    from kaufwille_zeile import gql  # trägt die Eimer-Etikette (eimer_etikette.nachlauf) und die Drossel-Geduld
    return gql


def theme_lesen(th, name):
    nd = _gql()('query($i:ID!,$n:[String!]!){theme(id:$i){files(filenames:$n){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "n": [name]})["theme"]["files"]["nodes"]
    if not nd:
        raise SystemExit(f"{name}: live nicht lesbar")
    return nd[0]["body"]["content"], nd[0]["checksumMd5"]


def theme_schreiben(th, name, inhalt):
    r = _gql()("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
               {"id": th, "files": [{"filename": name, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {name}: {r['userErrors']}")


def _token():
    return (os.environ.get("SHOPIFY_ADMIN_TOKEN") or open("/tmp/cj_shop_token.txt").read()).strip()


def rest_put_seite(pid_num, body):
    for versuch in range(4):
        try:
            rq = urllib.request.Request(f"https://{SHOP}/admin/api/2026-01/pages/{pid_num}.json", data=json.dumps({"page": {"id": int(pid_num), "body_html": body}}).encode(),
                                        headers={"X-Shopify-Access-Token": _token(), "Content-Type": "application/json"}, method="PUT")
            urllib.request.urlopen(rq, timeout=60).read()
            return
        except urllib.error.HTTPError as e:
            if e.code == 429 and versuch < 3:
                time.sleep(3)
                continue
            raise SystemExit(f"Seite {pid_num} nicht schreibbar: HTTP {e.code}")


Q_SEITE = 'query($q:String!){ pages(first:5, query:$q){ nodes{ id handle body } } }'
Q_KOLL = 'query($h:String!){ collectionByHandle(handle:$h){ id handle descriptionHtml } }'
Q_TR = 'query($i:ID!){ translatableResource(resourceId:$i){ translatableContent{ key value digest } translations(locale:"fr"){ key value outdated } } }'
M_REG = 'mutation($i:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$i, translations:$t){ userErrors{ message field } } }'
M_KOLL = 'mutation($i:CollectionInput!){ collectionUpdate(input:$i){ collection{ id } userErrors{ field message } } }'


def ziel_lesen(z):
    """{'id','de','fr','fr_outdated','digest'} des Ziels (live)."""
    g = _gql()
    if z["art"] == "page":
        n = [p for p in g(Q_SEITE, {"q": f"handle:{z['handle']}"})["pages"]["nodes"] if p["handle"] == z["handle"]]
        if len(n) != 1:
            raise SystemExit(f"Seite {z['handle']}: {len(n)} Treffer")
        rid, de = n[0]["id"], n[0]["body"]
    else:
        c = g(Q_KOLL, {"h": z["handle"]})["collectionByHandle"]
        if not c:
            raise SystemExit(f"Kollektion {z['handle']} nicht gefunden")
        rid, de = c["id"], c["descriptionHtml"]
    tr = g(Q_TR, {"i": rid})["translatableResource"]
    fr = next((t for t in tr["translations"] if t["key"] == "body_html"), None)
    dig = next((c["digest"] for c in tr["translatableContent"] if c["key"] == "body_html"), None)
    return {"id": rid, "de": de, "fr": fr["value"] if fr else None, "fr_outdated": fr["outdated"] if fr else None, "digest": dig}


def ziel_de_schreiben(z, rid, body):
    if z["art"] == "page":
        rest_put_seite(rid.split("/")[-1], body)
    else:
        r = _gql()(M_KOLL, {"i": {"id": rid, "descriptionHtml": body}})["collectionUpdate"]
        if r["userErrors"]:
            raise SystemExit(f"userErrors Kollektion: {r['userErrors']}")


def fr_registrieren(z, rid, de_soll, fr_wert):
    """Digest des NEUEN deutschen Texts abwarten, FR registrieren, zurücklesen (outdated=false). True bei Erfolg."""
    g = _gql()
    for _ in range(8):
        tr = g(Q_TR, {"i": rid})["translatableResource"]
        c = next((c for c in tr["translatableContent"] if c["key"] == "body_html"), None)
        if c and c["value"] == de_soll:
            break
        time.sleep(2.5)
    else:
        print(f"  ⚠️ {z['handle']}: neuer deutscher Text im Übersetzungs-Index nicht sichtbar — FR nicht registriert")
        return False
    r = g(M_REG, {"i": rid, "t": [{"locale": "fr", "key": "body_html", "value": fr_wert, "translatableContentDigest": c["digest"]}]})["translationsRegister"]
    if r["userErrors"]:
        print("  FEHLER FR", z["handle"], r["userErrors"])
        return False
    for _ in range(6):
        time.sleep(2.5)
        t2 = g(Q_TR, {"i": rid})["translatableResource"]["translations"]
        t = next((t for t in t2 if t["key"] == "body_html"), None)
        if t and t["value"] == fr_wert and not t["outdated"]:
            return True
    return False


# ---------------------------------------------------------------- Ablauf
def ledger_lesen():
    return json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else {}


def ledger_schreiben(d):
    os.makedirs(ORDNER, exist_ok=True)
    tmp = LEDGER + ".tmp"
    json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, LEDGER)


def plan_bauen(th, zurueck):
    """Alles lesen und rechnen, NICHTS schreiben. Rückgabe (theme_arbeit, ziel_arbeit, meldungen); wirft bei jeder Abweichung."""
    theme_arbeit, ziel_arbeit, msg = [], [], []
    for name in VORLAGEN + [ASSISTENT]:
        raw, md5 = theme_lesen(th, name)
        if name == ASSISTENT:
            neu, n = paare_anwenden(raw, ASSISTENT_PAARE, rueck=zurueck)
            meld = f"{n} Satz/Sätze" if n else None
        else:
            neu, meld = (vorlage_entpatchen if zurueck else vorlage_patchen)(raw)
        msg.append(f"{name}: md5 {md5} · {meld or 'nichts zu tun'}")
        if meld:
            theme_arbeit.append((name, raw, md5, neu))
    for z in ZIELE:
        s = ziel_lesen(z)
        de_neu, n_de = paare_anwenden(s["de"], z["de"], rueck=zurueck)
        fr_neu, n_fr = (paare_anwenden(s["fr"], z["fr"], rueck=zurueck) if s["fr"] else (None, 0))
        if s["fr"] is None:
            msg.append(f"{z['handle']}: keine FR-Übersetzung vorhanden (nur DE)")
        msg.append(f"{z['handle']}: DE {n_de} Paar(e), FR {n_fr} Paar(e) · FR outdated={s['fr_outdated']}")
        if n_de or n_fr:
            ziel_arbeit.append((z, s, de_neu, fr_neu, n_de, n_fr))
    return theme_arbeit, ziel_arbeit, msg


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    scharf = os.environ.get("SCHARF") == "1"
    zur = "--zurueck" in argv
    from main_theme import gid
    th = gid(frisch=True)
    if "--pruefen" in argv:
        try:
            teile = []
            for name in VORLAGEN:
                teile.append(name.split("/")[-1].replace(".json", "") + (" neu" if MARKE in theme_lesen(th, name)[0] else " ALT"))
            a = theme_lesen(th, ASSISTENT)[0]
            teile.append("Assistent " + ("neu" if "je nach Druckpartner" in a else "ALT"))
            for z in ZIELE:
                s = ziel_lesen(z)
                teile.append(z["handle"] + (" neu" if all(n in s["de"] for _, n, _ in z["de"]) else " ALT"))
            print("DRUCK-LIEFERZEIT: " + " · ".join(teile))
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"DRUCK-LIEFERZEIT: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    try:
        theme_arbeit, ziel_arbeit, msg = plan_bauen(th, zur)
    except ValueError as e:
        print(f"ABBRUCH (fail-closed, nichts geschrieben): {e}")
        return 3
    print("\n".join(msg))
    if not scharf:
        print(f"TROCKEN — SCHARF=1 schreibt ({len(theme_arbeit)} Theme-Datei(en), {len(ziel_arbeit)} Seite(n)/Kollektion(en))")
        return 0
    led = ledger_lesen()
    if zur:  # Rückweg: nur wenn live noch dem eigenen Stand entspricht (keine fremde Änderung überschreiben)
        for name, raw, md5, neu in theme_arbeit:
            soll = led.get("theme", {}).get(name, {}).get("nachher_sha")
            if soll and sha(raw) != soll and os.environ.get("RUECKWEG_ERZWINGEN") != "1":
                print(f"ABBRUCH: {name} wurde nach dem Einbau von anderer Seite geändert — RUECKWEG_ERZWINGEN=1 überschreibt bewusst")
                return 5
    else:
        os.makedirs(VORHER_THEME, exist_ok=True)
        vor = json.load(open(VORHER, encoding="utf-8")) if os.path.exists(VORHER) else {}
        for name, raw, md5, neu in theme_arbeit:
            p = os.path.join(VORHER_THEME, name.replace("/", "__"))
            if not os.path.exists(p):
                open(p, "w", encoding="utf-8").write(raw)
        for z, s, de_neu, fr_neu, n_de, n_fr in ziel_arbeit:
            vor.setdefault(z["handle"], {"art": z["art"], "id": s["id"], "de": s["de"], "fr": s["fr"], "fr_outdated": s["fr_outdated"]})
        json.dump(vor, open(VORHER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Sicherung:", os.path.relpath(VORHER, REPO), "+", os.path.relpath(VORHER_THEME, REPO))
    rc = 0
    for name, raw, md5, neu in theme_arbeit:
        if theme_lesen(th, name)[1] != md5:
            print(f"ABBRUCH: {name} hat sich während des Laufs geändert — erneut starten")
            return 4
        theme_schreiben(th, name, neu)
        ok = False
        md5_3 = None
        for _ in range(8):
            time.sleep(2.5)
            raw3, md5_3 = theme_lesen(th, name)
            ok = raw3 == neu
            if ok:
                break
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{name} md5 {md5} → {md5_3}")
        if not ok:
            return 2
        led.setdefault("theme", {})[name] = {"vorher_md5": md5, "nachher_md5": md5_3, "nachher_sha": sha(neu), "zeit": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "zurueck": zur}
        ledger_schreiben(led)
    for z, s, de_neu, fr_neu, n_de, n_fr in ziel_arbeit:
        rid = s["id"]
        if n_de:
            ziel_de_schreiben(z, rid, de_neu)
            ok = False
            for _ in range(6):
                time.sleep(2)
                if ziel_lesen(z)["de"] == de_neu:
                    ok = True
                    break
            print(("RÜCKGELESEN ✓ DE " if ok else "⚠️ RÜCKLESEN FEHLT DE ") + z["handle"])
            if not ok:
                rc = rc or 2
                continue
        if fr_neu is not None and (n_fr or n_de):
            ok_fr = fr_registrieren(z, rid, de_neu if n_de else s["de"], fr_neu)
            print(("RÜCKGELESEN ✓ FR " if ok_fr else "⚠️ FR NICHT BESTÄTIGT ") + z["handle"])
            rc = rc or (0 if ok_fr else 3)
        led.setdefault("ziele", {})[z["handle"]] = {"zeit": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "de_sha": sha(de_neu), "zurueck": zur}
        ledger_schreiben(led)
    # Repo-Quelle des Assistenten angleichen (damit ein späterer Einbau aus der Quelle den Satz nicht zurückdreht)
    if os.path.exists(ASSISTENT_QUELLE):
        q = open(ASSISTENT_QUELLE, encoding="utf-8").read()
        try:
            q2, n = paare_anwenden(q, ASSISTENT_PAARE, rueck=zur)
            if n:
                open(ASSISTENT_QUELLE, "w", encoding="utf-8").write(q2)
                print(f"Repo-Quelle {os.path.relpath(ASSISTENT_QUELLE, REPO)}: {n} Satz/Sätze angeglichen")
        except ValueError as e:
            print(f"Repo-Quelle des Assistenten nicht angeglichen ({e})")
    return rc


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:100]!r} ≠ {str(soll)[:100]!r}")

    def wirft(name, fn):
        n[0] += 1
        try:
            fn()
        except ValueError:
            return
        f.append(f"{name}: hätte ValueError werfen müssen")

    alt_block = "{%- comment -%} LUX-ANLASS-HINWEIS x {%- endcomment -%}\n{%- for a in b -%}x{%- endfor -%}\n" + ANKER + "{%- if request.locale.iso_code == 'fr' -%}F{%- else -%}D{%- endif -%}"
    obj = {"sections": {"main": {"blocks": {"product-details": {"blocks": {"lux_anlass_hinweis": {"type": "custom-liquid", "settings": {"custom_liquid": alt_block}}}}}}}}
    roh = "/* k */\n" + json.dumps(obj, ensure_ascii=False)
    neu, m = vorlage_patchen(roh)
    gleich("Einbau meldet", bool(m), True)
    gleich("Marke genau einmal", neu.count(MARKE), 1)
    gleich("Rest der Datei unverändert (Kopf)", neu.startswith("/* k */\n"), True)
    gleich("zweiter Lauf = nichts", vorlage_patchen(neu)[1], None)
    gleich("Rückweg = Original (Byte für Byte)", vorlage_entpatchen(neu)[0], roh)
    gleich("Rückweg ohne Einbau = nichts", vorlage_entpatchen(roh)[1], None)
    wirft("Anker fehlt → Abbruch", lambda: vorlage_patchen(roh.replace(esc(ANKER), esc("{%- endif -%}"))))
    wirft("Anker doppelt → Abbruch", lambda: vorlage_patchen(json.dumps({"sections": {"main": {"blocks": {"product-details": {"blocks": {"lux_anlass_hinweis": {"settings": {"custom_liquid": alt_block + ANKER}}}}}}}}, ensure_ascii=False)))
    wirft("Block fehlt → Abbruch", lambda: vorlage_patchen("{}"))
    wirft("verstümmelter Block (Marke ohne Block) → Abbruch", lambda: vorlage_patchen(roh.replace("LUX-ANLASS-HINWEIS x", "LUX-ANLASS-HINWEIS " + MARKE)))
    # Satzpaare
    t = "a " + ASSISTENT_PAARE[1][0] + " b"
    t2, k = paare_anwenden(t, [ASSISTENT_PAARE[1]])
    gleich("Paar ersetzt", (k, ASSISTENT_PAARE[1][1] in t2), (1, True))
    gleich("Paar zweiter Lauf = nichts", paare_anwenden(t2, [ASSISTENT_PAARE[1]])[1], 0)
    gleich("Paar Rückweg = Original", paare_anwenden(t2, [ASSISTENT_PAARE[1]], rueck=True)[0], t)
    wirft("Paar fehlt → Abbruch", lambda: paare_anwenden("nichts", [ASSISTENT_PAARE[1]]))
    wirft("Paar doppelt statt einmal → Abbruch", lambda: paare_anwenden(t + t, [ASSISTENT_PAARE[1]]))
    # Inhalt der Texte: Ehrlichkeit und Form
    alle = [(a, b, c) for z in ZIELE for k in ("de", "fr") for (a, b, c) in z[k]] + ASSISTENT_PAARE
    for a, b, c in alle:
        gleich("keine Zahl kürzer gemacht: " + b[:30], ("7–14" in b or "7 à 14" in b) and ("10–20" in b or "10 à 20" in b), True)
        gleich("ALT trägt die Zahl: " + a[:30], ("7–14" in a or "7 à 14" in a), True)
        gleich("NEU enthält kein ß: " + b[:30], "ß" in b, False)
    gleich("Assistent: keine Hochkommas im NEU-Satz (JS-String)", any("'" in b.replace("LI('", "").replace("')", "") for _, b, _ in ASSISTENT_PAARE), False)
    gleich("Assistent: Satz 1 behält «7–14 Werktage» (Teil der Doppelangabe «7–14 Werktage oder 10–20 Werktage», die lux_assistent.FAKTEN prüft)", "7–14 Werktage" in ASSISTENT_PAARE[0][1], True)
    gleich("FR ohne «tu»/«ton»", any(re.search(r"\b(tu|ton|ta|tes)\b", b) for z in ZIELE for (_, b, _) in z["fr"]), False)
    gleich("«je nach Druckpartner» in jedem DE-Satz", all("je nach Druckpartner" in b for z in ZIELE for (_, b, _) in z["de"]), True)
    gleich("BLOCK: Marke genau einmal", BLOCK.count(MARKE), 1)
    gleich("BLOCK: keine Zusage «garantiert» ohne «nicht»", len(re.findall(r"(?<!nicht )garantiert", BLOCK)) == 0, True)
    ohne_kommentar = re.sub(r"\{%-?\s*comment\s*-?%\}.*?\{%-?\s*endcomment\s*-?%\}", "", BLOCK, flags=re.S)
    gleich("BLOCK: ausgegebener Text ohne «Direktversand aus Asien»", "Direktversand aus Asien" in ohne_kommentar, False)
    gleich("BLOCK: ausgegebener Text trägt «Druck auf Bestellung» (DE) und «impression à la commande» (FR)", "Druck auf Bestellung" in ohne_kommentar and "impression à la commande" in ohne_kommentar, True)
    gleich("BLOCK: if/endif ausgeglichen", len(re.findall(r"\{%-?\s*if\b", BLOCK)), len(re.findall(r"\{%-?\s*endif\b", BLOCK)))
    gleich("BLOCK: unless/endunless ausgeglichen", len(re.findall(r"\{%-?\s*unless\b", BLOCK)), len(re.findall(r"\{%-?\s*endunless\b", BLOCK)))
    gleich("BLOCK: for/endfor ausgeglichen", len(re.findall(r"\{%-?\s*for\b", BLOCK)), len(re.findall(r"\{%-?\s*endfor\b", BLOCK)))
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
