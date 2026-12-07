#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sterne_theme_0712.py — Sterne-Paket V1, Theme-Teil (07.12.2026, Betreiber «Sterne: Hinweis ja · aggregateRating aus ja · 1-3 Sterne wieder zeigen ja», delegiert «entscheide alles selber»).

BEFUND (gemessen 07.12.2026): Alle Sterne und «Bewertungen: n» des Shops sind importierte CJ-Lieferantenkommentare (Judge.me, source web, nicht verifiziert); echte Käuferbewertungen: 2 von 36
Käufern (echte_bewertungen_wache.py, live gemessen). Am Ort der Sterne stand keine Herkunft, und `sections/product-information.liquid` hängt jedem Produkt mit `reviews.rating_count > 0` ein
`aggregateRating` an das Product-JSON-LD (bei ProductGroup-Seiten an die erste Variante; GEMESSEN auf /products/led-wasserwellen-projektionsleuchte-677504: genau 1 Vorkommen, «5.0 / 6»).
Googles Review-Richtlinien verlangen Bewertungen echter Nutzer; UWG Art. 3 Abs. 1 lit. b. Der Nutzen der Sterne in Google ist klein (Treffer meist auf Position 41–100).

WAS ES TUT (zwei Änderungen, vier Dateien, jede mit Marke LX-STERNE-0712):
  1. sections/product-information.liquid: die Zeile `{%- if luxe_rc > 0 and luxe_r.rating -%}` wird `{%- if false and luxe_rc > 0 and luxe_r.rating -%}` (+ ein Liquid-Kommentar davor). NUR diese Zeile ist
     unwirksam; Shopifys eigene `structured_data`-Ausgabe, die replace_first-Logik und der VideoObject-Block bleiben unberührt. Wieder einschalten, sobald es ≥ 10 echte Käuferbewertungen gibt
     (`--pruefen` meldet es: Exit 3).
  2. templates/product.json, product.lxszene.json, product.viele-varianten.json: der vorhandene Block `luxe_review_empty` (custom-liquid unter dem Judge.me-Sternenbadge; sein Wrapper ist bei 0 Bewertungen
     per CSS schon ausgeblendet) bekommt ANGEHÄNGT einen Herkunftshinweis — nur wenn `reviews.rating_count > 0`: ein <p class="lx-sterne-herkunft"> unter den Sternen und dieselbe Zeile per CSS-
     Pseudoelement (`::before`) über dem Judge.me-Bewertungs-Widget (dessen Wrapper ist ein Theme-Element; das Widget selbst ist eine Vue-App und würde eingefügten Text überschreiben). Deutsch und
     Französisch (die beiden veröffentlichten Sprachen). Bei 0 Bewertungen ist die Ausgabe BYTE FÜR BYTE die alte (Ruby-Liquid-Beweis; 97 % der Produkte haben keine Bewertung).
     Wortlaut: «Bewertungen überwiegend aus dem Katalog unseres Lieferanten (ins Deutsche übersetzt), nicht von Kundinnen und Kunden unseres Shops.» — «überwiegend», weil es ein Produkt mit einer echten
     Käuferbewertung gibt und weitere kommen sollen; die Zeile bleibt damit auch dann wahr.

