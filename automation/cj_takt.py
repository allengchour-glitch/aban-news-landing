"""cj_takt.py — EIN Takt für ALLE CJ-Verbraucher (21.09.2026, «schneller automation»).

Gemessen: acht CJ-Aufrufe hintereinander OHNE Takt → jeder zweite 1600200 (QPS), obwohl kein
anderer Prozess lief; die Helfer antworten darauf mit 8/16/24 s Strafschlaf. So kostete der
Varianten-Wächter ~12 s je Produkt, obwohl CJ selbst in 0,6 s antwortet. Zweite Messung: ein
EINZELNER Prozess mit 1,05 s Start-zu-Start wird noch in 1 von 6 Fällen gedrosselt, mit 2,1 s
nie — CJ zählt offenbar ab ANTWORT-ENDE. Deshalb misst diese Uhr Ende-zu-Start.

Dritte Messung (Python 0/8, Node 8/8 gedrosselt): wer sich am Start-Stempel einreiht, kommt
0,4 s nach dem ENDE des anderen dran. Darum RESERVIERTE Startzeiten: `takt()` holt unter der
Sperre den nächsten freien Startpunkt (letzter reservierter Start + ABSTAND), trägt ihn ein,
gibt die Sperre frei und schläft bis dahin. Der Abstand ist Start-zu-Start und enthält die
Antwortdauer (~0,6 s) — 1,8 s lässt ≥0,9 s Ruhe zwischen Antwort-Ende und nächstem Start.
`frei()` bleibt als Aufrufkompatibilität, tut nichts mehr.
Sperre: atomares mkdir (dasselbe Protokoll wie cj_takt.mjs, damit Python- und Node-Prozesse
EINE Uhr teilen); eine Sperre älter als 5 s gilt als Leiche. Kein Prozess kann sie dauerhaft
blockieren.
"""
import os, time

LOCKDIR = "/tmp/cj_takt.lockdir"
STEMPEL = "/tmp/cj_takt.stempel"        # naechster reservierter Start (Epoche, s)
ABSTAND = float(os.environ.get("CJ_TAKT_S", "1.8"))


def _sperren():
    while True:
        try:
            os.mkdir(LOCKDIR); return
        except FileExistsError:
            try:
                if time.time() - os.stat(LOCKDIR).st_mtime > 5:
                    os.rmdir(LOCKDIR); continue
            except FileNotFoundError:
                continue
            time.sleep(0.02)


def _frei_sperre():
    try: os.rmdir(LOCKDIR)
    except FileNotFoundError: pass


def _lesen():
    try:
        return float(open(STEMPEL).read().split()[0])
    except Exception:
        return 0.0


# 24.09.2026 VORRANG: Seit 16:00 (Budget-Reset) machten der Reel-Motor 196 und der Bewertungs-Nachholer 158 CJ-Aufrufe,
# der Kosten-Nachtrag 0 — und 13'018 aktive CJ-Produkte haben keinen EK (Preis-Verlustschutz blind). Solange ein
# VORRANG-Skript arbeitet (es frischt /tmp/cj_vorrang bei jedem Aufruf auf), warten alle anderen — ausser den
# Bestell-/Zahlungs-/Versandwaechtern (Kundinnen zuerst). Eine Vorrang-Datei aelter als 120 s zaehlt nicht (Leiche);
# niemand wartet laenger als VORRANG_MAX_S (Standard 90 min).
VORRANG_DATEI = "/tmp/cj_vorrang"
# 07.10.2026 (Plan Tag 8 «≥ 50 Produktvideos»): GEMESSEN im Vorrang-Fenster 00:00–01:30 — 06.10. 763 CJ-Aufrufe, davon
# cj_category_fill 377 / cj_perpetual 42 / cj_sku_import 23 (Grind ausserhalb der pausierten Runner 2–5), der Video-Nachtrag
# meldete sofort «Tagesbudget erschöpft» (0 Videos); 05.10. 27 Videos, 07.10. 17 (Ziel 250). Jetzt Vorrang wie der Kosten-Nachtrag.
VORRANG_SKRIPTE = ("cj_kosten_backfill", "cj_video_backfill", "auswahl_fehlt_messen", "auswahl_nachruesten",
                   "masstabelle_probe", "variantenbild_galerie")   # 31.12.2026: Bild je Ausführung (einmalig ~3'300 Aufrufe, danach nur Neues) · 09.10.2026: Masstabellen-Stichprobe (40 Abrufe/Tag, nur lesen)
