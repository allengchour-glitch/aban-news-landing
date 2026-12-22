#!/usr/bin/env python3
"""cj_punkte_anteil.py — wer verbraucht die CJ-PUNKTE (nicht die Aufrufe)? (Vorschlag Spähtrupp cj-punkte, 02.12.2026)

ANLASS: Der Takt-Bericht (cj_takt_bericht.py) zählt AUFRUFE. cj_perpetual stand darin bei 5,9 % — es verbrannte aber 39,5 % der
Tagespunkte (563 Messsonden = product/list à 50 + 770 Sweep-Seiten à 50, null Produkte). Punkte ≠ Aufrufe (Journal 29.09.: Video-Index
2'025 Aufrufe = 81 % des Tages). Dieses Skript rechnet Aufrufe × Punkte je Aufruf und meldet eine Zeile für die Aufseher-Ausgabe.

Preise (GEMESSEN/Doku): product/list 50 · product/query, variant/query, stock, freightCalculate 10 · Bestell-/Zahl-/Track-/Dispute-Endpunkte 0.
category_fill 29 = Mischpreis (≈ 47 % Listen à 50, Rest query à 10), per Regression 00:22–00:46 am 02.12.
Die 1600300-Sweep-Seiten von cj_trending_import laufen OHNE Takt: gezählt werden die Zeilen «API-Fehler code=1600300» in cj_perp.log (je 50 Punkte).

08.12.2026 MESSGERÄT RICHTIG GESTELLT (Verbesserung C6 «cj-punkte-messgeraet», nur Messen — kein Verbraucher geändert, kein CJ-Aufruf):
GEMESSEN VORHER: Tabelle 07:06 UTC 131'350 Punkte gegen den CJ-eigenen Zähler «Used today» 121'650 (07:08) = +8 %; am 03.12. (207'392) und 06.12. (244'945)
lag sie über jeder Tageskapazität (2×Total = 187'722). Drei Korrekturen:
 1. cj_versand_ch_sichtbar.py zählte 10 je Aufruf. Je Handle sind es 3 Takt-Aufrufe: 1 GRATIS-Sonde (product/productComments, 0 Punkte) + 1 Abfrage (10)
    + 1 Fracht (10) = 20 Punkte → 6,67 je KURZEM Aufruf (SWEEP_GEWICHT, aus SONDE/ABFRAGE/FRACHT abgeleitet; das Takt-Protokoll kennt nur den Skriptnamen).
 2. TOPF und NACHFLUSS getrennt: CJ gibt einen Eimer von «Total» Punkten (93'861) und füllt «Total» je Tag nach (≈ 65 Punkte/min, Reset 00:00 UTC). Schnitt = die ERSTE
    Meldung «16900500 … Used today: N» des UTC-Tages in den lokalen Runner-Logs (Queue-Runner + Grind-Runner; Zeit = der Marker, der der Meldung folgt); gibt es heute
    keine, gibt es nur Topf. Nach dem Schnitt holt das Gesamtkonto nur noch den Nachfluss.
 3. Der Zähler «Used today» (grösster Wert des Tages, nur aus den Logs gelesen) steht als Gegenprobe in der Zeile, samt «Tabelle bis dahin ±x %».
NACHBESSERUNG nach dem Prüfer (08.12., Runde 1): (a) FENSTER — «Nachfluss ≈ A bis hh:mm (Zähler +B)» nimmt die Tabelle nur bis zur LETZTEN Zähler-Meldung, dasselbe Fenster wie B. Vorher stand A bis
«jetzt»: pausieren die Runner (Text-KI-Tageslimit), wächst die Tabelle weiter, der Zähler nicht (07.12. 13:30: ×1,82 statt ×1,39; 08.12. 10:04: ×1,81 statt ×1,67). Was die Tabelle danach noch
zählt, steht als «danach ≈ C ohne Zähler»; Topf + Nachfluss + danach = Zeilensumme. (b) Selbsttest + Mutationsprobe (test_cj_punkte_anteil.py): jede Schutzbedingung des Log-Lesers, der Fenster
und der Berichte einzeln mutiert; jeder Mutant muss durch eine PRÜFUNG rot werden, nicht durch einen Absturz. Annahme des Log-Lesers: die Container-Uhr geht nach UTC (die «hh:mm:ss»-Marker
der Runner kommen aus `date +%T`, die «===»- und «###»-Marker aus `date -u`).
NACHBESSERUNG (08.12., Runde 2, Bauer C6 «Live-Weg, Wartschleifen-Sonden, Zeilenformat»):
 (c) LIVE-WEG. Alle gelesenen Logs (Takt-Protokoll, Runner-Logs, cj_perp.log, besuchte_seiten_lieferbar.log) liegen unter tmp() = $CJ_PUNKTE_TMP (Standard /tmp, der Aufseher setzt es nie). Der Selbsttest
    ruft die ECHTE Kommandozeile als PROZESS in einem Wegwerf-Verzeichnis auf (mit und ohne Meldung 16900500, ohne cj_perp.log, ohne Takt-Protokoll, dazu --bericht) und prüft die Zeile Zeichen für Zeichen:
    der Weg des Aufsehers (standard_logs, Dateiwahl, Total, Sweep-Seiten, --bericht) war vorher von keiner Prüfung berührt (fünf Mutanten blieben grün). Rekursionsschutz: ein Selbsttest mit gesetztem
    $CJ_PUNKTE_TMP bricht sofort ab — ein Fehler in main() (--test ohne Argument gestartet) liess sonst in jedem Kind-Prozess wieder einen Selbsttest laufen (im Zusatz-Audit entstanden so ~220 Prozesse).
 (d) WARTSCHLEIFEN-SONDEN. Eine Klassifikation, SweepUhr, für rechnen() UND sweep_handles(): ein Sweep-Aufruf mit Abstand ≥ SONDE_LUECKE_S (14 s) zum vorigen Sweep-Aufruf (auch ausserhalb des Fensters; der erste
    Aufruf ohne Vorgänger zählt auch) ist die gratis Sonde der Wartschleife (warte_auf_punkte: sleep 15 s) und kostet 0; die übrigen («kurz») tragen 20/3, drei kurze = ein Handle = 20 Punkte.
    Vorher stand die Wartschleife mit 6,67 je Aufruf in der Tabelle — im Nachfluss, wo der Eimer meist leer ist, kamen 1'364 von 4'665 Sweep-Aufrufen (08.12. 13:23) aus der Schleife.
    Je Handle bleibt die Summe 20: der erste Aufruf nach dem vorigen Handle ist die Sonde (kurz), die Wartsonden danach (lang) kosten nichts, dann Abfrage + Fracht (kurz). Fehlerstand: der erste Aufruf eines Laufs
    ist lang, sein Handle steht dann mit 13,3 statt 20 in der Tabelle (06.–08.12.: 8–14 Lauf-Anfänge je Tag = höchstens 93 Punkte, < 0,1 % der Tagessumme).
    Beleg gegen das Ledger (Git-Verlauf von dropship/_cj_versand_ch_pruef.txt, 08.12. bis 11:00, ±5 min; eine Zeile je Handle): Nachfluss 805 Zeilen gegen 804 Handles (kurze Aufrufe ÷ 3), Topf 257 gegen 210 (−18 %:
    bei vielen Verbrauchern dehnt der Takt manche Abstände über 14 s). Vor (d) stand jeder Sweep-Aufruf mit 6,67 in der Tabelle, obwohl im Nachfluss 4,3 Aufrufe auf eine Ledger-Zeile kamen (= 4,65 Punkte je Aufruf).
 (e) ZEILENFORMAT + ALTREGELN festgenagelt (Selbsttest + Mutanten): vier Anteile in fester Reihenfolge (most_common(4)), jeder Preis der Tabelle einzeln (alle Null-Preise: cj_order, cj_fulfill, cj_zahlung, versand_stillstand,
    paket_waechter, cj_dispute, bestell, cj_takt), Warnschwelle bei 9 % / 11 %, sweeps_heute (heute/gestern/morgen). «Tabelle gegen Zähler» zählt die Sweep-Seiten ohne Zeit mit (sie stehen im Topf).
    Kleines: ok() wirft selbst (assert wäre unter python -O wirkungslos), --bericht fängt ein kaputtes Datum im Log (Zähler unklar), leeres Takt-Protokoll → «≈ 0», Meldungen in Logs ohne datierte Marker
    (cj_runner.log, 0 «===»-Marker) stehen im --bericht als «undatierbar» (nicht in der Zeile: der Wert ist ein Dauerposten aus alten Tagen).
GRENZE (gemessen 02.–08.12. aus Takt-Protokollen + Runner-Logs mit diesem Gerät, nur lokale Logs; Zeilensumme gegen den grössten Zähler des Tages, Nachfluss = Tabelle ÷ Zähler-Zuwachs im selben Fenster).
 Spalten: Tag · Zeilensumme (Anteil an 2×Total) · Tabelle gegen Zähler bis zur letzten Meldung (vorher → nachher) · Nachfluss-Faktor (vorher → nachher) · Topf gegen den Zähler am Schnitt:
 02.12.  Zeilensumme 188'607 (100 % der Kapazität 187'722) · Tabelle gegen Zähler bis zur letzten Meldung −20 % → +0,5 % (die 770 Sweep-Seiten ohne Zeit zählen jetzt auch im Vergleich) · Nachfluss ×1,11 · Topf −6 %
 03.12.  207'269 (110 %) · +11 % → +11 % · ×1,16 · Topf +9 %
 04.12.  121'392 (65 %) · −32 % → −32 % · ×0,96 · Topf −37 %   (Fremdverbrauch ausserhalb dieses Containers, vermutlich der Hetzner-Server — nicht belegt)
 05.12.  175'028 (93 %) · −7 % → −7 % · ×1,24 · Topf −8 %
 06.12.  222'678 (119 %) · +23 % → +19 % · ×2,16 → ×1,96 · Topf +1 %   (hier tragen andere Verbraucher gegen den leeren Eimer, nicht die Wartschleife)
 07.12.  186'119 (99 %) · +7 % → −1 % · ×1,29 → ×1,11 · Topf −9 %
 08.12.  152'959 (Stand 13:43 UTC, 81 %) · +10 % → +4 % um 13:23 · ×1,57 → ×1,34 · Topf −7 %
 «Tabelle gegen Zähler ±10 %» hält damit an 4 von 7 Tagen (02., 05., 07., 08.12.); 03.12. (+11 %), 06.12. (+19 %) und 04.12. (−32 %) nicht — die Tabelle bleibt eine Näherung, kein Ersatz für den Zähler.
Aufrufe gegen den leeren Eimer kosten 0, stehen aber mit vollem Preis in der Tabelle (ausser der Sweep-Wartschleife, s. (d)): die Tabelle ist im NACHFLUSS eine OBERGRENZE für Aufrufe DIESES Containers. Aufrufe des
Hetzner-Servers (gleiches CJ-Konto) stehen nur im Zähler, nie in dieser Tabelle — bei Fremdverbrauch kann die Tabelle auch UNTER dem Zähler liegen (04.12.). Die Tagessumme kann die Kapazität 2×Total übersteigen
(03.12. 110 %, 06.12. 119 % — auch nach (d)): sie ist eine Obergrenze, nicht der Verbrauch. Im NACHFLUSS gilt für die Verteilung Import gegen Wächter der Zähler-Zuwachs, die Anteile der Tabelle sind dort verzerrt.
Die Gegenprobe zum Sweep steht im --bericht («Sweep»): Handles ≈ kurze Sweep-Aufrufe ÷ 3 — gegen die Ledger-Zeilen von dropship/_cj_versand_ch_pruef.txt (eine je Handle, ohne Zeit; einem Fenster nur über den
Git-Verlauf zuzuordnen, hier bewusst nicht: das Messgerät startet keine Prozesse).
  python3 automation/cj_punkte_anteil.py            # Zeile «CJ-PUNKTE: …» (so ruft sie engine_keepalive.sh stündlich auf)
  python3 automation/cj_punkte_anteil.py --bericht  # Topf, Nachfluss und danach je Skript, Zähler, Kapazität, Sweep, undatierbare Meldungen
  python3 automation/cj_punkte_anteil.py --test     # Selbsttest (Attrappenlogs, Live-Weg als Prozess); Gegenprobe + Mutationsprobe: automation/test_cj_punkte_anteil.py
  python3 automation/cj_punkte_anteil.py --test-live  # nur der Live-Weg: die echte Kommandozeile als Prozess gegen Attrappenlogs ($CJ_PUNKTE_TMP = Wegwerf-Verzeichnis)
"""
import calendar, collections, glob, os, re, sys, time

