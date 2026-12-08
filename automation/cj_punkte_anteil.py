#!/usr/bin/env python3
"""cj_punkte_anteil.py — wer verbraucht die CJ-PUNKTE (nicht die Aufrufe)? (Vorschlag Spähtrupp cj-punkte, 02.12.2026)

ANLASS: Der Takt-Bericht (cj_takt_bericht.py) zählt AUFRUFE. cj_perpetual stand darin bei 5,9 % — es verbrannte aber 39,5 % der
Tagespunkte (563 Messsonden = product/list à 50 + 770 Sweep-Seiten à 50, null Produkte). Punkte ≠ Aufrufe (Journal 29.09.: Video-Index
2'025 Aufrufe = 81 % des Tages). Dieses Skript rechnet Aufrufe × Punkte je Aufruf und meldet eine Zeile für die Aufseher-Ausgabe.

Preise (GEMESSEN/Doku): product/list 50 · product/query, variant/query, stock, freightCalculate 10 · Bestell-/Zahl-/Track-/Dispute-Endpunkte 0.
category_fill 29 = Mischpreis (≈ 47 % Listen à 50, Rest query à 10), per Regression 00:22–00:46 am 02.12.
Die 1600300-Sweep-Seiten von cj_trending_import laufen OHNE Takt: gezählt werden die Zeilen «API-Fehler code=1600300» in /tmp/cj_perp.log (je 50 Punkte).

08.12.2026 MESSGERÄT RICHTIG GESTELLT (Verbesserung C6 «cj-punkte-messgeraet», nur Messen — kein Verbraucher geändert, kein CJ-Aufruf):
GEMESSEN VORHER: Tabelle 07:06 UTC 131'350 Punkte gegen den CJ-eigenen Zähler «Used today» 121'650 (07:08) = +8 %; am 03.12. (207'392) und 06.12. (244'945)
lag sie über jeder Tageskapazität (2×Total = 187'722). Drei Korrekturen:
 1. cj_versand_ch_sichtbar.py zählte 10 je Aufruf. Je Handle sind es 3 Takt-Aufrufe: 1 GRATIS-Sonde (product/productComments, 0 Punkte) + 1 Abfrage (10)
    + 1 Fracht (10) = 20 Punkte → 6,67 je Aufruf (SWEEP_GEWICHT, aus SONDE/ABFRAGE/FRACHT abgeleitet; das Takt-Protokoll kennt nur den Skriptnamen).
 2. TOPF und NACHFLUSS getrennt: CJ gibt einen Eimer von «Total» Punkten (93'861) und füllt «Total» je Tag nach (≈ 65 Punkte/min, Reset 00:00 UTC). Schnitt = die ERSTE
    Meldung «16900500 … Used today: N» des UTC-Tages in den lokalen Runner-Logs (Queue-Runner + Grind-Runner; Zeit = der Marker, der der Meldung folgt); gibt es heute
    keine, gibt es nur Topf. Nach dem Schnitt holt das Gesamtkonto nur noch den Nachfluss.
 3. Der Zähler «Used today» (letzte Meldung des Tages, nur aus den Logs gelesen) steht als Gegenprobe in der Zeile, samt «Tabelle bis dahin ±x %».
GRENZE (gemessen 08.12.): Aufrufe gegen den leeren Eimer kosten 0, stehen aber mit vollem Preis in der Tabelle; im Nachfluss zählt die Tabelle darum zu viel
(≈ ×1,6 gegen den Zähler-Zuwachs). Für den NACHFLUSS gilt der Zähler-Zuwachs; die Tabelle liefert nur die Anteile. Aufrufe des Hetzner-Servers (gleiches CJ-Konto)
stehen nur im Zähler, nie in dieser Tabelle.
  python3 automation/cj_punkte_anteil.py            # Zeile «CJ-PUNKTE: …»
  python3 automation/cj_punkte_anteil.py --bericht  # Topf und Nachfluss je Skript, Zähler, Kapazität
  python3 automation/cj_punkte_anteil.py --test     # Selbsttest (Attrappenlogs); Gegenprobe + Mutationsprobe: automation/test_cj_punkte_anteil.py
"""
import calendar, collections, glob, os, re, sys, time

