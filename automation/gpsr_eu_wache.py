#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gpsr_eu_wache.py — GPSR-Pflichtangaben (EU-Produktsicherheit, VO 2023/988 Art. 19) auf Produktseiten, nur für DE/AT/FR (17.12.2026).

WAS ES EINBAUT (Marke LX-GPSR-EU-1712, Live-Theme):
  · snippets/lx-gpsr-eu.liquid (neu): Kasten «Produktsicherheit (EU)» mit Hersteller/Inverkehrbringer (LuxeStyle CH, info@luxestyle.ch,
    Postanschrift = Link aufs öffentliche Impressum — die Anschrift steht bewusst NICHT im Repo), EU-verantwortliche Person
    (EldrisAi OÜ, Zertifikat EURP-DE-20261217-PNP53X), Herkunft China, Sicherheitshinweis-Verweis. Französisch bei Locale fr.
  · sections/product-information.liquid: EINE Render-Zeile direkt nach {% render 'product-information-content' … %}.
  Sichtbar NUR wenn localization.country.iso_code in DE, AT, FR UND das Produkt den Tag markt-de-test trägt.
  Schweizer/Liechtensteiner Kundinnen sehen nichts (Land CH/LI → Snippet gibt keinen Byte aus). Solange die Märkte DE/AT/FR
  ENTWURF sind, landet auch ein Besucher aus DE im CH-Kontext → heute sieht den Kasten niemand; er erscheint mit der Live-Schaltung.

  python3 automation/gpsr_eu_wache.py                  # Trockenlauf (zeigt, was geschrieben würde)
  SCHARF=1 python3 automation/gpsr_eu_wache.py         # sichern (theme_backup/…vor-gpsr-1712), Snippet + Section schreiben, zurücklesen
  python3 automation/gpsr_eu_wache.py --zurueck        # Trockenlauf Rückweg
  SCHARF=1 python3 automation/gpsr_eu_wache.py --zurueck   # Render-Zeile raus, dann Snippet löschen
  python3 automation/gpsr_eu_wache.py --pruefen        # Zeile «GPSR-EU: …», Exit 0 = alles da, 1 = fehlt/unklar (nur lesen)
  python3 automation/gpsr_eu_wache.py --selbsttest     # ohne Netz; läuft zusätzlich als Kopie an einem anderen Pfad

Rückweg ohne Skript: theme_backup/sections__product-information.liquid.vor-gpsr-1712 per themeFilesUpsert zurückschreiben,
danach snippets/lx-gpsr-eu.liquid per themeFilesDelete löschen.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-GPSR-EU-1712"
SEK = "sections/product-information.liquid"
SNIP = "snippets/lx-gpsr-eu.liquid"
SICH = os.path.join(REPO, "theme_backup", "sections__product-information.liquid.vor-gpsr-1712")
TAG = "markt-de-test"
LAENDER = ("DE", "AT", "FR")
ELDRIS = "EldrisAi OÜ, Ruunaoja tn 3, Lasnamäe linnaosa, 11415 Tallinn"

ANKER = "  additional_blocks: additional_blocks\n%}\n"
RENDER = ("{%- comment -%} " + MARKER + ": GPSR-Angaben nur DE/AT/FR + Tag markt-de-test (automation/gpsr_eu_wache.py) {%- endcomment -%}\n"
          "{%- render 'lx-gpsr-eu', product: product -%}\n")

