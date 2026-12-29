#!/usr/bin/env python3
"""Zweites Gehirn — das Gedaechtnis der AUTOMATION, nicht der Ereignisse.

`GEDAECHTNIS-JOURNAL.md` haelt fest, WAS passiert ist. Diese Datei haelt fest, WAS LAEUFT
und ob es das tut, was die teuer gelernten Lehren verlangen. Zwei Haelften:

  --inventar   Jedes Skript in automation/: wer startet es, schreibt es ein Ledger, gibt es
               ein Log, ist es ein Waechter oder ein einmaliges Werkzeug — und die einzige
               Frage, die dieses Projekt sechsmal Geld gekostet hat: **wer startet DICH?**
  --regeln     Die Lehren als ausfuehrbare Pruefung. Eine Lehre, die nur im Journal steht,
               wird vergessen; eine Lehre als Regel meldet sich von selbst wieder.

WARUM DAS NOETIG IST (gemessen 17.09.2026):
  630 Skripte in automation/, 124 davon nennt keine andere Datei. Das Journal hat rund 400
  Abschnitte. Beides zusammen passt in keinen Kopf und in kein Kontextfenster. Genau deshalb
  ist am 16.09. ein Lieferanten-Urteil ueber 535 Klingen elf Tage lang nicht vollstreckt
  worden, und genau deshalb stand `fortura_img_runner` monatelang in der Startliste, ohne
  dass es die Datei noch gab — der Keepalive uebersprang sie mit `|| continue`, schweigend.

DIE EISERNE REGEL DIESES WERKZEUGS:
  **Jede Regel muss ihren eigenen Koeder fangen UND einen echten Fall durchlassen.**
  Schafft eine Regel das nicht, wird sie NICHT gemeldet, sondern als kaputt ausgewiesen.
  Ein Waechter, der «0» meldet, muss zeigen koennen, dass er auch «1» kann (Lehre 16.09.:
  der Klingen-Waechter meldete 0, waehrend der Koeder aktiv im Verkauf stand).

  python3 tools/zweites_gehirn.py --selbsttest   # Gegenprobe in beide Richtungen
  python3 tools/zweites_gehirn.py --regeln       # nur Befunde, Exit 1 wenn welche
  python3 tools/zweites_gehirn.py --inventar     # Ueberblick
"""
import ast, re
import os
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
AUTO = REPO / "automation"

# Namen, die einen WAECHTER ankuendigen. Ein verwaister Waechter ist gefaehrlich (er sollte
# laufen und tut es nicht); ein verwaistes Einmal-Werkzeug ist harmlos.
WAECHTER_WORT = re.compile(r"(wache|waechter|wächter|guard|pruef|prüf|kontrolle|watch|"
                           r"ampel|hygiene|qa_|_qa|scan|monitor)", re.I)
# Dateien, die mit Absicht NUR in /tmp liegen: dort stehen Geheimnisse (Hausregel).
NUR_TMP_ERLAUBT = re.compile(r"(_env|secrets|token)\.sh$", re.I)


# ═══════════════════════════════════════════════════════════════════════════════
#  Quellen einlesen
# ═══════════════════════════════════════════════════════════════════════════════
def _textdateien():
    """Alle Dateien, in denen ein Aufruf stehen koennte."""
    raus = {}
    for muster in ("*.sh", "*.md", "*.py", "*.mjs", "*.js", "*.json", "*.yml", "*.yaml"):
        for p in REPO.rglob(muster):
            if ".git/" in str(p) or "node_modules" in str(p):
                continue
            try:
                raus[p] = p.read_text(errors="replace")
            except OSError:
                pass
    return raus


def _skripte():
    raus = []
    for muster in ("*.py", "*.mjs", "*.sh"):
        raus += [p for p in AUTO.rglob(muster) if "node_modules" not in str(p)]
    return sorted(set(raus))


# ═══════════════════════════════════════════════════════════════════════════════
#  REGELN — jede aus einer datierten, teuer gelernten Lehre
#  Signatur: regel(dateien) -> Liste[(pfad, zeile, text)]
# ═══════════════════════════════════════════════════════════════════════════════
def _api_helfer(baum):
    """Funktionen, die fuer uns eine fremde Schnittstelle sprechen."""
    return [f for f in ast.walk(baum)
            if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))
            and f.name in ("gql", "api", "sh", "shopify", "cj", "rest")]


def r_stille_null(dateien):
    """17.09.2026 — gql() gab nach erschoepften Versuchen ein LEERES Ergebnis zurueck.
    Der Aufrufer rechnete mit `.get(...)` weiter und meldete «0 Produkte»: eine Null, die
    wie eine Messung aussieht und ein Ausfall ist. 25 Waechter waren betroffen."""
    treffer = []
    for p, t in dateien.items():
        if p.suffix != ".py":
            continue
        try:
            baum = ast.parse(t)
        except SyntaxError:
            continue
        for fn in _api_helfer(baum):
            ende = fn.body[-1]
            if not (isinstance(ende, ast.Return) and ende.value is not None):
                continue
            v = ende.value
            leer = ((isinstance(v, ast.Dict) and not v.keys)
                    or (isinstance(v, ast.List) and not v.elts)
                    or (isinstance(v, ast.Constant) and v.value is None))
            if leer:
                treffer.append((p, ende.lineno,
                                f"{fn.name}() endet mit einem leeren Ergebnis "
                                f"— der Aufrufer meldet daraus eine Null"))
    return treffer


def r_grund_verschluckt(dateien):
    """17.09.2026 — `except Exception: pass` in einem API-Helfer. 15 Waechter meldeten
    «Shopify antwortet nicht», ohne je zu sagen warum; der Grund war Drosselung."""
    treffer = []
    for p, t in dateien.items():
        if p.suffix != ".py":
            continue
        try:
            baum = ast.parse(t)
        except SyntaxError:
            continue
        for fn in _api_helfer(baum):
            # 22.09.2026: Ein Helfer, der den Grund IRGENDWO festhaelt (grund/letzte/reason/fehler
            # als Ziel einer Zuweisung), verschluckt ihn nicht — auch wenn er daneben ein
            # `except: pass` um eine Nebenrechnung hat (Wartezeit aus restoreRate, Vorgabe 12 s
            # steht davor). Ohne diese Ausnahme meldete die Regel nach den Geduld-Patches vom
            # 21.09. 23 gesunde Helfer krank; die Koeder-Regel «einen echten Fall durchlassen»
            # war damit verletzt.
            haelt_grund = any(isinstance(k, ast.Name) and re.match(r"(grund|letzte|reason|fehler)", k.id)
                              for n in ast.walk(fn) if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign))
                              for k in (n.targets if isinstance(n, ast.Assign) else [n.target]))
            if haelt_grund:
                continue
            for knoten in ast.walk(fn):
                if not isinstance(knoten, ast.Try):
                    continue
                for h in knoten.handlers:
                    if all(isinstance(s, ast.Pass) for s in h.body):
                        treffer.append((p, h.lineno,
                                        f"{fn.name}(): except-Zweig verschluckt den Grund"))
    return treffer


