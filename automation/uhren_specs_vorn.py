#!/usr/bin/env python3
"""uhren_specs_vorn.py — Vorrang-Liste «Uhren zuerst» für den Faktenblock-Nachtrag cj_specs_backfill.mjs (07.12.2026).

Auftrag uhren_datenblatt_tempo_entscheid (Betreiber 06.12. «mach du alle aufgaben für mich»). GEMESSEN 06.12. 23:30 UTC:
2'153 von 2'968 aktiven Uhren (73 %) ohne Faktenblock; der Nachtrag schreibt ~111 Produkte/Tag (Ledger +130 Zeilen in 28 h), aber in der
Reihenfolge der Prio-Liste, und die ist hinter den ersten 90 besuchten Seiten beliebig → Uhren (Vollwörterbuch uhrZeilen) bekamen in 24 h
0 Blöcke, die übrigen Kategorien (dünne Wörterbücher, 66 % der Blöcke ≤ 2 Zeilen) ~97. Diese Liste stellt die Uhren OHNE Block nach vorn — bei
gleichem Punkteverbrauch (SPECS_ANTEIL_S bleibt 150). Der Nachtrag liest dropship/_cj_specs_vorn.txt vor der Prio-Liste (lib/specs_reihenfolge.mjs).

Reihenfolge: STUFE 1 = Uhren mit Signal: Bestellung (nicht storniert, letzte 100 T) › Shopify-Sitzungen › Search-Console-Klicks › Impressionen › «besuchte
Seite»; STUFE 2 = alle übrigen Uhren ohne Block, jüngste zuerst (SETZUNG). Nicht aufgenommen: Uhren MIT unserem Block (auch dünne — die erneuert nur ein
Lauf mit UPGRADE=1), Uhren mit fremder Liste, schon im Ledger quittierte Handles.

    python3 automation/uhren_specs_vorn.py                 Trockenlauf: Zahlen, schreibt NICHTS
    python3 automation/uhren_specs_vorn.py --schreiben     schreibt dropship/_cj_specs_vorn.txt (atomar)
    python3 automation/uhren_specs_vorn.py --fortschritt   Zähler + Stand der Vorrang-Liste + Stichprobe + Tempo-Zeile (nur Lesen)
    python3 automation/uhren_specs_vorn.py --selbsttest    offline, mit Ködern
    python3 automation/uhren_specs_vorn.py --mutation      Mutationsprobe des Selbsttests
Liest nur Shopify (Uhren, Bestellpositionen ohne Kundendaten) und Dateien im Repo; KEIN CJ-Aufruf, keine Schreibung im Shop.
Rückweg: Umgebung des Nachtrags VORN=0 oder die Datei löschen.

TEMPO-WÄCHTER (07.12.2026, Folgeaufgabe 3 aus «mach du alle aufgaben für mich»): Ziel = «Uhren ohne Faktenblock unter 60 % bis 20.12.2026». Die Zahl stand täglich im
Log von tools/taegliche_pruefungen.py, aber niemand sah, ob das Tempo reicht (nötig ~26 Blöcke/Tag, geschrieben ~18–20). `tempo()` rechnet es aus einem
Tagesverlauf (dropship/_uhren_datenblatt_verlauf.tsv); `--fortschritt` druckt es als 4. Zeile («Tempo: …», bei zu langsam «⚠️ TEMPO: …» + Handlungshinweis).
    VERLAUF_SCHREIBEN=1 python3 automation/uhren_specs_vorn.py --fortschritt   schreibt ZUSÄTZLICH die Zeile des UTC-Tages (der Tagesblock des Aufsehers setzt das;
                                                                               ohne die Variable schreibt --fortschritt NICHTS)
    UHREN_VERLAUF_DATEI=/pfad.tsv                                              lenkt die Verlaufsdatei um (Tests, Proben)
Rückweg Tempo: VERLAUF_SCHREIBEN weglassen (dann wird nichts geschrieben); die Datei darf bleiben oder gelöscht werden (dann «Verlauf zu kurz»).
PLAUSIBILITÄT (Härtung 07.12.2026, Prüfbericht Mangel 2): eine Messung mit 0 aktiven Uhren (leere, aber gültige Antwort von Shopify) oder unter 50 % des letzten Verlaufswerts
«gesamt» ist unklar, nie «0 Uhren ohne Block = Ziel erreicht». `--fortschritt` druckt dann «⚠️ TEMPO: Messung unplausibel (n aktive Uhren, zuletzt g) — nichts geschrieben», schreibt
NICHTS in den Verlauf und endet mit Exit 1 (der Aufseher meldet ⚠️). Hält der Einbruch an (echtes Massen-Entwerfen), bleibt die Sperre, bis die Verlaufsdatei von Hand bereinigt ist.
"""
import ast, contextlib, datetime, hashlib, io, json, math, os, re, signal, subprocess, sys, tempfile, time

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
VORN = os.path.join(ROOT, "dropship", "_cj_specs_vorn.txt")
LEDGER = os.path.join(ROOT, "dropship", "_cj_specs_done.txt")
PRIO = os.path.join(ROOT, "dropship", "_cj_specs_prio.txt")
GSC = os.path.join(ROOT, "dropship", "_gsc_seiten.json")
LANDE = os.path.join(ROOT, "dropship", "_chatgpt_landeseiten.json")
BESUCHT = os.path.join(ROOT, "dropship", "_besuchte_seiten_geprueft.tsv")
BEST_TAGE = int(os.environ.get("BESTELL_TAGE", "100"))
VERLAUF = os.path.join(ROOT, "dropship", "_uhren_datenblatt_verlauf.tsv")   # Tagesverlauf für den Tempo-Wächter (umlenkbar: UHREN_VERLAUF_DATEI)
VERLAUF_KOPF = "# datum\tgesamt\tohne\tmit\tvorrang_gesetzt\tvorrang_offen"
ZIEL_PROZENT = 60.0            # Ziel (Betreiber-Auftrag 06.12.): Uhren OHNE Faktenblock unter 60 % …
ZIEL_DATUM = "2026-12-20"      # … bis zu diesem Tag
TEMPO_FENSTER = 7              # Tage: der Tempo-Wächter rechnet vom ältesten Messpunkt der letzten 7 Tage bis heute
TEMPO_WARN = "⚠️ TEMPO: "      # Präfix der Warnzeile — tools/taegliche_pruefungen.py erkennt «⚠️ TEMPO» (der Selbsttest dort liest diese Zeile aus tempo_zeile())
TEMPO_HINWEIS = "Vorrang-Liste und SPECS_ANTEIL_S prüfen (automation/cj_specs_backfill.mjs, dropship/_cj_specs_vorn.txt)"
PLAUSIBEL_ANTEIL = 0.5         # Plausibilität: eine Messung unter diesem Anteil des letzten Verlaufswerts «gesamt» (und n == 0) gilt als unklar, nicht als Messung

BLOCK_RE = re.compile(r'<div class="ls-produktdetails">[\s\S]*?</div>')                 # gleiche Erkennung wie tools/cj_details_vergleich.py
FREMD_RE = re.compile(r'<h4>Details</h4>|class="(?:ls-feed-details|gmc-details)"')
PRODUKT_RE = re.compile(r"/products/([^/?#]+)")


# ----------------------------------------------------------------------------- rein (ohne Netz)
def zustand(html):
    """'block' (unser Faktenblock), 'fremd' (andere Liste im Text) oder 'ohne'."""
    h = html or ""
    if BLOCK_RE.search(h):
        return "block"
    if FREMD_RE.search(h):
        return "fremd"
    return "ohne"


def handle_aus_url(u):
    m = PRODUKT_RE.search(str(u or ""))
    return m.group(1) if m else None


def gsc_aus_zeilen(zeilen):
    """GSC-Zeilen [{'page','clicks','impressions'}] → {handle: [impressionen, klicks]} (nur Produktseiten; mehrere Zeilen je Handle werden addiert)."""
    aus = {}
    for r in zeilen or []:
        h = handle_aus_url(r.get("page"))
        if not h:
            continue
        a = aus.setdefault(h, [0, 0])
        a[0] += int(r.get("impressions") or 0)
        a[1] += int(r.get("clicks") or 0)
    return aus


def bestellt_aus_orders(orders, uhren):
    """Bestellknoten [{'cancelledAt', 'lineItems': {'nodes': [{'product': {'handle'}}]}}] → {handle: Anzahl} für die Handles in `uhren`; Stornierte zählen nicht."""
    n = {}
    for o in orders or []:
        if o.get("cancelledAt"):
            continue
        for li in ((o.get("lineItems") or {}).get("nodes") or []):
            h = ((li or {}).get("product") or {}).get("handle")
            if h in uhren:
                n[h] = n.get(h, 0) + 1
    return n


def rangliste(uhren, sig, quittiert=frozenset()):
    """uhren: [{'handle','created','html'}] (aktive Uhren); sig: {'bestellt':{h:n},'sitzungen':{h:n},'gsc':{h:[impr,klicks]},'besucht':set}.
    → [(handle, vermerk)] — nur Uhren OHNE Block und OHNE fremde Liste, nicht im Ledger. Stufe 1 (Signal) zuerst, danach Stufe 2 (jüngste zuerst)."""
    st1, st2, gesehen = [], [], set()
    for u in uhren:
        h = u["handle"]
        if h in gesehen or h in quittiert or zustand(u.get("html")) != "ohne":
            continue
        gesehen.add(h)
        b, s = sig.get("bestellt", {}).get(h, 0), sig.get("sitzungen", {}).get(h, 0)
        impr, kl = (sig.get("gsc", {}).get(h) or [0, 0])
        bes = h in sig.get("besucht", set())
        d = {"handle": h, "created": u.get("created") or "", "b": b, "s": s, "kl": kl, "impr": impr, "bes": bes}
        (st1 if (b or s or kl or impr or bes) else st2).append(d)
    # stabile Mehrfach-Sortierung: erst Handle (Tiebreak), dann jüngste zuerst, zuletzt der Wert des Signals
    st1 = sorted(sorted(st1, key=lambda d: d["handle"]), key=lambda d: d["created"], reverse=True)
    st1 = sorted(st1, key=lambda d: (-d["b"], -d["s"], -d["kl"], -d["impr"], 0 if d["bes"] else 1))
    st2 = sorted(sorted(st2, key=lambda d: d["handle"]), key=lambda d: d["created"], reverse=True)

    def grund(d):
        g = [n for n, w in (("bestellt", d["b"]), ("sitzungen", d["s"]), ("gsc", d["kl"] or d["impr"]), ("besucht", d["bes"])) if w]
        return "uhr-1-" + "+".join(g)
    return [(d["handle"], grund(d)) for d in st1] + [(d["handle"], "uhr-2") for d in st2]


def datei_text(paare, stempel):
    n1 = sum(1 for _, v in paare if v.startswith("uhr-1"))
    kopf = [
        f"# Vorrang-Liste für cj_specs_backfill.mjs — erzeugt von automation/uhren_specs_vorn.py am {stempel}",
        "# Zweck: Uhren OHNE Faktenblock kommen VOR der Prio-Liste dran (gleiche Slots, SPECS_ANTEIL_S unverändert). Reihenfolge = Abarbeitung. Zeile: Handle<TAB>Vermerk.",
        f"# Stufe 1 (Bestellung/Sitzungen/Search Console/besuchte Seite): {n1} · Stufe 2 (übrige Uhren ohne Block, jüngste zuerst): {len(paare) - n1}",
        "# Rückweg: VORN=0 in der Umgebung des Nachtrags oder diese Datei löschen. Neu erzeugen: python3 automation/uhren_specs_vorn.py --schreiben",
    ]
    return "\n".join(kopf + [f"{h}\t{v}" for h, v in paare]) + "\n"


def schreiben_atomar(pfad, text):
    d = os.path.dirname(pfad)
    fd, tmp = tempfile.mkstemp(prefix=".vorn_", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, pfad)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def fortschritt(paare, ledger):
    """Wie weit ist der Nachtrag mit der Vorrang-Liste? paare: [(handle, vermerk)]; ledger: [(handle, ergebnis)] in Dateireihenfolge (die LETZTE Zeile je Handle gilt).
    → Zähler nur über die Handles der Vorrang-Liste (Ledger-Zeilen fremder Handles zählen nicht)."""
    erg = {}
    for h, e in ledger:
        erg[h] = e
    z = {"gesamt": len(paare), "gesetzt": 0, "hat_liste": 0, "ohne_fakten": 0, "ausgelistet": 0, "sonst_quittiert": 0, "offen": 0, "stufe1_offen": 0}
    for h, v in paare:
        e = erg.get(h)
        if e is None:
            z["offen"] += 1
            z["stufe1_offen"] += v.startswith("uhr-1")
        elif re.match(r"(gesetzt|upgrade)-", e):
            z["gesetzt"] += 1
        elif e == "hat-liste":
            z["hat_liste"] += 1
        elif e == "keine-fakten":
            z["ohne_fakten"] += 1
        elif e == "cj-entfernt":
            z["ausgelistet"] += 1
        else:
            z["sonst_quittiert"] += 1
    return z


# ----------------------------------------------------------------------------- Tempo-Wächter (rein, ohne Netz)
def _tag(s):
    """'JJJJ-MM-TT' → date; alles andere → None."""
    s = str(s).strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return None
    try:
        return datetime.date.fromisoformat(s)
    except ValueError:
        return None


def _ganz(x):
    """Zahl aus einem Verlaufsfeld; leer oder unlesbar → None (ein leeres Feld bricht nichts)."""
    if isinstance(x, bool):
        return None
    try:
        return int(x) if isinstance(x, (int, float)) else int(str(x).strip())
    except (ValueError, OverflowError):
        return None


def _zahl(x):
    """Betrag für die Textzeile: ab 10 ganz, darunter eine Nachkommastelle (5.0 → «5»), unter 0.1 zwei."""
    x = abs(x)
    if x >= 10:
        return f"{x:.0f}"
    s = f"{x:.1f}" if x >= 0.1 else f"{x:.2f}"
    return s[:-2] if s.endswith(".0") else s


def _vz(x):
    """Änderung der Uhren ohne Block je Tag mit Vorzeichen: fällt die Zahl, steht «−» (so liest sich -22/Tag als «22 weniger»)."""
    if x > 0:
        return "−" + _zahl(x)
    if x < 0:
        return "+" + _zahl(x)
    return "±0"