# 08.10.2026 (Betreiber «rot oder pink auswahl, checke das auch bei anderen produkten»): 5'511 Produkte versprechen im Text eine
# Auswahl, die es nicht gibt; die Messung braucht je Produkt EINE CJ-Anfrage und lief am 08.10. um 18:40 UTC ins leere
# Tagesbudget (die Runner hatten es verbraucht). Kundenschutz vor Neuimport — begrenzter Job (~5'300 Aufrufe einmalig,
# danach nur Neuzugänge).
# 27.09.2026 (#1019): cj_ausgelistet_sichtbar schützt Bestellungen (ausgelistete, aber beworbene Ware) — wartete hinter
# dem Kosten-Nachtrag (Vorrang, bis 90 min) und kam nie an die Reihe. ≤ ~700 Aufrufe/Tag.
# 28.09.2026: cj_ersatz_suche (Einzelsuche für besuchte, nicht lieferbare Seiten, wenige Aufrufe).
# 07.10.2026: besuchte_seiten_lieferbar (Seiten mit Besuchern auf Lieferbarkeit) ist Kundenschutz wie cj_ausgelistet.
# 10.10.2026: mobilfunk_netz (Geräte nur 2G/3G funken in der Schweiz nicht — 2G aus seit 01/2023, Kinderuhren mit SOS) ist
# Kundenschutz wie cj_ausgelistet; einmalig ~150 Aufrufe, danach nur Neuimporte.
# 30.11.2026: eu_lager_de_messen (einmalige Lesemessung CJ-Bestand DE + Fracht DE→CH für 25 Artikel, ~75 Aufrufe; Kundenschutz wegen Lieferversprechen).
# 30.11.2026: paket_waechter (Sendungen NACH dem Versand: Stillstand/Frist, höchstens 12 Abfragen je 12 h, nur lesen) ist Kundenschutz wie
# versand_stillstand — gemessen: hinter dem Kosten-Nachtrag (Vorrang) und der Global-Bremse kam er nie an die Reihe (Lauf hing 10 min im Warten).
# 30.11.2026: cj_dispute_wache (liest die Dispute-Liste, ein Aufruf je Lauf, nur lesen) ist Kundenschutz — sonst hängt sie hinter dem Vorrang.
IMMER_FREI = ("cj_fulfill", "cj_order", "cj_zahlung", "cj_autozahlung", "versand_stillstand", "paket_waechter", "eu_lager_de", "bestell", "cj_takt", "cj_ausgelistet", "cj_ersatz",
              "besuchte_seiten", "mobilfunk_netz", "cj_dispute")
VORRANG_MAX_S = float(os.environ.get("VORRANG_MAX_S", "5400"))


# 24.09.2026 GLOBALER VORRANG: Server (luxe-waechter) und Cloud-Container teilen EIN CJ-Konto, aber jede Maschine hat
# ihre eigene Taktuhr und /tmp/cj_vorrang — der Server-Video-Indexer leerte den Eimer weiter, während hier der
# Kosten-Nachtrag wartete. dropship/_cj_vorrang_global (im Repo, beide Seiten lesen es nach jedem Merge) trägt ein
# ISO-Enddatum; bis dahin teilen sich alle NICHT-Vorrang-, NICHT-Bestell-Aufrufe je Maschine einen Abstand von
# GLOBAL_ABSTAND_S (siehe unten), niemand blockiert ganz. Der Kosten-Nachtrag löscht die Datei, sobald eine volle Runde nichts fand.
def _repo():
    """⚠️ 05.10.2026: cj_verfuegbarkeit/cj_varianten_wache/cj_versand_ch_guard laufen als /tmp-Spiegelkopie und importieren
    /tmp/cj_takt.py — dirname(dirname(__file__)) ist dann «/», der globale Vorrang in «/dropship/…» wäre unsichtbar.
    Kandidaten: $REPO, Lage der Datei, Arbeitsverzeichnis, fester Pfad; gültig nur mit dropship/ UND automation/."""
    hier = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for k in (os.environ.get("REPO"), hier, os.getcwd(), "/home/user/aban-news-landing"):
        if k and os.path.isdir(os.path.join(k, "dropship")) and os.path.isdir(os.path.join(k, "automation")):
            return k
    return hier