def r_pgrep_falle(dateien):
    """11.08.2026 (Lehre 1) — `pgrep -f <name>` findet die EIGENE Kommandozeile. Ein halber
    Tag toter Social-Autopilot galt als gesund. Richtig ist die argv-Pruefung:
    ps -eo args --no-headers | awk '$1=="bash" && $2 ~ /name\\.sh$/'"""
    treffer = []
    for p, t in dateien.items():
        if p.suffix != ".sh" or AUTO not in p.parents:
            continue
        for i, zeile in enumerate(t.split("\n"), 1):
            nackt = zeile.strip()
            if nackt.startswith("#") or "pgrep -f" not in nackt:
                continue          # Kommentare erklaeren die Falle, sie sind nicht die Falle
            treffer.append((p, i, f"pgrep -f statt argv-Pruefung: {nackt[:70]}"))
    return treffer


def r_nur_tmp_dauerlaeufer(dateien):
    """11.08.2026 (Lehre 2) — «Ein Dauerlaeufer, der nicht committet ist, existiert nicht.»
    Zweimal verloren. GEMESSEN 17.09.: `fortura_img_runner.sh` stand in der Startliste von
    engine_keepalive.sh, lag aber weder im Repo noch in /tmp — und wurde mit `|| continue`
    schweigend uebersprungen."""
    treffer = []
    for p, t in dateien.items():
        if p.suffix != ".sh" or AUTO not in p.parents:
            continue
        for i, zeile in enumerate(t.split("\n"), 1):
            if zeile.strip().startswith("#"):
                continue
            for pfad in re.findall(r"/tmp/([A-Za-z0-9_.-]+\.sh)", zeile):
                if NUR_TMP_ERLAUBT.search(pfad):
                    continue      # Geheimnisse gehoeren nach /tmp, nicht ins Repo
                if not (AUTO / pfad).exists():
                    treffer.append((p, i, f"/tmp/{pfad} hat keine Fassung in automation/ "
                                          f"— nach dem naechsten Wipe ist sie weg"))
        # ⚠️ KORREKTUR 17.09.2026, eine Stunde nach dem Bau dieser Regel: Die Fassung oben
        # suchte nur AUSGESCHRIEBENE Pfade — und meldete darum ausgerechnet fuer den Fall
        # «0», der sie ausgeloest hatte. engine_keepalive.sh baut den Pfad naemlich aus
        # einer Schleifenvariablen:
        #     for S in cj_queue_runner autocommit fortura_img_runner …; do
        #         QUELL="/tmp/$S.sh"
        # Mein Selbsttest bestand trotzdem, weil sein Koeder ein ausgeschriebener Pfad war.
        # **Ein Koeder, den ich mir ausdenke, prueft meine Vorstellung; ein Koeder aus dem
        # echten Fall prueft die Wirklichkeit.** Darum steht der echte Schleifenkopf jetzt
        # als Koeder im Selbsttest, und die Regel liest die Namensliste mit.
        # ⚠️ DRITTER Anlauf, und diesmal GEMESSEN statt ueberlegt. Die Regel meldete
        # zweimal 0 fuer ihren Anlassfall. Grund war keine der beiden Erklaerungen, die
        # ich mir zurechtgelegt hatte, sondern: `re.search` liefert den ERSTEN Treffer,
        # und das ist in engine_keepalive.sh `/tmp/$Q.sh` aus einer anderen Schleife —
        # also suchte die Regel nach «for Q in …», das es nicht gibt, waehrend die
        # gesuchte Liste unter «for S in …» steht. **Der erste Treffer eines Musters ist
        # nicht «der» Treffer** — dieselbe Familie wie das Dateifeld von heute Morgen,
        # wo `input[type=file]` das erste statt das richtige Feld war.
        # Also ALLE Variablen sammeln, nicht die erste nehmen.
        variablen = set(re.findall(r"/tmp/\$\{?(\w+)\}?\.sh", t))
        if not variablen:
            continue
        # ⚠️ ZWEITE Korrektur derselben Regel, zehn Minuten nach der ersten. Sie meldete
        # WIEDER 0 fuer ihren Anlassfall, weil der echte Schleifenkopf ueber zwei Zeilen
        # geht und «fortura_img_runner» auf der FORTSETZUNGSZEILE steht:
        #     for S in cj_queue_runner autocommit reel_engine_runner social_autopilot \
        #              fortura_img_runner website_hygiene_runner; do
        # Mein Koeder war beide Male ein Einzeiler — also hat der Selbsttest zweimal meine
        # VORSTELLUNG geprueft statt die Wirklichkeit. Fortsetzungszeilen werden jetzt
        # zusammengezogen, und der Koeder ist woertlich der echte, zweizeilige Kopf.
        verbunden = t.replace("\\\n", " ")
        for i, zeile in enumerate(verbunden.split("\n"), 1):
            for variable in variablen:
                kopf = re.match(rf"\s*for\s+{variable}\s+in\s+(.+?)(;|$)", zeile)
                if not kopf:
                    continue
                for name in kopf.group(1).replace("\\", " ").split():
                    if name in ("do", ";") or name.startswith("$"):
                        continue
                    if not (AUTO / f"{name}.sh").exists():
                        treffer.append((p, i, f"Startliste nennt «{name}», aber "
                                              f"automation/{name}.sh gibt es nicht "
                                              f"— es laeuft nur, solange /tmp es hat"))
    return treffer


def r_stiller_uebersprung(dateien):
    """17.09.2026 — ein Starter, der eine fehlende Engine mit `|| continue` uebergeht, meldet
    dauerhaft «alles laeuft». Fehlt etwas, muss sein NAME fallen."""
    treffer = []
    for p, t in dateien.items():
        if p.suffix != ".sh" or AUTO not in p.parents:
            continue
        zeilen = t.split("\n")
        for i, zeile in enumerate(zeilen, 1):
            nackt = zeile.strip()
            if nackt.startswith("#"):
                continue
            if not re.search(r"\[ -f \"?\$\w+\"? \] \|\| continue", nackt):
                continue
            # Faellt in den drei Zeilen davor ein echo/printf, ist der Fall benannt.
            umfeld = " ".join(z for z in zeilen[max(0, i - 4):i])
            if re.search(r"\b(echo|printf|log)\b", umfeld):
                continue
            treffer.append((p, i, "fehlende Engine wird SCHWEIGEND uebersprungen "
                                  "— kein Name, keine Meldung"))
    return treffer