SNIPPET = """{%- comment -%}
  """ + MARKER + """ — GPSR-Pflichtangaben (VO (EU) 2023/988 Art. 19) für den EU-Test (17.12.2026, automation/gpsr_eu_wache.py).
  Nur Länder DE, AT, FR und nur Produkte mit Tag «markt-de-test»; sonst keine Ausgabe (CH/LI unverändert).
  Postanschrift des Herstellers: per Liquid aus den Shop-Einstellungen (shop.address, = öffentliches Impressum), nicht im Repo hinterlegt (17.12.).
{%- endcomment -%}
{%- liquid
  assign lx_gpsr = false
  assign lx_land = localization.country.iso_code
  if product.tags contains 'markt-de-test'
    case lx_land
      when 'DE', 'AT', 'FR'
        assign lx_gpsr = true
    endcase
  endif
-%}
{%- if lx_gpsr -%}
  {%- liquid
    assign lx_wurzel = routes.root_url
    if lx_wurzel == '/'
      assign lx_wurzel = ''
    endif
    assign lx_impressum = lx_wurzel | append: '/policies/legal-notice'
    assign lx_fr = false
    if request.locale.iso_code == 'fr'
      assign lx_fr = true
    endif
  -%}
  <div class="lx-gpsr-eu page-width" data-lx-gpsr="1712">
    <details class="lx-gpsr-eu__box">
      <summary>{% if lx_fr %}Sécurité des produits (UE){% else %}Produktsicherheit (EU){% endif %}</summary>
      <dl>
        {%- if lx_fr -%}
          <dt>Fabricant / responsable de la mise sur le marché</dt>
          <dd>LuxeStyle CH, {{ shop.address.address1 }}, {{ shop.address.zip }} {{ shop.address.city | capitalize }}, Suisse (<a href="{{ lx_impressum }}">mentions légales</a>) · <a href="mailto:info@luxestyle.ch">info@luxestyle.ch</a></dd>
          <dt>Personne responsable dans l’UE</dt>
          <dd>""" + ELDRIS + """, Estonie · <a href="mailto:compliance@eldris.ai">compliance@eldris.ai</a></dd>
          <dt>Origine</dt>
          <dd>Chine</dd>
          <dt>Consignes de sécurité</dt>
          <dd>Jointes au produit ; disponibles sur demande à <a href="mailto:info@luxestyle.ch">info@luxestyle.ch</a>.</dd>
        {%- else -%}
          <dt>Hersteller / Inverkehrbringer</dt>
          <dd>LuxeStyle CH, {{ shop.address.address1 }}, {{ shop.address.zip }} {{ shop.address.city | capitalize }}, Schweiz (<a href="{{ lx_impressum }}">Impressum</a>) · <a href="mailto:info@luxestyle.ch">info@luxestyle.ch</a></dd>
          <dt>EU-verantwortliche Person</dt>
          <dd>""" + ELDRIS + """, Estland · <a href="mailto:compliance@eldris.ai">compliance@eldris.ai</a></dd>
          <dt>Herkunft</dt>
          <dd>China</dd>
          <dt>Sicherheitshinweise</dt>
          <dd>Liegen dem Produkt bei; auf Anfrage an <a href="mailto:info@luxestyle.ch">info@luxestyle.ch</a>.</dd>
        {%- endif -%}
      </dl>
    </details>
  </div>
  <style>
    .lx-gpsr-eu { margin-block: 1rem; }
    .lx-gpsr-eu__box { border: 1px solid rgb(0 0 0 / 12%); border-radius: 10px; padding: .6rem 1rem; font-size: .875rem; line-height: 1.45; }
    .lx-gpsr-eu__box summary { cursor: pointer; font-weight: 600; }
    .lx-gpsr-eu__box dl { margin: .5rem 0 0; }
    .lx-gpsr-eu__box dt { font-weight: 600; margin-top: .4rem; }
    .lx-gpsr-eu__box dd { margin: 0; }
  </style>
{%- endif -%}
"""


# ---------- reine Logik (ohne Netz testbar) ----------
def patchen(sek):
    """→ (neu, Meldung). Meldung leer = schon drin. Fail-closed bei fehlendem/mehrdeutigem Anker."""
    if MARKER in sek:
        return sek, ""
    n = sek.count(ANKER)
    if n != 1:
        raise ValueError(f"Anker «additional_blocks … %}}» {n}× statt 1× gefunden")
    return sek.replace(ANKER, ANKER + RENDER, 1), "Render-Zeile eingefügt"


def entpatchen(sek):
    if MARKER not in sek:
        return sek, ""
    if RENDER not in sek:
        raise ValueError("Marke da, aber Render-Zeile verändert — von Hand prüfen")
    return sek.replace(RENDER, "", 1), "Render-Zeile entfernt"


def befunde(sek, snip):
    """Liste der Mängel (leer = in Ordnung)."""
    f = []
    if not sek or MARKER not in sek:
        f.append("Marke fehlt in der Section")
    elif "render 'lx-gpsr-eu'" not in sek:
        f.append("Render-Zeile fehlt in der Section")
    if not snip:
        f.append("Snippet fehlt")
        return f
    for land in LAENDER:
        if f"'{land}'" not in snip:
            f.append(f"Bedingung ohne {land}")
    if f"product.tags contains '{TAG}'" not in snip:
        f.append(f"Bedingung ohne Tag {TAG}")
    if "localization.country.iso_code" not in snip:
        f.append("Bedingung ohne localization.country")
    if ELDRIS not in snip or "compliance@eldris.ai" not in snip:
        f.append("Eldris-Adresse fehlt im Snippet")
    for verboten in ("'CH'", "'LI'"):
        if verboten in snip:
            f.append(f"Snippet nennt {verboten} — CH/LI dürfen nichts sehen")
    return f