SONDE = 0        # product/productComments: GRATIS (Lehre 28.08.; pointsInfo steht in jeder Antwort)  # MUT sonde
ABFRAGE = 10     # product/query · product/variant/query
FRACHT = 10      # logistic/freightCalculate
SWEEP_GEWICHT = (SONDE + ABFRAGE + FRACHT) / 3   # 6,67 je Takt-Aufruf: 1 Sonde + 1 Abfrage + 1 Fracht je Handle = 20 Punkte

PREISE = (("cj_category_fill", 29), ("cj_sku_import", 29), ("cj_perpetual", 50), ("cj_video_index", 50),
          ("cj_versand_ch_sichtbar", SWEEP_GEWICHT),  # MUT gewicht
          ("cj_order", 0), ("cj_fulfill", 0), ("cj_zahlung", 0), ("versand_stillstand", 0), ("paket_waechter", 0),
          ("cj_dispute", 0), ("bestell", 0), ("cj_takt", 0))
STANDARD = 10                      # alles andere ist ein product/query-artiger Aufruf
OHNE_ERGEBNIS = ("cj_perpetual", "cj_trending_import")   # Klasse «verbrennt Punkte, liefert 0 Produkte» (Stand 02.12.)
WARN_ANTEIL = 0.10
ZEIT_MAX_S = 2700    # ein Folgemarker, der mehr als 45 min später kommt, datiert die Meldung nicht (dann gilt der Marker davor)


def preis(name):
    for pre, p in PREISE:
        if name.startswith(pre):
            return p
    return STANDARD


def rechnen(zeilen, sweep_fehler=0, von=None, bis=None):
    """zeilen: Takt-Protokoll «epoche\\tskript» → (Counter Punkte je Skript, Counter Aufrufe). von/bis = Fenster [von, bis) in Epochen (Topf/Nachfluss)."""
    n, pk = collections.Counter(), collections.Counter()
    for z in zeilen:
        t = z.rstrip("\n").split("\t")
        if len(t) == 2:
            if von is not None or bis is not None:
                try:
                    ep = int(t[0])
                except ValueError:
                    continue
                if (von is not None and ep < von) or (bis is not None and ep >= bis):  # MUT fenster
                    continue
            n[t[1]] += 1
            pk[t[1]] += preis(t[1])
    if sweep_fehler:
        pk["cj_trending_import (ohne Takt)"] += 50 * sweep_fehler
    return pk, n


def sweeps_heute(pfad="/tmp/cj_perp.log", tag=None):
    tag = tag or time.strftime("%Y-%m-%d", time.gmtime())
    heute, z = False, 0
    try:
        for l in open(pfad, errors="replace"):
            m = re.match(r"^\[(\d{4}-\d\d-\d\d) ", l)
            if m:
                heute = m.group(1) == tag
            if heute and "API-Fehler code=1600300" in l:
                z += 1
    except OSError:
        pass
    return z


def _k(x):
    """Tausendertrenner wie im ganzen Aufseher: 131'350."""
    return f"{round(x):,}".replace(",", "'")


# ── Zähler «Used today» + Schnitt aus den LOKALEN Runner-Logs (08.12.2026; kein CJ-Aufruf) ─────────────────────────────────────────
RE_DATUM = re.compile(r"^=== (\d{4})-(\d\d)-(\d\d) (\d\d):(\d\d):(\d\d)")      # «=== 2026-12-08 03:46:06 Start durch engine_keepalive ===»
RE_UHR = re.compile(r"^(\d\d):(\d\d):(\d\d) ")                                 # «08:54:34 CJ-Tagesbudget erschöpft — Pause 30 Min»
RE_RAUTE = re.compile(r"^### .* (\d\d):(\d\d)\s*$")                            # «### GRP cjhaushaltmehr 03:46»  (nur Minuten)
RE_ZAEHLER = re.compile(r"16900500: Insufficient API points\. Used today: (\d+)")


def standard_logs():
    """Queue-Runner + Grind-Runner (cj_runner2..5; cj_runner.log ohne datierte Marker wird von log_lesungen übergangen)."""
    return ["/tmp/cj_queue_runner.log"] + sorted(glob.glob("/tmp/cj_runner*.log"))


