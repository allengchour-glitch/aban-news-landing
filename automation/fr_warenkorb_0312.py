#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_warenkorb_0312.py — /fr/cart und die Warenkorb-Schublade sprechen Französisch (03.12.2026, Top-Landeseiten-QA, Bündel B11, Teil 3 der Nachprüfung).

BEFUND (Echtbrowser Handy 390 px, 03.12. 13:50 UTC, Bluse mit französischer Seite in den Korb gelegt, danach /fr/cart und die Schublade): das Gerüst ist französisch (Shopify-
Übersetzung), aber der Kaufabschluss trägt drei deutsche Stellen:
 (1) der Gratis-Versand-Balken oben «🚚 Noch CHF 26.10 bis zum Gratis-Versand (ab CHF 50 nach Rabatt) · Aktuell CHF 23.90 + CHF 7.00 Versand = CHF 30.90» — er entsteht im Skript
     von layout/theme.liquid (Klasse .luxe-ship-bar, sechs Textvarianten),
 (2) die Zeile unter der Summe «Versand in der Schweiz CHF 7 · noch CHF 26.10 bis zum Gratisversand …» (snippets/cart-summary.liquid, Block .lux-gratisversand, sechs Varianten),
 (3) die Vertrauenszeilen «Lieferung voraussichtlich 18. Dez. – 5. Jan. (Direktversand aus Asien)», «30 Tage Rückgaberecht», «Schweizer Shop · Support auf Deutsch»
     (templates/cart.json, Abschnitt lux_cart_trust).
FR = 6,1 % der Sitzungen, aber 13 % der Bestellungen seit 01.10. (4 von 31): wer auf Französisch bestellt, soll auch den Warenkorb französisch lesen (Liefer- und Rückgabe-Aussagen
verstehen, wo er zahlt). Die Ersatztexte folgen dem Wortschatz der bestehenden FR-Zweige (LX-FR-0911: «livraison gratuite», «dès CHF 50 après rabais», «livraison estimée du …»).

WAS ES TUT (Muster LX-FR-0911 / fr_anlass_hinweis_0312.py: die deutschen Zeilen werden NICHT umgeschrieben, ihre Ausgabe auf Deutsch bleibt Byte für Byte die alte):
 A) templates/cart.json, Abschnitt lux_cart_trust: die Liquid-Einstellung `custom_liquid` wird 1:1 in ein `capture` gefasst; nur bei `request.locale.iso_code == 'fr'` ersetzt eine
    Kette die sichtbaren Wortgruppen (Datum in Monatskürzeln, Lager, Rückgabe, Support), sonst wird die Erfassung unverändert ausgegeben.
 B) snippets/cart-summary.liquid: der Block `.lux-gratisversand` (bis zum schliessenden </div>) ebenso in ein `capture` mit FR-Kette.
 C) layout/theme.liquid: ein NUR auf /fr ausgegebener `<script>` hinter dem Balken-Skript übersetzt jeden neu eingefügten `.luxe-ship-bar` (MutationObserver: der Rückruf läuft vor
    dem ersten Zeichnen, es blitzt kein Deutsch auf). Das Balken-Skript selbst wird nicht angefasst (mehrere Installer ankern dort an deutschen Zeilen).
Keine neue Zusage, kein neues Datum, keine Schwelle, kein Preis, kein Rechenweg: nur Wortgruppen. Rizinus-Gewinnerseite: keine Berührung (Warenkorb-Dateien; layout/theme.liquid nur hinter
`{% if request.locale.iso_code == 'fr' %}`, auf Deutsch kein einziges zusätzliches Zeichen).
Fail-closed: jede Fundstelle genau einmal je Datei; alle drei Dateien werden gelesen, bevor eine geschrieben wird; md5-Fenster je Datei; Rücklesen; Sicherung je Datei.
Rückweg: `--zurueck` (chirurgisch, nimmt nur diesen Umbau weg). ⚠️ Die Sicherungen theme_backup/<datei>.vor-fr-warenkorb-0312 sind GANZE Dateien von 03.12. 14 UTC: wer sie per themeFilesUpsert
zurückschreibt, nimmt auch jede spätere Änderung dieser drei Dateien mit weg — Umbauten anderer Skripte immer über deren eigenes --zurueck zurücknehmen; nach einem Voll-Restore dieses Skript erneut laufen lassen.
Verträglichkeit mit den anderen Installern (Gegenlesen 03.12.): warenkorb_gratisversand.kern() blendet die französische Hülle aus (sonst täglicher Fehlalarm); warenkorb_einig.py schreibt bei fehlender
EINIG-Marke Balken/Hinweis aus seiner Quelle OHNE den FR-Umbau zurück (nur nach einem Theme-Update) — dann meldet theme_marken_wache «LX-FR-WARENKORB-0312 fehlt» und dieses Skript wird erneut gestartet.
Nicht in der Minute starten, in der der Aufseher die täglichen Warenkorb-Wächter fährt (Stempel /tmp/warenkorb_einig_<datum>.stamp, /tmp/warenkorb_versand_<datum>.stamp).

  python3 automation/fr_warenkorb_0312.py                  # Trockenlauf (liest live, schreibt nichts)
  SCHARF=1 python3 automation/fr_warenkorb_0312.py         # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/fr_warenkorb_0312.py --zurueck
  python3 automation/fr_warenkorb_0312.py --pruefen        # eine Zeile «FR-WARENKORB: …» (nur lesen)
  python3 automation/fr_warenkorb_0312.py --ablegen DIR    # schreibt Alt/Neu der Blöcke A und B für den Ruby-Liquid-Vergleich (nur lesen)
  python3 automation/fr_warenkorb_0312.py --selbsttest     # ohne Netz
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-FR-WARENKORB-0312"
DATEIEN = ["templates/cart.json", "snippets/cart-summary.liquid", "layout/theme.liquid"]
DEUTSCH = ("Lieferung", "Versand", "Rückgabe", "Rückgaberecht", "Schweizer", "Geschenkkarte", "Gratis", "nicht eingerechnet", "Du zahlst", "Aktuell", "Support auf", "Tage ", "Artikel ",
           "Zustellung", "Ware ", "Lager", "Direktversand", "ß")

# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Ketten: (deutscher Text, französischer Ersatz, Fundstelle im QUELLTEXT oder None, wenn der Text erst beim Rendern entsteht). Längere/speziellere Einträge stehen VOR den kürzeren.

MONATE = [("Jan.", "janv."), ("Feb.", "févr."), ("März", "mars"), ("Apr.", "avr."), ("Mai", "mai"), ("Juni", "juin"), ("Juli", "juil."), ("Aug.", "août"), ("Sept.", "sept."),
          ("Okt.", "oct."), ("Nov.", "nov."), ("Dez.", "déc.")]
_RUECK_DE = '30 Tage Rückgaberecht, ausser bei selbst gestalteten Artikeln: dort Ersatz bei Druckfehlern statt Rückgabe (<a href="/policies/refund-policy#selbst-gestaltete-artikel">Regeln</a>)'
_RUECK_FR = '30 jours de retour, sauf articles personnalisés : remplacement en cas d’erreur d’impression au lieu d’un retour (<a href="/fr/policies/refund-policy#selbst-gestaltete-artikel">règles</a>)'
_EDIT_DE = 'Selbst gestaltete Artikel: Ersatz bei Druckfehlern statt Rückgabe (<a href="/policies/refund-policy#selbst-gestaltete-artikel">Regeln</a>)'
_EDIT_FR = 'Articles personnalisés : remplacement en cas d’erreur d’impression au lieu d’un retour (<a href="/fr/policies/refund-policy#selbst-gestaltete-artikel">règles</a>)'