def _objekt_nach(t, start):
    """Text des {...}-Literals ab Index start (erste «{»), Klammern in Strings zaehlen nicht."""
    tiefe, q, i = 0, None, start
    while i < len(t):
        c = t[i]
        if q:
            if c == "\\":
                i += 2
                continue
            if c == q:
                q = None
        elif c in "'\"`":
            q = c
        elif c == "{":
            tiefe += 1
        elif c == "}":
            tiefe -= 1
            if tiefe == 0:
                return t[start:i + 1]
        i += 1
    return t[start:start + 400]


SEO_TEIL_MARKE = "zgh:seo-teil-absichtlich"


def r_seo_teil(dateien):
    """30.09.2026 — `seo: {description: …}` OHNE title LOESCHT bei Shopify den SEO-Titel (productUpdate/
    collectionUpdate ersetzen das ganze SEO-Objekt). Gemessen: Kristall-Set-Titel weg; 25'133 von 25'183 aktiven
    Produkten im Ledger von seo_versandschwelle_fix ohne SEO-Titel, uebriger Katalog 117 von 24'050."""
    treffer = []
    for p, t in dateien.items():
        if p.suffix not in (".py", ".mjs", ".js") or AUTO not in p.parents:
            continue
        for m in re.finditer(r"""["']?\bseo["']?\s*:\s*\{""", t):
            obj = _objekt_nach(t, m.end() - 1)
            hat_t = re.search(r"""["']?\btitle["']?\s*:""", obj)
            hat_d = re.search(r"""["']?\bdescription["']?\s*:""", obj)
            if bool(hat_t) != bool(hat_d):
                zeile = t.count("\n", 0, m.start()) + 1
                zl = t.split("\n")
                # 20.10.2026: begründete Ausnahme — eine Gegenprobe gegen den FAKE-Shop (seo-optimizer_test.mjs) schickt absichtlich ein Teil-seo-Objekt, um zu zeigen,
                # dass der Fake wie Shopify nullt. Die Marke gilt nur für diese Zeile oder die Zeile davor, nie für die Datei.
                if SEO_TEIL_MARKE in zl[zeile - 1] or (zeile >= 2 and SEO_TEIL_MARKE in zl[zeile - 2]):
                    continue
                treffer.append((p, zeile, "seo-Objekt nur mit " + ("title" if hat_t else "description")
                                + " — Shopify LOESCHT das andere Feld"))
    return treffer


def r_fortura_total(dateien):
    """20.10.2026 — Bestellung #1027: `Lagerbestand Total` = Bazar (Fortura-eigener Laden) + Fortura (Lager, aus dem B2B-/Dropship-
    Bestellungen ausliefern). Die Schwingerhose stand mit Bazar 2 / Fortura 0 / Total 2 als «2 an Lager» im Shop, wurde verkauft und
    von Fortura storniert («nicht mehr an Lager»). Gemessen im Feed 20.10.: 2'999 Artikel mit Bestand NUR im Bazar. Verboten ist
    jeder ZUGRIFF auf die Spalte (`['Lagerbestand Total']`, `indexOf('Lagerbestand Total')`, `row["Lagerbestand Total"]`); die Spalte
    im Text einer Meldung oder eines Kommentars (kein `[`/`(` direkt vor dem Anführungszeichen) ist erlaubt."""
    treffer = []
    for p, t in dateien.items():
        if p.suffix not in (".py", ".mjs", ".js", ".sh") or AUTO not in p.parents:
            continue
        for m in re.finditer(r"""[\[(]\s*["']Lagerbestand Total["']""", t):
            treffer.append((p, t.count("\n", 0, m.start()) + 1,
                            "Zugriff auf «Lagerbestand Total» — Bazar-Bestand ist für Dropship nicht lieferbar, «Lagerbestand Fortura» nehmen"))
    return treffer


def r_eigene_cj_sku_regel(dateien):
    """05.12.2026 — eine EIGENE Regel für CJ-Varianten-SKUs neben der einen Quelle `automation/cj_sku.py` (seit 20.10.2026). Der Faktenblock-Nachtrag
    `cj_specs_backfill.mjs` kannte nur `^(?:CJ-)?(CJ[A-Z]{2}[0-9A-Z]{6,})$` und gab bei Optionsanhang («CJZBNSSY01993-Black», «CJYDQXHB00011-BROWN-39»)
    auf («keine-cj-sku», 237 im Ledger; cj_sku.py nennt 3'466 Varianten, die die ältere Regel nicht erkannte). Gemeldet wird jede Datei, die eine
    Regex `CJ[A-Z]{2…` schreibt UND CJ fragt (product/query, variantSku, productSku), aber `cj_sku` nirgends erwähnt."""
    treffer = []
    for p, t in dateien.items():
        if p.suffix not in (".py", ".mjs", ".js") or AUTO not in p.parents or p.name in ("cj_sku.py", "cj_sku_wache.py"):
            continue
        if re.search(r"cj_sku", t):
            continue
        m = re.search(r"CJ\[A-Z\]\{2", t)
        if m and re.search(r"product(?:/variant)?/query|variantSku|productSku", t):
            treffer.append((p, t.count("\n", 0, m.start()) + 1, "eigene CJ-SKU-Regex neben automation/cj_sku.py (abfrage() nutzen)"))
    return treffer


def r_eimer_fehlt(dateien):
    """02.10.2026 — Produkt-ANLEGER ohne Eimer-Boden. Fünf parallele `cj_category_fill`-Läufe + `cj_sku_import` (Grind seit
    01.10.) hielten den Shopify-Eimer auf ~50/2'000; cj_versand_ch_guard, sku_dup_scan und farbe_metafeld starben mit «12x gedrosselt
    (Eimer dauerhaft leer)». Wer productCreate/productSet aufruft, schreibt in Masse und muss `nachlauf` (eimer_etikette) nutzen."""
    treffer = []
    for p, t in dateien.items():
        if p.suffix not in (".py", ".mjs", ".js") or AUTO not in p.parents:
            continue
        m = re.search(r"\b(productCreate|productSet)\s*\(", t)
        if m and not re.search(r"eimer_etikette|throttleStatus|currentlyAvailable", t):
            treffer.append((p, t.count("\n", 0, m.start()) + 1, m.group(1) + " ohne Eimer-Boden (eimer_etikette.nachlauf)"))
    return treffer