def _zeit_nach(marke, ep):
    """Zeit einer Meldung = der Marker, der ihr FOLGT (der Runner schreibt ihn gleich danach). Nie über einen Tageswechsel und nie weiter als ZEIT_MAX_S:
    sonst käme eine Meldung von 23:59 als 00:20 des NÄCHSTEN Tages und würde dort den Schnitt vorverlegen. Sonst gilt der Marker davor (untere Grenze)."""
    if ep // 86400 != marke // 86400:  # MUT tageswechsel
        return marke
    if not 0 <= ep - marke <= ZEIT_MAX_S:  # MUT zeit_max
        return marke
    return ep


def log_lesungen(pfad):
    """→ [(Epoche, Used-today)] aller Zeilen «16900500: Insufficient API points. Used today: N» eines Runner-Logs. Das Log trägt Datum nur in «=== DATUM Uhrzeit»-Markern;
    Uhrzeit-Marker («hh:mm:ss …», «### … hh:mm») laufen mit, ein Rücksprung um mehr als 1 h ist Mitternacht. Meldungen vor dem ersten datierten Marker werden verworfen."""
    try:
        text = open(pfad, errors="replace").read()
        mt = os.stat(pfad).st_mtime
    except OSError:
        return []
    tag0 = uhr = marke = None
    offen, out = [], []
    for z in text.split("\n"):
        ep = None
        m = RE_DATUM.match(z)
        if m:
            tag0 = calendar.timegm((int(m[1]), int(m[2]), int(m[3]), 0, 0, 0))
            uhr = int(m[4]) * 3600 + int(m[5]) * 60 + int(m[6])
            ep = tag0 + uhr
        elif tag0 is not None:
            m = RE_UHR.match(z) or RE_RAUTE.match(z)
            if m:
                g = [int(x) for x in m.groups()]
                t = g[0] * 3600 + g[1] * 60 + (g[2] if len(g) > 2 else 30)   # «hh:mm» ohne Sekunden = Mitte der Minute
                if t < uhr - 3600:  # MUT mitternacht
                    tag0 += 86400
                uhr = t
                ep = tag0 + t
        if ep is not None:
            out += [(_zeit_nach(marke, ep), v) for v in offen]  # MUT folgemarker
            offen, marke = [], ep
            continue
        m = RE_ZAEHLER.search(z)
        if m and marke is not None:
            offen.append(int(m[1]))
    out += [(_zeit_nach(marke, mt), v) for v in offen]     # letzte Meldung ohne Folgemarker: das Log wird gerade geschrieben → Zeit der letzten Änderung
    return out


def zaehler_heute(tag, logs=None):
    """→ (Schnitt-Epoche, Zähler am Schnitt, Epoche der letzten Meldung, Zähler zuletzt) für den UTC-Tag `tag` — None, wenn heute keine Meldung 16900500 vorliegt."""
    t0 = calendar.timegm(time.strptime(tag, "%Y-%m-%d"))
    lis = []
    for p in (standard_logs() if logs is None else logs):
        lis += [(e, v) for e, v in log_lesungen(p) if t0 <= e < t0 + 86400]  # MUT tagesfilter
    if not lis:
        return None
    erste = min(lis)                                   # MUT schnitt_erste
    letzte = max(lis, key=lambda x: (x[1], x[0]))      # der Zähler steigt nur: grösster Wert = jüngste Meldung  # MUT zaehler_letzter
    return erste[0], erste[1], letzte[0], letzte[1]


def teilen(zl, hz, sweep_fehler=0):
    """→ (Topf-Punkte, Nachfluss-Punkte, Tabelle bis zur letzten Zähler-Meldung). Topf = alles VOR dem Schnitt (inkl. Sweep-Seiten ohne Zeit), Nachfluss = ab dem Schnitt."""
    gesamt = sum(rechnen(zl, sweep_fehler)[0].values())
    if hz is None:
        return gesamt, 0, None
    nach = sum(rechnen(zl, 0, von=hz[0])[0].values())
    bis = sum(rechnen(zl, 0, bis=hz[2] + 1)[0].values())
    return gesamt - nach, nach, bis  # MUT topf_rest