SCHUTZ: fail-closed (jede Fundstelle genau einmal, sonst Abbruch ohne Schreiben); md5-Fenster (die Live-Datei muss beim Schreiben noch die gelesene sein); Sicherung der GANZEN Datei unter
dropship/sterne-0712/sicherung/; Rücklesen jeder Datei; Ruby-Liquid-Beweis vor UND nach dem Schreiben; schlägt etwas nach dem ersten Schreiben fehl, rollt das Skript alle geschriebenen Dateien zurück (Exit 3).
`--zurueck`: stellt die gesicherte Datei her, ABER NUR wenn die Live-Datei noch genau die von uns geschriebene ist (Prüfsumme); sonst nimmt es chirurgisch nur diesen Umbau weg (und nur, wenn er in der
erwarteten Form noch drin steht); sonst Abbruch mit Meldung.

  python3 automation/sterne_theme_0712.py                 # Trockenlauf (liest live, rechnet, rendert, schreibt nichts)
  SCHARF=1 python3 automation/sterne_theme_0712.py        # sichern, schreiben, zurücklesen, rendern
  SCHARF=1 python3 automation/sterne_theme_0712.py --zurueck
  python3 automation/sterne_theme_0712.py --pruefen       # EINE Zeile «STERNE-THEME: …» (nur lesen); Exit 3 = ≥ 10 echte Käuferbewertungen (aggregateRating darf wieder an)
  python3 automation/sterne_theme_0712.py --selbsttest    # ohne Netz (Ruby-Liquid, Gegenproben)