GLOBAL_DATEI = os.path.join(_repo(), "dropship", "_cj_vorrang_global")
GLOBAL_ABSTAND_S = float(os.environ.get("GLOBAL_ABSTAND_S", "180"))
GLOBAL_UHR = "/tmp/cj_bremse_letzter"
# 24.09.2026 18:40 GEMESSEN: usedToday 107'890 (16:51) → 112'620 (18:40) = ~43 Punkte/min Nachfluss, nicht 165. Beide
# Maschinen zusammen machten ~300 Aufrufe/h (Takt-Berichte dropship/_cj_takt_*.json) — alles sichtbar, nur zu viel.
# 30 s Schlaf je Aufruf liess den Server-Reel-Motor trotzdem 54 Aufrufe/h machen (Obergrenze 120/h). Jetzt ein
# gemeinsamer ABSTAND je Maschine: höchstens ein nicht dringender Aufruf alle GLOBAL_ABSTAND_S (180 s → 20/h je Maschine).


def _global_bremse():
    try:
        bis = open(GLOBAL_DATEI).read().split()[0]
        import datetime
        if datetime.datetime.fromisoformat(bis.replace("Z", "+00:00")).timestamp() <= time.time():
            return
    except Exception:
        return
    while True:
        try:
            alter = time.time() - os.stat(GLOBAL_UHR).st_mtime
        except FileNotFoundError:
            alter = GLOBAL_ABSTAND_S
        if alter >= GLOBAL_ABSTAND_S:
            try:
                with open(GLOBAL_UHR, "w") as f:
                    f.write(_skript())
            except Exception:
                pass
            return
        time.sleep(min(GLOBAL_ABSTAND_S - alter, 30) + 0.1)


def _skript():
    import sys
    return os.path.basename(sys.argv[0] or "?") or "?"


def _vorrang_warten():
    name = _skript()
    if any(name.startswith(v) for v in VORRANG_SKRIPTE):
        try:
            with open(VORRANG_DATEI, "w") as f:
                f.write(name)
        except Exception:
            pass
        return
    if any(name.startswith(v) for v in IMMER_FREI):
        return
    if _reserve_vorrang_frei(name):  # MUT vorrang_pflicht
        return
    _global_bremse()
    ende = time.time() + VORRANG_MAX_S
    while time.time() < ende:
        try:
            if time.time() - os.stat(VORRANG_DATEI).st_mtime > 120:
                return
        except FileNotFoundError:
            return
        time.sleep(10)


# 21.12.2026 CJ-RESERVE (Betreiber «cj produkten lager sync?»; Regel data/cj_punkte_regel.json, Logik cj_punkte_reserve.py, Bericht
# dropship/CJ-LAGER-RESERVE-2112.md): der Import leerte den CJ-Topf jeden Morgen, danach standen Bestellungen und die #1019-Nachprüfung bis
# Mitternacht ohne Punkte da. Jetzt ziehen Bestellungen immer, Pflichtprüfungen bis zum Boden (500), Import/Nachträge/Sweeps nur über der
# Reserve (12'000); solange «aktiv»: false in der Regeldatei steht, wird nur GEZÄHLT (Schattenlauf). Jeder Fehler dort (auch eine fehlende
# oder unlesbare Datei) verhindert NIE einen CJ-Aufruf: der Takt läuft dann wie vor dem 21.12., eine Zeile geht nach /tmp/cj_reserve_fehler.log
# (höchstens eine je Minute und Prozess; Ampel «CJ-RESERVE: ⚠️»). Dieselbe Stelle steht in cj_takt.mjs.
# Nachtrag 21.12. abends (Prüfer-Befund): takt() fragt ERST die Reserve, DANN den alten Vorrang — sonst setzte ein Vorrang-Skript (Import-Klasse)
# /tmp/cj_vorrang bzw. eine Bremsuhr und wartete danach in der Reserve, während die Lagerprüfungen ausserhalb IMMER_FREI bis zu 90 min hinter
# ihm standen. Bei SCHARFER Regel überspringen Bestellung und Pflicht den alten Vorrang samt Global-Bremse (_reserve_vorrang_frei), im Schatten nicht.
_RESERVE = []
_RESERVE_FEHLER = [0.0]
NACH_VORRANG_S = 5.0     # hielt der alte Vorrang (Warteschleife, Global-Bremse) länger auf, ist der Reserve-Entscheid alt → noch einmal fragen
RESERVE_NEU_FRAGEN = ("ueber", "unbekannt-pflicht", "freigegeben")   # nur nach einem «frei»: ein Schatten-Aufruf ist schon gezählt, Bestellung/«aus» fragen nie