# A) Vertrauenszeilen im Warenkorb (templates/cart.json, lux_cart_trust) — vom Prüfer mit Ruby-Liquid 5.14 gegen die echten Live-Blöcke getestet (Deutsch byte-gleich)
KETTE_A = [("Lieferung voraussichtlich <strong>", "Livraison estimée du <strong>", "Lieferung voraussichtlich <strong>")]
for _de, _fr in MONATE:
    KETTE_A += [(f". {_de} – ", f" {_fr} au ", None), (f". {_de}</strong>", f" {_fr}</strong>", None)]
KETTE_A += [
    ("(aus dem Schweizer Lager", "(depuis l’entrepôt suisse", "aus dem Schweizer Lager"),
    ("(aus dem EU-Lager", "(depuis l’entrepôt de l’UE", "aus dem EU-Lager"),
    ("(Druck auf Bestellung", "(impression à la commande", "Druck auf Bestellung"),
    ("(Direktversand aus Asien", "(expédition directe depuis l’Asie", "Direktversand aus Asien"),
    (", langsamster Artikel)", ", selon l’article le plus lent)", "langsamster Artikel"),
    ("Lieferdatum steht auf jeder Produktseite", "La date de livraison figure sur chaque fiche produit", "Lieferdatum steht auf jeder Produktseite"),
    ("TWINT · Klarna · Karten · PayPal · Apple Pay", "TWINT · Klarna · cartes · PayPal · Apple Pay", "TWINT · Klarna · Karten · PayPal · Apple Pay"),
    (_RUECK_DE, _RUECK_FR, "30 Tage Rückgaberecht, ausser bei selbst gestalteten Artikeln"),
    (_EDIT_DE, _EDIT_FR, "Selbst gestaltete Artikel: Ersatz bei Druckfehlern statt Rückgabe"),
    ("30 Tage Rückgaberecht", "30 jours de retour", "30 Tage Rückgaberecht"),
    ("Schweizer Shop · Support auf Deutsch: info@luxestyle.ch", "Boutique suisse · Support : info@luxestyle.ch", "Schweizer Shop · Support auf Deutsch: info@luxestyle.ch"),
]

# B) Zeile unter der Summe (snippets/cart-summary.liquid, .lux-gratisversand) — sechs Varianten
KETTE_B = [
    ("<strong>Digitale Zustellung per E-Mail</strong> · keine Versandkosten", "<strong>Livraison numérique par e-mail</strong> · sans frais de livraison", None),
    ("<strong>Gratisversand inklusive</strong> · Geschenkkarte nicht eingerechnet", "<strong>Livraison gratuite incluse</strong> · carte cadeau non comptée", None),
    ("<strong>Gratisversand inklusive</strong> · Lieferung in der Schweiz", "<strong>Livraison gratuite incluse</strong> · livraison en Suisse", None),
    ("<strong>Gratis-Versand in der Schweiz</strong> · Ware ab Schweizer Lager", "<strong>Livraison gratuite en Suisse</strong> · articles de l’entrepôt suisse", None),
    ("Versand in der Schweiz CHF 7 · noch <strong>", "Livraison en Suisse CHF 7 · encore <strong>", None),
    ("</strong> Ware bis zum Gratisversand (ab CHF 50 nach Rabatt, Geschenkkarten zählen nicht mit)",
     "</strong> d’articles pour la livraison gratuite (dès&nbsp;CHF&nbsp;50 après rabais, les cartes cadeaux ne comptent pas)", None),
    ("</strong> bis zum Gratisversand (ab CHF 50 nach Rabatt)", "</strong> pour la livraison gratuite (dès&nbsp;CHF&nbsp;50 après rabais)", None),
]

# C) Balken oben (JavaScript, auf innerHTML des .luxe-ship-bar) — sechs Varianten
KETTE_C = [
    ("Digitale Zustellung per E-Mail", "Livraison numérique par e-mail", None),
    (" · keine Versandkosten · Du zahlst ", " · sans frais de livraison · Vous payez ", None),
    (" · Geschenkkarte nicht eingerechnet · Du zahlst ", " · carte cadeau non comptée · Vous payez ", None),
    ("Gratis-Versand gesichert", "Livraison gratuite acquise", None),
    ("Gratis-Versand in der Schweiz", "Livraison gratuite en Suisse", None),
    (" · Ware ab Schweizer Lager · Du zahlst ", " · articles de l’entrepôt suisse · Vous payez ", None),
    ("🚚 Noch <strong>", "🚚 Encore <strong>", None),
    ("</strong> Ware bis zum Gratis-Versand (ab CHF 50 nach Rabatt, Geschenkkarten zählen nicht mit)",
     "</strong> d’articles pour la livraison gratuite (dès&nbsp;CHF&nbsp;50 après rabais, les cartes cadeaux ne comptent pas)", None),
    ("</strong> bis zum Gratis-Versand (ab CHF 50 nach Rabatt)", "</strong> pour la livraison gratuite (dès&nbsp;CHF&nbsp;50 après rabais)", None),
    ("Aktuell CHF ", "Actuellement CHF ", None),
    (" Versand = ", " de frais de livraison =&nbsp;", None),
    (" · Du zahlst ", " · Vous payez ", None),
]


def _lq(x):
    """Liquid-Zeichenkette: enthält der Text doppelte Anführungszeichen, in einfache fassen (die Texte enthalten nie beides)."""
    if '"' in x and "'" in x:
        raise ValueError("Text mit beiden Anführungszeichen: " + x[:40])
    return "'" + x + "'" if '"' in x else '"' + x + '"'


def kette_liquid(kette):
    return "".join(f" | replace: {_lq(a)}, {_lq(b)}" for a, b, _ in kette)


def esc(s):
    """Der Inhalt eines JSON-Strings, wie ihn die Theme-Datei trägt (ohne die äusseren Anführungszeichen)."""
    return json.dumps(s, ensure_ascii=False)[1:-1]


def json_teil(raw):
    """Shopify-JSON-Vorlagen beginnen oft mit einem /* … */-Kopf (automatisch erzeugt) — vor dem Parsen abziehen."""
    return json.loads(re.sub(r"^\s*(?:/\*.*?\*/\s*)+", "", raw, count=1, flags=re.S))


KOMMENTAR = ("{%- comment -%} " + MARKER + " (03.12.2026, Landeseiten-QA B11): auf /fr die sichtbaren Wortgruppen französisch, sonst die Erfassung unverändert; "
             "die deutschen Zeilen darunter bleiben unangetastet. {%- endcomment -%}")

# ---- A: templates/cart.json ------------------------------------------------------------------------------------------------------------------------------------------------
A_KOPF = KOMMENTAR + "{%- capture lx_fr_cart_trust -%}"
A_FUSS = ("{%- endcapture -%}{%- if request.locale.iso_code == 'fr' -%}{{ lx_fr_cart_trust" + kette_liquid(KETTE_A) +
          " }}{%- else -%}{{ lx_fr_cart_trust }}{%- endif -%}")
A_BLOCKMARKE = "LUX-WARENKORB-EINIG"


def a_einstellung(raw):
    j = json_teil(raw)
    try:
        s = j["sections"]["lux_cart_trust"]["settings"]
        w = s["custom_liquid"]
    except KeyError as e:
        raise ValueError(f"Abschnitt lux_cart_trust/custom_liquid nicht gefunden ({e})")
    if not isinstance(w, str) or A_BLOCKMARKE not in w:
        raise ValueError(f"custom_liquid trägt die Marke {A_BLOCKMARKE} nicht")
    return w