def zusatz(topf, nach, hz, bis):
    """Der Topf-/Nachfluss-Zusatz der Zeile (Topf + Nachfluss = Zeilensumme)."""
    if hz is None:  # MUT ohne_meldung
        return f" · Topf ≈ {_k(topf)} (noch keine Meldung 16900500 heute)"
    z = f" · Topf ≈ {_k(topf)} bis {time.strftime('%H:%M', time.gmtime(hz[0]))} (Zähler {_k(hz[1])})"
    z += f" · Nachfluss ≈ {_k(nach)} (Zähler +{_k(hz[3] - hz[1])})"
    if hz[3] and bis is not None:
        z += f" · Tabelle gegen Zähler {_k(hz[3])} um {time.strftime('%H:%M', time.gmtime(hz[2]))}: {100 * (bis - hz[3]) / hz[3]:+.0f} %"  # MUT abweichung
    return z


def zeile(pk, n, total=None, zus=""):
    summe = sum(pk.values()) or 1
    teile = []
    for name, p in pk.most_common(4):
        teile.append(f"{name.replace('.mjs', '').replace('.py', '')} {100 * p / summe:.0f} %")
    verschwendet = sum(p for k, p in pk.items() if k.startswith(OHNE_ERGEBNIS))
    warn = verschwendet / summe > WARN_ANTEIL
    kopf = "⚠️ " if warn else ""
    tb = f" von 2×Total {_k(2 * total)}" if total else ""   # MUT kapazitaet
    z = f"{kopf}CJ-PUNKTE: ≈ {_k(summe)}" + tb + " · " + " · ".join(teile) + zus
    if warn:
        z += f" · {100 * verschwendet / summe:.0f} % ohne Ergebnis ({', '.join(OHNE_ERGEBNIS)}) → dropship/_CJ_PERPETUAL_AUS"
    return z


def zeile_heute(zl, tag, total, sweeps=0, logs=None):
    """Die Aufseher-Zeile. Der neue Zusatz darf die alte Zeile nie verschlucken: bei einem Fehler im Log-Teil steht die alte Zeile + «unklar»."""
    pk, n = rechnen(zl, sweeps)
    try:
        hz = zaehler_heute(tag, logs)
        topf, nach, bis = teilen(zl, hz, sweeps)
        zus = zusatz(topf, nach, hz, bis)
    except Exception as ex:  # noqa: BLE001 — Messzeile ohne Aktion: lieber sagen «unklar» als schweigen  # MUT fangnetz
        zus = f" · Topf/Nachfluss unklar ({type(ex).__name__})"
    return zeile(pk, n, total, zus)


def bericht(zl, tag, total, sweeps=0, logs=None):
    """Mehrzeiliger Bericht: Topf und Nachfluss je Skript (Aufrufe, Punkte, Anteil), Zähler, Kapazität."""
    hz = zaehler_heute(tag, logs)
    ep = [int(z.split("\t")[0]) for z in zl if z.split("\t")[0].isdigit()]
    ende = max(ep) + 1 if ep else 0
    ph = [("Topf", None, hz[0] if hz else None), ("Nachfluss", hz[0], None)] if hz else [("Topf", None, None)]
    out = [f"CJ-PUNKTE-BERICHT {tag} (UTC) · Gewicht cj_versand_ch_sichtbar {SWEEP_GEWICHT:.2f}".replace(".", ",") + f" (Sonde {SONDE} + Abfrage {ABFRAGE} + Fracht {FRACHT} je Handle ÷ 3 Aufrufe)"]
    if total:
        out.append(f"Kapazität 2×Total {_k(2 * total)} = Topf {_k(total)} + Nachfluss {_k(total)}/Tag ({total / 1440:.1f}/min)".replace(".", ",")
                   + (f" · Zähler Used today {_k(hz[3])} um {time.strftime('%H:%M', time.gmtime(hz[2]))} = {100 * hz[3] / (2 * total):.0f} % der Kapazität" if hz else ""))
    for name, von, bis in ph:
        pk, n = rechnen(zl, sweeps if name == "Topf" else 0, von=von, bis=bis)
        s = sum(pk.values()) or 1
        t1 = bis if bis is not None else ende
        t0 = von if von is not None else calendar.timegm(time.strptime(tag, "%Y-%m-%d"))
        zk = ""
        if hz:
            zk = f", Zähler {_k(hz[1])} am Schnitt" if name == "Topf" else f", Zähler +{_k(hz[3] - hz[1])} (Tabelle ×{s / max(hz[3] - hz[1], 1):.1f})".replace(".", ",")
        out.append(f"{name} {time.strftime('%H:%M', time.gmtime(t0))}–{time.strftime('%H:%M', time.gmtime(t1))}: {sum(n.values())} Aufrufe, Tabelle ≈ {_k(s)}{zk}")
        for k, p in pk.most_common(6):
            out.append(f"   {k:34s} {n[k]:6d} Aufrufe {_k(p):>8s} Punkte {100 * p / s:4.0f} %")
    return "\n".join(out)


