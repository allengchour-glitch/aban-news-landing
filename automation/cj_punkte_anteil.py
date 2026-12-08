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
 3. Der Zähler «Used today» (grösster Wert des Tages, nur aus den Logs gelesen) steht als Gegenprobe in der Zeile, samt «Tabelle bis dahin ±x %».
NACHBESSERUNG nach dem Prüfer (08.12.): (a) FENSTER — «Nachfluss ≈ A bis hh:mm (Zähler +B)» nimmt die Tabelle nur bis zur LETZTEN Zähler-Meldung, dasselbe Fenster wie B. Vorher stand A bis
«jetzt»: pausieren die Runner (Text-KI-Tageslimit), wächst die Tabelle weiter, der Zähler nicht (07.12. 13:30: ×1,82 statt ×1,39; 08.12. 10:04: ×1,81 statt ×1,67). Was die Tabelle danach noch
zählt, steht als «danach ≈ C ohne Zähler»; Topf + Nachfluss + danach = Zeilensumme. (b) Selbsttest + Mutationsprobe (test_cj_punkte_anteil.py): jede Schutzbedingung des Log-Lesers, der Fenster
und der Berichte einzeln mutiert; jeder Mutant muss durch eine PRÜFUNG rot werden, nicht durch einen Absturz. Annahme des Log-Lesers: die Container-Uhr geht nach UTC (die «hh:mm:ss»-Marker
der Runner kommen aus `date +%T`, die «===»- und «###»-Marker aus `date -u`).
GRENZE (gemessen 03.–08.12. aus Takt-Protokollen + Runner-Logs): Aufrufe gegen den leeren Eimer kosten 0, stehen aber mit vollem Preis in der Tabelle — ebenso die Sondenschleife des Sweeps
(gratis Sonde alle 15 s, solange der Eimer unter 90 Punkten liegt). Darum ist die Tabelle im NACHFLUSS eine OBERGRENZE: ×1,2–2,2 gegen den Zähler-Zuwachs bei gleichem Fenster
(03.12. ×1,16 · 05.12. ×1,24 · 07.12. ×1,29 · 08.12. ×1,6 · 06.12. ×2,16); im Topf liegt sie −8 % bis +9 % neben dem Zähler am Schnitt. Die Tagessumme kann deshalb die Kapazität 2×Total übersteigen (06.12. 230'938, 07.12. 202'586 gegen 187'722):
sie ist eine Obergrenze, nicht der Verbrauch. Auch das Gewicht 6,67 gilt nur bei vollem Eimer:
08.12. bis 11:00 kamen im Topf 707 Sweep-Aufrufe auf 257 Ledger-Zeilen (2,75 je Zeile = 7,3 Punkte je Aufruf), im Nachfluss 3'463 auf 805 (4,3 je Zeile = 4,65 Punkte; Ledger-Zeilen aus dem
Git-Verlauf von dropship/_cj_versand_ch_pruef.txt, ±5 min). Für den NACHFLUSS gilt daher der Zähler-Zuwachs; die Anteile der Tabelle sind dort verzerrt (Sweep: Tabelle 23'087 = 80 % des
Zuwachses, nach Handle-Zählung 16'080 = 55 %). Die Gegenprobe steht im --bericht («Sweep-Gegenprobe»): Handles ≈ Sweep-Aufrufe mit Abstand < 14 s ÷ 3, × 20 Punkte — im Nachfluss 804 gegen
805 Ledger-Zeilen, im Topf 210 gegen 257 (−18 %: bei vielen Verbrauchern dehnt der Takt manche Abstände über 14 s). Die Ledger-Zeilen tragen keine Zeit; einem Fenster lassen sie sich nur über den Git-Verlauf zuordnen (hier bewusst nicht: das Messgerät startet keine Prozesse).
Aufrufe des Hetzner-Servers (gleiches CJ-Konto) stehen nur im Zähler, nie in dieser Tabelle.
  python3 automation/cj_punkte_anteil.py            # Zeile «CJ-PUNKTE: …»
  python3 automation/cj_punkte_anteil.py --bericht  # Topf, Nachfluss und danach je Skript, Zähler, Kapazität, Sweep-Gegenprobe
  python3 automation/cj_punkte_anteil.py --test     # Selbsttest (Attrappenlogs); Gegenprobe + Mutationsprobe: automation/test_cj_punkte_anteil.py
"""
import calendar, collections, glob, os, re, sys, time

SONDE = 0        # product/productComments: GRATIS (Lehre 28.08.; pointsInfo steht in jeder Antwort)  # MUT sonde
ABFRAGE = 10     # product/query · product/variant/query
FRACHT = 10      # logistic/freightCalculate
SWEEP_GEWICHT = (SONDE + ABFRAGE + FRACHT) / 3   # 6,67 je Takt-Aufruf: 1 Sonde + 1 Abfrage + 1 Fracht je Handle = 20 Punkte
HANDLE_PUNKTE = SONDE + ABFRAGE + FRACHT          # 20 Punkte je geprüftem Handle (Gegenprobe im --bericht)

PREISE = (("cj_category_fill", 29), ("cj_sku_import", 29), ("cj_perpetual", 50), ("cj_video_index", 50),
          ("cj_versand_ch_sichtbar", SWEEP_GEWICHT),  # MUT gewicht
          ("cj_order", 0), ("cj_fulfill", 0), ("cj_zahlung", 0), ("versand_stillstand", 0), ("paket_waechter", 0),
          ("cj_dispute", 0), ("bestell", 0), ("cj_takt", 0))
STANDARD = 10                      # alles andere ist ein product/query-artiger Aufruf
OHNE_ERGEBNIS = ("cj_perpetual", "cj_trending_import")   # Klasse «verbrennt Punkte, liefert 0 Produkte» (Stand 02.12.)
WARN_ANTEIL = 0.10
ZEIT_MAX_S = 2700    # ein Folgemarker, der mehr als 45 min später kommt, datiert die Meldung nicht (dann gilt der Marker davor)
SONDE_LUECKE_S = 14  # ab diesem Abstand zum vorigen Sweep-Aufruf ist ein Aufruf die gratis Sonde der Wartschleife (sleep 15 s in warte_auf_punkte)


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
                    continue  # MUT epoche
                if (von is not None and ep < von) or (bis is not None and ep >= bis):  # MUT fenster
                    continue
            n[t[1]] += 1
            pk[t[1]] += preis(t[1])
    if sweep_fehler:
        pk["cj_trending_import (ohne Takt)"] += 50 * sweep_fehler
    return pk, n


def sweep_handles(zeilen, von=None, bis=None):
    """Gegenprobe zum Sweep-Gewicht (nur im --bericht): → (kurze Aufrufe, Aufrufe der Sondenschleife) von cj_versand_ch_sichtbar im Fenster [von, bis).
    Je Handle kommen 3 Aufrufe dicht hintereinander (Sonde, Abfrage, Fracht = 20 Punkte); wartet der Sweep auf den Eimer, kommt die gratis Sonde im 15-s-Takt
    (Abstand ≥ SONDE_LUECKE_S zum vorigen Sweep-AUFRUF, auch ausserhalb des Fensters; auch der erste Aufruf eines Laufs ist eine Sonde). Handles ≈ kurze Aufrufe ÷ 3 —
    eine Näherung: die Ledger-Zeilen (eine je Handle) tragen keine Zeit."""
    kurz = lang = 0
    vor = None
    for z in zeilen:
        t = z.rstrip("\n").split("\t")
        if len(t) != 2:
            continue
        try:
            ep = int(t[0])
        except ValueError:
            continue  # MUT sweep_epoche
        if not t[1].startswith("cj_versand_ch_sichtbar"):  # MUT sweep_name
            continue  # MUT sweep_skip
        abstand = None if vor is None else ep - vor  # MUT sweep_abstand
        vor = ep
        if (von is not None and ep < von) or (bis is not None and ep >= bis):  # MUT sweep_fenster
            continue
        if abstand is None or abstand >= SONDE_LUECKE_S:  # MUT sonde_luecke
            lang += 1
        else:
            kurz += 1
    return kurz, lang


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


def hm(ep):
    """Epoche → «hh:mm» (UTC)."""
    return time.strftime("%H:%M", time.gmtime(ep))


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
    Uhrzeit-Marker («hh:mm:ss …», «### … hh:mm») laufen mit, ein Rücksprung um mehr als 1 h ist Mitternacht (kleinere Rücksprünge — der Minutenmarker «hh:mm» zählt als hh:mm:30,
    der Marker davor kann «:53» tragen — sind keine). Meldungen vor dem ersten datierten Marker werden verworfen."""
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
        elif tag0 is not None:  # MUT erster_marker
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
    out += [(_zeit_nach(marke, mt), v) for v in offen]     # MUT eof — letzte Meldung ohne Folgemarker: das Log wird gerade geschrieben → Zeit der letzten Änderung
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


def fenster_ende(hz):
    """Ende (ausschliesslich) des Nachfluss-Fensters = die Sekunde nach der LETZTEN Zähler-Meldung: dort endet der Zähler-Zuwachs, die Tabelle muss mit enden."""
    return hz[2] + 1  # MUT fenster_ende


def teilen(zl, hz, sweep_fehler=0):
    """→ (Topf, Nachfluss, danach, Tabelle bis zur letzten Zähler-Meldung). Topf = alles VOR dem Schnitt (inkl. der Sweep-Seiten ohne Zeit — als Rest, damit die Summe stimmt),
    Nachfluss = Schnitt bis zur letzten Zähler-Meldung (dasselbe Fenster wie der Zähler-Zuwachs), danach = was die Tabelle nach der letzten Meldung noch zählt (noch ohne Zähler).
    Topf + Nachfluss + danach = Zeilensumme."""
    gesamt = sum(rechnen(zl, sweep_fehler)[0].values())
    if hz is None:
        return gesamt, 0, 0, None
    ende = fenster_ende(hz)
    nach = sum(rechnen(zl, 0, von=hz[0], bis=ende)[0].values())
    danach = sum(rechnen(zl, 0, von=ende)[0].values())
    bis = sum(rechnen(zl, 0, bis=ende)[0].values())
    return gesamt - nach - danach, nach, danach, bis  # MUT topf_rest


def zusatz(topf, nach, danach, hz, bis):
    """Der Topf-/Nachfluss-Zusatz der Zeile (Topf + Nachfluss + danach = Zeilensumme; Nachfluss und Zähler-Zuwachs enden zur selben Zeit)."""
    if hz is None:  # MUT ohne_meldung
        return f" · Topf ≈ {_k(topf)} (noch keine Meldung 16900500 heute)"
    z = f" · Topf ≈ {_k(topf)} bis {hm(hz[0])} (Zähler {_k(hz[1])})"
    z += f" · Nachfluss ≈ {_k(nach)} bis {hm(hz[2])} (Zähler +{_k(hz[3] - hz[1])})"  # MUT nachfluss_bis
    if danach:  # MUT danach
        z += f" · danach ≈ {_k(danach)} ohne Zähler"
    if hz[3] and bis is not None:
        z += f" · Tabelle gegen Zähler {_k(hz[3])} um {hm(hz[2])}: {100 * (bis - hz[3]) / hz[3]:+.0f} %"  # MUT abweichung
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
        topf, nach, danach, bis = teilen(zl, hz, sweeps)
        zus = zusatz(topf, nach, danach, hz, bis)
    except Exception as ex:  # noqa: BLE001 — Messzeile ohne Aktion: lieber sagen «unklar» als schweigen  # MUT fangnetz
        zus = f" · Topf/Nachfluss unklar ({type(ex).__name__})"
    return zeile(pk, n, total, zus)


def bericht(zl, tag, total, sweeps=0, logs=None):
    """Mehrzeiliger Bericht: Topf, Nachfluss (bis zur letzten Zähler-Meldung) und danach je Skript (Aufrufe, Punkte, Anteil), Zähler, Kapazität, Sweep-Gegenprobe."""
    hz = zaehler_heute(tag, logs)
    ep = [int(z.split("\t")[0]) for z in zl if z.split("\t")[0].isdigit()]
    letzte_zeile = max(ep) if ep else 0                # Beschriftung: letzte Zeile des Takt-Protokolls
    t_tag = calendar.timegm(time.strptime(tag, "%Y-%m-%d"))
    # (Name, von, bis, Ende der Beschriftung)
    ph = ([("Topf", None, hz[0], hz[0]), ("Nachfluss", hz[0], fenster_ende(hz), hz[2]), ("danach", fenster_ende(hz), None, letzte_zeile)]  # MUT bericht_fenster
          if hz else [("Topf", None, None, letzte_zeile)])
    out = [f"CJ-PUNKTE-BERICHT {tag} (UTC) · Gewicht cj_versand_ch_sichtbar {SWEEP_GEWICHT:.2f}".replace(".", ",") + f" (Sonde {SONDE} + Abfrage {ABFRAGE} + Fracht {FRACHT} je Handle ÷ 3 Aufrufe)"]
    if total:
        out.append(f"Kapazität 2×Total {_k(2 * total)} = Topf {_k(total)} + Nachfluss {_k(total)}/Tag ({total / 1440:.1f}/min)".replace(".", ",")
                   + (f" · Zähler Used today {_k(hz[3])} um {hm(hz[2])} = {100 * hz[3] / (2 * total):.0f} % der Kapazität" if hz else ""))
    for name, von, bis, ende in ph:
        pk, n = rechnen(zl, sweeps if name == "Topf" else 0, von=von, bis=bis)
        if name == "danach" and not n:
            continue
        s = sum(pk.values())
        zuwachs = hz[3] - hz[1] if hz else 0
        zk = ""
        if hz:
            if name == "Topf":
                zk = f", Zähler {_k(hz[1])} am Schnitt"
            elif name == "Nachfluss":
                zk = f", Zähler +{_k(zuwachs)}" + (f" (Tabelle ×{s / zuwachs:.1f})".replace(".", ",") if zuwachs > 0 else "")  # MUT bericht_faktor
            else:
                zk = ", noch ohne Zähler"
        out.append(f"{name} {hm(von if von is not None else t_tag)}–{hm(ende)}: {sum(n.values())} Aufrufe, Tabelle ≈ {_k(s)}{zk}")
        for k, p in pk.most_common(6):
            out.append(f"   {k:34s} {n[k]:6d} Aufrufe {_k(p):>8s} Punkte {100 * p / (s or 1):4.0f} %")
        kurz, lang = sweep_handles(zl, von, bis)
        if kurz + lang:
            punkte = kurz / 3 * HANDLE_PUNKTE  # MUT handle_drittel
            tab = sum(p for k, p in pk.items() if k.startswith("cj_versand_ch_sichtbar"))
            anteil = f" = {100 * punkte / zuwachs:.0f} % des Zähler-Zuwachses" if name == "Nachfluss" and zuwachs > 0 else ""
            out.append(f"   Sweep-Gegenprobe: {kurz} kurze Aufrufe ÷ 3 ≈ {kurz / 3:.0f} Handles × {HANDLE_PUNKTE} = {_k(punkte)} Punkte{anteil}"
                       f" (Tabelle {_k(tab)}; Sondenschleife ≥ {SONDE_LUECKE_S} s: {lang} Aufrufe, kostet 0)")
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

    def sicher(fn, *a):
        """Ein Absturz wird zum Ergebnis: eine fehlende Schutzbedingung soll als FALSCHES ERGEBNIS rot werden (Prüfung schlägt an), nicht als Traceback."""
        try:
            return fn(*a)
        except Exception as ex:  # noqa: BLE001
            return ("ABSTURZ", type(ex).__name__)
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
    ok(SONDE == 0 and SONDE + ABFRAGE + FRACHT == 20 and HANDLE_PUNKTE == 20, "Gratis-Sonde")
    ok(preis("cj_versand_ch_guard.py") == 10 and preis("cj_versand_ch_revive.py") == 10 and preis("cj_ausgelistet_sichtbar.py") == 10, "andere Skripte unberührt")
    # ── ATTRAPPENLOG: Queue-Runner (nur «hh:mm»-Marker) + Grind-Runner (Uhrzeit-Marker), gestern + heute, mit und ohne Meldung 16900500
    tag, t0 = "2026-12-08", calendar.timegm((2026, 12, 8, 0, 0, 0))
    M = "16900500: Insufficient API points. Used today: "
    with tempfile.TemporaryDirectory() as d:
        def datei(name, text, mt=None):
            """Schreibt ein Attrappenlog; mt = feste Änderungszeit (Epoche) für das Log-Ende ohne Folgemarker."""
            p = os.path.join(d, name)
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
            if mt is not None:
                os.utime(p, (mt, mt))
            return p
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
        h0 = sicher(zaehler_heute, tag, [gestern])                   # nur die Mitternachts-Meldung von gestern: heute KEINE Meldung
        ok(h0 is None, f"Meldung von gestern zählte heute: {h0}")
        h1 = sicher(zaehler_heute, tag, [queue])                     # nur der Queue-Runner (Minutenmarker → Mitte der Minute)
        ok(h1 == (t0 + 3 * 3600 + 46 * 60 + 30, 108540, t0 + 8 * 3600 + 46 * 60 + 30, 127960), h1)
        h2 = sicher(zaehler_heute, tag, [queue, grind, gestern, ohne])   # frühester Schnitt über alle Logs; Zähler = grösster Wert
        ok(h2 == (t0 + 3 * 3600 + 34 * 60 + 53, 107770, t0 + 8 * 3600 + 46 * 60 + 30, 127960), h2)
        nacht = os.path.join(d, "cj_runner9.log")            # Läufer über Mitternacht OHNE neuen datierten Marker: der Rücksprung der Uhrzeit ist der Tageswechsel
        open(nacht, "w").write("=== 2026-12-07 23:50:00 Start durch engine_keepalive ===\n23:58:00 GRP=a\n  ⛔ CJ-Fehler " + M + "186000, Remaining: 0, R — x\n23:58:10 Pause\n"
                               "00:05:00 GRP=b\n  ⛔ CJ-Fehler " + M + "9000, Remaining: 0, R — x\n00:05:07 Pause\n")
        ok(sicher(log_lesungen, nacht) == [(t0 - 120 + 10, 186000), (t0 + 5 * 60 + 7, 9000)] and sicher(zaehler_heute, tag, [nacht]) == (t0 + 307, 9000, t0 + 307, 9000), sicher(log_lesungen, nacht))
        lang = os.path.join(d, "cj_runner8.log")             # Folgemarker 50 min später (Pause nach einem langen Lauf): nicht datierbar → der Marker DAVOR gilt
        open(lang, "w").write("=== 2026-12-08 10:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "130000, Remaining: 0, R — x\n10:50:00 GRP=c\n")
        ok(sicher(log_lesungen, lang) == [(t0 + 10 * 3600, 130000)], sicher(log_lesungen, lang))
        ok(sicher(zaehler_heute, tag, [ohne]) is None and sicher(zaehler_heute, tag, [os.path.join(d, "gibtsnicht.log")]) is None, ("ohne Meldung / ohne Datei: None", sicher(zaehler_heute, tag, [ohne])))
        # ── Nachbesserung 08.12.: jede Schutzbedingung des Log-Lesers einzeln
        # (1) Zeilen VOR dem ersten datierten Marker (so beginnt das echte cj_runner.log: «### GRP … 11:16», 0 «===»-Marker): nichts datieren, nicht abstürzen
        vorher = datei("cj_runner.log", "### GRP x 11:16\n11:16:30 GRP=y\n  ⛔ CJ-Fehler " + M + "5555, Remaining: 0, R — x\n11:17:00 Pause\n"
                       "=== 2026-12-08 12:00:00 Start durch engine_keepalive ===\n12:00:10 GRP=z\n")
        ok(sicher(log_lesungen, vorher) == [], ("Zeilen vor dem ersten datierten Marker", sicher(log_lesungen, vorher)))
        ok(sicher(zaehler_heute, tag, [vorher]) is None, "vor dem ersten Marker: heute keine Meldung")
        # (2) Rücksprung unter 1 h ist KEIN Mitternachtswechsel: der Minutenmarker «22:19» zählt als 22:19:30, der Marker davor trägt 22:19:53 (−23 s)
        toleranz = datei("cj_runner6.log", "=== 2026-12-08 22:19:53 Start durch engine_keepalive ===\n### GRP x 22:19\n  ⛔ CJ-Fehler " + M + "150000, Remaining: 0, R — x\n### CJ-Runner fertig 22:20\n")
        ok(sicher(log_lesungen, toleranz) == [(t0 + 22 * 3600 + 20 * 60 + 30, 150000)], ("Rücksprung −23 s", sicher(log_lesungen, toleranz)))
        ok(sicher(zaehler_heute, tag, [toleranz]) == (t0 + 22 * 3600 + 20 * 60 + 30, 150000, t0 + 22 * 3600 + 20 * 60 + 30, 150000), "Meldung des Tages bleibt heute")
        # (3) Log-Ende OHNE Folgemarker (der Runner schreibt noch): Zeit = Änderungszeit des Logs — aber nur nahe am letzten Marker (sonst der Marker davor)
        ende_nah = datei("cj_runner7.log", "=== 2026-12-08 11:00:00 Start durch engine_keepalive ===\n11:00:30 GRP=a\n  ⛔ CJ-Fehler " + M + "140000, Remaining: 0, R — x\n", t0 + 11 * 3600 + 6 * 60)
        ok(sicher(log_lesungen, ende_nah) == [(t0 + 11 * 3600 + 6 * 60, 140000)], ("Log-Ende, Änderungszeit +5:30 min", sicher(log_lesungen, ende_nah)))
        ende_fern = datei("cj_runner7b.log", "=== 2026-12-08 11:00:00 Start durch engine_keepalive ===\n11:00:30 GRP=a\n  ⛔ CJ-Fehler " + M + "140000, Remaining: 0, R — x\n", t0 + 14 * 3600)
        ok(sicher(log_lesungen, ende_fern) == [(t0 + 11 * 3600 + 30, 140000)], ("Log-Ende, Änderungszeit +3 h → Marker davor", sicher(log_lesungen, ende_fern)))
        # (4) Tagesfilter nach beiden Seiten: gestern 23:58, heute 05:01, morgen 00:31 — jeder Tag sieht nur seine eigene Meldung
        drei = datei("cj_runner4.log", "=== 2026-12-07 23:50:00 Start durch engine_keepalive ===\n23:58:00 GRP=a\n  ⛔ CJ-Fehler " + M + "186000, Remaining: 0, R — x\n23:58:10 Pause\n"
                     "=== 2026-12-08 05:00:00 Start durch engine_keepalive ===\n05:01:00 GRP=b\n  ⛔ CJ-Fehler " + M + "104000, Remaining: 0, R — x\n05:01:10 Pause\n"
                     "=== 2026-12-09 00:30:00 Start durch engine_keepalive ===\n00:31:00 GRP=c\n  ⛔ CJ-Fehler " + M + "3000, Remaining: 0, R — x\n00:31:10 Pause\n")
        morgen = datei("cj_runner5.log", "=== 2026-12-09 00:30:00 Start durch engine_keepalive ===\n00:31:00 GRP=c\n  ⛔ CJ-Fehler " + M + "3000, Remaining: 0, R — x\n00:31:10 Pause\n")
        ok(sicher(zaehler_heute, tag, [drei]) == (t0 + 5 * 3600 + 70, 104000, t0 + 5 * 3600 + 70, 104000), ("drei Tage, heute", sicher(zaehler_heute, tag, [drei])))
        ok(sicher(zaehler_heute, "2026-12-09", [drei]) == (t0 + 86400 + 31 * 60 + 10, 3000, t0 + 86400 + 31 * 60 + 10, 3000), ("drei Tage, morgen", sicher(zaehler_heute, "2026-12-09", [drei])))
        ok(sicher(zaehler_heute, tag, [morgen]) is None, ("Meldung von MORGEN zählte heute", sicher(zaehler_heute, tag, [morgen])))
        # (5) der Zähler ist der GRÖSSTE Wert (er steigt nur) — nicht die Meldung mit der spätesten Zeit (Marker-Zeiten sind ungenau)
        spaet_a = datei("cj_runner2.log", "=== 2026-12-08 10:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "130000, Remaining: 0, R — x\n10:00:20 Pause\n")
        spaet_b = datei("cj_runner3b.log", "=== 2026-12-08 10:05:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "129000, Remaining: 0, R — x\n10:05:20 Pause\n")
        ok(sicher(zaehler_heute, tag, [spaet_a, spaet_b]) == (t0 + 10 * 3600 + 20, 130000, t0 + 10 * 3600 + 20, 130000), ("grösster Wert, nicht späteste Zeit", sicher(zaehler_heute, tag, [spaet_a, spaet_b])))
        # ── TABELLE: 60 Sweep-Aufrufe vor dem Schnitt, 30 Sweep + 10 category_fill danach (bis zur letzten Meldung), 60 category_fill 2 h nach der letzten Meldung
        zl = [f"{t0 + 3 * 3600 + i}\tcj_versand_ch_sichtbar.py" for i in range(60)]
        zl += [f"{t0 + 4 * 3600 + i}\tcj_versand_ch_sichtbar.py" for i in range(30)] + [f"{t0 + 4 * 3600 + 100 + i}\tcj_category_fill.mjs" for i in range(10)]
        danach_zeilen = [f"{t0 + 10 * 3600 + 46 * 60 + i}\tcj_category_fill.mjs" for i in range(60)]
        zl2 = zl + danach_zeilen
        gesamt2 = sum(rechnen(zl2)[0].values())
        ok(abs(gesamt2 - (400 + 490 + 1740)) < 1e-6, gesamt2)
        topf, nach, danach, bis = teilen(zl, h2)
        ok(abs(topf - 60 * 20 / 3) < 1e-6 and abs(nach - (30 * 20 / 3 + 290)) < 1e-6 and danach == 0, (topf, nach, danach))
        ok(abs(topf + nach + danach - sum(rechnen(zl)[0].values())) < 1e-6, "Topf + Nachfluss + danach = Gesamtsumme")
        t4 = teilen(zl2, h2)                                # die Tabelle läuft 2 h über die letzte Zähler-Meldung hinaus: das gehört NICHT in den Nachfluss
        ok(abs(t4[0] - 400) < 1e-6 and abs(t4[1] - 490) < 1e-6 and abs(t4[2] - 1740) < 1e-6 and abs(t4[3] - 890) < 1e-6, t4)
        ok(abs(sum(t4[:3]) - gesamt2) < 1e-6, "Topf + Nachfluss + danach = Zeilensumme (mit danach)")
        t5 = teilen(zl2, h2, 70)                            # 70 Sweep-Seiten ohne Zeit (je 50) gehören in den Topf — und nur dorthin
        ok(abs(t5[0] - (400 + 3500)) < 1e-6 and abs(t5[1] - 490) < 1e-6 and abs(t5[2] - 1740) < 1e-6 and abs(t5[3] - 890) < 1e-6, t5)
        ok(abs(sum(t5[:3]) - (gesamt2 + 3500)) < 1e-6, "Topf + Nachfluss + danach = Zeilensumme (mit Sweep-Seiten ohne Takt)")
        ok(teilen(zl, None) == (sum(rechnen(zl)[0].values()), 0, 0, None), "ohne Meldung: nur Topf")
        zl_grenze = [f"{h2[0] - 1}\tcj_category_fill.mjs", f"{h2[0]}\tcj_category_fill.mjs", f"{h2[2]}\tcj_category_fill.mjs", f"{h2[2] + 1}\tcj_category_fill.mjs"]
        ok(teilen(zl_grenze, h2)[:3] == (29, 58, 29), teilen(zl_grenze, h2))   # die Sekunde des Schnitts gehört zum Nachfluss, die der letzten Meldung auch, die danach nicht
        schlecht = [f"{t0 + 5 * 3600}\tcj_category_fill.mjs", "xyz\tcj_category_fill.mjs", f"{t0 + 5 * 3600 + 1}\tcj_category_fill.mjs"]
        cf = lambda *a: rechnen(*a)[0]["cj_category_fill.mjs"]
        ok(sicher(cf, schlecht, 0, t0) == 58 and sicher(cf, schlecht) == 87, ("Zeile ohne lesbare Epoche", sicher(cf, schlecht, 0, t0), sicher(cf, schlecht)))
        # ── SWEEP-GEGENPROBE: Abstand < 14 s = Handle-Aufruf, ≥ 14 s = gratis Sonde der Wartschleife; Abstand zählt nur unter Sweep-Aufrufen und auch über die Fenstergrenze
        S = "cj_versand_ch_sichtbar.py"
        sw = [(0, S), (3, S), (5, S), (8, S), (20, "cj_category_fill.mjs"), (30, S), (47, S), (50, S), (52, S), (66, S), (79, S), (92, S)]
        szl = [f"{t0 + 7200 + o}\t{p}" for o, p in sw]
        # Abstände unter Sweep-Aufrufen: –, 3, 2, 3, [category_fill zählt nicht] 22, 17, 3, 2, 14, 13, 13 → lang: 0, 30, 47, 66 (14 s zählt noch als Sonde) · kurz: 3, 5, 8, 50, 52, 79, 92
        ok(sicher(sweep_handles, szl) == (7, 4), ("Sweep-Gegenprobe", sicher(sweep_handles, szl)))
        ok(sicher(sweep_handles, szl, t0 + 7200 + 5) == (6, 3), ("Fenster ab 5 s: der Abstand des ersten Aufrufs gilt zum Aufruf VOR dem Fenster", sicher(sweep_handles, szl, t0 + 7200 + 5)))
        ok(sicher(sweep_handles, szl, None, t0 + 7200 + 50) == (3, 3), ("Fenster bis 50 s (ausschliesslich)", sicher(sweep_handles, szl, None, t0 + 7200 + 50)))
        ok(sicher(sweep_handles, ["x\t" + S, f"{t0}\tcj_category_fill.mjs"]) == (0, 0), "andere Skripte und kaputte Epochen zählen nicht")
        # ── ZEILE: Format stabil + Zusatz
        zm = zeile_heute(zl, tag, 93861, 0, [queue, grind])
        ok(zm.startswith("CJ-PUNKTE: ≈ ") and " von 2×Total 187'722 · " in zm, zm)
        ok(zm.endswith(" · Topf ≈ 400 bis 03:34 (Zähler 107'770) · Nachfluss ≈ 490 bis 08:46 (Zähler +20'190) · Tabelle gegen Zähler 127'960 um 08:46: -99 %"), zm)
        zm2 = zeile_heute(zl2, tag, 93861, 0, [queue, grind])      # mit 2 h Tabelle nach der letzten Meldung: eigener Rest «danach», der Nachfluss bleibt im Fenster des Zählers
        ok(zm2 == "CJ-PUNKTE: ≈ 2'630 von 2×Total 187'722 · cj_category_fill 77 % · cj_versand_ch_sichtbar 23 % · Topf ≈ 400 bis 03:34 (Zähler 107'770)"
                  " · Nachfluss ≈ 490 bis 08:46 (Zähler +20'190) · danach ≈ 1'740 ohne Zähler · Tabelle gegen Zähler 127'960 um 08:46: -99 %", zm2)
        zo = zeile_heute(zl, tag, 93861, 0, [ohne])
        ok(zo.endswith("(noch keine Meldung 16900500 heute)") and "Nachfluss" not in zo and "Zähler" not in zo, zo)
        ok("von 2×Total" not in zeile_heute(zl, tag, None, 0, [ohne]), "ohne Total keine Kapazität")
        ok("Topf/Nachfluss unklar (TypeError)" in sicher(zeile_heute, zl, tag, 93861, 0, 5), "Fehler im Log-Teil → alte Zeile + «unklar»")   # logs=5 → TypeError beim Durchlaufen
        einzel = datei("cj_runner_e.log", "=== 2026-12-08 04:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "105000, Remaining: 0, R — x\n04:00:10 Pause\n")
        ze = [f"{t0 + 3 * 3600 + i}\tcj_versand_ch_sichtbar.py" for i in range(60)] + [f"{t0 + 5 * 3600 + i}\tcj_category_fill.mjs" for i in range(20)]
        def zus_text(zeilen, logs):
            hz = zaehler_heute(tag, logs)
            topf, nach, danach, bis = teilen(zeilen, hz)
            return zusatz(topf, nach, danach, hz, bis)
        ze_text = sicher(zus_text, ze, [einzel])
        ok(ze_text == " · Topf ≈ 400 bis 04:00 (Zähler 105'000) · Nachfluss ≈ 0 bis 04:00 (Zähler +0) · danach ≈ 580 ohne Zähler · Tabelle gegen Zähler 105'000 um 04:00: -100 %",
           ("eine einzige Meldung: Nachfluss 0, der Rest steht unter danach", ze_text))
        # ── BERICHT (genauer Text): Topf 00:00–03:00, Nachfluss 03:00–05:00 (Zähler +1'490), danach 05:00–07:00; 12 Sweep-Aufrufe je Fenster (9 kurze, 3 Sonden)
        rq = datei("cj_runner_r.log", "=== 2026-12-08 03:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "100000, Remaining: 0, R — x\n03:00:20 Pause\n"
                   "=== 2026-12-08 05:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "101490, Remaining: 0, R — x\n05:00:20 Pause\n")
        sweep12 = lambda basis: [f"{basis + o}\tcj_versand_ch_sichtbar.py" for o in (0, 3, 5, 8, 24, 27, 29, 45, 48, 50, 53, 56)]
        zr = sweep12(t0 + 3600) + [f"{t0 + 7200 + i}\tcj_category_fill.mjs" for i in range(10)]                        # Topf: 80 + 290
        zr += sweep12(t0 + 3 * 3600 + 1800) + [f"{t0 + 4 * 3600 + i}\tcj_category_fill.mjs" for i in range(100)]      # Nachfluss: 80 + 2'900
        zr += [f"{t0 + 7 * 3600 + i}\tcj_category_fill.mjs" for i in range(30)]                                        # danach: 870
        br = sicher(bericht, zr, tag, 93861, 0, [rq])
        bz = br.split("\n") if isinstance(br, str) else [str(br)]
        ok(bz[0] == "CJ-PUNKTE-BERICHT 2026-12-08 (UTC) · Gewicht cj_versand_ch_sichtbar 6,67 (Sonde 0 + Abfrage 10 + Fracht 10 je Handle ÷ 3 Aufrufe)", bz[0])
        ok(bz[1] == "Kapazität 2×Total 187'722 = Topf 93'861 + Nachfluss 93'861/Tag (65,2/min) · Zähler Used today 101'490 um 05:00 = 54 % der Kapazität", bz[1])
        kopf = [x for x in bz if x[:1] != " "]
        ok(kopf[2:] == ["Topf 00:00–03:00: 22 Aufrufe, Tabelle ≈ 370, Zähler 100'000 am Schnitt",
                        "Nachfluss 03:00–05:00: 112 Aufrufe, Tabelle ≈ 2'980, Zähler +1'490 (Tabelle ×2,0)",
                        "danach 05:00–07:00: 30 Aufrufe, Tabelle ≈ 870, noch ohne Zähler"], kopf)
        gp = [x.strip() for x in bz if "Sweep-Gegenprobe" in x]
        ok(gp == ["Sweep-Gegenprobe: 9 kurze Aufrufe ÷ 3 ≈ 3 Handles × 20 = 60 Punkte (Tabelle 80; Sondenschleife ≥ 14 s: 3 Aufrufe, kostet 0)",
                  "Sweep-Gegenprobe: 9 kurze Aufrufe ÷ 3 ≈ 3 Handles × 20 = 60 Punkte = 4 % des Zähler-Zuwachses (Tabelle 80; Sondenschleife ≥ 14 s: 3 Aufrufe, kostet 0)"], gp)
        ok(any(x.split()[0] == "cj_category_fill.mjs" and x.split()[1:4] == ["100", "Aufrufe", "2'900"] for x in bz), "Skriptzeile Nachfluss")
        brs = sicher(bericht, zr, tag, 93861, 70, [rq])             # 70 Sweep-Seiten ohne Takt: nur im Topf (3'500), nirgends sonst
        ok(isinstance(brs, str) and "Topf 00:00–03:00: 22 Aufrufe, Tabelle ≈ 3'870," in brs and "Nachfluss 03:00–05:00: 112 Aufrufe, Tabelle ≈ 2'980," in brs
           and "danach 05:00–07:00: 30 Aufrufe, Tabelle ≈ 870," in brs and brs.count("cj_trending_import (ohne Takt)") == 1, brs)
        bo = sicher(bericht, zl, tag, 93861, 0, [queue, grind])     # die Tabelle endet vor der letzten Meldung: kein Block «danach»
        ok(isinstance(bo, str) and "\ndanach" not in bo and "Nachfluss 03:34–08:46:" in bo and "Zähler +20'190 (Tabelle ×0,0)" in bo, bo)
        be = sicher(bericht, ze, tag, 93861, 0, [einzel])            # eine einzige Meldung: kein Zuwachs → kein Faktor, kein Absturz
        ok(isinstance(be, str) and "Nachfluss 04:00–04:00: 0 Aufrufe, Tabelle ≈ 0, Zähler +0\n" in be + "\n" and "Tabelle ×" not in be, be)
        bk = sicher(bericht, zl, tag, 93861, 0, [ohne])              # keine Meldung heute: nur Topf
        kk = [x for x in bk.split("\n") if x[:1] != " "] if isinstance(bk, str) else [str(bk)]
        ok(len(kk) == 3 and kk[2] == "Topf 00:00–04:01: 100 Aufrufe, Tabelle ≈ 890", kk)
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
