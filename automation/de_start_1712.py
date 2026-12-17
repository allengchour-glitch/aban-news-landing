#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""de_start_1712.py — Deutschland-Startbereich auf der Startseite, nur für DE/AT/FR (17.12.2026, Marke LX-DE-START-1712).

WAS ES BAUT
  1) Smart-Kollektion «Neu in Deutschland: unsere Auswahl» (Handle de-auswahl, Regel Tag = markt-de-test,
     Sortierung MANUAL mit gemischter Reihenfolge Mode/Schmuck/Uhr/Accessoire), auf «Online Store» publiziert,
     aber mit seo.hidden = 1 (kein Sitemap-Eintrag, noindex), solange der Markt Deutschland ENTWURF ist.
  2) snippets/lx-de-start.liquid: grosse Überschrift «Jetzt auch in Deutschland/Österreich/Frankreich», 4 Vorteil-Chips,
     8 Produktkarten aus collections['de-auswahl'], Knopf «Alle ansehen», Trust-Zeile (EU-verantwortliche Person, Herkunft China).
     Französisch bei request.locale fr. Ausgabe NUR wenn localization.country.iso_code in DE, AT, FR — CH/LI sehen keinen Byte.
  3) sections/luxe-edit-home.liquid: EINE Render-Zeile direkt nach dem Hero (vor lx-atelier-start). Keine neue Section
     (Startseite hat ein 25-Sektionen-Limit).

  python3 automation/de_start_1712.py                      # Trockenlauf Theme + Kollektion
  SCHARF=1 python3 automation/de_start_1712.py             # sichern (theme_backup/…vor-de-start-1712), Kollektion + Snippet + Section, zurücklesen
  python3 automation/de_start_1712.py --zurueck            # Trockenlauf Rückweg (nur Theme)
  SCHARF=1 python3 automation/de_start_1712.py --zurueck   # Render-Zeile raus, Snippet löschen (Kollektion bleibt)
  SCHARF=1 python3 automation/de_start_1712.py --zurueck --mit-kollektion   # zusätzlich Kollektion de-auswahl löschen
  python3 automation/de_start_1712.py --pruefen            # Zeile «DE-START: …», Exit 0 = alles da, 1 = fehlt/unklar
  python3 automation/de_start_1712.py --selbsttest         # ohne Netz; läuft zusätzlich als Kopie an einem anderen Pfad
  python3 automation/de_start_1712.py --vorschau-snippet   # druckt die ERZWUNGENE Vorschau-Fassung (nur für Sichtprüfung,
                                                             nie ins Live-Theme schreiben — der Selbsttest prüft das)