def r_helfer_ohne_eimer(dateien):
    """03.10.2026 — gemeinsam genutzte gql-Helfer ohne Eimer-Boden. `heilversprechen_wache.gql` (von 5 Skripten importiert,
    darunter google_bild_tausch) wiederholte bei THROTTLED nur; während der nächtlichen Massenläufe starben farbe_metafeld und
    textbild_fix mit «12x gedrosselt (Eimer dauerhaft leer)». Ein Helfer, den ANDERE importieren, muss `nachlauf` rufen —
    sonst erbt jeder Aufrufer die Lücke. (Die Selbstprobe darf sich selbst importieren, damit sie in EINER Datei passt.)"""
    treffer = []
    for p, t in dateien.items():
        if p.suffix != ".py" or AUTO not in p.parents:
            continue
        m = re.search(r"^def gql\(.*?(?=^\S|\Z)", t, re.S | re.M)
        if not m or re.search(r"eimer_etikette|throttleStatus|currentlyAvailable|nachlauf", t):
            continue
        if not re.search(r"urlopen|curl|requests\.", m.group(0)):
            continue                                        # delegiert an einen anderen Helfer
        imp = re.compile(rf"(from {re.escape(p.stem)} import [^\n]*\bgql\b|import {re.escape(p.stem)}\b)")
        if any(imp.search(u) for u in dateien.values()):
            treffer.append((p, t.count("\n", 0, m.start()) + 1, "gemeinsamer gql-Helfer ohne Eimer-Boden (eimer_etikette.nachlauf)"))
    return treffer


def r_drossel_ungeduldig(dateien):
    """03.10.2026 — Drossel-Schleife, die nur bis zur EIGENEN Anfrage wartet. 19 Wächter rechneten
    `requestedQueryCost - currentlyAvailable`: bei leerem Eimer (16 von 2'000, gemessen 16:28) sind das < 1 s je
    Versuch — nach 12 Versuchen in ~15 s «12x gedrosselt», cj_versand_ch_guard starb so um 12:11. Gewartet wird bis
    zum Eimer-Boden (600)."""
    treffer = []
    for p, t in dateien.items():
        if p.suffix != ".py" or AUTO not in p.parents:
            continue
        for m in re.finditer(r'float\(_?k\.get\("requestedQueryCost"\) or 0\)\s*-\s*float', t):
            treffer.append((p, t.count("\n", 0, m.start()) + 1, "Drossel wartet nur auf die eigene Anfrage (max(…, 600) nehmen)"))
    return treffer


def r_fremder_bulk(dateien):
    """07.10.2026 — Bulk-Export über `currentBulkOperation` abgeholt. Das ist der ZULETZT gestartete Export der App, nicht
    der eigene: klinge_ch_wache las 47'084 statt 81'415 Produkte (Export eines anderen Wächters) und meldete «0 Handklingen
    im Verkauf», während zwei Messer ACTIVE standen. Richtig: Status über die eigene ID (`node(id:)`)."""
    treffer = []
    for p, t in dateien.items():
        if p.suffix not in (".py", ".mjs", ".js") or AUTO not in p.parents:
            continue
        if "bulkOperationRunQuery" not in t:
            continue
        # 07.10.2026 nachgeschärft: auch `currentBulkOperation(type: QUERY){…}`; gemeldet wird nur, wer die URL liest
        # (ein Status-Blick vor dem Start ist harmlos). bulkOperationCancel auf fremde Operationen fällt ebenfalls hierunter.
        for m in re.finditer(r"currentBulkOperation\s*(?:\([^)]*\))?\s*\{[^}]*\burl\b|bulkOperationCancel", t):
            treffer.append((p, t.count("\n", 0, m.start()) + 1, "Bulk-Status über currentBulkOperation — eigene ID per node(id:) abfragen"))
    return treffer


def r_kontingent_wortlaut(dateien):
    """06.10.2026 — «Prüfer leer?» am Wortlaut der Fehlermeldung entschieden. google_bild_tausch prüfte
    `"Kontingent" in str(e) or "429" in str(e)`: die Meldung heisst «Groq-Tageskontingent leer» (kleines k), und seit der
    Leer-Marke (05.10.) fehlt «HTTP 429» → 153 Adult-Bildtausche endeten als «fehler» statt Gemini allein.
    Richtig: `zweitmodell.ist_kontingent_leer(e)` (Typ zuerst, dann Wortlaut ohne Gross/Klein)."""
    treffer = []
    for p, t in dateien.items():
        if p.suffix != ".py" or AUTO not in p.parents or p.name == "zweitmodell.py":
            continue
        for m in re.finditer(r'"(?:Kontingent|Tageskontingent|Kontingent leer|Guthaben)"\s+in\s+str\(', t):
            treffer.append((p, t.count("\n", 0, m.start()) + 1, "Leer-Erkennung am Wortlaut (zweitmodell.ist_kontingent_leer nehmen)"))
    return treffer


# ── 07.12.2026 (Welle 1, bankdaten_public_main): Bankdaten im ÖFFENTLICHEN Repo ───────────────────
# Befund: auf main stand seit 27.10. eine gültige IBAN (40 Tage), das Inventar hatte «kein gültiger IBAN»
# gemeldet, weil es das STICHWORT zählte. Gemessen wird der WERT (Länge je Land + Prüfsumme mod 97).
# Gemeldet wird nie der Wert selbst, nur Land, Länge und eine 6-stellige Kennung (sha1).
IBAN_LAENGE = {"CH": 21, "LI": 21, "DE": 22, "AT": 20, "FR": 27, "IT": 27, "ES": 24, "NL": 18, "BE": 16, "GB": 22, "LU": 20}
IBAN_KAND = re.compile(r"\b[A-Z]{2}\d{2}(?:[ .\-]?[0-9A-Z]{4}){3,7}(?:[ .\-]?[0-9A-Z]{1,4})?\b")
# In Normen, Rechnern und Vorlagen weltweit gedruckte BEISPIEL-IBAN (öffentlich bekannt, kein Konto): erlaubt.
IBAN_BEISPIELE = {
    "CH9300762011623852957", "CH5604835012345678009", "DE89370400440532013000", "GB29NWBK60161331926819",
    "GB82WEST12345698765432", "AT611904300234573201", "FR1420041010050500013M02606", "IT60X0542811101000000123456",
    "LI21088100002324013AA", "ES9121000418450200051332", "NL91ABNA0417164300", "BE68539007547034", "LU280019400644750000",
    "CH4431999123000889012",   # SIX-Beispiel der QR-Rechnung (tools/test_qr_rechnung.mjs)
}
# Vorfilter für `git grep` (ERE, grob): nur Zeilen, die überhaupt nach einer IBAN aussehen können.
IBAN_VORFILTER = r"[A-Z]{2}[0-9]{2}[ .-]?[0-9A-Z]{4}[ .-]?[0-9A-Z]{4}[ .-]?[0-9A-Z]{4}"