def a_patchen(raw):
    alt = a_einstellung(raw)
    if MARKER in alt:
        if not (alt.startswith(A_KOPF) and alt.endswith(A_FUSS)):
            raise ValueError("A: Marker vorhanden, aber die Umhüllung hat nicht die erwartete Form — Datei prüfen")
        return raw, None
    if "lx_fr_cart_trust" in alt:
        raise ValueError("A: lx_fr_cart_trust kommt ohne Marker vor — Datei prüfen")
    if raw.count(esc(alt)) != 1:
        raise ValueError(f"A: Block-Text steht {raw.count(esc(alt))}× statt 1× in der Rohdatei (andere JSON-Schreibweise?)")
    neu = raw.replace(esc(alt), esc(A_KOPF + alt + A_FUSS), 1)
    json_teil(neu)
    return neu, "Vertrauenszeilen im Warenkorb auf /fr französisch (deutsche Ausgabe unverändert)"


def a_entpatchen(raw):
    alt = a_einstellung(raw)
    if MARKER not in alt:
        return raw, None
    if not (alt.startswith(A_KOPF) and alt.endswith(A_FUSS)):
        raise ValueError("A: Rückweg abgebrochen — Umhüllung nicht genau in der erwarteten Form")
    inner = alt[len(A_KOPF):-len(A_FUSS)]
    if raw.count(esc(alt)) != 1:
        raise ValueError("A: Block-Text nicht genau einmal in der Rohdatei — Rückweg abgebrochen")
    neu = raw.replace(esc(alt), esc(inner), 1)
    json_teil(neu)
    return neu, "Vertrauenszeilen im Warenkorb wieder nur deutsch"


# ---- B: snippets/cart-summary.liquid ---------------------------------------------------------------------------------------------------------------------------------------
B_START = '<div class="cart-totals__item lux-gratisversand cart-primary-typography" role="status"'
B_ENDE = "\n        {%- endif -%}\n      </div>"
B_KOPF = KOMMENTAR + "{%- capture lx_fr_gv -%}"
B_FUSS = ("{%- endcapture -%}{%- if request.locale.iso_code == 'fr' -%}{{ lx_fr_gv" + kette_liquid(KETTE_B) + " }}{%- else -%}{{ lx_fr_gv }}{%- endif -%}")


def b_bereich(raw):
    """(start, ende, text): der Block .lux-gratisversand vom <div> bis zum schliessenden </div> — genau einmal, sonst ValueError."""
    if raw.count(B_START) != 1:
        raise ValueError(f"B: Blockanfang steht {raw.count(B_START)}× statt 1×")
    i = raw.index(B_START)
    if raw[i:].count(B_ENDE) != 1:
        raise ValueError(f"B: Blockende steht {raw[i:].count(B_ENDE)}× statt 1× hinter dem Anfang")
    j = raw.index(B_ENDE, i) + len(B_ENDE)
    return i, j, raw[i:j]


def b_patchen(raw):
    if MARKER in raw:
        k = raw.index(B_KOPF) if B_KOPF in raw else -1
        if k < 0 or raw.count(B_KOPF) != 1 or raw.count(B_FUSS) != 1 or raw.index(B_FUSS) < k:
            raise ValueError("B: Marker vorhanden, aber die Umhüllung hat nicht die erwartete Form — Datei prüfen")
        return raw, None
    if "lx_fr_gv" in raw:
        raise ValueError("B: lx_fr_gv kommt ohne Marker vor — Datei prüfen")
    i, j, text = b_bereich(raw)
    return raw[:i] + B_KOPF + text + B_FUSS + raw[j:], "Versandzeile unter der Summe auf /fr französisch (deutsche Ausgabe unverändert)"


def b_entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    if raw.count(B_KOPF) != 1 or raw.count(B_FUSS) != 1:
        raise ValueError("B: Rückweg abgebrochen — Umhüllung nicht genau einmal in der erwarteten Form")
    k, f = raw.index(B_KOPF), raw.index(B_FUSS)
    if f < k:
        raise ValueError("B: Rückweg abgebrochen — Fuss steht vor dem Kopf")
    return raw[:k] + raw[k + len(B_KOPF):f] + raw[f + len(B_FUSS):], "Versandzeile unter der Summe wieder nur deutsch"


# ---- C: layout/theme.liquid -------------------------------------------------------------------------------------------------------------------------------------------------
C_ANKER = "    return p;};\n})();\n</script>"
C_BEGINN = "{% if request.locale.iso_code == 'fr' %}"
C_ENDE = "{% endif %}"


def js_str(x):
    """JavaScript-Zeichenkette in einfachen Anführungszeichen."""
    return "'" + x.replace("\\", "\\\\").replace("'", "\\'") + "'"


C_JS = ("<script>/* " + MARKER + " (03.12.2026, Landeseiten-QA B11): der Gratis-Versand-Balken (.luxe-ship-bar) entsteht im Skript davor auf Deutsch; auf /fr wird jeder neu eingefügte\n"
        "   Balken hier übersetzt — der MutationObserver-Rückruf läuft vor dem ersten Zeichnen (kein Aufblitzen). Nur Wortgruppen, nie Zahlen, Schwelle oder Rechenweg. */\n"
        "(function(){\n"
        "  var T=[\n" + ",\n".join("    [" + js_str(a) + "," + js_str(b) + "]" for a, b, _ in KETTE_C) + "\n  ];\n"
        "  function tr(el){\n"
        "    if(!el||el.nodeType!==1||el.getAttribute('data-lxfr'))return;\n"
        "    var h=el.innerHTML,n=h;\n"
        "    for(var i=0;i<T.length;i++){if(n.indexOf(T[i][0])>-1)n=n.split(T[i][0]).join(T[i][1]);}\n"
        "    el.setAttribute('data-lxfr','1');\n"
        "    if(n!==h)el.innerHTML=n;\n"
        "  }\n"
        "  function scan(w){\n"
        "    if(!w||w.nodeType!==1)return;\n"
        "    if(w.classList&&w.classList.contains('luxe-ship-bar')){tr(w);return;}\n"
        "    if(w.querySelectorAll){var l=w.querySelectorAll('.luxe-ship-bar');for(var i=0;i<l.length;i++)tr(l[i]);}\n"
        "  }\n"
        "  new MutationObserver(function(ms){\n"
        "    for(var i=0;i<ms.length;i++){\n"
        "      var a=ms[i].addedNodes;\n"
        "      for(var j=0;j<a.length;j++)scan(a[j]);\n"
        "    }\n"
        "  }).observe(document.documentElement,{childList:true,subtree:true});\n"
        "  scan(document.documentElement);\n"
        "})();\n"
        "</script>")
C_BLOCK = C_BEGINN + C_JS + C_ENDE


def c_patchen(raw):
    if MARKER in raw:
        if raw.count(C_BLOCK) != 1:
            raise ValueError("C: Marker vorhanden, aber der Skriptblock hat nicht die erwartete Form — Datei prüfen")
        return raw, None
    if raw.count(C_ANKER) != 1:
        raise ValueError(f"C: Anker (Ende des Balken-Skripts) steht {raw.count(C_ANKER)}× statt 1×")
    return raw.replace(C_ANKER, C_ANKER + C_BLOCK, 1), "Gratis-Versand-Balken auf /fr französisch (deutsche Ausgabe unverändert)"


def c_entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    if raw.count(C_BLOCK) != 1 or raw.count(C_ANKER + C_BLOCK) != 1:
        raise ValueError("C: Rückweg abgebrochen — Skriptblock nicht genau einmal in der erwarteten Form")
    return raw.replace(C_ANKER + C_BLOCK, C_ANKER, 1), "Gratis-Versand-Balken wieder nur deutsch"


def _deutsche_reste(rest):
    return [w for w in DEUTSCH if w in rest]