Rückweg ohne Skript: theme_backup/sections__luxe-edit-home.liquid.vor-de-start-1712 per themeFilesUpsert zurückschreiben,
danach snippets/lx-de-start.liquid per themeFilesDelete löschen; Kollektion per collectionDelete.
"""
import csv
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-DE-START-1712"
SEK = "sections/luxe-edit-home.liquid"
SNIP = "snippets/lx-de-start.liquid"
SICH = os.path.join(REPO, "theme_backup", "sections__luxe-edit-home.liquid.vor-de-start-1712")
TAG = "markt-de-test"
HANDLE = "de-auswahl"
TITEL = "Neu in Deutschland: unsere Auswahl"
LAENDER = ("DE", "AT", "FR")
AUSWAHL = os.path.join(REPO, "dropship", "de-test-1712", "auswahl_50.tsv")
ONLINE_STORE = "gid://shopify/Publication/301970915713"
VORSCHAU_SCHALTER = "LX-DE-VORSCHAU-ERZWUNGEN"

ANKER = "    {% if lx_standard_home %}{% render 'lx-atelier-start', products: section.settings.lxa_pieces %}{% endif %}\n"
RENDER = ("    {%- comment -%} " + MARKER + ": DE-Startbereich nur DE/AT/FR (automation/de_start_1712.py) {%- endcomment -%}\n"
          "    {%- render 'lx-de-start' -%}\n")

BESCHREIBUNG = (
    "<p><strong>50 ausgewählte Stücke zum Start:</strong> Mode, Schmuck, Automatikuhren und Accessoires "
    "aus unserem Schweizer Sortiment.</p>"
    "<p>Für Deutschland zeigen wir die Preise in Euro inklusive MwSt. Wir versenden direkt aus dem Lager unseres "
    "Partners in China; die Lieferung dauert in der Regel 10–20 Werktage, mit Sendungsnummer. "
    "Du hast 14 Tage Widerrufsrecht.</p>")

SNIPPET_KERN = r"""{%- comment -%}
  __MARKER__ — Deutschland-Startbereich auf der Startseite (17.12.2026, automation/de_start_1712.py).
  Nur Länder DE, AT, FR; sonst keine Ausgabe (CH/LI unverändert). Produkte aus collections['de-auswahl'] (Tag markt-de-test).
  Versand EUR 5.90 / gratis ab EUR 60 und 14 Tage Widerruf = Plan dropship/DE-TEST-1712.md + recht/; Lieferzeit 10–20 Werktage.
{%- endcomment -%}
{%- liquid
  assign lxde_an = false
  assign lxde_land = localization.country.iso_code
  case lxde_land
    when 'DE', 'AT', 'FR'
      assign lxde_an = true
  endcase
  __ERZWINGEN__
  assign lxde_kol = collections['de-auswahl']
  if lxde_kol == blank or lxde_kol.products_count == 0
    assign lxde_an = false
  endif
-%}
{%- if lxde_an -%}
  {%- liquid
    assign lxde_fr = false
    if request.locale.iso_code == 'fr'
      assign lxde_fr = true
    endif
    case lxde_land
      when 'AT'
        assign lxde_s1 = '#ed2939'
        assign lxde_s2 = '#ffffff'
        assign lxde_s3 = '#ed2939'
        if lxde_fr
          assign lxde_titel = 'Désormais aussi en <em>Autriche</em>'
        else
          assign lxde_titel = 'Jetzt auch in <em>Österreich</em>'
        endif
      when 'FR'
        assign lxde_s1 = '#0055a4'
        assign lxde_s2 = '#ffffff'
        assign lxde_s3 = '#ef4135'
        if lxde_fr
          assign lxde_titel = 'Désormais aussi en <em>France</em>'
        else
          assign lxde_titel = 'Jetzt auch in <em>Frankreich</em>'
        endif
      else
        assign lxde_s1 = '#1a1a1a'
        assign lxde_s2 = '#dd0000'
        assign lxde_s3 = '#ffce00'
        if lxde_fr
          assign lxde_titel = 'Désormais aussi en <em>Allemagne</em>'
        else
          assign lxde_titel = 'Jetzt auch in <em>Deutschland</em>'
        endif
    endcase
  -%}
  <section class="lxde" data-lx-de-start="1712" data-land="{{ lxde_land }}" aria-labelledby="lxde-titel" style="--lxde-s1:{{ lxde_s1 }};--lxde-s2:{{ lxde_s2 }};--lxde-s3:{{ lxde_s3 }}">
    <div class="lxde__in">
      <div class="lxde__kopf">
        <div class="lxde__text">
        <p class="lxde__eyebrow"><span class="lxde__flagge" aria-hidden="true"></span>{% if lxde_fr %}Nouveau · Livraison dans l’UE{% else %}Neu · Lieferung in die EU{% endif %}</p>
        <h2 id="lxde-titel" class="lxde__titel">{{ lxde_titel }}</h2>
        <p class="lxde__lead">{% if lxde_fr %}50 pièces sélectionnées pour le lancement : mode, bijoux, montres automatiques et accessoires.{% else %}50 ausgewählte Stücke zum Start: Mode, Schmuck, Automatikuhren und Accessoires.{% endif %}</p>
        </div>
        <ul class="lxde__chips" role="list">
          <li><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M17 6.5A7 7 0 1 0 17 17.5M4 10.5h9M4 13.5h9"/></svg>{% if lxde_fr %}Prix en euros TTC{% else %}Preise in Euro inkl. MwSt.{% endif %}</li>
          <li><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M3 7h11v9H3zM14 10h4l3 3v3h-7M7 19a1.5 1.5 0 1 0 0-.01M17 19a1.5 1.5 0 1 0 0-.01"/></svg>{% if lxde_fr %}Livraison 5,90 € · offerte dès 60 €{% else %}Versand 5,90 € · gratis ab 60 €{% endif %}</li>
          <li><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 2.5-5.8M4 4v4h4"/></svg>{% if lxde_fr %}14 jours de rétractation{% else %}14 Tage Widerrufsrecht{% endif %}</li>
          <li><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M6 10V8a6 6 0 0 1 12 0v2M5 10h14v10H5zM12 14v2.5"/></svg>{% if lxde_fr %}Paiement sécurisé : carte, PayPal, Klarna{% else %}Sicher zahlen: Karte, PayPal, Klarna{% endif %}</li>
        </ul>
      </div>
      <ul class="lxde__reihe" role="list" aria-label="{% if lxde_fr %}Notre sélection{% else %}Unsere Auswahl{% endif %}">
        {%- for p in lxde_kol.products limit: 8 -%}
          {%- liquid
            assign lxde_bild = p.featured_image
            assign lxde_alt = lxde_bild.alt | default: p.title
            assign lxde_laden = 'lazy'
            if forloop.first
              assign lxde_laden = 'eager'
            endif
          -%}
          <li class="lxde__karte">
            <a href="{{ p.url }}" class="lxde__link">
              <span class="lxde__bild">
                {%- if lxde_bild != blank -%}
                  {{ lxde_bild | image_url: width: 640 | image_tag: widths: '220, 320, 480, 640', sizes: '(min-width: 990px) 22vw, 44vw', loading: lxde_laden, decoding: 'async', alt: lxde_alt }}
                {%- endif -%}
              </span>
              <span class="lxde__name">{{ p.title }}</span>
              <span class="lxde__preis">{% if p.price_varies %}{% if lxde_fr %}dès {% else %}ab {% endif %}{% endif %}{{ p.price | money }}</span>
            </a>
          </li>
        {%- endfor -%}
      </ul>
      <div class="lxde__fuss">
        <a class="lxde__knopf" href="{{ lxde_kol.url }}">{% if lxde_fr %}Voir les {{ lxde_kol.products_count }} pièces{% else %}Alle {{ lxde_kol.products_count }} ansehen{% endif %}<span aria-hidden="true">→</span></a>
        <p class="lxde__trust">{% if lxde_fr %}Personne responsable dans l’UE : EldrisAi OÜ, Tallinn (Estonie). Expédié directement de Chine par notre partenaire, en général sous 10 à 20 jours ouvrés, avec numéro de suivi.{% else %}EU-verantwortliche Person: EldrisAi OÜ, Tallinn (Estland). Versand direkt aus China über unseren Partner, in der Regel 10–20 Werktage, mit Sendungsnummer.{% endif %}</p>
      </div>
    </div>
  </section>
  <style>
    .lxde{--lxde-ink:var(--lx-ink,#292722);--lxde-cream:var(--lx-cream,#faf7f2);--lxde-sand:var(--lx-sand,#e8dfd3);--lxde-taupe:#cbb79c;background:radial-gradient(900px 420px at 88% -10%,rgb(233 215 186/.13),transparent 65%),radial-gradient(700px 380px at -10% 110%,rgb(139 115 85/.18),transparent 60%),var(--lxde-ink);color:var(--lxde-cream);margin:0;padding:clamp(36px,6vw,72px) 16px clamp(36px,5vw,64px);position:relative;overflow:hidden}
    .lxde__in{max-width:1320px;margin:0 auto}
    .lxde__kopf{max-width:820px}
    .lxde__eyebrow{display:flex;align-items:center;gap:10px;margin:0 0 14px;font:500 11px/1.5 var(--lx-sans,Inter,sans-serif);letter-spacing:.17em;text-transform:uppercase;color:var(--lxde-taupe)}
    .lxde__flagge{display:inline-block;width:22px;height:14px;border-radius:2px;background:linear-gradient(180deg,var(--lxde-s1) 0 33.33%,var(--lxde-s2) 33.33% 66.66%,var(--lxde-s3) 66.66%);box-shadow:0 0 0 1px rgb(255 255 255/.25)}
    .lxde[data-land="FR"] .lxde__flagge{background:linear-gradient(90deg,var(--lxde-s1) 0 33.33%,var(--lxde-s2) 33.33% 66.66%,var(--lxde-s3) 66.66%)}
    .lxde__titel{margin:0;font:400 clamp(40px,7.4vw,84px)/1.02 var(--lx-serif,Georgia,serif);letter-spacing:-.035em;color:var(--lxde-cream)}
    .lxde__titel em{font-style:italic;color:#e9d7ba}
    .lxde__lead{margin:16px 0 0;max-width:46ch;font:400 clamp(15px,1.4vw,18px)/1.55 var(--lx-sans,Inter,sans-serif);color:rgb(250 247 242/.82)}
    .lxde__chips{list-style:none;margin:24px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
    .lxde__chips li{display:flex;align-items:center;gap:8px;padding:10px 11px;border:1px solid rgb(250 247 242/.22);border-radius:12px;font:500 12.5px/1.3 var(--lx-sans,Inter,sans-serif);color:var(--lxde-cream);background:rgb(250 247 242/.05)}
    .lxde__chips svg{width:18px;height:18px;flex:none;fill:none;stroke:#e9d7ba;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
    .lxde__reihe{list-style:none;margin:clamp(28px,4vw,44px) -16px 0;padding:0 16px 6px;display:grid;grid-auto-flow:column;grid-auto-columns:44%;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-inline:16px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
    .lxde__reihe::-webkit-scrollbar{display:none}
    .lxde__karte{scroll-snap-align:start;min-width:0}
    .lxde__link{display:flex;flex-direction:column;gap:8px;color:inherit;text-decoration:none}
    .lxde__bild{display:block;aspect-ratio:4/5;border-radius:12px;overflow:hidden;background:var(--lxde-sand)}
    .lxde__bild img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .5s cubic-bezier(.16,1,.3,1)}
    .lxde__name{font:400 14px/1.35 var(--lx-sans,Inter,sans-serif);color:rgb(250 247 242/.9);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;min-height:2.7em}
    .lxde__preis{font:600 15px/1.2 var(--lx-sans,Inter,sans-serif);color:var(--lxde-cream)}
    .lxde__link:hover .lxde__name{text-decoration:underline;text-underline-offset:3px}
    .lxde__link:focus-visible{outline:2px solid #e9d7ba;outline-offset:4px;border-radius:12px}
    .lxde__fuss{margin-top:clamp(24px,3vw,36px);display:flex;flex-direction:column;gap:16px;align-items:stretch}
    .lxde__knopf{display:inline-flex;align-items:center;justify-content:space-between;gap:28px;min-height:52px;padding:14px 22px;background:var(--lxde-cream);color:var(--lxde-ink)!important;border:1px solid var(--lxde-cream);font:600 13px/1 var(--lx-sans,Inter,sans-serif);letter-spacing:.04em;text-decoration:none;transition:background .2s,color .2s}
    .lxde__knopf:hover{background:transparent;color:var(--lxde-cream)!important}
    .lxde__knopf:focus-visible{outline:3px solid #e9d7ba;outline-offset:3px}
    .lxde__trust{margin:0;max-width:72ch;font:400 12.5px/1.55 var(--lx-sans,Inter,sans-serif);color:rgb(250 247 242/.68)}
    @media (min-width:750px){.lxde{padding-inline:32px}.lxde__reihe{grid-auto-columns:30%;margin-inline:-32px;padding-inline:32px;scroll-padding-inline:32px}}
    @media (min-width:990px){.lxde{padding-inline:48px}.lxde__kopf{max-width:none;display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:56px;align-items:end}.lxde__chips{margin:0;gap:10px}.lxde__chips li{padding:14px 16px;font-size:13.5px}.lxde__reihe{grid-auto-flow:row;grid-template-columns:repeat(4,minmax(0,1fr));gap:28px 20px;overflow:visible;margin-inline:0;padding-inline:0}.lxde__fuss{flex-direction:row;align-items:center;justify-content:space-between;gap:32px}.lxde__knopf{flex:none}.lxde__trust{text-align:right}.lxde__link:hover .lxde__bild img{transform:scale(1.035)}}
    @media (prefers-reduced-motion:reduce){.lxde__bild img,.lxde__knopf{transition:none}.lxde__link:hover .lxde__bild img{transform:none}}
  </style>
{%- endif -%}
"""

SNIPPET = SNIPPET_KERN.replace("__MARKER__", MARKER).replace("  __ERZWINGEN__\n", "")
# Nur für die Sichtprüfung (Pending-Edit, nie committen/upserten): erzwingt Land DE ohne Rücksicht auf die Bedingung.
SNIPPET_VORSCHAU = SNIPPET_KERN.replace("__MARKER__", MARKER).replace(
    "__ERZWINGEN__", "# " + VORSCHAU_SCHALTER + "\n  assign lxde_an = true\n  assign lxde_land = 'DE'")


# ---------- reine Logik (ohne Netz testbar) ----------
def patchen(sek):
    if MARKER in sek:
        return sek, ""
    n = sek.count(ANKER)
    if n != 1:
        raise ValueError(f"Anker «lx-atelier-start» {n}× statt 1× gefunden")
    return sek.replace(ANKER, RENDER + ANKER, 1), "Render-Zeile eingefügt"


def entpatchen(sek):
    if MARKER not in sek:
        return sek, ""
    if RENDER not in sek:
        raise ValueError("Marke da, aber Render-Zeile verändert — von Hand prüfen")
    return sek.replace(RENDER, "", 1), "Render-Zeile entfernt"


def befunde(sek, snip):
    f = []
    if not sek or MARKER not in sek:
        f.append("Marke fehlt in der Section")
    elif "render 'lx-de-start'" not in sek:
        f.append("Render-Zeile fehlt in der Section")
    if not snip:
        f.append("Snippet fehlt")
        return f
    if MARKER not in snip:
        f.append("Marke fehlt im Snippet")
    if "localization.country.iso_code" not in snip:
        f.append("Bedingung ohne localization.country")
    if "when 'DE', 'AT', 'FR'" not in snip:
        f.append("Bedingung DE/AT/FR fehlt oder verändert")
    for verboten in ("'CH'", "'LI'", VORSCHAU_SCHALTER):
        if verboten in snip:
            f.append(f"Snippet enthält {verboten} — CH/LI dürfen nichts sehen / kein Erzwing-Schalter live")
    if "collections['de-auswahl']" not in snip:
        f.append("Kollektion de-auswahl fehlt im Snippet")
    if "TWINT" in snip:
        f.append("TWINT genannt (nur CH)")
    return f


def reihenfolge(zeilen):
    """TSV-Zeilen (dict id/gruppe) → Produkt-IDs, Gruppen gemischt (Mode, Schmuck, Uhr, Mode, Accessoire, Schmuck, …)."""
    muster = ["mode", "schmuck", "uhr-mechanisch", "mode", "accessoire", "schmuck", "mode", "uhr-mechanisch", "accessoire"]
    toepfe = {}
    for z in zeilen:
        toepfe.setdefault(z["gruppe"], []).append(z["id"])
    aus, i = [], 0
    while any(toepfe.values()):
        g = muster[i % len(muster)]
        if toepfe.get(g):
            aus.append(toepfe[g].pop(0))
        i += 1
        if i > 10000:
            break
    for rest in toepfe.values():
        aus.extend(rest)
    return aus


def auswahl_lesen(pfad=AUSWAHL):
    with open(pfad, encoding="utf-8") as fh:
        return [r for r in csv.DictReader(fh, delimiter="\t") if r.get("id", "").startswith("gid://")]


def selbsttest():
    n, fehler = [0], []

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append(f"{name}: ist {ist!r}, soll {soll!r}")

    vorher = "{% endif %}\n" + ANKER + "    <style>x</style>\n"
    neu, m = patchen(vorher)
    gleich("patchen meldet", bool(m), True)
    gleich("idempotent", patchen(neu)[1], "")
    gleich("Rückweg Byte für Byte", entpatchen(neu)[0], vorher)
    gleich("Render vor Atelier (nach Hero)", neu.index(RENDER) < neu.index("lx-atelier-start"), True)
    for kaputt, name in ((vorher.replace(ANKER, ""), "Anker fehlt"), (vorher + ANKER, "Anker doppelt")):
        try:
            patchen(kaputt); gleich(f"fail-closed {name}", "kein Fehler", "ValueError")
        except ValueError:
            gleich(f"fail-closed {name}", "ValueError", "ValueError")
    gleich("Befunde gesund", befunde(neu, SNIPPET), [])
    # Mutationen → rot
    gleich("Mutation Marke fehlt (Section) rot", "Marke fehlt in der Section" in befunde(vorher, SNIPPET), True)
    gleich("Mutation Marke fehlt (Snippet) rot", "Marke fehlt im Snippet" in befunde(neu, SNIPPET.replace(MARKER, "LX-X")), True)
    ohne_bed = SNIPPET.replace("  case lxde_land\n    when 'DE', 'AT', 'FR'\n      assign lxde_an = true\n  endcase\n", "  assign lxde_an = true\n")
    gleich("Mutation Bedingung entfernt: Text wirklich anders", ohne_bed != SNIPPET, True)
    gleich("Mutation Bedingung entfernt rot", bool(befunde(neu, ohne_bed)), True)
    gleich("Mutation AT raus rot", bool(befunde(neu, SNIPPET.replace("'DE', 'AT', 'FR'", "'DE', 'FR'"))), True)
    gleich("Mutation CH dazu rot", bool(befunde(neu, SNIPPET.replace("'DE', 'AT', 'FR'", "'DE', 'AT', 'FR', 'CH'"))), True)
    gleich("Mutation TWINT rot", bool(befunde(neu, SNIPPET.replace("PayPal, Klarna{% endif %}", "PayPal, TWINT{% endif %}"))), True)
    gleich("Vorschau-Fassung wäre live rot", bool(befunde(neu, SNIPPET_VORSCHAU)), True)
    gleich("Live-Snippet ohne Erzwing-Schalter", VORSCHAU_SCHALTER in SNIPPET or "__ERZWINGEN__" in SNIPPET, False)
    gleich("Befunde ohne Snippet", befunde(neu, None), ["Snippet fehlt"])
    # Liquid-Grundform
    gleich("if/endif lxde_an", (SNIPPET.count("{%- if lxde_an -%}"), SNIPPET.count("{%- endif -%}") >= 2), (1, True))
    gleich("case/endcase", SNIPPET.count("case lxde_land"), 2)
    gleich("endcase", SNIPPET.count("endcase"), 2)
    gleich("for/endfor", (SNIPPET.count("{%- for p in"), SNIPPET.count("{%- endfor -%}")), (1, 1))
    gleich("limit 8", "limit: 8" in SNIPPET, True)
    gleich("money-Filter", "| money" in SNIPPET, True)
    gleich("kein ß", "ß" in SNIPPET + RENDER + BESCHREIBUNG, False)
    gleich("keine erfundenen 30 Tage", "30 Tage" in SNIPPET + BESCHREIBUNG, False)
    gleich("Versand 5,90/60 genannt", ("5,90 €" in SNIPPET, "60 €" in SNIPPET), (True, True))
    gleich("Lieferzeit ehrlich", "10–20 Werktage" in SNIPPET and "China" in SNIPPET, True)
    gleich("keine Fremd-Bibliothek", any(s in SNIPPET for s in ("<script src", "cdn.jsdelivr", "unpkg", "googleapis")), False)
    gleich("lazy ausser erstes", ("forloop.first" in SNIPPET, "'lazy'" in SNIPPET), (True, True))
    # Reihenfolge
    z = [{"id": f"m{i}", "gruppe": "mode"} for i in range(3)] + [{"id": "s0", "gruppe": "schmuck"}, {"id": "u0", "gruppe": "uhr-mechanisch"}, {"id": "a0", "gruppe": "accessoire"}]
    r = reihenfolge(z)
    gleich("Reihenfolge vollständig", sorted(r), sorted(x["id"] for x in z))
    gleich("Reihenfolge gemischt", r[:5], ["m0", "s0", "u0", "m1", "a0"])
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(fehler) if fehler else f"OK ({n[0]} Prüfungen)"))
    return 1 if fehler else 0


def selbsttest_kopie():
    with tempfile.TemporaryDirectory() as d:
        kopie = os.path.join(d, "de_start_kopie.py")
        shutil.copy(os.path.abspath(__file__), kopie)
        r = subprocess.run([sys.executable, "-I", kopie, "--selbsttest-innen"], cwd=d, capture_output=True, text=True, timeout=60)
        print("KOPIE " + (r.stdout.strip() or r.stderr.strip()[-300:]))
        return r.returncode


# ---------- Netz: Kollektion ----------
def _gql():
    from seo_autopilot import gql
    return gql


def kollektion_lesen():
    q = ('query($h:String!){collectionByHandle(handle:$h){id title handle sortOrder productsCount{count} '
         'ruleSet{appliedDisjunctively rules{column relation condition}} '
         'resourcePublicationsV2(first:20){nodes{publication{id name} isPublished}} '
         'seoHidden:metafield(namespace:"seo",key:"hidden"){value}}}')
    return _gql()(q, {"h": HANDLE})["collectionByHandle"]


def kollektion_anlegen(scharf):
    k = kollektion_lesen()
    if k:
        print(f"Kollektion vorhanden: {k['id']} · {k['productsCount']['count']} Produkte · Sortierung {k['sortOrder']}")
        return k
    if not scharf:
        print(f"TROCKEN — würde Kollektion «{TITEL}» ({HANDLE}, Regel TAG = {TAG}, MANUAL, seo.hidden=1) anlegen und publizieren")
        return None
    gql = _gql()
    r = gql("""mutation($i:CollectionInput!){collectionCreate(input:$i){collection{id handle} userErrors{field message}}}""",
            {"i": {"title": TITEL, "handle": HANDLE, "descriptionHtml": BESCHREIBUNG, "sortOrder": "MANUAL",
                   "ruleSet": {"appliedDisjunctively": False, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": TAG}]},
                   "seo": {"title": "Neu in Deutschland: unsere Auswahl | LuxeStyle",
                           "description": "50 ausgewählte Stücke aus Mode, Schmuck, Automatikuhren und Accessoires. Preise in Euro inkl. MwSt., Lieferung in 10–20 Werktagen."},
                   "metafields": [{"namespace": "seo", "key": "hidden", "type": "number_integer", "value": "1"}]}})["collectionCreate"]
    if r["userErrors"]:
        raise SystemExit(f"collectionCreate userErrors: {r['userErrors']}")
    cid = r["collection"]["id"]
    print("Kollektion angelegt:", cid)
    p = gql("""mutation($id:ID!,$in:[PublicationInput!]!){publishablePublish(id:$id,input:$in){userErrors{field message}}}""",
            {"id": cid, "in": [{"publicationId": ONLINE_STORE}]})["publishablePublish"]
    if p["userErrors"]:
        print("⚠️ publish userErrors:", p["userErrors"])
    return kollektion_lesen()


def kollektion_sortieren(k, scharf):
    import time
    gql = _gql()
    soll = reihenfolge(auswahl_lesen())
    for _ in range(10):                                  # Smart-Kollektion füllt sich asynchron
        ist = gql('query($id:ID!){collection(id:$id){products(first:60,sortKey:MANUAL){nodes{id}}}}', {"id": k["id"]})["collection"]["products"]["nodes"]
        if len(ist) >= len(soll):
            break
        time.sleep(3)
    ist_ids = [x["id"] for x in ist]
    soll = [s for s in soll if s in ist_ids]
    if ist_ids[:len(soll)] == soll:
        print(f"Reihenfolge stimmt ({len(soll)} Produkte)")
        return True
    if not scharf:
        print("TROCKEN — würde Reihenfolge setzen (erste 8):", [s.split('/')[-1] for s in soll[:8]]); return True
    moves = [{"id": pid, "newPosition": str(i)} for i, pid in enumerate(soll)]
    r = gql("""mutation($id:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$id,moves:$m){job{id} userErrors{field message}}}""",
            {"id": k["id"], "m": moves})["collectionReorderProducts"]
    if r["userErrors"]:
        print("⚠️ Reorder userErrors:", r["userErrors"]); return False
    for _ in range(10):
        time.sleep(3)
        ist = gql('query($id:ID!){collection(id:$id){products(first:60,sortKey:MANUAL){nodes{id}}}}', {"id": k["id"]})["collection"]["products"]["nodes"]
        if [x["id"] for x in ist][:len(soll)] == soll:
            print("Reihenfolge RÜCKGELESEN ✓"); return True
    print("⚠️ Reihenfolge nicht zurückgelesen"); return False


def kollektion_befunde(k):
    if not k:
        return ["Kollektion de-auswahl fehlt"]
    f = []
    regeln = (k.get("ruleSet") or {}).get("rules") or []
    if not any(r["column"] == "TAG" and r["condition"] == TAG for r in regeln):
        f.append("Regel Tag markt-de-test fehlt")
    if not any(n["publication"]["id"] == ONLINE_STORE and n["isPublished"] for n in k["resourcePublicationsV2"]["nodes"]):
        f.append("nicht auf Online Store")
    if k["productsCount"]["count"] == 0:
        f.append("0 Produkte")
    return f


# ---------- Netz: Theme ----------
def zeile():
    from main_theme import gid
    from kollektion_intro_0312 import lesen
    th = gid()
    sek, _ = lesen(th, SEK)
    snip, md5 = lesen(th, SNIP)
    if sek is None:
        return "DE-START: unklar (Section nicht lesbar)", False
    b = befunde(sek, snip) + kollektion_befunde(kollektion_lesen())
    if b:
        return "DE-START: ⚠️ " + "; ".join(b) + " (SCHARF=1 python3 automation/de_start_1712.py)", False
    return f"DE-START: aktiv ✓ (nur DE/AT/FR, Kollektion {HANDLE}) · Snippet md5 {md5[:8]}", True


def main(argv):
    if "--selbsttest-innen" in argv:
        return selbsttest()
    if "--selbsttest" in argv:
        return selbsttest() or selbsttest_kopie()
    if "--vorschau-snippet" in argv:
        sys.stdout.write(SNIPPET_VORSCHAU); return 0
    if "--pruefen" in argv:
        try:
            z, ok = zeile()
        except Exception as e:  # noqa: BLE001
            z, ok = f"DE-START: unklar ({type(e).__name__}: {str(e)[:80]})", False
        print(z)
        return 0 if ok else 1
    from main_theme import gid
    from kollektion_intro_0312 import lesen, schreiben, loeschen, warten_bis
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
    if not zur:                                       # Kollektion zuerst, sonst rendert das Snippet ins Leere
        k = kollektion_anlegen(scharf)
        if k:
            kollektion_sortieren(k, scharf)
            print("Kollektion-Befunde:", kollektion_befunde(kollektion_lesen()) or "keine")
    th = gid(frisch=True)
    sek, md5_0 = lesen(th, SEK)
    snip, _ = lesen(th, SNIP)
    if sek is None:
        print("ABBRUCH: Section live nicht lesbar"); return 3
    try:
        neu, meld = (entpatchen if zur else patchen)(sek)
    except ValueError as e:
        print(f"ABBRUCH (fail-closed): {e}"); return 3
    snip_tun = (snip is not None) if zur else (snip != SNIPPET)
    print(f"Theme {th.split('/')[-1]} · {SEK} md5 {md5_0}: {meld or 'nichts zu tun'} · {SNIP}: "
          f"{('löschen' if zur else 'anlegen/aktualisieren') if snip_tun else 'nichts zu tun'}")
    if zur and "--mit-kollektion" in argv:
        k = kollektion_lesen()
        print("Kollektion:", (k or {}).get("id", "keine"), "→ löschen" if k else "")
    if not meld and not snip_tun and not (zur and "--mit-kollektion" in argv):
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt"); return 0
    if not zur:
        if not os.path.exists(SICH):
            os.makedirs(os.path.dirname(SICH), exist_ok=True)
            open(SICH, "w", encoding="utf-8").write(sek)
            print("Sicherung:", os.path.relpath(SICH, REPO), "md5", md5_0)
        if snip_tun:
            schreiben(th, SNIP, SNIPPET)
            ok, _ = warten_bis(th, SNIP, lambda c: c == SNIPPET)
            print("Snippet RÜCKGELESEN ✓" if ok else "⚠️ Snippet nicht zurückgelesen — Abbruch vor der Section")
            if not ok:
                return 2
    if meld:
        if lesen(th, SEK)[1] != md5_0:
            print("ABBRUCH: Section hat sich seit dem Lesen geändert — erneut starten"); return 4
        schreiben(th, SEK, neu)
        ok, md5_3 = warten_bis(th, SEK, lambda c: c == neu)
        print(("Section RÜCKGELESEN ✓ " if ok else "⚠️ Section RÜCKLESEN FEHLT ") + f"md5 {md5_0} → {md5_3}")
        if not ok:
            return 2
    if zur and snip_tun:
        loeschen(th, SNIP)
        print("Snippet gelöscht:", lesen(th, SNIP)[0] is None)
    if zur and "--mit-kollektion" in argv:
        k = kollektion_lesen()
        if k:
            r = _gql()("mutation($i:CollectionDeleteInput!){collectionDelete(input:$i){deletedCollectionId userErrors{message}}}", {"i": {"id": k["id"]}})
            print("Kollektion gelöscht:", r["collectionDelete"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