"""
import hashlib
import json
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
MARKER = "LX-STERNE-0712"
SICHERUNG = os.path.join(REPO, "dropship", "sterne-0712", "sicherung")
STAND_ECHTE = os.path.join(REPO, "dropship", "_echte_bewertungen_stand.json")
RENDER = os.path.join(HIER, "sterne_theme_0712_render.rb")
SCHWELLE_ECHTE = 10
JSONLD_DATEI = "sections/product-information.liquid"
VORLAGEN = ["templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json"]
ALLE = [JSONLD_DATEI] + VORLAGEN

# ── 1. aggregateRating aus ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
JSONLD_ALT = "{%- if luxe_rc > 0 and luxe_r.rating -%}"
JSONLD_AN = ("{%- comment -%} " + MARKER + " (07.12.2026, Betreiber «ja» zu Sterne-Paket V1): aggregateRating für Google AUS, solange weniger als 10 echte Käuferbewertungen vorliegen "
             "(gemessen 07.12.: 2 von 36 Käufern). Alle Sterne dieses Shops sind importierte Lieferanten-Bewertungen (Judge.me, nicht verifiziert); Googles Review-Richtlinien verlangen Bewertungen echter "
             "Nutzer, UWG Art. 3. Wieder einschalten: «false and » in der nächsten Zeile streichen (automation/sterne_theme_0712.py --pruefen meldet es ab 10 echten Käuferbewertungen). "
             "Rückweg: automation/sterne_theme_0712.py --zurueck {%- endcomment -%}\n")
JSONLD_NEU = JSONLD_AN + "{%- if false and luxe_rc > 0 and luxe_r.rating -%}"

# ── 2. Herkunftshinweis ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TEXT_DE = "Bewertungen überwiegend aus dem Katalog unseres Lieferanten (ins Deutsche übersetzt), nicht von Kundinnen und Kunden unseres Shops."
TEXT_FR = "Avis issus pour l'essentiel du catalogue de notre fournisseur (traduits en allemand), et non de clientes et clients de notre boutique."
ANHANG = (
    "\n{%- assign lx_sh_n = closest.product.metafields.reviews.rating_count.value | plus: 0 -%}"
    "{%- if lx_sh_n > 0 -%}"
    "{%- comment -%} " + MARKER + " (07.12.2026, Betreiber «ja» zu Sterne-Paket V1): sichtbarer Herkunftshinweis an den Sternen UND (CSS-Zeile unten) über dem Bewertungs-Widget, nur auf Produkten mit Bewertungen. "
    "Die Sterne sind importierte Lieferanten-Bewertungen (Judge.me, nicht verifiziert), keine von Kundschaft dieses Shops. Bei 0 Bewertungen bleibt die Ausgabe dieses Blocks byte-gleich zur alten. "
    "Rückweg: automation/sterne_theme_0712.py --zurueck {%- endcomment -%}"
    "{%- if request.locale.iso_code == 'fr' -%}{%- capture lx_sh_text -%}" + TEXT_FR + "{%- endcapture -%}"
    "{%- else -%}{%- capture lx_sh_text -%}" + TEXT_DE + "{%- endcapture -%}{%- endif -%}"
    "<p class=\"lx-sterne-herkunft\" data-lx-sterne-herkunft>{{ lx_sh_text }}</p>"
    "<style>.lx-sterne-herkunft{margin:2px 0 10px;font-size:12px;line-height:1.45;opacity:.75;overflow-wrap:anywhere}"
    "[id$=\"__judge_me_reviews_review_widget_VeAmAJ\"]::before{content:\"{{ lx_sh_text }}\";display:block;max-width:1200px;margin:0 auto 8px;font-size:12px;line-height:1.45;opacity:.75;overflow-wrap:anywhere}</style>"
    "{%- endif -%}"
)
KOPF = re.compile(r"^/\*.*?\*/\s*", re.S)


def md5(t):
    return hashlib.md5(t.encode("utf-8")).hexdigest()


# ── reine Funktionen (Selbsttest) ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def jsonld_an(inhalt):
    """→ (neu, Fehlertext oder None)"""
    if "if false and luxe_rc" in inhalt or MARKER in inhalt:
        return inhalt, "bereits eingebaut"
    n = inhalt.count(JSONLD_ALT)
    if n != 1:
        return inhalt, f"die Zeile «{JSONLD_ALT}» kommt {n}-mal vor (erwartet genau 1)"
    return inhalt.replace(JSONLD_ALT, JSONLD_NEU), None


def jsonld_aus(inhalt):
    if inhalt.count(JSONLD_NEU) != 1:
        return inhalt, "Umbau nicht in der erwarteten Form vorhanden"
    return inhalt.replace(JSONLD_NEU, JSONLD_ALT), None


def block_text(inhalt):
    """Der custom_liquid-Text des Blocks luxe_review_empty (zugleich Prüfung: gültiges JSON, Block da). → Text oder None"""
    try:
        j = json.loads(KOPF.sub("", inhalt, count=1))
        return j["sections"]["main"]["blocks"]["product-details"]["blocks"]["luxe_review_empty"]["settings"]["custom_liquid"]
    except (ValueError, KeyError, TypeError):
        return None


def hinweis_an(inhalt):
    """→ (neu, Fehlertext oder None). Ersetzt GENAU den JSON-Text des custom_liquid von luxe_review_empty durch Text + ANHANG."""
    alt = block_text(inhalt)
    if alt is None:
        return inhalt, "Block luxe_review_empty nicht gefunden (oder die Datei ist kein gültiges JSON)"
    if MARKER in alt:
        return inhalt, "bereits eingebaut"
    if "data-luxe-review-card" not in alt or not alt.endswith("</div>"):
        return inhalt, "der Block luxe_review_empty hat nicht die erwartete Form"
    roh_alt = json.dumps(alt, ensure_ascii=False)
    if inhalt.count(roh_alt) != 1:
        return inhalt, f"der JSON-Text des Blocks steht {inhalt.count(roh_alt)}-mal im Rohtext (erwartet genau 1)"
    neu = inhalt.replace(roh_alt, json.dumps(alt + ANHANG, ensure_ascii=False))
    if block_text(neu) != alt + ANHANG:
        return inhalt, "nach dem Einsetzen stimmt der Block nicht (JSON-Probe)"
    return neu, None


def hinweis_aus(inhalt):
    neu = block_text(inhalt)
    if neu is None or not neu.endswith(ANHANG):
        return inhalt, "Hinweis nicht in der erwarteten Form vorhanden"
    roh_neu = json.dumps(neu, ensure_ascii=False)
    if inhalt.count(roh_neu) != 1:
        return inhalt, "Rohtext des Blocks nicht eindeutig"
    return inhalt.replace(roh_neu, json.dumps(neu[:-len(ANHANG)], ensure_ascii=False)), None


def umbauen(datei, inhalt):
    return jsonld_an(inhalt) if datei == JSONLD_DATEI else hinweis_an(inhalt)


def zurueckbauen(datei, inhalt):
    return jsonld_aus(inhalt) if datei == JSONLD_DATEI else hinweis_aus(inhalt)


def jsonld_stueck(inhalt):
    """Das Bewertungs-Stück des Product-JSON-LD (assign luxe_rc … endif) + Ausgabe von luxe_sd, zum Rendern."""
    i = inhalt.index("{%- assign luxe_rc")
    j = inhalt.index("{%- endif -%}", i) + len("{%- endif -%}")
    return inhalt[i:j] + "{{ luxe_sd }}"


def rendern(modus, alt, neu):
    p = subprocess.run(["ruby", RENDER], input=json.dumps({"modus": modus, "alt": alt, "neu": neu}), capture_output=True, text=True, timeout=90)
    if p.returncode != 0:
        raise RuntimeError("Ruby-Liquid: " + (p.stderr or p.stdout)[-400:])
    return json.loads(p.stdout)


def beweis_hinweis(alt_liquid, neu_liquid):
    """→ Fehlerliste (leer = bestanden): 0/keine Bewertung byte-gleich; bei 6 Bewertungen Hinweis in der richtigen Sprache."""
    f = []
    r = rendern("hinweis", alt_liquid, neu_liquid)
    for fall in ("de-nil", "de-0", "fr-nil", "fr-0"):
        if r[fall]["alt"] != r[fall]["neu"]:
            f.append(f"{fall}: Ausgabe NICHT byte-gleich zur alten (0 Bewertungen darf sich nicht ändern)")
    for loc, text, fremd in (("de", TEXT_DE, TEXT_FR), ("fr", TEXT_FR, TEXT_DE)):
        o = r[f"{loc}-6"]["neu"]
        if o.count(text) != 2:
            f.append(f"{loc}-6: der Text steht {o.count(text)}-mal (erwartet 2: Absatz + Widget-Zeile)")
        if fremd in o:
            f.append(f"{loc}-6: enthält den Text der anderen Sprache")
        if 'class="lx-sterne-herkunft"' not in o or '[id$="__judge_me_reviews_review_widget_VeAmAJ"]::before' not in o:
            f.append(f"{loc}-6: Absatz oder Widget-Regel fehlt")
        if MARKER in o:
            f.append(f"{loc}-6: die Marke (Kommentar) wird mit ausgegeben")
        if not o.startswith(r[f"{loc}-6"]["alt"]):
            f.append(f"{loc}-6: die neue Ausgabe beginnt nicht mit der alten")
    return f


def beweis_jsonld(alt_stueck, neu_stueck):
    f = []
    r = rendern("jsonld", alt_stueck, neu_stueck)
    if '"aggregateRating"' not in r["anzahl-6"]["alt"]:
        f.append("Vorbedingung: die alte Datei sollte bei 6 Bewertungen ein aggregateRating ausgeben")
    if "aggregateRating" in r["anzahl-6"]["neu"] or "aggregateRating" in r["anzahl-0"]["neu"]:
        f.append("die neue Datei gibt noch ein aggregateRating aus")
    if r["anzahl-0"]["alt"] != r["anzahl-0"]["neu"]:
        f.append("0 Bewertungen: Ausgabe nicht byte-gleich")
    if MARKER in r["anzahl-6"]["neu"]:
        f.append("die Marke wird mit ausgegeben")
    sd = '{"@context":"http://schema.org/","@type":"ProductGroup"'
    if not r["anzahl-6"]["neu"].startswith(sd):
        f.append("die Shopify-Ausgabe (luxe_sd) kommt nicht unverändert durch")
    return f


def beweis_datei(datei, alt, neu):
    """→ Fehlerliste für EINE Datei (alt/neu = Dateitexte)."""
    if datei == JSONLD_DATEI:
        return beweis_jsonld(jsonld_stueck(alt), jsonld_stueck(neu))
    a, n = block_text(alt), block_text(neu)
    if a is None or n is None:
        return ["Block luxe_review_empty nicht lesbar"]
    return beweis_hinweis(a, n)


def struktur_gleich(alt, neu):
    """Die Vorlage darf sich NUR im custom_liquid des Blocks unterscheiden (alles andere als Python-Struktur gleich)."""
    ja, jn = json.loads(KOPF.sub("", alt, count=1)), json.loads(KOPF.sub("", neu, count=1))
    ja["sections"]["main"]["blocks"]["product-details"]["blocks"]["luxe_review_empty"]["settings"]["custom_liquid"] = "X"
    jn["sections"]["main"]["blocks"]["product-details"]["blocks"]["luxe_review_empty"]["settings"]["custom_liquid"] = "X"
    return ja == jn and alt.startswith("/*") == neu.startswith("/*") and KOPF.match(alt).group(0) == KOPF.match(neu).group(0)


# ── Netz ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _gql():
    import shop_gql
    return lambda q, v=None: shop_gql.gql(q, v)["data"]


def _theme(gql):
    return gql('{themes(first:5,roles:[MAIN]){nodes{id name}}}')["themes"]["nodes"][0]["id"]


def holen(gql, tid, dateien):
    """→ {datei: (inhalt, md5-von-Shopify)}"""
    n = gql('query($t:ID!,$f:[String!]){theme(id:$t){files(filenames:$f,first:20){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}',
            {"t": tid, "f": list(dateien)})["theme"]["files"]["nodes"]
    erg = {x["filename"]: (x["body"]["content"], x["checksumMd5"]) for x in n}
    fehlt = [d for d in dateien if d not in erg]
    if fehlt:
        raise RuntimeError("Dateien nicht gefunden: " + ", ".join(fehlt))
    return erg


def schreiben(gql, tid, datei, inhalt):
    r = gql('mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$t,files:$f){upsertedThemeFiles{filename} userErrors{filename code message}}}',
            {"t": tid, "f": [{"filename": datei, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise RuntimeError("themeFilesUpsert " + datei + ": " + str(r["userErrors"])[:300])


def sicherungsname(datei):
    return datei.replace("/", "__") + ".vor-0712"


def lauf(scharf):
    gql = _gql()
    tid = _theme(gql)
    live = holen(gql, tid, ALLE)
    neu, fehl, schon = {}, [], []
    for d in ALLE:
        n, f = umbauen(d, live[d][0])
        if f == "bereits eingebaut":
            schon.append(d)
        elif f:
            fehl.append(f"{d}: {f}")
        else:
            neu[d] = n
    for d in neu:
        if d in VORLAGEN and not struktur_gleich(live[d][0], neu[d]):
            fehl.append(f"{d}: die Vorlage unterscheidet sich nicht nur im Block luxe_review_empty")
    if fehl:
        print("⛔ " + "\n⛔ ".join(fehl))
        return 2
    if schon:
        print("ℹ️ schon eingebaut: " + ", ".join(schon))
    if not neu:
        print("✅ nichts zu tun")
        return 0
    for d in neu:
        fb = beweis_datei(d, live[d][0], neu[d])
        print(f"{d}: md5 {live[d][1]}, {len(live[d][0])} → {len(neu[d])} Zeichen; Beweis (Ruby-Liquid): {'bestanden' if not fb else 'FEHLER ' + str(fb)}")
        if fb:
            return 2
    if not scharf:
        print("Trockenlauf: nichts geschrieben. Scharf: SCHARF=1")
        return 0
    os.makedirs(SICHERUNG, exist_ok=True)
    for d in neu:
        with open(os.path.join(SICHERUNG, sicherungsname(d)), "w", encoding="utf-8") as f:
            f.write(live[d][0])
        with open(os.path.join(SICHERUNG, sicherungsname(d) + ".json"), "w", encoding="utf-8") as f:
            json.dump({"datei": d, "md5_alt": live[d][1], "md5_neu": md5(neu[d]), "theme": tid}, f, indent=1)
    geschrieben = []
    try:
        for d in neu:
            jetzt = holen(gql, tid, [d])[d]
            if jetzt[1] != live[d][1]:
                raise RuntimeError(f"{d}: die Live-Datei hat sich zwischen Lesen und Schreiben geändert — Abbruch")
            schreiben(gql, tid, d, neu[d])
            geschrieben.append(d)
            zur = holen(gql, tid, [d])[d][0]
            if zur != neu[d]:
                raise RuntimeError(f"{d}: Rücklesen weicht ab")
            fb = beweis_datei(d, live[d][0], zur)
            if fb:
                raise RuntimeError(f"{d}: Beweis nach dem Schreiben fehlgeschlagen {fb}")
            print(f"✅ {d} geschrieben, zurückgelesen, Beweis bestanden")
    except Exception as e:  # noqa: BLE001 — jede Störung rollt alles zurück
        print("⛔ " + str(e)[:400] + " — Rückweg für " + ", ".join(geschrieben) + " wird ausgeführt")
        for d in geschrieben:
            schreiben(gql, tid, d, live[d][0])
        return 3
    return 0


def zurueck(scharf):
    gql = _gql()
    tid = _theme(gql)
    live = holen(gql, tid, ALLE)
    ok = True
    for d in ALLE:
        pfad = os.path.join(SICHERUNG, sicherungsname(d))
        meta = os.path.join(SICHERUNG, sicherungsname(d) + ".json")
        inhalt = live[d][0]
        wollen = None
        if os.path.exists(pfad) and os.path.exists(meta) and md5(inhalt) == json.load(open(meta, encoding="utf-8")).get("md5_neu"):
            wollen = open(pfad, encoding="utf-8").read()
            weg = "Sicherung (Prüfsumme der Live-Datei = unsere geschriebene)"
        else:
            alt, f = zurueckbauen(d, inhalt)
            if f:
                print(f"⛔ {d}: {f} — Live-Datei weicht von unserer Fassung ab, nichts geändert (von Hand prüfen)")
                ok = False
                continue
            wollen, weg = alt, "chirurgisch (Live-Datei weicht von unserer Fassung ab, der Umbau steht aber unverändert drin)"
        print(f"{d}: Rückweg per {weg}")
        if scharf:
            schreiben(gql, tid, d, wollen)
            if holen(gql, tid, [d])[d][0] != wollen:
                print(f"⛔ {d}: Rücklesen weicht ab")
                ok = False
    if not scharf:
        print("Trockenlauf: nichts geschrieben. Scharf: SCHARF=1")
    return 0 if ok else 2


def pruefen():
    """Eine Zeile. Exit 0 ok · 1 ⚠️ (Umbau fehlt) · 2 unklar · 3 ≥ 10 echte Käuferbewertungen (aggregateRating darf wieder an)."""
    try:
        gql = _gql()
        live = holen(gql, _theme(gql), ALLE)
    except Exception as e:  # noqa: BLE001
        print(f"⚠️ STERNE-THEME: unklar ({type(e).__name__}: {str(e)[:100]})")
        return 2
    fehlt = []
    if "if false and luxe_rc > 0 and luxe_r.rating" not in live[JSONLD_DATEI][0]:
        fehlt.append("aggregateRating ist wieder AN (" + JSONLD_DATEI + ")")
    for d in VORLAGEN:
        t = block_text(live[d][0])
        if t is None or MARKER not in t:
            fehlt.append("Herkunftshinweis fehlt in " + d)
    if fehlt:
        print("⚠️ STERNE-THEME: " + "; ".join(fehlt) + " — Rückweg/Neueinbau: SCHARF=1 python3 automation/sterne_theme_0712.py")
        return 1
    echte = None
    try:
        echte = int(json.load(open(STAND_ECHTE, encoding="utf-8"))["echte_bewertungen"])
    except Exception:  # noqa: BLE001
        pass
    if echte is not None and echte >= SCHWELLE_ECHTE:
        print(f"⚠️ STERNE-THEME: {echte} echte Käuferbewertungen (≥ {SCHWELLE_ECHTE}) — aggregateRating darf wieder an: «false and » in {JSONLD_DATEI} streichen (Marke {MARKER}), "
              "Hinweis prüfen (Wortlaut «überwiegend»)")
        return 3
    print(f"STERNE-THEME: ok — aggregateRating aus, Herkunftshinweis in {len(VORLAGEN)} Vorlagen (echte Käuferbewertungen: {echte if echte is not None else 'unbekannt'} von {SCHWELLE_ECHTE})")
    return 0


# ── Selbsttest (ohne Netz) ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _vorlage(liquid):
    """Kleine Vorlage im Rohformat von Shopify (Kopfkommentar, 2 Leerzeichen, nicht-ASCII roh) mit dem Block luxe_review_empty."""
    j = {"sections": {"main": {"type": "product-information", "blocks": {"product-details": {"type": "_product-details", "blocks": {
        "divider": {"type": "_divider", "settings": {}},
        "luxe_review_empty": {"type": "custom-liquid", "name": "Product review empty state", "settings": {"custom_liquid": liquid}}},
        "block_order": ["divider", "luxe_review_empty"]}}, "block_order": []}}, "order": ["main"]}
    return "/*\n * IMPORTANT: The contents of this file are auto-generated.\n */\n" + json.dumps(j, ensure_ascii=False, indent=2)


def selbsttest():
    fehler, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")

    alt_liquid = ("<script src=\"{{ 'luxe-product-reviews.js' | asset_url }}\" defer></script>\n<style>.lx-review-badge{display:flex}</style>\n"
                  "<div class=\"lx-review-badge\" data-luxe-review-card data-product-id=\"{{ closest.product.id }}\" data-review-zero-only hidden>"
                  "<script type=\"application/json\">{\"data\":{% render 'luxe-product-review-data', product: closest.product %},\"locale\":{{ request.locale.iso_code | json }}}</script></div>")
    vorlage = _vorlage(alt_liquid)
    neu, f = hinweis_an(vorlage)
    gleich("Hinweis: Einbau ohne Fehler", f, None)
    gleich("Hinweis: Block trägt Marke und Text DE+FR", (MARKER in neu, TEXT_DE in neu, TEXT_FR in neu), (True, True, True))
    gleich("Hinweis: nur der Block ändert sich (Struktur gleich)", struktur_gleich(vorlage, neu), True)
    gleich("Hinweis: Umkehr ist byte-gleich", hinweis_aus(neu)[0], vorlage)
    gleich("Hinweis: zweiter Einbau meldet «bereits eingebaut»", hinweis_an(neu)[1], "bereits eingebaut")
    gleich("Hinweis: Block fehlt → Fehler", hinweis_an(vorlage.replace("luxe_review_empty", "anderer"))[1] is not None, True)
    gleich("Hinweis: kaputtes JSON → Fehler", hinweis_an(vorlage + "}")[1] is not None, True)
    gleich("Hinweis: fremder Block (ohne data-luxe-review-card) → Fehler", hinweis_an(_vorlage("<div>x</div>"))[1] is not None, True)
    gleich("Hinweis: Rohtext doppelt vorhanden → Fehler", hinweis_an(vorlage + json.dumps(alt_liquid, ensure_ascii=False))[1] is not None, True)
    gleich("Hinweis: der Text hat keine Anführungszeichen/Backslashes (CSS-content bleibt gültig)", [c for c in TEXT_DE + TEXT_FR if c in '"\\\n'], [])
    jl = ("{%- assign luxe_rc = closest.product.metafields.reviews.rating_count.value | plus: 0 -%}\n{%- assign luxe_r = closest.product.metafields.reviews.rating.value -%}\n"
          "{%- if luxe_rc > 0 and luxe_r.rating -%}\n  {%- capture luxe_ar -%}\"@type\":\"Product\",\"aggregateRating\":{\"@type\":\"AggregateRating\",\"ratingValue\":\"{{ luxe_r.rating }}\"},{%- endcapture -%}\n"
          "  {%- assign luxe_sd = luxe_sd | replace_first: '\"@type\":\"Product\",', luxe_ar -%}\n{%- endif -%}\n<script type=\"application/ld+json\">{{ luxe_sd }}</script>\n")
    jn, f = jsonld_an(jl)
    gleich("JSON-LD: Einbau ohne Fehler", f, None)
    gleich("JSON-LD: nur die eine Zeile ist unwirksam", jn.replace(JSONLD_NEU, JSONLD_ALT), jl)
    gleich("JSON-LD: Umkehr byte-gleich", jsonld_aus(jn)[0], jl)
    gleich("JSON-LD: zweiter Einbau «bereits eingebaut»", jsonld_an(jn)[1], "bereits eingebaut")
    gleich("JSON-LD: Zeile doppelt → Fehler", jsonld_an(jl + JSONLD_ALT)[1] is not None, True)
    gleich("JSON-LD: Zeile fehlt → Fehler", jsonld_an("nichts")[1] is not None, True)
    gleich("Stück: beginnt bei assign luxe_rc und endet mit der Ausgabe von luxe_sd", (jsonld_stueck(jn).startswith("{%- assign luxe_rc"), jsonld_stueck(jn).endswith("{{ luxe_sd }}")), (True, True))
    if subprocess.run(["ruby", "-e", "require 'liquid'"], capture_output=True).returncode == 0:
        gleich("Beweis Hinweis (Ruby-Liquid): bestanden", beweis_hinweis(alt_liquid, block_text(neu)), [])
        gleich("Beweis JSON-LD (Ruby-Liquid): bestanden", beweis_jsonld(jsonld_stueck(jl), jsonld_stueck(jn)), [])
        # Gegenproben: ein kaputter Umbau MUSS den Beweis brechen
        kaputt = alt_liquid + ANHANG.replace("{%- if lx_sh_n > 0 -%}", "{%- if lx_sh_n > -1 -%}")
        gleich("Gegenprobe Hinweis: bei 0 Bewertungen ausgegeben → Beweis schlägt an", len(beweis_hinweis(alt_liquid, kaputt)) > 0, True)
        gleich("Gegenprobe JSON-LD: ohne «false and» → Beweis schlägt an", len(beweis_jsonld(jsonld_stueck(jl), jsonld_stueck(jl))) > 0, True)
    else:
        print("Hinweis: Ruby-Liquid fehlt hier — Beweis-Teile des Selbsttests übersprungen")
    # echte Dateien, falls die Sicherung schon da ist (nach dem ersten scharfen Lauf)
    for d in ALLE:
        p = os.path.join(SICHERUNG, sicherungsname(d))
        if os.path.exists(p):
            alt = open(p, encoding="utf-8").read()
            if d == JSONLD_DATEI:
                nn, f = jsonld_an(alt)
            else:
                nn, f = hinweis_an(alt)
            gleich(f"echte Sicherung {d}: Einbau", f, None)
            gleich(f"echte Sicherung {d}: Umkehr byte-gleich", zurueckbauen(d, nn)[0], alt)
            if d in VORLAGEN:
                gleich(f"echte Sicherung {d}: Struktur gleich", struktur_gleich(alt, nn), True)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(fehler) if fehler else f"OK ({n[0]} Prüfungen)"))
    return 1 if fehler else 0


if __name__ == "__main__":
    arg = sys.argv[1:]
    scharf = os.environ.get("SCHARF") == "1"
    if not arg:
        sys.exit(lauf(scharf))
    if arg == ["--selbsttest"]:
        sys.exit(selbsttest())
    if arg == ["--pruefen"]:
        sys.exit(pruefen())
    if arg == ["--zurueck"]:
        sys.exit(zurueck(scharf))
    print(f"Unbekannte Schalter {arg!r} — erlaubt: (keiner)=Trockenlauf/SCHARF=1, --zurueck, --pruefen, --selbsttest")
    sys.exit(2)
