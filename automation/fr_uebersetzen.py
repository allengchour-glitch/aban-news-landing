#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_uebersetzen.py — Produkte DE → FR übersetzen (kostenlos über Groq), prüfen, registrieren, zurücklesen (01.12.2026).

ANLASS: `fr_stand.py` meldete «Top-58: 54 ohne fr». Gemessen 01.12.: 28 der 53 Lücken haben GAR KEINE französische Übersetzung,
25 haben eine, aber veraltet (Deutsch wurde danach geändert: Faktenblock, Masstabelle, Meta). Zwei der letzten zwölf Bestellungen
(#1046, #1052) kamen über /fr/-Produktseiten. Betreiber 01.12. «ja» auf die Frage «58 meistbesuchte Produkte ins Französische?».

WAS ES TUT (je Produkt): title, body_html, product_type, meta_title, meta_description; Optionsnamen nur über das feste Wörterbuch.
  · Übersetzer: Groq `openai/gpt-oss-120b` (gratis, Schlüssel GROQ_API_KEY*), Sie-Form → «vous», Stil der Übersetzung vom 05.10.
  · PRÜFUNG vor dem Schreiben (sonst Produkt überspringen + Grund ins Log): HTML-Tag-Folge identisch, Zahlen identisch, keine
    deutschen Wörter, Längenverhältnis 0,6–1,8, href-Werte nur um das Präfix /fr/ verändert.
  · Schreiben: translationsRegister (digest-basiert), Ledger `dropship/_fr_uebersetzung_2026-12-01.jsonl` (resourceId,key,alt,neu,digest)
    → Rückweg `--zurueck` (stellt alt wieder her / entfernt neue). Zurücklesen: fr-Wert == neu, outdated == false.
  · POD/Editor-Produkte (Tags printful|pod|selbst-gestalten|gelato) und Kostüm-Produkte werden nie angefasst.

  python3 automation/fr_uebersetzen.py [--live] [--max N] [handle ...]     # ohne --live: Trockenlauf (übersetzt+prüft, schreibt nichts)
  Kollektionen: Handle mit Präfix «c:» (z. B. c:beauty-pflege); Ledger-Handle ebenfalls «c:…». Welche Seiten dran sind: `python3 automation/fr_stand.py`
  (Zeile «/fr-Landeseiten … mit Lücke», nach echten französischen Besuchen sortiert).
  python3 automation/fr_uebersetzen.py --selbsttest
  python3 automation/fr_uebersetzen.py --zurueck
"""
import io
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

LEDGER = os.path.join(REPO, "dropship", "_fr_uebersetzung_2026-12-01.jsonl")
MODELL = os.environ.get("FR_MODELL", "openai/gpt-oss-120b")
SPERR = re.compile(r"printful|pod|selbst-gestalten|gelato|editor", re.I)
FELDER = ("title", "body_html", "product_type", "meta_title", "meta_description")
OPTIONSNAMEN = {"Farbe": "Couleur", "Grösse": "Taille", "Ausführung": "Version", "Variante": "Variante", "Material": "Matière",
                "Stil": "Style", "Modell": "Modèle", "Muster": "Motif", "Edition": "Édition", "Grösse (EU)": "Taille (EU)"}
DEUTSCH = re.compile(r"\b(und|der|die|das|mit|für|nicht|auch|oder|wird|sind|eine?|einen?|dein|deine|Grösse|Lieferzeit|Werktage|Rückgabe|"
                     r"Versand|Farbe|Hose|Kleid|Gratis)\b")
SYSTEM = (
    "Du bist Übersetzer für einen Schweizer Online-Shop (LuxeStyle CH, Lieferung in die Schweiz und nach Liechtenstein). "
    "Übersetze den folgenden Text vom Deutschen ins Französische (Schweizer Französisch, Sie-Form → «vous», nie «tu»). "
    "Regeln: (1) Alle HTML-Tags, Attribute, Kommentare (<!-- -->), Entities (&amp;) und Emojis EXAKT unverändert lassen, nur die sichtbaren Texte übersetzen. "
    "(2) Zahlen, CHF-Beträge, Masse, Codes wie WELCOME10 und E-Mail-Adressen unverändert. "
    "(3) «Werktage» = «jours ouvrés», «Lieferzeit» = «Délai de livraison», «Rückgabe» = «retour», «Gratis-Versand» = «livraison gratuite». "
    "(4) In href-Werten: interne Links, die mit «/» oder «https://luxestyle.ch/» beginnen, bekommen das Präfix «/fr» direkt nach dem Host "
    "(«/collections/x» → «/fr/collections/x», «https://luxestyle.ch/collections/x» → «https://luxestyle.ch/fr/collections/x»); mailto: und externe Links unverändert. "
    "(5) Nichts hinzufügen, nichts weglassen, keine neuen Versprechen, keine Heilversprechen. "
    "(6) Antworte NUR mit der Übersetzung, ohne Erklärung und ohne Markdown-Zäune."
)


# ---------- Prüfung (rein) ----------
def tags(s):
    return [re.sub(r'href="[^"]*"', 'href=""', t) for t in re.findall(r"<[^>]+>", s)]


def zahlen(s):
    """Zahlen im sichtbaren Text; Dezimalkomma = Dezimalpunkt (FR «1,3 kg» = DE «1.3 kg»)."""
    return sorted(z.replace(",", ".") for z in re.findall(r"\d+(?:[.,]\d+)?", re.sub(r"<[^>]+>", " ", s)))


def hrefs_ok(de, fr):
    """Jeder FR-href entspricht dem DE-href oder dem DE-href mit /fr-Präfix."""
    a = re.findall(r'href="([^"]*)"', de)
    b = re.findall(r'href="([^"]*)"', fr)
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if x == y:
            continue
        erwartet = re.sub(r"^(https://luxestyle\.ch)?/", lambda m: (m.group(1) or "") + "/fr/", x, count=1) if re.match(r"^(https://luxestyle\.ch)?/", x) else x
        if y != erwartet:
            return False
    return True


def pruefe(feld, de, fr):
    """→ Liste der Befunde (leer = ok)."""
    f = []
    if not fr or not fr.strip():
        return ["leer"]
    if "ß" in fr:
        f.append("ß")
    if feld == "body_html":
        if tags(de) != tags(fr):
            f.append("Tag-Folge weicht ab")
        if not hrefs_ok(de, fr):
            f.append("href weicht ab")
    if zahlen(de) != zahlen(fr):
        f.append("Zahlen weichen ab")
    sichtbar = re.sub(r"<[^>]+>", " ", fr)
    treffer = DEUTSCH.findall(sichtbar)
    if len(treffer) >= 3:
        f.append(f"Deutsch-Reste {sorted(set(treffer))[:4]}")
    # 02.12.2026 (FR-Nachtbatch): «30 Tage Rückgabe» kam als «30 jours ouvrés de retour» zurück (3 von 10 Meta-Beschreibungen) — aus der Frist in Kalendertagen
    # wurde eine in Werktagen. Die Zahlenprüfung sieht das nicht (30 = 30). «jours ouvrés/ouvrables» darf nur so oft vorkommen, wie das Original «Werktag» sagt.
    n_fr = len(re.findall(r"jours?\s+ouvr(?:és|ables?)|ouvrés|ouvrables", fr, re.I))
    if n_fr > len(re.findall(r"Werktag", de, re.I)):
        f.append("Frist-Zusatz «jours ouvrés» ohne «Werktage» im Original")
    v = len(fr) / max(1, len(de))
    if not (0.6 <= v <= 1.8):
        f.append(f"Länge ×{v:.2f}")
    return f


# ---------- Groq ----------
# 06.12.2026 (Gegenlesung SEC-7): nur echte Groq-Schlüssel (gsk_ + Buchstaben/Ziffern) — dieselbe Lesart wie GSK_RE in groq_text.mjs. Ein Einfüge-Fehler (Anführungszeichen, Zeilenumbruch, Kommentar, ein fremder Schlüssel)
# kommt so gar nicht erst in die Kette und kostet keine 40 Wiederholungen.
_GSK = re.compile(r"gsk_[A-Za-z0-9]+")


def _platz_paare():
    """06.12.2026 (Betreiber «habe doch mehrere groq api»): [(Platz, Schlüssel)] aller Groq-Schlüssel in Platzreihenfolge — GROQ_API_KEY (1), …2 … …20, Alias GROQ_API_KEY_3,
    danach die Liste GROQ_API_KEYS_EXTRA (Komma/Semikolon/Leerzeichen, Plätze 21 ff.) wie in groq_text.mjs. Derselbe Schlüsseltext zählt einmal. Vorher ging jede Variable mit
    dem Präfix GROQ_API_KEY durch — die EXTRA-LISTE wäre als EIN Schlüssel (mit Kommas) in die Rotation gekommen."""
    # Gegenlesung FR-40-VERSUCHE-VIELE-SCHLUESSEL (Nebenbefund): dieselben Namen wie groq_text.mjs — Plätze 1–20 (GROQ_API_KEY, …2 … …20; Alias GROQ_API_KEY_3 und GROQ_API_KEY_6 … _20), sonst nichts. Vorher nahm der Regex auch
    # GROQ_API_KEY0, …1 und …21 ff. als Plätze (Platz 21 doppelt belegt, wenn EXTRA mitkam), die Node ignoriert.
    roh = []
    for platz in range(1, 21):
        namen = ["GROQ_API_KEY" if platz == 1 else f"GROQ_API_KEY{platz}"] + ([f"GROQ_API_KEY_{platz}"] if platz == 3 or platz >= 6 else [])
        v = next((os.environ[nm].strip() for nm in namen if os.environ.get(nm, "").strip()), "")
        if v and _GSK.fullmatch(v):
            roh.append((platz, v))
    for i, k in enumerate(k for k in re.split(r"[\s,;]+", os.environ.get("GROQ_API_KEYS_EXTRA", "")) if _GSK.fullmatch(k)):
        roh.append((21 + i, k))
    gesehen, aus = set(), []
    for platz, k in roh:
        if k not in gesehen:
            gesehen.add(k)
            aus.append((platz, k))
    return aus


def _keys():
    return [k for _, k in _platz_paare()]


def _reserviert(modell, i):
    """01.12.2026 VORRANG-RESERVE (zweitmodell.reserviert): das Bildmodell (qwen) auf dem Reserve-Schlüssel (Standard Nr. 3 = eigene
    Organisation) gehört der Social-Jury und dem Bestell-Bildvergleich. Dieser Lauf fiel nach leeren gpt-oss-Kontingenten auf qwen zurück —
    über alle Schlüssel — und hätte es dort mitgeleert (GEMESSEN 01.12.: Jury «Groq-Tageskontingent leer», Posts stundenlang aus).
    Ob Schlüssel i der Reserve-Schlüssel ist, entscheidet sein Env-Name (nicht die Position), damit fehlende Schlüssel nichts verschieben."""
    try:
        import zweitmodell as z
        paare = _platz_paare()
        return 0 <= i < len(paare) and z.reserviert(paare[i][0], modell)      # 28.12.2026: EINE Regel (auch «Neuimporte brauchen das Bildmodell», zweitmodell.import_prueft_mit_groq)
    except Exception:  # noqa: BLE001 — ohne zweitmodell keine Reserve-Aussage: lieber übersetzen als blockieren
        return False


MODELLE = [m for m in os.environ.get("FR_MODELLE", "openai/gpt-oss-120b,openai/gpt-oss-20b,qwen/qwen3.8-27b").split(",") if m]
_leer = set()   # (Modell, Schlüssel-Index), deren Tageskontingent (TPD) erschöpft ist — gilt für diesen Lauf


def groq(text, rueckmeldung=""):
    """Übersetzt per Groq. Fällt bei erschöpftem Tageskontingent (429 «per day») auf das nächste (Modell, Schlüssel) zurück,
    bei Minutenlimit (429 «per minute») wartet es. Gemessen 01.12.: gpt-oss-120b bei 3 von 5 Schlüsseln leer, 20b/qwen frei."""
    keys = _keys()
    if not keys:
        raise RuntimeError("kein GROQ_API_KEY")
    user = text if not rueckmeldung else f"{text}\n\n[Korrektur zur letzten Antwort: {rueckmeldung}]"
    # Gegenlesung FR-40-VERSUCHE-VIELE-SCHLUESSEL: jede (Modell, Schlüssel)-Kombination kann einmal als «leer» ausscheiden, dazu Luft für Minutenlimits/5xx — die feste 40 war mit fünf Schlüsseln (15 Kombinationen) grosszügig,
    # mit ≥ 20 Schlüsseln aber nach den ersten zwei Modellen verbraucht: qwen (hätte Kontingent) wurde nie gefragt, «Groq erschöpft».
    for versuch in range(len(MODELLE) * len(keys) + 25):
        kombis = [(m, i) for m in MODELLE for i in range(len(keys)) if (m, i) not in _leer and not _reserviert(m, i)]
        if not kombis:
            raise RuntimeError("Groq-Tageskontingent aller Modelle/Schlüssel erschöpft")
        m, i = kombis[versuch % min(len(kombis), len(keys))] if False else kombis[0]
        body = {"model": m, "temperature": 0.1, "max_completion_tokens": 9000,
                "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]}
        if "gpt-oss" in m:
            body["reasoning_effort"] = "low"
        req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Authorization": "Bearer " + keys[i], "Content-Type": "application/json", "User-Agent": "luxestyle-fr/1.0"})
        try:
            d = json.load(urllib.request.urlopen(req, timeout=180))
            out = (d["choices"][0]["message"].get("content") or "").strip()
            out = re.sub(r"^```(?:html)?\s*|\s*```$", "", out).strip()
            out = re.sub(r"<think>.*?</think>", "", out, flags=re.S).strip()
            if out:
                return out
        except urllib.error.HTTPError as e:
            t = e.read()[:400].decode("utf-8", "replace")
            if e.code == 429 and "per day" in t:
                _leer.add((m, i))
                continue
            if e.code in (429, 503):
                time.sleep(15)
                continue
            if e.code == 413:      # Anfrage zu gross für dieses Modell/Tier → nächste Kombination
                _leer.add((m, i))
                continue
            if e.code in (401, 403):      # 06.12.2026 (Gegenlesung SEC-3): Schlüssel widerrufen/gesperrt → ALLE Modelle dieses Schlüssels aus der Kette, die gültigen dahinter werden gefragt (vorher: raise → der tote Schlüssel blieb kombis[0])
                _leer.update((mm, i) for mm in MODELLE)
                continue
            raise
        except ValueError as e:      # ein Schlüssel, den die HTTP-Bibliothek schon lokal ablehnt (Zeilenumbruch, Nicht-Latin1): derselbe Schlüssel 40× mit 3 s Pause kostete 2 min je Aufruf. JSON-Fehler der Antwort sind etwas anderes.
            if isinstance(e, json.JSONDecodeError):
                time.sleep(3)
            else:
                _leer.update((mm, i) for mm in MODELLE)
        except Exception:  # noqa: BLE001
            time.sleep(3)
    raise RuntimeError("Groq erschöpft")


def uebersetze(feld, de):
    """Übersetzt ein Feld und prüft; ein Korrekturversuch. → (fr, befunde)"""
    fr = groq(de)
    b = pruefe(feld, de, fr)
    if b:
        fr = groq(de, "Befunde: " + "; ".join(b) + ". Halte dich EXAKT an die Regeln (Tags/Zahlen/href unverändert, alles Deutsche übersetzen).")
        b = pruefe(feld, de, fr)
    return fr, b


# ---------- Shopify ----------
def _gql():
    from seo_autopilot import gql
    return gql


def lesen(h):
    gql = _gql()
    if h.startswith("c:"):
        # Kollektion (01.12.2026): Handle mit Präfix «c:»; Felder title/body_html/meta_title/meta_description (FELDER ∩ translatableContent)
        c = gql('query($h:String!){p:collectionByIdentifier(identifier:{handle:$h}){id handle title translations(locale:"fr"){key value outdated}}}',
                {"h": h[2:]})["p"]
        if not c:
            return None
        c.update({"status": "ACTIVE", "tags": [], "productType": "", "options": [], "handle": h})
        tc = gql('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key value digest}}}', {"i": c["id"]})["t"]["translatableContent"]
        c["_tc"] = {x["key"]: x for x in tc}
        return c
    p = gql('query($h:String!){p:productByIdentifier(identifier:{handle:$h}){id handle status tags title productType descriptionHtml '
            'seo{title description} options{id name} translations(locale:"fr"){key value outdated}}}', {"h": h})["p"]
    if not p:
        return None
    tc = gql('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key value digest}}}', {"i": p["id"]})["t"]["translatableContent"]
    p["_tc"] = {x["key"]: x for x in tc}
    return p


def quelle(p):
    t = p["_tc"]
    return {k: (t[k]["value"] or "") for k in FELDER if k in t and (t[k]["value"] or "").strip()}


def registrieren(p, fr, live):
    """Schreibt die geprüften Felder; Ledger-Zeile je Feld; Rücklesen. → Anzahl geschrieben"""
    gql = _gql()
    alt = {x["key"]: x["value"] for x in p["translations"]}
    eintraege = [{"key": k, "value": v, "locale": "fr", "translatableContentDigest": p["_tc"][k]["digest"]} for k, v in fr.items()]
    if not live or not eintraege:
        return 0
    r = gql('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{field message} translations{key}}}',
            {"id": p["id"], "t": eintraege})["translationsRegister"]
    if r["userErrors"]:
        raise RuntimeError(str(r["userErrors"])[:200])
    with open(LEDGER, "a", encoding="utf-8") as f:
        for e in eintraege:
            f.write(json.dumps({"resourceId": p["id"], "handle": p["handle"], "key": e["key"], "alt": alt.get(e["key"]), "neu": e["value"],
                                "digest": e["translatableContentDigest"]}, ensure_ascii=False) + "\n")
    # Optionsnamen (Wörterbuch)
    for o in p["options"]:
        fr_name = OPTIONSNAMEN.get(o["name"])
        if not fr_name:
            continue
        tc = gql('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key value digest} translations(locale:"fr"){key value}}}', {"i": o["id"]})["t"]
        if tc["translations"]:
            continue
        d = next((x for x in tc["translatableContent"] if x["key"] == "name"), None)
        if d:
            gql('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{message}}}',
                {"id": o["id"], "t": [{"key": "name", "value": fr_name, "locale": "fr", "translatableContentDigest": d["digest"]}]})
    rl = gql('query($i:ID!){t:translatableResource(resourceId:$i){translations(locale:"fr"){key value outdated}}}', {"i": p["id"]})["t"]["translations"]
    m = {x["key"]: x for x in rl}
    fehler = [k for k, v in fr.items() if k not in m or m[k]["value"] != v or m[k]["outdated"]]
    if fehler:
        raise RuntimeError(f"Rücklesen weicht ab: {fehler}")
    return len(eintraege)


def zurueck():
    gql = _gql()
    n = 0
    zeilen = [json.loads(z) for z in open(LEDGER, encoding="utf-8")] if os.path.exists(LEDGER) else []
    for z in reversed(zeilen):
        if z.get("alt"):
            d = gql('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key digest}}}', {"i": z["resourceId"]})["t"]["translatableContent"]
            dg = next((x["digest"] for x in d if x["key"] == z["key"]), None)
            if dg:
                gql('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{message}}}',
                    {"id": z["resourceId"], "t": [{"key": z["key"], "value": z["alt"], "locale": "fr", "translatableContentDigest": dg}]})
        else:
            gql('mutation($id:ID!,$k:[String!]!){translationsRemove(resourceId:$id,translationKeys:$k,locales:["fr"]){userErrors{message}}}',
                {"id": z["resourceId"], "k": [z["key"]]})
        n += 1
    print(f"zurück: {n} Felder")


def selbsttest():
    f = []
    zaehler = [0]

    def gl(n, ist, soll):
        zaehler[0] += 1
        if ist != soll:
            f.append(f"{n}: {ist!r} ≠ {soll!r}")
    de = '<p class="a">Gratis ab CHF 50 · <a href="/collections/kleider">Kleider</a> mit 10–20 Werktage</p><!-- x -->'
    ok = '<p class="a">Livraison gratuite dès CHF 50 · <a href="/fr/collections/kleider">Robes</a> avec 10–20 jours ouvrés</p><!-- x -->'
    gl("gutes FR ok", pruefe("body_html", de, ok), [])
    gl("Tag fehlt", "Tag-Folge weicht ab" in pruefe("body_html", de, ok.replace("<!-- x -->", "")), True)
    gl("Zahl fehlt", "Zahlen weichen ab" in pruefe("body_html", de, ok.replace("CHF 50", "CHF 45")), True)
    gl("href unverändert erlaubt (wie in den Übersetzungen vom 05.10.)", "href weicht ab" in pruefe("body_html", de, ok.replace("/fr/collections", "/collections")), False)
    gl("href falsch", "href weicht ab" in pruefe("body_html", de, ok.replace("/fr/collections/kleider", "/fr/collections/x")), True)
    gl("Deutsch-Reste", any(x.startswith("Deutsch-Reste") for x in pruefe("title", "Kleid mit Hose und Gürtel für dich", "Kleid mit Hose und Gürtel für dich")), True)
    gl("leer", pruefe("title", "a", " "), ["leer"])
    gl("Länge", any(x.startswith("Länge") for x in pruefe("title", "Abendkleid Sirène mit langer Schleppe", "x")), True)
    gl("Dezimalkomma", pruefe("title", "Gewicht ca. 1.3 kg", "Poids env. 1,3 kg"), [])
    gl("mailto bleibt", pruefe("body_html", '<a href="mailto:a@b.ch">x</a>', '<a href="mailto:a@b.ch">y</a>'), [])
    gl("Host-Link", hrefs_ok('<a href="https://luxestyle.ch/collections/a">', '<a href="https://luxestyle.ch/fr/collections/a">'), True)
    gl("Sperr-Tag", bool(SPERR.search("printful-x")), True)
    # Fristen-Zusatz (02.12.2026): Kalendertage dürfen nicht zu Werktagen werden — und echte Werktage bleiben erlaubt
    de_meta = "Gratis-Versand ab CHF 50, 30 Tage Rückgabe."
    gl("Frist: «30 jours ouvrés de retour» ohne Werktag im Original → Befund",
       any(x.startswith("Frist-Zusatz") for x in pruefe("meta_description", de_meta, "Livraison gratuite dès CHF 50, 30 jours ouvrés de retour.")), True)
    gl("Frist: «30 jours ouvrés retour» (ohne «de») → Befund",
       any(x.startswith("Frist-Zusatz") for x in pruefe("meta_description", de_meta, "Livraison gratuite dès CHF 50, 30 jours ouvrés retour.")), True)
    gl("Frist: «jours ouvrables» → Befund",
       any(x.startswith("Frist-Zusatz") for x in pruefe("meta_description", de_meta, "Livraison gratuite dès CHF 50, retour sous 30 jours ouvrables.")), True)
    gl("Frist: «30 jours de retour» → ok", pruefe("meta_description", de_meta, "Livraison gratuite dès CHF 50, 30 jours de retour."), [])
    gl("Frist: DE «10–20 Werktage» → «10–20 jours ouvrés» bleibt ok",
       any(x.startswith("Frist-Zusatz") for x in pruefe("meta_description", "Lieferung in 10–20 Werktage.", "Livraison en 10–20 jours ouvrés.")), False)
    gl("Frist: ein Werktag im Original deckt nur EINEN «jours ouvrés»",
       any(x.startswith("Frist-Zusatz") for x in pruefe("body_html", "<p>10–20 Werktage, 30 Tage Rückgabe</p>", "<p>10–20 jours ouvrés, 30 jours ouvrés de retour</p>")), True)
    # Vorrang-Reserve (01.12.2026): qwen auf dem Reserve-Schlüssel (Nr. 3) ist für diesen Lauf tabu; gpt-oss dort und qwen auf den übrigen Schlüsseln nicht
    # Gegenlesung FR-SELBSTTEST-RESERVE-UMGEBUNG: auch GROQ_RESERVE_SCHLUESSEL / GROQ_MODELL_BILD isolieren — zweitmodell liest sie beim Import; setzt der Betreiber den Reserve-Platz, stünde die stündliche Kette sonst dauerhaft auf «Selbsttest rot»
    alt = {k: v for k, v in os.environ.items() if k.startswith("GROQ_API_KEY") or k in ("GROQ_VORRANG", "GROQ_RESERVE_SCHLUESSEL", "GROQ_MODELL_BILD")}
    for k in alt:
        os.environ.pop(k, None)
    q = "qwen/qwen3.8-27b"
    try:
        import zweitmodell as _zm
        _zm_alt = (_zm.RESERVE_SCHLUESSEL, _zm.GROQ_BILD, _zm.BILD_FRAGE_ZUSTAND)
        _zm.BILD_FRAGE_ZUSTAND = "/gibt/es/nicht.json"     # 28.12.2026: die Tageslage («Neuimporte brauchen das Bildmodell») darf die Fälle unten nicht umwerfen
        _zm.RESERVE_SCHLUESSEL, _zm.GROQ_BILD = 3, q       # die Vorgaben, auf die die Reserve-Fälle unten gebaut sind (zweitmodell hat die Umgebung beim Import schon gelesen)
    except Exception:  # noqa: BLE001 — ohne zweitmodell gibt es keine Reserve-Aussage (siehe _reserviert), die Fälle unten stellen das fest
        _zm = None
    try:
        for k, v in (("GROQ_API_KEY", "gsk_a"), ("GROQ_API_KEY2", "gsk_b"), ("GROQ_API_KEY3", "gsk_c"), ("GROQ_API_KEY4", "gsk_d"), ("GROQ_API_KEY5", "gsk_e")):
            os.environ[k] = v
        gl("Reserve: qwen auf Schlüssel 3 tabu", _reserviert(q, 2), True)
        gl("Reserve: gpt-oss auf Schlüssel 3 frei", _reserviert("openai/gpt-oss-120b", 2), False)
        gl("Reserve: qwen auf Schlüssel 1/2/4/5 frei", [_reserviert(q, i) for i in (0, 1, 3, 4)], [False] * 4)
        if _zm is not None:      # 28.12.2026: Google aus → das Bildmodell gehört auf allen Schlüsseln den Neuimporten, Übersetzungen nehmen die Textmodelle
            _alt_fn, _zm.import_prueft_mit_groq = _zm.import_prueft_mit_groq, lambda *a, **k: True
            gl("Google aus: qwen auf allen Schlüsseln tabu, gpt-oss frei", [_reserviert(q, 0), _reserviert(q, 4), _reserviert("openai/gpt-oss-120b", 0)], [True, True, False])
            _zm.import_prueft_mit_groq = _alt_fn
        os.environ["GROQ_VORRANG"] = "1"
        gl("Reserve: GROQ_VORRANG hebt sie auf", _reserviert(q, 2), False)
        os.environ.pop("GROQ_VORRANG")
        del os.environ["GROQ_API_KEY2"]      # fehlender Schlüssel verschiebt die Positionen: Schlüssel 3 steht dann an Index 1
        gl("Reserve folgt dem Namen, nicht der Position", [_reserviert(q, i) for i in range(4)], [False, True, False, False])
        # Mehr Schlüssel (06.12.2026): Plätze 6–20, EXTRA-Liste, Alias, Fremdvariablen, Duplikate
        for k in [k for k in os.environ if k.startswith("GROQ_API_KEY")]:
            os.environ.pop(k, None)
        for k, v in (("GROQ_API_KEY", "gsk_a"), ("GROQ_API_KEY2", "gsk_b"), ("GROQ_API_KEY_3", "gsk_c"), ("GROQ_API_KEY7", "gsk_g"), ("GROQ_API_KEY_BACKUP", "gsk_zz"),
                     ("GROQ_API_KEY9", "gsk_a"), ("GROQ_API_KEYS_EXTRA", "gsk_x, gsk_y;gsk_g nichtgsk")):
            os.environ[k] = v
        gl("Schlüssel: Plätze 1, 2, Alias 3, 7, EXTRA-Liste einzeln; Fremdvariable und Duplikat nicht", _keys(), ["gsk_a", "gsk_b", "gsk_c", "gsk_g", "gsk_x", "gsk_y"])
        gl("Reserve: Alias GROQ_API_KEY_3 ist Platz 3", [_reserviert(q, i) for i in range(6)], [False, False, True, False, False, False])
        gl("Reserve ohne GROQ_RESERVE_SCHLUESSEL-Treffer: EXTRA-Schlüssel nie reserviert", _reserviert(q, 5), False)
        # Gegenlesung SEC-7 (06.12.2026): Müll in den Zusatzplätzen und in EXTRA wird nicht zum Schlüssel (Anführungszeichen, Kommentar, Bindestrich, Zeilenumbruch im Wert)
        for k in [k for k in os.environ if k.startswith("GROQ_API_KEY")]:
            os.environ.pop(k, None)
        for k, v in (("GROQ_API_KEY", "gsk_a"), ("GROQ_API_KEY6", "nicht-ein-key"), ("GROQ_API_KEY7", 'gsk_q1"x'), ("GROQ_API_KEY8", "gsk_zeile\nzwei"),
                     ("GROQ_API_KEYS_EXTRA", '"gsk_q2","gsk_q3" # kommentar, gsk_ok1 gsk_mit-strich')):
            os.environ[k] = v
        gl("Schlüssel: nur gsk_+Buchstaben/Ziffern (Platz 1 und gsk_ok1); Anführungszeichen, Kommentar, Strich, Zeilenumbruch fallen weg", _keys(), ["gsk_a", "gsk_ok1"])
        # Gegenlesung SEC-3: tote Schlüssel (401/403, lokaler Header-Fehler) werden übersprungen, die gültigen dahinter gefragt; JSON-Fehler töten keinen Schlüssel
        for k in [k for k in os.environ if k.startswith("GROQ_API_KEY")]:
            os.environ.pop(k, None)
        for k, v in (("GROQ_API_KEY", "gsk_tot"), ("GROQ_API_KEY2", "gsk_gut")):
            os.environ[k] = v
        urlopen0, sleep0, leer0 = urllib.request.urlopen, time.sleep, set(_leer)
        gefragt = []
        schlafen = []
        time.sleep = lambda s: schlafen.append(s)

        def antwort(inhalt):
            return io.BytesIO(json.dumps({"choices": [{"message": {"content": inhalt}}]}).encode())

        def fake(plan):
            def _f(req, timeout=0):
                key = req.get_header("Authorization").replace("Bearer ", "")
                gefragt.append(key)
                r = plan(key, len(gefragt))
                if isinstance(r, Exception):
                    raise r
                return r
            return _f
        try:
            for code, wirft in ((401, None), (403, None), (None, ValueError("Invalid header value b'Bearer gsk_tot'"))):
                _leer.clear(); gefragt.clear(); schlafen.clear()
                if code:
                    tot = urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(b'{"error":{"code":"invalid_api_key"}}'))
                    urllib.request.urlopen = fake(lambda key, n, tot=tot: (tot if key == "gsk_tot" else antwort("Bonjour")))
                else:
                    urllib.request.urlopen = fake(lambda key, n, w=wirft: (w if key == "gsk_tot" else antwort("Bonjour")))
                try:
                    r = groq("hallo")
                except Exception as e:  # noqa: BLE001
                    r = "AUSNAHME " + type(e).__name__
                gl(f"tot ({code or 'Header-Fehler'}): der gültige Schlüssel liefert, der tote wird genau einmal gefragt, kein Warten", [r, gefragt.count("gsk_tot"), gefragt.count("gsk_gut"), schlafen], ["Bonjour", 1, 1, []])
            # JSON-Fehler der Antwort (ValueError-Unterklasse) ist KEIN toter Schlüssel: nach 3 s Pause wird derselbe Schlüssel erneut gefragt
            _leer.clear(); gefragt.clear(); schlafen.clear()
            urllib.request.urlopen = fake(lambda key, n: (io.BytesIO(b"{kaputt") if n == 1 else antwort("Bonjour")))
            gl("JSON-Fehler: Pause 3 s, derselbe erste Schlüssel wird wieder gefragt und liefert", [groq("hallo"), gefragt[:2], schlafen], ["Bonjour", ["gsk_tot", "gsk_tot"], [3]])
            # alle Schlüssel tot → klare Meldung statt Dauerschleife
            _leer.clear(); gefragt.clear()
            urllib.request.urlopen = fake(lambda key, n: urllib.error.HTTPError("u", 401, "x", {}, io.BytesIO(b"{}")))
            try:
                groq("hallo"); r = "keine Ausnahme"
            except RuntimeError as e:
                r = "erschöpft" in str(e)
            except Exception as e:  # noqa: BLE001 — ein Absturz hier ist ein Befund des Tests, kein Abbruch
                r = "AUSNAHME " + type(e).__name__
            gl("alle Schlüssel tot: «erschöpft»-Meldung nach genau 2 Anfragen (je Schlüssel eine), keine 40 Wiederholungen", [r, len(gefragt)], [True, 2])
            # Gegenlesung FR-40-VERSUCHE-VIELE-SCHLUESSEL: 25 Schlüssel, gpt-oss-120b/-20b am Tageslimit, qwen frei → qwen wird erreicht (vorher: nach 40 Versuchen «Groq erschöpft», qwen nie gefragt)
            for k in [k for k in os.environ if k.startswith("GROQ_API_KEY")]:
                os.environ.pop(k, None)
            os.environ["GROQ_API_KEY"] = "gsk_k01"
            for platz in range(2, 21):
                os.environ[f"GROQ_API_KEY{platz}"] = f"gsk_k{platz:02d}"
            os.environ["GROQ_API_KEYS_EXTRA"] = "gsk_e1 gsk_e2 gsk_e3 gsk_e4 gsk_e5"
            tag = urllib.error.HTTPError("u", 429, "x", {}, io.BytesIO(b'{"error":{"message":"Rate limit reached ... on tokens per day (TPD): Limit 200000"}}'))
            modelle_gefragt = []

            def viele(req, timeout=0):
                modell = json.loads(req.data)["model"]
                modelle_gefragt.append(modell)
                if "gpt-oss" in modell:
                    raise urllib.error.HTTPError("u", 429, "x", {}, io.BytesIO(b'{"error":{"message":"Rate limit reached ... on tokens per day (TPD): Limit 200000"}}'))
                return antwort("Bonjour")
            urllib.request.urlopen = viele
            _leer.clear()
            try:
                r = groq("hallo")
            except Exception as e:  # noqa: BLE001
                r = "AUSNAHME " + type(e).__name__ + ": " + str(e)[:40]
            gl("25 Schlüssel, beide gpt-oss am Tageslimit: qwen wird erreicht (51 Anfragen = 2 Modelle × 25 Schlüssel + 1)", [r, len(modelle_gefragt), len(_keys())], ["Bonjour", 51, 25])
            gl("Versuchsgrenze folgt Modellen × Schlüsseln (nicht fest 40)", [len(MODELLE) * len(_keys()) + 25 > 40, len(MODELLE) * 5 + 25], [True, 40])
            # Plätze wie in Node: nur GROQ_API_KEY, …2 … …20 (+ Alias _3, _6 … _20); …0, …1, …21 und …_2/_4/_5 sind keine Plätze
            for k in [k for k in os.environ if k.startswith("GROQ_API_KEY")]:
                os.environ.pop(k, None)
            for k, v in (("GROQ_API_KEY0", "gsk_n0"), ("GROQ_API_KEY1", "gsk_n1"), ("GROQ_API_KEY", "gsk_p1"), ("GROQ_API_KEY_2", "gsk_n2"), ("GROQ_API_KEY21", "gsk_n21"), ("GROQ_API_KEY22", "gsk_n22"),
                         ("GROQ_API_KEY_4", "gsk_n4"), ("GROQ_API_KEY5", "gsk_p5"), ("GROQ_API_KEY_20", "gsk_p20"), ("GROQ_API_KEYS_EXTRA", "gsk_x1")):
                os.environ[k] = v
            gl("Plätze: 0, 1, 21, 22 und die Alias _2/_4 sind keine Plätze; 5, _20 und EXTRA (ab Platz 21) schon", [_platz_paare()], [[(1, "gsk_p1"), (5, "gsk_p5"), (20, "gsk_p20"), (21, "gsk_x1")]])
            os.environ["GROQ_API_KEY3"], os.environ["GROQ_API_KEY_3"] = "gsk_r3", "gsk_a3"
            gl("Platz 3: der reine Name gewinnt vor dem Alias GROQ_API_KEY_3 (wie envKey(…) || envKey(…) in Node)", [p for p in _platz_paare() if p[0] == 3], [[(3, "gsk_r3")]][0])
        finally:
            urllib.request.urlopen, time.sleep = urlopen0, sleep0
            _leer.clear(); _leer.update(leer0)
    finally:
        for k in [k for k in os.environ if k.startswith("GROQ_API_KEY") or k in ("GROQ_VORRANG", "GROQ_RESERVE_SCHLUESSEL", "GROQ_MODELL_BILD")]:
            os.environ.pop(k, None)
        os.environ.update(alt)
        if _zm is not None:
            _zm.RESERVE_SCHLUESSEL, _zm.GROQ_BILD, _zm.BILD_FRAGE_ZUSTAND = _zm_alt
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f))
        return 1
    print(f"SELBSTTEST OK: {zaehler[0]}/{zaehler[0]}")
    return 0


def _trockenpfad(h):
    """Ablage der geprüften Trockenlauf-Übersetzung (Kollektions-Handle «c:x» → Datei «c_x.json»)."""
    return "/tmp/fr_trocken/" + h.replace(":", "_").replace("/", "_") + ".json"


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a:
        return selbsttest()
    if "--zurueck" in a:
        zurueck()
        return 0
    live = "--live" in a
    mx = int(a[a.index("--max") + 1]) if "--max" in a else 10**6
    handles = [x for x in a if not x.startswith("--") and not x.isdigit()]
    erledigt = set()
    if os.path.exists(LEDGER):
        erledigt = {json.loads(z)["handle"] for z in open(LEDGER, encoding="utf-8")}
    n_ok = n_skip = 0
    for h in handles:
        if n_ok >= mx:
            break
        if h in erledigt:
            continue
        p = lesen(h)
        if not p or p["status"] != "ACTIVE" or any(SPERR.search(t) for t in p["tags"]) or "Kostüme" in (p["productType"] or ""):
            print(f"  übersprungen {h[:48]}: nicht aktiv / gesperrt")
            n_skip += 1
            continue
        qu = quelle(p)
        fr, befund = {}, []
        pf = _trockenpfad(h)
        if "--aus-trocken" in a and os.path.exists(pf):
            # Ergebnis des Trockenlaufs übernehmen (spart das zweite Groq-Kontingent), aber nur, wenn der deutsche Text seither gleich blieb
            # UND jedes Feld die Prüfung noch besteht
            try:
                j = json.load(open(pf, encoding="utf-8"))
            except Exception:  # noqa: BLE001
                j = {}
            if j.get("de") == qu and j.get("fr"):
                fr = {k: v for k, v in j["fr"].items() if k in qu and not pruefe(k, qu[k], v)}
                if len(fr) == len(qu):
                    print(f"  aus Trockenlauf übernommen: {h[:48]}", flush=True)
        for k, de in qu.items():
            if k in fr:
                continue
            try:
                v, b = uebersetze(k, de)
            except Exception as e:  # noqa: BLE001
                befund.append(f"{k}: {type(e).__name__} {str(e)[:70]}")
                continue
            if b:
                befund.append(f"{k}: {'; '.join(b)}")
            else:
                fr[k] = v
        if befund:
            print(f"  ⚠️ {h[:48]}: {' | '.join(befund)[:200]}")
        if len(fr) < len(qu):
            n_skip += 1
            continue      # nur komplette Produkte schreiben (Titel ohne Text wäre ein Mischmasch)
        os.makedirs("/tmp/fr_trocken", exist_ok=True)
        json.dump({"handle": h, "de": qu, "fr": fr}, open(pf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        try:
            n = registrieren(p, fr, live)
        except Exception as e:  # noqa: BLE001
            print(f"  FEHLER {h[:48]}: {str(e)[:150]}")
            n_skip += 1
            continue
        n_ok += 1
        print(f"  {'geschrieben' if live else 'geprüft (trocken)'} {h[:48]}: {len(fr)} Felder" + (f", {n} registriert" if live else ""), flush=True)
    print(f"FERTIG: {n_ok} Produkte {'geschrieben' if live else 'geprüft'} · {n_skip} übersprungen")
    return 0


if __name__ == "__main__":
    sys.exit(main())