def _dm(d, bezug):
    """Datum für die Zeile: «24.12.», mit Jahr nur wenn es nicht das des Bezugstags ist."""
    return d.strftime("%d.%m.") if d.year == bezug.year else d.strftime("%d.%m.%Y")


def tempo(verlauf, gesamt, ohne, heute, ziel_prozent=ZIEL_PROZENT, ziel_datum=ZIEL_DATUM):
    """Rein (kein Netz, keine Datei): schafft der Nachtrag «Uhren OHNE Faktenblock unter ziel_prozent % bis ziel_datum»?
    verlauf: [(datum 'JJJJ-MM-TT', gesamt, ohne)] (Felder dürfen None sein); heute: 'JJJJ-MM-TT'; gesamt/ohne: die Zahlen von HEUTE.
    Messpunkte: der älteste Verlaufseintrag der letzten 7 Tage (Alter 1…7 Tage) und heute mit den übergebenen Zahlen. Ein Eintrag von heute (Alter 0)
    und Zukünftiges zählen nicht — heute gilt der frische Wert, nie die Datei.
    → {'status': erreicht | im_plan | zu_langsam | kein_fortschritt | zu_kurz,
       'pro_tag': Uhren ohne Block, die je Tag wegfallen (positiv = besser); None bei 'zu_kurz',
       'noetig_pro_tag': max(0, ohne − Ziel) / Resttage; 0.0 bei 'erreicht' (Gleichstand mit dem Ziel zählt als erreicht); None, wenn das Ziel-Datum heute oder vorbei ist,
       'prognose': Datum 'JJJJ-MM-TT' (String wie die Eingaben, JSON-tauglich), an dem das Ziel bei gleichem Tempo erreicht wird (None ohne Fortschritt oder bei 'erreicht'),
       'text': eine Zeile «Tempo: …»}   (Warnzeile mit ⚠️ und Hinweis: tempo_zeile)"""
    d_heute, d_ziel = _tag(heute), _tag(ziel_datum)
    if d_heute is None or d_ziel is None:
        raise ValueError(f"Datum unlesbar: heute={heute!r} ziel_datum={ziel_datum!r}")
    ueberschuss = ohne - ziel_prozent * gesamt / 100.0     # so viele Uhren ohne Block müssen noch wegfallen
    rest = (d_ziel - d_heute).days
    alt = None                                             # ältester Messpunkt der letzten 7 Tage: (Alter in Tagen, ohne)
    for e in verlauf or []:
        try:
            d, o = _tag(e[0]), _ganz(e[2])
        except (TypeError, IndexError):
            continue
        if d is None or o is None:
            continue
        alter = (d_heute - d).days
        if 1 <= alter <= TEMPO_FENSTER and (alt is None or alter > alt[0]):
            alt = (alter, o)
    pro_tag = (alt[1] - ohne) / alt[0] if alt else None
    noetig = prognose = None
    if ueberschuss <= 0:
        status, noetig = "erreicht", 0.0
    elif rest <= 0:
        status = "zu_langsam"                              # Ziel-Datum ist da (oder vorbei) und das Ziel nicht erreicht
    else:
        noetig = ueberschuss / rest
        if alt is None:
            status = "zu_kurz"
        elif pro_tag <= 0:
            status = "kein_fortschritt"
        elif pro_tag >= noetig:
            status = "im_plan"
        else:
            status = "zu_langsam"
    if ueberschuss > 0 and pro_tag is not None and pro_tag > 0:
        tage = math.ceil(ueberschuss / pro_tag)
        if tage <= 3650:                                   # darüber (10 Jahre) ist es praktisch kein Fortschritt — und date liefe irgendwann über (OverflowError im Wächter wäre ein stiller Ausfall)
            prognose = d_heute + datetime.timedelta(days=tage)
    zp = f"{ziel_prozent:g}"
    proz = 100.0 * ohne / gesamt if gesamt else 0.0
    if status == "erreicht":
        text = f"Tempo: Ziel erreicht (ohne Block {proz:.1f} %, Ziel {zp} %) — ERREICHT"
    elif status == "zu_kurz":
        text = "Tempo: Verlauf zu kurz (1 Messpunkt) — ab morgen"
    elif rest <= 0:
        text = f"Tempo: Ziel {zp} % bis {_dm(d_ziel, d_heute)} nicht erreicht (ohne Block {proz:.1f} %) — Ziel verfehlt"
        if prognose:
            text += f" · bei gleichem Tempo am {_dm(prognose, d_heute)}"
    elif status == "kein_fortschritt":
        text = f"Tempo: kein Fortschritt ({_vz(pro_tag)}/Tag, nötig −{_zahl(noetig)}/Tag) — KEIN FORTSCHRITT"
    else:
        wann = f"am {_dm(prognose, d_heute)}" if prognose else "erst in über 10 Jahren"
        text = (f"Tempo: {_vz(pro_tag)}/Tag (nötig −{_zahl(noetig)}/Tag) → Ziel {zp} % voraussichtlich {wann}"
                f" — {'IM PLAN' if status == 'im_plan' else 'ZU LANGSAM'}")
    return {"status": status, "pro_tag": pro_tag, "noetig_pro_tag": noetig, "prognose": prognose.isoformat() if prognose else None, "text": text}


def tempo_zeile(t):
    """Ausgabezeile zu tempo(): «Tempo: …»; bei 'zu_langsam' und 'kein_fortschritt' «⚠️ TEMPO: …» plus Handlungshinweis (der Aufseher meldet nur ⚠️-Zeilen)."""
    s = t["text"]
    if t["status"] in ("zu_langsam", "kein_fortschritt"):
        return TEMPO_WARN + (s[len("Tempo: "):] if s.startswith("Tempo: ") else s) + " — " + TEMPO_HINWEIS
    return s


def letztes_gesamt(verlauf, heute):
    """Rein: der LETZTE Verlaufswert «gesamt» (Zahl der aktiven Uhren): der neueste Eintrag mit lesbarem gesamt > 0 bis einschliesslich heute. Ein Eintrag von heute stammt von
    einem früheren Lauf desselben Tages und zählt; Zukünftiges (Uhrenfehler) nicht. Leere und unlesbare Felder, 0 und kaputte Einträge werden übersprungen. → Zahl oder None."""
    d_heute = _tag(heute)
    if d_heute is None:
        raise ValueError(f"Datum unlesbar: heute={heute!r}")
    neu = None                                             # (Datum, gesamt) des neuesten brauchbaren Eintrags
    for e in verlauf or []:
        try:
            d, g = _tag(e[0]), _ganz(e[1])
        except (TypeError, IndexError):
            continue
        if d is None or g is None or g <= 0 or d > d_heute:
            continue
        if neu is None or d > neu[0]:
            neu = (d, g)
    return neu[1] if neu else None


def messung_plausibel(verlauf, n, heute):
    """Rein: ist die Zahl der aktiven Uhren (n) glaubhaft? Nicht glaubhaft: n == 0 (eine leere, aber gültige Antwort von Shopify) und n unter PLAUSIBEL_ANTEIL (50 %) des letzten
    Verlaufswerts «gesamt». Projektregel: bei Unklarem «unklar», nie «0» — so eine Messung darf weder «Ziel erreicht» melden noch in den Verlauf.
    Genau die Hälfte ist noch plausibel. Ohne Vorwert ist jedes n > 0 plausibel (es gibt nichts zu vergleichen). → (plausibel, zuletzt); zuletzt = letztes_gesamt() oder None."""
    zuletzt = letztes_gesamt(verlauf, heute)
    if n == 0:
        return False, zuletzt
    if zuletzt is not None and n < PLAUSIBEL_ANTEIL * zuletzt:
        return False, zuletzt
    return True, zuletzt


# ----------------------------------------------------------------------------- Verlaufsdatei (Text rein, Datei atomar)
def verlauf_parsen(text):
    """Dateitext → [(datum, gesamt, ohne)] (rein). Kopf-/Kommentarzeilen, Leerzeilen und Unlesbares fallen weg; leere Felder (die Anfangszeile hat leere
    vorrang_*-Spalten) brechen nichts; eine Zeile ohne lesbares «ohne» zählt nicht (gesamt darf fehlen: tempo() braucht es aus der Datei nicht)."""
    aus = []
    for z in (text or "").splitlines():
        if not z.strip() or z.lstrip().startswith("#"):
            continue
        f = z.split("\t")
        if len(f) < 3 or _tag(f[0]) is None or _ganz(f[2]) is None:
            continue
        aus.append((f[0].strip(), _ganz(f[1]), _ganz(f[2])))
    return aus


def verlauf_zeile(datum, gesamt, ohne, mit, gesetzt=None, offen=None):
    """Eine Datenzeile (6 Spalten, None → leeres Feld)."""
    return "\t".join("" if w is None else str(w) for w in (datum, gesamt, ohne, mit, gesetzt, offen))


def verlauf_text(alt, neue_zeile):
    """Rein: neue Datenzeile in den alten Dateitext einfügen. Je Datum EINE Zeile (derselbe Tag ersetzt, spätere Dubletten gewinnen), nach Datum
    sortiert; der Kopf steht genau einmal oben; fremde Kommentarzeilen und unlesbare Zeilen bleiben unverändert erhalten (nichts wird still gestrichen)."""
    datum = neue_zeile.split("\t")[0]
    kopf, fremd, daten = [], [], {}
    for z in (alt or "").splitlines():
        if not z.strip():
            continue
        if z.lstrip().startswith("#"):
            if z.strip() != VERLAUF_KOPF:
                kopf.append(z)
            continue
        f = z.split("\t")
        if len(f) < 3 or _tag(f[0]) is None:
            fremd.append(z)
        else:
            daten[f[0].strip()] = z
    daten[datum] = neue_zeile
    return "\n".join([VERLAUF_KOPF] + kopf + fremd + [daten[k] for k in sorted(daten)]) + "\n"


def verlauf_lesen(pfad):
    """[(datum, gesamt, ohne)] aus der Datei; fehlt sie, ist der Verlauf leer (der erste Lauf legt sie an)."""
    if not os.path.exists(pfad):
        return []
    with open(pfad, encoding="utf-8") as f:
        return verlauf_parsen(f.read())


def verlauf_schreiben(pfad, datum, gesamt, ohne, mit, gesetzt=None, offen=None):
    """Tageszeile fortschreiben (atomar wie schreiben_atomar: Zwischendatei im selben Ordner, dann os.replace)."""
    alt = open(pfad, encoding="utf-8").read() if os.path.exists(pfad) else ""
    schreiben_atomar(pfad, verlauf_text(alt, verlauf_zeile(datum, gesamt, ohne, mit, gesetzt, offen)))


def verlauf_pfad(env=None):
    """Pfad der Verlaufsdatei: UHREN_VERLAUF_DATEI (Tests, Proben) oder dropship/_uhren_datenblatt_verlauf.tsv."""
    e = os.environ if env is None else env
    return e.get("UHREN_VERLAUF_DATEI") or VERLAUF


def schreiben_erlaubt(env=None):
    """NUR VERLAUF_SCHREIBEN=1 erlaubt das Fortschreiben; ohne, mit 0, leer oder «true» schreibt --fortschritt nichts (Handaufrufe sind reine Lesungen)."""
    e = os.environ if env is None else env
    return e.get("VERLAUF_SCHREIBEN") == "1"


def lauf_fortschritt(uhren, vorn_pfad, ledger_pfad, verlauf_datei, heute, schreiben):
    """Alle Zeilen von --fortschritt (ohne Netz): Zähler, Stand der Vorrang-Liste, Stichprobe, Tempo; bei schreiben=True zusätzlich die Tageszeile in
    verlauf_datei fortschreiben (Rückmeldung als letzte Zeile). → (Zeilen, Exit-Code); Exit 1, wenn das Schreiben scheitert ODER die Messung unplausibel ist (0 Uhren / unter 50 % des letzten
    Verlaufswerts: dann KEINE Tempo-Rechnung, NICHTS geschrieben, letzte Zeile «⚠️ TEMPO: Messung unplausibel …»); der Aufseher meldet Exit ≠ 0 als ⚠️.
    uhren: [{'handle','created','html'}]; vorn_pfad/ledger_pfad: Vorrang-Liste und Ledger des Nachtrags (fehlt die Vorrang-Liste: eine Hinweiszeile)."""
    n = len(uhren)
    zz = {"block": 0, "fremd": 0, "ohne": 0}
    for u in uhren:
        zz[zustand(u["html"])] += 1
    ziel_de = _tag(ZIEL_DATUM).strftime("%d.%m.%Y")
    zeilen = [f"Faktenblock «Uhren» (aktiv): {n} Produkte · ohne Block {zz['ohne']} ({100 * zz['ohne'] / max(1, n):.1f} %) · mit Block {zz['block']} · fremde Liste {zz['fremd']}   "
              f"[Ziel: unter {ZIEL_PROZENT:g} % bis {ziel_de}; Ausgang 06.12.: 2153 von 2968 = 72.5 %]"]
    gesetzt = offen = None
    if os.path.exists(vorn_pfad):
        vp = [tuple((z.rstrip("\n").split("\t") + [""])[:2]) for z in open(vorn_pfad, encoding="utf-8") if z.strip() and not z.startswith("#")]
        led = [tuple((z.rstrip("\n").split("\t") + [""])[:2]) for z in open(ledger_pfad, encoding="utf-8") if z.strip()] if os.path.exists(ledger_pfad) else []
        f = fortschritt(vp, led)
        gesetzt, offen = f["gesetzt"], f["offen"]
        zeilen.append(f"Vorrang-Liste: {f['gesamt']} Handles · gesetzt {f['gesetzt']} · schon eine Liste {f['hat_liste']} · ohne belegte Fakten {f['ohne_fakten']} · bei CJ ausgelistet {f['ausgelistet']} · sonst quittiert {f['sonst_quittiert']} · offen {f['offen']} (Stufe 1 offen: {f['stufe1_offen']})")
        vh = {h for h, _ in vp}   # Stichprobe nur aus den Handles der Vorrang-Liste (sonst läse sie alte Blöcke vom 05.12.)
        gs = {h for h, e in led if h in vh and re.match(r"(gesetzt|upgrade)-", e)}
        probe = [u for u in uhren if u["handle"] in gs and zustand(u["html"]) == "block"][:5]
        zeilen.append("Stichprobe (bis 5 gesetzte, live gelesen): " + (", ".join(f"{u['handle']}: {len(re.findall('<li>', BLOCK_RE.search(u['html']).group(0)))} Zeilen" for u in probe) or "noch keine"))
    else:
        zeilen.append("keine Vorrang-Liste (dropship/_cj_specs_vorn.txt fehlt)")
    plausibel, zuletzt = messung_plausibel(verlauf_lesen(verlauf_datei), n, heute)
    if not plausibel:   # unklare Messung: nichts rechnen (0 Uhren wäre «Ziel erreicht»), nichts schreiben, laut melden — Exit 1 macht das Ergebnis des Aufsehers ⚠️
        zeilen.append(f"{TEMPO_WARN}Messung unplausibel ({n} aktive Uhren, zuletzt {'kein Wert' if zuletzt is None else zuletzt}) — nichts geschrieben")
        return zeilen, 1
    zeilen.append(tempo_zeile(tempo(verlauf_lesen(verlauf_datei), n, zz["ohne"], heute)))
    rc = 0
    if schreiben:
        try:
            verlauf_schreiben(verlauf_datei, heute, n, zz["ohne"], zz["block"], gesetzt, offen)
            zeilen.append(f"Verlauf: Zeile für {heute} geschrieben ({os.path.basename(verlauf_datei)})")
        except Exception as e:
            zeilen.append(f"⚠️ Verlauf NICHT geschrieben: {type(e).__name__}: {e}")
            rc = 1
    return zeilen, rc