def total_lesen():
    try:
        t = [int(m) for m in re.findall(r"total=(\d+)", open("/tmp/besuchte_seiten_lieferbar.log", errors="replace").read())]
        return t[-1] if t else None
    except OSError:
        return None


def test():
    import tempfile
    n_ok = [0]

    def ok(bed, msg):
        assert bed, msg
        n_ok[0] += 1
    # ── die ursprünglichen Prüfungen (Zeilenformat, Warnschwelle, Mutant «Verschwendung 0»)
    z = ["1\tcj_kosten_backfill.mjs"] * 100 + ["2\tcj_perpetual.mjs"] * 10 + ["3\tcj_order_engine.py"] * 50 + ["4\tcj_category_fill.mjs"] * 10
    pk, n = rechnen(z, sweep_fehler=70)
    ok(pk["cj_kosten_backfill.mjs"] == 1000 and pk["cj_perpetual.mjs"] == 500 and pk["cj_order_engine.py"] == 0, pk)
    ok(pk["cj_trending_import (ohne Takt)"] == 3500 and pk["cj_category_fill.mjs"] == 290, pk)
    ok(zeile(pk, n).startswith("⚠️ CJ-PUNKTE"), zeile(pk, n))
    pk2, n2 = rechnen(z[:100] + z[110:], sweep_fehler=0)
    ok(not zeile(pk2, n2).startswith("⚠️"), zeile(pk2, n2))
    mutant = dict(pk); mutant["cj_perpetual.mjs"] = 0; mutant["cj_trending_import (ohne Takt)"] = 0
    ok(not zeile(collections.Counter(mutant), n).startswith("⚠️"), "Mutant (Verschwendung 0) darf nicht warnen")
    # ── GEWICHT + SONDE: 3 Takt-Aufrufe = 1 Handle = 20 Punkte; Guard/Revive (andere Skripte) bleiben bei 10
    ok(abs(preis("cj_versand_ch_sichtbar.py") - 20 / 3) < 1e-9, preis("cj_versand_ch_sichtbar.py"))
    ok(rechnen(["1\tcj_versand_ch_sichtbar.py"] * 3)[0]["cj_versand_ch_sichtbar.py"] == 20, "3 Aufrufe = 20 Punkte")
    ok(SONDE == 0 and SONDE + ABFRAGE + FRACHT == 20, "Gratis-Sonde")
    ok(preis("cj_versand_ch_guard.py") == 10 and preis("cj_versand_ch_revive.py") == 10 and preis("cj_ausgelistet_sichtbar.py") == 10, "andere Skripte unberührt")
    # ── ATTRAPPENLOG: Queue-Runner (nur «hh:mm»-Marker) + Grind-Runner (Uhrzeit-Marker), gestern + heute, mit und ohne Meldung 16900500
    tag, t0 = "2026-12-08", calendar.timegm((2026, 12, 8, 0, 0, 0))
    M = "16900500: Insufficient API points. Used today: "
    with tempfile.TemporaryDirectory() as d:
        gestern = os.path.join(d, "q_gestern.log")           # Meldung vom Vortag, kurz vor Mitternacht; der Folgemarker liegt am NÄCHSTEN Tag
        open(gestern, "w").write("=== 2026-12-07 23:50:00 Start durch engine_keepalive ===\n### GRP a 23:59\n  ⛔ CJ-Fehler " + M + "186090, Remaining: 0, R — x\n"
                                 "=== 2026-12-08 00:20:00 Start durch engine_keepalive ===\n### GRP b 00:20\n")
        queue = os.path.join(d, "cj_queue_runner.log")       # erste Meldung heute 03:46 (Minutenmarker), letzte 08:45
        open(queue, "w").write("=== 2026-12-08 03:46:06 Start durch engine_keepalive ===\n### GRP c 03:46\n  ⛔ CJ-Fehler " + M + "108540, Remaining: 0, R — x\n"
                               "ABBRUCH (1 Fehler, zuletzt " + M + "108540, Remaining: 0, R)\n### CJ-Runner fertig 03:46\n"
                               "=== 2026-12-08 08:45:00 Start durch engine_keepalive ===\n### GRP c 08:45\n  ⛔ CJ-Fehler " + M + "127960, Remaining: 0, R — x\n### CJ-Runner fertig 08:46\n")
        grind = os.path.join(d, "cj_runner3.log")            # eine Gruppe läuft 18 min, die Meldung kommt am Ende: gilt der FOLGE-Marker (03:34:53), nicht der Gruppenstart (03:16:25)
        open(grind, "w").write("=== 2026-12-08 01:47:41 Start durch engine_keepalive ===\n03:16:25 GRP=x Runde=29 Fenster=6\n  ⛔ CJ-Fehler " + M + "107770, Remaining: 0, R — x\n"
                               "03:34:53 CJ-Tagesbudget erschöpft — Pause 30 Min\n")
        ohne = os.path.join(d, "ohne.log")                   # keine (datierbare) Meldung heute; eine abgeschnittene vor dem ersten Marker zählt nicht
        open(ohne, "w").write("  ⛔ CJ-Fehler " + M + "999999, Remaining: 0, R — Abgeschnittener Anfang: vor dem ersten datierten Marker nicht datierbar\n"
                              "=== 2026-12-08 01:00:00 Start durch engine_keepalive ===\n### GRP z 01:00\n")
        h0 = zaehler_heute(tag, [gestern])                   # nur die Mitternachts-Meldung von gestern: heute KEINE Meldung
        ok(h0 is None, f"Meldung von gestern zählte heute: {h0}")
        h1 = zaehler_heute(tag, [queue])                     # nur der Queue-Runner (Minutenmarker → Mitte der Minute)
        ok(h1 == (t0 + 3 * 3600 + 46 * 60 + 30, 108540, t0 + 8 * 3600 + 46 * 60 + 30, 127960), h1)
        h2 = zaehler_heute(tag, [queue, grind, gestern, ohne])   # frühester Schnitt über alle Logs; Zähler = grösster Wert
        ok(h2 == (t0 + 3 * 3600 + 34 * 60 + 53, 107770, t0 + 8 * 3600 + 46 * 60 + 30, 127960), h2)
        nacht = os.path.join(d, "cj_runner9.log")            # Läufer über Mitternacht OHNE neuen datierten Marker: der Rücksprung der Uhrzeit ist der Tageswechsel
        open(nacht, "w").write("=== 2026-12-07 23:50:00 Start durch engine_keepalive ===\n23:58:00 GRP=a\n  ⛔ CJ-Fehler " + M + "186000, Remaining: 0, R — x\n23:58:10 Pause\n"
                               "00:05:00 GRP=b\n  ⛔ CJ-Fehler " + M + "9000, Remaining: 0, R — x\n00:05:07 Pause\n")
        ok(log_lesungen(nacht) == [(t0 - 120 + 10, 186000), (t0 + 5 * 60 + 7, 9000)] and zaehler_heute(tag, [nacht]) == (t0 + 307, 9000, t0 + 307, 9000), log_lesungen(nacht))
        lang = os.path.join(d, "cj_runner8.log")             # Folgemarker 50 min später (Pause nach einem langen Lauf): nicht datierbar → der Marker DAVOR gilt
        open(lang, "w").write("=== 2026-12-08 10:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "130000, Remaining: 0, R — x\n10:50:00 GRP=c\n")
        ok(log_lesungen(lang) == [(t0 + 10 * 3600, 130000)], log_lesungen(lang))
        ok(zaehler_heute(tag, [ohne]) is None and zaehler_heute(tag, [os.path.join(d, "gibtsnicht.log")]) is None, "ohne Meldung / ohne Datei: None")
        # ── TABELLE: 60 Sweep-Aufrufe vor dem Schnitt, 30 Sweep + 10 category_fill danach
        zl = [f"{t0 + 3 * 3600 + i}\tcj_versand_ch_sichtbar.py" for i in range(60)]
        zl += [f"{t0 + 4 * 3600 + i}\tcj_versand_ch_sichtbar.py" for i in range(30)] + [f"{t0 + 4 * 3600 + 100 + i}\tcj_category_fill.mjs" for i in range(10)]
        topf, nach, bis = teilen(zl, h2)
        ok(abs(topf - 60 * 20 / 3) < 1e-6 and abs(nach - (30 * 20 / 3 + 290)) < 1e-6, (topf, nach))
        ok(abs(topf + nach - sum(rechnen(zl)[0].values())) < 1e-6, "Topf + Nachfluss = Gesamtsumme")
        ok(teilen(zl, None) == (sum(rechnen(zl)[0].values()), 0, None), "ohne Meldung: nur Topf")
        zl_grenze = [f"{h2[0] - 1}\tcj_category_fill.mjs", f"{h2[0]}\tcj_category_fill.mjs"]    # die Sekunde des Schnitts gehört schon zum Nachfluss
        ok(teilen(zl_grenze, h2)[:2] == (29, 29), teilen(zl_grenze, h2))
        # ── ZEILE: Format stabil + Zusatz
        zm = zeile_heute(zl, tag, 93861, 0, [queue, grind])
        ok(zm.startswith("CJ-PUNKTE: ≈ ") and " von 2×Total 187'722 · " in zm, zm)
        ok(zm.endswith(" · Topf ≈ 400 bis 03:34 (Zähler 107'770) · Nachfluss ≈ 490 (Zähler +20'190) · Tabelle gegen Zähler 127'960 um 08:46: -99 %"), zm)
        zo = zeile_heute(zl, tag, 93861, 0, [ohne])
        ok(zo.endswith("(noch keine Meldung 16900500 heute)") and "Nachfluss" not in zo and "Zähler" not in zo, zo)
        ok("von 2×Total" not in zeile_heute(zl, tag, None, 0, [ohne]), "ohne Total keine Kapazität")
        ok("Topf/Nachfluss unklar (TypeError)" in zeile_heute(zl, tag, 93861, 0, 5), "Fehler im Log-Teil → alte Zeile + «unklar»")   # logs=5 → TypeError beim Durchlaufen
        b = bericht(zl, tag, 93861, 0, [queue, grind])
        ok("Topf 00:00–03:34" in b and "Nachfluss 03:34–" in b and "187'722" in b and "6,67" in b, b)
    # ── KEIN CJ-AUFRUF: der Quelltext vor dem Selbsttest kennt weder Netz noch Prozesse
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read().split("\ndef test(")[0]
    ok(not re.search(r"\b(urllib|requests|socket|subprocess|ssl|curl)\b|http\.client|import http", quelle), "Netz/Prozess im Messgerät")
    print(f"Selbsttest {n_ok[0]}/{n_ok[0]}")


if __name__ == "__main__":
    if "--test" in sys.argv:
        test(); sys.exit(0)
    tag = time.strftime("%Y-%m-%d", time.gmtime())
    try:
        zl = open(f"/tmp/cj_takt_{tag}.log", errors="replace").readlines()
    except OSError:
        print("CJ-PUNKTE: kein Takt-Protokoll heute"); sys.exit(0)
    if "--bericht" in sys.argv:
        print(bericht(zl, tag, total_lesen(), sweeps_heute(tag=tag))); sys.exit(0)
    print(zeile_heute(zl, tag, total_lesen(), sweeps_heute(tag=tag)))