def _iban_norm(s):
    return re.sub(r"[ .\-]", "", s).upper()


def iban_gueltig(s):
    """True nur bei bekanntem Land, passender Länge und Prüfsumme mod 97 (Zufallstreffer: 1 von 97, danach Länge+Land)."""
    z = _iban_norm(s)
    if not re.fullmatch(r"[A-Z]{2}\d{2}[0-9A-Z]{11,30}", z) or IBAN_LAENGE.get(z[:2]) != len(z):
        return False
    return int("".join(str(int(c, 36)) for c in z[4:] + z[:4])) % 97 == 1


def iban_bauen(land, bban):
    """Baut eine gültige IBAN aus Land + BBAN (für Köder im Selbsttest — so steht nie ein echter Wert im Quelltext)."""
    pz = 98 - int("".join(str(int(c, 36)) for c in bban + land + "00")) % 97
    return f"{land}{pz:02d}{bban}"


def iban_treffer(text):
    """[(zeilennummer, norm)] aller gültigen IBAN im Text, die KEINE öffentlichen Beispiele sind."""
    raus = []
    for i, zeile in enumerate(text.split("\n"), 1):
        for m in IBAN_KAND.finditer(zeile[:6000]):
            z = _iban_norm(m.group(0))
            if iban_gueltig(z) and z not in IBAN_BEISPIELE:
                raus.append((i, z))
    return raus


def _iban_maske(z):
    import hashlib
    return f"gültige {z[:2]}-IBAN ({len(z)} Zeichen, Kennung {hashlib.sha1(z.encode()).hexdigest()[:6]}, Wert nicht gedruckt)"


def r_oeffentliche_iban(dateien):
    treffer = []
    for p, t in dateien.items():
        for zeile, z in iban_treffer(t):
            treffer.append((p, zeile, _iban_maske(z)))
    return treffer


def gitgrep_iban_befunde(ausgabe, praefix="origin/main:"):
    """Wertet `git grep -I -n -E <IBAN_VORFILTER> origin/main` aus: [(pfad, zeile, maske)] (rein, testbar)."""
    raus = []
    for roh in ausgabe.split("\n"):
        if not roh.startswith(praefix):
            continue
        rest = roh[len(praefix):]
        teile = rest.split(":", 2)
        if len(teile) < 3 or not teile[1].isdigit():
            continue
        for _z, z in iban_treffer(teile[2]):
            raus.append((praefix + teile[0], int(teile[1]), _iban_maske(z)))
    return raus


def daten_befunde(dateien):
    """Zusätzlich zu den Regeln über `dateien` (nur sh/md/py/mjs/js/json/yml): ALLE verfolgten Textdateien des Arbeitsbaums
    und der Stand auf origin/main. Gibt [(name, pfad, zeile, text)] zurück; fehlt Git oder origin/main, wird still übersprungen."""
    import subprocess
    raus = []
    bekannt = {str(p.relative_to(REPO)) for p in dateien}
    BIN = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".mp4", ".mp3", ".wav", ".pdf", ".zip", ".gz", ".woff", ".woff2", ".bin", ".xlsx")
    try:
        ls = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z"], capture_output=True, timeout=120).stdout.decode("utf-8", "replace").split("\0")
    except Exception:
        ls = []
    for rel in ls:
        if not rel or rel in bekannt or rel.lower().endswith(BIN):
            continue
        try:
            t = (REPO / rel).read_text(errors="replace")
        except OSError:
            continue
        for zeile, z in iban_treffer(t):
            raus.append(("oeffentliche-iban", rel, zeile, _iban_maske(z)))
    try:
        # origin/main frisch halten (sonst misst die Wache nach dem Merge von PR #3371 weiter den alten Stand); schlägt der Abruf fehl, zählt der letzte bekannte Stand
        subprocess.run(["git", "-C", str(REPO), "fetch", "-q", "origin", "main"], capture_output=True, timeout=120)
    except Exception:
        pass
    try:
        g = subprocess.run(["git", "-C", str(REPO), "grep", "-I", "-n", "-E", IBAN_VORFILTER, "origin/main"], capture_output=True, timeout=180)
        for pf, zeile, maske in gitgrep_iban_befunde(g.stdout.decode("utf-8", "replace")):
            raus.append(("oeffentliche-iban", pf, zeile, maske))
    except Exception:
        pass
    return raus


# --- sku-suche-blind (29.12.2026) ---------------------------------------------------------------------------------------------
# Shopify zerlegt Artikelnummern an Bindestrichen: `sku:bb-*` findet auch «CJ-02574863-E51E-4CBC-BB5C-…». bigbuy_abschied.py hat so seit dem 15.09. 205 CJ-Artikel stillgelegt.
# Wer mit einem Nummern-Anfang sucht UND etwas verändert, muss die Nummer selbst prüfen (startswith / Muster mit ^). Absicht: «zgh:sku-suche-absichtlich» in die Zeile.
SKU_WILD = re.compile(r"sku:'?\"?([A-Za-z]{2,})[-_]?\*")
SKU_TUT = re.compile(r"\b(?:productUpdate|productSet|tagsAdd|tagsRemove|productDelete|productVariantsBulkUpdate|publishableUnpublish|inventorySetQuantities)\b")


def r_sku_suche_blind(dateien):
    treffer = []
    for p, t in dateien.items():
        if not str(p).endswith((".py", ".mjs", ".js")) or not SKU_TUT.search(t):
            continue
        for i, zeile in enumerate(t.split("\n"), 1):
            if zeile.lstrip().startswith(("#", "//", "*")) or "zgh:sku-suche-absichtlich" in zeile:
                continue
            for m in SKU_WILD.finditer(zeile):
                v = re.escape(m.group(1))
                if not re.search(rf"(?:startswith|startsWith)\(\s*\(?\s*['\"]{v}|\^\(?(?:\?:)?{v}", t, re.I):
                    treffer.append((p, i, f"sucht «{m.group(0)}» und verändert Artikel, ohne die Nummer selbst zu prüfen"))
    return treffer