def b_quelle_rest(text):
    """Deutsche Reste der <span>-Texte eines Hinweis-Blocks (warenkorb_gratisversand.BLOCK oder der Live-Bereich) nach der Kette B, {{ … }} gestrichen. Leer = alles übersetzt."""
    aus = []
    for sp in re.findall(r"<span>(.*?)</span>", text, flags=re.S):
        rest = re.sub(r"\{\{.*?\}\}", "", sp)
        for a, b, _ in KETTE_B:
            rest = rest.replace(a, b)
        aus += [f"«{w}» in «{re.sub(r'<[^>]+>', '', sp)[:40]}»" for w in _deutsche_reste(rest)]
    return aus


C_VON = "el.className='luxe-ship-bar';"
C_BIS = "anchors[0].parentNode.insertBefore(el,anchors[0]);"
C_STICHWORTE = re.compile(r"Versand|Gratis|Noch|Aktuell|zahlst|Zustellung|Geschenk|Ware")


def c_quelle_stuecke(js):
    """Die Textstücke des Balkens (JavaScript-Zeichenketten mit Stichwort) zwischen Balkenanfang und dem Einsetzen; ValueError, wenn die Grenzen nicht genau einmal vorkommen."""
    if js.count(C_VON) != 1 or js.count(C_BIS) != 1:
        raise ValueError(f"C: Balken-Grenzen stehen {js.count(C_VON)}×/{js.count(C_BIS)}× statt 1×/1×")
    teil = js[js.index(C_VON):js.index(C_BIS)]
    return [x for x in re.findall(r"'([^'\n]*)'", teil) if C_STICHWORTE.search(x)]


def c_quelle_rest(js):
    """Deutsche Reste der Balken-Textstücke (warenkorb_einig.JS_NEU oder die Live-Datei) nach der Kette C. Leer = alles übersetzt."""
    aus = []
    for x in c_quelle_stuecke(js):
        rest = x
        for a, b, _ in KETTE_C:
            rest = rest.replace(a, b)
        aus += [f"«{w}» in «{x[:40]}»" for w in _deutsche_reste(rest)]
    return aus


PATCHER = {"templates/cart.json": (a_patchen, a_entpatchen), "snippets/cart-summary.liquid": (b_patchen, b_entpatchen), "layout/theme.liquid": (c_patchen, c_entpatchen)}


def sicherung(datei):
    return os.path.join(REPO, "theme_backup", datei.replace("/", "__") + ".vor-fr-warenkorb-0312")


# ---- Selbsttest -----------------------------------------------------------------------------------------------------------------------------------------------------------------

B_BEISPIEL = (
    "{%- assign lux_alle_chlager = true -%}\n"
    "      {%- for lux_ci in cart.items -%}{%- unless lux_ci.product.tags contains 'profil-ch-lager' -%}{%- assign lux_alle_chlager = false -%}{%- break -%}{%- endunless -%}{%- endfor -%}\n"
    "      " + B_START + "{% if lux_alle_chlager %} data-lux-alle-chlager=\"1\"{% endif %} style=\"font-size:0.92em;\">\n"
    "        {%- if cart.requires_shipping == false -%}\n"
    "          <span>📧 <strong>Digitale Zustellung per E-Mail</strong> · keine Versandkosten</span>\n"
    "        {%- elsif lux_dig > 0 -%}\n"
    "          {%- if lux_dtot >= 5000 -%}\n"
    "            <span>🚚 <strong>Gratisversand inklusive</strong> · Geschenkkarte nicht eingerechnet</span>\n"
    "          {%- else -%}\n"
    "            <span>🚚 Versand in der Schweiz CHF 7 · noch <strong>{{ 5000 | minus: lux_dtot | money }}</strong> Ware bis zum Gratisversand (ab CHF 50 nach Rabatt, Geschenkkarten zählen nicht mit)</span>\n"
    "          {%- endif -%}\n"
    "        {%- elsif lux_alle_chlager -%}\n"
    "          <span>🚚 <strong>Gratis-Versand in der Schweiz</strong> · Ware ab Schweizer Lager</span>\n"
    "        {%- elsif cart.total_price >= 5000 -%}\n"
    "          <span>🚚 <strong>Gratisversand inklusive</strong> · Lieferung in der Schweiz</span>\n"
    "        {%- else -%}\n"
    "          <span>🚚 Versand in der Schweiz CHF 7 · noch <strong>{{ lux_gv_rest | money }}</strong> bis zum Gratisversand (ab CHF 50 nach Rabatt)</span>\n"
    "        {%- endif -%}\n"
    "      </div>\n"
    "    {%- endunless -%}\n  </div>\n</div>\n")

A_BEISPIEL = ("<div style=\"max-width:1200px\"><ul>{%- comment -%} LUX-WARENKORB-EINIG (09.10.2026) {%- endcomment -%}\n"
              "<li>📦&nbsp;Lieferung voraussichtlich <strong>{{ d_from | date: '%-d' }}. {{ months[mf] }} – {{ d_to | date: '%-d' }}. {{ months[mt] }}</strong> ({{ lux_lager }}{% if cart.item_count > 1 %}, langsamster Artikel{% endif %})</li>\n"
              "{%- assign lux_lager = 'aus dem Schweizer Lager' -%}{%- assign lux_lager = 'aus dem EU-Lager' -%}{%- assign lux_lager = 'Druck auf Bestellung' -%}{%- assign lux_lager = 'Direktversand aus Asien' -%}\n"
              "<li>📦&nbsp;Lieferdatum steht auf jeder Produktseite</li><li>💳&nbsp;TWINT · Klarna · Karten · PayPal · Apple Pay</li>\n"
              "{%- if lux_editor_n == 0 -%}<li>↩️&nbsp;30 Tage Rückgaberecht</li>{%- elsif lux_editor_n == cart.items.size -%}<li>✔️&nbsp;" + _EDIT_DE + "</li>"
              "{%- else -%}<li>↩️&nbsp;" + _RUECK_DE + "</li>{%- endif -%}\n"
              "<li>🇨🇭&nbsp;Schweizer Shop · Support auf Deutsch: info@luxestyle.ch</li></ul></div>")

C_BEISPIEL = ("<style>.luxe-ship-bar{margin:10px 0}</style>\n<script>\n(function(){\n  var _f=window.fetch;window.fetch=function(){var p=_f.apply(this,arguments);\n"
              "    try{var u=String(arguments[0]);if(u.indexOf('/cart/')>-1){p.then(function(){setTimeout(refresh,350)});}}catch(e){}\n"
              "    return p;};\n})();\n</script>\n\n  <script>\n  (function(){ var M={}; })();\n  </script>\n")

