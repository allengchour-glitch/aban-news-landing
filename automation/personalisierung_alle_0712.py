#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""personalisierung_alle_0712.py — E2: Personalisierungsware OHNE Eingabefeld bis zur Klärung auf DRAFT (07.12.2026, Betreiber «entscheide alles selber»; Entscheid 2 Option A der Landeseiten-QA vom 03.12.).

BEFUND (Landeseiten-QA 03.12., Nachprüfung B04; hier am 07.12. gegen den Live-Katalog neu gemessen): CJ-Artikel versprechen Name / Initialen / Gravur / Foto («Personalisiertes Armband mit Namen»,
«Hundehalsband mit Gravur», «Foto-Nachtlicht mit personalisiertem Bild»), der Shop hat aber KEIN Eingabefeld (keine Line-Item-Property, kein Upload, kein Notizfeld) und `cj_order_engine.py`
gibt keinen Kundenwunsch an CJ weiter. Wer bestellt, kann den Wunsch nirgends angeben; personalisierte Ware ist von der Rückgabe ausgeschlossen. 0 Bestellungen dieser Klasse (03.12.: alle 50 gelesen).
Am 03.12. standen die 14 ausdrücklichsten Fälle schon auf DRAFT (`personalisierung_ohne_feld_0312.py`); der Rest (≈ 206) war der Entscheid des Betreibers — am 07.12.: «Option A», also draften.

WAS ES TUT (nie löschen, nie veröffentlichen ausser im Rückweg):
  1. liest ALLE aktiven Produkte live (Seitenweise, 250 je Abruf, ≈ 4 Min.) und wendet EINE Urteilsfunktion `urteil()` an: Titel nennt ein Personalisierungs-Versprechen (personalisiert/-bar,
     «mit Gravur», gravierbar, Wunschname/-foto, «mit Namen», Namens…, Initialen) UND das Produkt liegt im Pool (aktiv, CJ-Import `cj-real`, KEIN Editor-/POD-Produkt).
  2. Ausnahmen («belassen», je mit Grund und eigenem Prüfköder im Selbsttest): Werkzeug zum Gravieren (Lötkolben-Set, Haarschneider mit Gravur-Option), Geräte-Funktion (Smartwatch-Zifferblatt, E-Ink-Hülle),
     Zubehör FÜR ein personalisiertes Teil (Leine «für personalisiertes Halsband»), Buchstabe per Variante wählbar (≥ 20 Einzelbuchstaben als Optionswerte = die Kundin wählt im Variantenfeld),
     dazu eine kleine Handliste fester Gravuren (`BELASSEN`: «Just Breathe», Sutra, Schuh-Dekor, Uhr-Gehäuse) und «Personalisierbar durch eigenes Handanlegen» (Tastenkappen).
  3. Ergänzung `ZUSAETZLICH`: 13 Artikel OHNE Titelwort, deren Beschreibung ausdrücklich Name/Foto/Buchstaben/Gravur verspricht («mit deiner eigenen Fotografie versehen», «kann auf Wunsch graviert
     werden»); der Beleg-Satz wird vor dem Schreiben LIVE gegen die Beschreibung geprüft (fehlt er, wird der Artikel nicht angefasst).
  4. Zahlen-Tor: die Menge muss bei ≈ 206 liegen (Band 150–260), sonst Abbruch ohne Schreiben (Exit 3).
  5. SCHARF: Editor-Marker-Prüfung am frischen Produkt (Abbruch bei EINEM Editor-Produkt), Sicherung (alter Status + alle Tags) → je Produkt ZUERST Tag `personalisierung-ohne-upload-0312`, DANN
     Status DRAFT (der Tag steht in `cj_versand_ch_revive.RISIKO` — kein Rückholer reaktiviert; ein Wächterlauf dazwischen sieht nie «aktiv ohne Tag»), Rücklesen per `nodes(ids:)`, danach die
     Tag-Messung mit Gegenproben (Listenabfrage UND Zählfeld, Unsinn-Filter, Positivkontrolle).
  Shopify-Schreiber nach Hausregel: gemeinsamer `gql`-Helfer mit Eimer-Etikette (`kaufwille_zeile.gql`), Sicherung, Rücklesen, Rückweg.

  python3 automation/personalisierung_alle_0712.py                  # Trockenlauf: liest, zählt, zeigt den Plan (schreibt nichts)
  python3 automation/personalisierung_alle_0712.py --liste          # Trockenlauf mit ALLEN Titeln (zu draften / belassen / fremd)
  SCHARF=1 python3 automation/personalisierung_alle_0712.py         # Sicherung, Tag + DRAFT, Rücklesen, Tag-Messung
  SCHARF=1 python3 automation/personalisierung_alle_0712.py --zurueck   # Status wie vorher (ACTIVE), Tag weg — nur die Produkte DIESES Laufs (ledger.json)
  python3 automation/personalisierung_alle_0712.py --pruefen        # eine Zeile «PERSONALISIERUNG-ALLE: …» (nur lesen, Exit 1 bei aktiven Treffern)
  SCHARF=1 python3 automation/personalisierung_alle_0712.py --nachlauf   # Wächter-Betrieb: NEUE Treffer (Neuimporte «Personalisierte …») draften, ohne Zahlen-Band, aber Deckel 40 je Lauf (ohne SCHARF: Exit 1 bei Treffern)
  python3 automation/personalisierung_alle_0712.py --messen         # nur die Tag-Messung mit Gegenproben
  python3 automation/personalisierung_alle_0712.py --selbsttest     # ohne Netz: Prüfköder, Mutationsprobe je Schutz, Nachbau-Shop mit Fehlereinspritzung

STAND (LIVE 07.12.2026, 23:27–23:35 UTC): Scan 59'031 aktive Produkte → 206 Kandidaten (193 Titel + 13 Text-Ergänzung, Erwartung ≈ 206), 13 belassen, 0 Ergänzungen ohne Beleg, 0 fremde Treffer. 206/206 geschrieben
(Tag + DRAFT) und per `nodes(ids:)` zurückgelesen. Tag-Messung vorher: 15 = aktiv 0 + Entwurf 15; nachher: 221 = aktiv 0 + Entwurf 221 (Listenabfrage; Zählfeld aktiv 0 EXACT; Gegenprobe Unsinn-Tag Liste 0, Zählfeld 0).
Direkt nach dem Schreiben zeigte die Liste einmal 220 statt 221 (Suchindex hinkt) — darum liest `messen(erwartet_gesamt=…)` nach. `title:personalis*` aktiv: nachher 6 (genau die belassenen). pod_editor_qa.mjs vorher UND nachher: 15 Editor-Produkte
(14 mit V6), 0 Befunde. Kollektionen danach (aktiv gelistet): personalisierte-armbaender 14, -ringe 3, -ketten 14, schmuck-personalisiert-gruppe 31, gravur-personalisiert 49 — Kollektionstitel/Menü «Gravur & Namen» bleiben ein eigener Schritt.