# ----------------------------------------------------------------------------- Selbsttest (offline)
def selbsttest():
    fehler = []

    def ok(c, m):
        print(("  ✓ " if c else "  ✗ ") + m)
        if not c:
            fehler.append(m)
    BL = '<p>x</p><div class="ls-produktdetails"><h4>Produktdetails</h4><ul><li><strong>Gewicht:</strong> ca. 50 g</li></ul></div>'
    U = lambda h, c, html="<p>nur Text</p>": {"handle": h, "created": c, "html": html}
    uhren = [U("u-mit-block", "2026-08-30", BL), U("u-fremd", "2026-08-29", "<h4>Details</h4><ul><li>x</li></ul>"), U("u-quittiert", "2026-08-28"),
             U("u-alt", "2026-07-05"), U("u-neu", "2026-08-20"), U("u-bestellt", "2026-07-01"), U("u-gsc-klick", "2026-07-02"), U("u-gsc-impr", "2026-07-03"),
             U("u-besucht", "2026-07-04"), U("u-sitz", "2026-07-06"), U("u-gsc-mehr", "2026-07-07"), U("u-doppelt", "2026-07-08"), U("u-doppelt", "2026-07-08")]
    sig = {"bestellt": {"u-bestellt": 1, "u-mit-block": 5}, "sitzungen": {"u-sitz": 4}, "gsc": {"u-gsc-klick": [10, 2], "u-gsc-impr": [90, 0], "u-gsc-mehr": [40, 7], "u-fremd": [999, 99]},
           "besucht": {"u-besucht", "u-mit-block"}}
    r = rangliste(uhren, sig, quittiert={"u-quittiert"})
    hs = [h for h, _ in r]
    print("Rangliste:")
    ok("u-mit-block" not in hs, "Köder: Uhr MIT Block fehlt (trotz 5 Bestellungen und Besuch)")
    ok("u-fremd" not in hs, "Köder: Uhr mit fremder Liste fehlt (trotz 999 Impressionen)")
    ok("u-quittiert" not in hs, "Köder: im Ledger quittiertes Handle fehlt")
    ok(hs.count("u-doppelt") == 1, "ein doppelt gelieferter Handle steht nur einmal")
    ok(hs[:6] == ["u-bestellt", "u-sitz", "u-gsc-mehr", "u-gsc-klick", "u-gsc-impr", "u-besucht"],
       "Stufe 1 nach Wert: Bestellung › Sitzungen › GSC-Klicks (7 vor 2) › nur Impressionen › nur besuchte Seite: " + ", ".join(hs[:6]))
    ok(hs[6:] == ["u-neu", "u-doppelt", "u-alt"], "Stufe 2: jüngste zuerst (neu 08-20 › doppelt 07-08 › alt 07-05): " + ", ".join(hs[6:]))
    v = dict(r)
    ok(v["u-bestellt"] == "uhr-1-bestellt" and v["u-gsc-mehr"] == "uhr-1-gsc" and v["u-besucht"] == "uhr-1-besucht" and v["u-neu"] == "uhr-2", "Vermerke: " + json.dumps(v, ensure_ascii=False)[:200])
    ok([h for h, _ in rangliste(list(reversed(uhren)), sig, {"u-quittiert"})] == hs, "unabhängig von der Eingabereihenfolge (deterministisch)")
    ok(rangliste([], sig) == [] and rangliste(uhren, {}, set(h["handle"] for h in uhren)) == [], "leere Eingaben und alles quittiert → leere Liste")
    print("Signale:")
    g = gsc_aus_zeilen([{"page": "https://luxestyle.ch/products/a?variant=1", "clicks": 2, "impressions": 30}, {"page": "https://luxestyle.ch/fr/products/a", "clicks": 1, "impressions": 5},
                        {"page": "https://luxestyle.ch/collections/x", "clicks": 9, "impressions": 99}, {"page": None}])
    ok(g == {"a": [35, 3]}, "GSC: nur Produktseiten, Varianten-/Sprachpfade zusammengezählt, Kollektionen und Leerzeilen ignoriert: " + str(g))
    o = bestellt_aus_orders([{"cancelledAt": None, "lineItems": {"nodes": [{"product": {"handle": "u1"}}, {"product": {"handle": "kein-uhr"}}, {"product": None}]}},
                             {"cancelledAt": "2026-11-01T00:00:00Z", "lineItems": {"nodes": [{"product": {"handle": "u1"}}, {"product": {"handle": "u2"}}]}},
                             {"cancelledAt": None, "lineItems": {"nodes": [{"product": {"handle": "u1"}}]}}], {"u1", "u2"})
    ok(o == {"u1": 2}, "Bestellungen: Stornierte zählen nicht, Fremdprodukte und gelöschte Produkte (None) werden ignoriert: " + str(o))
    ok(zustand(BL) == "block" and zustand("<h4>Details</h4>") == "fremd" and zustand('<div class="gmc-details">') == "fremd" and zustand(None) == "ohne" and zustand("<p>x</p>") == "ohne", "zustand: Block / fremd / ohne")
    print("Datei:")
    t = datei_text([("a", "uhr-1-bestellt"), ("b", "uhr-2")], "2026-12-07 00:00 UTC")
    zeilen = [z for z in t.split("\n") if z and not z.startswith("#")]
    ok(zeilen == ["a\tuhr-1-bestellt", "b\tuhr-2"] and t.startswith("# ") and "Stufe 1 (Bestellung/Sitzungen/Search Console/besuchte Seite): 1 · Stufe 2 (übrige Uhren ohne Block, jüngste zuerst): 1" in t, "Datei: Kopf mit # und Zahlen, dann Handle<TAB>Vermerk")
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "vorn.txt")
        schreiben_atomar(p, t)
        ok(open(p, encoding="utf-8").read() == t and not [f for f in os.listdir(td) if f.startswith(".vorn_")], "atomares Schreiben: Inhalt gleich, kein Zwischenfile bleibt liegen")
    print("Fortschritt:")
    pp = [("a", "uhr-1-bestellt"), ("b", "uhr-1-gsc"), ("c", "uhr-2"), ("d", "uhr-2"), ("e", "uhr-2"), ("f", "uhr-1-gsc"), ("g", "uhr-2")]
    ll = [("a", "hat-liste"), ("a", "gesetzt-8"), ("b", "upgrade-4-9"), ("c", "keine-fakten"), ("d", "cj-entfernt"), ("g", "keine-cj-sku"), ("fremd", "gesetzt-3"), ("fremd2", "hat-liste")]
    fz = fortschritt(pp, ll)
    ok(fz == {"gesamt": 7, "gesetzt": 2, "hat_liste": 0, "ohne_fakten": 1, "ausgelistet": 1, "sonst_quittiert": 1, "offen": 2, "stufe1_offen": 1},
       "Fortschritt: letzte Ledger-Zeile gilt (a: hat-liste → gesetzt), upgrade zählt als gesetzt, Ledger-Zeilen fremder Handles zählen nicht, Stufe-1-offen getrennt: " + str(fz))
    ok(fortschritt([], ll)["gesamt"] == 0 and fortschritt(pp, [])["offen"] == 7 and fortschritt(pp, [])["stufe1_offen"] == 3, "leere Liste / leeres Ledger: alles offen, 3 davon Stufe 1")

    # ---- Tempo-Wächter (07.12.2026). Rechenbasis der Fälle: 1000 Uhren, Ziel 60 % = 600, Ziel-Datum 20.12. (Standard) — runde Zahlen, damit Gleichstände exakt sind
    D = datetime.date
    real_vorher = hashlib.sha256(open(VERLAUF, "rb").read()).hexdigest() if os.path.exists(VERLAUF) else None   # der Selbsttest darf die echte Verlaufsdatei nie berühren
    T = lambda v, o, h, **kw: tempo(v, 1000, o, h, **kw)
    V6 = [("2026-12-06", 1000, 720)]                     # Messpunkt vom 06.12.: 720 ohne Block
    print("Tempo (rein):")
    t = T(V6, 680, "2026-12-10")
    ok(t["status"] == "im_plan" and t["pro_tag"] == 10.0 and t["noetig_pro_tag"] == 8.0 and t["prognose"] == "2026-12-18",
       f"tempo (a) im Plan: 40 Uhren in 4 Tagen = 10/Tag, nötig 80 in 10 Tagen = 8/Tag, Ziel am 18.12. ({t['status']}, {t['pro_tag']}, {t['noetig_pro_tag']}, {t['prognose']})")
    ok(t["text"] == "Tempo: −10/Tag (nötig −8/Tag) → Ziel 60 % voraussichtlich am 18.12. — IM PLAN", "tempo (a) Text: " + t["text"])
    t = T(V6, 685, "2026-12-10")
    ok(t["status"] == "im_plan" and t["pro_tag"] == 8.75 and t["noetig_pro_tag"] == 8.5 and t["prognose"] == "2026-12-20",
       f"tempo (a2) im Plan, Prognose rundet AUF (85 / 8.75 = 9.7 Tage → 10): {t['prognose']}")
    t = T(V6, 700, "2026-12-10")
    ok(t["status"] == "zu_langsam" and t["pro_tag"] == 5.0 and t["noetig_pro_tag"] == 10.0 and t["prognose"] == "2026-12-30" and t["prognose"] > "2026-12-20",
       f"tempo (b) zu langsam: 5/Tag statt 10/Tag, Prognose 30.12. liegt nach dem Ziel-Datum ({t['status']}, {t['prognose']})")
    ok(t["text"] == "Tempo: −5/Tag (nötig −10/Tag) → Ziel 60 % voraussichtlich am 30.12. — ZU LANGSAM", "tempo (b) Text: " + t["text"])
    t = T(V6, 730, "2026-12-10")
    ok(t["status"] == "kein_fortschritt" and t["pro_tag"] == -2.5 and t["noetig_pro_tag"] == 13.0 and t["prognose"] is None,
       f"tempo (c) steigend: +2.5/Tag, nötig 13/Tag, keine Prognose ({t['status']}, {t['pro_tag']}, {t['prognose']})")
    ok(t["text"] == "Tempo: kein Fortschritt (+2.5/Tag, nötig −13/Tag) — KEIN FORTSCHRITT", "tempo (c) Text: " + t["text"])
    t = T(V6, 720, "2026-12-10")
    ok(t["status"] == "kein_fortschritt" and t["pro_tag"] == 0.0 and t["prognose"] is None, f"tempo (c) Stillstand (±0) ist ebenfalls kein Fortschritt ({t['status']})")
    t = T([], 700, "2026-12-10")
    ok(t["status"] == "zu_kurz" and t["pro_tag"] is None and t["prognose"] is None and t["noetig_pro_tag"] == 10.0 and t["text"] == "Tempo: Verlauf zu kurz (1 Messpunkt) — ab morgen",
       f"tempo (d) ein Messpunkt (leerer Verlauf): zu_kurz, Text «{t['text']}»")
    ok(T([("2026-12-10", 1000, 690)], 700, "2026-12-10")["status"] == "zu_kurz", "tempo (d) ein Eintrag von HEUTE zählt nicht als zweiter Messpunkt (heute gilt der frische Wert)")
    ok(T([("2026-12-02", 1000, 800)], 700, "2026-12-10")["status"] == "zu_kurz", "tempo (d) einziger Eintrag 8 Tage alt liegt ausserhalb des 7-Tage-Fensters → zu_kurz")
    ok(T(V6 + [("2026-12-12", 1000, 100)], 680, "2026-12-10") == T(V6, 680, "2026-12-10"), "tempo (d) Einträge aus der Zukunft (Uhrenfehler) werden ignoriert")
    # Prüfung 07.12. (e): ein Zukunftseintrag, der JÜNGER ist als der echte Messpunkt, deckt abs() auf dem Alter nicht auf — die zwei Fälle unten schon
    ok(T([("2026-12-12", 1000, 100)], 680, "2026-12-10")["status"] == "zu_kurz",
       "tempo (e-abs) ein EINZIGER Eintrag aus der Zukunft (2 Tage voraus) ist kein Messpunkt (kein Betrag des Alters: sonst «kein Fortschritt» aus einem Uhrenfehler)")
    tz = T([("2026-12-09", 1000, 710), ("2026-12-14", 1000, 100)], 700, "2026-12-10")
    ok(tz["status"] == "im_plan" and tz["pro_tag"] == 10.0 and tz == T([("2026-12-09", 1000, 710)], 700, "2026-12-10"),
       f"tempo (e-abs) ein Zukunftseintrag, der vom Betrag her weiter weg liegt (4 Tage) als der echte Messpunkt (1 Tag), verdrängt ihn nicht ({tz['status']}, {tz['pro_tag']})")
    t = T([("2026-12-09", 1000, 701)], 700.9999999999, "2026-12-10")
    ok(t["status"] == "zu_langsam" and 0 < t["pro_tag"] < 1e-9 and t["prognose"] is None and t["text"].endswith("voraussichtlich erst in über 10 Jahren — ZU LANGSAM"),
       "tempo: winziger Fortschritt (Float-Rauschen im heutigen Wert) → zu_langsam, «erst in über 10 Jahren», kein Datumsüberlauf: " + t["text"])
    t = T([], 590, "2026-12-10")
    ok(t["status"] == "erreicht" and t["noetig_pro_tag"] == 0.0 and t["prognose"] is None and t["text"].endswith("— ERREICHT"), f"tempo (e) erreicht (590 < 600): {t['text']}")
    ok(T([], 600, "2026-12-10")["status"] == "erreicht", "tempo (e) genau 60.0 % zählt als erreicht (Gleichstand; Ziel «60 %»)")
    ok(T([], 601, "2026-12-10")["status"] == "zu_kurz", "tempo (e) 60.1 % ist noch nicht erreicht (Gegenprobe zur Grenze)")
    ok(T(V6, 590, "2026-12-25")["status"] == "erreicht", "tempo (e) nach dem Ziel-Datum erreicht bleibt erreicht (nicht «Ziel verfehlt»)")
    DATEI = (VERLAUF_KOPF + "\n2026-12-06\t2968\t2153\t815\t\t\n2026-12-07\t\t2133\t\t\t\n2026-12-08\t2990\t\t\t\t\n2026-12-09\t5\n2026-12-09\tx\ty\n"
             "<<<<<<< HEAD\n\n# Kommentar\n2026-12-10\t2990\t2100\n")
    vp = verlauf_parsen(DATEI)
    ok(vp == [("2026-12-06", 2968, 2153), ("2026-12-07", None, 2133), ("2026-12-10", 2990, 2100)],
       "tempo (f) leere Felder: Anfangszeile mit leeren vorrang-Spalten und leerem gesamt gelesen, leeres «ohne», Kurzzeile, Buchstaben, Konfliktmarke und Kommentar übersprungen: " + str(vp))
    t = tempo(vp, 2990, 2050, "2026-12-11")
    ok(t["status"] == "zu_langsam" and abs(t["pro_tag"] - 20.6) < 1e-9, f"tempo (f) aus der gelesenen Datei: Messpunkt 06.12. (5 Tage) → 20.6/Tag ({t['status']}, {t['pro_tag']})")
    ok(tempo([("2026-12-06", 1000, None), ("2026-12-07", 1000, ""), ("kein-datum", 1, 1), (), None], 1000, 700, "2026-12-10")["status"] == "zu_kurz",
       "tempo (f) leere/kaputte Einträge direkt im Verlauf: kein Absturz, nur zu_kurz")
    t = T(V6, 650, "2026-12-21")
    ok(t["status"] == "zu_langsam" and t["noetig_pro_tag"] is None and t["text"] == "Tempo: Ziel 60 % bis 20.12. nicht erreicht (ohne Block 65.0 %) — Ziel verfehlt",
       f"tempo (g) Ziel-Datum überschritten, nicht erreicht → zu_langsam, «Ziel verfehlt»: {t['text']}")
    t = T(V6, 650, "2026-12-20")
    ok(t["status"] == "zu_langsam" and "Ziel verfehlt" in t["text"], "tempo (g) am Ziel-Tag selbst und nicht erreicht: keine Division durch 0 Resttage, «Ziel verfehlt»")
    t = T([("2026-12-17", 1000, 700)], 650, "2026-12-21")
    ok(t["status"] == "zu_langsam" and t["prognose"] == "2026-12-25" and t["text"].endswith("— Ziel verfehlt · bei gleichem Tempo am 25.12."), "tempo (g) mit Tempo: «… bei gleichem Tempo am 25.12.»: " + t["text"])
    ok(T([], 650, "2026-12-21")["status"] == "zu_langsam", "tempo (g) Ziel verfehlt gilt auch ohne Verlauf (nicht «zu kurz»)")
    t = T([("2026-12-05", 1000, 720)], 680, "2026-12-10")
    ok(t["status"] == "im_plan" and t["pro_tag"] == 8.0 and t["noetig_pro_tag"] == 8.0 and t["prognose"] == "2026-12-20",
       f"tempo (h) Randfall: Tempo genau gleich dem nötigen (8/Tag) → im Plan, Ziel am Ziel-Tag ({t['status']})")
    t = T([("2026-12-05", 1000, 719)], 680, "2026-12-10")
    ok(t["status"] == "zu_langsam" and abs(t["pro_tag"] - 7.8) < 1e-9, f"tempo (h) Gegenprobe: 7.8/Tag statt 8/Tag → zu langsam ({t['status']})")
    VF = [("2026-12-02", 1000, 800), ("2026-12-03", 1000, 760), ("2026-12-07", 1000, 700)]
    t = T(VF, 690, "2026-12-10")
    ok(t["status"] == "im_plan" and t["pro_tag"] == 10.0 and t["noetig_pro_tag"] == 9.0, f"tempo (i) 7-Tage-Fenster: Messpunkt ist 03.12. (7 Tage, (760−690)/7 = 10/Tag); der 8 Tage alte und der jüngere zählen nicht ({t['pro_tag']})")
    ok(T(list(reversed(VF)), 690, "2026-12-10") == t, "tempo (i) unabhängig von der Reihenfolge der Einträge")
    ok(T(V6 + [("2026-12-10", 1000, 999)], 680, "2026-12-10") == T(V6, 680, "2026-12-10"), "tempo (i) ein zusätzlicher Eintrag von heute ändert nichts (heute gilt der frische Wert)")
    # Die Zahlen des Prüfberichts (3 Uhren, davon 2 ohne Block; Verlauf 06.12. gesamt 10, ohne 8; heute 07.12.): EIGENE Handrechnung — ohne 2 − 60 % von 3 (1.8) = 0.2 zu viel; 13 Resttage → 0.0154 = «0.02»/Tag;
    # 8 → 2 ohne Block in 1 Tag = 6/Tag; 0.2 / 6 → aufgerundet 1 Tag → 08.12. (tempo() braucht gesamt NICHT aus dem Verlauf: die 10 dort hat nur die Plausibilitätsprüfung im Blick, und die schlägt hier an — siehe unten)
    ok(tempo([("2026-12-06", 10, 8)], 3, 2, "2026-12-07")["text"] == "Tempo: −6/Tag (nötig −0.02/Tag) → Ziel 60 % voraussichtlich am 08.12. — IM PLAN", "tempo mit den Zahlen des Prüfberichts (3 Uhren, Verlauf 10/8) = «−6/Tag (nötig −0.02/Tag) … 08.12. — IM PLAN» (Handrechnung)")
    v = list(V6)
    T(v, 680, "2026-12-10")
    ok(v == V6, "tempo ändert seine Eingabe nicht")
    ok(all(json.loads(json.dumps(x)) == x for x in (T(V6, 680, "2026-12-10"), T([], 700, "2026-12-10"), T([], 590, "2026-12-10"))), "tempo-Ergebnis ist JSON-tauglich (prognose als Datums-String)")
    try:
        tempo([], 1000, 700, "kein-datum")
        ok(False, "tempo: unlesbares Datum muss ValueError werfen")
    except ValueError:
        ok(True, "tempo: unlesbares Datum → ValueError (kein stilles «zu kurz»)")
    ok(_vz(21.86) == "−22" and _vz(-3) == "+3" and _vz(0) == "±0" and _vz(7.8) == "−7.8" and _zahl(5.0) == "5" and _zahl(0.04) == "0.04" and _dm(D(2027, 1, 3), D(2026, 12, 28)) == "03.01.2027" and _dm(D(2026, 12, 24), D(2026, 12, 7)) == "24.12.",
       "Zahlen-/Datumsformat: −22 / +3 / ±0 / −7.8 / 5 / 0.04, Jahr nur bei Jahreswechsel")
    print("Tempo-Zeile:")
    zl = tempo_zeile(T(V6, 700, "2026-12-10"))
    ok(zl == "⚠️ TEMPO: −5/Tag (nötig −10/Tag) → Ziel 60 % voraussichtlich am 30.12. — ZU LANGSAM — " + TEMPO_HINWEIS and "\n" not in zl and zl.startswith(TEMPO_WARN), "zu_langsam → «⚠️ TEMPO: …» + Handlungshinweis, eine Zeile")
    ok(tempo_zeile(T(V6, 730, "2026-12-10")).startswith("⚠️ TEMPO: kein Fortschritt") and tempo_zeile(T(V6, 730, "2026-12-10")).endswith(TEMPO_HINWEIS), "kein_fortschritt → ebenfalls ⚠️ mit Hinweis")
    ok(tempo_zeile(T([], 650, "2026-12-21")).startswith("⚠️ TEMPO: Ziel 60 %") and "Ziel verfehlt" in tempo_zeile(T([], 650, "2026-12-21")), "Ziel verfehlt → ⚠️")
    ok(all("⚠️" not in tempo_zeile(x) and tempo_zeile(x).startswith("Tempo: ") and TEMPO_HINWEIS not in tempo_zeile(x) for x in (T(V6, 680, "2026-12-10"), T([], 700, "2026-12-10"), T([], 590, "2026-12-10"))),
       "im_plan / zu_kurz / erreicht → «Tempo: …» ohne ⚠️ und ohne Hinweis")
    # Prüfung 07.12. (d): Texte WÖRTLICH — gegen die eigene Konstante verglichen würde eine verstümmelte Konstante nie auffallen (Kopf, Hinweis und Präfix kommen in Datei und Warnzeile vor)
    ok(VERLAUF_KOPF == "# datum\tgesamt\tohne\tmit\tvorrang_gesetzt\tvorrang_offen", "VERLAUF_KOPF wörtlich: # datum · gesamt · ohne · mit · vorrang_gesetzt · vorrang_offen (6 Spalten, Tab)")
    ok(TEMPO_HINWEIS == "Vorrang-Liste und SPECS_ANTEIL_S prüfen (automation/cj_specs_backfill.mjs, dropship/_cj_specs_vorn.txt)", "TEMPO_HINWEIS wörtlich (nennt Vorrang-Liste, SPECS_ANTEIL_S, Nachtrag und Vorrang-Datei)")
    ok(TEMPO_WARN == "⚠️ TEMPO: " and TEMPO_WARN.encode("utf-8").startswith(b"\xe2\x9a\xa0\xef\xb8\x8f"), "TEMPO_WARN wörtlich «⚠️ TEMPO: » mit Variationsselektor U+FE0F (so sucht ihn tools/taegliche_pruefungen.py)")
    zw = tempo_zeile(T(V6, 700, "2026-12-10"))
    ok(zw == "⚠️ TEMPO: −5/Tag (nötig −10/Tag) → Ziel 60 % voraussichtlich am 30.12. — ZU LANGSAM — Vorrang-Liste und SPECS_ANTEIL_S prüfen (automation/cj_specs_backfill.mjs, dropship/_cj_specs_vorn.txt)",
       "Warnzeile WÖRTLICH (mit Hinweis ausgeschrieben, nicht aus TEMPO_WARN/TEMPO_HINWEIS gebaut)")
    print("Plausibilität (rein):")
    PV = [("2026-12-05", 3200, 2200), ("2026-12-06", 3000, 2100), ("2026-12-07", 2988, 2133)]   # neuester Eintrag 07.12.: gesamt 2988 — darauf bezieht sich «zuletzt»
    ok(letztes_gesamt(PV, "2026-12-08") == 2988 and letztes_gesamt(list(reversed(PV)), "2026-12-08") == 2988, "letzter Verlaufswert «gesamt» = der des NEUESTEN Eintrags (nicht des ältesten, unabhängig von der Reihenfolge)")
    ok(letztes_gesamt(PV, "2026-12-07") == 2988, "ein Eintrag von HEUTE zählt (früherer Lauf desselben Tages)")
    ok(letztes_gesamt(PV, "2026-12-06") == 3000, "Zukünftiges zählt nicht (heute 06.12.: der Eintrag vom 07.12. wird übersprungen)")
    ok(letztes_gesamt(PV + [("2026-12-08", None, 5), ("2026-12-09", 0, 5), ("kaputt", 9999, 1), ("2026-12-09", "x", 5), (), None], "2026-12-10") == 2988,
       "leeres gesamt, 0, Buchstaben, kaputtes Datum und kaputte Einträge werden übersprungen — es gilt der letzte LESBARE Wert")
    ok(letztes_gesamt([], "2026-12-08") is None and letztes_gesamt(None, "2026-12-08") is None and letztes_gesamt([("2026-12-07", None, 5)], "2026-12-08") is None, "kein lesbarer Wert → None")
    try:
        letztes_gesamt(PV, "kein-datum")
        ok(False, "letztes_gesamt: unlesbares heute muss ValueError werfen")
    except ValueError:
        ok(True, "letztes_gesamt: unlesbares heute → ValueError (kein stilles «plausibel»)")
    ok(messung_plausibel(PV, 2950, "2026-12-08") == (True, 2988), "Gegenprobe: normale kleine Schwankung (2988 → 2950) bleibt plausibel")
    ok(messung_plausibel(PV, 1494, "2026-12-08") == (True, 2988), "Grenze: genau die Hälfte (1494 von 2988) ist noch plausibel")
    ok(messung_plausibel(PV, 1493, "2026-12-08") == (False, 2988), "Grenze: eine Uhr weniger als die Hälfte (1493) ist unplausibel")
    ok(messung_plausibel(PV, 1550, "2026-12-08") == (True, 2988), "Bezug ist der NEUESTE Wert (2988 → Hälfte 1494), nicht der älteste (3200 → Hälfte 1600): 1550 ist plausibel")
    ok(messung_plausibel(PV + [("2026-12-20", 5000, 1)], 2000, "2026-12-08") == (True, 2988), "ein Zukunftseintrag (gesamt 5000) verschiebt die Schwelle nicht")
    ok(messung_plausibel(PV + [("2026-12-08", 0, 5)], 1000, "2026-12-09") == (False, 2988), "ein Eintrag mit gesamt 0 schaltet die Prüfung nicht ab (übersprungen, 2988 gilt weiter)")
    ok(messung_plausibel(PV, 0, "2026-12-08") == (False, 2988), "n == 0 mit Verlauf ist unplausibel")
    ok(messung_plausibel([], 0, "2026-12-08") == (False, None), "n == 0 OHNE Verlauf ist unplausibel (der Zweig n == 0 trägt hier allein)")
    ok(messung_plausibel([], 1, "2026-12-08") == (True, None) and messung_plausibel([("2026-12-07", None, 5)], 1, "2026-12-08") == (True, None), "ohne Vorwert ist jedes n > 0 plausibel (nichts zu vergleichen)")
    ok(PLAUSIBEL_ANTEIL == 0.5, "Schwelle wörtlich 0.5 (die Hälfte)")
    print("Verlaufsdatei:")
    t1 = verlauf_text("", verlauf_zeile("2026-12-06", 2968, 2153, 815))
    ok(t1 == VERLAUF_KOPF + "\n2026-12-06\t2968\t2153\t815\t\t\n", "Anfangszeile vom 06.12.: Kopf + 6 Spalten, die letzten beiden leer")
    ok(verlauf_parsen(t1) == [("2026-12-06", 2968, 2153)], "die Anfangszeile wird gelesen (leere Spalten brechen nichts)")
    t2 = verlauf_text(t1, verlauf_zeile("2026-12-07", 2988, 2133, 855, 19, 2127))
    ok(t2.splitlines()[2] == "2026-12-07\t2988\t2133\t855\t19\t2127" and len(t2.splitlines()) == 3, "zweiter Tag wird angehängt")
    t3 = verlauf_text(t2, verlauf_zeile("2026-12-07", 2988, 2100, 888, 50, 2096))
    ok(len(t3.splitlines()) == 3 and t3.splitlines()[2] == "2026-12-07\t2988\t2100\t888\t50\t2096", "derselbe Tag ersetzt die Zeile (je Tag höchstens eine)")
    t4 = verlauf_text(t3, verlauf_zeile("2026-12-05", 2950, 2160, 790))
    ok([z.split("\t")[0] for z in t4.splitlines()[1:]] == ["2026-12-05", "2026-12-06", "2026-12-07"], "nach Datum sortiert, auch wenn ein früherer Tag später kommt")
    t5 = verlauf_text("# eigener Kommentar\nmurks\n" + t4, verlauf_zeile("2026-12-08", 1, 1, 0))
    ok(t5.count(VERLAUF_KOPF) == 1 and t5.splitlines()[0] == VERLAUF_KOPF and "# eigener Kommentar" in t5 and "\nmurks\n" in t5, "Kopf genau einmal oben; fremde Kommentare und unlesbare Zeilen bleiben erhalten (nichts wird still gestrichen)")
    ok(verlauf_text(t5, verlauf_zeile("2026-12-08", 1, 1, 0)) == t5, "dieselbe Zeile noch einmal → Datei bitgleich (idempotent)")
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "v.tsv")
        verlauf_schreiben(p, "2026-12-06", 2968, 2153, 815)
        verlauf_schreiben(p, "2026-12-07", 2988, 2133, 855, 19, 2127)
        verlauf_schreiben(p, "2026-12-07", 2988, 2131, 857, 21, 2125)
        ok(verlauf_lesen(p) == [("2026-12-06", 2968, 2153), ("2026-12-07", 2988, 2131)] and open(p, encoding="utf-8").read().count("\n2026-12-07\t") == 1,
           "Datei-Weg: anlegen, fortschreiben, derselbe Tag ersetzt — eine Zeile je Tag")
        ok(not [f for f in os.listdir(td) if f.startswith(".vorn_")] and verlauf_lesen(os.path.join(td, "fehlt.tsv")) == [], "atomar (kein Zwischenfile bleibt liegen); fehlende Datei = leerer Verlauf")
        vor_a, ersetzen = open(p, "rb").read(), os.replace

        def scheitert(*_a, **_k):
            raise OSError("Probe: Ersetzen scheitert")
        os.replace = scheitert
        try:
            try:
                verlauf_schreiben(p, "2026-12-08", 2990, 2110, 880)
            except OSError:
                pass
        finally:
            os.replace = ersetzen
        ok(open(p, "rb").read() == vor_a and not [f for f in os.listdir(td) if f.startswith(".vorn_")],
           "atomar: scheitert das Ersetzen, bleibt die alte Datei unverändert und kein Zwischenfile liegt herum (kein halb geschriebener Verlauf)")
    ok(_tag("2026-12-07") == D(2026, 12, 7) and _tag("20261207") is None and _tag("2026-12-07x") is None and _tag("2026-13-01") is None and _tag("") is None and _tag(None) is None,
       "Datum nur als JJJJ-MM-TT (20261207, Zusätze, Monat 13, leer, None → None)")
    ok(_ganz("12") == 12 and _ganz(" 7 ") == 7 and _ganz(3.0) == 3 and _ganz("") is None and _ganz(None) is None and _ganz("1.5") is None and _ganz(True) is None and _ganz(float("nan")) is None,
       "Zahl aus einem Verlaufsfeld: leer, None, Buchstaben, Dezimal-Text, Wahrheitswert, NaN → None")
    print("Schalter und Pfad:")
    ok(not schreiben_erlaubt({}) and not schreiben_erlaubt({"VERLAUF_SCHREIBEN": "0"}) and not schreiben_erlaubt({"VERLAUF_SCHREIBEN": ""}) and not schreiben_erlaubt({"VERLAUF_SCHREIBEN": "true"})
       and not schreiben_erlaubt({"VERLAUF_SCHREIBEN": "2"}) and schreiben_erlaubt({"VERLAUF_SCHREIBEN": "1"}), "geschrieben wird NUR bei VERLAUF_SCHREIBEN=1 (nicht gesetzt, 0, leer, true, 2 → nein)")
    ok(verlauf_pfad({}) == VERLAUF and verlauf_pfad({"UHREN_VERLAUF_DATEI": ""}) == VERLAUF and verlauf_pfad({"UHREN_VERLAUF_DATEI": "/x/y.tsv"}) == "/x/y.tsv"
       and VERLAUF.endswith(os.path.join("dropship", "_uhren_datenblatt_verlauf.tsv")), "Pfad: Standard dropship/_uhren_datenblatt_verlauf.tsv, UHREN_VERLAUF_DATEI lenkt um")
    print("Fortschritt-Zeilen (lauf_fortschritt, offline):")
    # Fixture (stimmig): heute 8 Uhren (5 ohne Block, 3 mit), gestern 12 (11 ohne, 1 mit). EIGENE Handrechnung der 4. Zeile (nicht aus dem Code übernommen): ohne 5 − 60 % von 8 (= 4.8) = 0.2 Uhren zu viel;
    # 13 Resttage bis 20.12. → nötig 0.2 / 13 = 0.0154 → «0.02»; Tempo 11 → 5 ohne Block in 1 Tag = 6/Tag → «−6»; Prognose 0.2 / 6 = 0.03 → aufgerundet 1 Tag → 08.12.
    # Das ist dieselbe Zeile, die der Prüfbericht für seine Daten (3 Uhren, Verlauf 10/8) nannte und die ich mit tempo() nachgerechnet habe. Seine Daten selbst sind unter der Plausibilitätsregel
    # ein Köder (3 Uhren nach 10 = unter der Hälfte) und stehen unten als solcher.
    VK = "# datum\tgesamt\tohne\tmit\tvorrang_gesetzt\tvorrang_offen"   # wörtlich (nicht VERLAUF_KOPF): sonst prüfte der Test die Konstante nur gegen sich selbst
    Z1 = "Faktenblock «Uhren» (aktiv): 8 Produkte · ohne Block 5 (62.5 %) · mit Block 3 · fremde Liste 0   [Ziel: unter 60 % bis 20.12.2026; Ausgang 06.12.: 2153 von 2968 = 72.5 %]"
    Z2 = "Vorrang-Liste: 3 Handles · gesetzt 1 · schon eine Liste 0 · ohne belegte Fakten 0 · bei CJ ausgelistet 0 · sonst quittiert 0 · offen 2 (Stufe 1 offen: 0)"
    Z3 = "Stichprobe (bis 5 gesetzte, live gelesen): h1: 1 Zeilen"
    Z4 = "Tempo: −6/Tag (nötig −0.02/Tag) → Ziel 60 % voraussichtlich am 08.12. — IM PLAN"
    UB = [U(f"h{i}", f"2026-08-0{i}", BL if i in (1, 4, 5) else "<p>x</p>") for i in range(1, 9)]                # h1/h4/h5 mit Block, h2/h3/h6/h7/h8 ohne
    UH = lambda k, ohne: [U(f"x{i}", "2026-08-01", "<p>x</p>" if i < ohne else BL) for i in range(k)]           # k Uhren, davon `ohne` ohne Block
    W12 = VK + "\n2026-12-06\t12\t11\t1\t\t\n"                                                                    # Verlauf: gestern 12 Uhren, 11 ohne Block
    with tempfile.TemporaryDirectory() as td:
        vorn, led, vf = (os.path.join(td, n) for n in ("vorn.txt", "led.txt", "verlauf.tsv"))
        open(vorn, "w", encoding="utf-8").write("# kopf\nh1\tuhr-1-bestellt\nh2\tuhr-2\nh3\tuhr-2\n")   # dritter Handle offen → gesetzt 1 / offen 2 (bei 1/1 fiele ein Vertauschen der Spalten nie auf)
        open(led, "w", encoding="utf-8").write("h1\tgesetzt-8\n")
        open(vf, "w", encoding="utf-8").write(W12)

        def v_neu(name, text):
            p = os.path.join(td, name)
            open(p, "w", encoding="utf-8").write(text)
            return p
        vor = open(vf, "rb").read()
        zl4, rc = lauf_fortschritt(UB, vorn, led, vf, "2026-12-07", False)
        ok(rc == 0 and zl4 == [Z1, Z2, Z3, Z4],
           "Zeilen EXAKT: Zähler, Vorrang-Liste (gesetzt 1 / offen 2), Stichprobe und 4. Zeile «Tempo: −6/Tag (nötig −0.02/Tag) → Ziel 60 % voraussichtlich am 08.12. — IM PLAN»")
        ok(open(vf, "rb").read() == vor and len(os.listdir(td)) == 3, "ohne Schreibschalter bleibt die Verlaufsdatei bitgleich und es entsteht keine Zwischendatei (schreibt NICHTS)")
        zl5, rc = lauf_fortschritt(UB, vorn, led, vf, "2026-12-07", True)
        ok(rc == 0 and zl5 == [Z1, Z2, Z3, Z4, "Verlauf: Zeile für 2026-12-07 geschrieben (verlauf.tsv)"], "mit Schreibschalter: dieselben 4 Zeilen + eine Quittung")
        ok(open(vf, encoding="utf-8").read() == W12 + "2026-12-07\t8\t5\t3\t1\t2\n", "geschriebene Zeile: Datum, gesamt 8, ohne 5, mit 3, Vorrang gesetzt 1 / offen 2 (asymmetrisch — Vertauschen der Spalten fiele auf)")
        lauf_fortschritt(UB, vorn, led, vf, "2026-12-07", True)
        ok(open(vf, encoding="utf-8").read().count("2026-12-07\t") == 1, "zweiter Lauf am selben Tag ersetzt die Zeile (eine je Tag)")
        vf2 = os.path.join(td, "v2.tsv")
        zl3, rc = lauf_fortschritt(UB, os.path.join(td, "fehlt.txt"), led, vf2, "2026-12-07", True)
        ok(len(zl3) == 4 and zl3[1] == "keine Vorrang-Liste (dropship/_cj_specs_vorn.txt fehlt)" and zl3[2].startswith("Tempo: Verlauf zu kurz")
           and open(vf2, encoding="utf-8").read().splitlines()[1] == "2026-12-07\t8\t5\t3\t\t", "ohne Vorrang-Liste: Hinweiszeile, Tempo folgt, Vorrang-Spalten bleiben leer")
        zl6, rc = lauf_fortschritt(UB, vorn, led, os.path.join(td, "gibtsnicht", "v.tsv"), "2026-12-07", True)
        ok(rc == 1 and zl6[-1].startswith("⚠️ Verlauf NICHT geschrieben: "), "Schreibfehler → Exit 1 und eine laute Zeile (der Aufseher meldet sie ⚠️), kein stilles Scheitern")

        print("Plausibilität (lauf_fortschritt, Köder):")
        # Köder 1: leere, aber gültige Antwort (uhren=[]) — vor der Härtung «Tempo: Ziel erreicht … — ERREICHT» und die Zeile «0 0 0» im Verlauf
        qa = v_neu("qa.tsv", W12)
        vor_qa = open(qa, "rb").read()
        ZA = "⚠️ TEMPO: Messung unplausibel (0 aktive Uhren, zuletzt 12) — nichts geschrieben"
        za, rca = lauf_fortschritt([], vorn, led, qa, "2026-12-07", True)
        ok(rca == 1 and len(za) == 4 and za[-1] == ZA and za[-1].startswith("⚠️ TEMPO"), "Köder uhren=[] (mit Schreibschalter): Exit 1, letzte Zeile exakt «⚠️ TEMPO: Messung unplausibel (0 aktive Uhren, zuletzt 12) — nichts geschrieben»")
        ok(open(qa, "rb").read() == vor_qa and not [f for f in os.listdir(td) if f.startswith(".vorn_")], "Köder uhren=[]: Verlaufsdatei bitgleich (nichts geschrieben), kein Zwischenfile")
        ok(not any("ERREICHT" in z or z.startswith("Tempo:") for z in za), "Köder uhren=[]: keine «Ziel erreicht»-Zeile und keine Tempo-Rechnung aus einer leeren Messung")
        za2, rca2 = lauf_fortschritt([], vorn, led, qa, "2026-12-07", False)
        ok(rca2 == 1 and za2 == za, "Köder uhren=[] auch im reinen Lesemodus: Exit 1, dieselben Zeilen (ein Handaufruf zeigt es ebenfalls)")
        # Köder 1b: erster Lauf überhaupt (kein Verlauf) — hier trägt der Zweig n == 0 allein
        qb = os.path.join(td, "qb.tsv")
        zb, rcb = lauf_fortschritt([], vorn, led, qb, "2026-12-07", True)
        ok(rcb == 1 and zb[-1] == "⚠️ TEMPO: Messung unplausibel (0 aktive Uhren, zuletzt kein Wert) — nichts geschrieben" and not os.path.exists(qb), "Köder uhren=[] ohne Verlauf: Exit 1, «zuletzt kein Wert», die Datei wird nicht angelegt")
        # Köder 2: n unter der Hälfte des letzten Werts (5 von 12, Hälfte = 6)
        zc, rcc = lauf_fortschritt(UH(5, 3), vorn, led, qa, "2026-12-07", True)
        ok(rcc == 1 and zc[-1] == "⚠️ TEMPO: Messung unplausibel (5 aktive Uhren, zuletzt 12) — nichts geschrieben" and open(qa, "rb").read() == vor_qa and len(zc) == 4, "Köder «n unter der Hälfte» (5 von 12): Exit 1, Verlauf bitgleich, keine Tempo-Zeile")
        # Köder 3: die Testdaten des Prüfberichts (3 Uhren nach Vorwert 10) — nach der neuen Regel selbst unplausibel
        qe = v_neu("qe.tsv", VK + "\n2026-12-06\t10\t8\t2\t\t\n")
        zd, rcd = lauf_fortschritt(UB[:3], vorn, led, qe, "2026-12-07", True)
        ok(rcd == 1 and zd[-1] == "⚠️ TEMPO: Messung unplausibel (3 aktive Uhren, zuletzt 10) — nichts geschrieben" and open(qe, "rb").read() == VK.encode() + b"\n2026-12-06\t10\t8\t2\t\t\n",
           "Köder = die Testdaten des Prüfberichts (3 Uhren nach 10): Exit 1, nichts geschrieben")
        # Köder 4: der Vorwert stammt von HEUTE (früherer Lauf desselben Tages: vf trägt oben die Zeile 07.12. mit gesamt 8)
        zh, rch = lauf_fortschritt(UH(3, 2), vorn, led, vf, "2026-12-07", True)
        ok(rch == 1 and zh[-1] == "⚠️ TEMPO: Messung unplausibel (3 aktive Uhren, zuletzt 8) — nichts geschrieben", "Köder: der Vorwert darf die Zeile von HEUTE sein (zweiter Lauf desselben Tages: 3 nach 8)")
        # Grenze und Gegenproben: genau die Hälfte und eine normale Schwankung rechnen und schreiben weiter
        zg, rcg = lauf_fortschritt(UH(6, 4), vorn, led, qa, "2026-12-07", True)
        ok(rcg == 0 and zg[-1] == "Verlauf: Zeile für 2026-12-07 geschrieben (qa.tsv)" and open(qa, encoding="utf-8").read().splitlines()[-1] == "2026-12-07\t6\t4\t2\t1\t2",
           "Grenze: genau die Hälfte (6 von 12) ist plausibel → rechnet und schreibt")
        qf = v_neu("qf.tsv", VK + "\n2026-12-06\t2988\t2133\t855\t19\t2127\n")
        zf, rcf = lauf_fortschritt(UH(2950, 2100), vorn, led, qf, "2026-12-07", True)
        ok(rcf == 0 and zf[3] == "Tempo: −33/Tag (nötig −25/Tag) → Ziel 60 % voraussichtlich am 17.12. — IM PLAN" and open(qf, encoding="utf-8").read().splitlines()[-1] == "2026-12-07\t2950\t2100\t850\t1\t2",
           "Gegenprobe: normale kleine Schwankung 2988 → 2950 rechnet (−33/Tag) und schreibt weiter")

    print("main() (offline: lade_uhren untergeschoben, Pfade und Uhr ersetzt):")

    def main_offline(args, uhren, umg, vorn_p, led_p, koeder_p):
        """main(args) ohne Netz, ohne die echte Verlaufsdatei und mit fester Uhr (UTC-Tag 01.12.2026, bewusst vor «heute»: ein Mutant mit der lokalen Uhr fiele dadurch immer auf). Für den Aufruf werden
        lade_uhren (liefert `uhren`), lade_signale/lade_bestellt (werfen: --fortschritt darf sie nicht laden), VORN, LEDGER, VERLAUF (Köderpfad: schriebe main trotz Umlenkung in die Standarddatei,
        läge die Zeile dort), time.gmtime und die zwei Umgebungsvariablen ersetzt und danach IMMER zurückgesetzt. → (Rückgabe von main, Ausgabezeilen)."""
        g = globals()
        namen = ("lade_uhren", "lade_signale", "lade_bestellt", "selbsttest", "mutation", "VORN", "LEDGER", "VERLAUF")
        schalter = ("UHREN_VERLAUF_DATEI", "VERLAUF_SCHREIBEN")
        alt_g, alt_env, alt_gm, puffer = {k: g[k] for k in namen}, {k: os.environ.get(k) for k in schalter}, time.gmtime, io.StringIO()

        def verboten(*_a, **_k):
            raise AssertionError("--fortschritt darf weder Signale noch Bestellungen laden")

        def rekursion(*_a, **_k):   # Zwischenfall 07.12.2026: eine Weiche in main(), die --fortschritt in selbsttest()/mutation() lenkt, startete über die Mutationsprobe endlos neue Prozesse
            raise AssertionError("--fortschritt darf weder selbsttest() noch mutation() starten (Selbst-Rekursion: so entstanden am 07.12.2026 ~1400 Prozesse)")
        try:
            g.update(lade_uhren=lambda: uhren, lade_signale=verboten, lade_bestellt=verboten, selbsttest=rekursion, mutation=rekursion, VORN=vorn_p, LEDGER=led_p, VERLAUF=koeder_p)
            for k in schalter:
                os.environ.pop(k, None)
            os.environ.update(umg)
            time.gmtime = lambda *_a: time.struct_time((2026, 12, 1, 9, 30, 0, 1, 335, 0))
            with contextlib.redirect_stdout(puffer):
                rc = main(args)
        except Exception as e:   # ein Mutant in main() soll als FEHLER im Test erscheinen, nicht den ganzen Selbsttest abbrechen
            rc = f"{type(e).__name__}: {e}"
        finally:
            time.gmtime = alt_gm
            g.update(alt_g)
            for k, v in alt_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        return rc, puffer.getvalue().splitlines()
    orig = (lade_uhren, lade_signale, lade_bestellt, selbsttest, mutation, VORN, LEDGER, VERLAUF, time.gmtime, os.environ.get("UHREN_VERLAUF_DATEI"), os.environ.get("VERLAUF_SCHREIBEN"))
    with tempfile.TemporaryDirectory() as td:
        vorn, led, probe = (os.path.join(td, n) for n in ("vorn.txt", "led.txt", "probe.tsv"))
        koeder = os.path.join(td, "koeder", "echt.tsv")   # steht für die Standarddatei VERLAUF — wird nie angelegt, wenn main die Umlenkung beachtet
        open(vorn, "w", encoding="utf-8").write("# kopf\nh1\tuhr-1-bestellt\nh2\tuhr-2\nh3\tuhr-2\n")
        open(led, "w", encoding="utf-8").write("h1\tgesetzt-8\n")
        P0 = VK + "\n2026-11-30\t12\t11\t1\t\t\n"
        open(probe, "w", encoding="utf-8").write(P0)
        direkt, _ = lauf_fortschritt(UB, vorn, led, probe, "2026-12-01", False)   # Referenz ohne main(): dieselben Eingaben, derselbe Tag
        rc, z = main_offline(["--fortschritt"], UB, {"UHREN_VERLAUF_DATEI": probe}, vorn, led, koeder)
        ok(rc == 0 and z == direkt and len(z) == 4 and z[3].startswith("Tempo: −6/Tag") and not z[3].startswith("Tempo: Verlauf zu kurz"),
           "main(['--fortschritt']): Exit 0 und genau die Zeilen von lauf_fortschritt (Vorrang-Liste, Ledger, Verlaufsdatei aus UHREN_VERLAUF_DATEI, Tag aus der UTC-Uhr), ohne Signale/Bestellungen zu laden")
        ok(open(probe, "rb").read() == P0.encode() and not os.path.exists(koeder), "main ohne VERLAUF_SCHREIBEN schreibt NICHTS (weder die umgelenkte Datei noch die Standarddatei)")
        rc, z = main_offline(["--fortschritt"], UB, {"UHREN_VERLAUF_DATEI": probe, "VERLAUF_SCHREIBEN": "1"}, vorn, led, koeder)
        ok(rc == 0 and z == direkt + ["Verlauf: Zeile für 2026-12-01 geschrieben (probe.tsv)"] and open(probe, encoding="utf-8").read() == P0 + "2026-12-01\t8\t5\t3\t1\t2\n" and not os.path.exists(koeder),
           "main mit VERLAUF_SCHREIBEN=1: schreibt die Zeile des UTC-Tages in die UMGELENKTE Datei und druckt die Quittung; die Standarddatei bleibt unberührt")
        kaputt = os.path.join(td, "gibtsnicht", "v.tsv")
        rc, z = main_offline(["--fortschritt"], UB, {"UHREN_VERLAUF_DATEI": kaputt, "VERLAUF_SCHREIBEN": "1"}, vorn, led, koeder)
        ok(rc == 1 and len(z) == 5 and z[-1].startswith("⚠️ Verlauf NICHT geschrieben: ") and not os.path.exists(os.path.dirname(kaputt)),
           "Schreibfehler durch main() hindurch: Exit 1 UND die Zeile «⚠️ Verlauf NICHT geschrieben: …» auf der Ausgabe (sonst meldet der Aufseher nichts)")
        vor_p = open(probe, "rb").read()
        rc, z = main_offline(["--fortschritt"], [], {"UHREN_VERLAUF_DATEI": probe, "VERLAUF_SCHREIBEN": "1"}, vorn, led, koeder)
        ok(rc == 1 and z[-1] == "⚠️ TEMPO: Messung unplausibel (0 aktive Uhren, zuletzt 8) — nichts geschrieben" and open(probe, "rb").read() == vor_p and not os.path.exists(koeder),
           "Köder uhren=[] durch main() hindurch: Exit 1, letzte Zeile «⚠️ TEMPO: Messung unplausibel (0 aktive Uhren, zuletzt 8) — nichts geschrieben», Verlauf bitgleich")
        # Prüfung 2 (07.12., Mangel 5): die Aufrufstelle von `heute` in lauf_fortschritt — ein Eintrag aus der Zukunft (Uhrenfehler) darf die Plausibilitätsschwelle nicht bestimmen
        probe2 = os.path.join(td, "probe2.tsv")
        P2 = VK + "\n2026-11-30\t12\t11\t1\t\t\n2026-12-20\t5000\t4000\t1000\t\t\n"
        open(probe2, "w", encoding="utf-8").write(P2)
        z2, rc2 = lauf_fortschritt(UB, vorn, led, probe2, "2026-12-01", True)
        ok(rc2 == 0 and z2[-1].startswith("Verlauf: Zeile für 2026-12-01 geschrieben") and not any(x.startswith(TEMPO_WARN) for x in z2) and open(probe2, encoding="utf-8").read() == VK + "\n2026-11-30\t12\t11\t1\t\t\n2026-12-01\t8\t5\t3\t1\t2\n2026-12-20\t5000\t4000\t1000\t\t\n",
           "lauf_fortschritt: ein Zukunftseintrag (20.12., gesamt 5000) im Verlauf verschiebt die Plausibilitätsschwelle nicht — 8 Uhren gegen den Vorwert 12 vom 30.11. rechnen und schreiben")
    ok((lade_uhren, lade_signale, lade_bestellt, selbsttest, mutation, VORN, LEDGER, VERLAUF, time.gmtime, os.environ.get("UHREN_VERLAUF_DATEI"), os.environ.get("VERLAUF_SCHREIBEN")) == orig,
       "der main()-Probelauf hat alles zurückgesetzt (Funktionen, Pfade, Uhr, Umgebungsvariablen)")
    # Rekursionssperre (Zwischenfall 07.12.2026): statisch geprüft, NICHT durch einen Aufruf von mutation() — fehlte die Sperre, startete genau dieser Test die Kette
    q = open(os.path.abspath(__file__), encoding="utf-8").read()
    fm = next(n for n in ast.parse(q).body if isinstance(n, ast.FunctionDef) and n.name == "mutation")
    erste = [n for n in fm.body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))][0]   # die erste Anweisung nach dem Docstring
    segm = ast.get_source_segment(q, fm)
    ok(isinstance(erste, ast.If) and "UHREN_MUTATION_EBENE" in ast.dump(erste.test) and any(isinstance(b, ast.Return) and isinstance(b.value, ast.Constant) and b.value.value == 2 for b in erste.body)
       and segm.index("UHREN_MUTATION_EBENE") < segm.index("subprocess.Popen"),
       "mutation() beginnt mit der Rekursionssperre (UHREN_MUTATION_EBENE gesetzt → Exit 2), bevor ein Prozess gestartet wird")
    ok('UHREN_MUTATION_EBENE="1"' in segm and "start_new_session=True" in segm and "os.killpg" in segm,
       "mutation() gibt den Kindern die Sperre mit und startet sie in eigener Prozessgruppe, die bei Zeitüberschreitung stirbt")
    real_nachher = hashlib.sha256(open(VERLAUF, "rb").read()).hexdigest() if os.path.exists(VERLAUF) else None
    ok(real_vorher == real_nachher, "der Selbsttest hat die echte Verlaufsdatei nicht berührt")
    print(f"uhren_specs_vorn selbsttest: {'ALLES OK' if not fehler else str(len(fehler)) + ' FEHLER'}")
    return 0 if not fehler else 1