TMP_ENV = "CJ_PUNKTE_TMP"            # überschreibt das Basisverzeichnis der Logs (nur der Selbsttest setzt es)
SONDE_ENV = "CJ_PUNKTE_SONDE"        # markiert die Schutz-Sonde des Selbsttests (nur der Selbsttest setzt es)
SWEEP = "cj_versand_ch_sichtbar"     # Skriptname (Präfix) des Sweeps im Takt-Protokoll

SONDE = 0        # product/productComments: GRATIS (Lehre 28.08.; pointsInfo steht in jeder Antwort)  # MUT sonde
ABFRAGE = 10     # product/query · product/variant/query
FRACHT = 10      # logistic/freightCalculate
SWEEP_GEWICHT = (SONDE + ABFRAGE + FRACHT) / 3   # 6,67 je KURZEM Takt-Aufruf: 1 Sonde + 1 Abfrage + 1 Fracht je Handle = 20 Punkte
HANDLE_PUNKTE = SONDE + ABFRAGE + FRACHT          # 20 Punkte je geprüftem Handle (Gegenprobe im --bericht)

PREISE = (("cj_category_fill", 29), ("cj_sku_import", 29), ("cj_perpetual", 50), ("cj_video_index", 50),
          (SWEEP, SWEEP_GEWICHT),  # MUT gewicht
          ("cj_order", 0), ("cj_fulfill", 0), ("cj_zahlung", 0), ("cj_autozahlung", 0), ("versand_stillstand", 0), ("paket_waechter", 0),
          ("cj_dispute", 0), ("bestell", 0), ("cj_takt", 0))
STANDARD = 10                      # alles andere ist ein product/query-artiger Aufruf
OHNE_ERGEBNIS = ("cj_perpetual", "cj_trending_import")   # Klasse «verbrennt Punkte, liefert 0 Produkte» (Stand 02.12.)
WARN_ANTEIL = 0.10
ZEIT_MAX_S = 2700    # ein Folgemarker, der mehr als 45 min später kommt, datiert die Meldung nicht (dann gilt der Marker davor)
SONDE_LUECKE_S = 14  # ab diesem Abstand zum vorigen Sweep-Aufruf ist ein Aufruf die gratis Sonde der Wartschleife (sleep 15 s in warte_auf_punkte)


def tmp():
    """Basisverzeichnis aller gelesenen Logs (Takt-Protokoll, Runner-Logs, cj_perp.log, besuchte_seiten_lieferbar.log): Standard /tmp. $CJ_PUNKTE_TMP überschreibt es — das tut nur der Selbsttest,
    um die echte Kommandozeile gegen Attrappenlogs in einem Wegwerf-Verzeichnis laufen zu lassen; der Aufseher setzt es nie."""
    return os.environ.get(TMP_ENV) or "/tmp"  # MUT tmp_env


def takt_pfad(tag):
    """Takt-Protokoll des UTC-Tages `tag` («epoche\\tskript», geschrieben von cj_takt.py / cj_takt.mjs)."""
    return os.path.join(tmp(), f"cj_takt_{tag}.log")  # MUT takt_pfad


def preis(name):
    for pre, p in PREISE:
        if name.startswith(pre):
            return p
    return STANDARD


class SweepUhr:
    """DIE Klassifikation der Sweep-Aufrufe — rechnen() UND sweep_handles() fragen NUR sie (Prüfer 08.12. «Wartschleifen-Sonden»).
    Je Handle ruft cj_versand_ch_sichtbar dreimal dicht hintereinander (Sonde, Abfrage, Fracht = 20 Punkte); wartet es auf den Eimer, kommt die gratis Sonde im 15-s-Takt. Ein Aufruf mit Abstand
    ≥ SONDE_LUECKE_S zum vorigen Sweep-AUFRUF (auch ausserhalb eines Fensters; Aufrufe anderer Skripte zählen nicht) ist so eine Wartschleifen-Sonde («lang», kostet 0); auch der erste Aufruf ohne
    Vorgänger. Alle übrigen («kurz») tragen SWEEP_GEWICHT: drei kurze = ein Handle = 20 Punkte. Der Aufrufer muss lang() für JEDEN Sweep-Aufruf in Reihenfolge fragen, bevor er ein Fenster anlegt."""

    def __init__(self):
        self.vor = None

    def lang(self, ep):
        abstand = None if self.vor is None else ep - self.vor  # MUT sweep_abstand
        self.vor = ep  # MUT sweep_vor
        return abstand is None or abstand >= SONDE_LUECKE_S  # MUT sonde_luecke


def rechnen(zeilen, sweep_fehler=0, von=None, bis=None):
    """zeilen: Takt-Protokoll «epoche\\tskript» → (Counter Punkte je Skript, Counter Aufrufe). von/bis = Fenster [von, bis) in Epochen (Topf/Nachfluss).
    Wartschleifen-Sonden des Sweeps (SweepUhr) zählen als Aufruf, kosten aber 0; die Klassifikation sieht auch die Aufrufe ausserhalb des Fensters, damit Topf + Nachfluss + danach = Gesamtsumme bleibt.
    Eine Sweep-Zeile ohne lesbare Epoche lässt sich nicht einordnen (ohne Fenster: voller Preis, mit Fenster: übersprungen)."""
    n, pk = collections.Counter(), collections.Counter()
    uhr = SweepUhr()
    for z in zeilen:
        t = z.rstrip("\n").split("\t")
        if len(t) != 2:
            continue
        try:
            ep = int(t[0])
        except ValueError:
            ep = None
        sonde = ep is not None and t[1].startswith(SWEEP) and uhr.lang(ep)  # MUT rechnen_uhr
        if von is not None or bis is not None:
            if ep is None:
                continue  # MUT epoche
            if (von is not None and ep < von) or (bis is not None and ep >= bis):  # MUT fenster
                continue
        n[t[1]] += 1
        pk[t[1]] += 0 if sonde else preis(t[1])  # MUT rechnen_sonde
    if sweep_fehler:
        pk["cj_trending_import (ohne Takt)"] += 50 * sweep_fehler
    return pk, n


def sweep_handles(zeilen, von=None, bis=None):
    """Gegenprobe zum Sweep-Gewicht (nur im --bericht): → (kurze Aufrufe, Wartschleifen-Sonden) von cj_versand_ch_sichtbar im Fenster [von, bis), nach DERSELBEN Klassifikation wie rechnen() (SweepUhr).
    Handles ≈ kurze Aufrufe ÷ 3 — eine Näherung: die Ledger-Zeilen (eine je Handle) tragen keine Zeit."""
    kurz = lang = 0
    uhr = SweepUhr()
    for z in zeilen:
        t = z.rstrip("\n").split("\t")
        if len(t) != 2:
            continue
        try:
            ep = int(t[0])
        except ValueError:
            continue  # MUT sweep_epoche
        if not t[1].startswith(SWEEP):  # MUT sweep_name
            continue  # MUT sweep_skip
        sonde = uhr.lang(ep)  # MUT sweep_uhr
        if (von is not None and ep < von) or (bis is not None and ep >= bis):  # MUT sweep_fenster
            continue
        if sonde:  # MUT sweep_zaehlen
            lang += 1
        else:
            kurz += 1
    return kurz, lang


def sweeps_heute(pfad=None, tag=None):
    """Zahl der Zeilen «API-Fehler code=1600300» im Tagesabschnitt `tag` (Standard heute, UTC) von cj_perp.log. Der Tag steht nur in den Zeilen «[JJJJ-MM-TT hh:mm:ss] …»; die Fehlerzeilen
    selbst tragen keine Zeit und gehören zum letzten Zeitstempel davor (vor dem ersten Zeitstempel: keinem Tag)."""
    tag = tag or time.strftime("%Y-%m-%d", time.gmtime())
    pfad = pfad or os.path.join(tmp(), "cj_perp.log")  # MUT perp_pfad
    heute, z = False, 0
    try:
        for l in open(pfad, errors="replace"):
            m = re.match(r"^\[(\d{4}-\d\d-\d\d) ", l)
            if m:
                heute = m.group(1) == tag  # MUT sweeps_tag
            if heute and "API-Fehler code=1600300" in l:  # MUT sweeps_zeile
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
    """Queue-Runner + Grind-Runner (cj_runner2..5; cj_runner.log ohne datierte Marker wird von log_lesungen übergangen und im --bericht als undatierbar gemeldet), alle unter tmp()."""
    t = tmp()
    return [os.path.join(t, "cj_queue_runner.log")] + sorted(glob.glob(os.path.join(glob.escape(t), "cj_runner*.log")))  # MUT standard_logs