REGELN = [
    ("stille-null", r_stille_null, "17.09.2026"),
    ("grund-verschluckt", r_grund_verschluckt, "17.09.2026"),
    ("pgrep-falle", r_pgrep_falle, "11.08.2026"),
    ("nur-tmp-dauerlaeufer", r_nur_tmp_dauerlaeufer, "11.08.2026"),
    ("stiller-uebersprung", r_stiller_uebersprung, "17.09.2026"),
    ("seo-teil", r_seo_teil, "30.09.2026"),
    ("eimer-fehlt", r_eimer_fehlt, "02.10.2026"),
    ("helfer-ohne-eimer", r_helfer_ohne_eimer, "03.10.2026"),
    ("drossel-ungeduldig", r_drossel_ungeduldig, "03.10.2026"),
    ("kontingent-wortlaut", r_kontingent_wortlaut, "06.10.2026"),
    ("fremder-bulk", r_fremder_bulk, "07.10.2026"),
    ("fortura-total", r_fortura_total, "20.10.2026"),
    ("eigene-cj-sku-regel", r_eigene_cj_sku_regel, "05.12.2026"),
    ("oeffentliche-iban", r_oeffentliche_iban, "07.12.2026"),
    ("sku-suche-blind", r_sku_suche_blind, "29.12.2026"),
]

# ═══════════════════════════════════════════════════════════════════════════════
#  SELBSTTEST — jede Regel gegen einen Koeder UND gegen einen echten Fall
# ═══════════════════════════════════════════════════════════════════════════════
KOEDER = {
    "stille-null": ("koeder.py", "def gql(q):\n    for _ in range(3):\n        pass\n    return {}\n"),
    "grund-verschluckt": ("koeder.py", "def gql(q):\n    try:\n        x = 1\n    except Exception:\n        pass\n    return x\n"),
    "pgrep-falle": ("automation/koeder.sh", 'pgrep -f "social_autopilot" && echo laeuft\n'),
    # Der ECHTE Fall aus engine_keepalive.sh, nicht ein ausgedachter Literal-Pfad:
    "nur-tmp-dauerlaeufer": ("automation/koeder.sh",
                             'for S in cj_queue_runner autocommit \\\n'
                             '         gibt_es_nicht_xyz website_hygiene_runner; do\n'
                             '  QUELL="/tmp/$S.sh"\ndone\n'),
    "stiller-uebersprung": ("automation/koeder.sh", 'QUELL=/tmp/x.sh\n[ -f "$QUELL" ] || continue\n'),
    # Der ECHTE Fall aus seo_versandschwelle_fix.py (bis 30.09.):
    "seo-teil": ("automation/koeder.py", '# zgh:seo-teil-absichtlich\nok = {"seo": {"title": "t"}}\n\ngql(M,\n    {"i": {"id": p["id"], "seo": {"description": neu}}})\n'),
    # Der ECHTE Fall aus cj_sku_import.mjs (bis 02.10.): Anleger ohne Eimer-Boden.
    "eimer-fehlt": ("automation/koeder.mjs", "const r = await sgql(t, `mutation($p:ProductCreateInput!){productCreate(product:$p){product{id}}}`, {p});\n"),
    # Der ECHTE Fall aus heilversprechen_wache.py (bis 03.10.): Helfer, den andere importieren, nur THROTTLED-Wiederholung.
    "helfer-ohne-eimer": ("automation/koeder_helfer.py",
                          "# from koeder_helfer import gql\ndef gql(q, v=None):\n    out = subprocess.run(['curl', URL]).stdout\n"
                          "    d = json.loads(out)\n    return d\n"),
    "drossel-ungeduldig": ("automation/koeder_drossel.py",
                           '_fehlt = float(_k.get("requestedQueryCost") or 0) - float(_t.get("currentlyAvailable") or 0)\n'),
    # Der ECHTE Fall aus google_bild_tausch.py (bis 06.10.):
    "kontingent-wortlaut": ("automation/koeder_kont.py",
                            'if os.environ.get("EIN_MODELL") == "1" and ("Kontingent" in str(e) or "429" in str(e)):\n'),
    # Der ECHTE Fall aus klinge_ch_wache.py (bis 07.10.):
    "fremder-bulk": ("automation/koeder_bulk.py",
                     'gql("mutation{bulkOperationRunQuery(query:Q){bulkOperation{id}}}")\nc = gql("{currentBulkOperation{status url}}")\n'),
    # Der ECHTE Fall aus fortura_bestand_sync.mjs / fortura_import*.mjs (bis 20.10.):
    "fortura-total": ("automation/koeder_ft.mjs", "const COL = { stock: ['Lagerbestand Total'] };\nconst i = header.indexOf('Lagerbestand Total');\n"),
    # Der ECHTE Fall aus cj_specs_backfill.mjs (bis 05.12.): eigene Regex, Optionsanhang unbekannt.
    # Der ECHTE Fall (bigbuy_abschied.py bis 29.12.2026): Auswahl per Suche, Stilllegung ohne Blick auf die Nummer
    "sku-suche-blind": ("automation/koeder_sku_suche.py", 'AUSWAHL = "status:active AND (tag:bigbuy OR sku:bb-*)"\nfor p in gql(Q, {"q": AUSWAHL}):\n    gql("mutation{productUpdate(input:{status:DRAFT}){userErrors{message}}}")\n'),
    "eigene-cj-sku-regel": ("automation/koeder_sku.mjs", "const mVar = s.match(/^(?:CJ-)?(CJ[A-Z]{2}[0-9A-Z]{6,})$/i);\nawait cj(`product/variant/query?productSku=${mVar[1]}`);\n"),
    # Der ECHTE Fall (STAND-ARCHIV.md Z.839 auf main, 27.10.–07.12.): Inhaber, Institut und eine GÜLTIGE IBAN in einer Zeile (Wert hier gebaut, nicht der echte).
    "oeffentliche-iban": ("dropship/koeder_bank.md", "Konto: " + iban_bauen("CH", "00230230123456789")[:4] + " " + iban_bauen("CH", "00230230123456789")[4:8] + " " + iban_bauen("CH", "00230230123456789")[8:] + " (Inhaber …)\n"),
}
# Echte Faelle, die NICHT gemeldet werden duerfen — sonst meldet die Regel Gesundes krank.
ECHT = {
    "stille-null": ("koeder.py", "def gql(q):\n    for _ in range(3):\n        pass\n    raise RuntimeError('Grund')\n"),
    # Echt: der Grund wird festgehalten — UND daneben darf ein `except: pass` um eine Nebenrechnung stehen (21.09.-Muster).
    "grund-verschluckt": ("koeder.py", "def gql(q):\n    grund = ''\n    wartezeit = 12.0\n    try:\n        wartezeit = 1 / 0\n    except Exception:\n        pass\n    try:\n        x = 1\n    except Exception as e:\n        grund = str(e)\n    return x\n"),
    "pgrep-falle": ("automation/koeder.sh", '# pgrep -f ist eine Falle, siehe Lehre 1\nps -eo args | awk \'$2 ~ /x\\.sh$/\'\n'),
    # Echt: beide Namen liegen im Repo, der Env-Pfad gehoert mit Absicht nur nach /tmp.
    "nur-tmp-dauerlaeufer": ("automation/koeder.sh",
                             'for S in autocommit social_autopilot; do\n  QUELL="/tmp/$S.sh"\ndone\n'
                             'setsid bash /tmp/secrets_env.sh &\n'),
    "stiller-uebersprung": ("automation/koeder.sh", 'QUELL=/tmp/x.sh\necho "fehlt: $QUELL"\n[ -f "$QUELL" ] || continue\n'),
    # Echt: beide Felder, Titel als f-String mit {…} (die Klammer im String darf das Objekt nicht beenden).
    "seo-teil": ("automation/koeder.py", 'x = {"i": {"id": c["id"], "seo": {"title": f"{titel} | LuxeStyle",\n    "description": besch}}}\n'
                 '# zgh:seo-teil-absichtlich\ny = {"seo": {"title": "nur titel"}}\nz = {"seo": {"description": "d"}}  // zgh:seo-teil-absichtlich\n'),
    "eimer-fehlt": ("automation/koeder.mjs", "import { nachlauf } from './eimer_etikette.mjs';\nconst r = await sgql(t, `mutation{productCreate(product:$p){product{id}}}`);\n"),
    # Echt: derselbe Helfer MIT nachlauf (heutige Fassung) — und ein Delegierer ohne eigenes HTTP (kollektion_doppel.py).
    "helfer-ohne-eimer": ("automation/koeder_helfer.py",
                          "# from koeder_helfer import gql\nfrom eimer_etikette import nachlauf as _nachlauf\n"
                          "def gql(q, v=None):\n    d = json.loads(subprocess.run(['curl', URL]).stdout)\n    _nachlauf(d)\n    return d\n"),
    "drossel-ungeduldig": ("automation/koeder_drossel.py",
                           '_fehlt = max(float(_k.get("requestedQueryCost") or 0), 600.0) - float(_t.get("currentlyAvailable") or 0)\n'),
    "kontingent-wortlaut": ("automation/koeder_kont.py",
                            'if os.environ.get("EIN_MODELL") == "1" and zweitmodell.ist_kontingent_leer(e):\n'),
    "fremder-bulk": ("automation/koeder_bulk.py",
                     'gql("mutation{bulkOperationRunQuery(query:Q){bulkOperation{id}}}")\nc = gql("query($i:ID!){node(id:$i){... on BulkOperation{status url}}}")\n'),
    # Echt: die richtige Spalte, daneben die falsche nur im Kommentar und im Text einer Fehlermeldung.
    "fortura-total": ("automation/koeder_ft.mjs", "const COL = { stock: ['Lagerbestand Fortura'] };   // NIE 'Lagerbestand Total' (Bazar)\n"
                      "console.error(`kein Rückfall auf 'Lagerbestand Total'.`);\n"),
    # Echt: dieselbe Regex, aber die gemeinsame Quelle ist eingebunden (heutige Fassung von cj_specs_backfill.mjs).
    "sku-suche-blind": ("automation/koeder_sku_suche.py", 'AUSWAHL = "status:active AND sku:bb-*"\nNUMMER = re.compile(r"^(?:bb[-_]|csv-v)", re.I)\nfor p in gql(Q, {"q": AUSWAHL}):\n    if NUMMER.match(p["sku"]): gql("mutation{productUpdate(input:{status:DRAFT}){userErrors{message}}}")\n'),
    "eigene-cj-sku-regel": ("automation/koeder_sku.mjs", "// Optionsanhang kennt nur cj_sku.abfrage\nconst q = spawnSync('python3', ['-c', 'import cj_sku; cj_sku.abfrage(1)']);\n"
                            "const mVar = s.match(/^(?:CJ-)?(CJ[A-Z]{2}[0-9A-Z]{6,})$/i);\nawait cj(`product/variant/query?productSku=${mVar[1]}`);\n"),
    # Echt: das Wort IBAN ohne Wert, eine Zahl mit falscher Prüfsumme und eine öffentliche Beispiel-IBAN (Normenseite) dürfen nicht melden.
    "oeffentliche-iban": ("dropship/koeder_bank.md", "IBAN: im Zahlungsfeld eintragen\nFalsch: " + iban_bauen("CH", "00230230123456789")[:-1] + "0\nBeispiel: " + iban_bauen("CH", "00762011623852957") + "\n"
                          "Zu lang: " + iban_bauen("CH", "002302301234567890") + "\nUnbekanntes Land: " + iban_bauen("XX", "00230230123456789") + "\n"),
}