MUTATIONEN = [
    ("Fortschritt: «upgrade» zählt nicht als gesetzt", 'elif re.match(r"(gesetzt|upgrade)-", e):', 'elif re.match(r"(gesetzt)-", e):'),
    ("Fortschritt: Stufe-1-offen zählt Stufe 2", 'z["stufe1_offen"] += v.startswith("uhr-1")', 'z["stufe1_offen"] += v.startswith("uhr-2")'),
    ("Fortschritt: die ERSTE Ledger-Zeile gilt", "        erg[h] = e\n", "        erg.setdefault(h, e)\n"),
    ("Fortschritt: Ledger-Zeilen fremder Handles zählen mit", "    for h, v in paare:\n        e = erg.get(h)", "    for h, v in paare + [(k, \"uhr-2\") for k in erg if k not in {p for p, _ in paare}]:\n        e = erg.get(h)"),
    ("Uhren mit Block werden aufgenommen", 'or zustand(u.get("html")) != "ohne":', "or False:"),
    ("Im Ledger Quittiertes wird aufgenommen", "if h in gesehen or h in quittiert or", "if h in gesehen or"),
    ("Dubletten bleiben", "if h in gesehen or h in quittiert or", "if h in quittiert or"),
    ("Bestellung zählt nicht höher als Sitzungen", "key=lambda d: (-d[\"b\"], -d[\"s\"],", "key=lambda d: (-d[\"s\"], -d[\"b\"],"),
    ("GSC-Klicks zählen nicht vor Impressionen", "-d[\"kl\"], -d[\"impr\"],", "-d[\"impr\"], -d[\"kl\"],"),
    ("nur Impressionen ohne Klick sind kein Signal", "(b or s or kl or impr or bes)", "(b or s or kl or bes)"),
    ("Stufe 2: älteste zuerst", "st2 = sorted(sorted(st2, key=lambda d: d[\"handle\"]), key=lambda d: d[\"created\"], reverse=True)", "st2 = sorted(sorted(st2, key=lambda d: d[\"handle\"]), key=lambda d: d[\"created\"])"),
    ("Stornierte Bestellungen zählen mit", 'if o.get("cancelledAt"):\n            continue', "if False:\n            continue"),
    ("Kollektionsseiten zählen als Produkt", 'PRODUKT_RE = re.compile(r"/products/([^/?#]+)")', 'PRODUKT_RE = re.compile(r"/(?:products|collections)/([^/?#]+)")'),
    ("GSC-Zeilen desselben Handles werden nicht addiert", "a[0] += int(r.get(\"impressions\") or 0)\n        a[1] += int(r.get(\"clicks\") or 0)", "a[0] = int(r.get(\"impressions\") or 0)\n        a[1] = int(r.get(\"clicks\") or 0)"),
    ("Fremdprodukte in Bestellungen zählen", "if h in uhren:\n                n[h]", "if True:\n                n[h]"),
    # ---- Tempo-Wächter (07.12.2026): je Schutzbedingung der neuen Funktionen mindestens ein Mutant
    ("Tempo: Vorzeichen der Steigung gedreht", "pro_tag = (alt[1] - ohne) / alt[0] if alt else None", "pro_tag = (ohne - alt[1]) / alt[0] if alt else None"),
    ("Tempo: nötig = Überschuss durch (Resttage + 1)", "noetig = ueberschuss / rest\n", "noetig = ueberschuss / (rest + 1)\n"),
    ("Tempo: nötig = Überschuss MAL Resttage", "noetig = ueberschuss / rest\n", "noetig = ueberschuss * rest\n"),
    ("Tempo: Gleichstand mit dem nötigen Tempo gilt als zu langsam", "elif pro_tag >= noetig:", "elif pro_tag > noetig:"),
    ("Tempo: Schwelle im_plan/zu_langsam umgedreht", "elif pro_tag >= noetig:", "elif pro_tag <= noetig:"),
    ("Tempo: Fenster schliesst den 7. Tag aus", "if 1 <= alter <= TEMPO_FENSTER and", "if 1 <= alter < TEMPO_FENSTER and"),
    ("Tempo: Fenster 8 statt 7 Tage", "TEMPO_FENSTER = 7              #", "TEMPO_FENSTER = 8              #"),
    ("Tempo: Fenster nur 3 Tage", "TEMPO_FENSTER = 7              #", "TEMPO_FENSTER = 3              #"),
    ("Tempo: jüngster statt ältester Messpunkt", "(alt is None or alter > alt[0])", "(alt is None or alter < alt[0])"),
    ("Tempo: ein Eintrag von heute zählt als Messpunkt", "if 1 <= alter <= TEMPO_FENSTER and", "if 0 <= alter <= TEMPO_FENSTER and"),
    ("Tempo: Einträge aus der Zukunft zählen", "if 1 <= alter <= TEMPO_FENSTER and", "if alter <= TEMPO_FENSTER and"),
    ("Tempo: Gleichstand mit dem Ziel gilt nicht als erreicht", "if ueberschuss <= 0:", "if ueberschuss < 0:"),
    ("Tempo: am Ziel-Tag selbst wird noch durch 0 Resttage geteilt", "elif rest <= 0:\n        status", "elif rest < 0:\n        status"),
    ("Tempo: Stillstand (±0) gilt als Fortschritt", "elif pro_tag <= 0:", "elif pro_tag < 0:"),
    ("Tempo: Prognose rundet ab statt auf", "math.ceil(ueberschuss / pro_tag)", "math.floor(ueberschuss / pro_tag)"),
    ("Tempo: keine Obergrenze für die Prognose (Datumsüberlauf)", "        if tage <= 3650:", "        if True:"),
    ("Tempo: leeres «ohne» im Verlauf wird nicht übersprungen", "if d is None or o is None:\n            continue", "if d is None:\n            continue"),
    ("Tempo: Zielzahl aus «ohne» statt «gesamt»", "ueberschuss = ohne - ziel_prozent * gesamt / 100.0", "ueberschuss = ohne - ziel_prozent * ohne / 100.0"),
    ("Datum: auch andere ISO-Formen (20261207) gelten", 'if not re.fullmatch(r"\\d{4}-\\d{2}-\\d{2}", s):\n        return None', "if False:\n        return None"),
    ("Zahl: ein Wahrheitswert zählt als 1", "    if isinstance(x, bool):\n        return None\n", "    if False:\n        return None\n"),
    ("Warnzeile: kein_fortschritt ohne ⚠️", 'if t["status"] in ("zu_langsam", "kein_fortschritt"):', 'if t["status"] in ("zu_langsam",):'),
    ("Warnzeile: zu_langsam ohne ⚠️", 'if t["status"] in ("zu_langsam", "kein_fortschritt"):', 'if t["status"] in ("kein_fortschritt",):'),
    ("Warnzeile: ohne Handlungshinweis", '+ " — " + TEMPO_HINWEIS', '+ ""'),
    ("Warnzeile: Präfix ohne ⚠️", 'TEMPO_WARN = "⚠️ TEMPO: "', 'TEMPO_WARN = "TEMPO: "'),
    ("Verlauf lesen: leeres «ohne» wird mitgenommen", "or _ganz(f[2]) is None:\n            continue\n        aus.append", "or False:\n            continue\n        aus.append"),
    ("Verlauf lesen: Kurzzeile (< 3 Felder) bricht das Lesen", "if len(f) < 3 or _tag(f[0]) is None or _ganz(f[2]) is None:", "if _tag(f[0]) is None or _ganz(f[2]) is None:"),
    ("Verlauf schreiben: derselbe Tag ersetzt nicht", "    daten[datum] = neue_zeile\n", "    daten.setdefault(datum, neue_zeile)\n"),
    ("Verlauf schreiben: nicht nach Datum sortiert", "[daten[k] for k in sorted(daten)]", "[daten[k] for k in daten]"),
    ("Verlauf schreiben: Kopf steht doppelt", "            if z.strip() != VERLAUF_KOPF:\n                kopf.append(z)", "            kopf.append(z)"),
    ("Verlauf schreiben: fremde Kommentare werden gestrichen", "                kopf.append(z)\n            continue", "                pass\n            continue"),
    ("Verlauf schreiben: unlesbare Zeilen werden still gestrichen", "            fremd.append(z)\n", "            pass\n"),
    ("Verlauf schreiben: nicht atomar (direkt in die Datei)", "schreiben_atomar(pfad, verlauf_text(alt, verlauf_zeile(datum, gesamt, ohne, mit, gesetzt, offen)))", "open(pfad, \"w\", encoding=\"utf-8\").write(verlauf_text(alt, verlauf_zeile(datum, gesamt, ohne, mit, gesetzt, offen)))"),
    ("Schalter: schreibt auch ohne VERLAUF_SCHREIBEN=1", 'return e.get("VERLAUF_SCHREIBEN") == "1"', 'return e.get("VERLAUF_SCHREIBEN") != "0"'),
    ("Schalter: jeder nicht leere Wert (auch «0») schaltet ein", 'return e.get("VERLAUF_SCHREIBEN") == "1"', 'return bool(e.get("VERLAUF_SCHREIBEN"))'),
    ("Pfad: UHREN_VERLAUF_DATEI wird ignoriert", 'return e.get("UHREN_VERLAUF_DATEI") or VERLAUF', "return VERLAUF"),
    ("Zeilen: der Schreibschalter wird ignoriert (schreibt immer)", "    if schreiben:\n        try:", "    if True:\n        try:"),
    ("Zeilen: ein Schreibfehler bleibt ohne Exit 1", "            rc = 1\n    return zeilen, rc", "            rc = 0\n    return zeilen, rc"),
    ("Zeilen: die Tempo-Zeile fehlt", 'zeilen.append(tempo_zeile(tempo(verlauf_lesen(verlauf_datei), n, zz["ohne"], heute)))', "pass"),
    # ---- Verdrahtung in main() (Härtung 07.12.2026): das vierte Feld nennt die Funktion, in der das Muster liegen MUSS — die Probe bricht ab, wenn es woanders (z. B. im Test-Text) läge.
    #      Bis dahin ersetzten die zwei ersten Mutanten die erste Fundstelle der DATEI und trafen den erwarteten Text im Selbsttest, nicht main().
    ("Weiche: --fortschritt landet in mutation() (Selbst-Rekursion, Zwischenfall 07.12.2026)", '    if "--mutation" in a:\n        return mutation()', '    if "--mutation" not in a:\n        return mutation()', "main"),
    ("Weiche: --fortschritt landet in selbsttest() (Selbst-Rekursion)", '    if "--selbsttest" in a:\n        return selbsttest()', '    if "--selbsttest" not in a:\n        return selbsttest()', "main"),
    ("Plausibilität: «heute» fehlt an der Aufrufstelle (ein Zukunftseintrag bestimmt die Schwelle)", "messung_plausibel(verlauf_lesen(verlauf_datei), n, heute)", 'messung_plausibel(verlauf_lesen(verlauf_datei), n, "2999-01-01")', "lauf_fortschritt"),
    ("Verdrahtung: main schreibt immer", "time.gmtime()), schreiben_erlaubt())", "time.gmtime()), True)", "main"),
    ("Verdrahtung: main ignoriert die Pfad-Umlenkung", "lauf_fortschritt(uhren, VORN, LEDGER, verlauf_pfad(),", "lauf_fortschritt(uhren, VORN, LEDGER, VERLAUF,", "main"),
    ("Verdrahtung: main nimmt die lokale statt der UTC-Uhr", 'time.strftime("%Y-%m-%d", time.gmtime()), schreiben_erlaubt())', 'time.strftime("%Y-%m-%d", time.localtime()), schreiben_erlaubt())', "main"),
    ("Verdrahtung: main vertauscht Vorrang-Liste und Ledger", "lauf_fortschritt(uhren, VORN, LEDGER,", "lauf_fortschritt(uhren, LEDGER, VORN,", "main"),
    ("Verdrahtung: main erkennt --fortschritt nicht (fällt in den Trockenlauf)", '    if "--fortschritt" in a:', "    if False:", "main"),
    ("Verdrahtung: main lädt bei --fortschritt auch Signale und Bestellungen (Punkte-/Netzverbrauch)", '    if "--fortschritt" in a:', '    lade_signale({u["handle"] for u in uhren})\n    if "--fortschritt" in a:', "main"),
    ("main: der Exit-Code von lauf_fortschritt wird verschluckt (immer 0)", '        print("\\n".join(zeilen))\n        return rc', '        print("\\n".join(zeilen))\n        return 0', "main"),
    ("main: die Zeilen von lauf_fortschritt werden nicht gedruckt", '        print("\\n".join(zeilen))\n        return rc', "        return rc", "main"),
    # ---- Härtung 07.12.2026, Prüfbericht Mangel 1: die überlebenden Mutanten aus der Tabelle des Prüfers (Alt → Neu wie dort, soweit der Quelltext sie noch so trägt)
    ("Tempo-Zeile: der Verlauf wird nicht gelesen (immer «Verlauf zu kurz»)", "tempo(verlauf_lesen(verlauf_datei), n,", "tempo([], n,", "lauf_fortschritt"),
    ("Tempo-Zeile: gesamt = ohne (falsche Zielzahl)", 'verlauf_lesen(verlauf_datei), n, zz["ohne"], heute)', 'verlauf_lesen(verlauf_datei), zz["ohne"], zz["ohne"], heute)', "lauf_fortschritt"),
    ("Verlauf schreiben: Vorrang gesetzt und offen vertauscht", 'zz["block"], gesetzt, offen)', 'zz["block"], offen, gesetzt)', "lauf_fortschritt"),
    ("Konstante: VERLAUF_KOPF ohne die Spalte vorrang_offen", r'VERLAUF_KOPF = "# datum\tgesamt\tohne\tmit\tvorrang_gesetzt\tvorrang_offen"', r'VERLAUF_KOPF = "# datum\tgesamt\tohne\tmit\tvorrang_gesetzt"'),
    ("Konstante: TEMPO_HINWEIS gekürzt", 'TEMPO_HINWEIS = "Vorrang-Liste und SPECS_ANTEIL_S prüfen (automation/cj_specs_backfill.mjs, dropship/_cj_specs_vorn.txt)"', 'TEMPO_HINWEIS = "Vorrang-Liste und SPECS_ANTEIL_S prüfen"'),
    ("Tempo: abs() auf dem Alter (ein Zukunftseintrag zählt als Vergangenheit)", "alter = (d_heute - d).days", "alter = abs((d_heute - d).days)", "tempo"),
    # ---- Härtung 07.12.2026, Prüfbericht Mangel 2: Plausibilität (leere oder eingebrochene Messung = unklar, nie «0»)
    ("Plausibilität: Prüfung entfernt (die unplausible Messung wird gerechnet und geschrieben)", "    if not plausibel:", "    if False:", "lauf_fortschritt"),
    ("Plausibilität: Rückkehr fehlt (rechnet und schreibt trotz Warnzeile weiter)", "        return zeilen, 1\n", "        pass\n", "lauf_fortschritt"),
    ("Plausibilität: Exit 0 statt 1 (der Aufseher meldet nichts)", "        return zeilen, 1\n", "        return zeilen, 0\n", "lauf_fortschritt"),
    ("Plausibilität: Warnzeile ohne das Präfix «⚠️ TEMPO»", 'f"{TEMPO_WARN}Messung unplausibel', 'f"Messung unplausibel', "lauf_fortschritt"),
    ("Plausibilität: Warnzeile nennt die Zahl der Uhren nicht", "({n} aktive Uhren, zuletzt", "(? aktive Uhren, zuletzt", "lauf_fortschritt"),
    ("Plausibilität: geprüft wird die Zahl OHNE Block statt aller aktiven Uhren", "messung_plausibel(verlauf_lesen(verlauf_datei), n, heute)", 'messung_plausibel(verlauf_lesen(verlauf_datei), zz["ohne"], heute)', "lauf_fortschritt"),
    ("Plausibilität: Schwelle 0.5 → 0.0 (nur n == 0 fiele noch auf)", "PLAUSIBEL_ANTEIL = 0.5 ", "PLAUSIBEL_ANTEIL = 0.0 "),
    ("Plausibilität: Schwelle 0.5 → 1.0 (jeder Rückgang gälte als unplausibel)", "PLAUSIBEL_ANTEIL = 0.5 ", "PLAUSIBEL_ANTEIL = 1.0 "),
    ("Plausibilität: genau die Hälfte gilt schon als unplausibel", "n < PLAUSIBEL_ANTEIL * zuletzt", "n <= PLAUSIBEL_ANTEIL * zuletzt", "messung_plausibel"),
    ("Plausibilität: der Zweig n == 0 fehlt", "    if n == 0:\n        return False, zuletzt\n", "", "messung_plausibel"),
    ("Plausibilität: der Zweig «unter der Hälfte» fehlt", "    if zuletzt is not None and n < PLAUSIBEL_ANTEIL * zuletzt:\n        return False, zuletzt\n", "", "messung_plausibel"),
    ("Plausibilität: Vorwert = ältester statt neuester Eintrag", "if neu is None or d > neu[0]:", "if neu is None or d < neu[0]:", "letztes_gesamt"),
    ("Plausibilität: Zukunftseinträge zählen als Vorwert", "or g <= 0 or d > d_heute:", "or g <= 0:", "letztes_gesamt"),
    ("Plausibilität: ein Eintrag von HEUTE zählt nicht als Vorwert", "or g <= 0 or d > d_heute:", "or g <= 0 or d >= d_heute:", "letztes_gesamt"),
    ("Plausibilität: ein Eintrag mit gesamt 0 gilt als Vorwert (schaltet die Prüfung ab)", "g is None or g <= 0 or", "g is None or", "letztes_gesamt"),
    ("Plausibilität: Vorwert aus der falschen Spalte (ohne statt gesamt)", "d, g = _tag(e[0]), _ganz(e[1])", "d, g = _tag(e[0]), _ganz(e[2])", "letztes_gesamt"),
]