def _zeit_nach(marke, ep):
    """Zeit einer Meldung = der Marker, der ihr FOLGT (der Runner schreibt ihn gleich danach). Nie über einen Tageswechsel und nie weiter als ZEIT_MAX_S:
    sonst käme eine Meldung von 23:59 als 00:20 des NÄCHSTEN Tages und würde dort den Schnitt vorverlegen. Sonst gilt der Marker davor (untere Grenze)."""
    if ep // 86400 != marke // 86400:  # MUT tageswechsel
        return marke
    if not 0 <= ep - marke <= ZEIT_MAX_S:  # MUT zeit_max
        return marke
    return ep


def log_lesen(pfad):
    """→ ([(Epoche, Used-today)], Zahl der Meldungen OHNE Datierung) aller Zeilen «16900500: Insufficient API points. Used today: N» eines Runner-Logs. Das Log trägt Datum nur in «=== DATUM Uhrzeit»-Markern;
    Uhrzeit-Marker («hh:mm:ss …», «### … hh:mm») laufen mit, ein Rücksprung um mehr als 1 h ist Mitternacht (kleinere Rücksprünge — der Minutenmarker «hh:mm» zählt als hh:mm:30,
    der Marker davor kann «:53» tragen — sind keine). Meldungen vor dem ersten datierten Marker (oder in einem Log ganz ohne) werden verworfen und nur gezählt."""
    try:
        text = open(pfad, errors="replace").read()
        mt = os.stat(pfad).st_mtime
    except OSError:
        return [], 0
    tag0 = uhr = marke = None
    offen, out, undatiert = [], [], 0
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
        elif m:
            undatiert += 1  # MUT undatiert
    out += [(_zeit_nach(marke, mt), v) for v in offen]     # MUT eof — letzte Meldung ohne Folgemarker: das Log wird gerade geschrieben → Zeit der letzten Änderung
    return out, undatiert


def log_lesungen(pfad):
    """Die datierten Meldungen eines Runner-Logs, s. log_lesen()."""
    return log_lesen(pfad)[0]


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


def undatiert_hinweis(logs=None):
    """→ '' oder eine Zeile für den --bericht: Meldungen 16900500, die kein datierter Marker einordnet (z. B. cj_runner.log, 0 «===»-Marker). Sie zählen weder für den Schnitt noch für den Zähler —
    der Schnitt wäre falsch, wenn so ein Log die erste Meldung des Tages trüge. Die Zahl umfasst ALLE Tage des Logs (nicht datierbar), darum steht sie nicht in der Stundenzeile."""
    try:
        pro = [(os.path.basename(p), log_lesen(p)[1]) for p in (standard_logs() if logs is None else logs)]
    except Exception:  # noqa: BLE001 — Hinweis ohne Aktion: lieber keiner als ein Absturz des Berichts
        return ""
    pro = [(name, n) for name, n in pro if n]
    if not pro:
        return ""
    return f"Hinweis: {sum(n for _, n in pro)} Meldung(en) 16900500 undatierbar ({', '.join(f'{name} {n}' for name, n in pro)}) — Log ohne datierten Marker, zählt weder für den Schnitt noch für den Zähler"  # MUT hinweis


def fenster_ende(hz):
    """Ende (ausschliesslich) des Nachfluss-Fensters = die Sekunde nach der LETZTEN Zähler-Meldung: dort endet der Zähler-Zuwachs, die Tabelle muss mit enden."""
    return hz[2] + 1  # MUT fenster_ende


def teilen(zl, hz, sweep_fehler=0):
    """→ (Topf, Nachfluss, danach, Tabelle bis zur letzten Zähler-Meldung). Topf = alles VOR dem Schnitt (inkl. der Sweep-Seiten ohne Zeit — als Rest, damit die Summe stimmt),
    Nachfluss = Schnitt bis zur letzten Zähler-Meldung (dasselbe Fenster wie der Zähler-Zuwachs), danach = was die Tabelle nach der letzten Meldung noch zählt (noch ohne Zähler),
    Tabelle bis zur letzten Zähler-Meldung = Topf + Nachfluss (die Sweep-Seiten ohne Zeit stehen im Topf, also auch hier).
    Topf + Nachfluss + danach = Zeilensumme."""
    gesamt = sum(rechnen(zl, sweep_fehler)[0].values())
    if hz is None:
        return gesamt, 0, 0, None
    ende = fenster_ende(hz)
    nach = sum(rechnen(zl, 0, von=hz[0], bis=ende)[0].values())
    danach = sum(rechnen(zl, 0, von=ende)[0].values())
    bis = sum(rechnen(zl, sweep_fehler, bis=ende)[0].values())  # MUT bis_sweeps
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
    """Die Zeile «CJ-PUNKTE: ≈ Summe [von 2×Total …] · die vier grössten Skripte mit Anteil [· Zusatz] [· Warnung]» — das Format, das der Aufseher stündlich druckt."""
    summe = sum(pk.values())
    teile = [f"{name.replace('.mjs', '').replace('.py', '')} {100 * p / summe:.0f} %" for name, p in pk.most_common(4)] if summe else []  # MUT zeile_anteile
    verschwendet = sum(p for k, p in pk.items() if k.startswith(OHNE_ERGEBNIS))
    warn = summe > 0 and verschwendet / summe > WARN_ANTEIL  # MUT warn
    kopf = "⚠️ " if warn else ""
    tb = f" von 2×Total {_k(2 * total)}" if total else ""   # MUT kapazitaet
    z = f"{kopf}CJ-PUNKTE: ≈ {_k(summe)}" + tb + (" · " + " · ".join(teile) if teile else "") + zus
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
    """Mehrzeiliger Bericht: Topf, Nachfluss (bis zur letzten Zähler-Meldung) und danach je Skript (Aufrufe, Punkte, Anteil), Zähler, Kapazität, Sweep (Handles, Wartschleifen-Sonden), undatierbare Meldungen."""
    try:
        hz = zaehler_heute(tag, logs)
        unklar = ""
    except Exception as ex:  # noqa: BLE001 — wie zeile_heute: ein kaputtes Datum im Log darf den Bericht nicht abstürzen lassen  # MUT bericht_fangnetz
        hz, unklar = None, f" · Zähler unklar ({type(ex).__name__})"
    ep = [int(z.split("\t")[0]) for z in zl if z.split("\t")[0].isdigit()]
    letzte_zeile = max(ep) if ep else 0                # Beschriftung: letzte Zeile des Takt-Protokolls
    t_tag = calendar.timegm(time.strptime(tag, "%Y-%m-%d"))
    # (Name, von, bis, Ende der Beschriftung)
    ph = ([("Topf", None, hz[0], hz[0]), ("Nachfluss", hz[0], fenster_ende(hz), hz[2]), ("danach", fenster_ende(hz), None, letzte_zeile)]  # MUT bericht_fenster
          if hz else [("Topf", None, None, letzte_zeile)])
    out = [f"CJ-PUNKTE-BERICHT {tag} (UTC) · Gewicht cj_versand_ch_sichtbar {SWEEP_GEWICHT:.2f}".replace(".", ",")
           + f" je kurzem Aufruf (Sonde {SONDE} + Abfrage {ABFRAGE} + Fracht {FRACHT} je Handle ÷ 3 Aufrufe), Wartschleifen-Sonden (Abstand ≥ {SONDE_LUECKE_S} s) 0" + unklar]
    if total:
        out.append(f"Kapazität 2×Total {_k(2 * total)} = Topf {_k(total)} + Nachfluss {_k(total)}/Tag ({total / 1440:.1f}/min)".replace(".", ",")
                   + (f" · Zähler Used today {_k(hz[3])} um {hm(hz[2])} = {100 * hz[3] / (2 * total):.0f} % der Kapazität" if hz else ""))
    hinweis = undatiert_hinweis(logs)
    if hinweis:
        out.append(hinweis)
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
            anteil = f" = {100 * punkte / zuwachs:.0f} % des Zähler-Zuwachses" if name == "Nachfluss" and zuwachs > 0 else ""
            out.append(f"   Sweep: {kurz} kurze Aufrufe ÷ 3 ≈ {kurz / 3:.0f} Handles × {HANDLE_PUNKTE} = {_k(punkte)} Punkte{anteil}"
                       f" · Wartschleifen-Sonden (Abstand ≥ {SONDE_LUECKE_S} s): {lang} Aufrufe, 0 Punkte")
    return "\n".join(out)


def total_lesen(pfad=None):
    """Der letzte «total=N» aus besuchte_seiten_lieferbar.log (die Tageskapazität je Eimer) — None ohne Datei oder Treffer."""
    try:
        t = [int(m) for m in re.findall(r"total=(\d+)", open(pfad or os.path.join(tmp(), "besuchte_seiten_lieferbar.log"), errors="replace").read())]  # MUT total_pfad
        return t[-1] if t else None  # MUT total_letzter
    except OSError:
        return None