def selbsttest():
    n, fehler = [0], []

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append(f"{name}: ist {ist!r}, soll {soll!r}")

    vorher = "{% render 'product-information-content',\n  section_id: section.id,\n" + ANKER + "\n{% stylesheet %}x{% endstylesheet %}\n"
    neu, m = patchen(vorher)
    gleich("patchen meldet", bool(m), True)
    gleich("idempotent", patchen(neu)[1], "")
    gleich("Rückweg Byte für Byte", entpatchen(neu)[0], vorher)
    gleich("Render nach dem Anker", neu.index(RENDER) > neu.index("additional_blocks"), True)
    for kaputt, name in ((vorher.replace(ANKER, ""), "Anker fehlt"), (vorher + ANKER, "Anker doppelt")):
        try:
            patchen(kaputt); gleich(f"fail-closed {name}", "kein Fehler", "ValueError")
        except ValueError:
            gleich(f"fail-closed {name}", "ValueError", "ValueError")
    gleich("Befunde gesund", befunde(neu, SNIPPET), [])
    gleich("Befunde ohne Marke", "Marke fehlt in der Section" in befunde(vorher, SNIPPET), True)
    gleich("Befunde ohne Snippet", befunde(neu, None), ["Snippet fehlt"])
    for mut, wort in ((SNIPPET.replace("'AT', ", ""), "AT"), (SNIPPET.replace(TAG, "markt-x"), TAG),
                      (SNIPPET.replace("Ruunaoja tn 3", "Ruunaoja 9"), "Eldris"), (SNIPPET.replace("'FR'", "'FR', 'CH'"), "'CH'")):
        gleich(f"Mutation {wort} rot", any(wort in b for b in befunde(neu, mut)), True)
    # Liquid-Grundform
    gleich("if/endif", (SNIPPET.count("{%- if lx_gpsr -%}"), SNIPPET.count("{%- endif -%}") >= 2), (1, True))
    gleich("case/endcase", (SNIPPET.count("case lx_land"), SNIPPET.count("endcase")), (1, 1))
    gleich("kein ß", "ß" in SNIPPET + RENDER, False)
    gleich("keine Telefonnummer/Privatadresse", any(s in SNIPPET for s in ("+41", "strasse", "Belp", "Inhaber")), False)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(fehler) if fehler else f"OK ({n[0]} Prüfungen)"))
    return 1 if fehler else 0


def selbsttest_kopie():
    """Dieselben Prüfungen mit einer Kopie des Skripts an einem anderen Pfad (kein Pfad-/Arbeitsverzeichnis-Zwang)."""
    with tempfile.TemporaryDirectory() as d:
        kopie = os.path.join(d, "gpsr_eu_wache_kopie.py")
        shutil.copy(os.path.abspath(__file__), kopie)
        r = subprocess.run([sys.executable, "-I", kopie, "--selbsttest-innen"], cwd=d, capture_output=True, text=True, timeout=60)
        print("KOPIE " + (r.stdout.strip() or r.stderr.strip()[-300:]))
        return r.returncode


# ---------- Netz ----------
def zeile():
    from main_theme import gid
    from kollektion_intro_0312 import lesen
    th = gid()
    sek, _ = lesen(th, SEK)
    snip, md5 = lesen(th, SNIP)
    if sek is None:
        return "GPSR-EU: unklar (Section nicht lesbar)", False
    b = befunde(sek, snip)
    if b:
        return "GPSR-EU: ⚠️ " + "; ".join(b) + " (SCHARF=1 python3 automation/gpsr_eu_wache.py)", False
    return f"GPSR-EU: aktiv ✓ (nur DE/AT/FR + Tag {TAG}) · Snippet md5 {md5[:8]}", True


def main(argv):
    if "--selbsttest-innen" in argv:
        return selbsttest()
    if "--selbsttest" in argv:
        a = selbsttest()
        return a or selbsttest_kopie()
    if "--pruefen" in argv:
        try:
            z, ok = zeile()
        except Exception as e:  # noqa: BLE001
            z, ok = f"GPSR-EU: unklar ({type(e).__name__}: {str(e)[:80]})", False
        print(z)
        return 0 if ok else 1
    from main_theme import gid
    from kollektion_intro_0312 import lesen, schreiben, loeschen, warten_bis
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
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
          f"{('löschen' if zur else ('anlegen/aktualisieren' if snip_tun else 'aktuell')) if snip_tun else 'nichts zu tun'}")
    if not meld and not snip_tun:
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt"); return 0
    if not zur:
        if not os.path.exists(SICH):
            os.makedirs(os.path.dirname(SICH), exist_ok=True)
            open(SICH, "w", encoding="utf-8").write(sek)
            print("Sicherung:", os.path.relpath(SICH, REPO), "md5", md5_0)
        if snip_tun:                                   # Snippet zuerst, sonst rendert die Section ins Leere
            schreiben(th, SNIP, SNIPPET)
            ok, _ = warten_bis(th, SNIP, lambda c: c == SNIPPET)
            print(("Snippet RÜCKGELESEN ✓" if ok else "⚠️ Snippet nicht zurückgelesen — Abbruch vor der Section"))
            if not ok:
                return 2
    if meld:
        if lesen(th, SEK)[1] != md5_0:               # md5-Fenster
            print("ABBRUCH: Section hat sich seit dem Lesen geändert — erneut starten"); return 4
        schreiben(th, SEK, neu)
        ok, md5_3 = warten_bis(th, SEK, lambda c: c == neu)
        print(("Section RÜCKGELESEN ✓ " if ok else "⚠️ Section RÜCKLESEN FEHLT ") + f"md5 {md5_0} → {md5_3}")
        if not ok:
            return 2
    if zur and snip_tun:                              # Rückweg: erst Render-Zeile raus, dann Snippet löschen
        loeschen(th, SNIP)
        print("Snippet gelöscht:", lesen(th, SNIP)[0] is None)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