BALKEN_BEISPIELE = [  # (deutsches innerHTML des Balkens, erwartetes französisches innerHTML)
    ('📧 <strong>Digitale Zustellung per E-Mail</strong> · keine Versandkosten · Du zahlst <strong>CHF 12.90</strong>',
     '📧 <strong>Livraison numérique par e-mail</strong> · sans frais de livraison · Vous payez <strong>CHF 12.90</strong>'),
    ('🎉 <strong>Gratis-Versand gesichert</strong> · Geschenkkarte nicht eingerechnet · Du zahlst <strong>CHF 79.00</strong>',
     '🎉 <strong>Livraison gratuite acquise</strong> · carte cadeau non comptée · Vous payez <strong>CHF 79.00</strong>'),
    ('🚚 Noch <strong>CHF 12.40</strong> Ware bis zum Gratis-Versand (ab CHF 50 nach Rabatt, Geschenkkarten zählen nicht mit)<div class="track"><div class="fill" style="width:10%"></div></div>'
     '<div style="margin-top:6px;color:#5b5346">Aktuell CHF 60.00 + CHF 7.00 Versand = <strong style="color:#2b2b2b">CHF 67.00</strong></div>',
     '🚚 Encore <strong>CHF 12.40</strong> d’articles pour la livraison gratuite (dès&nbsp;CHF&nbsp;50 après rabais, les cartes cadeaux ne comptent pas)<div class="track"><div class="fill" style="width:10%"></div></div>'
     '<div style="margin-top:6px;color:#5b5346">Actuellement CHF 60.00 + CHF 7.00 de frais de livraison =&nbsp;<strong style="color:#2b2b2b">CHF 67.00</strong></div>'),
    ('🎉 <strong>Gratis-Versand in der Schweiz</strong> · Ware ab Schweizer Lager · Du zahlst <strong>CHF 22.90</strong>',
     '🎉 <strong>Livraison gratuite en Suisse</strong> · articles de l’entrepôt suisse · Vous payez <strong>CHF 22.90</strong>'),
    ('🎉 <strong>Gratis-Versand gesichert</strong> · Du zahlst <strong>CHF 59.90</strong>', '🎉 <strong>Livraison gratuite acquise</strong> · Vous payez <strong>CHF 59.90</strong>'),
    ('🚚 Noch <strong>CHF 26.10</strong> bis zum Gratis-Versand (ab CHF 50 nach Rabatt)<div class="track"><div class="fill" style="width:47%"></div></div>'
     '<div style="margin-top:6px;color:#5b5346">Aktuell CHF 23.90 + CHF 7.00 Versand = <strong style="color:#2b2b2b">CHF 30.90</strong></div>',
     '🚚 Encore <strong>CHF 26.10</strong> pour la livraison gratuite (dès&nbsp;CHF&nbsp;50 après rabais)<div class="track"><div class="fill" style="width:47%"></div></div>'
     '<div style="margin-top:6px;color:#5b5346">Actuellement CHF 23.90 + CHF 7.00 de frais de livraison =&nbsp;<strong style="color:#2b2b2b">CHF 30.90</strong></div>'),
]

NODE_PROBE = r"""
const src = process.argv[1]; const faelle = JSON.parse(process.argv[2]);
let cb = null, ziel = null, opt = null;
const el0 = (html, marke) => ({ nodeType: 1, _a: marke ? { 'data-lxfr': '1' } : {}, innerHTML: html, classList: { contains: (c) => c === 'luxe-ship-bar' }, getAttribute(k) { return this._a[k] || null; }, setAttribute(k, v) { this._a[k] = v; } });
const vorhanden = el0(faelle[0][0]);   // schon beim Start im DOM
global.MutationObserver = function (f) { cb = f; this.observe = function (z, o) { ziel = z; opt = o; }; };
const wurzel = { nodeType: 1, classList: { contains: () => false }, querySelectorAll: (s) => (s === '.luxe-ship-bar' ? [vorhanden] : []) };
global.document = { documentElement: wurzel };
new Function(src)();
const aus = [];
aus.push(['start', vorhanden.innerHTML, vorhanden._a['data-lxfr'] || null, ziel === wurzel, JSON.stringify(opt)]);
for (const [de] of faelle) {
  const el = el0(de);
  cb([{ addedNodes: [el] }]);
  const erst = el.innerHTML; cb([{ addedNodes: [el] }]);   // zweiter Durchlauf darf nichts mehr ändern
  aus.push([erst, el.innerHTML, el._a['data-lxfr'] || null]);
}
const gesetzt = el0('Noch Versand', true); cb([{ addedNodes: [gesetzt] }]);          // Marke schon gesetzt → unberührt
const kind = el0(faelle[faelle.length - 1][0]);
const behaelter = { nodeType: 1, classList: { contains: () => false }, querySelectorAll: (s) => (s === '.luxe-ship-bar' ? [kind] : []) };
cb([{ addedNodes: [behaelter, { nodeType: 3 }, null] }]);                              // Balken im neu eingefügten Behälter, Textknoten/null stören nicht
const fremd = { nodeType: 1, _a: {}, innerHTML: 'Noch Versand', classList: { contains: () => false }, querySelectorAll: () => [], getAttribute() { return null; }, setAttribute() {} };
cb([{ addedNodes: [fremd] }]);
aus.push(['rest', gesetzt.innerHTML, kind.innerHTML, fremd.innerHTML]);
console.log(JSON.stringify(aus));
"""