def test():
    import tempfile
    ok, sicher, n_ok = _pruefer()
    nahe = lambda a, b: isinstance(a, (int, float)) and abs(a - b) < 1e-6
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
    # ── GEWICHT + SONDE: 1 Sonde (erster Aufruf, 0) + 3 kurze Takt-Aufrufe = 1 Handle = 20 Punkte; Guard/Revive (andere Skripte) bleiben bei 10
    S, CF = "cj_versand_ch_sichtbar.py", "cj_category_fill.mjs"
    ok(abs(preis(S) - 20 / 3) < 1e-9, preis(S))
    ok(nahe(sicher(lambda: rechnen([f"{o}\t{S}" for o in (100, 103, 106, 109)])[0][S]), 20), "Sonde (erster Aufruf) + 3 kurze Aufrufe = 20 Punkte")
    ok(SONDE == 0 and SONDE + ABFRAGE + FRACHT == 20 and HANDLE_PUNKTE == 20, "Gratis-Sonde")
    ok(preis("cj_versand_ch_guard.py") == 10 and preis("cj_versand_ch_revive.py") == 10 and preis("cj_ausgelistet_sichtbar.py") == 10, "andere Skripte unberührt")
    # ── PREISE (Altregeln 02.12.): jeder Eintrag einzeln, mit echten Skriptnamen aus dem Takt-Protokoll; alles Unbekannte kostet STANDARD
    preise = (("cj_category_fill.mjs", 29), ("cj_sku_import.mjs", 29), ("cj_perpetual.mjs", 50), ("cj_video_index.mjs", 50),
              ("cj_order_engine.py", 0), ("cj_order_watch.py", 0), ("cj_fulfill_engine.py", 0), ("cj_zahlung_offen.py", 0), ("versand_stillstand.py", 0),
              ("paket_waechter.py", 0), ("cj_dispute_wache.py", 0), ("bestell_marge_wahrheit.py", 0), ("cj_takt.py", 0),
              ("cj_lager_abgleich.py", 10), ("auswahl_fehlt_messen.py", 10), ("niemand_kennt_mich.py", 10))
    falsch = [(name, preis(name), soll) for name, soll in preise if preis(name) != soll]
    ok(not falsch, ("Preise", falsch))
    # ── ZEILENFORMAT (Zweitprüfer 08.12.): genau vier Anteile in fester Reihenfolge, Endungen weg, Kapazität nur mit Total, Warnschwelle bei 9 % / 11 %
    p5 = collections.Counter({"cj_a_skript.mjs": 1000, "cj_b_skript.py": 800, "cj_c_skript.mjs": 600, "cj_d_skript.py": 400, "cj_e_skript.mjs": 200})
    ok(zeile(p5, {}) == "CJ-PUNKTE: ≈ 3'000 · cj_a_skript 33 % · cj_b_skript 27 % · cj_c_skript 20 % · cj_d_skript 13 %", zeile(p5, {}))
    ok(zeile(p5, {}, 93861, " · Topf ≈ 3'000") == "CJ-PUNKTE: ≈ 3'000 von 2×Total 187'722 · cj_a_skript 33 % · cj_b_skript 27 % · cj_c_skript 20 % · cj_d_skript 13 % · Topf ≈ 3'000", zeile(p5, {}, 93861, " · Topf ≈ 3'000"))
    anteil = lambda pr, name="cj_perpetual.mjs": zeile(collections.Counter({name: pr, "cj_category_fill.mjs": 100 - pr}), {})
    ok(anteil(9) == "CJ-PUNKTE: ≈ 100 · cj_category_fill 91 % · cj_perpetual 9 %", anteil(9))
    ok(anteil(11) == "⚠️ CJ-PUNKTE: ≈ 100 · cj_category_fill 89 % · cj_perpetual 11 % · 11 % ohne Ergebnis (cj_perpetual, cj_trending_import) → dropship/_CJ_PERPETUAL_AUS", anteil(11))
    ok(anteil(11, "cj_trending_import (ohne Takt)").startswith("⚠️ CJ-PUNKTE: ≈ 100 · cj_category_fill 89 % · cj_trending_import (ohne Takt) 11 % · 11 % ohne Ergebnis"), anteil(11, "cj_trending_import (ohne Takt)"))
    ok(not anteil(9, "cj_trending_import (ohne Takt)").startswith("⚠️"), "9 % Sweep-Seiten ohne Ergebnis warnen nicht")
    ok(sicher(zeile, collections.Counter(), {}, 93861) == "CJ-PUNKTE: ≈ 0 von 2×Total 187'722" and sicher(zeile, collections.Counter({"cj_order_engine.py": 0}), {}) == "CJ-PUNKTE: ≈ 0",
       ("leeres Takt-Protokoll: ≈ 0 ohne Anteil-Block", sicher(zeile, collections.Counter(), {}, 93861), sicher(zeile, collections.Counter({"cj_order_engine.py": 0}), {})))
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

        def mit_tmp(w, fn, *a):
            """fn mit $CJ_PUNKTE_TMP = w (None = nicht gesetzt) im Selbsttest-Prozess; stellt die Umgebung danach wieder her."""
            alt = os.environ.get(TMP_ENV)
            if w is None:
                os.environ.pop(TMP_ENV, None)
            else:
                os.environ[TMP_ENV] = w
            try:
                return sicher(fn, *a)
            finally:
                if alt is None:
                    os.environ.pop(TMP_ENV, None)
                else:
                    os.environ[TMP_ENV] = alt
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
        # (6) Meldungen OHNE Datierung werden gezählt (für den --bericht), nicht verwendet: vor dem ersten Marker, in einem Log ganz ohne Marker; fehlende Datei = 0
        ok(sicher(log_lesen, vorher) == ([], 1) and sicher(log_lesen, ohne) == ([], 1) and sicher(log_lesen, queue)[1] == 0 and sicher(log_lesen, os.path.join(d, "gibtsnicht.log")) == ([], 0),
           ("undatierbare Meldungen", sicher(log_lesen, vorher), sicher(log_lesen, ohne), sicher(log_lesen, queue)[1]))
        hint = sicher(undatiert_hinweis, [vorher, ohne, queue])
        ok(hint == "Hinweis: 2 Meldung(en) 16900500 undatierbar (cj_runner.log 1, ohne.log 1) — Log ohne datierten Marker, zählt weder für den Schnitt noch für den Zähler" and sicher(undatiert_hinweis, [queue, grind]) == "",
           ("Hinweis undatierbar", hint))
        # (7) Grenze 45 min (ZEIT_MAX_S = 2700): ein Folgemarker genau 45:00 min später datiert die Meldung, 45:01 min später nicht (dann gilt der Marker davor)
        z45 = datei("cj_runner_z45.log", "=== 2026-12-08 10:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "130000, Remaining: 0, R — x\n10:45:00 GRP=c\n")
        z46 = datei("cj_runner_z46.log", "=== 2026-12-08 10:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "130000, Remaining: 0, R — x\n10:45:01 GRP=c\n")
        ok(sicher(log_lesungen, z45) == [(t0 + 10 * 3600 + 2700, 130000)] and sicher(log_lesungen, z46) == [(t0 + 10 * 3600, 130000)], ("Grenze 45 min", sicher(log_lesungen, z45), sicher(log_lesungen, z46)))
        # (8) Mitternachts-Regel «Rücksprung um MEHR als 1 h»: genau −3600 s ist keiner, −3601 s ist einer (der Marker davor trägt Minuten und Sekunden: jede Abweichung seiner Uhrzeit verschiebt die Grenze)
        mn_a = datei("cj_runner_mna.log", "=== 2026-12-08 10:20:35 Start durch engine_keepalive ===\n09:20:35 GRP=a\n  ⛔ CJ-Fehler " + M + "1111, Remaining: 0, R — x\n09:21:00 Pause\n")
        mn_b = datei("cj_runner_mnb.log", "=== 2026-12-08 10:20:35 Start durch engine_keepalive ===\n09:20:34 GRP=a\n  ⛔ CJ-Fehler " + M + "2222, Remaining: 0, R — x\n09:21:00 Pause\n")
        ok(sicher(log_lesungen, mn_a) == [(t0 + 9 * 3600 + 21 * 60, 1111)] and sicher(log_lesungen, mn_b) == [(t0 + 86400 + 9 * 3600 + 21 * 60, 2222)],
           ("Mitternachts-Grenze ±1 h", sicher(log_lesungen, mn_a), sicher(log_lesungen, mn_b)))
        # (9) Tagesgrenzen auf die Sekunde: 23:59:59 des Vortags nicht, 00:00:00 und 23:59:59 dieses Tages ja, 00:00:00 des Folgetags nicht
        def um(datum, uhr_):
            return datei(f"cj_runner_um_{datum}_{uhr_.replace(':', '')}.log", f"=== {datum} {uhr_} Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + f"4242, Remaining: 0, R — x\n{uhr_} Pause\n")
        zg = [sicher(zaehler_heute, tag, [um(dat, uhr_)]) is not None for dat, uhr_ in (("2026-12-07", "23:59:59"), ("2026-12-08", "00:00:00"), ("2026-12-08", "23:59:59"), ("2026-12-09", "00:00:00"))]
        ok(zg == [False, True, True, False], ("Tagesgrenzen auf die Sekunde", zg))
        # (10) gleicher Zählerstand in zwei Meldungen (die Pause meldet ihn Runde für Runde): die LETZTE Meldung ist die spätere, in jeder Dateireihenfolge
        gl_a = datei("cj_runner_ga.log", "=== 2026-12-08 10:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "130000, Remaining: 0, R — x\n10:00:20 Pause\n")
        gl_b = datei("cj_runner_gb.log", "=== 2026-12-08 10:30:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "130000, Remaining: 0, R — x\n10:30:20 Pause\n")
        gleich = (t0 + 10 * 3600 + 20, 130000, t0 + 10 * 3600 + 30 * 60 + 20, 130000)
        ok(sicher(zaehler_heute, tag, [gl_a, gl_b]) == gleich and sicher(zaehler_heute, tag, [gl_b, gl_a]) == gleich, ("gleicher Zählerstand, spätere Meldung gewinnt", sicher(zaehler_heute, tag, [gl_a, gl_b]), sicher(zaehler_heute, tag, [gl_b, gl_a])))
        # (11) «Used today: 0»: kein Teilen durch 0 — die Zeile bleibt, ohne «Tabelle gegen Zähler»
        null = datei("cj_runner_null.log", "=== 2026-12-08 00:05:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "0, Remaining: 0, R — x\n00:05:10 Pause\n")
        zn = sicher(zeile_heute, [f"{t0 + 100 + i}\tcj_category_fill.mjs" for i in range(3)], tag, 93861, 0, [null])
        ok(isinstance(zn, str) and "Nachfluss ≈" in zn and "Tabelle gegen Zähler" not in zn and "unklar" not in zn, ("Zähler 0", zn))
        # ── TABELLE: 61 Sweep-Aufrufe vor dem Schnitt (1 Sonde + 60 kurze), 31 Sweep (1 Sonde + 30 kurze) + 10 category_fill danach (bis zur letzten Meldung), 60 category_fill 2 h nach der letzten Meldung
        zl = [f"{t0 + 3 * 3600 + i}\tcj_versand_ch_sichtbar.py" for i in range(61)]
        zl += [f"{t0 + 4 * 3600 + i}\tcj_versand_ch_sichtbar.py" for i in range(31)] + [f"{t0 + 4 * 3600 + 100 + i}\tcj_category_fill.mjs" for i in range(10)]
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
        t5 = teilen(zl2, h2, 70)                            # 70 Sweep-Seiten ohne Zeit (je 50) gehören in den Topf — und nur dorthin; «Tabelle bis zur letzten Meldung» = Topf + Nachfluss zählt sie mit
        ok(abs(t5[0] - (400 + 3500)) < 1e-6 and abs(t5[1] - 490) < 1e-6 and abs(t5[2] - 1740) < 1e-6 and abs(t5[3] - (890 + 3500)) < 1e-6, t5)
        ok(abs(sum(t5[:3]) - (gesamt2 + 3500)) < 1e-6 and abs(t5[3] - (t5[0] + t5[1])) < 1e-6, "Topf + Nachfluss + danach = Zeilensumme (mit Sweep-Seiten ohne Takt); Tabelle bis zur letzten Meldung = Topf + Nachfluss")
        ok(teilen(zl, None) == (sum(rechnen(zl)[0].values()), 0, 0, None), "ohne Meldung: nur Topf")
        zl_grenze = [f"{h2[0] - 1}\tcj_category_fill.mjs", f"{h2[0]}\tcj_category_fill.mjs", f"{h2[2]}\tcj_category_fill.mjs", f"{h2[2] + 1}\tcj_category_fill.mjs"]
        ok(teilen(zl_grenze, h2)[:3] == (29, 58, 29), teilen(zl_grenze, h2))   # die Sekunde des Schnitts gehört zum Nachfluss, die der letzten Meldung auch, die danach nicht
        # Sweep-Aufrufe über die Fenstergrenzen: die Klassifikation hängt am vorigen Sweep-Aufruf AUCH ausserhalb des Fensters (Aufruf +1 s nach dem Schnitt: 3 s Abstand = kurz, obwohl er im Fenster der erste ist)
        zl_sw = [f"{h2[0] - 2}\t{S}", f"{h2[0] + 1}\t{S}", f"{h2[2] - 1}\t{S}", f"{h2[2] + 10}\t{S}", f"{h2[2] + 30}\t{S}"]
        ts = sicher(teilen, zl_sw, h2)
        ok(isinstance(ts, tuple) and all(nahe(a, b) for a, b in zip(ts, (0, 20 / 3, 20 / 3, 20 / 3))) and nahe(sum(ts[:3]), sum(rechnen(zl_sw)[0].values())), ("Sweep über Fenstergrenzen", ts))
        schlecht = [f"{t0 + 5 * 3600}\tcj_category_fill.mjs", "xyz\tcj_category_fill.mjs", f"{t0 + 5 * 3600 + 1}\tcj_category_fill.mjs"]
        cf = lambda *a: rechnen(*a)[0]["cj_category_fill.mjs"]
        ok(sicher(cf, schlecht, 0, t0) == 58 and sicher(cf, schlecht) == 87, ("Zeile ohne lesbare Epoche", sicher(cf, schlecht, 0, t0), sicher(cf, schlecht)))
        # ── WARTSCHLEIFEN-SONDEN (Zweitprüfer 08.12.): EINE Klassifikation (SweepUhr) für rechnen() UND sweep_handles(): Abstand ≥ 14 s zum vorigen Sweep-Aufruf = gratis Sonde (0 Punkte), sonst 20/3
        kl = lambda zeilen, *a: sicher(sweep_handles, zeilen, *a)
        pu = lambda zeilen, *a: sicher(lambda: (round(rechnen(zeilen, 0, *a)[0][S], 6), rechnen(zeilen, 0, *a)[1][S]))
        sl = lambda basis, offs, name=S: [f"{basis + o}\t{name}" for o in offs]
        for gap, kurz_soll in ((13, 2), (14, 1), (15, 1)):          # Abstände –, 3, gap: der erste Aufruf ist immer Sonde, 13 s ist noch kurz, ab 14 s Wartschleife
            l3 = sl(t0 + 9000, (0, 3, 3 + gap))
            ok(kl(l3) == (kurz_soll, 3 - kurz_soll) and pu(l3) == (round(kurz_soll * 20 / 3, 6), 3), (f"Abstand {gap} s", kl(l3), pu(l3)))
        gl = sl(t0 + 9000, (0, 3, 6, 19, 33, 48, 51))               # Abstände –, 3, 3, 13, 14, 15, 3 → kurz: 3, 6, 19, 51 · lang: 0 (erster), 33 (14 s), 48 (15 s)
        ok(kl(gl) == (4, 3) and pu(gl) == (round(4 * 20 / 3, 6), 7), ("Klassifikation", kl(gl), pu(gl)))
        ok(kl(gl, t0 + 9019) == (2, 2) and pu(gl, t0 + 9019) == (round(2 * 20 / 3, 6), 4), ("Fenster ab 19 s: 13 s Abstand zum Aufruf VOR dem Fenster = kurz", kl(gl, t0 + 9019), pu(gl, t0 + 9019)))
        ok(kl(gl, None, t0 + 9033) == (3, 1) and pu(gl, None, t0 + 9033) == (20.0, 4), ("Fenster bis 33 s (ausschliesslich)", kl(gl, None, t0 + 9033), pu(gl, None, t0 + 9033)))
        ok(kl(gl, t0 + 9033, t0 + 9048) == (0, 1) and pu(gl, t0 + 9033, t0 + 9048) == (0.0, 1), ("Fenster [33 s, 48 s): ein Aufruf mit 14 s Abstand = Sonde", kl(gl, t0 + 9033, t0 + 9048), pu(gl, t0 + 9033, t0 + 9048)))
        gx = sl(t0 + 9500, (0, 3)) + [f"{t0 + 9510}\t{CF}"] + sl(t0 + 9500, (17,))   # 3 s, Fremd-Aufruf bei 10 s, Sweep bei 17 s: Abstand 14 s zum vorigen SWEEP-Aufruf = Sonde (nicht 7 s)
        ok(kl(gx) == (1, 2) and pu(gx) == (round(20 / 3, 6), 3), ("Aufrufe anderer Skripte verkürzen den Abstand nicht", kl(gx), pu(gx)))
        mal = [f"{t0 + 9000}\t{S}", "nur eine Spalte", f"{t0 + 9003}\t{S}\tdrei Spalten", "", f"{t0 + 9003}\t{S}"]    # Zeilen ohne genau 2 Spalten werden übersprungen (kein Absturz, keine Zählung)
        ok(pu(mal) == (round(20 / 3, 6), 2) and kl(mal) == (1, 1), ("Zeilen ohne genau 2 Spalten", pu(mal), kl(mal)))
        # ── SWEEP-GEGENPROBE: Abstand < 14 s = Handle-Aufruf, ≥ 14 s = gratis Sonde der Wartschleife; Abstand zählt nur unter Sweep-Aufrufen und auch über die Fenstergrenze
        sw = [(0, S), (3, S), (5, S), (8, S), (20, "cj_category_fill.mjs"), (30, S), (47, S), (50, S), (52, S), (66, S), (79, S), (92, S)]
        szl = [f"{t0 + 7200 + o}\t{p}" for o, p in sw]
        # Abstände unter Sweep-Aufrufen: –, 3, 2, 3, [category_fill zählt nicht] 22, 17, 3, 2, 14, 13, 13 → lang: 0, 30, 47, 66 (14 s zählt noch als Sonde) · kurz: 3, 5, 8, 50, 52, 79, 92
        ok(sicher(sweep_handles, szl) == (7, 4), ("Sweep-Gegenprobe", sicher(sweep_handles, szl)))
        ok(sicher(sweep_handles, szl, t0 + 7200 + 5) == (6, 3), ("Fenster ab 5 s: der Abstand des ersten Aufrufs gilt zum Aufruf VOR dem Fenster", sicher(sweep_handles, szl, t0 + 7200 + 5)))
        ok(sicher(sweep_handles, szl, None, t0 + 7200 + 50) == (3, 3), ("Fenster bis 50 s (ausschliesslich)", sicher(sweep_handles, szl, None, t0 + 7200 + 50)))
        ok(sicher(sweep_handles, ["x\t" + S, f"{t0}\tcj_category_fill.mjs"]) == (0, 0), "andere Skripte und kaputte Epochen zählen nicht")
        # die Tabelle folgt derselben Klassifikation: Punkte = kurze Aufrufe × 20/3, Aufrufe = kurze + Sonden (auch im Fenster)
        for fen in ((None, None), (t0 + 7200 + 5, None), (None, t0 + 7200 + 50), (t0 + 7200 + 30, t0 + 7200 + 66)):
            kz, lg = sicher(sweep_handles, szl, *fen)
            ok(pu(szl, *fen) == (round(kz * 20 / 3, 6), kz + lg), ("Tabelle und Gegenprobe zählen gleich", fen, pu(szl, *fen), (kz, lg)))
        ok(pu(szl) == (round(7 * 20 / 3, 6), 11), ("Tabelle des Sweeps", pu(szl)))
        # eine Sweep-Zeile ohne lesbare Epoche lässt sich nicht einordnen: ohne Fenster voller Preis (und der Abstand der Nachbarn bleibt unberührt), mit Fenster übersprungen
        bad = [f"{t0 + 9000}\t{S}", f"{t0 + 9003}\t{S}", f"x\t{S}", f"{t0 + 9006}\t{S}"]
        ok(pu(bad) == (20.0, 4) and pu(bad, t0, t0 + 20000) == (round(2 * 20 / 3, 6), 3), ("Sweep-Zeile ohne lesbare Epoche", pu(bad), pu(bad, t0, t0 + 20000)))
        # ── ZEILE: Format stabil + Zusatz
        zm = zeile_heute(zl, tag, 93861, 0, [queue, grind])
        ok(zm.startswith("CJ-PUNKTE: ≈ ") and " von 2×Total 187'722 · " in zm, zm)
        ok(zm.endswith(" · Topf ≈ 400 bis 03:34 (Zähler 107'770) · Nachfluss ≈ 490 bis 08:46 (Zähler +20'190) · Tabelle gegen Zähler 127'960 um 08:46: -99 %"), zm)
        zm2 = zeile_heute(zl2, tag, 93861, 0, [queue, grind])      # mit 2 h Tabelle nach der letzten Meldung: eigener Rest «danach», der Nachfluss bleibt im Fenster des Zählers
        ok(zm2 == "CJ-PUNKTE: ≈ 2'630 von 2×Total 187'722 · cj_category_fill 77 % · cj_versand_ch_sichtbar 23 % · Topf ≈ 400 bis 03:34 (Zähler 107'770)"
                  " · Nachfluss ≈ 490 bis 08:46 (Zähler +20'190) · danach ≈ 1'740 ohne Zähler · Tabelle gegen Zähler 127'960 um 08:46: -99 %", zm2)
        zs = zeile_heute(zl2, tag, 93861, 70, [queue, grind])      # 70 Sweep-Seiten ohne Zeit: im Topf, und «Tabelle gegen Zähler» zählt sie mit (4'390 statt 890)
        ok(zs.endswith(" · Topf ≈ 3'900 bis 03:34 (Zähler 107'770) · Nachfluss ≈ 490 bis 08:46 (Zähler +20'190) · danach ≈ 1'740 ohne Zähler · Tabelle gegen Zähler 127'960 um 08:46: -97 % · 57 % ohne Ergebnis (cj_perpetual, cj_trending_import) → dropship/_CJ_PERPETUAL_AUS")
           and zs.startswith("⚠️ CJ-PUNKTE: ≈ 6'130 von 2×Total 187'722 · cj_trending_import (ohne Takt) 57 % · cj_category_fill 33 % · cj_versand_ch_sichtbar 10 % · Topf"), zs)
        zo = zeile_heute(zl, tag, 93861, 0, [ohne])
        ok(zo.endswith("(noch keine Meldung 16900500 heute)") and "Nachfluss" not in zo and "Zähler" not in zo, zo)
        ok("von 2×Total" not in zeile_heute(zl, tag, None, 0, [ohne]), "ohne Total keine Kapazität")
        ok(sicher(zeile_heute, [], tag, 93861, 0, [ohne]) == "CJ-PUNKTE: ≈ 0 von 2×Total 187'722 · Topf ≈ 0 (noch keine Meldung 16900500 heute)", sicher(zeile_heute, [], tag, 93861, 0, [ohne]))
        ok("Topf/Nachfluss unklar (TypeError)" in sicher(zeile_heute, zl, tag, 93861, 0, 5), "Fehler im Log-Teil → alte Zeile + «unklar»")   # logs=5 → TypeError beim Durchlaufen
        kaputt = datei("cj_runner_k.log", "=== 2026-13-45 03:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "1000, Remaining: 0, R — x\n03:00:10 Pause\n")
        zk = sicher(zeile_heute, zl, tag, 93861, 0, [kaputt])      # ein kaputtes Datum im Log (ValueError im Log-Leser): die Zeile bleibt, mit «unklar»
        ok(isinstance(zk, str) and zk.startswith("CJ-PUNKTE: ≈ 890 von 2×Total 187'722 · cj_versand_ch_sichtbar 67 % · cj_category_fill 33 %") and zk.endswith(" · Topf/Nachfluss unklar (ValueError)"), zk)
        einzel = datei("cj_runner_e.log", "=== 2026-12-08 04:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "105000, Remaining: 0, R — x\n04:00:10 Pause\n")
        ze = [f"{t0 + 3 * 3600 + i}\tcj_versand_ch_sichtbar.py" for i in range(61)] + [f"{t0 + 5 * 3600 + i}\tcj_category_fill.mjs" for i in range(20)]
        def zus_text(zeilen, logs):
            hz = zaehler_heute(tag, logs)
            topf, nach, danach, bis = teilen(zeilen, hz)
            return zusatz(topf, nach, danach, hz, bis)
        ze_text = sicher(zus_text, ze, [einzel])
        ok(ze_text == " · Topf ≈ 400 bis 04:00 (Zähler 105'000) · Nachfluss ≈ 0 bis 04:00 (Zähler +0) · danach ≈ 580 ohne Zähler · Tabelle gegen Zähler 105'000 um 04:00: -100 %",
           ("eine einzige Meldung: Nachfluss 0, der Rest steht unter danach", ze_text))
        # ── BERICHT (genauer Text): Topf 00:00–03:00, Nachfluss 03:00–05:00 (Zähler +1'490), danach 05:00–07:00; 12 Sweep-Aufrufe je Fenster (9 kurze, 3 Sonden = 60 Punkte)
        rq = datei("cj_runner_r.log", "=== 2026-12-08 03:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "100000, Remaining: 0, R — x\n03:00:20 Pause\n"
                   "=== 2026-12-08 05:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "101490, Remaining: 0, R — x\n05:00:20 Pause\n")
        sweep12 = lambda basis: [f"{basis + o}\tcj_versand_ch_sichtbar.py" for o in (0, 3, 5, 8, 24, 27, 29, 45, 48, 50, 53, 56)]
        zr = sweep12(t0 + 3600) + [f"{t0 + 7200 + i}\tcj_category_fill.mjs" for i in range(10)]                        # Topf: 60 + 290
        zr += sweep12(t0 + 3 * 3600 + 1800) + [f"{t0 + 4 * 3600 + i}\tcj_category_fill.mjs" for i in range(100)]      # Nachfluss: 60 + 2'900
        zr += [f"{t0 + 7 * 3600 + i}\tcj_category_fill.mjs" for i in range(30)]                                        # danach: 870
        br = sicher(bericht, zr, tag, 93861, 0, [rq])
        bz = br.split("\n") if isinstance(br, str) else [str(br)]
        ok(bz[0] == "CJ-PUNKTE-BERICHT 2026-12-08 (UTC) · Gewicht cj_versand_ch_sichtbar 6,67 je kurzem Aufruf (Sonde 0 + Abfrage 10 + Fracht 10 je Handle ÷ 3 Aufrufe), Wartschleifen-Sonden (Abstand ≥ 14 s) 0", bz[0])
        ok(bz[1] == "Kapazität 2×Total 187'722 = Topf 93'861 + Nachfluss 93'861/Tag (65,2/min) · Zähler Used today 101'490 um 05:00 = 54 % der Kapazität", bz[1])
        kopf = [x for x in bz if x[:1] != " "]
        ok(kopf[2:] == ["Topf 00:00–03:00: 22 Aufrufe, Tabelle ≈ 350, Zähler 100'000 am Schnitt",
                        "Nachfluss 03:00–05:00: 112 Aufrufe, Tabelle ≈ 2'960, Zähler +1'490 (Tabelle ×2,0)",
                        "danach 05:00–07:00: 30 Aufrufe, Tabelle ≈ 870, noch ohne Zähler"], kopf)
        gp = [x.strip() for x in bz if "Sweep:" in x]
        ok(gp == ["Sweep: 9 kurze Aufrufe ÷ 3 ≈ 3 Handles × 20 = 60 Punkte · Wartschleifen-Sonden (Abstand ≥ 14 s): 3 Aufrufe, 0 Punkte",
                  "Sweep: 9 kurze Aufrufe ÷ 3 ≈ 3 Handles × 20 = 60 Punkte = 4 % des Zähler-Zuwachses · Wartschleifen-Sonden (Abstand ≥ 14 s): 3 Aufrufe, 0 Punkte"], gp)
        ok(any(x.split()[0] == "cj_category_fill.mjs" and x.split()[1:4] == ["100", "Aufrufe", "2'900"] for x in bz), "Skriptzeile Nachfluss")
        brs = sicher(bericht, zr, tag, 93861, 70, [rq])             # 70 Sweep-Seiten ohne Takt: nur im Topf (3'500), nirgends sonst
        ok(isinstance(brs, str) and "Topf 00:00–03:00: 22 Aufrufe, Tabelle ≈ 3'850," in brs and "Nachfluss 03:00–05:00: 112 Aufrufe, Tabelle ≈ 2'960," in brs
           and "danach 05:00–07:00: 30 Aufrufe, Tabelle ≈ 870," in brs and brs.count("cj_trending_import (ohne Takt)") == 1, brs)
        bo = sicher(bericht, zl, tag, 93861, 0, [queue, grind])     # die Tabelle endet vor der letzten Meldung: kein Block «danach»
        ok(isinstance(bo, str) and "\ndanach" not in bo and "Nachfluss 03:34–08:46:" in bo and "Zähler +20'190 (Tabelle ×0,0)" in bo, bo)
        be = sicher(bericht, ze, tag, 93861, 0, [einzel])            # eine einzige Meldung: kein Zuwachs → kein Faktor, kein Absturz
        ok(isinstance(be, str) and "Nachfluss 04:00–04:00: 0 Aufrufe, Tabelle ≈ 0, Zähler +0\n" in be + "\n" and "Tabelle ×" not in be, be)
        bk = sicher(bericht, zl, tag, 93861, 0, [ohne])              # keine Meldung heute: nur Topf
        kk = [x for x in bk.split("\n") if x[:1] != " "] if isinstance(bk, str) else [str(bk)]
        ok(len(kk) == 4 and kk[2].startswith("Hinweis: 1 Meldung(en) 16900500 undatierbar (ohne.log 1)") and kk[3] == "Topf 00:00–04:01: 102 Aufrufe, Tabelle ≈ 890", kk)   # die abgeschnittene Meldung vor dem ersten Marker steht als Hinweis
        bh = sicher(bericht, zr, tag, 93861, 0, [vorher, rq])        # Hinweis «undatierbar» steht im Bericht (nicht in der Zeile)
        ok(isinstance(bh, str) and bh.split("\n")[2] == "Hinweis: 1 Meldung(en) 16900500 undatierbar (cj_runner.log 1) — Log ohne datierten Marker, zählt weder für den Schnitt noch für den Zähler"
           and "Hinweis" not in zeile_heute(zr, tag, 93861, 0, [vorher, rq]), bh)
        acht = [f"{t0 + 3000 + i}\tcj_a{i}.mjs" for i in range(8)]  # 8 Skripte in einem Block: der Bericht nennt die 6 grössten
        ba = sicher(bericht, acht, tag, 93861, 0, [ohne])
        ok(isinstance(ba, str) and sum(1 for x in ba.split("\n") if x.startswith("   cj_a")) == 6, ("höchstens 6 Skriptzeilen je Block", ba))
        be1 = sicher(bericht, sl(t0 + 4000, (0, 3)), tag, None, 0, [ohne])   # 1 kurzer + 1 langer Sweep-Aufruf: die Zeile «Sweep» steht (kurz + lang > 0), auch wenn kurz == lang
        ok(isinstance(be1, str) and "   Sweep: 1 kurze Aufrufe ÷ 3 ≈ 0 Handles × 20 = 7 Punkte · Wartschleifen-Sonden (Abstand ≥ 14 s): 1 Aufrufe, 0 Punkte" in be1, ("Sweep-Zeile bei kurz == lang", be1))
        zwei = datei("cj_runner_zw.log", "=== 2026-12-08 04:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "105000, Remaining: 0, R — x\n04:00:10 Pause\n"
                     "=== 2026-12-08 05:00:00 Start durch engine_keepalive ===\n  ⛔ CJ-Fehler " + M + "105000, Remaining: 0, R — x\n05:00:10 Pause\n")
        bz0 = sicher(bericht, sl(t0 + 4 * 3600 + 1800, (0, 3, 6)), tag, 93861, 0, [zwei])   # Zähler steht still (Zuwachs 0), im Nachfluss laufen Sweep-Aufrufe: kein Teilen durch 0, kein Prozentsatz
        ok(isinstance(bz0, str) and "Zähler +0\n" in bz0 + "\n" and "Tabelle ×" not in bz0 and "   Sweep: 2 kurze Aufrufe ÷ 3 ≈ 1 Handles × 20 = 13 Punkte · Wartschleifen-Sonden (Abstand ≥ 14 s): 1 Aufrufe, 0 Punkte" in bz0
           and "Zähler-Zuwachses" not in bz0, ("Zuwachs 0 mit Sweep im Nachfluss", bz0))
        bf = sicher(bericht, zl, tag, 93861, 0, [kaputt])            # ein kaputtes Datum im Log (ValueError): der Bericht stürzt nicht ab, sagt «Zähler unklar» und zeigt den Topf
        ok(isinstance(bf, str) and bf.split("\n")[0].endswith(" · Zähler unklar (ValueError)") and "Topf 00:00–04:01: 102 Aufrufe, Tabelle ≈ 890" in bf and "Hinweis" not in bf, bf)
        # ── sweeps_heute: Tagesabschnitt aus den Zeitstempeln, Fehlerzeilen gehören zum letzten Stempel davor (gestern 1, heute 3, morgen 4; vor dem ersten Stempel 1 = keinem Tag)
        perp = datei("cj_perp_t.log", "Seite 1: API-Fehler code=1600300 — überspringe (Cursor bleibt).\n"
                     "[2026-12-07 22:00:00] Runde 9\nSeite 2: API-Fehler code=1600300 — überspringe (Cursor bleibt).\n"
                     "[2026-12-08 01:00:00] Runde 1\nSeite 1: API-Fehler code=1600300 — überspringe (Cursor bleibt).\nSeite 2: API-Fehler code=1600300 — überspringe (Cursor bleibt).\n"
                     "Seite 3: Fehler code=1600200 — Wiederholung.\nSeite 4: API-Fehler code=1600300 — überspringe (Cursor bleibt).\n"
                     "[2026-12-09 00:00:10] Runde 1\nSeite 1: API-Fehler code=1600300\nSeite 2: API-Fehler code=1600300\nSeite 3: API-Fehler code=1600300\nSeite 4: API-Fehler code=1600300\n")
        ok(sicher(sweeps_heute, perp, tag) == 3 and sicher(sweeps_heute, perp, "2026-12-07") == 1 and sicher(sweeps_heute, perp, "2026-12-09") == 4 and sicher(sweeps_heute, perp, "2026-12-10") == 0
           and sicher(sweeps_heute, os.path.join(d, "gibtsnicht.log"), tag) == 0, ("sweeps_heute", sicher(sweeps_heute, perp, tag), sicher(sweeps_heute, perp, "2026-12-07"), sicher(sweeps_heute, perp, "2026-12-09")))
        for _ in range(2):                                           # «ohne Tag» = der heutige UTC-Tag (die Attrappe trägt den Tag von HEUTE, damit die Probe an jedem Datum dasselbe sagt; über Mitternacht einmal wiederholen)
            heute_ = time.strftime("%Y-%m-%d", time.gmtime())
            perp_h = datei("cj_perp_h.log", f"[{heute_} 01:00:00] Runde 1\nSeite 1: API-Fehler code=1600300\nSeite 2: API-Fehler code=1600300\n[1999-01-01 00:00:00] alt\nSeite 3: API-Fehler code=1600300\n")
            stand = sicher(sweeps_heute, perp_h)
            if time.strftime("%Y-%m-%d", time.gmtime()) == heute_:
                break
        ok(stand == 2, ("ohne Tag = heute (UTC)", stand))
        # ── LIVE-WEG, Einzelteile: Basisverzeichnis $CJ_PUNKTE_TMP (Standard /tmp) für Runner-Logs, cj_perp.log, besuchte_seiten_lieferbar.log, Takt-Protokoll
        w2 = os.path.join(d, "sp[ez]ial")                            # Sonderzeichen im Pfad: das Muster für die Runner-Logs muss ihn wörtlich nehmen (glob.escape)
        os.makedirs(w2)
        for nm in ("cj_queue_runner.log", "cj_runner.log", "cj_runner2.log", "cj_runner5.log", "cj_runner_x.txt", "andere.log"):
            open(os.path.join(w2, nm), "w").write("x\n")
        ok(mit_tmp(w2, standard_logs) == [os.path.join(w2, nm) for nm in ("cj_queue_runner.log", "cj_runner.log", "cj_runner2.log", "cj_runner5.log")], ("standard_logs", mit_tmp(w2, standard_logs)))
        ok(mit_tmp(None, standard_logs)[0] == "/tmp/cj_queue_runner.log" and mit_tmp(None, tmp) == "/tmp" and mit_tmp("", tmp) == "/tmp" and mit_tmp(w2, tmp) == w2
           and mit_tmp(None, takt_pfad, tag) == "/tmp/cj_takt_2026-12-08.log" and mit_tmp(w2, takt_pfad, tag) == os.path.join(w2, "cj_takt_2026-12-08.log"), ("tmp, Standard /tmp", mit_tmp(None, tmp), mit_tmp(w2, takt_pfad, tag)))
        open(os.path.join(w2, "besuchte_seiten_lieferbar.log"), "w").write("Seite 1 von 9 total=85000 offen=3\nSeite 5 von 9 total=88000 offen=2\nSeite 9 von 9 total=90000 offen=0\n")
        ok(mit_tmp(w2, total_lesen) == 90000 and mit_tmp(d, total_lesen) is None and sicher(total_lesen, os.path.join(w2, "besuchte_seiten_lieferbar.log")) == 90000, ("total_lesen", mit_tmp(w2, total_lesen), mit_tmp(d, total_lesen)))
        open(os.path.join(w2, "cj_perp.log"), "w").write("[2026-12-08 01:00:00] Runde 1\nSeite 1: API-Fehler code=1600300\nSeite 2: API-Fehler code=1600300\n")
        ok(mit_tmp(w2, lambda: sweeps_heute(tag=tag)) == 2 and mit_tmp(d, lambda: sweeps_heute(tag=tag)) == 0, ("cj_perp.log im Basisverzeichnis", mit_tmp(w2, lambda: sweeps_heute(tag=tag))))
    test_live(ok, sicher)                      # die echte Kommandozeile als Prozess (steht nach test(): der Quelltext-Test unten liest nur, was DAVOR steht)
    # ── KEIN CJ-AUFRUF: der Quelltext vor dem Selbsttest kennt weder Netz noch Prozesse
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read().split("\ndef test(")[0]
    ok(not re.search(r"\b(urllib|requests|socket|subprocess|ssl|curl)\b|http\.client|import http", quelle), "Netz/Prozess im Messgerät")
    print(f"Selbsttest {n_ok[0]}/{n_ok[0]}")


def _pruefer():
    """→ (ok, sicher, Zähler) für test() und test_live(). ok() wirft selbst (kein assert-Statement: unter python -O wäre es wirkungslos), sicher() macht einen Absturz zum Ergebnis."""
    if os.environ.get(TMP_ENV):  # MUT rekursion — nur der Live-Test setzt $CJ_PUNKTE_TMP, und zwar für seine Kommandozeilen-Kinder: ein Selbsttest DARIN ist ein Fehler im Aufrufweg (Prozesslawine!)
        raise SystemExit(f"Selbsttest abgebrochen: ${TMP_ENV} ist gesetzt — er läuft sonst innerhalb eines Live-Test-Prozesses (Prozesslawine) oder gegen fremde Logs; ohne die Variable starten")
    n_ok = [0]

    def ok(bed, msg):
        if not bed:  # kein assert-Statement: unter python -O wäre es wirkungslos, der Selbsttest bliebe grün  # MUT ok_prueft
            raise AssertionError(msg)
        n_ok[0] += 1

    def sicher(fn, *a):
        """Ein Absturz wird zum Ergebnis: eine fehlende Schutzbedingung soll als FALSCHES ERGEBNIS rot werden (Prüfung schlägt an), nicht als Traceback."""
        try:
            return fn(*a)
        except Exception as ex:  # noqa: BLE001
            return ("ABSTURZ", type(ex).__name__)
    try:  # Eichprobe: ok() MUSS bei einer falschen Bedingung werfen — sonst prüfte der ganze Selbsttest nichts
        ok(False, "Eichprobe")
    except AssertionError:
        pass
    else:
        raise AssertionError("ok() wirft bei einer falschen Bedingung nicht — der Selbsttest prüft nichts")
    return ok, sicher, n_ok


def test_live(ok, sicher):
    """Der LIVE-WEG allein (auch als `--test-live`): die ECHTE Kommandozeile als Prozess gegen Attrappenlogs — die Mutationsprobe verlangt, dass die Live-Mutanten schon HIER rot werden."""
    import signal, subprocess, tempfile
    S, CF = "cj_versand_ch_sichtbar.py", "cj_category_fill.mjs"
    M = "16900500: Insufficient API points. Used today: "
    # ── LIVE-WEG (Zweitprüfer 08.12.): die ECHTE Kommandozeile als PROZESS, genau wie der Aufseher sie stündlich ruft (python3 automation/cj_punkte_anteil.py), gegen Attrappenlogs in einem Wegwerf-Verzeichnis
    # ($CJ_PUNKTE_TMP) — mit und ohne Meldung 16900500, ohne cj_perp.log, ohne Takt-Protokoll, dazu --bericht. Dateiwahl, Runner-Logs, Total, Sweep-Seiten und Tagesdatei laufen so durch den echten __main__.
    utc_tag = lambda ep=None: time.strftime("%Y-%m-%d", time.gmtime(ep))

    def live_bauen(w, heute):
        t = calendar.timegm(time.strptime(heute, "%Y-%m-%d"))
        gest, morg = utc_tag(t - 86400), utc_tag(t + 86400)
        zz = [f"{t + 3600 + 3 * i}\t{S}" for i in range(61)]                                              # Topf: 1 Sonde (erster Aufruf) + 60 kurze = 400
        zz += [f"{t + 7200 + i}\t{CF}" for i in range(10)]                                                 # Topf: 290
        zz += [f"{t + 7300 + i}\tcj_dispute_wache.py" for i in range(3)] + [f"{t + 7310 + i}\tcj_zahlung_offen.py" for i in range(2)]   # Preis 0
        zz += [f"{t + 14400 + o}\t{S}" for o in (0, 15, 30, 45, 48, 51, 54, 57, 60, 63, 78)]               # Nachfluss: 5 Wartschleifen-Sonden (0) + 6 kurze = 40
        zz += [f"{t + 18000 + 2 * i}\tcj_sku_import.mjs" for i in range(20)]                              # Nachfluss: 580
        zz += [f"{t + 21600 + i}\tcj_ausgelistet_sichtbar.py" for i in range(10)]                          # 100
        zz += [f"{t + 21700 + i}\tcj_lager_abgleich.py" for i in range(7)]                                 # 70
        zz += [f"{t + 21800 + i}\tcj_video_backfill.mjs" for i in range(5)]                                # 50
        zz += [f"{t + 32400 + i}\t{CF}" for i in range(3)]                                                 # danach (nach der letzten Meldung 08:46:30): 87
        gg = [f"{t - 86400 + 80000 + i}\tcj_perpetual.mjs" for i in range(50)]                             # GESTERN: 2'500 Punkte cj_perpetual — wer die Tagesdatei von gestern liest, bekäme eine ganz andere Zeile
        sp = lambda n, c: "".join(f"Seite {i}: API-Fehler code=1600300 — überspringe (Cursor bleibt).\n" for i in range(1, n + 1)) if c else ""
        dateien = {
            f"cj_takt_{heute}.log": "\n".join(zz) + "\n",
            f"cj_takt_{gest}.log": "\n".join(gg) + "\n",
            "cj_runner3.log": f"=== {heute} 02:00:00 Start durch engine_keepalive ===\n03:34:40 GRP=x Runde=3\n  ⛔ CJ-Fehler {M}93900, Remaining: 0, R — x\n03:34:53 CJ-Tagesbudget erschöpft — Pause 30 Min\n",   # frühester Schnitt: NUR im Grind-Runner
            "cj_queue_runner.log": f"=== {heute} 08:45:00 Start durch engine_keepalive ===\n### GRP c 08:45\n  ⛔ CJ-Fehler {M}120000, Remaining: 0, R — x\n### CJ-Runner fertig 08:46\n",       # letzte Meldung (grösster Zähler): NUR im Queue-Runner
            "cj_runner4.log": f"=== {gest} 23:50:00 Start durch engine_keepalive ===\n23:58:00 GRP=a\n  ⛔ CJ-Fehler {M}186000, Remaining: 0, R — x\n23:58:10 Pause\n",                   # Meldung von GESTERN: zählt heute nicht
            "cj_runner.log": f"### GRP x 11:16\n11:16:30 GRP=y\n  ⛔ CJ-Fehler {M}5555, Remaining: 0, R — x\n11:17:00 Pause\n",                                                  # kein datierter Marker: undatierbar
            "cj_perp.log": sp(1, True) + f"[{gest} 22:00:00] Runde 9\n" + sp(2, True) + f"[{heute} 01:00:00] Runde 1\n" + sp(7, True) + "Seite 8: Fehler code=1600200 — Wiederholung.\n" + f"[{morg} 00:00:10] Runde 1\n" + sp(4, True),
            "besuchte_seiten_lieferbar.log": "Seite 1 von 9 total=85000 offen=3\nSeite 5 von 9 total=88000 offen=2\nSeite 9 von 9 total=90000 offen=0\n",
        }
        for name, text in dateien.items():
            with open(os.path.join(w, name), "w", encoding="utf-8") as f:
                f.write(text)

    def prozess(argv, env, cwd, zeit=60):
        """Ein Kind-Prozess in eigener Prozessgruppe: hängt er (> zeit s), stirbt die ganze Gruppe und die Prüfung schlägt an (kein Absturz, keine Enkel-Prozesse zurück)."""
        p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=cwd, start_new_session=True)
        try:
            out, err = p.communicate(timeout=zeit)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.communicate()
            raise AssertionError(f"Kind-Prozess hängt (> {zeit} s): {argv[2:]}")
        return p.returncode, out.decode("utf-8", "replace"), err.decode("utf-8", "replace")

    def live_lauf(w, *argv):
        env = dict(os.environ)
        env[TMP_ENV] = w
        rc, out, err = prozess([sys.executable, "-B", os.path.abspath(__file__), *argv], env, w)
        return rc, out.rstrip("\n"), err.strip()

    live = None
    for _versuch in range(3):                     # der Prozess nimmt «heute» aus seiner eigenen Uhr: über Mitternacht UTC hinweg alles neu (höchstens 3 ×)
        heute = utc_tag()
        with tempfile.TemporaryDirectory() as w:
            live_bauen(w, heute)
            lauf = {"zeile": live_lauf(w), "bericht": live_lauf(w, "--bericht")}
            os.remove(os.path.join(w, "cj_perp.log"))
            lauf["ohne_perp"] = live_lauf(w)
            os.remove(os.path.join(w, "cj_runner3.log"))
            os.remove(os.path.join(w, "cj_queue_runner.log"))
            lauf["ohne_meldung"] = live_lauf(w)
            os.remove(os.path.join(w, f"cj_takt_{heute}.log"))
            lauf["ohne_takt"] = live_lauf(w)
        if utc_tag() == heute:
            live = lauf
            break
    ok(live is not None, "UTC-Tageswechsel während des Live-Tests (3 Versuche)")
    if not os.environ.get(SONDE_ENV):          # Rekursionsschutz: ein Selbsttest MIT gesetztem $CJ_PUNKTE_TMP bricht sofort ab. Die Sonde prüft das nicht noch einmal (fehlte der Schutz, liefe sie sonst endlos weiter)
        with tempfile.TemporaryDirectory() as w:
            env = dict(os.environ)
            env[TMP_ENV] = w
            env[SONDE_ENV] = "1"
            rc, out, err = prozess([sys.executable, "-B", os.path.abspath(__file__), "--test"], env, w, 30)
            ok(rc != 0 and "abgebrochen" in out + err, ("Rekursionsschutz: Selbsttest mit gesetztem $CJ_PUNKTE_TMP", rc, (out + err)[-160:]))
    ok(all(r[0] == 0 and r[2] == "" for r in live.values()), ("Exit 0 und kein Fehlertext (stderr) in jedem Lauf", {k: (r[0], r[2][-200:]) for k, r in live.items()}))
    ok(live["zeile"][1] == "⚠️ CJ-PUNKTE: ≈ 1'967 von 2×Total 180'000 · cj_sku_import 29 % · cj_versand_ch_sichtbar 22 % · cj_category_fill 19 % · cj_trending_import (ohne Takt) 18 %"
                           " · Topf ≈ 1'040 bis 03:34 (Zähler 93'900) · Nachfluss ≈ 840 bis 08:46 (Zähler +26'100) · danach ≈ 87 ohne Zähler · Tabelle gegen Zähler 120'000 um 08:46: -98 %"
                           " · 18 % ohne Ergebnis (cj_perpetual, cj_trending_import) → dropship/_CJ_PERPETUAL_AUS", ("Live: Zeile mit Meldung, Total und Sweep-Seiten", live["zeile"][1]))
    ok(live["ohne_perp"][1] == "CJ-PUNKTE: ≈ 1'617 von 2×Total 180'000 · cj_sku_import 36 % · cj_versand_ch_sichtbar 27 % · cj_category_fill 23 % · cj_ausgelistet_sichtbar 6 %"
                               " · Topf ≈ 690 bis 03:34 (Zähler 93'900) · Nachfluss ≈ 840 bis 08:46 (Zähler +26'100) · danach ≈ 87 ohne Zähler · Tabelle gegen Zähler 120'000 um 08:46: -99 %", ("Live: ohne cj_perp.log keine Warnung", live["ohne_perp"][1]))
    ok(live["ohne_meldung"][1] == "CJ-PUNKTE: ≈ 1'617 von 2×Total 180'000 · cj_sku_import 36 % · cj_versand_ch_sichtbar 27 % · cj_category_fill 23 % · cj_ausgelistet_sichtbar 6 % · Topf ≈ 1'617 (noch keine Meldung 16900500 heute)",
       ("Live: ohne Meldung heute (die von gestern zählt nicht)", live["ohne_meldung"][1]))
    ok(live["ohne_takt"][1] == "CJ-PUNKTE: kein Takt-Protokoll heute", ("Live: ohne Takt-Protokoll von heute (das von gestern zählt nicht)", live["ohne_takt"][1]))
    bl = live["bericht"][1].split("\n")
    ok(bl[0] == f"CJ-PUNKTE-BERICHT {heute} (UTC) · Gewicht cj_versand_ch_sichtbar 6,67 je kurzem Aufruf (Sonde 0 + Abfrage 10 + Fracht 10 je Handle ÷ 3 Aufrufe), Wartschleifen-Sonden (Abstand ≥ 14 s) 0"
       and bl[1] == "Kapazität 2×Total 180'000 = Topf 90'000 + Nachfluss 90'000/Tag (62,5/min) · Zähler Used today 120'000 um 08:46 = 67 % der Kapazität"
       and bl[2] == "Hinweis: 1 Meldung(en) 16900500 undatierbar (cj_runner.log 1) — Log ohne datierten Marker, zählt weder für den Schnitt noch für den Zähler", ("Live: --bericht, Kopf", bl[:3]))
    ok([x for x in bl if x[:1] != " "][3:] == ["Topf 00:00–03:34: 76 Aufrufe, Tabelle ≈ 1'040, Zähler 93'900 am Schnitt", "Nachfluss 03:34–08:46: 53 Aufrufe, Tabelle ≈ 840, Zähler +26'100 (Tabelle ×0,0)",
                                              "danach 08:46–09:00: 3 Aufrufe, Tabelle ≈ 87, noch ohne Zähler"], ("Live: --bericht, Blöcke", [x for x in bl if x[:1] != " "][3:]))
    ok([x.strip() for x in bl if "Sweep:" in x] == ["Sweep: 60 kurze Aufrufe ÷ 3 ≈ 20 Handles × 20 = 400 Punkte · Wartschleifen-Sonden (Abstand ≥ 14 s): 1 Aufrufe, 0 Punkte",
                                                    "Sweep: 6 kurze Aufrufe ÷ 3 ≈ 2 Handles × 20 = 40 Punkte = 0 % des Zähler-Zuwachses · Wartschleifen-Sonden (Abstand ≥ 14 s): 5 Aufrufe, 0 Punkte"], ("Live: --bericht, Sweep", [x.strip() for x in bl if "Sweep:" in x]))


def main(argv=None):
    """Kommandozeile — so ruft sie der Aufseher auf (ohne Argument: die Zeile) bzw. ein Mensch (--bericht, --test). Rückgabe = Exit-Code (immer 0: eine Messzeile bricht nie etwas ab)."""
    argv = sys.argv[1:] if argv is None else argv
    if "--test" in argv:
        test()
        return 0
    if "--test-live" in argv:
        ok, sicher, n_ok = _pruefer()
        test_live(ok, sicher)
        print(f"Selbsttest Live-Weg {n_ok[0]}/{n_ok[0]}")
        return 0
    tag = time.strftime("%Y-%m-%d", time.gmtime())
    try:
        zl = open(takt_pfad(tag), errors="replace").readlines()
    except OSError:
        print("CJ-PUNKTE: kein Takt-Protokoll heute")
        return 0
    if "--bericht" in argv:  # MUT cli_bericht
        print(bericht(zl, tag, total_lesen(), sweeps_heute(tag=tag)))  # MUT cli_bericht_args
        return 0
    print(zeile_heute(zl, tag, total_lesen(), sweeps_heute(tag=tag)))  # MUT cli_zeile_args
    return 0


if __name__ == "__main__":
    sys.exit(main())