def _bereiche(quelle):
    """Für die Mutationsprobe: (gesperrt, funktionen) — beides Zeichenbereiche [von, bis) im Quelltext.
    gesperrt: selbsttest(), mutation() und MUTATIONEN. Dort stehen die erwarteten Texte und die Muster selbst; ein Treffer dort wäre «ich habe den Test selbst kaputt gemacht», kein Mutant
    (so trafen die zwei Verdrahtungs-Mutanten bis zur Härtung 07.12.2026 den Test-Text statt main(): gezählt wurde nur VOR MUTATIONEN, ersetzt aber die erste Fundstelle der ganzen Datei).
    funktionen: alle Funktionen der obersten Ebene (Name → Bereich), damit jeder Mutant Zeile und Funktion nennt und ein Ziel-Feld prüfbar ist."""
    anfang, summe = [], 0
    for z in quelle.split("\n"):
        anfang.append(summe)
        summe += len(z) + 1
    anfang.append(summe)
    gesperrt, funktionen = [], {}
    for k in ast.parse(quelle).body:
        von, bis = anfang[k.lineno - 1], anfang[k.end_lineno]
        if isinstance(k, ast.FunctionDef):
            funktionen[k.name] = (von, bis)
            if k.name in ("selbsttest", "mutation"):
                gesperrt.append((von, bis))
        elif isinstance(k, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "MUTATIONEN" for t in k.targets):
            gesperrt.append((von, bis))
    return gesperrt, funktionen