Dateien: dropship/e2-personalisierung-0712/ (sicherung/<Zeit>-vorher.json, ledger.json, belassen.json). Umlenkung für Tests: E2_ORDNER=<Wegwerf-Ordner>.
Rückweg ohne Skript: je Produkt der Sicherung `productUpdate(status: ACTIVE)` und `tagsRemove(personalisierung-ohne-upload-0312)`; die 15 Produkte vom 03.12. NICHT zurückholen (sie gehören zu `personalisierung_ohne_feld_0312.py`).
"""
import contextlib
import datetime as dt
import html as htmlmod
import io
import json
import os
import re
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

TAG = "personalisierung-ohne-upload-0312"
ORDNER = os.environ.get("E2_ORDNER") or os.path.join(REPO, "dropship", "e2-personalisierung-0712")
GRENZE_UNTEN, GRENZE_OBEN, ERWARTET = 150, 260, 206      # Abbruch ausserhalb des Bandes (Auftrag 07.12.)
MIN_SCAN = int(os.environ.get("E2_MIN_SCAN", "40000"))    # aktiver Katalog ≈ 58'900; weniger = Scan unvollständig, nichts schreiben
UNSINN_TAG = "zzz-gibt-es-nicht-0712"                     # Gegenprobe: muss 0 liefern
NACHLAUF_MAX = 40                                         # Wächter-Betrieb (--nachlauf): mehr neue Treffer je Lauf = Regel oder Katalog stimmt nicht → nichts schreiben

# ── Titel-Versprechen ──────────────────────────────────────────────────────────────────────────────────────────────────────
# Jede Regel einzeln benannt (Mutationsprobe im Selbsttest). Was KEIN Versprechen ist (Köder aus dem Bestand): «Glückwunschkarte» (wunsch ohne Wortgrenze), «Gravierte Quarzuhr»
# (Adjektiv = feste Gravur), «Individuelle Patched Jeans» / «individuellen Look» (Stilwort), «Foto» allein (Fotorahmen, Photonen-Maske, 134 Treffer fast nur Fremdbedeutung).
PROMISE = (
    ("personalisiert", re.compile(r"personalis|gepersonalis", re.I)),
    ("gravur", re.compile(r"\bmit\s+(?:[\w-]+\s+){0,5}[\w-]*gravur|\bgravur-(?:armband|ring|kette|kettchen|halsband)|gravierbar|\bnamensgravur|\bdiy[ -]+(?:laser[ -]*)?gravi|lasergravur-kette", re.I)),
    ("wunsch", re.compile(r"\bwunsch(?:name|foto|text|motiv|bild|datum|schrift|design)|\b(?:nach|auf) wunsch\b(?! (?:mit|ohne)\b)", re.I)),
    ("name", re.compile(r"\bmit\s+(?:[\w-]+\s+){0,2}namen\b|\bnamens(?:armband|kette|anh|schild|ohrstecker|buchstab)|\bfamiliennamen|\bmehrnamen|\bnamenskombination|deinem namen", re.I)),
    ("initialen", re.compile(r"\binitialen\b", re.I)),
)
# Mutierte Fassungen für die Mutationsprobe (ohne den jeweiligen Schutz): aus={"wunsch-grenze"} usw.
PROMISE_MUTANT = {
    "wunsch-grenze": ("wunsch", re.compile(r"wunsch(?:name|foto|text|motiv|bild|datum|schrift|design)|(?:nach|auf) wunsch\b", re.I)),
    "gravur-nur-mit": ("gravur", re.compile(r"gravi", re.I)),
}

# ── Ausnahmen (Titel) ──────────────────────────────────────────────────────────────────────────────────────────────────────
X_WERKZEUG = re.compile(r"haarschneider|lötkolben|graviermaschine|gravierstift|gravierfräser|gravurk[oö]pf|fräser|strickmaschine|fondant", re.I)
X_GERAET = re.compile(r"smartwatch|zifferblatt|e-ink", re.I)
X_FESTGRAVUR = re.compile(r"kristall|nachtlicht|lampe|leuchte|gravur-?(?:muster|optik|motiv|design)|3d-?laser", re.I)   # 28.12.2026: «Kristallkugel mit 3D-Lasergravur» trägt ein festes Motiv; gilt nur, wenn «gravur» das einzige Titelwort ist
X_ZUBEHOER = re.compile(r"\bfür\s+(?:ein\s+|das\s+|dein\s+|deine\s+)?personalisiert", re.I)

# Handliste: Titel verspricht «mit Gravur»/«personalisierbar», die Ware trägt aber eine FESTE Gravur bzw. ist nur durch eigenes Handanlegen personalisierbar (am 07.12. an Titel + Beschreibung gelesen).
BELASSEN = {
    "armband-just-breathe-edelstahl": "feste Gravur «Just Breathe», kein Kundenwunsch",
    "armband-hohles-herz-mit-zirkonia-630600": "feste englische Gravur («Thank you for being my Unbiological Sister») laut Beschreibung",
    "obsidian-pi-xiu-armband-mit-sutra-gravur-636600": "feste Sutra-Gravur",
    "business-schuhe-aus-kalbsleder-mit-lasergravur-746816": "Dekor-Lasergravur am Schuh",
    "vintage-quarz-herrenuhr-mit-gravur-609200": "Gehäuse ab Werk graviert (Beschreibung: «elegant graviert»)",
    "personalisierbare-tastenkappen-in-pink-braun-603100": "«personalisierbar» = die Kundin gestaltet ihre Tastatur selbst (eigenes Handanlegen)",
}

# Artikel OHNE Titelwort mit ausdrücklichem Text-Versprechen: handle → (Beleg-Regex gegen den Klartext der LIVE-Beschreibung, Kurzgrund)
ZUSAETZLICH = {
    "graviertes-armband-aus-titanstahl-610900": (r"Namens- und Erinnerungsschmuck", "Beschreibung: Namens-/Erinnerungsschmuck mit Gravur"),
    "graviertes-armband-legierung-601800": (r"persönlichen Gravur zu versehen", "Beschreibung: «mit einer persönlichen Gravur zu versehen»"),
    "individuelles-nylon-hundehalsband-57af21": (r"individuell beschriftet werden", "Beschreibung: Hundemarke «individuell beschriftet», Gravur"),
    "personliches-haustier-kissen-18c9b3": (r"deiner eigenen Fotografie", "Beschreibung: «mit deiner eigenen Fotografie versehen»"),
    "hundekragen-mit-metallbeschlag-353792": (r"mit einem Namen oder einer Zahl beschriftet", "Beschreibung: «mit einem Namen oder einer Zahl beschriftet»"),
    "halsband-mit-rosegold-schnalle-105536": (r"auf Wunsch graviert werden", "Beschreibung: «auf Wunsch graviert werden»"),
    "halsband-set-deep-denim-mit-rosegold-schnalle-003712": (r"Personalisierung mit Buchstaben", "Beschreibung: «Personalisierung mit Buchstaben»"),
    "geburtstag-stein-ring-602000": (r"mit Buchstaben, Zahlen oder Texten graviert werden", "Beschreibung: «mit Buchstaben, Zahlen oder Texten graviert»"),
    "26-buchstaben-armband-mit-geburtsstein-632300": (r"mit einem Geburtsstein und einem Buchstaben personalisiert werden", "Beschreibung: Geburtsstein + Buchstabe «personalisiert»"),
    "foto-projektionsanhanger-634700": (r"durch Lasergravierung personalisiert", "Beschreibung: «durch Lasergravierung personalisiert» (Foto)"),
    "halsband-mit-abnehmbarer-schleife-fur-hunde-621800": (r"kann personalisiert werden", "Beschreibung: «kann personalisiert werden»"),
    "18k-vergoldetes-armband-mit-ballon-buchstaben-633700": (r"26 englischen Buchstaben personalisiert", "Beschreibung: Buchstabe «personalisiert» (Optionen sind nur Farben)"),
    "geburtsstein-armband-geometrischer-wurfel-613200": (r"Personalisierbar mit einem bis sieben Geburtssteinen", "Beschreibung: «Personalisierbar mit … Geburtssteinen» (Optionen nennen nur die Zahl)"),
}

POD_TAGS = {"printful_personalized_product", "wunschdesign", "selbst-gestalten", "editor-gesperrt-nicht-live"}
EDITOR_MARKER = ("lspod-designer", "lx-v63-editor", "data-lspod")


def buchstaben_waehlbar(optionen, min_n=20):
    """True, wenn eine Option mindestens `min_n` verschiedene Einzelbuchstaben als Werte trägt (A–Z als Variante: die Kundin wählt den Buchstaben im Variantenfeld)."""
    for o in optionen or []:
        buch = {str(v).strip().upper() for v in (o.get("values") or []) if re.fullmatch(r"[A-Za-z]", str(v).strip())}
        if len(buch) >= min_n:
            return True
    return False


# ── Geburtsstein-Schmuck ohne Steinwahl (28.12.2026) ─────────────────────────────────────
# Einzelanfertigungen («Mutterring» mit 1 bis 7 Geburtssteinen, Klassenring, Namensring): die Auswahl nennt nur Metall, Ringgrösse und die ZAHL der Steine, die Bilder zeigen Musternamen
# («Kate», «Pineapple High School»). Die Kundin kann weder Monat noch Namen angeben. Erlaubt bleibt, wer den Monat oder die Steinfarbe als Auswahl führt oder im Titel einen festen Stein nennt.
STEIN = re.compile(r"geburts?tags?-?stein|geburts?-?steine?|birth ?stones?", re.I)
MONATE = {"januar", "februar", "märz", "april", "mai", "juni", "juli", "august", "september", "oktober", "november", "dezember"}
STEIN_FEST = re.compile(r"\b(?:" + "|".join(sorted(MONATE)) + r"|granat|amethyst|aquamarin|diamant|smaragd|mondstein|rubin|peridot|saphir|opal|turmalin|topas|citrin|türkis|tansanit)", re.I)
KEINE_STEINFARBE = re.compile(r"gold|silber|stahl|bicolor|platin|kupfer|metall|stein|stone|\d|gr[öo]sse|^(?:schwarz|xs|s|m|l|xl)$", re.I)


def stein_waehlbar(optionen):
    """Die Kundin kann den Stein bestimmen: ≥ 6 Monatsnamen oder ≥ 5 Steinfarben in EINER Option (Metalle, Grössen und reine Anzahlen zählen nicht)."""
    for o in optionen or []:
        w = [str(v).strip() for v in o.get("values") or []]
        if len({m for v in w for m in MONATE if m in v.lower()}) >= 6 or len({v.lower() for v in w if not KEINE_STEINFARBE.search(v)}) >= 5:
            return True
    return False


def stein_ohne_wahl(p):
    text = (p.get("title") or "") + " / " + " / ".join(str(v) for o in p.get("options") or [] for v in o.get("values") or [])
    return bool(STEIN.search(text)) and not STEIN_FEST.search(p.get("title") or "") and not stein_waehlbar(p.get("options"))


def pool_grund(p, aus=()):
    """None = im Pool; sonst der Grund, warum das Produkt nicht zur Wertung gehört."""
    if p.get("status") != "ACTIVE" and "status" not in aus:
        return "nicht aktiv"
    tags = set(p.get("tags") or [])
    if "cj-real" not in tags and "kein-cj" not in aus:
        return "kein CJ-Import"
    if (tags & POD_TAGS or any(t.startswith("pod-") for t in tags) or re.search(r"selbst ?gestalt", p.get("productType") or "", re.I)) and "pod" not in aus:
        return "Editor/POD-Produkt"
    return None


def versprechen(titel, aus=()):
    """Namen der Titel-Regeln, die ein Personalisierungs-Versprechen erkennen."""
    treffer = []
    for name, rx in PROMISE:
        mut = next((m for k, m in PROMISE_MUTANT.items() if k in aus and m[0] == name), None)
        if (mut[1] if mut else rx).search(titel or ""):
            treffer.append(name)
    return treffer


def urteil(p, aus=()):
    """(Verdikt, Grund). Verdikt: 'draft' (Titel-Versprechen), 'ergaenzung' (Text-Versprechen, Beleg noch live zu prüfen), 'belassen', 'aussen' (Versprechen, aber nicht im Pool), None (kein Versprechen).
    `aus` = Schutzbedingungen, die für die Mutationsprobe ausgebaut werden (Selbsttest)."""
    titel, h = p.get("title") or "", p.get("handle") or ""
    treffer = versprechen(titel, aus) or (["geburtsstein ohne Steinwahl"] if "stein" not in aus and h not in ZUSAETZLICH and stein_ohne_wahl(p) else [])
    g = pool_grund(p, aus)
    if g:
        return ("aussen", g) if treffer else (None, g)
    if not treffer:
        if h in ZUSAETZLICH:
            return "ergaenzung", ZUSAETZLICH[h][1]
        return None, ""
    if h in BELASSEN and "belassen" not in aus:
        return "belassen", BELASSEN[h]
    if X_WERKZEUG.search(titel) and "werkzeug" not in aus:
        return "belassen", "Werkzeug zum Gravieren, keine Personalisierung der Ware"
    if X_GERAET.search(titel) and "geraet" not in aus:
        return "belassen", "Geräte-Funktion (Zifferblatt/Screen) ohne Kundenangabe"
    if X_FESTGRAVUR.search(titel) and treffer == ["gravur"] and "festgravur" not in aus:
        return "belassen", "festes Motiv im Glas oder im Leder, keine Kundenangabe"
    if X_ZUBEHOER.search(titel) and "zubehoer" not in aus:
        return "belassen", "Zubehör FÜR ein personalisiertes Teil, selbst nicht personalisiert"
    if buchstaben_waehlbar(p.get("options")) and "buchstaben" not in aus:
        return "belassen", "Buchstabe als Variante wählbar (≥ 20 Einzelbuchstaben)"
    return "draft", "+".join(treffer)


def klartext(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h or "", flags=re.S | re.I)
    h = re.sub(r"<!--.*?-->", " ", h, flags=re.S)
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", htmlmod.unescape(h)).strip()


SG_KOLLEKTION = re.compile(r"^(?:sg-|selbst-gestalten|✏️-selbst-gestalten)")


def in_selbst_gestalten(f):
    """Handles der «Selbst gestalten»-Kollektionen (sg-*, selbst-gestalten*), in denen das frische Produkt liegt."""
    return [c.get("handle") for c in ((f.get("collections") or {}).get("nodes") or []) if SG_KOLLEKTION.match(c.get("handle") or "")]


def editor_produkt(beschr, sku=""):
    """True, wenn Beschreibung oder erste SKU auf ein Editor-/POD-Produkt deuten («Selbst gestalten» ist heilig)."""
    return any(m in (beschr or "") for m in EDITOR_MARKER) or str(sku or "").startswith("9000001_")


def band_ok(n):
    return GRENZE_UNTEN <= n <= GRENZE_OBEN


def nachlauf_deckel_ok(n):
    """Wächter-Betrieb: wenige neue Treffer sind der Normalfall; mehr als NACHLAUF_MAX heisst, dass etwas nicht stimmt."""
    return n <= NACHLAUF_MAX


# ── Shopify-Zugriff (gemeinsamer gql-Helfer mit Eimer-Etikette) ───────────────────────────────────────────────────────────
def api_standard():
    from kaufwille_zeile import gql
    return gql


Q_SCAN = '''query($c:String){ products(first:250, after:$c, query:"status:active"){ pageInfo{hasNextPage endCursor}
  nodes{ id handle title status tags vendor productType options{ name values } } } }'''
Q_NODES = '''query($i:[ID!]!){ nodes(ids:$i){ ... on Product{ id handle title status tags vendor productType descriptionHtml
  options{ name values } variants(first:1){ nodes{ sku } } collections(first:40){ nodes{ handle } } } } }'''
Q_HANDLE = 'query($h:String!){ productByHandle(handle:$h){ id handle title status tags vendor productType descriptionHtml options{ name values } variants(first:1){ nodes{ sku } } } }'
Q_LISTE = 'query($q:String!,$c:String){ products(first:250, after:$c, query:$q){ pageInfo{hasNextPage endCursor} nodes{ id handle status } } }'
Q_ZAEHL = 'query($q:String){ productsCount(query:$q){ count precision } }'
M_TAG = 'mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id,tags:$t){ userErrors{ field message } } }'
M_TAG_WEG = 'mutation($id:ID!,$t:[String!]!){ tagsRemove(id:$id,tags:$t){ userErrors{ field message } } }'
M_STATUS = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id status } userErrors{ field message } } }'


def scan(api, min_n=None, fortschritt=None):
    """Alle aktiven Produkte, seitenweise. Zu wenige Zeilen = Scan unvollständig → RuntimeError (nie mit einer Teilmenge weiterarbeiten)."""
    min_n = MIN_SCAN if min_n is None else min_n
    zeilen, cur, seiten = [], None, 0
    while True:
        d = api(Q_SCAN, {"c": cur})["products"]
        zeilen += d["nodes"]
        seiten += 1
        if fortschritt and seiten % 40 == 0:
            fortschritt(f"  … {len(zeilen)} Produkte gelesen")
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
        time.sleep(0.1)
    if len(zeilen) < min_n:
        raise RuntimeError(f"Scan unvollständig: {len(zeilen)} aktive Produkte gelesen, erwartet ≥ {min_n}. Nichts geschrieben.")
    return zeilen


def auswerten(zeilen, aus=()):
    """→ dict mit Listen: draft, ergaenzung (Handle in ZUSAETZLICH, im Pool), belassen, fremd (Versprechen, aber nicht im Pool)."""
    erg = {"draft": [], "ergaenzung": [], "belassen": [], "fremd": []}
    for p in zeilen:
        v, grund = urteil(p, aus)
        if v == "draft":
            erg["draft"].append((p, grund))
        elif v == "ergaenzung":
            erg["ergaenzung"].append((p, grund))
        elif v == "belassen":
            erg["belassen"].append((p, grund))
        elif v == "aussen":
            erg["fremd"].append((p, grund))
    return erg


def ergaenzung_pruefen(api, kandidaten):
    """Beleg-Satz je Ergänzungs-Artikel LIVE gegen die Beschreibung. → (bestaetigt [(p, grund)], offen [(handle, warum)])"""
    ok, offen = [], []
    for p, grund in kandidaten:
        h = p["handle"]
        d = (api(Q_HANDLE, {"h": h}) or {}).get("productByHandle")
        if not d:
            offen.append((h, "nicht gefunden"))
            continue
        if not re.search(ZUSAETZLICH[h][0], klartext(d.get("descriptionHtml")), re.I):
            offen.append((h, "Beleg-Satz steht nicht mehr in der Beschreibung"))
            continue
        ok.append((p, grund))
    return ok, offen


def frisch_lesen(api, ids):
    """Frische Produktdaten (inkl. Beschreibung und erster SKU) in Paketen zu 40."""
    aus = {}
    for i in range(0, len(ids), 40):
        for n in (api(Q_NODES, {"i": ids[i:i + 40]}) or {}).get("nodes") or []:
            if n:
                aus[n["id"]] = n
    return aus


def prufen_vor_schreiben(frisch, kandidaten, aus=()):
    """Jeden Kandidaten gegen die FRISCHEN Daten neu beurteilen. → (zu_schreiben [(p, grund)], uebersprungen [(handle, warum)]); wirft SystemExit(2) bei EINEM Editor-Produkt."""
    zu, uebersprungen = [], []
    for p, grund in kandidaten:
        f = frisch.get(p["id"])
        if not f:
            uebersprungen.append((p["handle"], "nicht mehr lesbar"))
            continue
        sku = ((f.get("variants") or {}).get("nodes") or [{}])[0].get("sku", "")
        if editor_produkt(f.get("descriptionHtml"), sku) or (set(f.get("tags") or []) & POD_TAGS):
            print(f"⛔ ABBRUCH: {f['handle']} ist ein Editor-/POD-Produkt (Selbst gestalten) — nichts geschrieben.")
            raise SystemExit(2)
        sg = in_selbst_gestalten(f)
        if sg:
            print(f"⛔ ABBRUCH: {f['handle']} liegt in der Kollektion «Selbst gestalten» ({', '.join(sg[:3])}) — nichts geschrieben.")
            raise SystemExit(2)
        v, g = urteil(f, aus)
        if v == "ergaenzung":
            beleg = re.search(ZUSAETZLICH[f["handle"]][0], klartext(f.get("descriptionHtml")), re.I)
            if not beleg:
                uebersprungen.append((f["handle"], "Beleg-Satz fehlt live"))
                continue
        elif v != "draft":
            uebersprungen.append((f["handle"], f"frisch anders beurteilt: {v}/{g}"))
            continue
        zu.append((f, grund))
    return zu, uebersprungen


# ── Messung: Tag mit Gegenproben ───────────────────────────────────────────────────────────────────────────────────────────
def liste(api, q):
    aus, cur = [], None
    while True:
        d = api(Q_LISTE, {"q": q, "c": cur})["products"]
        aus += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return aus
        cur = d["pageInfo"]["endCursor"]


def zaehlfeld(api, q):
    try:
        d = api(Q_ZAEHL, {"q": q})["productsCount"]
        return d["count"], d["precision"]
    except Exception as e:  # noqa: BLE001 — Messgerät darf nie die Messung ersetzen
        return None, f"Fehler: {str(e)[:60]}"


def messen(api, wiederholen=1, pause=8.0, erwartet_gesamt=None):
    """Zählt den Tag mit ZWEI Geräten (Listenabfrage = eigene Zählung, Zählfeld) und je einer Gegenprobe (Unsinn-Tag muss 0 liefern; Draft-Menge als Positivkontrolle).
    Shopifys Suchindex hinkt Schreibvorgängen Sekunden hinterher (gemessen 07.12.: direkt nach 206 Schreibvorgängen zeigte die Liste 220 statt 221): darum bis zu `wiederholen`-mal erneut
    lesen, solange noch aktive Treffer stehen ODER (mit `erwartet_gesamt`) weniger Produkte mit dem Tag gelistet sind als geschrieben wurden."""
    m = {}
    for versuch in range(max(1, wiederholen)):
        m = {
            "tag_gesamt": len(liste(api, f"tag:{TAG}")),
            "tag_aktiv": len(liste(api, f"tag:{TAG} AND status:active")),
            "tag_entwurf": len(liste(api, f"tag:{TAG} AND status:draft")),
            "unsinn_liste": len(liste(api, f"tag:{UNSINN_TAG}")),
            "unsinn_aktiv": len(liste(api, f"tag:{UNSINN_TAG} AND status:active")),
            "feld_aktiv": zaehlfeld(api, f"tag:{TAG} AND status:active"),
            "feld_unsinn": zaehlfeld(api, f"tag:{UNSINN_TAG} AND status:active"),
        }
        if (m["tag_aktiv"] == 0 and (erwartet_gesamt is None or m["tag_gesamt"] >= erwartet_gesamt)) or versuch == wiederholen - 1:
            break
        time.sleep(pause)
    m["gueltig"] = (m["unsinn_liste"] == 0 and m["unsinn_aktiv"] == 0 and m["feld_unsinn"][0] in (0, None) and m["tag_gesamt"] > 0 and m["tag_gesamt"] == m["tag_aktiv"] + m["tag_entwurf"])
    return m


def messzeile(m):
    return (f"Tag {TAG}: Liste gesamt {m['tag_gesamt']} = aktiv {m['tag_aktiv']} + Entwurf {m['tag_entwurf']} · Zählfeld aktiv {m['feld_aktiv'][0]} ({m['feld_aktiv'][1]}) · "
            f"Gegenprobe Unsinn-Tag: Liste {m['unsinn_liste']}/{m['unsinn_aktiv']}, Zählfeld {m['feld_unsinn'][0]} → Gerät {'gültig' if m['gueltig'] else 'NICHT GÜLTIG'}")


# ── Schreiben / Rücklesen / Rückweg ────────────────────────────────────────────────────────────────────────────────────────
def jetzt():
    return dt.datetime.now(dt.timezone.utc)


def _json_lesen(pfad, standard):
    try:
        with open(pfad, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return standard


def _json_schreiben(pfad, obj, exklusiv=False):
    """Atomar (erst .teil, dann os.replace). exklusiv=True überschreibt nie: eine vorhandene Sicherung bleibt, wie sie ist (FileExistsError)."""
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    if exklusiv and os.path.exists(pfad):
        raise FileExistsError(pfad)
    tmp = pfad + ".teil"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, pfad)


def freier_pfad(pfad):
    """Hängt -2, -3 … an, wenn die Datei schon existiert: eine Sicherung wird nie überschrieben, auch nicht bei zwei Läufen in derselben Sekunde."""
    wurzel, endung = os.path.splitext(pfad)
    kandidat, i = pfad, 1
    while os.path.exists(kandidat):
        i += 1
        kandidat = f"{wurzel}-{i}{endung}"
    return kandidat


def fehler_text(r, feld):
    return ((r or {}).get(feld) or {}).get("userErrors") or []


def schreiben(api, zu, ordner=None, log=print, pause=0.25):
    """Sicherung → je Produkt Tag, dann DRAFT → Ledger. → (rc, geschrieben_ids). Bei jedem userError: Produkt bleibt wie es ist bzw. nur mit Tag, rc=2."""
    ordner = ordner or ORDNER
    stempel = jetzt().strftime("%Y%m%dT%H%M%SZ")
    sich = freier_pfad(os.path.join(ordner, "sicherung", f"{stempel}-vorher.json"))
    _json_schreiben(sich, {"zeit": jetzt().isoformat(), "tag": TAG, "anzahl": len(zu), "produkte": [
        {"id": p["id"], "handle": p["handle"], "titel": p["title"], "status_vorher": p["status"], "tags_vorher": list(p.get("tags") or []), "grund": g} for p, g in zu]}, exklusiv=True)
    log(f"  Sicherung: {os.path.relpath(sich, REPO) if sich.startswith(REPO) else sich} ({len(zu)} Produkte)")
    ledger_pfad = os.path.join(ordner, "ledger.json")
    ledger = _json_lesen(ledger_pfad, {})
    rc, ids = 0, []
    for i, (p, g) in enumerate(zu, 1):
        e = fehler_text(api(M_TAG, {"id": p["id"], "t": [TAG]}), "tagsAdd")
        if e:
            log(f"  FEHLER Tag {p['handle'][:50]}: {e}")
            rc = 2
            continue
        e = fehler_text(api(M_STATUS, {"p": {"id": p["id"], "status": "DRAFT"}}), "productUpdate")
        if e:
            log(f"  FEHLER Status {p['handle'][:50]}: {e}")
            rc = 2
            continue
        ledger[p["id"]] = {"handle": p["handle"], "titel": p["title"], "status_vorher": p["status"], "tags_vorher": list(p.get("tags") or []), "grund": g, "zeit": jetzt().isoformat()}
        ids.append(p["id"])
        if i % 20 == 0:
            _json_schreiben(ledger_pfad, ledger)
            log(f"  … {i}/{len(zu)} geschrieben")
        time.sleep(pause)
    _json_schreiben(ledger_pfad, ledger)
    return rc, ids


def ruecklesen(api, ids, ziel_status="DRAFT", mit_tag=True, versuche=8, pause=2.5):
    """Liest per nodes(ids:) zurück (Ursprungswahrheit, kein Suchindex). → (ok, abweichend [(handle, status, tag_da)])"""
    abw = []
    for _ in range(versuche):
        abw = []
        for i in range(0, len(ids), 40):
            for n in (api(Q_NODES, {"i": ids[i:i + 40]}) or {}).get("nodes") or []:
                if not n:
                    continue
                tag_da = TAG in (n.get("tags") or [])
                if n.get("status") != ziel_status or tag_da != mit_tag:
                    abw.append((n.get("handle"), n.get("status"), tag_da))
        if not abw:
            return True, []
        time.sleep(pause)
    return False, abw


def zurueck(api, scharf=False, ordner=None, log=print, pause=0.25):
    """Stellt die Produkte aus ledger.json wieder her (Status wie vorher, Tag weg). Nur eigene Produkte, nie die 15 vom 03.12."""
    ordner = ordner or ORDNER
    ledger_pfad = os.path.join(ordner, "ledger.json")
    ledger = _json_lesen(ledger_pfad, {})
    if not ledger:
        log("Rückweg: kein ledger.json (oder leer) — nichts zu tun.")
        return 0, []
    frisch = frisch_lesen(api, list(ledger))
    rc, fertig = 0, []
    for pid, alt in ledger.items():
        n = frisch.get(pid)
        if not n:
            log(f"  {alt['handle'][:50]}: nicht lesbar — übersprungen")
            rc = 2
            continue
        if n["status"] == alt["status_vorher"] and TAG not in (n.get("tags") or []):
            log(f"  {alt['handle'][:50]}: schon wie vorher — nichts zu tun")
            continue
        log(f"  {alt['handle'][:50]}: {n['status']} → {alt['status_vorher']}, Tag weg" + ("" if scharf else "  (TROCKEN)"))
        if not scharf:
            continue
        e = fehler_text(api(M_STATUS, {"p": {"id": pid, "status": alt["status_vorher"]}}), "productUpdate")
        if e:
            log(f"  FEHLER Status: {e}")
            rc = 2
            continue
        e = fehler_text(api(M_TAG_WEG, {"id": pid, "t": [TAG]}), "tagsRemove")
        if e:
            log(f"  FEHLER Tag: {e}")
            rc = 2
            continue
        fertig.append(pid)
        time.sleep(pause)
    if scharf and fertig:
        ok, abw = ruecklesen(api, fertig, ziel_status="ACTIVE", mit_tag=False)
        log(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN ABWEICHEND ") + f"{len(fertig)} Produkte (ACTIVE, ohne Tag)" + ("" if ok else f": {abw[:5]}"))
        rc = rc or (0 if ok else 2)
    return rc, fertig


# ── Ausgabe ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def zusammenfassung(erg, erg_ok, erg_offen, mit_liste=False, log=print):
    draft = [(p, g) for p, g in erg["draft"]] + list(erg_ok)
    n = len(draft)
    nach_regel = {}
    for _, g in erg["draft"]:
        nach_regel[g] = nach_regel.get(g, 0) + 1
    belassen_gruende = {}
    for _, g in erg["belassen"]:
        belassen_gruende[g] = belassen_gruende.get(g, 0) + 1
    log(f"E2 Titel-Versprechen im Pool (aktiv, CJ, kein Editor): zu draften {len(erg['draft'])} + Text-Ergänzung {len(erg_ok)} = {n}   (Erwartung ≈ {ERWARTET}, Band {GRENZE_UNTEN}–{GRENZE_OBEN}: {'OK' if band_ok(n) else 'AUSSERHALB'})")
    log("  nach Regel: " + ", ".join(f"{k} {v}" for k, v in sorted(nach_regel.items(), key=lambda kv: -kv[1])))
    log(f"  belassen (Versprechen, aber kein Fall für den Entwurf): {len(erg['belassen'])} — " + "; ".join(f"{v}× {k}" for k, v in sorted(belassen_gruende.items(), key=lambda kv: -kv[1])))
    log(f"  Ergänzung ohne Beleg (nicht angefasst): {len(erg_offen)}" + (" — " + ", ".join(f"{h} ({w})" for h, w in erg_offen) if erg_offen else ""))
    log(f"  fremd (Titel-Versprechen, aber kein CJ-Import/Editor/POD → nie angefasst): {len(erg['fremd'])}" + (" — " + ", ".join(f"{p['handle'][:40]} [{g}]" for p, g in erg['fremd'][:8]) if erg["fremd"] else ""))
    if mit_liste:
        log("--- ZU DRAFTEN ---")
        for p, g in sorted(draft, key=lambda x: x[0]["title"].lower()):
            log(f"  {p['handle'][-9:]:>9} | {g[:22]:22} | {p['title'][:90]}")
        log("--- BELASSEN ---")
        for p, g in sorted(erg["belassen"], key=lambda x: x[0]["title"].lower()):
            log(f"  {p['handle'][-9:]:>9} | {g[:44]:44} | {p['title'][:70]}")
        log("--- FREMD ---")
        for p, g in erg["fremd"]:
            log(f"  {p['handle'][-9:]:>9} | {g[:22]:22} | {p['title'][:70]}")
    return n


# ── Selbsttest (ohne Netz) ─────────────────────────────────────────────────────────────────────────────────────────────────
class Nachbau:
    """Mini-Shop im Speicher mit den Abfragen/Mutationen dieses Skripts. fehler = {'tagsAdd': {2}, 'productUpdate': {3}} → der n-te Aufruf liefert userErrors; protokoll = Reihenfolge der Aufrufe."""

    def __init__(self, produkte, fehler=None, nach_ruecklesen_status=None, verzug=0):
        self.p = {x["id"]: dict(x) for x in produkte}
        self.fehler = fehler or {}
        self.zaehler = {}
        self.protokoll = []
        self.verfaelscht = nach_ruecklesen_status or {}
        self.verzug = verzug   # so viele Mal liefert die Tag-Gesamtliste ein Produkt zu wenig (Suchindex hinkt)

    def _fehl(self, name):
        self.zaehler[name] = self.zaehler.get(name, 0) + 1
        return self.zaehler[name] in self.fehler.get(name, set())

    def _knoten(self, pid):
        x = dict(self.p[pid])
        if pid in self.verfaelscht:
            x["status"] = self.verfaelscht[pid]
        x["descriptionHtml"] = x.get("descriptionHtml", "")
        x["variants"] = {"nodes": [{"sku": x.get("sku", "CJ-X")}]}
        x["collections"] = {"nodes": [{"handle": h} for h in x.get("kollektionen", [])]}
        return x

    def __call__(self, q, v=None):
        v = v or {}
        if "nodes(ids" in q:
            return {"nodes": [self._knoten(i) if i in self.p else None for i in v["i"]]}
        if "tagsAdd" in q:
            self.protokoll.append(("tagsAdd", v["id"]))
            if self._fehl("tagsAdd"):
                return {"tagsAdd": {"userErrors": [{"field": "tags", "message": "Fehler eingespritzt"}]}}
            self.p[v["id"]]["tags"] = sorted(set(self.p[v["id"]]["tags"]) | set(v["t"]))
            return {"tagsAdd": {"userErrors": []}}
        if "tagsRemove" in q:
            self.protokoll.append(("tagsRemove", v["id"]))
            if self._fehl("tagsRemove"):
                return {"tagsRemove": {"userErrors": [{"field": "tags", "message": "Fehler eingespritzt"}]}}
            self.p[v["id"]]["tags"] = [t for t in self.p[v["id"]]["tags"] if t not in v["t"]]
            return {"tagsRemove": {"userErrors": []}}
        if "productUpdate" in q:
            self.protokoll.append(("productUpdate", v["p"]["id"], v["p"].get("status")))
            if self._fehl("productUpdate"):
                return {"productUpdate": {"product": None, "userErrors": [{"field": "status", "message": "Fehler eingespritzt"}]}}
            self.p[v["p"]["id"]]["status"] = v["p"]["status"]
            return {"productUpdate": {"product": {"id": v["p"]["id"], "status": v["p"]["status"]}, "userErrors": []}}
        if "productsCount" in q:
            return {"productsCount": {"count": len(self._suche(v.get("q") or "")), "precision": "EXACT"}}
        if "products(first:250" in q and "query:$q" in q:
            gefunden = self._suche(v["q"])
            return {"products": {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": [{"id": x["id"], "handle": x["handle"], "status": x["status"]} for x in gefunden]}}
        raise AssertionError("Nachbau: unbekannte Abfrage " + q[:60])

    def _suche(self, q):
        tag = re.search(r"tag:(\S+)", q)
        st = re.search(r"status:(\w+)", q)
        aus = []
        for x in self.p.values():
            if tag and tag.group(1) not in x.get("tags", []):
                continue
            if st and x["status"].lower() != st.group(1).lower():
                continue
            aus.append(x)
        if self.verzug > 0 and q.strip() == f"tag:{TAG}" and aus:
            self.verzug -= 1
            return aus[:-1]
        return aus


def _p(handle, titel, status="ACTIVE", tags=("cj-real",), options=None, **kw):
    d = {"id": "gid://shopify/Product/" + str(abs(hash(handle)) % 10 ** 9), "handle": handle, "title": titel, "status": status, "tags": list(tags), "vendor": "LuxeStyle", "productType": "", "options": options or []}
    d.update(kw)
    return d


def selbsttest():
    fehler, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append(f"{name}: {str(ist)[:110]!r} ≠ {str(soll)[:110]!r}")

    v = lambda titel, **kw: urteil(_p("x-" + re.sub(r"\W+", "-", titel.lower())[:30], titel, **kw))[0]  # noqa: E731

    # 1) Titel-Versprechen: echte Fälle aus dem Bestand (07.12.) → draft
    for titel in ["Personalisiertes Armband mit Namen", "Hundehalsband mit Gravur", "Armband mit zwei Initialen", "Halskette mit individuellem Namen (vergoldet)", "Stahlring mit zwei Namen",
                  "Foto-Nachtlicht mit personalisiertem Bild", "Besticktes Dekokissen nach Wunsch", "Kinder-Armband aus Edelstahl, gravierbar", "Halsband mit abnehmbarer Blüte und Gravur",
                  "Kupferring mit Zirkonia und Gravur", "Muttertags-Armband mit Herz-Gravur", "Lasergravur-Kette und Armband mit DIY-Namen-Gravur", "Goldüberzogener Namensanhänger",
                  "DIY Gravur-Armband für Paare", "Nummerbild mit deinem Namen", "Personalisierbare Business-Herrenuhr", "Gestrickte Babysofadencke mit Gesticktem Namen", "Halskette mit OM-Projektion und Gravur"]:
        gleich("Versprechen: " + titel[:40], v(titel), "draft")
    # 2) KEIN Versprechen (Köder aus dem Bestand)
    for titel in ["Kreative Cartoon Meow Studenten-Glückwunschkarte", "USB-Stick «Wunschflasche» aus Holz", "Gravierte Multifunktions-Quarzuhr", "Pusteblumen-Ring «Dandelion» – filigran graviert",
                  "Individuelle Patched Jeans für Herren", "Wimpern-Set für individuelle Anwendung", "Uhren-Innenring für individuelle Gestaltung", "Kupfer Aschenbecher Graviert – Geschenkfertig",
                  "9-teiliges Fondant Gravierstift-Set", "Fräsersatz für Graviermaschinen, 15-teilig", "Tasse bedrucken & selbst gestalten · dein Foto", "Fotorahmen aus Holz zum Aufhängen",
                  "Photon Gesichtsmaske", "Baby- und Kleinkind-Set mit Monogramm", "Buchstaben-Armband aus Edelstahl", "Retro Haarschneider – Präzision für Ölfrisuren & Gravuren",
                  "Kristallkugel Luminous Galaxy 3D Laser Gravur", "Herzfotoanhänger"]:
        gleich("kein Versprechen: " + titel[:40], v(titel), None)
    gleich("auf Wunsch mit Zubehör ist keine Personalisierung", [v("Duftöl-Set mit 6 Flaschen, auf Wunsch mit Luftbefeuchter"), v("Kissen nach Wunsch bestickt")], [None, "draft"])
    gleich("festes Motiv und trotzdem personalisiert", v("Personalisierte Kristallkugel mit Gravur"), "draft")
    # 2b) Geburtsstein-Schmuck (28.12.2026, 57 Artikel im Bestand gelesen)
    st = lambda titel, *opt: urteil(_p("x-stein", titel, options=[{"name": a, "values": list(b)} for a, b in opt]))[0]  # noqa: E731
    metall, zahl, mon = ("Farbe", ["Silber", "Gold", "Roségold"]), ("Modell", ["1 Geburtsstein", "2 Geburtssteine", "3 Geburtssteine"]), ("Ausführung", ["Januar", "2 Monate", "März", "April", "Mai", "Juni", "Juli"])
    gleich("nur Zahl der Steine", st("Kupfer-Zirkon Ring", metall, zahl), "draft")
    gleich("nur Metall und Ringgrösse", st("Minimalistischer Geburtsstein-Ring", metall, ("Ringgrösse", ["49 mm (US 5)", "52 mm (US 6)", "54 mm (US 7)", "57 mm (US 8)", "60 mm (US 9)", "62 mm (US 10)"])), "draft")
    gleich("englische Lieferantenwerte", st("Persönlicher Steinring", ("Farbe", ["Bicolor-2 birthstones", "Gold-3 birthstones"])), "draft")
    gleich("ohne jede Auswahl", st("Geburtsstein-Blumenring für Mütter", ("Title", ["Default Title"])), "draft")
    gleich("Monat wählbar", st("Armband mit Geburtsstein", metall, mon), None)
    gleich("Steinfarbe wählbar", st("Geburtsstein-Halskette", metall, ("Modell", ["Dunkelgrün", "Tiefrot", "Seeblau", "Pink", "Hellgelb"])), None)
    gleich("vier Farben reichen nicht", st("Geburtsstein-Halskette", metall, ("Modell", ["Dunkelgrün", "Tiefrot", "Seeblau", "Pink"])), "draft")
    gleich("fester Stein im Titel", [st("Ring mit Amethyst, Geburtsstein im Februar", metall), st("Dezember-Geburtsstein-Kette", metall)], [None, None])
    gleich("Schmuck ohne Geburtsstein", st("Ring mit Zirkonia", metall, ("Modell", ["1 Stein", "2 Steine"])), None)
    gleich("nur im Pool", urteil(_p("x-stein", "Geburtsstein-Ring", options=[], tags=["andere"]))[0] if True else None, "aussen")
    # 3) Ausnahmen — je Köder, in dem NUR diese Bedingung entscheidet (Mutationsprobe unten)
    kod = {
        "werkzeug": _p("koeder-werkzeug", "Lötkolben-Set mit 26 Gravurköpfen"),
        "geraet": _p("koeder-geraet", "Smartwatch mit personalisierbarem Zifferblatt"),
        "festgravur": _p("koeder-festgravur", "Kristallkugel mit 3D-Lasergravur auf Holzsockel"),
        "zubehoer": _p("koeder-zubehoer", "Nylon-Hundeleine für personalisiertes Halsband"),
        "buchstaben": _p("koeder-buchstaben", "Initialen-Halskette mit Zirkonia · Buchstaben-Anhänger", options=[{"name": "Variante", "values": [chr(65 + i) for i in range(26)]}]),
        "belassen": _p("armband-just-breathe-edelstahl", "Armband «Just Breathe» · Edelstahl mit Gravur"),
    }
    for g, p in kod.items():
        gleich(f"Ausnahme {g}: belassen", urteil(p)[0], "belassen")
        gleich(f"Mutation ohne {g} kippt auf draft", urteil(p, aus={g})[0], "draft")
    # Gegenfälle zu den Ausnahmen (dürfen NICHT belassen werden)
    gleich("Buchstabenlampe-Gegenfall: 15 Design-Codes A–O sind keine Buchstabenwahl", urteil(_p("w", "Personalisierte Wanduhr für Wohnzimmer", options=[{"name": "Modell", "values": [chr(65 + i) for i in range(15)]}]))[0], "draft")
    gleich("Gegenfall «Namens-Armband mit Anhänger-Buchstabe, 4 Modelle»", urteil(_p("w2", "Personalisiertes Armband mit Anfangsbuchstabe", options=[{"name": "Modell", "values": ["A", "B", "C", "D", "E", "F"]}]))[0], "draft")
    # 4) Pool-Schutz: jede Bedingung einzeln
    t = "Personalisiertes Armband mit Namen"
    gleich("Pool: Entwurf bleibt draussen", urteil(_p("e", t, status="DRAFT"))[0:2], ("aussen", "nicht aktiv"))
    gleich("Mutation ohne status-Schutz → draft", urteil(_p("e", t, status="DRAFT"), aus={"status"})[0], "draft")
    gleich("Pool: kein CJ-Import bleibt draussen", urteil(_p("f", t, tags=("fortura",)))[0:2], ("aussen", "kein CJ-Import"))
    gleich("Mutation ohne CJ-Schutz → draft", urteil(_p("f", t, tags=("fortura",)), aus={"kein-cj"})[0], "draft")
    gleich("Pool: Editor/POD bleibt draussen (Tag)", urteil(_p("g", t, tags=("cj-real", "printful_personalized_product")))[0:2], ("aussen", "Editor/POD-Produkt"))
    gleich("Pool: Editor/POD bleibt draussen (pod-Präfix)", urteil(_p("g2", t, tags=("cj-real", "pod-mug")))[0:2], ("aussen", "Editor/POD-Produkt"))
    gleich("Mutation ohne POD-Schutz → draft", urteil(_p("g", t, tags=("cj-real", "printful_personalized_product")), aus={"pod"})[0], "draft")
    gleich("Editor-Marker in der Beschreibung", editor_produkt('<div class="lspod-designer">', ""), True)
    gleich("Editor-Marker: Sperrkasten", editor_produkt('<div data-lspod-blocked>', ""), True)
    gleich("Editor-Marker: POD-SKU", editor_produkt("", "9000001_4011"), True)
    gleich("normales Produkt ist kein Editor", editor_produkt("<p>Armband</p>", "CJ-CJLX123"), False)
    # 5) Regel-Mutationen (Wortgrenze, Wortfolge)
    gleich("wunsch: «Glückwunschkarte» (Bestand) ist kein Versprechen", versprechen("Studenten-Glückwunschkarte"), [])
    # Köder für die Wortgrenze ist erfunden (im Bestand steht keine Zusammensetzung «…wunschtext»): Glückwunsch + Text-Wort
    gleich("wunsch: «Glückwunschtext» ist kein Versprechen (Wortgrenze)", versprechen("Grusskarte mit Glückwunschtext"), [])
    gleich("Mutation ohne Wortgrenze: «Glückwunschtext» würde zum Versprechen", versprechen("Grusskarte mit Glückwunschtext", aus={"wunsch-grenze"}), ["wunsch"])
    gleich("gravur: graviertes Adjektiv ohne «mit» ist kein Versprechen", versprechen("Gravierte Quarzuhr"), [])
    gleich("Mutation gravur-nur-mit: Adjektiv würde erkannt", versprechen("Gravierte Quarzuhr", aus={"gravur-nur-mit"}), ["gravur"])
    gleich("name: «Namenskombination» ist ein Versprechen, «Markenname» nicht", [versprechen("Namenskombination Schmuck"), versprechen("Markenname Tasche")], [["name"], []])
    # 6) Ergänzung: nur mit Beleg
    h = "geburtstag-stein-ring-602000"
    gleich("Ergänzung ohne Titelwort → ergaenzung", urteil(_p(h, "Geburtstag-Stein Ring"))[0], "ergaenzung")
    gleich("Ergänzung ausserhalb des Pools → None", urteil(_p(h, "Geburtstag-Stein Ring", tags=("fortura",)))[0], None)
    gleich("alle Beleg-Regexe kompilieren", all(re.compile(rx) for rx, _ in ZUSAETZLICH.values()), True)
    gleich("13 Ergänzungen", len(ZUSAETZLICH), 13)
    gleich("Ergänzung und Ausnahmen überschneiden sich nicht", sorted(set(ZUSAETZLICH) & set(BELASSEN)), [])
    gleich("Tag-Name unverändert (steht in cj_versand_ch_revive.RISIKO)", TAG, "personalisierung-ohne-upload-0312")
    try:
        revive = open(os.path.join(HIER, "cj_versand_ch_revive.py"), encoding="utf-8").read()
        gleich("Tag steht in cj_versand_ch_revive.RISIKO (kein Rückholer reaktiviert)", TAG in revive, True)
    except OSError:
        fehler.append("cj_versand_ch_revive.py nicht lesbar")
    # 7) Zahlen-Tor
    gleich("Band: 149 raus, 150 rein, 206 rein, 260 rein, 261 raus", [band_ok(x) for x in (149, 150, 206, 260, 261)], [False, True, True, True, False])
    gleich("Nachlauf-Deckel: 0, 1, 40 ok — 41 nicht", [nachlauf_deckel_ok(x) for x in (0, 1, 40, 41)], [True, True, True, False])
    # 8) Klartext
    gleich("Klartext entfernt Skript, Kommentar, Tags", klartext("<p>a</p><script>x()</script><!-- c --><b>b&amp;c</b>"), "a b&c")
    # 9) Schreibpfad gegen den Nachbau-Shop (hermetisch: Wegwerf-Ordner, echter Ordner bleibt unberührt)
    echt_vorher = sorted(os.listdir(ORDNER)) if os.path.isdir(ORDNER) else None
    tmp = tempfile.mkdtemp(prefix="e2test-")
    try:
        ps = [_p(f"personalisiertes-armband-{i}", f"Personalisiertes Armband {i}", tags=("cj-real", "schmuck")) for i in range(4)]
        ps[0]["id"], ps[1]["id"], ps[2]["id"], ps[3]["id"] = (f"gid://shopify/Product/{900000 + i}" for i in range(4))
        shop = Nachbau(ps)
        zu = [(x, "personalisiert") for x in ps]
        rc, ids = schreiben(shop, zu, ordner=tmp, log=lambda *a: None, pause=0)
        gleich("Nachbau: rc 0 und 4 geschrieben", (rc, len(ids)), (0, 4))
        gleich("Reihenfolge: je Produkt ZUERST Tag, DANN Status", [x[0] for x in shop.protokoll[:2]], ["tagsAdd", "productUpdate"])
        gleich("Nachbau: alle DRAFT mit Tag", all(x["status"] == "DRAFT" and TAG in x["tags"] for x in shop.p.values()), True)
        ok, abw = ruecklesen(shop, ids, versuche=1, pause=0)
        gleich("Rücklesen erkennt Erfolg", (ok, abw), (True, []))
        gleich("Sicherung (alter Status + alte Tags) liegt im Wegwerf-Ordner", [os.path.isdir(os.path.join(tmp, "sicherung")), len(os.listdir(os.path.join(tmp, "sicherung")))], [True, 1])
        sj = json.load(open(os.path.join(tmp, "sicherung", os.listdir(os.path.join(tmp, "sicherung"))[0]), encoding="utf-8"))
        gleich("Sicherung trägt Status vorher ACTIVE und alte Tags", (sj["produkte"][0]["status_vorher"], sj["produkte"][0]["tags_vorher"]), ("ACTIVE", ["cj-real", "schmuck"]))
        m = messen(shop, wiederholen=1)
        gleich("Messung: aktiv 0, Entwurf 4, Gerät gültig", (m["tag_aktiv"], m["tag_entwurf"], m["gueltig"]), (0, 4, True))
        # Index-Verzug: die Gesamtliste hinkt einmal um ein Produkt; mit erwartet_gesamt wird nachgelesen, ohne nicht
        lag = Nachbau([dict(x) for x in shop.p.values()], verzug=1)
        gleich("Messung ohne Erwartung übernimmt die zu kleine Liste", messen(lag, wiederholen=3, pause=0)["tag_gesamt"], 3)
        lag2 = Nachbau([dict(x) for x in shop.p.values()], verzug=1)
        gleich("Messung mit Erwartung liest bei Index-Verzug nach (4 statt 3)", messen(lag2, wiederholen=3, pause=0, erwartet_gesamt=4)["tag_gesamt"], 4)
        # Rückweg
        rc2, fert = zurueck(shop, scharf=True, ordner=tmp, log=lambda *a: None, pause=0)
        gleich("Rückweg: rc 0, 4 zurück", (rc2, len(fert)), (0, 4))
        gleich("Rückweg: ACTIVE und Tag weg, alte Tags erhalten", all(x["status"] == "ACTIVE" and TAG not in x["tags"] and "schmuck" in x["tags"] for x in shop.p.values()), True)
        gleich("Rückweg zweiter Lauf ändert nichts", zurueck(shop, scharf=True, ordner=tmp, log=lambda *a: None, pause=0)[1], [])
        # Fehlereinspritzung: Tag-Fehler beim 2. Produkt → dieses Produkt bleibt ACTIVE und ohne Tag, rc 2
        ps2 = [_p(f"personalisierter-ring-{i}", f"Personalisierter Ring {i}") for i in range(3)]
        for i, x in enumerate(ps2):
            x["id"] = f"gid://shopify/Product/{910000 + i}"
        shop2 = Nachbau(ps2, fehler={"tagsAdd": {2}})
        tmp2 = tempfile.mkdtemp(prefix="e2test-")
        rc3, ids3 = schreiben(shop2, [(x, "personalisiert") for x in ps2], ordner=tmp2, log=lambda *a: None, pause=0)
        gleich("Fehler beim Tag: rc 2, 2 geschrieben", (rc3, len(ids3)), (2, 2))
        gleich("Fehler beim Tag: das Produkt bleibt unberührt (ACTIVE, ohne Tag)", (shop2.p[ps2[1]["id"]]["status"], TAG in shop2.p[ps2[1]["id"]]["tags"]), ("ACTIVE", False))
        # Fehler beim Status: Tag steht schon (geschützt), Status bleibt ACTIVE → Wächter meldet es, rc 2
        shop3 = Nachbau([dict(x, status="ACTIVE", tags=["cj-real"]) for x in ps2], fehler={"productUpdate": {1}})
        tmp3 = tempfile.mkdtemp(prefix="e2test-")
        rc4, ids4 = schreiben(shop3, [(x, "personalisiert") for x in ps2], ordner=tmp3, log=lambda *a: None, pause=0)
        gleich("Fehler beim Status: rc 2, Tag steht, Status ACTIVE", (rc4, len(ids4), TAG in shop3.p[ps2[0]["id"]]["tags"], shop3.p[ps2[0]["id"]]["status"]), (2, 2, True, "ACTIVE"))
        # Rücklesen erkennt Abweichung (Shop meldet nach dem Schreiben wieder ACTIVE)
        shop4 = Nachbau(ps2, nach_ruecklesen_status={ps2[0]["id"]: "ACTIVE"})
        rc5, ids5 = schreiben(shop4, [(x, "personalisiert") for x in ps2], ordner=tempfile.mkdtemp(prefix="e2test-"), log=lambda *a: None, pause=0)
        ok4, abw4 = ruecklesen(shop4, ids5, versuche=1, pause=0)
        gleich("Rücklesen erkennt verfälschten Status", (ok4, len(abw4)), (False, 1))
        # Rückweg scheitert beim Status: rc 2, Tag bleibt (kein halber Zustand ohne Schutz)
        shop5 = Nachbau(ps2)
        tmp5 = tempfile.mkdtemp(prefix="e2test-")
        schreiben(shop5, [(x, "personalisiert") for x in ps2], ordner=tmp5, log=lambda *a: None, pause=0)
        shop5.fehler = {"productUpdate": {1}}
        shop5.zaehler = {}
        rc6, fert6 = zurueck(shop5, scharf=True, ordner=tmp5, log=lambda *a: None, pause=0)
        gleich("Rückweg scheitert beim Status: rc 2, 2 von 3 zurück, das gescheiterte bleibt DRAFT MIT Tag",
               (rc6, len(fert6), shop5.p[ps2[0]["id"]]["status"], TAG in shop5.p[ps2[0]["id"]]["tags"]), (2, 2, "DRAFT", True))
        # Vor-dem-Schreiben-Prüfung: Editor-Produkt bricht ALLES ab
        frisch_ed = {ps2[0]["id"]: dict(ps2[0], descriptionHtml='<div class="lspod-designer"></div>', variants={"nodes": [{"sku": "9000001_1"}]})}
        try:
            with contextlib.redirect_stdout(io.StringIO()):   # die Abbruch-Meldung gehört nicht in die Testausgabe
                prufen_vor_schreiben(frisch_ed, [(ps2[0], "personalisiert")])
            gleich("Editor-Produkt unter den Kandidaten bricht ab", "kein Abbruch", "SystemExit")
        except SystemExit as e:
            gleich("Editor-Produkt unter den Kandidaten bricht ab (Exit 2)", e.code, 2)
        # Kollektion «Selbst gestalten» bricht ebenfalls ab (auch ohne Editor-Marker und ohne POD-Tag)
        frisch_sg = {ps2[2]["id"]: dict(ps2[2], descriptionHtml="<p>x</p>", variants={"nodes": [{"sku": "CJ-1"}]}, collections={"nodes": [{"handle": "sg-alle"}]})}
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                prufen_vor_schreiben(frisch_sg, [(ps2[2], "personalisiert")])
            gleich("Kollektion «Selbst gestalten» bricht ab", "kein Abbruch", "SystemExit")
        except SystemExit as e:
            gleich("Kollektion «Selbst gestalten» bricht ab (Exit 2)", e.code, 2)
        gleich("normale Kollektionen sind kein Selbst-gestalten", in_selbst_gestalten({"collections": {"nodes": [{"handle": "personalisierte-ringe"}, {"handle": "bestseller-unter-50"}]}}), [])
        gleich("sg-/selbst-gestalten-Kollektionen werden erkannt", in_selbst_gestalten({"collections": {"nodes": [{"handle": "sg-wohnen"}, {"handle": "selbst-gestalten-1"}, {"handle": "✏️-selbst-gestalten"}]}}), ["sg-wohnen", "selbst-gestalten-1", "✏️-selbst-gestalten"])
        gleich("productType «Selbst gestaltet» ist Editor/POD (Pool-Schutz)", urteil(_p("pt", "Personalisiertes Kissen", productType="Selbst gestaltet"))[0:2], ("aussen", "Editor/POD-Produkt"))
        # Frisch anders beurteilt (inzwischen Entwurf) wird übersprungen
        frisch_d = {ps2[1]["id"]: dict(ps2[1], status="DRAFT", descriptionHtml="", variants={"nodes": [{"sku": "CJ-1"}]})}
        gleich("inzwischen Entwurf → übersprungen", prufen_vor_schreiben(frisch_d, [(ps2[1], "personalisiert")])[0], [])
        # Scan-Schutz: zu kleine Menge
        try:
            scan(lambda q, v=None: {"products": {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": [ps2[0]]}}, min_n=40000)
            gleich("zu kleiner Scan bricht ab", "kein Abbruch", "RuntimeError")
        except RuntimeError:
            gleich("zu kleiner Scan bricht ab", True, True)
    finally:
        import shutil
        for d in [x for x in os.listdir(tempfile.gettempdir()) if x.startswith("e2test-")]:
            shutil.rmtree(os.path.join(tempfile.gettempdir(), d), ignore_errors=True)
    echt_nachher = sorted(os.listdir(ORDNER)) if os.path.isdir(ORDNER) else None
    gleich("Hermetik: der echte Ordner dropship/e2-personalisierung-0712 wurde vom Test nicht verändert", echt_nachher, echt_vorher)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(fehler) if fehler else f"OK ({n[0]} Prüfungen)"))
    return 1 if fehler else 0


# ── Hauptprogramm ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    api = api_standard()
    scharf = os.environ.get("SCHARF") == "1"
    if "--messen" in argv:
        m = messen(api)
        print(messzeile(m))
        return 0 if m["gueltig"] else 2
    if "--zurueck" in argv:
        rc, _ = zurueck(api, scharf=scharf)
        if not scharf:
            print("TROCKEN — SCHARF=1 schreibt")
        return rc
    t0 = time.time()
    zeilen = scan(api, fortschritt=print)
    print(f"Scan: {len(zeilen)} aktive Produkte in {time.time() - t0:.0f} s")
    erg = auswerten(zeilen)
    erg_ok, erg_offen = ergaenzung_pruefen(api, erg["ergaenzung"])
    if "--pruefen" in argv:
        n = len(erg["draft"]) + len(erg_ok)
        print(f"PERSONALISIERUNG-ALLE: " + ("keine aktiven Treffer (Titel-Versprechen ohne Eingabefeld sind aus dem Verkauf)" if not n else f"{n} aktive Treffer, z. B. " + ", ".join(p["handle"][:36] for p, _ in (erg["draft"] + erg_ok)[:5])))
        return 1 if n else 0
    if "--nachlauf" in argv:
        kand = erg["draft"] + erg_ok
        if not kand:
            print("PERSONALISIERUNG-ALLE: Nachlauf — keine neuen aktiven Treffer")
            return 0
        if not nachlauf_deckel_ok(len(kand)):
            print(f"⛔ Nachlauf: {len(kand)} neue Treffer sind mehr als der Deckel {NACHLAUF_MAX} — nichts geschrieben (Regel oder Katalog prüfen).")
            return 3
        print(f"Nachlauf: {len(kand)} neue Treffer: " + ", ".join(p["handle"][:40] for p, _ in kand[:8]))
        if not scharf:
            print("TROCKEN — SCHARF=1 schreibt")
            return 1
        frisch = frisch_lesen(api, [p["id"] for p, _ in kand])
        zu, uebersprungen = prufen_vor_schreiben(frisch, kand)
        if not zu:
            print("Nachlauf: nach der Frischprüfung nichts zu schreiben" + (": " + ", ".join(f"{h} ({w})" for h, w in uebersprungen[:6]) if uebersprungen else ""))
            return 0
        vorher = messen(api)
        rc, ids = schreiben(api, zu)
        ok, abw = ruecklesen(api, ids)
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN ABWEICHEND ") + f"{len(ids)} Produkte per nodes(ids:) (DRAFT + Tag)" + ("" if ok else f": {abw[:6]}"))
        nachher = messen(api, wiederholen=8, erwartet_gesamt=vorher["tag_gesamt"] + len(ids))
        print("NACHHER: " + messzeile(nachher))
        return rc or (0 if ok and nachher["tag_aktiv"] == 0 and nachher["gueltig"] else 2)
    n = zusammenfassung(erg, erg_ok, erg_offen, mit_liste="--liste" in argv)
    if not band_ok(n):
        print(f"⛔ ABBRUCH: {n} Kandidaten liegen ausserhalb des Bandes {GRENZE_UNTEN}–{GRENZE_OBEN} (Erwartung ≈ {ERWARTET}). Nichts geschrieben.")
        return 3
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt (Sicherung → Tag → DRAFT → Rücklesen → Tag-Messung)")
        return 0
    kand = erg["draft"] + erg_ok
    frisch = frisch_lesen(api, [p["id"] for p, _ in kand])
    zu, uebersprungen = prufen_vor_schreiben(frisch, kand)
    print(f"Frisch geprüft: {len(zu)} zu schreiben, {len(uebersprungen)} übersprungen" + (": " + ", ".join(f"{h} ({w})" for h, w in uebersprungen[:6]) if uebersprungen else ""))
    if not band_ok(len(zu)):
        print(f"⛔ ABBRUCH: nach der Frischprüfung {len(zu)} Kandidaten, ausserhalb des Bandes. Nichts geschrieben.")
        return 3
    vorher = messen(api)
    print("VORHER: " + messzeile(vorher))
    rc, ids = schreiben(api, zu)
    ok, abw = ruecklesen(api, ids)
    print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN ABWEICHEND ") + f"{len(ids)} Produkte per nodes(ids:) (DRAFT + Tag)" + ("" if ok else f": {abw[:6]}"))
    nachher = messen(api, wiederholen=8, erwartet_gesamt=vorher["tag_gesamt"] + len(ids))
    print("NACHHER: " + messzeile(nachher))
    belassen = [{"handle": p["handle"], "titel": p["title"], "grund": g} for p, g in erg["belassen"]]
    fremd = [{"handle": p["handle"], "titel": p["title"], "grund": g} for p, g in erg["fremd"]]
    _json_schreiben(os.path.join(ORDNER, "belassen.json"), {"zeit": jetzt().isoformat(), "belassen": belassen, "fremd": fremd, "ergaenzung_ohne_beleg": erg_offen, "uebersprungen": uebersprungen})
    if nachher["tag_aktiv"] != 0 or not nachher["gueltig"]:
        rc = rc or 2
    return rc or (0 if ok else 2)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