def _reserve_modul():
    """Lädt cj_punkte_reserve.py EINMAL je Prozess: neben dieser Datei (auch neben der /tmp-Spiegelkopie), sonst aus dem Repo."""
    if _RESERVE:
        return _RESERVE[0]
    _RESERVE.append(None)                    # ein Versuch je Prozess: eine kaputte Datei erzeugt keinen Fehlersturm
    import importlib.util
    import sys
    for d in (os.path.dirname(os.path.abspath(__file__)), os.path.join(_repo(), "automation")):
        p = os.path.join(d, "cj_punkte_reserve.py")
        if os.path.exists(p):
            spec = importlib.util.spec_from_file_location("cj_punkte_reserve", p)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            sys.modules.setdefault("cj_punkte_reserve", mod)
            _RESERVE[0] = mod
            return mod
    raise FileNotFoundError("cj_punkte_reserve.py fehlt")


def _reserve_warten():
    """→ Grund aus cj_punkte_reserve.warten() («ueber», «bestellung», «schatten-reserve», …) oder None (Modul fehlt oder wirft)."""
    try:
        mod = _reserve_modul()
        if mod is not None:
            return mod.warten(_skript())
    except Exception as _e:  # MUT haken_try
        if time.time() - _RESERVE_FEHLER[0] >= 60:
            _RESERVE_FEHLER[0] = time.time()
            try:
                with open("/tmp/cj_reserve_fehler.log", "a") as f:
                    f.write(f"{int(time.time())}\t{_skript()}\t{os.getpid()}\t{type(_e).__name__}: {' '.join(str(_e).split())[:160]}\n")
            except Exception:
                pass
    return None


def _reserve_vorrang_frei(name):
    """True = dieses Skript überspringt den alten Vorrang samt Global-Bremse (nur bei SCHARFER Reserve, nur Bestellung/Pflicht; Regel in
    cj_punkte_reserve.vorrang_frei). Schatten, «aus», fehlendes oder kaputtes Modul, unlesbare Regel → False: Takt wie vor dem 21.12."""
    try:
        mod = _reserve_modul()
        return bool(mod is not None and mod.vorrang_frei(name))
    except Exception:  # MUT vorrang_try
        return False


def takt(abstand=None):
    """Reserviert den naechsten freien Startpunkt und blockiert bis dahin (Start-zu-Start ABSTAND). Reihenfolge (21.12.): erst die Reserve,
    dann der alte Vorrang samt Global-Bremse — wer in der Reserve wartet, setzt keine Vorrang-Datei und keine Bremsuhr. Hat der alte Vorrang
    danach länger als NACH_VORRANG_S aufgehalten (bis zu 90 min), ist der Entscheid alt: die Reserve wird noch einmal gefragt (ohne zweite
    Vorrang-Runde), damit kein Import-Aufruf mit einem Stand von vorhin durchgeht."""
    grund = _reserve_warten()  # MUT haken_ruf
    t0 = time.monotonic()
    _vorrang_warten()
    if time.monotonic() - t0 >= NACH_VORRANG_S and grund in RESERVE_NEU_FRAGEN:  # MUT nach_vorrang
        _reserve_warten()
    abstand = ABSTAND if abstand is None else abstand
    _sperren()
    try:
        start = max(time.time(), _lesen() + abstand)
        with open(STEMPEL, "w") as f:
            f.write(f"{start:.3f}")
    finally:
        _frei_sperre()
    _protokoll(start)
    warte = start - time.time()
    if warte > 0:
        time.sleep(warte)


def _protokoll(start):
    """24.09.2026: WER verbraucht das CJ-Tagesbudget? Je Aufruf eine Zeile (Epoche, Skript) in
    /tmp/cj_takt_<Datum>.log — sonst ist «der Kosten-Nachtrag bekommt nur 500 Produkte/Tag» nicht zu
    klären (30 Verbraucher, ein Budget). Fehler hier dürfen den Aufruf nie stören."""
    try:
        import sys
        name = os.path.basename(sys.argv[0] or "?") or "?"
        with open(time.strftime("/tmp/cj_takt_%Y-%m-%d.log", time.gmtime(start)), "a") as f:
            f.write(f"{int(start)}\t{name}\n")
    except Exception:
        pass


def frei():
    """Kompatibilitaet: frueher Ende-Stempel, seit der dritten Messung ohne Wirkung."""
    return None


if __name__ == "__main__":
    n = int(os.environ.get("N", "5")); t = []
    for _ in range(n):
        takt(); t.append(time.time())
    d = [round(b - a, 3) for a, b in zip(t, t[1:])]
    print("Start-Abstaende:", d, "| ok" if all(x >= ABSTAND - 0.02 for x in d) else "| ZU DICHT")