def _node():
    for k in ("/opt/node22/bin/node", shutil.which("node") or ""):
        if k and os.path.exists(k):
            return k
    return None


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:110]!r} ≠ {str(soll)[:110]!r}")

    def wirft(name, fn):
        n[0] += 1
        try:
            fn()
        except ValueError:
            return
        f.append(f"{name}: hätte ValueError werfen müssen")
    # ---- A
    roh_a = '/*\n * IMPORTANT: auto-generated\n */\n' + json.dumps({"sections": {"cart-section": {"type": "main-cart"}, "lux_cart_trust": {"type": "custom-liquid", "settings": {"custom_liquid": A_BEISPIEL}}},
                                                                  "order": ["cart-section", "lux_cart_trust"]}, ensure_ascii=False)
    neu_a, meld_a = a_patchen(roh_a)
    gleich("A Meldung", bool(meld_a), True)
    gleich("A Kommentarkopf bleibt", neu_a.startswith("/*\n * IMPORTANT"), True)
    gleich("A JSON gültig", bool(json_teil(neu_a)), True)
    gleich("A Rückweg = Original", a_entpatchen(neu_a)[0], roh_a)
    gleich("A zweiter Lauf = nichts", a_patchen(neu_a)[1], None)
    gleich("A Rückweg ohne Marker = nichts", a_entpatchen(roh_a)[1], None)
    w = a_einstellung(neu_a)
    gleich("A Marker genau einmal", w.count(MARKER), 1)
    gleich("A der alte Block steht unverändert in der Umhüllung", A_BEISPIEL in w, True)
    gleich("A capture/endcapture je einmal", (w.count("capture lx_fr_cart_trust"), w.count("endcapture")), (1, 1))
    gleich("A fr-Zweig nur bei Sprache fr", "request.locale.iso_code == 'fr'" in w and w.count("{%- else -%}{{ lx_fr_cart_trust }}{%- endif -%}") == 1, True)
    gleich("A Block-Marke der Wächter bleibt", A_BLOCKMARKE in w, True)
    wirft("A Abschnitt fehlt", lambda: a_patchen('{"sections":{"x":{}}}'))
    wirft("A Marke fehlt", lambda: a_patchen(roh_a.replace(A_BLOCKMARKE, "ANDERE-MARKE")))
    wirft("A Marker ohne Umhüllung", lambda: a_patchen(roh_a.replace("LUX-WARENKORB-EINIG (09.10.2026)", "LUX-WARENKORB-EINIG " + MARKER)))
    wirft("A Rückweg: Umhüllung beschädigt", lambda: a_entpatchen(neu_a.replace("{%- endcapture -%}", "{%- endcapture  -%}")))
    # ---- B
    roh_b = "...\n    {%- unless cart == empty -%}\n      " + B_BEISPIEL
    roh_b = roh_b.replace("      " + B_START, "      " + B_START)  # Einrückung wie live
    neu_b, meld_b = b_patchen(roh_b)
    gleich("B Meldung", bool(meld_b), True)
    gleich("B Rückweg = Original", b_entpatchen(neu_b)[0], roh_b)
    gleich("B zweiter Lauf = nichts", b_patchen(neu_b)[1], None)
    gleich("B Rückweg ohne Marker = nichts", b_entpatchen(roh_b)[1], None)
    gleich("B Marker genau einmal, capture/endcapture je einmal", (neu_b.count(MARKER), neu_b.count("capture lx_fr_gv"), neu_b.count("endcapture")), (1, 1, 1))
    gleich("B die Zeilen nach dem Block bleiben", neu_b.endswith("\n    {%- endunless -%}\n  </div>\n</div>\n"), True)
    i, j, text = b_bereich(roh_b)
    gleich("B der Block steht unverändert in der Umhüllung", B_KOPF + text + B_FUSS in neu_b, True)
    gleich("B Block beginnt mit dem <div> und endet mit </div>", (text.startswith("<div"), text.endswith("</div>")), (True, True))
    wirft("B Blockanfang fehlt", lambda: b_patchen(roh_b.replace("lux-gratisversand", "lux-anderes")))
    wirft("B Blockanfang doppelt", lambda: b_patchen(roh_b + roh_b))
    wirft("B Marker ohne Umhüllung", lambda: b_patchen(roh_b.replace("{%- unless cart == empty -%}", "{%- unless cart == empty -%} " + MARKER)))
    wirft("B Rückweg: Umhüllung beschädigt", lambda: b_entpatchen(neu_b.replace("{%- endcapture -%}", "{%- endcapture  -%}")))
    # jede deutsche Variante des Blocks trifft eine Regel der Kette (sonst bliebe Deutsch stehen)
    sichtbar = re.findall(r"<span>(.*?)</span>", B_BEISPIEL, flags=re.S)
    for s in sichtbar:
        rest = s
        for a, b, _ in KETTE_B:
            rest = rest.replace(a, b)
        gleich("B Variante vollständig übersetzt: " + s[:40], [w2 for w2 in DEUTSCH if w2 in re.sub(r"\{\{.*?\}\}", "", rest)], [])
    # ---- C
    neu_c, meld_c = c_patchen(C_BEISPIEL)
    gleich("C Meldung", bool(meld_c), True)
    gleich("C Rückweg = Original", c_entpatchen(neu_c)[0], C_BEISPIEL)
    gleich("C zweiter Lauf = nichts", c_patchen(neu_c)[1], None)
    gleich("C Rückweg ohne Marker = nichts", c_entpatchen(C_BEISPIEL)[1], None)
    gleich("C Marker einmal, Block einmal", (neu_c.count(MARKER), neu_c.count(C_BLOCK)), (1, 1))
    gleich("C nur ein Zeichenblock wird eingefügt (Rest unverändert)", neu_c.replace(C_BLOCK, "") == C_BEISPIEL, True)
    gleich("C auf Deutsch kein einziges zusätzliches Zeichen: der Block liegt komplett in {% if fr %}…{% endif %}", C_BLOCK.startswith(C_BEGINN) and C_BLOCK.endswith(C_ENDE) and C_BLOCK.count("{% if") == 1 and C_BLOCK.count("{% endif %}") == 1, True)
    gleich("C kein Liquid-Auslöser im JavaScript ({{ {% }} %})", any(t in C_JS for t in ("{{", "{%", "%}", "}}")), False)
    gleich("C Klammern ausgewogen", (C_JS.count("("), C_JS.count("{"), C_JS.count("[")) == (C_JS.count(")"), C_JS.count("}"), C_JS.count("]")), True)
    wirft("C Anker fehlt", lambda: c_patchen("<script>\n(function(){})();\n</script>"))
    wirft("C Anker doppelt", lambda: c_patchen(C_BEISPIEL + C_BEISPIEL))
    wirft("C Marker ohne Block", lambda: c_patchen(C_BEISPIEL + "<!-- " + MARKER + " -->"))
    wirft("C Rückweg: Block beschädigt", lambda: c_entpatchen(neu_c.replace("data-lxfr", "data-lxfx")))
    # ---- Ersätze
    alle_fr = " ".join(b for k in (KETTE_A, KETTE_B, KETTE_C) for _, b, _ in k)
    gleich("kein deutsches Wort / kein Eszett in den französischen Ersätzen", [w2 for w2 in DEUTSCH + ("Du ", "Karten ", "Rabatt") if w2 in alle_fr.replace("Karten · PayPal", "")], [])
    gleich("«vous», nie «tu/ton» im Balken", any(x in " ".join(b for _, b, _ in KETTE_C) for x in (" tu ", " ton ", " ta ", "Tu ")), False)
    gleich("Links im FR-Text bekommen /fr/", all("/fr/" in b for a, b, _ in KETTE_A if "href=" in b), True)
    gleich("Keine neue Zusage: kein «avant Noël», «garanti», «gratuit» ohne Schwelle in A", any(x in " ".join(b for _, b, _ in KETTE_A) for x in ("avant Noël", "garanti", "gratuite")), False)
    gleich("Schwelle CHF 50 und CHF 7 unverändert in B und C", all(("CHF 50" in a) == ("CHF 50" in b.replace("&nbsp;", " ")) and ("CHF 7" in a) == ("CHF 7" in b.replace("&nbsp;", " ")) for k in (KETTE_B, KETTE_C) for a, b, _ in k), True)
    gleich("Monatskürzel: 12 Monate × 2 Formen", len([1 for a, b, q in KETTE_A if q is None]), 24)
    gleich("jede Quelltext-Fundstelle der Kette A steht im Beispielblock", [q for _, _, q in KETTE_A if q and q not in A_BEISPIEL], [])
    # ---- Hülle: exakte Form (Gegenlesen 03.12.: Mutanten wie «!= 'fr'», leerer else-Zweig, falscher capture-Name überlebten)
    for nm, kopf, fuss, var in (("A", A_KOPF, A_FUSS, "lx_fr_cart_trust"), ("B", B_KOPF, B_FUSS, "lx_fr_gv")):
        gleich(f"{nm}: capture-Name = Ausgabename (je einmal im fr- und im deutschen Zweig)", (re.findall(r"capture (\w+)", kopf), fuss.count("{{ " + var + " | replace"), fuss.count("{%- else -%}{{ " + var + " }}{%- endif -%}")), ([var], 1, 1))
        gleich(f"{nm}: fr-Bedingung genau einmal und exakt", fuss.count("request.locale.iso_code == 'fr'"), 1)
        gleich(f"{nm}: Fuss beginnt mit endcapture + fr-Bedingung und endet auf dem deutschen Zweig", (fuss.startswith("{%- endcapture -%}{%- if request.locale.iso_code == 'fr' -%}{{ " + var), fuss.endswith("{%- else -%}{{ " + var + " }}{%- endif -%}")), (True, True))
    gleich("C: Block beginnt exakt mit der fr-Bedingung und endet mit endif", (C_BEGINN, C_ENDE), ("{% if request.locale.iso_code == 'fr' %}", "{% endif %}"))
    gleich("C: Beobachter auf documentElement, Anfangsdurchlauf, Marke data-lxfr", ("observe(document.documentElement,{childList:true,subtree:true})" in C_JS, "scan(document.documentElement);" in C_JS, "getAttribute('data-lxfr')" in C_JS), (True, True, True))
    # Kette A gegen die gerenderte deutsche Ausgabe des Vertrauensblocks (Datumszeilen entstehen erst beim Rendern)
    a_gerendert = ("<li>📦&nbsp;Lieferung voraussichtlich <strong>18. Dez. – 5. Jan.</strong> (Direktversand aus Asien, langsamster Artikel)</li>"
                   "<li>📦&nbsp;Lieferung voraussichtlich <strong>3. Feb. – 20. März</strong> (aus dem Schweizer Lager)</li><li>📦&nbsp;Lieferung voraussichtlich <strong>4. Apr. – 7. Mai</strong> (aus dem EU-Lager)</li>"
                   "<li>📦&nbsp;Lieferung voraussichtlich <strong>1. Juni – 9. Juli</strong> (Druck auf Bestellung)</li><li>📦&nbsp;Lieferung voraussichtlich <strong>2. Aug. – 8. Sept.</strong> (Direktversand aus Asien)</li>"
                   "<li>📦&nbsp;Lieferung voraussichtlich <strong>5. Okt. – 6. Nov.</strong> (Direktversand aus Asien)</li><li>📦&nbsp;Lieferdatum steht auf jeder Produktseite</li>"
                   "<li>💳&nbsp;TWINT · Klarna · Karten · PayPal · Apple Pay</li><li>↩️&nbsp;30 Tage Rückgaberecht</li><li>↩️&nbsp;" + _RUECK_DE + "</li><li>✔️&nbsp;" + _EDIT_DE + "</li>"
                   "<li>🇨🇭&nbsp;Schweizer Shop · Support auf Deutsch: info@luxestyle.ch</li>")
    rest_a = a_gerendert
    for a_, b_, _ in KETTE_A:
        rest_a = rest_a.replace(a_, b_)
    gleich("Kette A: gerenderte deutsche Ausgabe vollständig übersetzt (kein deutsches Wort, kein deutsches Monatskürzel)", [w2 for w2 in DEUTSCH + ("Dez.", "Jan.", "Feb.", "März", "Apr.", "Juni", "Juli", "Aug.", "Sept.", "Okt.", "Nov.", "Direktversand", "Karten", "Lieferdatum", "Produktseite", "Druckfehler", "Selbst gestaltete", "Regeln", "auf Deutsch") if w2 in rest_a], [])
    gleich("Kette A: Datumszeile korrekt", "<strong>18 déc. au 5 janv.</strong> (expédition directe depuis l’Asie, selon l’article le plus lent)" in rest_a, True)
    # ---- Kanonische Quellen der deutschen Texte (Gegenlesen 03.12.): ändert dort jemand den Wortlaut, fällt es hier auf — sonst stünde auf /fr wieder Deutsch
    try:
        import warenkorb_gratisversand as _wg
        gleich("Quelle warenkorb_gratisversand.BLOCK: sechs Textvarianten", len(re.findall(r"<span>(.*?)</span>", _wg.BLOCK, flags=re.S)), 6)
        gleich("Quelle warenkorb_gratisversand.BLOCK vollständig übersetzt", b_quelle_rest(_wg.BLOCK), [])
    except ImportError:
        print("Hinweis: warenkorb_gratisversand nicht importierbar — Quellprüfung B übersprungen")
    try:
        import warenkorb_einig as _we
        gleich("Quelle warenkorb_einig.JS_NEU: Textstücke des Balkens gefunden", len(c_quelle_stuecke(_we.JS_NEU)) >= 10, True)
        gleich("Quelle warenkorb_einig.JS_NEU vollständig übersetzt", c_quelle_rest(_we.JS_NEU), [])
    except (ImportError, ValueError) as e:
        print("Hinweis: warenkorb_einig nicht importierbar/auswertbar — Quellprüfung C übersprungen:", e)
    # ---- Das echte JavaScript in Node: Anfangsdurchlauf, Beobachter-Ziel, alle sechs Varianten, zweiter Durchlauf, Marke, Behälter, fremde Elemente
    node = _node()
    if node:
        js = C_JS[len("<script>"):-len("</script>")]
        r = subprocess.run([node, "-e", NODE_PROBE, js, json.dumps(BALKEN_BEISPIELE, ensure_ascii=False)], capture_output=True, text=True, timeout=60)
        gleich("Node läuft", r.returncode, 0)
        if r.returncode == 0:
            aus = json.loads(r.stdout)
            gleich("Beobachter: Bestand beim Start übersetzt + Marke, Ziel = documentElement, childList+subtree", (aus[0][1], aus[0][2], aus[0][3], aus[0][4]), (BALKEN_BEISPIELE[0][1], "1", True, '{"childList":true,"subtree":true}'))
            for k, (de, fr) in enumerate(BALKEN_BEISPIELE):
                gleich(f"Balkenvariante {k + 1} französisch", aus[k + 1][0], fr)
                gleich(f"Balkenvariante {k + 1} zweiter Durchlauf ändert nichts, Marke gesetzt", (aus[k + 1][1], aus[k + 1][2]), (fr, "1"))
                gleich(f"Balkenvariante {k + 1} ohne deutsche Wörter", [w2 for w2 in DEUTSCH if w2 in aus[k + 1][0]], [])
            gleich("Marke schon gesetzt → unberührt", aus[-1][1], "Noch Versand")
            gleich("Balken in neu eingefügtem Behälter wird übersetzt (Textknoten und null stören nicht)", aus[-1][2], BALKEN_BEISPIELE[-1][1])
            gleich("fremdes Element bleibt unberührt", aus[-1][3], "Noch Versand")
        else:
            f.append("Node-Fehler: " + r.stderr[:200])
    else:
        print("Hinweis: node nicht gefunden — JavaScript-Probe übersprungen")
    # ---- main() gegen ein Attrappen-Theme: Sicherungen, md5-Fenster, Alles-oder-nichts, Rückweg
    import contextlib
    import hashlib
    import io
    import tempfile
    import types

    def md5(x):
        return hashlib.md5(x.encode("utf-8")).hexdigest()

    def attrappe(daten, scharf, argv, md5_wechsel_bei=None):
        store, sw, zaehler = dict(daten), [], [0]

        def _lesen(th, namen):
            zaehler[0] += 1
            return {d: (store[d], "geaendert" if md5_wechsel_bei == zaehler[0] else md5(store[d])) for d in namen}

        def _schreiben(th, d, inhalt):
            store[d] = inhalt
            sw.append(d)
        g = globals()
        alt = (g["lesen"], g["schreiben"], g["REPO"], time.sleep, sys.modules.get("main_theme"), os.environ.get("SCHARF"))
        tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(tmp, "theme_backup"))
        try:
            g["lesen"], g["schreiben"], g["REPO"] = _lesen, _schreiben, tmp
            time.sleep = lambda s: None
            sys.modules["main_theme"] = types.SimpleNamespace(gid=lambda frisch=False: "gid://shopify/OnlineStoreTheme/1")
            os.environ["SCHARF"] = "1" if scharf else "0"
            with contextlib.redirect_stdout(io.StringIO()):
                rc = main(argv)
        finally:
            g["lesen"], g["schreiben"], g["REPO"] = alt[0], alt[1], alt[2]
            time.sleep = alt[3]
            if alt[4] is None:
                sys.modules.pop("main_theme", None)
            else:
                sys.modules["main_theme"] = alt[4]
            if alt[5] is None:
                os.environ.pop("SCHARF", None)
            else:
                os.environ["SCHARF"] = alt[5]
        return rc, store, sw, tmp
    daten = {"templates/cart.json": roh_a, "snippets/cart-summary.liquid": roh_b, "layout/theme.liquid": C_BEISPIEL}
    rc, st, sw, tmp = attrappe(daten, False, [])
    gleich("Attrappe trocken: 0, nichts geschrieben", (rc, len(sw), st == daten), (0, 0, True))
    rc, st, sw, tmp = attrappe(daten, True, [])
    gleich("Attrappe scharf: 0, alle drei Dateien geschrieben, alle mit Marke", (rc, sorted(sw), all(MARKER in st[d] for d in daten)), (0, sorted(daten), True))
    gleich("Attrappe scharf: Sicherungen = Originale", [d for d in daten if not os.path.exists(os.path.join(tmp, "theme_backup", d.replace("/", "__") + ".vor-fr-warenkorb-0312")) or
                                                        open(os.path.join(tmp, "theme_backup", d.replace("/", "__") + ".vor-fr-warenkorb-0312"), encoding="utf-8").read() != daten[d]], [])
    rc2, st2, sw2, _ = attrappe(st, True, [])
    gleich("Attrappe zweiter Lauf: nichts zu tun, nichts geschrieben", (rc2, len(sw2), st2 == st), (0, 0, True))
    rc3, st3, sw3, _ = attrappe(st, True, ["--zurueck"])
    gleich("Attrappe zurück: Originale Byte für Byte", (rc3, st3 == daten), (0, True))
    rc4, st4, sw4, _ = attrappe(daten, True, [], md5_wechsel_bei=2)
    gleich("Attrappe md5-Fenster: Datei zwischen Planen und Schreiben geändert → Abbruch 4, nichts geschrieben", (rc4, len(sw4), st4 == daten), (4, 0, True))
    kaputt = dict(daten, **{"layout/theme.liquid": "<script></script>"})
    rc5, st5, sw5, _ = attrappe(kaputt, True, [])
    gleich("Attrappe Alles-oder-nichts: ein Anker fehlt → Abbruch 3, NICHTS geschrieben", (rc5, len(sw5), st5 == kaputt), (3, 0, True))
    rc6, st6, sw6, _ = attrappe(daten, True, [], md5_wechsel_bei=3)
    gleich("Attrappe md5 vor dem Schreiben der ersten Datei geändert → Abbruch 4, nichts geschrieben", (rc6, len(sw6), st6 == daten), (4, 0, True))
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