def mutation():
    """Mutationsprobe des Selbsttests. Jedes Muster muss genau 1× im PROGRAMMCODE stehen (nicht in selbsttest(), mutation(), MUTATIONEN) und wird genau dort ersetzt; die Ausgabe nennt Zeile und
    Funktion. Nennt ein Mutant im vierten Feld eine Ziel-Funktion, muss das Muster vollständig in ihr liegen (sonst ist der Mutant ungültig, nicht «erkannt»).
    Die UNMUTIERTE Kopie an einem anderen Pfad muss den Selbsttest bestehen, sonst zählt kein «erkannt»."""
    if os.environ.get("UHREN_MUTATION_EBENE"):   # Zwischenfall 07.12.2026: eine Mutationsprobe startet NIE eine Mutationsprobe (die Kette wuchs ohne Ende, ~1400 Prozesse in 6 Minuten)
        print("MUTATIONSPROBE ABGELEHNT: verschachtelter Aufruf (UHREN_MUTATION_EBENE ist gesetzt) — nichts gestartet")
        return 2
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    if "\r" in quelle:
        print("MUTATIONSPROBE ROT: der Quelltext enthält CR-Zeilenenden — die Zeilen- und Bereichsrechnung wäre verschoben, kein Mutant wird gezählt")
        return 1
    gesperrt, funktionen = _bereiche(quelle)
    erkannt, ueber = 0, []

    def selbsttest_von(pfad, env):
        # eigene Prozessgruppe: bei Zeitüberschreitung stirbt die ganze Gruppe, nicht nur das direkte Kind (subprocess.run(timeout=…) liess Enkel als Waisen stehen)
        p = subprocess.Popen([sys.executable, "-I", pfad, "--selbsttest"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, start_new_session=True)
        try:
            return p.wait(timeout=180)
        except subprocess.TimeoutExpired:
            with contextlib.suppress(ProcessLookupError, PermissionError):
                os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            return 124   # ein Mutant, der den Selbsttest hängen lässt, ist ebenfalls entdeckt

    with tempfile.TemporaryDirectory() as td:
        env = dict(os.environ, UHREN_VERLAUF_DATEI=os.path.join(td, "verlauf_probe.tsv"), UHREN_MUTATION_EBENE="1")   # selbst ein Mutant erreicht die echte Verlaufsdatei nicht; die Kinder dürfen keine Mutationsprobe starten
        env.pop("VERLAUF_SCHREIBEN", None)
        os.makedirs(os.path.join(td, "kontrolle"))
        kontrolle = os.path.join(td, "kontrolle", "uhren_specs_vorn.py")   # die UNMUTIERTE Kopie an einem anderen Pfad: besteht sie nicht, zählt kein «erkannt»
        open(kontrolle, "w", encoding="utf-8").write(quelle)
        if selbsttest_von(kontrolle, env) != 0:
            print("KONTROLLE ROT: die unveränderte Kopie an einem anderen Pfad besteht den Selbsttest nicht — Probe wertlos, kein Mutant wird gezählt")
            return 1
        for eintrag in MUTATIONEN:
            name, alt, neu = eintrag[:3]
            ziel = eintrag[3] if len(eintrag) > 3 else None
            treffer = [m.start() for m in re.finditer(re.escape(alt), quelle) if not any(v < m.end() and m.start() < b for v, b in gesperrt)]
            if len(treffer) != 1:
                ueber.append(f"{name}: Muster steht {len(treffer)}× im Programmcode (muss genau 1× stehen; selbsttest(), mutation() und MUTATIONEN zählen nicht)")
                continue
            pos = treffer[0]
            zeile = quelle.count("\n", 0, pos) + 1
            wo = next((f for f, (v, b) in funktionen.items() if v <= pos < b), None)
            ort = f"Zeile {zeile}, {wo + '()' if wo else 'Modulebene'}"
            if ziel and (ziel not in funktionen or not (funktionen[ziel][0] <= pos and pos + len(alt) <= funktionen[ziel][1])):
                ueber.append(f"{name}: das Muster liegt nicht in {ziel}() ({ort}) — der Mutant träfe die falsche Stelle")
                continue
            mutiert = quelle[:pos] + neu + quelle[pos + len(alt):]   # genau dort ersetzt, wo gezählt wurde
            try:
                compile(mutiert, "<mutant>", "exec")
            except SyntaxError as e:
                ueber.append(f"{name}: Mutant ist kein gültiger Python-Code ({e.msg}) — das wäre kein echtes «erkannt»")
                continue
            kopie = os.path.join(td, "uhren_specs_vorn_mut.py")
            open(kopie, "w", encoding="utf-8").write(mutiert)
            if selbsttest_von(kopie, env) != 0:
                erkannt += 1
                print(f"  ✓ erkannt: {name}  [{ort}]")
            else:
                ueber.append(f"{name} (Selbsttest blieb grün) [{ort}]")
                print(f"  ✗ ÜBERLEBT: {name}  [{ort}]")
    print(f"\nMUTATIONSPROBE: {erkannt} von {len(MUTATIONEN)} erkannt · unveränderte Kopie an anderem Pfad grün")
    if ueber:
        print("ÜBERLEBT:\n  " + "\n  ".join(ueber))
    return 1 if ueber else 0


# ----------------------------------------------------------------------------- Lesen (Shopify + Dateien)
def lade_uhren():
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql   # Retry + Drossel + Eimer-Etikette (eimer_etikette.nachlauf nach jeder Antwort)
    q = 'query($q:String!,$c:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{handle createdAt descriptionHtml}}}'
    cur, out = None, []
    while True:
        d = gql(q, {"q": 'status:active product_type:"Uhren"', "c": cur})["products"]
        out += [{"handle": n["handle"], "created": n["createdAt"], "html": n["descriptionHtml"]} for n in d["nodes"]]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        cur = d["pageInfo"]["endCursor"]


def lade_bestellt(uhren):
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    seit = time.strftime("%Y-%m-%d", time.gmtime(time.time() - BEST_TAGE * 86400))
    q = ('query($c:String,$q:String!){orders(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} '
         'nodes{cancelledAt lineItems(first:20){nodes{product{handle}}}}}}')   # nur Produkt-Handles der Positionen: KEINE Kundendaten
    cur, nodes = None, []
    while True:
        d = gql(q, {"c": cur, "q": f"created_at:>={seit}"})["orders"]
        nodes += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return bestellt_aus_orders(nodes, uhren)
        cur = d["pageInfo"]["endCursor"]


def lade_signale(uhren_handles):
    sig = {"gsc": {}, "sitzungen": {}, "besucht": set(), "bestellt": {}}
    if os.path.exists(GSC):
        sig["gsc"] = gsc_aus_zeilen(json.load(open(GSC, encoding="utf-8")).get("zeilen"))
    if os.path.exists(LANDE):
        for r in json.load(open(LANDE, encoding="utf-8")).get("liste") or []:
            h = handle_aus_url(r.get("pfad"))
            if h:
                sig["sitzungen"][h] = sig["sitzungen"].get(h, 0) + int(r.get("sitzungen") or 0)
    if os.path.exists(BESUCHT):
        sig["besucht"] = {z.split("\t")[0].strip() for z in open(BESUCHT, encoding="utf-8") if z.strip()}
    sig["bestellt"] = lade_bestellt(uhren_handles)
    return sig


def main(a):
    if "--selbsttest" in a:
        return selbsttest()
    if "--mutation" in a:
        return mutation()
    uhren = lade_uhren()
    if "--fortschritt" in a:   # Zähler (Ziel Auftrag: «ohne Block» unter 60 % bis 20.12.2026) + Stand der Vorrang-Liste + Stichprobe + Tempo; braucht weder Signale noch Bestellungen
        zeilen, rc = lauf_fortschritt(uhren, VORN, LEDGER, verlauf_pfad(), time.strftime("%Y-%m-%d", time.gmtime()), schreiben_erlaubt())
        print("\n".join(zeilen))
        return rc
    sig = lade_signale({u["handle"] for u in uhren})
    quittiert = {z.split("\t")[0] for z in open(LEDGER, encoding="utf-8") if z.strip()} if os.path.exists(LEDGER) else set()
    prio ={z.split("\t")[0].strip() for z in open(PRIO, encoding="utf-8") if z.strip() and not z.startswith("#")} if os.path.exists(PRIO) else set()
    z = {"aktiv": len(uhren), "block": 0, "fremd": 0, "ohne": 0}
    for u in uhren:
        z[zustand(u["html"])] += 1
    paare = rangliste(uhren, sig, quittiert)
    n1 = sum(1 for _, v in paare if v.startswith("uhr-1"))
    ohne_ledger = sum(1 for u in uhren if zustand(u["html"]) == "ohne" and u["handle"] in quittiert)
    print(f"Uhren aktiv {z['aktiv']} · mit Block {z['block']} · fremde Liste {z['fremd']} · ohne Block {z['ohne']} ({100 * z['ohne'] / max(1, z['aktiv']):.0f} %) "
          f"· davon schon im Ledger quittiert {ohne_ledger}")
    print(f"Vorrang-Liste: {len(paare)} Handles · Stufe 1 (Signal) {n1} · Stufe 2 {len(paare) - n1} · davon NICHT in der Prio-Liste {sum(1 for h, _ in paare if h not in prio)} (kämen sonst nie dran)")
    print("Stufe 1 (erste 12): " + ", ".join(f"{h} [{v[6:]}]" for h, v in paare[:12]))
    if "--schreiben" in a:
        schreiben_atomar(VORN, datei_text(paare, time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())))
        print(f"geschrieben: {os.path.relpath(VORN, ROOT)} ({len(paare)} Handles)")
    else:
        print("Trockenlauf — nichts geschrieben (--schreiben schreibt dropship/_cj_specs_vorn.txt)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