def selbsttest():
    fehler = []
    for name, regel, _datum in REGELN:
        for richtung, quelle, muss_finden in (("Koeder", KOEDER, True), ("Echt", ECHT, False)):
            if name not in quelle:
                fehler.append(f"{name}: kein {richtung}-Fall hinterlegt")
                continue
            rel, inhalt = quelle[name]
            p = REPO / rel
            gefunden = bool(regel({p: inhalt}))
            if gefunden != muss_finden:
                fehler.append(f"{name}: {richtung}-Fall "
                              + ("NICHT gefangen" if muss_finden else "faelschlich gemeldet"))
    # git-grep-Auswertung (origin/main): Köder = Zeile mit gültiger IBAN, Echt = Beispiel-IBAN, falsche Prüfsumme, nur das Wort.
    _gut = iban_bauen("CH", "00230230123456789")
    _bsp = iban_bauen("CH", "00762011623852957")
    _roh = (f"origin/main:dropship/a.md:7:Konto {_gut} (Inhaber)\n"
            f"origin/main:dropship/b.md:3:Beispiel {_bsp}\n"
            f"origin/main:dropship/c.md:9:Falsch {_gut[:-1]}0\n"
            f"origin/main:dropship/d.md:2:IBAN im Feld eintragen\n"
            "origin/test:dropship/e.md:5:" + _gut + "\n")      # gleich lang wie das Präfix, aber ein anderer Stand: darf nicht zählen
    _erg = gitgrep_iban_befunde(_roh)
    if [(a, b) for a, b, _m in _erg] != [("origin/main:dropship/a.md", 7)]:
        fehler.append(f"git-grep-Auswertung: erwartet nur a.md:7, bekam {[(a, b) for a, b, _m in _erg]}")
    if any(_gut in m or _gut[4:] in m for _a, _b, m in _erg):
        fehler.append("git-grep-Auswertung: der IBAN-Wert steht im Befundtext (darf nie gedruckt werden)")
    if sum(1 for _ in iban_treffer(f"{_gut[:4]} {_gut[4:8]} {_gut[8:12]} {_gut[12:16]} {_gut[16:20]} {_gut[20:]}")) != 1:
        fehler.append("IBAN mit Leerzeichen-Gruppen nicht erkannt")
    if not all(iban_gueltig(b) for b in IBAN_BEISPIELE):
        fehler.append("IBAN_BEISPIELE enthaelt einen Wert mit falscher Pruefsumme (Tippfehler)")
    print(f"Regeln: {len(REGELN)} · Pruefungen: {len(REGELN) * 2 + 4}")
    if fehler:
        for f in fehler:
            print("  ❌", f)
        print("SELBSTTEST ROT — es wird NICHTS gemeldet, solange eine Regel ihre eigene "
              "Gegenprobe nicht besteht.")
        return 1
    print("✅ Jede Regel faengt ihren Koeder und laesst den echten Fall durch.")
    return 0