# ---- Lesen/Schreiben ----------------------------------------------------------------------------------------------------------------------------------------------------------

def _gql():
    from kaufwille_zeile import gql
    return gql


def lesen(th, namen):
    nd = _gql()('query($i:ID!,$n:[String!]!){theme(id:$i){files(filenames:$n){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "n": namen})["theme"]["files"]["nodes"]
    aus = {x["filename"]: (x["body"]["content"], x["checksumMd5"]) for x in nd}
    fehlt = [d for d in namen if d not in aus]
    if fehlt:
        raise SystemExit(f"live nicht lesbar: {fehlt}")
    return aus


def schreiben(th, datei, inhalt):
    r = _gql()("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
               {"id": th, "files": [{"filename": datei, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {datei}: {r['userErrors']}")


def pruefen():
    """Eine Zeile für den Aufseher: Marker in allen drei Dateien UND jede Quelltext-Fundstelle der Kette A noch im Block (sonst stünde Deutsch auf /fr)."""
    from main_theme import gid
    try:
        aus = lesen(gid(), DATEIEN)
        fehlt = [d for d in DATEIEN if MARKER not in aus[d][0]]
        if fehlt:
            print(f"FR-WARENKORB: Marker fehlt in {len(fehlt)} von {len(DATEIEN)} Dateien ({', '.join(fehlt)}) → fr_warenkorb_0312.py prüfen")
            return 1
        alt = a_einstellung(aus["templates/cart.json"][0])
        lose = [q for _, _, q in KETTE_A if q and q not in alt]
        if lose:
            print(f"FR-WARENKORB: Kette A veraltet — deutscher Text nicht mehr im Block: {lose[:2]} → fr_warenkorb_0312.py nachziehen")
            return 1
        rest_b = b_quelle_rest(b_bereich(aus["snippets/cart-summary.liquid"][0])[2])
        rest_c = c_quelle_rest(aus["layout/theme.liquid"][0])
        if rest_b or rest_c:
            print(f"FR-WARENKORB: Kette B/C veraltet — deutscher Rest nach der Übersetzung: {(rest_b + rest_c)[:2]} → fr_warenkorb_0312.py nachziehen")
            return 1
        print(f"FR-WARENKORB: live in allen {len(DATEIEN)} Dateien (Vertrauenszeilen, Versandzeile, Balken), Ketten A–C decken den deutschen Wortlaut")
        return 0
    except Exception as e:  # noqa: BLE001
        print(f"FR-WARENKORB: unklar ({type(e).__name__}: {str(e)[:80]})")
        return 1


def ablegen(ziel):
    """Alt/Neu der Blöcke A und B als Dateien (für den Ruby-Liquid-Vergleich: Deutsch muss Byte für Byte gleich sein, Französisch ohne Deutsch)."""
    from main_theme import gid
    aus = lesen(gid(), DATEIEN)
    os.makedirs(ziel, exist_ok=True)
    a_alt = a_einstellung(aus["templates/cart.json"][0])
    if MARKER in a_alt:
        a_alt = a_alt[len(A_KOPF):-len(A_FUSS)]
    b_raw = aus["snippets/cart-summary.liquid"][0]
    b_roh = b_entpatchen(b_raw)[0] if MARKER in b_raw else b_raw
    i, j, b_text = b_bereich(b_roh)
    open(os.path.join(ziel, "a_alt.liquid"), "w", encoding="utf-8").write(a_alt)
    open(os.path.join(ziel, "a_neu.liquid"), "w", encoding="utf-8").write(A_KOPF + a_alt + A_FUSS)
    # B: der gesamte Bereich von {%- unless cart == empty -%} bis {%- endunless -%}, damit der Block in seinem Zusammenhang gerendert wird
    k = b_roh.rindex("{%- unless cart == empty -%}", 0, i)
    e = b_roh.index("{%- endunless -%}", j) + len("{%- endunless -%}")
    umfeld = b_roh[k:e]
    open(os.path.join(ziel, "b_alt.liquid"), "w", encoding="utf-8").write(umfeld)
    open(os.path.join(ziel, "b_neu.liquid"), "w", encoding="utf-8").write(umfeld.replace(b_text, B_KOPF + b_text + B_FUSS, 1))
    print("abgelegt in", ziel)
    return 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--pruefen" in argv:
        return pruefen()
    if "--ablegen" in argv:
        return ablegen(argv[argv.index("--ablegen") + 1])
    from main_theme import gid
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
    th = gid(frisch=True)
    aus = lesen(th, DATEIEN)
    plan = {}
    for d in DATEIEN:
        raw, md5 = aus[d]
        try:
            neu, meld = PATCHER[d][1 if zur else 0](raw)
        except ValueError as e:
            print(f"{d}: ABBRUCH (fail-closed): {e}")
            return 3
        print(f"{d}: md5 {md5} · {meld or 'nichts zu tun'} ({len(raw)} → {len(neu)} Zeichen)")
        if meld:
            plan[d] = (raw, md5, neu)
    if not plan:
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    rc = 0
    for d, (raw, md5, neu) in plan.items():
        if not zur and not os.path.exists(sicherung(d)):
            open(sicherung(d), "w", encoding="utf-8").write(raw)
            print("Sicherung:", os.path.relpath(sicherung(d), REPO))
    jetzt = lesen(th, list(plan))
    for d, (raw, md5, neu) in plan.items():
        if jetzt[d][1] != md5:
            print(f"ABBRUCH: {d} hat sich geändert ({md5} → {jetzt[d][1]}) — nichts geschrieben, erneut starten")
            return 4
    for d, (raw, md5, neu) in plan.items():
        if lesen(th, [d])[d][1] != md5:   # Gegenlesen 03.12.: das Fenster zwischen Planen und Schreiben der dritten Datei kann Sekunden gross sein → unmittelbar vor jedem Schreiben frisch prüfen
            print(f"ABBRUCH: {d} hat sich unmittelbar vor dem Schreiben geändert — nicht geschrieben, erneut starten")
            return 4
        schreiben(th, d, neu)
        ok = False
        md5_3 = None
        for _ in range(8):
            time.sleep(2.5)
            raw3, md5_3 = lesen(th, [d])[d]
            ok = raw3 == neu
            if ok:
                break
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{d} md5 {md5} → {md5_3}")
        rc = rc or (0 if ok else 2)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