# ═══════════════════════════════════════════════════════════════════════════════
def regeln_laufen(still=False):
    if selbsttest() != 0:
        return 2
    dateien = _textdateien()
    gesamt = 0
    print()
    for name, regel, datum in REGELN:
        t = regel(dateien)
        gesamt += len(t)
        if not t:
            print(f"✅ {name:24} 0")
            continue
        print(f"⚠️  {name:24} {len(t)}  (Lehre {datum})")
        for p, zeile, text in sorted(t)[:8]:
            print(f"      {p.relative_to(REPO)}:{zeile}  {text}")
        if len(t) > 8:
            print(f"      … und {len(t) - 8} weitere")
    daten = daten_befunde(dateien)
    gesamt += len(daten)
    if daten:
        print(f"⚠️  {'oeffentliche-iban (alle Dateitypen + origin/main)':24} {len(daten)}  (Lehre 07.12.2026)")
        for _n, pf, zeile, text in sorted(daten)[:8]:
            print(f"      {pf}:{zeile}  {text}")
    else:
        print(f"✅ {'oeffentliche-iban (+Dateitypen, origin/main)':24} 0")
    print(f"\nBEFUNDE: {gesamt}")
    return 1 if gesamt else 0


BASIS = REPO / "dropship" / "_zweites_gehirn_basis.txt"


def _alle_befunde(dateien):
    raus = []
    for name, regel, _d in REGELN:
        for pf, zeile, text in regel(dateien):
            raus.append(f"{name}\t{pf.relative_to(REPO)}\t{text[:80]}")
    for name, pf, _zeile, text in daten_befunde(dateien):      # 07.12.2026: alle Dateitypen + Stand auf origin/main
        raus.append(f"{name}\t{pf}\t{text[:80]}")
    return sorted(set(raus))          # ohne Zeilennummer: Verschieben ist kein neuer Befund


def wacht(schreibe_basis=False):
    """Taeglicher Lauf: meldet NUR, was seit der Grundlinie NEU ist.

    Warum nicht alle 144 Befunde taeglich: «Eine Zeile, die sich in jedem Durchgang
    wiederholt, ist keine Meldung» (Lehre 29.08.2026 — die stuendlichen «neu gestartet»-
    Zeilen uebertoenten echte Befunde). Der Altbestand steht in der Grundlinie und wird
    stueckweise abgearbeitet; gemeldet wird, was NEU dazukommt. So kann der Bestand in
    einer BEKANNTEN Weise nicht mehr schlechter werden, ohne dass es jemand sagt."""
    if selbsttest() != 0:
        return 2
    jetzt = _alle_befunde(_textdateien())
    if schreibe_basis:
        BASIS.write_text("\n".join(jetzt) + "\n")
        print(f"\nGrundlinie geschrieben: {len(jetzt)} bekannte Befunde → "
              f"{BASIS.relative_to(REPO)}")
        return 0
    alt = set(BASIS.read_text().split("\n")) if BASIS.exists() else set()
    neu = [z for z in jetzt if z not in alt]
    weg = len(alt - set(jetzt) - {""})
    print(f"\nZWEITES GEHIRN: {len(jetzt)} Befunde · {len(neu)} NEU · {weg} seit der "
          f"Grundlinie behoben")
    for z in neu[:12]:
        n, pf, txt = z.split("\t")
        print(f"  ⚠️ NEU [{n}] {pf}: {txt}")
    if len(neu) > 12:
        print(f"  … und {len(neu) - 12} weitere neue")
    return 1 if neu else 0


def inventar():
    dateien = _textdateien()
    skripte = _skripte()
    verwaiste_waechter, verwaist_sonst, bewacht = [], [], 0
    for s in skripte:
        genannt = [p for p, t in dateien.items() if p != s and s.name in t]
        if genannt:
            bewacht += 1
        elif WAECHTER_WORT.search(s.name):
            verwaiste_waechter.append(s)
        else:
            verwaist_sonst.append(s)
    print(f"Skripte in automation/:        {len(skripte)}")
    print(f"  von anderer Stelle genannt:  {bewacht}")
    print(f"  ⚠️ VERWAISTE WAECHTER:        {len(verwaiste_waechter)}  "
          f"(Name sagt Waechter, niemand startet sie)")
    print(f"  verwaist, vermutlich einmalig:{len(verwaist_sonst)}")
    print("\n⚠️ Verwaiste Waechter — jeder ist die Frage «wer startet DICH?» (Lehre 19.08.):")
    for s in verwaiste_waechter[:30]:
        print("   ", s.relative_to(REPO))
    if len(verwaiste_waechter) > 30:
        print(f"    … und {len(verwaiste_waechter) - 30} weitere")
    return 0


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "--regeln"
    if a == "--selbsttest":
        sys.exit(selbsttest())
    if a == "--inventar":
        sys.exit(inventar())
    if a == "--regeln":
        sys.exit(regeln_laufen())
    if a == "--wacht":
        sys.exit(wacht())
    if a == "--grundlinie":
        sys.exit(wacht(schreibe_basis=True))
    print(__doc__)
    sys.exit(0)
