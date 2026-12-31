#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cj_punkte_reserve.py — CJ-Punkte-Reserve im gemeinsamen Takt (21.12.2026, Betreiber «cj produkten lager sync?»).

ANLASS (gemessen 14.–21.12.2026, Bericht dropship/CJ-LAGER-RESERVE-2112.md): Der Lagerbestand selbst wird abgeglichen
(cj_lager_abgleich über Zusatzkonto 2, Median 0,6 Tage). Eng ist das HAUPTKONTO, an dem Bestellungen, die #1019-Nachprüfung
(cj_ausgelistet_sichtbar) und der Import hängen: der Import (4 Grind-Runner + Nachträge, bis ~29'500 Punkte/h bei 3'483/h
Nachfluss) leert den Topf an 8 von 8 Tagen zwischen 05:35 und 17:04 UTC, danach steht der Eimer im Mittel 12,9 h/Tag auf null;
Stufe A der Nachprüfung (1'152 sichtbare Produkte) wurde seit 17.12. 05:02 UTC nicht mehr fertig. Niemand hielt etwas zurück —
der Strafschlaf der Runner greift erst NACH «Insufficient API points».

REGEL (data/cj_punkte_regel.json — EINE Datei, gelesen von dieser Datei und von cj_punkte_reserve.mjs):
  bestellung  zieht immer (keine Sonde, kein Warten)
  pflicht     zieht, solange Rest > boden_pflicht (500); bei unbekanntem Stand zieht sie trotzdem
  import      zieht, solange Rest > reserve_import (12'000); ab import_rampe_ab_uhr_utc (23 UTC) genügt Rest > boden_import_rampe
              (2'500 — eigener Boden über dem Bestell-Boden, Prüfer 21.12.), dafür gilt ein Stand dort nur stand_gueltig_rampe_s
              (120 s statt 300 s); bei unbekanntem Stand WARTET der Import (fail-safe)
  Ein Skriptname in keiner Liste gilt als pflicht, nie als import. CJ_KLASSE=bestellung|pflicht|import überschreibt.
EINGEBAUT an EINER Stelle: cj_takt.py takt() und cj_takt.mjs takt() rufen warten(<Skriptname>) VOR der alten Vorrang-Wartezeit
(Prüfer 21.12.: wer in der Reserve wartet, setzt weder /tmp/cj_vorrang noch eine Anteil- oder Bremsuhr), umschlossen von
try/except — ein Fehler HIER verhindert nie einen CJ-Aufruf (der Takt läuft dann wie vor dem 21.12., Zeile in
/tmp/cj_reserve_fehler.log, Ampel ⚠️). Eine unlesbare Regeldatei zählt als solcher Fehler. Bei SCHARFER Regel überspringen
Bestellung und Pflicht den alten Vorrang samt Global-Bremse (vorrang_frei(); die Vorrang-Skripte sind Import-Klasse).
SCHALTER in der Regeldatei: «aktiv»: false = SCHATTENLAUF (Sonde misst, Ampel zählt «hätte gewartet», gebremst wird nichts — nur
die Sonde selbst, ≤ 1/min, belegt einen Takt-Platz und hält den Prozess auf, der sie auslöst; Bestellungen lösen nie eine aus);
true = Import/Pflicht warten unter ihrer Schwelle (je warte_takt_s neu geprüft — auch die Regeldatei, ein Zurückschalten gibt
wartende Prozesse sofort frei —, eine Zeile alle warte_meldung_s auf stderr). «aus»: true = Reserve ganz aus (keine Sonde).
STAND: pointsInfo.remaining aus der Gratis-Sonde product/productComments (0 Punkte, Lehre 28.08.), höchstens EINE Sonde je
stand_frisch_s (60 s) für alle Prozesse der Maschine (Sperre + Versuchsmarke), mit eigenem reservierten Takt-Platz, im
Takt-Protokoll als «cj_takt_sonde» (Präfix cj_takt = 0 Punkte in cj_punkte_anteil.PREISE). Ein Stand gilt höchstens
stand_gueltig_s (300 s) und nie über den UTC-Tageswechsel (00:00 UTC setzt CJ den Topf auf Total zurück). Jede Sonde schreibt
eine Zeile nach /tmp/cj_punkte_verlauf_<Tag>.tsv (Rest/Used/Total je Minute — damit lässt sich auch der «Dunkelverbrauch»
zeitlich orten). Token NUR aus den Hauptkonto-Dateien (/tmp/cj_token_shared.txt → /tmp/_cjtok → /tmp/cj_token.json), nie aus
der Umgebung (dort kann ein Zusatzkonto-Token stehen); der Token geht über eine 0600-Kopfdatei an curl, nicht über argv.

  python3 automation/cj_punkte_reserve.py --zeile          Ampelzeile «CJ-RESERVE: …» (Aufseher; nur lesen, kein Netz)
  python3 automation/cj_punkte_reserve.py --sonde          eine Sonde, falls fällig (sonst nur den Stand zeigen); 0 Punkte
  python3 automation/cj_punkte_reserve.py --scharf-pruefen Vorbedingungen fürs Scharfschalten (Exit 0 = BEREIT): kein Langläufer mit
                                                           altem Takt im Speicher, /tmp-Spiegel aktuell, Sonde nicht blind, 0 Haken-Fehler
  python3 automation/cj_punkte_reserve.py --scharf-schalten  setzt «aktiv»: true + «aktiv_seit» in der Regeldatei — NUR wenn --scharf-pruefen
                                                           BEREIT sagt (sonst Exit 1, nichts geändert); atomar, das Format der Datei bleibt
  python3 automation/cj_punkte_reserve.py --schatten-schalten  zurück auf «aktiv»: false (immer erlaubt; wartende Prozesse sind in ≤ 30 s frei)
  python3 automation/cj_punkte_reserve.py --klasse NAME    Klasse und Entscheidung JETZT für einen Skriptnamen (nur lesen)
  python3 automation/cj_punkte_reserve.py --tage 8         Tagesbericht für die Nachmessung (Sonden, Rest am Boden, Takt je Klasse,
                                                           «hätte gewartet», Wartezeit, #1019-Pausen, Haken-Fehler; nur lesen)
  python3 automation/cj_punkte_reserve.py --selbsttest     hermetisch: Wegwerf-Ordner, Attrappen-Sonde, Kopien von cj_takt.py und
                                                           cj_takt.mjs an einem anderen Pfad, Gleichlauf mit cj_punkte_reserve.mjs
  python3 automation/cj_punkte_reserve.py --mutation       Mutationsprobe: je Schutzbedingung eine Kopie ohne sie — der Selbsttest
                                                           MUSS rot werden; die unveränderte Kopie an einem anderen Pfad MUSS grün sein
RÜCKBAU: «aktiv»: false (Schatten) bzw. «aus»: true in der Regeldatei. Ganz: automation/cj_takt.py und cj_takt.mjs aus
*.vor-reserve-2112 zurückkopieren, dann diese Datei, cj_punkte_reserve.mjs, data/cj_punkte_regel.json, die Zeile CJ-RESERVE in
automation/engine_keepalive.sh und die CJ-RESERVE-Einträge in tools/taegliche_pruefungen.py entfernen.
"""
import atexit
import json
import os
import re
import subprocess
import sys
import time

KLASSEN = ("bestellung", "pflicht", "import")
SONDE_NAME = "cj_takt_sonde"           # Name im Takt-Protokoll (Präfix cj_takt → 0 Punkte in cj_punkte_anteil.py)
SONDE_URL = ("https://developers.cjdropshipping.com/api2.0/v1/product/productComments"  # MUT sonde_url
             "?pid=2064920992690323457&pageNum=1&pageSize=1")
TOKEN_DATEIEN = ("cj_token_shared.txt", "_cjtok", "cj_token.json")   # Hauptkonto (wie cj_versand_ch_guard._cj_token)
STAND = "cj_punkte_stand.json"
VERSUCH = "cj_punkte_sonde_versuch.json"
SONDE_SPERRE = "cj_punkte_sonde.lockdir"
FEHLER_LOG = "cj_reserve_fehler.log"   # schreibt der Haken in cj_takt.py / cj_takt.mjs
ZAHLEN = ("reserve_import", "boden_pflicht", "boden_import_rampe", "import_rampe_ab_uhr_utc", "stand_frisch_s", "stand_gueltig_s",
          "stand_gueltig_rampe_s", "warte_takt_s", "warte_meldung_s")
MINDEST = {"stand_frisch_s": 30, "warte_takt_s": 1}   # Prüfer 21.12.: 0 hiesse Sonde bei jedem Takt-Aufruf bzw. Warteschleife ohne Pause
INTERPRETER = ("python3", "python", "node")          # Langläufer-Suche: nur diese Programme tragen ein CJ-Skript in argv
HIER = os.path.dirname(os.path.abspath(__file__))


# ── Pfade ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _basis():
    """Ordner aller Laufzeitdateien (Stand, Sonde, Verlauf, Ereignisse, Takt-Platz der Sonde). Nur Tests setzen CJ_RESERVE_TMP."""
    return os.environ.get("CJ_RESERVE_TMP") or "/tmp"


def _pfad(name):
    return os.path.join(_basis(), name)


def _repo():
    """Wie cj_takt._repo(): die /tmp-Spiegelkopie dieser Datei muss die Regeldatei im Repo finden."""
    for k in (os.environ.get("REPO"), os.path.dirname(HIER), os.getcwd(), "/home/user/aban-news-landing"):
        if k and os.path.isdir(os.path.join(k, "dropship")) and os.path.isdir(os.path.join(k, "automation")):
            return k
    return os.path.dirname(HIER)


def regel_pfad():
    return os.environ.get("CJ_RESERVE_REGEL") or os.path.join(_repo(), "data", "cj_punkte_regel.json")


def _tag(ep):
    return time.strftime("%Y-%m-%d", time.gmtime(ep))


def _hm(ep):
    return time.strftime("%H:%M", time.gmtime(ep))


def _z(n):
    return "?" if n is None else f"{int(n):,}".replace(",", "'")


def _json_lesen(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _json_schreiben(p, d):
    tmp = f"{p}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    os.replace(tmp, p)


# ── Regel ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
_CACHE = {}


def regel_pruefen(r):
    """Unvollständige Regel = Ausnahme (der Takt-Haken fängt sie: Takt wie bisher, Ampel ⚠️)."""
    if not isinstance(r, dict):
        raise ValueError("Regel ist kein Objekt")
    for k in ZAHLEN:
        v = r.get(k)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0:
            raise ValueError(f"Regel: {k} fehlt oder ist ungültig")
    if not 0 <= r["import_rampe_ab_uhr_utc"] <= 24:
        raise ValueError("Regel: import_rampe_ab_uhr_utc ausserhalb 0–24")
    if r["boden_pflicht"] > r["reserve_import"]:
        raise ValueError("Regel: boden_pflicht über reserve_import")
    if not r["boden_pflicht"] <= r["boden_import_rampe"] <= r["reserve_import"]:  # MUT regel_rampe_boden
        raise ValueError("Regel: boden_import_rampe ausserhalb boden_pflicht … reserve_import")
    for k, mindest in MINDEST.items():
        if r[k] < mindest:  # MUT regel_mindest
            raise ValueError(f"Regel: {k} unter {mindest} s")
    if not r["stand_frisch_s"] <= r["stand_gueltig_rampe_s"] <= r["stand_gueltig_s"]:  # MUT regel_gueltig
        raise ValueError("Regel: stand_frisch_s ≤ stand_gueltig_rampe_s ≤ stand_gueltig_s verletzt (ein frischer Stand wäre schon ungültig)")
    if not isinstance(r.get("aktiv"), bool):
        raise ValueError("Regel: aktiv muss true oder false sein")
    kl = r.get("klassen")
    if not isinstance(kl, dict) or any(not isinstance(kl.get(k), list) for k in KLASSEN):
        raise ValueError("Regel: klassen bestellung/pflicht/import fehlen")
    if any(not isinstance(p, str) or not p for k in KLASSEN for p in kl[k]):
        raise ValueError("Regel: leerer Klassen-Eintrag (träfe jeden Namen)")
    return r


def regel_lesen(pfad=None):
    p = pfad or regel_pfad()
    st = os.stat(p)
    schluessel = (p, st.st_mtime_ns, st.st_size)
    if _CACHE.get("schluessel") == schluessel:
        return _CACHE["regel"]
    with open(p, encoding="utf-8") as f:
        r = regel_pruefen(json.load(f))
    _CACHE.update(schluessel=schluessel, regel=r)
    return r


# ── Entscheidung (dieselbe Logik in cj_punkte_reserve.mjs; Gleichlauf prüft der Selbsttest) ─────────────────────────────────
def klasse(name, regel, umgebung=None):
    umgebung = os.environ if umgebung is None else umgebung
    k = (umgebung.get("CJ_KLASSE") or "").strip()
    if k in KLASSEN:
        return k
    name = os.path.basename(name or "")
    for kl in KLASSEN:
        if any(name.startswith(p) for p in regel["klassen"][kl]):
            return kl
    return "pflicht"  # MUT unbekannt_pflicht


def rest_aus_stand(stand, jetzt, regel, gueltig=None):
    """Rest-Punkte oder None (unbekannt): fehlt/kaputt, anderer UTC-Tag, älter als «gueltig» (Vorgabe stand_gueltig_s), aus der Zukunft."""
    gueltig = regel["stand_gueltig_s"] if gueltig is None else gueltig
    if not isinstance(stand, dict):
        return None
    try:
        zeit = float(stand["zeit"])
        rest = int(stand["rest"])
    except (KeyError, TypeError, ValueError):
        return None
    if _tag(zeit) != _tag(jetzt):  # MUT tageswechsel
        return None
    alter = jetzt - zeit
    if alter < -60 or alter > gueltig:  # MUT stand_alter
        return None
    return rest


def in_rampe(jetzt, regel):
    """Letzte Stunde(n) vor dem Reset 00:00 UTC: der Import darf den Rest bis boden_import_rampe verbrauchen (sonst verfiele er)."""
    return time.gmtime(jetzt).tm_hour >= regel["import_rampe_ab_uhr_utc"]  # MUT rampe


def schwelle(kl, jetzt, regel):
    if kl == "pflicht":
        return regel["boden_pflicht"]  # MUT boden_pflicht
    if in_rampe(jetzt, regel):
        return regel["boden_import_rampe"]  # MUT rampe_boden
    return regel["reserve_import"]


def entscheid(kl, stand, jetzt, regel):
    """→ (frei, grund, rest, schwelle). frei=False heisst: unter der Schwelle (oder Stand unbekannt beim Import)."""
    if kl == "bestellung":
        return True, "bestellung", None, None  # MUT bestellung_frei
    s = schwelle(kl, jetzt, regel)
    # Prüfer 21.12.: in der Rampe liegt die Import-Schwelle nur 2'000 Punkte über dem Bestell-Boden — ein Stand darf dort nicht 300 s alt sein
    # (blinde Sonde: gemessen bis ~490 Punkte/min Import → 2'460 in 5 min); nach stand_gueltig_rampe_s gilt er für den Import als unbekannt.
    gueltig = regel["stand_gueltig_rampe_s"] if kl == "import" and in_rampe(jetzt, regel) else None  # MUT rampe_gueltig
    rest = rest_aus_stand(stand, jetzt, regel, gueltig)
    if rest is None:
        if kl == "pflicht":
            return True, "unbekannt-pflicht", None, s  # MUT pflicht_unbekannt
        return False, "unbekannt", None, s  # MUT unbekannt_import
    if rest > s:  # MUT reserve
        return True, "ueber", rest, s
    return False, "reserve", rest, s


def vorrang_frei(name, regel=None, umgebung=None):
    """Für cj_takt._vorrang_warten() / vorrangWarten(): True = dieses Skript überspringt den alten Vorrang (Kosten-/Video-Nachtrag,
    Auswahl-Messung, Masstabelle) samt Global-Bremse. Prüfer 21.12.: die Vorrang-Skripte sind Import-Klasse — bei SCHARFER Regel dürfen
    sie Pflicht (Lagerprüfungen, unbekannte Skripte) und Bestellung nicht mehr bis zu 90 min aufhalten. Schatten, «aus», GitHub Actions
    → False (Takt wie vor dem 21.12.); einen Fehler fängt der Aufrufer (ebenfalls False)."""
    umgebung = os.environ if umgebung is None else umgebung
    if umgebung.get("GITHUB_ACTIONS") == "true":
        return False
    regel = regel if regel is not None else regel_lesen()
    if regel.get("aus") or not regel.get("aktiv"):  # MUT vorrang_schatten
        return False
    return klasse(name, regel, umgebung) in ("bestellung", "pflicht")  # MUT vorrang_klasse


# ── Stand und Sonde ──────────────────────────────────────────────────────────────────────────────────────────────────────
def stand_lesen():
    return _json_lesen(_pfad(STAND))


def stand_frisch(stand, jetzt, regel):
    return rest_aus_stand(stand, jetzt, regel) is not None and jetzt - float(stand["zeit"]) <= regel["stand_frisch_s"]


def sonde_faellig(jetzt, regel):
    """Höchstens eine Sonde (auch eine gescheiterte) je stand_frisch_s für alle Prozesse: Marke = mtime der Versuchsdatei."""
    try:
        return jetzt - os.stat(_pfad(VERSUCH)).st_mtime >= regel["stand_frisch_s"]  # MUT sonde_rate
    except FileNotFoundError:
        return True


def auswerten(d, jetzt, skript):
    """CJ-Antwort → Stand oder None. 16900500 heisst «Topf leer»: Rest aus «Remaining: N», sonst 0 (bekannt, nicht unbekannt)."""
    if not isinstance(d, dict):
        return None
    try:
        code = int(d.get("code") or 0)
    except (TypeError, ValueError):
        code = 0
    pi = d.get("pointsInfo") if isinstance(d.get("pointsInfo"), dict) else {}
    msg = str(d.get("message") or "")
    rest, total, used, quelle = pi.get("remaining"), pi.get("total"), pi.get("usedToday"), "pointsInfo"
    if rest is None:
        m = re.search(r"Remaining:\s*(\d+)", msg)  # MUT sonde_meldung
        if m:
            rest, quelle = int(m.group(1)), "meldung"
        elif code == 16900500:
            rest, quelle = 0, "16900500"
        else:
            return None
    if used is None:
        m = re.search(r"Used today:\s*(\d+)", msg)
        used = int(m.group(1)) if m else None
    try:
        rest = int(rest)
    except (TypeError, ValueError):
        return None
    return {"zeit": round(jetzt, 3), "tag": _tag(jetzt), "rest": rest, "total": total, "used": used, "code": code,
            "quelle": quelle, "skript": skript}


def _token_fehler(d):
    try:
        code = int(d.get("code") or 0)
    except (TypeError, ValueError, AttributeError):
        return False
    return code not in (200, 16900500, 1600200) and "token" in str(d.get("message") or "").lower()


def _token_kette():
    out = []
    for n in TOKEN_DATEIEN:
        try:
            with open(_pfad(n), encoding="utf-8") as f:
                txt = f.read().strip()
        except Exception:
            continue
        if n.endswith(".json"):
            try:
                d = json.loads(txt)
                txt = str(d.get("accessToken") or (d.get("data") or {}).get("accessToken") or "").strip()
            except Exception:
                continue
        if txt and txt not in out:
            out.append(txt)
    return out


def _takt_platz():
    """Reserviert einen Startplatz in DERSELBEN Stempeluhr wie cj_takt.py/.mjs (mkdir-Sperre, Stempeldatei, Abstand CJ_TAKT_S)
    und schreibt «epoche\\tcj_takt_sonde» ins Takt-Protokoll. Kein Aufruf von cj_takt.takt() (keine Rekursion, kein Vorrang)."""
    abstand = float(os.environ.get("CJ_TAKT_S", "1.8"))
    sperre, stempel = _pfad("cj_takt.lockdir"), _pfad("cj_takt.stempel")
    bis = time.time() + 30
    while True:
        try:
            os.mkdir(sperre)
            break
        except FileExistsError:
            try:
                if time.time() - os.stat(sperre).st_mtime > 5:
                    os.rmdir(sperre)
                    continue
            except FileNotFoundError:
                continue
            if time.time() > bis:
                raise TimeoutError("Takt-Sperre seit 30 s belegt")
            time.sleep(0.02)
    try:
        try:
            with open(stempel) as f:
                letzter = float(f.read().split()[0])
        except Exception:
            letzter = 0.0
        start = max(time.time(), letzter + abstand)
        with open(stempel, "w") as f:
            f.write(f"{start:.3f}")
    finally:
        try:
            os.rmdir(sperre)
        except FileNotFoundError:
            pass
    try:
        with open(_pfad(time.strftime("cj_takt_%Y-%m-%d.log", time.gmtime(start))), "a") as f:
            f.write(f"{int(start)}\t{SONDE_NAME}\n")
    except Exception:
        pass
    warte = start - time.time()
    if warte > 0:
        time.sleep(warte)


def _http(token):
    attrappe = os.environ.get("CJ_RESERVE_SONDE_ATTRAPPE")
    if attrappe is not None:                       # nur der Selbsttest setzt das
        if attrappe == "FEHLER":
            raise OSError("Attrappe: keine Antwort")
        return json.loads(attrappe)
    kopf = _pfad(f".cj_reserve_kopf_{os.getpid()}")
    fd = os.open(kopf, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        try:
            os.write(fd, ("CJ-Access-Token: " + token + "\n").encode())
        finally:
            os.close(fd)
        r = subprocess.run(["curl", "-s", "--max-time", "20", "-H", "@" + kopf, SONDE_URL],
                           capture_output=True, text=True, timeout=40)
    finally:
        try:
            os.unlink(kopf)
        except FileNotFoundError:
            pass
    return json.loads(r.stdout or "{}")


def _sperre_holen(p, tot_s):
    try:
        os.mkdir(p)
        return True
    except FileExistsError:
        try:
            if time.time() - os.stat(p).st_mtime > tot_s:
                os.rmdir(p)
                os.mkdir(p)
                return True
        except OSError:
            pass
        return False


def _verlauf(stand):
    try:
        with open(_pfad(f"cj_punkte_verlauf_{stand['tag']}.tsv"), "a", encoding="utf-8") as f:
            f.write("\t".join(str(x) for x in (
                time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(stand["zeit"])), int(stand["zeit"]), stand["rest"],
                stand.get("total"), stand.get("used"), stand.get("code"), stand.get("quelle"), stand.get("skript"))) + "\n")
    except Exception:
        pass


def sonde(skript="?", regel=None, uhr=time.time):
    """EINE Gratis-Sonde, wenn fällig und niemand sonst gerade misst. → neuer Stand oder None (nicht fällig, besetzt, blind).
    uhr = Zeitquelle für Fälligkeit und Stempel (im Betrieb time.time; der Selbsttest verschiebt sie über Mitternacht)."""
    regel = regel or regel_lesen()
    sperre = _pfad(SONDE_SPERRE)
    if not _sperre_holen(sperre, 60):
        return None
    try:
        t = uhr()
        if not sonde_faellig(t, regel):
            return None
        vorher = _json_lesen(_pfad(VERSUCH)) or {}
        _json_schreiben(_pfad(VERSUCH), {"zeit": t, "skript": skript, "ergebnis": "laeuft"})
        attrappe = os.environ.get("CJ_RESERVE_SONDE_ATTRAPPE") is not None
        tokens = ["attrappe"] if attrappe else _token_kette()
        stand, fehler = None, None
        if not tokens:
            fehler = "kein Hauptkonto-Token in " + ", ".join(TOKEN_DATEIEN)
        for tok in tokens[:3]:
            try:
                _takt_platz()
                d = _http(tok)
            except Exception as e:                           # Netz/Zeit: kein anderer Token hilft
                fehler = f"{type(e).__name__}: {str(e)[:80]}"
                break
            stand = auswerten(d, uhr(), skript)
            if stand is not None:
                break
            fehler = f"code {d.get('code') if isinstance(d, dict) else '?'} {str((d or {}).get('message') or '')[:60]}"
            if not _token_fehler(d):
                break
        if stand is not None:
            _json_schreiben(_pfad(STAND), stand)
            _verlauf(stand)
            _json_schreiben(_pfad(VERSUCH), {"zeit": uhr(), "skript": skript, "ergebnis": "ok", "rest": stand["rest"]})
            return stand
        blind = vorher.get("blind_seit") if vorher.get("ergebnis") == "fehler" else None
        _json_schreiben(_pfad(VERSUCH), {"zeit": uhr(), "skript": skript, "ergebnis": "fehler", "fehler": fehler,
                                          "blind_seit": blind or t})
        return None
    finally:
        try:
            os.rmdir(sperre)
        except OSError:
            pass


# ── Ereignisse (Schatten-Zähler, Wartezeiten) ────────────────────────────────────────────────────────────────────────────
_SCHATTEN = {}


def _ereignis(t, name, kl, ereignis, rest, s, extra=""):
    try:
        with open(_pfad(f"cj_reserve_{_tag(t)}.log"), "a", encoding="utf-8") as f:
            f.write(f"{int(t)}\t{name}\t{os.getpid()}\t{kl}\t{ereignis}\t{'' if rest is None else rest}\t"
                    f"{'' if s is None else s}\t{extra}\n")
    except Exception:
        pass


def _schatten(t, name, kl, grund, rest, s):
    """Schattenlauf: «hätte gewartet» je Prozess und Minute zusammengefasst (eine Zeile mit Anzahl statt eine je Aufruf)."""
    schluessel, minute = (name, kl, grund), int(t // 60)
    e = _SCHATTEN.get(schluessel)
    if e and e[0] == minute:
        e[1] += 1
        e[2] = rest
        return
    if e:
        _ereignis(e[0] * 60, name, kl, "haette-" + grund, e[2], e[3], str(e[1]))
    _SCHATTEN[schluessel] = [minute, 1, rest, s]


@atexit.register
def schatten_abschliessen():
    for (name, kl, grund), e in list(_SCHATTEN.items()):
        _ereignis(e[0] * 60, name, kl, "haette-" + grund, e[2], e[3], str(e[1]))
    _SCHATTEN.clear()


def _melden(ausgabe, text):
    if ausgabe is not None:
        ausgabe.append(text)
        return
    try:
        print(text, file=sys.stderr, flush=True)
    except Exception:
        pass


def warten(name, jetzt=time.time, schlafen=time.sleep, ausgabe=None):
    """Haupteingang aus cj_takt.takt(). Rückgabe = Grund (für Tests). Kehrt sofort zurück bei bestellung, «aus», GitHub Actions
    und im Schattenlauf; blockiert nur bei aktiv=true unter der Schwelle (Import auch bei unbekanntem Stand)."""
    if os.environ.get("GITHUB_ACTIONS") == "true":
        return "actions"                       # kein gemeinsamer Stand im Actions-Läufer (siehe Regeldatei «_klassen»)
    name = os.path.basename(name or "?") or "?"
    regel = regel_lesen()
    if regel.get("aus"):
        return "aus"
    kl = klasse(name, regel)
    if kl == "bestellung":
        return "bestellung"  # MUT bestellung_warten
    seit, gemeldet = None, 0.0
    while True:
        t = jetzt()
        stand = stand_lesen()
        if not stand_frisch(stand, t, regel) and sonde_faellig(t, regel):
            neu = sonde(name, regel, uhr=jetzt)
            if neu is not None:
                stand = neu
            t = jetzt()
        frei, grund, rest, s = entscheid(kl, stand, t, regel)
        if frei:
            if seit is not None:
                _ereignis(t, name, kl, "weiter", rest, s, str(int(t - seit)))
                _melden(ausgabe, f"CJ-RESERVE: {name} weiter nach {(t - seit) / 60:.0f} min (Rest {_z(rest)})")
            return grund
        if not regel.get("aktiv"):  # MUT schatten
            if seit is not None:                   # während des Wartens zurückgeschaltet → sofort frei
                _ereignis(t, name, kl, "weiter", rest, s, str(int(t - seit)))
                _melden(ausgabe, f"CJ-RESERVE: {name} freigegeben (Regel auf Schatten) nach {(t - seit) / 60:.0f} min")
                return "freigegeben"
            _schatten(t, name, kl, grund, rest, s)
            return "schatten-" + grund
        if seit is None or t - gemeldet >= regel["warte_meldung_s"]:
            seit = t if seit is None else seit
            gemeldet = t
            _ereignis(t, name, kl, "wartet-" + grund, rest, s, str(int(seit)))
            lage = f"Rest {_z(rest)} ≤ {_z(s)}" if rest is not None else "Punktestand unbekannt (Sonde blind)"
            _melden(ausgabe, f"CJ-RESERVE: {name} ({kl}) wartet seit {_hm(seit)} UTC — {lage}; Bestellungen und Pflichtprüfungen zuerst")
        schlafen(regel["warte_takt_s"])
        regel = regel_lesen()
        if regel.get("aus"):
            _ereignis(jetzt(), name, kl, "weiter", None, None, str(int(jetzt() - seit)))
            return "aus"
        kl = klasse(name, regel)
        if kl == "bestellung":
            return "bestellung"


# ── Ampel ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _ereignisse(tag):
    out = []
    try:
        with open(_pfad(f"cj_reserve_{tag}.log"), encoding="utf-8") as f:
            for z in f:
                t = z.rstrip("\n").split("\t")
                if len(t) < 8:
                    continue
                try:
                    out.append({"t": int(t[0]), "name": t[1], "pid": t[2], "klasse": t[3], "ereignis": t[4],
                                "rest": int(t[5]) if t[5] else None, "schwelle": int(t[6]) if t[6] else None, "extra": t[7]})
                except ValueError:
                    continue
    except FileNotFoundError:
        pass
    return out


def _verlauf_lesen(tag):
    out = []
    try:
        with open(_pfad(f"cj_punkte_verlauf_{tag}.tsv"), encoding="utf-8") as f:
            for z in f:
                t = z.rstrip("\n").split("\t")
                try:
                    out.append((int(t[1]), int(t[2])))
                except (IndexError, ValueError):
                    continue
    except FileNotFoundError:
        pass
    return sorted(out)


def _kern_aufrufe(tag, regel):
    """Aufrufe des Import-Kerns im Takt-Protokoll eines UTC-Tages; None, wenn das Protokoll fehlt."""
    kern = tuple(regel.get("import_kern") or ())
    n = 0
    try:
        with open(_pfad(f"cj_takt_{tag}.log"), encoding="utf-8", errors="replace") as f:
            for z in f:
                t = z.rstrip("\n").split("\t")
                if len(t) == 2 and kern and t[1].startswith(kern):
                    n += 1
    except FileNotFoundError:
        return None
    return n


def _iso_ep(s):
    try:
        import calendar
        return calendar.timegm(time.strptime(str(s).replace("Z", "")[:19], "%Y-%m-%dT%H:%M:%S"))
    except Exception:
        return None


def _nachpruefung():
    p = os.environ.get("CJ_RESERVE_NACHPRUEFUNG") or os.path.join(_repo(), "dropship", "_cj_nachpruefung_stand.json")
    return _json_lesen(p)


def _ampel(t):
    """→ (warnungen, teile) der Ampelzeile. Nur lesen, kein Netz."""
    regel = regel_lesen()
    if regel.get("aus"):
        return [], ["aus («aus»: true in data/cj_punkte_regel.json) — Takt wie vor dem 21.12., keine Sonde"]
    heute, warn, teile = _tag(t), [], []
    aktiv = bool(regel.get("aktiv"))
    seit_ep = _iso_ep(regel.get("aktiv_seit")) if regel.get("aktiv_seit") else None
    tag_start = t - t % 86400
    voll_aktiv_heute = aktiv and seit_ep is not None and seit_ep <= tag_start
    teile.append(("AKTIV" + (f" seit {time.strftime('%d.%m. %H:%M', time.gmtime(seit_ep))}" if seit_ep else ""))
                 if aktiv else "SCHATTEN (bremst nicht; nur die Gratis-Sonde ≤ 1/min belegt einen Takt-Platz)")
    stand = stand_lesen()
    rest = rest_aus_stand(stand, t, regel)
    versuch = _json_lesen(_pfad(VERSUCH)) or {}
    if rest is not None:
        teile.append(f"Rest {_z(rest)} vor {(t - float(stand['zeit'])) / 60:.1f} min"
                     + (f" (Total {_z(stand.get('total'))})" if stand.get("total") else ""))
    elif versuch.get("ergebnis") == "fehler":
        blind = float(versuch.get("blind_seit") or versuch.get("zeit") or t)
        txt = f"Sonde blind seit {_hm(blind)} ({str(versuch.get('fehler') or '?')[:60]})"
        if t - blind >= 600:  # MUT ampel_blind
            warn.append(txt + (" — Import wartet (fail-safe)" if aktiv else ""))
        else:
            teile.append(txt)
    else:
        teile.append("Stand unbekannt (seit dem Tageswechsel noch keine Sonde)" if stand else "noch keine Sonde")
    teile.append(f"Import > {_z(regel['reserve_import'])} (ab {int(regel['import_rampe_ab_uhr_utc'])}:00 UTC > "
                 f"{_z(regel['boden_import_rampe'])}), Pflicht > {_z(regel['boden_pflicht'])}, Bestellung immer")
    alt = altlaeufer(t, regel)                # Prüfer 21.12.: Langläufer mit altem Takt im Speicher (harte Vorbedingung vor «aktiv»: true)
    if alt:
        alt_txt = (f"{len(alt)} Langläufer mit altem Takt (" + ", ".join(f"pid {p} {n} seit {_hm(s)}" for p, n, _k, s, _a in alt[:3])
                   + (", …" if len(alt) > 3 else "") + ")")
        if aktiv:  # MUT ampel_alt
            warn.append(alt_txt + " laufen ohne die aktuelle Reserve — neu starten")
        else:
            teile.append(alt_txt + " — vor «aktiv»: true neu starten (--scharf-pruefen)")
    vl = _verlauf_lesen(heute)               # Lesungen unter der Import-Schwelle in Folge bis zur letzten Sonde
    if vl and rest is not None:
        unter_seit = None
        for ep, r in vl:
            if r > schwelle("import", ep, regel):
                unter_seit = None
            elif unter_seit is None:
                unter_seit = ep
        teile.append((("Import gestoppt seit " if aktiv else "Import stünde seit ") + _hm(unter_seit))
                     if unter_seit is not None else "Import frei")
    ev = _ereignisse(heute)
    if not aktiv:
        zaehl = {}
        for e in ev:
            if e["ereignis"].startswith("haette-"):
                try:
                    n = int(e["extra"] or 1)
                except ValueError:
                    n = 1
                zaehl.setdefault(e["klasse"], {}).setdefault(e["name"], 0)
                zaehl[e["klasse"]][e["name"]] += n
        stuecke = []
        for kl in ("import", "pflicht"):
            if kl in zaehl:
                top = sorted(zaehl[kl].items(), key=lambda x: -x[1])[:3]
                stuecke.append(f"{kl.capitalize()} {_z(sum(zaehl[kl].values()))} Aufrufe "
                               f"({', '.join(f'{n} {_z(c)}' for n, c in top)})")
        teile.append(("hätte heute gewartet: " + "; ".join(stuecke)) if stuecke else "hätte heute noch nichts gebremst")
    else:
        letzte = {}
        for e in ev:
            letzte[(e["name"], e["pid"])] = e
        frist = regel["warte_meldung_s"] + 2 * regel["warte_takt_s"] + 120
        wartend = [e for e in letzte.values() if e["ereignis"].startswith("wartet-") and t - e["t"] <= frist]
        for kl in ("import", "pflicht"):
            w = [e for e in wartend if e["klasse"] == kl]
            if w:
                seit_w = min(int(e["extra"]) if e["extra"].isdigit() else e["t"] for e in w)
                teile.append(f"{kl.capitalize()} wartet seit {_hm(seit_w)} ({len(w)} Prozess{'e' if len(w) > 1 else ''})")
        minuten = {}
        for e in ev:
            if e["ereignis"] == "weiter" and e["extra"].isdigit():
                minuten[e["klasse"]] = minuten.get(e["klasse"], 0) + int(e["extra"]) / 60
        if minuten.get("pflicht", 0) >= 1:
            teile.append(f"Pflicht wartete heute {minuten['pflicht']:.0f} min")
    np_ = _nachpruefung()                     # Pflicht: #1019-Nachprüfung Stufe A (cj_ausgelistet_sichtbar)
    if isinstance(np_, dict) and np_.get("a_gesamt"):
        voll = _iso_ep(np_.get("a_voll"))
        voll_heute = voll is not None and _tag(voll) == heute
        bis = int(regel.get("pflicht_fertig_bis_uhr_utc", 18))
        teile.append("#1019 Stufe A " + (f"heute fertig {_hm(voll)} ✅" if voll_heute else
                                         f"offen {_z(np_.get('a_offen'))}/{_z(np_.get('a_gesamt'))}, zuletzt fertig "
                                         + (time.strftime('%d.%m. %H:%M', time.gmtime(voll)) if voll else "nie")))
        if voll_aktiv_heute and time.gmtime(t).tm_hour >= bis and not voll_heute:  # MUT ampel_stufe_a
            warn.append(f"Stufe A heute bis {bis}:00 UTC nicht fertig trotz Reserve (offen {_z(np_.get('a_offen'))}) — "
                        f"Reserve zu klein oder Pflichtlauf steht")
    basis = regel.get("import_kern_basis_aufrufe_tag")
    anteil = regel.get("warn_import_anteil", 0.2)
    if basis:
        n1, n2 = _kern_aufrufe(_tag(t - 86400), regel), _kern_aufrufe(_tag(t - 2 * 86400), regel)
        if n1 is not None:
            teile.append(f"Import-Kern gestern {_z(n1)} Aufrufe = {100 * n1 / basis:.0f} % der Basis {_z(basis)}")
        if (aktiv and seit_ep is not None and seit_ep <= tag_start - 2 * 86400 and n1 is not None and n2 is not None
                and n1 < anteil * basis and n2 < anteil * basis):  # MUT ampel_import_anteil
            warn.append(f"Import-Kern 2 Tage unter {100 * anteil:.0f} % der Basis ({_z(n2)}, {_z(n1)} von {_z(basis)}/Tag) — "
                        f"Reserve zu gross?")
    n_f, letzter = _fehler_heute(t)
    if n_f:
        warn.append(f"Reserve-Logik heute {n_f}× fehlerhaft (zuletzt: {letzter}) — der Takt lief dabei wie vor dem 21.12.")
    return warn, teile


def _fehler_heute(t):
    """Zeilen des Takt-Hakens in /tmp/cj_reserve_fehler.log am UTC-Tag von t → (Anzahl, letzte Meldung)."""
    n_f, letzter = 0, ""
    try:
        with open(_pfad(FEHLER_LOG), encoding="utf-8", errors="replace") as f:
            for z in f:
                t_f = z.split("\t", 1)[0]
                if t_f.isdigit() and _tag(int(t_f)) == _tag(t):
                    n_f += 1
                    letzter = z.rstrip("\n").split("\t")[-1][:80]
    except FileNotFoundError:
        pass
    return n_f, letzter


def zeile(jetzt=None):
    """EINE Zeile «CJ-RESERVE: …» für den Aufseher. ⚠️ steht vorn, wenn etwas zu tun ist. Prüfer 21.12.: «Regel unlesbar» nur, wenn die
    REGEL nicht lesbar ist (dann läuft der Takt wirklich ohne Reserve); jeder andere Fehler beim Zusammenstellen heisst «Ampel-Fehler»."""
    t = time.time() if jetzt is None else jetzt
    try:
        regel_lesen()  # MUT ampel_regel_zuerst
    except Exception as e:
        return (f"CJ-RESERVE: ⚠️ Regel unlesbar ({type(e).__name__}: {str(e)[:70]}) — Takt läuft wie vor dem 21.12. "
                f"(keine Reserve); {regel_pfad()} prüfen")
    try:
        warn, teile = _ampel(t)
    except Exception as e:
        return (f"CJ-RESERVE: ⚠️ Ampel-Fehler ({type(e).__name__}: {str(e)[:70]}) — die Regel ist lesbar, die Reserve im Takt "  # MUT ampel_fehler
                f"arbeitet; nur diese Zeile ist unvollständig (python3 automation/cj_punkte_reserve.py --zeile)")
    return "CJ-RESERVE: " + ("⚠️ " + " · ".join(warn) + " · " if warn else "") + " · ".join(teile)


# ── Langläufer mit altem Takt und Scharf-Prüfung (Prüfer 21.12.: harte Vorbedingung vor «aktiv»: true) ─────────────────────────
def _proc():
    return os.environ.get("CJ_RESERVE_PROC") or "/proc"   # nur der Selbsttest setzt das (Attrappe bzw. leerer Ordner)


def _boot():
    try:
        with open(os.path.join(_proc(), "stat"), encoding="utf-8") as f:
            for z in f:
                if z.startswith("btime "):
                    return int(z.split()[1])
    except (OSError, ValueError, IndexError):
        pass
    return None


def _skript_aus_argv(argv):
    """argv aus /proc/<pid>/cmdline → Skriptpfad oder None (nur python3/node mit einer Skriptdatei; -c/-m/-e = kein Skript)."""
    if not argv:
        return None
    exe = os.path.basename(argv[0])
    if not (exe in INTERPRETER or re.fullmatch(r"python3\.\d+", exe)):
        return None
    for a in argv[1:]:
        if a in ("-c", "-m", "-e", "--eval", "-p", "--print"):
            return None
        if not a.startswith("-"):
            return a
    return None


def _cj_namen(t):
    """Skript-Basisnamen, die heute oder gestern über den Takt liefen (Takt-Protokoll), ohne die Sonde."""
    namen = set()
    for tag in (_tag(t), _tag(t - 86400)):
        try:
            with open(_pfad(f"cj_takt_{tag}.log"), encoding="utf-8", errors="replace") as f:
                for z in f:
                    teil = z.rstrip("\n").split("\t")
                    if len(teil) == 2 and teil[1] and teil[1] != SONDE_NAME:
                        namen.add(teil[1])
        except OSError:
            pass
    return namen


def altlaeufer(jetzt=None, regel=None):
    """Laufende CJ-Verbraucher der Klassen Pflicht/Import, die VOR der jetzigen Fassung von cj_takt + cj_punkte_reserve neben ihrem
    Skript gestartet wurden: sie halten den alten Takt im Speicher (ohne Reserve bzw. ohne die Korrekturen) bis zum Neustart. argv-basiert
    über /proc/<pid>/cmdline (nie pgrep -f), Startzeit aus /proc/<pid>/stat, Arbeitsordner aus /proc/<pid>/cwd. Verbraucher = Name im
    Takt-Protokoll von heute/gestern oder Präfix einer Pflicht-/Import-Liste. → [(pid, name, klasse, start, stand_ab)], nach pid."""
    t = time.time() if jetzt is None else jetzt
    regel = regel if regel is not None else regel_lesen()
    boot, out = _boot(), []
    if boot is None:
        return out
    namen = _cj_namen(t)
    praefixe = tuple(regel["klassen"]["pflicht"]) + tuple(regel["klassen"]["import"])
    tick = os.sysconf("SC_CLK_TCK")
    try:
        pids = [p for p in os.listdir(_proc()) if p.isdigit()]
    except OSError:
        return out
    for pid in pids:
        d = os.path.join(_proc(), pid)
        try:
            with open(os.path.join(d, "cmdline"), "rb") as f:
                argv = [a.decode("utf-8", "replace") for a in f.read().split(b"\0") if a]
            skript = _skript_aus_argv(argv)
            if not skript:
                continue
            name = os.path.basename(skript)
            endung = ".mjs" if name.endswith(".mjs") else ".py" if name.endswith(".py") else None
            kl = klasse(name, regel, {})
            if endung is None or kl == "bestellung" or not (name in namen or name.startswith(praefixe)):
                continue
            pfad = skript if os.path.isabs(skript) else os.path.join(os.readlink(os.path.join(d, "cwd")), skript)
            stand = _takt_stand(os.path.dirname(os.path.realpath(pfad)), endung)
            if not stand:
                continue
            with open(os.path.join(d, "stat"), encoding="utf-8") as f:
                start = boot + int(f.read().rsplit(")", 1)[1].split()[19]) / tick
        except (OSError, ValueError, IndexError):
            continue
        stand_ab = max(stand)
        if start < stand_ab - 1:  # MUT altlaeufer
            out.append((int(pid), name, kl, start, stand_ab))
    return sorted(out)


def _takt_stand(ordner, endung):
    """mtimes von cj_takt + cj_punkte_reserve, die ein Skript in «ordner» lädt: neben dem Skript (automation/, /tmp-Spiegel), sonst bis zu zwei
    Ebenen höher bzw. deren automation/ (tools/*.py und automation/reel/*.mjs laden den Takt aus automation/). → Liste (leer = kein Takt)."""
    o = ordner
    for _ in range(3):
        for k in (o, os.path.join(o, "automation")):
            if os.path.exists(os.path.join(k, "cj_takt" + endung)):
                return [os.stat(os.path.join(k, n + endung)).st_mtime for n in ("cj_takt", "cj_punkte_reserve")
                        if os.path.exists(os.path.join(k, n + endung))]
        o = os.path.dirname(o)
    return []


def _anders(a, b):
    try:
        with open(a, "rb") as f1, open(b, "rb") as f2:
            return f1.read() != f2.read()
    except OSError:
        return True


def scharf_pruefen(jetzt=None):
    """Vorbedingungen, bevor die Sitzung «aktiv»: true setzt (Prüfer 21.12.). → (bereit, Gründe). Nur lesen, kein Netz."""
    t = time.time() if jetzt is None else jetzt
    try:
        regel = regel_lesen()
    except Exception as e:
        return False, [f"Regel unlesbar ({type(e).__name__}: {str(e)[:70]})"]
    gruende = []
    alt = altlaeufer(t, regel)
    if alt:  # MUT scharf_alt
        gruende.append(f"{len(alt)} Langläufer mit altem Takt — erst neu starten: "
                       + ", ".join(f"pid {p} {n} seit {_hm(s)}" for p, n, _k, s, _a in alt[:6]))
    for n in ("cj_takt.py", "cj_punkte_reserve.py"):       # die /tmp-Starter laden die Spiegelkopien (engine_keepalive.sh kopiert sie)
        spiegel = _pfad(n)
        if os.path.exists(spiegel) and _anders(spiegel, os.path.join(_repo(), "automation", n)):
            gruende.append(f"/tmp-Spiegel {n} veraltet (der nächste Aufseher-Lauf kopiert ihn; danach erneut prüfen)")
    n_f, letzter = _fehler_heute(t)
    if n_f:
        gruende.append(f"{n_f} Fehler im Takt-Haken heute (zuletzt: {letzter})")
    v = _json_lesen(_pfad(VERSUCH)) or {}
    if not v:
        gruende.append("noch keine Sonde gelaufen")
    elif v.get("ergebnis") == "fehler":
        gruende.append(f"Sonde blind seit {_hm(float(v.get('blind_seit') or v.get('zeit') or t))} ({str(v.get('fehler') or '?')[:60]})")
    return not gruende, gruende


def schalten(aktiv, jetzt=None):
    """Schaltet «aktiv» in der Regeldatei um → (ok, Meldung). SCHARF nur, wenn scharf_pruefen() bereit sagt (Prüfer 21.12.: der Neustart der
    Langläufer mit altem Takt ist eine HARTE Vorbedingung); zurück auf Schatten immer. Ersetzt nur die zwei Werte im Text (das Format und die
    Erklärtexte der Datei bleiben), prüft das Ergebnis mit regel_pruefen() und tauscht die Datei atomar (tmp + rename) — ein Leser sieht nie
    eine halbe Datei."""
    t = time.time() if jetzt is None else jetzt
    p = regel_pfad()
    with open(p, encoding="utf-8") as f:
        txt = f.read()
    regel = regel_pruefen(json.loads(txt))
    if bool(regel["aktiv"]) == bool(aktiv):
        return True, f"Regel ist schon {'SCHARF' if aktiv else 'im SCHATTEN'} — nichts geändert"
    if aktiv:
        bereit, gruende = scharf_pruefen(t)
        if not bereit:  # MUT schalten_tor
            return False, "NICHT geschaltet — " + " · ".join(gruende)
    seit = json.dumps(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))) if aktiv else "null"
    neu, n1 = re.subn(r'("aktiv"\s*:\s*)(?:true|false)', lambda m: m.group(1) + ("true" if aktiv else "false"), txt)
    neu, n2 = re.subn(r'("aktiv_seit"\s*:\s*)(?:null|"[^"]*")', lambda m: m.group(1) + seit, neu)
    if n1 != 1 or n2 != 1:
        return False, f"Regeldatei: «aktiv» {n1}×, «aktiv_seit» {n2}× gefunden (je genau 1× nötig) — nichts geändert"
    r2 = regel_pruefen(json.loads(neu))
    if bool(r2["aktiv"]) != bool(aktiv):
        return False, "Regeldatei: Ersatz ohne Wirkung — nichts geändert"
    tmp = f"{p}.schalten.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(neu)
    os.chmod(tmp, os.stat(p).st_mode & 0o777)
    os.replace(tmp, p)
    _CACHE.clear()
    return True, (f"SCHARF seit {json.loads(seit)} — Import/Pflicht warten ab dem nächsten Takt-Aufruf unter ihrer Schwelle" if aktiv
                  else "SCHATTEN — wartende Prozesse sind binnen warte_takt_s frei")


# ── Tagesbericht (Nachmessung 23.12./28.12.) ─────────────────────────────────────────────────────────────────────────────
def _log_tage(name, pausen, fertig):
    """Zählt je UTC-Tag (Datum der letzten «START <ISO>»-Zeile davor) die Zeilen mit einem der Muster in pausen bzw. fertig."""
    p_, f_ = {}, {}
    tag_ = None
    try:
        with open(_pfad(name), encoding="utf-8", errors="replace") as f:
            for z in f:
                m = re.match(r"START (\d{4}-\d{2}-\d{2})T", z)
                if m:
                    tag_ = m.group(1)
                    continue
                if tag_ and any(x in z for x in pausen):
                    p_[tag_] = p_.get(tag_, 0) + 1
                if tag_ and any(x in z for x in fertig):
                    f_[tag_] = f_.get(tag_, 0) + 1
    except FileNotFoundError:
        return None, None
    return p_, f_


def _takt_klassen(tag, regel):
    kern = tuple(regel.get("import_kern") or ())
    n = {"kern": 0, "import": 0, "pflicht": 0, "bestellung": 0}
    try:
        with open(_pfad(f"cj_takt_{tag}.log"), encoding="utf-8", errors="replace") as f:
            for z in f:
                t = z.rstrip("\n").split("\t")
                if len(t) != 2:
                    continue
                n[klasse(t[1], regel, {})] += 1
                if kern and t[1].startswith(kern):
                    n["kern"] += 1
    except FileNotFoundError:
        return None
    return n


def tage_bericht(n=8, jetzt=None):
    """Je UTC-Tag: Sonden, kleinster Rest, erste Lesung am Boden, Takt-Aufrufe je Klasse, «hätte gewartet» (Schatten), Wartezeit
    (scharf), #1019-Pausen «Eimer leer», «Stufe A offen 0», besuchte-Seiten-Pausen, Fehler im Takt-Haken. Nur lesen."""
    t = time.time() if jetzt is None else jetzt
    regel = regel_lesen()
    boden = regel["boden_pflicht"]
    pa, fa = _log_tage("cj_ausgelistet_sichtbar.log", ("PAUSE: CJ-Punkte-Eimer leer",), ("Stufe A offen 0",))
    pb, _ = _log_tage("besuchte_seiten_lieferbar.log", ("PAUSE: CJ-Punkte-Rest", "PAUSE Rest <"), ())
    fehler = {}
    try:
        with open(_pfad(FEHLER_LOG), encoding="utf-8", errors="replace") as f:
            for z in f:
                e = z.split("\t", 1)[0]
                if e.isdigit():
                    fehler[_tag(int(e))] = fehler.get(_tag(int(e)), 0) + 1
    except FileNotFoundError:
        pass
    zeilen = [f"CJ-RESERVE Tagesbericht ({'AKTIV' if regel.get('aktiv') else 'SCHATTEN'}, Import > {_z(regel['reserve_import'])}, "
              f"Boden {_z(boden)}) — Spalten: Sonden · Rest min · erstmals ≤ Boden · Lesungen ≤ Boden · Takt Import-Kern/Import/Pflicht/Bestellung"
              f" · hätte gewartet I/P · gewartet min I/P · #1019 Pausen «Eimer leer» · «Stufe A offen 0» · besuchte Pausen · Haken-Fehler"]
    for i in range(n - 1, -1, -1):
        d = _tag(t - i * 86400)
        vl = _verlauf_lesen(d)
        unten = [ep for ep, r in vl if r <= boden]
        k = _takt_klassen(d, regel)
        ev = _ereignisse(d)
        haette = {kl: 0 for kl in ("import", "pflicht")}
        gew = {kl: 0.0 for kl in ("import", "pflicht")}
        for e in ev:
            if e["klasse"] in haette and e["ereignis"].startswith("haette-"):
                haette[e["klasse"]] += int(e["extra"]) if e["extra"].isdigit() else 1
            if e["klasse"] in gew and e["ereignis"] == "weiter" and e["extra"].isdigit():
                gew[e["klasse"]] += int(e["extra"]) / 60
        zeilen.append(" · ".join([
            d, f"{len(vl)} Sonden", f"Rest min {_z(min(r for _, r in vl)) if vl else '–'}",
            f"≤ Boden ab {_hm(unten[0])}" if unten else "nie ≤ Boden", f"{len(unten)}/{len(vl)} am Boden",
            (f"Takt {_z(k['kern'])}/{_z(k['import'])}/{_z(k['pflicht'])}/{_z(k['bestellung'])}" if k else "Takt-Protokoll fehlt"),
            f"hätte {_z(haette['import'])}/{_z(haette['pflicht'])}", f"gewartet {gew['import']:.0f}/{gew['pflicht']:.0f} min",
            f"#1019-Pausen {(pa or {}).get(d, 0) if pa is not None else '?'}", f"A-offen-0 {(fa or {}).get(d, 0) if fa is not None else '?'}",
            f"besucht-Pausen {(pb or {}).get(d, 0) if pb is not None else '?'}", f"Haken-Fehler {fehler.get(d, 0)}"]))
    return "\n".join(zeilen)


# ── Selbsttest ───────────────────────────────────────────────────────────────────────────────────────────────────────────
T_TEST = 1797897600          # 2026-12-22 00:00:00 UTC (feste Uhr der Entscheidungs-Fälle)


class _Stopp(Exception):
    """Ein Test-Schlaf, der nicht mehr erlaubt ist: wer hier landet, hätte (weiter) gewartet."""


def _testregel():
    """Feste Testzahlen (unabhängig vom Feintuning der echten Datei), Klassen aus der ECHTEN Regeldatei."""
    r = json.loads(json.dumps(regel_lesen(os.path.join(_repo(), "data", "cj_punkte_regel.json"))))
    r.update({"aktiv": False, "aus": False, "aktiv_seit": None, "reserve_import": 12000, "boden_pflicht": 500,
              "boden_import_rampe": 2500, "import_rampe_ab_uhr_utc": 23, "stand_frisch_s": 60, "stand_gueltig_s": 300,
              "stand_gueltig_rampe_s": 120, "warte_takt_s": 30,
              "warte_meldung_s": 600, "pflicht_fertig_bis_uhr_utc": 18, "warn_import_anteil": 0.2,
              "import_kern_basis_aufrufe_tag": 3000})
    return r


def _faelle():
    """Fälle für den Gleichlauf Python = Node: (Name, CJ_KLASSE) → Klasse; (Klasse, Stand, jetzt) → Entscheidung."""
    namen = [("cj_order_engine.py", ""), ("automation/cj_fulfill_engine.py", ""), ("cj_category_fill.mjs", ""),
             ("cj_ausgelistet_sichtbar.py", ""), ("unbekannt_xyz.py", ""), ("-c", ""), ("?", ""), ("", ""),
             ("cj_versand_ch_sichtbar.py", ""), ("cj_varianten_wache.py", ""), ("cj_variantenbild.mjs", ""),
             ("cj_category_fill.mjs", "bestellung"), ("cj_order_engine.py", "import"), ("cj_category_fill.mjs", "quatsch"),
             ("cj_takt_sonde", ""), ("bestell_ampel.py", ""), ("/tmp/cj_verfuegbarkeit.py", "")]
    st = lambda zeit, rest: {"zeit": zeit, "rest": rest, "tag": _tag(zeit)}   # noqa: E731
    m = T_TEST + 10 * 3600
    lagen = [(st(m - 30, 12001), m), (st(m - 30, 12000), m), (st(m - 30, 501), m), (st(m - 30, 500), m), (st(m - 30, 0), m),
             (None, m), ({"zeit": "kaputt", "rest": 5}, m), ({"zeit": m - 30}, m), (st(m - 301, 50000), m),
             (st(m - 299, 50000), m), (st(T_TEST - 30, 100), T_TEST + 10), (st(T_TEST - 30, 50000), T_TEST + 10),
             (st(T_TEST + 23 * 3600 + 60, 600), T_TEST + 23 * 3600 + 90),
             (st(T_TEST + 23 * 3600 + 60, 2600), T_TEST + 23 * 3600 + 90), (st(T_TEST + 23 * 3600 + 60, 2500), T_TEST + 23 * 3600 + 90),
             (st(T_TEST + 23 * 3600 + 600 - 119, 50000), T_TEST + 23 * 3600 + 600), (st(T_TEST + 23 * 3600 + 600 - 121, 50000), T_TEST + 23 * 3600 + 600),
             (st(m - 121, 50000), m),
             (st(T_TEST + 22 * 3600 + 3540, 600), T_TEST + 22 * 3600 + 3590), (st(m + 200, 50000), m), (st(m + 30, 50000), m),
             (st(m - 30, "13000"), m)]
    vorrang = [(n, k, a, aus, gh) for n, k in (("cj_verfuegbarkeit.py", ""), ("neues_werkzeug_2212.py", ""), ("cj_order_engine.py", ""),
                                                 ("auswahl_fehlt_messen.py", ""), ("cj_category_fill.mjs", ""), ("cj_category_fill.mjs", "pflicht"))
               for a, aus, gh in ((False, False, False), (True, False, False), (True, True, False), (True, False, True))]
    return namen, [(kl, s, j) for kl in KLASSEN for s, j in lagen], vorrang


def _vorrang_umgebung(k, gh):
    u = {"CJ_KLASSE": k} if k else {}
    if gh:
        u["GITHUB_ACTIONS"] = "true"
    return u


def _ergebnisse_py(regel, namen, entsch, vorrang=()):
    return json.loads(json.dumps({"klassen": [klasse(n, regel, {"CJ_KLASSE": k} if k else {}) for n, k in namen],
                                  "entscheide": [list(entscheid(kl, st, j, regel)) for kl, st, j in entsch],
                                  "vorrang": [vorrang_frei(n, dict(regel, aktiv=a, aus=aus), _vorrang_umgebung(k, gh))
                                              for n, k, a, aus, gh in vorrang]}))


def selbsttest():
    import shutil
    import tempfile
    teil = os.environ.get("CJ_RESERVE_TEIL", "alles")      # kern | integration | alles (die Mutationsprobe wählt)
    fehler = []

    def ok(bed, text):
        if not bed:
            fehler.append(text)
        print(("  OK   " if bed else "  FEHL ") + text, flush=True)

    merken = ("CJ_RESERVE_TMP", "CJ_RESERVE_REGEL", "CJ_RESERVE_SONDE_ATTRAPPE", "CJ_KLASSE", "GITHUB_ACTIONS",
              "CJ_RESERVE_NACHPRUEFUNG", "CJ_TAKT_S", "CJ_RESERVE_PROC")
    alt = {k: os.environ.get(k) for k in merken}
    T = tempfile.mkdtemp(prefix="cj_reserve_test_")
    try:
        for k in ("CJ_RESERVE_SONDE_ATTRAPPE", "CJ_KLASSE", "GITHUB_ACTIONS", "CJ_RESERVE_NACHPRUEFUNG"):
            os.environ.pop(k, None)
        os.makedirs(os.path.join(T, "proc_leer"))          # Langläufer-Suche sieht im Test keine echten Prozesse (eigene Fälle unter K.)
        os.environ.update({"CJ_RESERVE_TMP": T, "CJ_TAKT_S": "0.01", "CJ_RESERVE_REGEL": os.path.join(T, "regel.json"),
                           "CJ_RESERVE_PROC": os.path.join(T, "proc_leer")})
        regel = _testregel()

        def regel_schreiben(**aend):
            r = dict(regel)
            r.update(aend)
            _json_schreiben(os.path.join(T, "regel.json"), r)
            _CACHE.clear()
            return r

        regel_schreiben()
        try:
            if teil in ("kern", "alles"):
                _test_kern(ok, T, regel, regel_schreiben)
                _test_gleichlauf(ok, T, regel)
                umg = {k: v for k, v in os.environ.items() if k not in merken}
                r = subprocess.run(["/opt/node22/bin/node", os.path.join(HIER, "cj_punkte_reserve.mjs"), "--selbsttest"],
                                   capture_output=True, text=True, timeout=180, env=umg)
                aus = (r.stdout + r.stderr).strip().splitlines()
                for z in aus:
                    if "FEHL" in z:
                        print("        node:" + z)
                ok(r.returncode == 0, f"Node-Hälfte: cj_punkte_reserve.mjs --selbsttest grün — {(aus[-1] if aus else '(keine Ausgabe)')[:120]}")
            if teil in ("integration", "alles"):
                _test_integration(ok, T, regel)
        except _Stopp:
            ok(False, "ein Test hat unerwartet gewartet (Schlaf aufgerufen, wo keiner sein darf)")
        except Exception as e:                                        # ein Absturz ist ein roter Test, kein grüner
            ok(False, f"Absturz im Selbsttest: {type(e).__name__}: {str(e)[:160]}")
    finally:
        for k, v in alt.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        _CACHE.clear()
        _SCHATTEN.clear()
        shutil.rmtree(T, ignore_errors=True)
    print(f"SELBSTTEST cj_punkte_reserve ({teil}): {'GRÜN' if not fehler else 'ROT'} ({len(fehler)} Fehler)")
    return 0 if not fehler else 1


def _schlaf_verboten(_s):
    raise _Stopp()


def _test_kern(ok, T, regel, regel_schreiben):
    m = T_TEST + 10 * 3600
    st = lambda zeit, rest: {"zeit": zeit, "rest": rest, "tag": _tag(zeit)}   # noqa: E731
    # A. echte Regeldatei: lesbar, Klassen der echten Verbraucher (Namen aus dem Takt-Protokoll 14.–21.12.)
    echt = regel_lesen(os.path.join(_repo(), "data", "cj_punkte_regel.json"))
    ok(isinstance(echt.get("aktiv"), bool) and echt["boden_pflicht"] < echt["reserve_import"],
       "echte Regeldatei lesbar, aktiv ist true/false, Boden unter Reserve")
    soll = {"cj_order_engine.py": "bestellung", "cj_fulfill_engine.py": "bestellung", "cj_zahlung_offen.py": "bestellung",
            "versand_stillstand.py": "bestellung", "paket_waechter.py": "bestellung", "cj_dispute_wache.py": "bestellung",
            "bestell_ampel.py": "bestellung", "bestell_marge_wahrheit.py": "bestellung", "cj_order_watch.py": "bestellung",
            "cj_takt_sonde": "bestellung", "cj_ausgelistet_sichtbar.py": "pflicht", "besuchte_seiten_lieferbar.py": "pflicht",
            "cj_ersatz_suche.py": "pflicht", "mobilfunk_netz_pruefen.py": "pflicht", "eu_lager_de_messen.py": "pflicht",
            "cj_lager_abgleich.py": "pflicht", "cj_verfuegbarkeit.py": "pflicht", "cj_varianten_wache.py": "pflicht",
            "cj_category_fill.mjs": "import", "cj_sku_import.mjs": "import", "cj_specs_backfill.mjs": "import",
            "cj_video_backfill.mjs": "import", "cj_video_reel_engine.mjs": "import", "cj_versand_ch_sichtbar.py": "import",
            "cj_versand_ch_guard.py": "import", "auswahl_fehlt_messen.py": "import", "auswahl_nachruesten.py": "import",
            "cj_variantenbild.mjs": "import", "variantenbild_galerie.py": "import", "variantenbild_nachladen.py": "import", "schulstart_import.mjs": "import", "cj_kosten_backfill.mjs": "import",
            "akku_hol.py": "pflicht", "-c": "pflicht", "-": "pflicht", "?": "pflicht"}
    falsch = [(n, klasse(n, echt, {}), k) for n, k in soll.items() if klasse(n, echt, {}) != k]
    ok(not falsch, f"echte Klassen: {len(soll)} Namen aus dem Takt-Protokoll richtig eingeordnet {falsch[:3]}")
    ok(all(not p.startswith(q) and not q.startswith(p) for p in echt["klassen"]["pflicht"] for q in echt["klassen"]["import"]),
       "echte Klassen: kein Pflicht-Präfix überlappt einen Import-Präfix")
    # B. Klassen
    ok(klasse("automation/cj_order_engine.py", regel, {}) == "bestellung", "Pfad wird auf den Basisnamen gekürzt")
    ok(klasse("unbekannt_xyz.py", regel, {}) == "pflicht" and klasse("", regel, {}) == "pflicht",
       "unbekanntes Skript = pflicht, nie import")
    ok(klasse("cj_category_fill.mjs", regel, {"CJ_KLASSE": "bestellung"}) == "bestellung", "CJ_KLASSE=bestellung überschreibt")
    ok(klasse("cj_category_fill.mjs", regel, {"CJ_KLASSE": "quatsch"}) == "import", "ungültiges CJ_KLASSE wird ignoriert")
    r_s, r_a, r_aus = dict(regel, aktiv=False), dict(regel, aktiv=True), dict(regel, aktiv=True, aus=True)
    ok(vorrang_frei("cj_verfuegbarkeit.py", r_a, {}) and vorrang_frei("neues_werkzeug_2212.py", r_a, {})
       and vorrang_frei("cj_stock_guard.mjs", r_a, {}) and vorrang_frei("cj_order_engine.py", r_a, {})
       and not vorrang_frei("auswahl_fehlt_messen.py", r_a, {}) and not vorrang_frei("cj_category_fill.mjs", r_a, {}),
       "vorrang_frei scharf: Pflicht (auch unbekannt) und Bestellung überspringen den alten Vorrang; Import und Vorrang-Skripte nicht")
    ok(not vorrang_frei("cj_verfuegbarkeit.py", r_s, {}) and not vorrang_frei("cj_verfuegbarkeit.py", r_aus, {})
       and not vorrang_frei("cj_verfuegbarkeit.py", r_a, {"GITHUB_ACTIONS": "true"})
       and vorrang_frei("cj_category_fill.mjs", r_a, {"CJ_KLASSE": "pflicht"}),
       "vorrang_frei: im Schatten, bei «aus» und in GitHub Actions nie (Takt wie vor dem 21.12.); CJ_KLASSE=pflicht überschreibt")
    # C. Stand
    ok(rest_aus_stand(st(m - 30, 777), m, regel) == 777, "frischer Stand → Rest")
    ok(rest_aus_stand(None, m, regel) is None and rest_aus_stand({"zeit": "x"}, m, regel) is None
       and rest_aus_stand([1], m, regel) is None and rest_aus_stand({"zeit": m}, m, regel) is None,
       "fehlender/kaputter Stand → unbekannt")
    ok(rest_aus_stand(st(m - 301, 777), m, regel) is None and rest_aus_stand(st(m - 299, 777), m, regel) == 777,
       "Stand älter als stand_gueltig_s → unbekannt (299 s gilt, 301 s nicht)")
    ok(rest_aus_stand(st(T_TEST - 30, 100), T_TEST + 10, regel) is None,
       "Tageswechsel: Stand von 23:59:30 gilt um 00:00:10 nicht mehr")
    ok(rest_aus_stand(st(m + 200, 777), m, regel) is None and rest_aus_stand(st(m + 30, 777), m, regel) == 777,
       "Stand aus der Zukunft: 30 s Uhrenversatz geht, 200 s nicht")
    # D./E. Schwelle und Entscheidung
    ok(schwelle("import", m, regel) == 12000 and schwelle("import", T_TEST + 23 * 3600, regel) == 2500
       and schwelle("import", T_TEST + 22 * 3600 + 3599, regel) == 12000 and schwelle("pflicht", m, regel) == 500
       and schwelle("pflicht", T_TEST + 23 * 3600, regel) == 500,
       "Schwellen: Import 12'000, ab 23:00 UTC 2'500 (eigener Boden über dem Bestell-Boden); Pflicht 500")
    ok(entscheid("bestellung", st(m - 30, 0), m, regel)[0] and entscheid("bestellung", None, m, regel)[0],
       "Bestellung zieht immer (Rest 0, unbekannter Stand)")
    ok(entscheid("import", st(m - 30, 12001), m, regel)[0] and not entscheid("import", st(m - 30, 12000), m, regel)[0],
       "Import: 12'001 frei, 12'000 wartet (Reserve)")
    ok(not entscheid("import", None, m, regel)[0], "Import wartet bei unbekanntem Stand")
    ok(entscheid("pflicht", st(m - 30, 501), m, regel)[0] and not entscheid("pflicht", st(m - 30, 500), m, regel)[0]
       and entscheid("pflicht", st(m - 30, 5000), m, regel)[0], "Pflicht: 501 und 5'000 frei, 500 wartet (Boden)")
    ok(entscheid("pflicht", None, m, regel)[0], "Pflicht läuft bei unbekanntem Stand")
    ok(entscheid("pflicht", st(T_TEST - 30, 100), T_TEST + 10, regel)[0],
       "Tageswechsel: Vortagsstand (Rest 100) bremst die Pflicht nicht")
    ok(entscheid("import", st(T_TEST + 23 * 3600 + 60, 2600), T_TEST + 23 * 3600 + 90, regel)[0]
       and not entscheid("import", st(T_TEST + 23 * 3600 + 60, 2500), T_TEST + 23 * 3600 + 90, regel)[0]
       and not entscheid("import", st(T_TEST + 23 * 3600 + 60, 600), T_TEST + 23 * 3600 + 90, regel)[0]
       and entscheid("pflicht", st(T_TEST + 23 * 3600 + 60, 600), T_TEST + 23 * 3600 + 90, regel)[0],
       "Rampe: um 23:01 UTC zieht der Import mit Rest 2'600, wartet bei 2'500 und 600 (Bestell-Boden bleibt frei); Pflicht zieht mit 600")

    r23 = T_TEST + 23 * 3600 + 600
    ok(entscheid("import", st(r23 - 119, 50000), r23, regel)[0] and entscheid("import", st(r23 - 121, 50000), r23, regel)[:2] == (False, "unbekannt")
       and entscheid("pflicht", st(r23 - 121, 50000), r23, regel)[:2] == (True, "ueber") and entscheid("import", st(m - 121, 50000), m, regel)[0],
       "Rampe: ein Stand gilt für den Import nur 120 s (119 s frei, 121 s unbekannt → wartet); Pflicht und die Zeit vor 23 UTC behalten 300 s")

    def kaputt(ohne=None, **aend):
        r = dict(regel)
        r.update(aend)
        if ohne:
            r.pop(ohne, None)
        try:
            regel_pruefen(r)
            return False
        except ValueError:
            return True

    ok(kaputt(warte_takt_s=0) and kaputt(warte_takt_s=0.5) and kaputt(stand_frisch_s=0) and kaputt(stand_frisch_s=29)
       and kaputt(stand_gueltig_s=59) and kaputt(stand_gueltig_rampe_s=59) and kaputt(stand_gueltig_rampe_s=301)
       and kaputt(ohne="stand_gueltig_rampe_s") and kaputt(boden_import_rampe=499) and kaputt(boden_import_rampe=12001)
       and kaputt(ohne="boden_import_rampe") and not kaputt()
       and not kaputt(warte_takt_s=1, stand_frisch_s=30, stand_gueltig_s=30, stand_gueltig_rampe_s=30, boden_import_rampe=500),
       "Regel: warte_takt_s < 1 s, stand_frisch_s < 30 s, frisch ≤ gültig (Rampe) ≤ gültig verletzt, Rampen-Boden fehlt oder ausserhalb "
       "Boden…Reserve → ungültig")
    # F. Sonde auswerten
    a = auswerten({"code": 200, "pointsInfo": {"remaining": 4321, "total": 83589, "usedToday": 100}}, m, "x")
    ok(bool(a) and a["rest"] == 4321 and a["total"] == 83589 and a["quelle"] == "pointsInfo", "Sonde: pointsInfo.remaining")
    a = auswerten({"code": 16900500, "message": "Insufficient API points. Used today: 179060, Remaining: 0, R"}, m, "x")
    ok(bool(a) and a["rest"] == 0 and a["used"] == 179060, "Sonde: 16900500 «Remaining: 0» → Rest 0, Used aus der Meldung")
    a = auswerten({"code": 16900500, "message": "Insufficient API points. Used today: 9, Remaining: 37, R"}, m, "x")
    ok(bool(a) and a["rest"] == 37, "Sonde: Rest aus «Remaining: 37»")
    ok((auswerten({"code": 16900500, "message": "Insufficient"}, m, "x") or {}).get("rest") == 0,
       "Sonde: 16900500 ohne Zahl → Rest 0 (Topf leer ist bekannt)")
    ok(auswerten({"code": 1600200, "message": "QPS limit"}, m, "x") is None and auswerten({}, m, "x") is None
       and auswerten("kaputt", m, "x") is None, "Sonde: Drossel/leere/kaputte Antwort → kein Stand")
    ok(_token_fehler({"code": 1600001, "message": "Invalid token"}) and not _token_fehler({"code": 1600200, "message": "token qps"}),
       "Sonde: Token-Fehler erkannt, Drossel nicht")
    ok("/product/productComments?" in SONDE_URL and "pid=2064920992690323457" in SONDE_URL,
       "Sonde fragt den Gratis-Endpunkt productComments (0 Punkte)")
    # G. Sonde mit Attrappe: Stand, Verlauf, Takt-Protokoll, höchstens eine je 60 s, blind, ohne Token
    heute = _tag(time.time())
    verlauf_p = os.path.join(T, f"cj_punkte_verlauf_{heute}.tsv")
    os.environ["CJ_RESERVE_SONDE_ATTRAPPE"] = json.dumps({"code": 200, "pointsInfo": {"remaining": 9999, "total": 83589, "usedToday": 5}})
    s1 = sonde("testskript.py", regel)
    vl = open(verlauf_p).read().splitlines() if os.path.exists(verlauf_p) else []
    tl_p = os.path.join(T, f"cj_takt_{heute}.log")
    tl = open(tl_p).read() if os.path.exists(tl_p) else ""
    ok(bool(s1) and s1["rest"] == 9999 and (stand_lesen() or {}).get("rest") == 9999 and len(vl) == 1 and "\tcj_takt_sonde\n" in tl,
       "Sonde schreibt Stand, eine Verlaufszeile und «cj_takt_sonde» ins Takt-Protokoll (eigener Takt-Platz)")
    s2 = sonde("testskript.py", regel)
    ok(s2 is None and len(open(verlauf_p).read().splitlines()) == 1, "höchstens eine Sonde je stand_frisch_s (sofortiger Zweitversuch misst nicht)")

    def marke_altern():
        a_t = time.time() - 61
        os.utime(os.path.join(T, VERSUCH), (a_t, a_t))

    marke_altern()
    ok(sonde("testskript.py", regel) is not None and len(open(verlauf_p).read().splitlines()) == 2,
       "nach stand_frisch_s misst die nächste Sonde wieder")
    os.makedirs(os.path.join(T, SONDE_SPERRE))
    marke_altern()
    besetzt = sonde("testskript.py", regel)
    os.rmdir(os.path.join(T, SONDE_SPERRE))
    ok(besetzt is None and len(open(verlauf_p).read().splitlines()) == 2, "eine laufende Sonde (Sperre) wird nicht verdoppelt")
    os.environ["CJ_RESERVE_SONDE_ATTRAPPE"] = "FEHLER"
    marke_altern()
    sonde("testskript.py", regel)
    v1 = _json_lesen(os.path.join(T, VERSUCH)) or {}
    marke_altern()
    sonde("testskript.py", regel)
    v2 = _json_lesen(os.path.join(T, VERSUCH)) or {}
    ok(v1.get("ergebnis") == "fehler" and bool(v1.get("blind_seit")) and v2.get("blind_seit") == v1.get("blind_seit"),
       "blinde Sonde: Marke «fehler», blind_seit bleibt über Folgeversuche stehen")
    os.environ.pop("CJ_RESERVE_SONDE_ATTRAPPE", None)
    marke_altern()
    aufgerufen = []
    global _http
    echt_http = _http
    _http = lambda tok: aufgerufen.append(tok) or {}    # noqa: E731
    try:
        sonde("testskript.py", regel)
    finally:
        _http = echt_http
    v3 = _json_lesen(os.path.join(T, VERSUCH)) or {}
    ok(not aufgerufen and "kein Hauptkonto-Token" in str(v3.get("fehler")), "ohne Hauptkonto-Token keine Anfrage; die Marke sagt warum")
    with open(os.path.join(T, "_cjtok"), "w") as f:
        f.write("tok-zwei\n")
    with open(os.path.join(T, "cj_token.json"), "w") as f:
        json.dump({"accessToken": "tok-drei"}, f)
    os.environ["CJ_TOKEN"], alt_tok = "tok-umgebung", os.environ.get("CJ_TOKEN")
    kette = _token_kette()
    if alt_tok is None:
        os.environ.pop("CJ_TOKEN", None)
    else:
        os.environ["CJ_TOKEN"] = alt_tok
    ok(kette == ["tok-zwei", "tok-drei"], f"Token-Kette nur aus Hauptkonto-Dateien, nie aus der Umgebung ({kette})")
    # H. warten(): Schatten, scharf, Bestellung, unbekannt, Abschalten, Tageswechsel, aus, Actions
    def weg(*namen):
        for n in namen:
            try:
                os.remove(os.path.join(T, n))
            except FileNotFoundError:
                pass

    def stand_setzen(zeit, rest):
        _json_schreiben(os.path.join(T, STAND), {"zeit": zeit, "rest": rest, "tag": _tag(zeit)})
        _json_schreiben(os.path.join(T, VERSUCH), {"zeit": zeit, "ergebnis": "ok"})
        os.utime(os.path.join(T, VERSUCH), (zeit, zeit))

    def uhr(start):
        z = [float(start)]
        return z, (lambda: z[0])

    def wartet(name, **kw):
        try:
            return warten(name, schlafen=_schlaf_verboten, ausgabe=[], **kw)
        except _Stopp:
            return "WARTET"

    weg(STAND, VERSUCH)
    now = time.time()
    regel_schreiben(aktiv=False)
    stand_setzen(now - 5, 300)
    z, j = uhr(now)
    g1, g2 = wartet("cj_category_fill.mjs", jetzt=j), wartet("cj_category_fill.mjs", jetzt=j)
    schatten_abschliessen()
    ev = _ereignisse(_tag(now))
    ok(g1 == "schatten-reserve" and g2 == "schatten-reserve", "aktiv=false: Import unter der Reserve wird NICHT gebremst (Schatten)")
    ok(any(e["ereignis"] == "haette-reserve" and e["extra"] == "2" and e["klasse"] == "import" for e in ev),
       "aktiv=false: «hätte gewartet» gezählt (2 Aufrufe derselben Minute = eine Zeile mit Anzahl 2)")
    regel_schreiben(aktiv=True)
    ok(wartet("cj_order_engine.py", jetzt=j) == "bestellung", "aktiv=true: Bestellung zieht bei Rest 300 sofort")
    weg(STAND, VERSUCH)
    os.environ["CJ_RESERVE_SONDE_ATTRAPPE"] = json.dumps({"code": 200, "pointsInfo": {"remaining": 1}})
    wartet("cj_order_engine.py", jetzt=j)
    ok(stand_lesen() is None, "Bestellung löst keine Sonde aus (kein Takt-Platz, keine Verzögerung)")
    os.environ.pop("CJ_RESERVE_SONDE_ATTRAPPE", None)
    now = time.time()
    stand_setzen(now - 5, 300)
    z, j = uhr(now)
    ausg, schlaf = [], []

    def schlafen_auffuellen(s):
        schlaf.append(s)
        if len(schlaf) > 5:
            raise _Stopp()
        z[0] += s
        if len(schlaf) == 2:
            stand_setzen(z[0], 13000)

    g = warten("cj_category_fill.mjs", jetzt=j, schlafen=schlafen_auffuellen, ausgabe=ausg)
    ev = _ereignisse(_tag(now))
    ok(g == "ueber" and len(schlaf) == 2 and any("wartet seit" in a for a in ausg) and any("weiter nach" in a for a in ausg),
       "aktiv=true: Import wartet unter der Reserve (Meldung) und läuft weiter, sobald Rest > 12'000")
    ok(any(e["ereignis"] == "wartet-reserve" for e in ev) and any(e["ereignis"] == "weiter" for e in ev),
       "aktiv=true: Ereignisse «wartet-reserve» und «weiter» im Protokoll")
    now = time.time()
    z, j = uhr(now)
    stand_setzen(now - 5, 300)
    ok(wartet("cj_ausgelistet_sichtbar.py", jetzt=j) == "WARTET", "aktiv=true: Pflicht wartet am Boden (Rest 300 ≤ 500)")
    stand_setzen(now - 5, 600)
    ok(wartet("cj_ausgelistet_sichtbar.py", jetzt=j) == "ueber", "aktiv=true: Pflicht zieht mit Rest 600 (über dem Boden, unter der Reserve)")
    ok(wartet("cj_category_fill.mjs", jetzt=j) == "WARTET", "aktiv=true: Import wartet mit Rest 600")
    weg(STAND, VERSUCH)
    os.environ["CJ_RESERVE_SONDE_ATTRAPPE"] = "FEHLER"
    ok(wartet("unbekannt_xyz.py", jetzt=j) == "unbekannt-pflicht", "aktiv=true, Sonde blind: unbekanntes Skript (= pflicht) läuft")
    weg(VERSUCH)
    ok(wartet("cj_category_fill.mjs", jetzt=j) == "WARTET", "aktiv=true, Sonde blind: Import wartet (fail-safe)")
    os.environ.pop("CJ_RESERVE_SONDE_ATTRAPPE", None)
    stand_setzen(now - 5, 300)
    schlaf = []

    def schlafen_abschalten(s):
        schlaf.append(s)
        if len(schlaf) > 3:
            raise _Stopp()
        if len(schlaf) == 1:
            regel_schreiben(aktiv=False)

    regel_schreiben(aktiv=True)
    try:
        g = warten("cj_category_fill.mjs", jetzt=j, schlafen=schlafen_abschalten, ausgabe=[])
    except _Stopp:
        g = "WARTET"
    ok(g == "freigegeben" and len(schlaf) == 1, "Zurückschalten auf aktiv=false gibt einen wartenden Import im nächsten Takt frei")
    regel_schreiben(aktiv=True)
    mitternacht = (int(time.time()) // 86400) * 86400 + 86400
    os.environ["CJ_RESERVE_SONDE_ATTRAPPE"] = json.dumps({"code": 200, "pointsInfo": {"remaining": 80000, "total": 83589}})
    stand_setzen(mitternacht - 30, 100)
    a_t = time.time() - 61
    os.utime(os.path.join(T, VERSUCH), (a_t, a_t))
    z2, j2 = uhr(mitternacht + 10)
    ok(wartet("cj_category_fill.mjs", jetzt=j2) == "ueber",
       "Tageswechsel: Vortagsstand (Rest 100, 40 s alt) zählt nicht — neue Sonde (Rest 80'000), Import frei")
    os.environ.pop("CJ_RESERVE_SONDE_ATTRAPPE", None)
    regel_schreiben(aktiv=True, aus=True)
    ok(wartet("cj_category_fill.mjs", jetzt=j) == "aus", "«aus»: true = Reserve ganz aus")
    regel_schreiben(aktiv=True)
    os.environ["GITHUB_ACTIONS"] = "true"
    ok(wartet("cj_category_fill.mjs", jetzt=j) == "actions", "GitHub Actions: ausgenommen (kein gemeinsamer Stand)")
    os.environ.pop("GITHUB_ACTIONS", None)
    # I. Ampel
    for f in os.listdir(T):
        if f != "regel.json" and os.path.isfile(os.path.join(T, f)):
            os.remove(os.path.join(T, f))
    jetzt = time.time()
    heute, tag0 = _tag(jetzt), (int(jetzt) // 86400) * 86400
    np_p = os.path.join(T, "np.json")
    os.environ["CJ_RESERVE_NACHPRUEFUNG"] = np_p
    iso = lambda ep: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ep))   # noqa: E731
    _json_schreiben(np_p, {"a_gesamt": 1152, "a_offen": 231, "a_voll": iso(jetzt - 86400)})
    regel_schreiben(aktiv=False)
    stand_setzen(jetzt - 30, 300)
    with open(os.path.join(T, f"cj_punkte_verlauf_{heute}.tsv"), "w") as f:
        for ep, r in ((jetzt - 600, 20000), (jetzt - 300, 8000), (jetzt - 30, 300)):
            f.write(f"x\t{int(ep)}\t{r}\t\t\t200\tp\ts\n")
    _ereignis(jetzt - 100, "cj_category_fill.mjs", "import", "haette-reserve", 300, 12000, "7")
    w, tl_ = _ampel(jetzt)
    zl = zeile(jetzt)
    ok(zl.startswith("CJ-RESERVE: SCHATTEN") and "Import 7 Aufrufe" in zl and ("Import stünde seit " + _hm(jetzt - 300)) in zl
       and not w, f"Ampel Schatten: Zählung, «stünde seit», kein ⚠️ — {zl[:150]}")
    ok("Sonde ≤ 1/min belegt einen Takt-Platz" in zl and "(ab 23:00 UTC > 2'500)" in zl,
       "Ampel Schatten: das Etikett nennt den Takt-Platz der Sonde, die Schwellen den Rampen-Boden 2'500")
    seit_alt = iso(jetzt - 3 * 86400 - 60)
    regel_schreiben(aktiv=True, aktiv_seit=seit_alt)
    neunzehn = tag0 + 19 * 3600
    stand_setzen(neunzehn - 30, 300)
    w, _t = _ampel(neunzehn)
    ok(any("Stufe A heute bis 18:00 UTC nicht fertig" in x for x in w), "Ampel: 19:00 UTC, Stufe A seit gestern nicht fertig → ⚠️")
    w, _t = _ampel(tag0 + 17 * 3600)
    ok(not any("Stufe A" in x for x in w), "Ampel: 17:00 UTC noch kein Stufe-A-⚠️ (Frist 18:00)")
    regel_schreiben(aktiv=True, aktiv_seit=iso(tag0 + 3600))
    w, _t = _ampel(neunzehn)
    ok(not any("Stufe A" in x for x in w), "Ampel: am Tag des Scharfschaltens noch kein Stufe-A-⚠️ (erst ab dem ersten vollen Tag)")
    regel_schreiben(aktiv=True, aktiv_seit=seit_alt)
    _json_schreiben(np_p, {"a_gesamt": 1152, "a_offen": 0, "a_voll": iso(tag0 + 6 * 3600)})
    w, t_ = _ampel(neunzehn)
    ok(not any("Stufe A" in x for x in w) and any("heute fertig 06:00 ✅" in x for x in t_), "Ampel: Stufe A heute fertig → ✅, kein ⚠️")
    stand_setzen(jetzt - 30, 300)

    def takt_log(tage_zurueck, n_kern):
        with open(os.path.join(T, f"cj_takt_{_tag(jetzt - tage_zurueck * 86400)}.log"), "w") as f:
            f.write(f"{int(jetzt - tage_zurueck * 86400)}\tcj_category_fill.mjs\n" * n_kern)
            f.write(f"{int(jetzt - tage_zurueck * 86400)}\tcj_order_engine.py\n" * 5000)

    takt_log(1, 100)
    takt_log(2, 200)
    w, t_ = _ampel(jetzt)
    ok(any("Import-Kern 2 Tage unter 20 %" in x for x in w) and any("Import-Kern gestern 100 Aufrufe" in x for x in t_),
       "Ampel: Import-Kern 2 Tage < 20 % der Basis → ⚠️ (Bestell-Aufrufe zählen nicht mit)")
    takt_log(2, 700)
    w, _t = _ampel(jetzt)
    ok(not any("Import-Kern 2 Tage" in x for x in w), "Ampel: nur EIN Tag unter 20 % → kein ⚠️")
    takt_log(2, 200)
    regel_schreiben(aktiv=True, aktiv_seit=iso(jetzt - 86400))
    w, _t = _ampel(jetzt)
    ok(not any("Import-Kern 2 Tage" in x for x in w), "Ampel: Tage vor dem Scharfschalten zählen nicht für das 20-%-⚠️")
    regel_schreiben(aktiv=True, aktiv_seit=seit_alt)
    weg(STAND)
    _json_schreiben(os.path.join(T, VERSUCH), {"zeit": jetzt - 30, "ergebnis": "fehler", "fehler": "kein Hauptkonto-Token",
                                               "blind_seit": jetzt - 1200})
    w, _t = _ampel(jetzt)
    ok(any("Sonde blind seit" in x and "Import wartet (fail-safe)" in x for x in w), "Ampel: Sonde seit 20 min blind → ⚠️")
    _json_schreiben(os.path.join(T, VERSUCH), {"zeit": jetzt - 30, "ergebnis": "fehler", "fehler": "Zeit", "blind_seit": jetzt - 120})
    w, t_ = _ampel(jetzt)
    ok(not any("Sonde blind" in x for x in w) and any("Sonde blind seit" in x for x in t_), "Ampel: kurzer Sonden-Aussetzer (2 min) ohne ⚠️")
    with open(os.path.join(T, FEHLER_LOG), "a") as f:
        f.write(f"{int(jetzt)}\tcj_category_fill.mjs\t1\tValueError: Regel kaputt\n")
    ok(any("Reserve-Logik heute 1× fehlerhaft" in x for x in _ampel(jetzt)[0]), "Ampel: Fehler im Takt-Haken heute → ⚠️")
    with open(os.path.join(T, "regel.json"), "w") as f:
        f.write("{kaputt")
    _CACHE.clear()
    ok(zeile(jetzt).startswith("CJ-RESERVE: ⚠️ Regel unlesbar"), "Ampel: unlesbare Regeldatei → ⚠️ (Takt läuft wie bisher)")
    regel_schreiben()
    _json_schreiben(np_p, {"a_gesamt": 1152, "a_offen": "viele", "a_voll": iso(jetzt - 86400)})
    zl = zeile(jetzt)
    ok(zl.startswith("CJ-RESERVE: ⚠️ Ampel-Fehler") and "Regel unlesbar" not in zl,
       f"Ampel: kaputter Nachprüf-Stand bei lesbarer Regel heisst «Ampel-Fehler», nicht «Regel unlesbar» — {zl[:100]}")
    os.environ.pop("CJ_RESERVE_NACHPRUEFUNG", None)
    # J. Tagesbericht (Nachmessung): synthetische Logs eines Tages
    for f in os.listdir(T):
        if f != "regel.json" and os.path.isfile(os.path.join(T, f)):
            os.remove(os.path.join(T, f))
    d0 = _tag(jetzt)
    with open(os.path.join(T, f"cj_punkte_verlauf_{d0}.tsv"), "w") as f:
        for ep, r in ((tag0 + 3600, 70000), (tag0 + 7 * 3600, 480), (tag0 + 7 * 3600 + 60, 0), (tag0 + 9 * 3600, 900)):
            f.write(f"x\t{int(ep)}\t{r}\t\t\t200\tp\ts\n")
    with open(os.path.join(T, f"cj_takt_{d0}.log"), "w") as f:
        f.write(f"{int(tag0)}\tcj_category_fill.mjs\n" * 3 + f"{int(tag0)}\tcj_versand_ch_sichtbar.py\n" * 2
                + f"{int(tag0)}\tcj_ausgelistet_sichtbar.py\n" * 4 + f"{int(tag0)}\tcj_order_engine.py\n" * 5 + f"{int(tag0)}\tunbekannt.py\n")
    with open(os.path.join(T, "cj_ausgelistet_sichtbar.log"), "w") as f:
        f.write(f"START {d0}T01:00:00Z (x)\nPAUSE: CJ-Punkte-Eimer leer (API 16900500)\nSTART {d0}T03:00:00Z (x)\n"
                f"PAUSE: CJ-Punkte-Eimer leer (API 16900500)\nStufe A offen 0 von 1152\n")
    _ereignis(tag0 + 7 * 3600, "cj_category_fill.mjs", "import", "haette-reserve", 480, 12000, "6")
    _ereignis(tag0 + 8 * 3600, "cj_category_fill.mjs", "import", "weiter", 900, 12000, "1800")
    tb = tage_bericht(1, jetzt).splitlines()[-1]
    ok(tb.startswith(d0) and "4 Sonden" in tb and "Rest min 0" in tb and "≤ Boden ab 07:00" in tb and "2/4 am Boden" in tb
       and "Takt 3/5/5/5" in tb and "hätte 6/0" in tb and "gewartet 30/0 min" in tb and "#1019-Pausen 2" in tb
       and "A-offen-0 1" in tb and "besucht-Pausen ?" in tb, f"Tagesbericht rechnet je Tag richtig — {tb}")
    # K. Langläufer mit altem Takt (Prüfer 21.12.: harte Vorbedingung vor «aktiv»: true) — erst eine /proc-Attrappe, dann ein echter Prozess
    fp = os.path.join(T, "proc_attrappe")
    rp_ = os.path.join(T, "repo_attrappe")
    os.makedirs(os.path.join(rp_, "automation"))
    os.makedirs(fp)
    boot, tick = int(jetzt) - 10000, os.sysconf("SC_CLK_TCK")
    with open(os.path.join(fp, "stat"), "w") as f:
        f.write(f"cpu 1 2 3\nbtime {boot}\n")
    st_ab = jetzt - 600                                   # Stand der Takt-Dateien: vor 10 min
    for n in ("cj_takt.py", "cj_punkte_reserve.py", "cj_takt.mjs", "cj_punkte_reserve.mjs"):
        open(os.path.join(rp_, "automation", n), "w").close()
        os.utime(os.path.join(rp_, "automation", n), (st_ab, st_ab))

    def proz(pid, argv, start):
        d = os.path.join(fp, str(pid))
        os.makedirs(d)
        with open(os.path.join(d, "cmdline"), "wb") as f:
            f.write(b"\0".join(a.encode() for a in argv) + b"\0")
        with open(os.path.join(d, "stat"), "w") as f:
            f.write(f"{pid} (x) y) S " + " ".join(["0"] * 18) + f" {int((start - boot) * tick)} 0 0\n")
        os.symlink(rp_, os.path.join(d, "cwd"))

    proz(101, ["python3", "-u", "automation/cj_versand_ch_sichtbar.py"], jetzt - 3600)      # alt: Import
    proz(102, ["/opt/node22/bin/node", "automation/cj_specs_backfill.mjs"], jetzt - 3600)   # alt: Import (Node)
    proz(103, ["python3", "automation/cj_verfuegbarkeit.py"], jetzt - 60)                  # nach dem Stand gestartet
    proz(104, ["python3", "automation/cj_order_engine.py"], jetzt - 3600)                  # Bestellung zählt nie
    proz(105, ["python3", "-c", "import cj_takt"], jetzt - 3600)                           # kein Skript
    proz(106, ["bash", "automation/cj_category_fill.sh"], jetzt - 3600)                     # kein python/node
    proz(107, ["python3", "automation/fremdes_werkzeug.py"], jetzt - 3600)                 # nie über den Takt, keine Klasse
    proz(108, ["python3", "automation/cj_testlauf_protokoll.py"], jetzt - 3600)            # unbekannt, aber im Takt-Protokoll
    proz(109, ["python3", "tools/cj_versand_ch_guard.py"], jetzt - 3600)                   # Takt aus automation/ (eine Ebene höher)
    with open(os.path.join(T, f"cj_takt_{_tag(jetzt)}.log"), "a") as f:
        f.write(f"{int(jetzt)}\tcj_testlauf_protokoll.py\n{int(jetzt)}\tcj_takt_sonde\n")
    os.environ["CJ_RESERVE_PROC"] = fp
    al = altlaeufer(jetzt, regel)
    ok([(p, n, k) for p, n, k, _s, _a in al] == [(101, "cj_versand_ch_sichtbar.py", "import"), (102, "cj_specs_backfill.mjs", "import"),
                                                  (108, "cj_testlauf_protokoll.py", "pflicht"), (109, "cj_versand_ch_guard.py", "import")],
       f"Langläufer: alter Takt erkannt (argv, Start vor dem Stand von cj_takt/cj_punkte_reserve); nicht: neuer Start, Bestellung, -c, bash, "
       f"fremdes Skript — {[(p, n) for p, n, *_r in al]}")
    regel_schreiben(aktiv=False)
    w, t_ = _ampel(jetzt)
    ok(not any("Langläufer" in x for x in w) and any("4 Langläufer mit altem Takt" in x and "vor «aktiv»: true neu starten" in x for x in t_),
       "Ampel Schatten: Langläufer mit altem Takt als Hinweis (kein ⚠️)")
    regel_schreiben(aktiv=True, aktiv_seit=iso(jetzt - 3600))
    w, _t = _ampel(jetzt)
    ok(any("4 Langläufer mit altem Takt" in x and "neu starten" in x for x in w), "Ampel scharf: Langläufer mit altem Takt → ⚠️")
    regel_schreiben(aktiv=False)
    weg(FEHLER_LOG, "cj_takt.py", "cj_punkte_reserve.py")
    _json_schreiben(os.path.join(T, VERSUCH), {"zeit": jetzt - 30, "ergebnis": "ok", "rest": 5000})
    bereit, gr = scharf_pruefen(jetzt)
    ok(not bereit and any("4 Langläufer mit altem Takt" in g for g in gr), f"Scharf-Prüfung: Langläufer mit altem Takt → NICHT BEREIT {gr[:1]}")
    os.environ["CJ_RESERVE_PROC"] = os.path.join(T, "proc_leer")
    bereit, gr = scharf_pruefen(jetzt)
    ok(bereit and not gr, f"Scharf-Prüfung: keine Langläufer, Sonde ok, 0 Haken-Fehler, kein /tmp-Spiegel → BEREIT {gr}")
    with open(_pfad("cj_takt.py"), "w") as f:
        f.write("# alter Spiegel\n")
    bereit, gr = scharf_pruefen(jetzt)
    ok(not bereit and any("Spiegel cj_takt.py veraltet" in g for g in gr), "Scharf-Prüfung: veralteter /tmp-Spiegel cj_takt.py → NICHT BEREIT")
    weg("cj_takt.py")
    with open(os.path.join(T, FEHLER_LOG), "a") as f:
        f.write(f"{int(jetzt)}\tcj_category_fill.mjs\t1\tValueError: x\n")
    _json_schreiben(os.path.join(T, VERSUCH), {"zeit": jetzt - 30, "ergebnis": "fehler", "fehler": "Zeit", "blind_seit": jetzt - 900})
    bereit, gr = scharf_pruefen(jetzt)
    ok(not bereit and any("Fehler im Takt-Haken" in g for g in gr) and any("Sonde blind" in g for g in gr),
       "Scharf-Prüfung: Haken-Fehler heute und blinde Sonde → NICHT BEREIT")
    weg(FEHLER_LOG)
    # Schalten: scharf nur nach bestandener Scharf-Prüfung, Format der Datei bleibt, zurück geht immer
    rdat = os.path.join(T, "regel.json")
    with open(os.path.join(_repo(), "data", "cj_punkte_regel.json"), encoding="utf-8") as f:
        echt_txt = f.read()
    schatten_txt = re.sub(r'("aktiv_seit"\s*:\s*)(?:null|"[^"]*")', r"\1null", re.sub(r'("aktiv"\s*:\s*)(?:true|false)', r"\1false", echt_txt))
    with open(rdat, "w", encoding="utf-8") as f:
        f.write(schatten_txt)
    _CACHE.clear()
    _json_schreiben(os.path.join(T, VERSUCH), {"zeit": jetzt - 30, "ergebnis": "ok", "rest": 5000})
    os.environ["CJ_RESERVE_PROC"] = fp                       # Attrappe mit Langläufern → Tor zu
    ok_s, text_s = schalten(True, jetzt)
    ok(not ok_s and "Langläufer mit altem Takt" in text_s and open(rdat, encoding="utf-8").read() == schatten_txt,
       "Schalten: mit Langläufern mit altem Takt wird NICHT scharf geschaltet, die Regeldatei bleibt unverändert")
    os.environ["CJ_RESERVE_PROC"] = os.path.join(T, "proc_leer")
    ok_s, text_s = schalten(True, jetzt)
    scharf_txt = open(rdat, encoding="utf-8").read()
    r_neu = regel_lesen()
    zurueck_txt = re.sub(r'("aktiv_seit"\s*:\s*)(?:null|"[^"]*")', r"\1null", re.sub(r'("aktiv"\s*:\s*)(?:true|false)', r"\1false", scharf_txt))
    ok(ok_s and r_neu["aktiv"] is True and r_neu["aktiv_seit"] == iso(jetzt) and zurueck_txt == schatten_txt and scharf_txt != schatten_txt,
       f"Schalten: nach bestandener Scharf-Prüfung «aktiv»: true + «aktiv_seit», sonst bleibt jedes Zeichen der Datei — {text_s[:60]}")
    ok(schalten(True, jetzt) == (True, "Regel ist schon SCHARF — nichts geändert") and open(rdat, encoding="utf-8").read() == scharf_txt,
       "Schalten: ein zweites Scharfschalten ändert nichts (aktiv_seit bleibt)")
    os.environ["CJ_RESERVE_PROC"] = fp                       # zurück auf Schatten geht auch mit Langläufern
    ok_s, _t = schalten(False, jetzt)
    ok(ok_s and open(rdat, encoding="utf-8").read() == schatten_txt and regel_lesen()["aktiv"] is False,
       "Schalten: zurück auf Schatten geht immer und stellt die Datei zeichengleich wieder her")
    os.environ["CJ_RESERVE_PROC"] = os.path.join(T, "proc_leer")
    with open(rdat, "w", encoding="utf-8") as f:
        f.write(schatten_txt.replace('"aktiv_seit": null,', '"aktiv_seit": null, "x": {"aktiv": false},', 1))
    _CACHE.clear()
    ok_s, text_s = schalten(True, jetzt)
    ok(not ok_s and "genau 1× nötig" in text_s, "Schalten: steht «aktiv» nicht genau einmal in der Datei, wird nichts geändert")
    regel_schreiben()
    # echter Prozess über das echte /proc (argv-basiert): ein Kind mit eindeutigem Namen, nur seine pid zählt
    ech = os.path.join(T, "echt", "automation")
    os.makedirs(ech)
    for n in ("cj_takt.py", "cj_punkte_reserve.py"):
        open(os.path.join(ech, n), "w").close()
    with open(os.path.join(ech, "cj_reserve_echtlauf_test.py"), "w") as f:
        f.write("import time\ntime.sleep(30)\n")
    with open(os.path.join(T, f"cj_takt_{_tag(time.time())}.log"), "a") as f:
        f.write(f"{int(time.time())}\tcj_reserve_echtlauf_test.py\n")
    os.environ["CJ_RESERVE_PROC"] = "/proc"
    kind = subprocess.Popen(["python3", "automation/cj_reserve_echtlauf_test.py"], cwd=os.path.dirname(ech))
    try:
        time.sleep(0.3)
        for t_n in (time.time() + 30,):
            for n in ("cj_takt.py", "cj_punkte_reserve.py"):
                os.utime(os.path.join(ech, n), (t_n, t_n))
        alt_ja = any(p == kind.pid for p, *_r in altlaeufer(time.time(), regel))
        for n in ("cj_takt.py", "cj_punkte_reserve.py"):
            os.utime(os.path.join(ech, n), (time.time() - 300, time.time() - 300))
        alt_nein = not any(p == kind.pid for p, *_r in altlaeufer(time.time(), regel))
    finally:
        kind.kill()
        kind.wait()
        os.environ["CJ_RESERVE_PROC"] = os.path.join(T, "proc_leer")
    ok(alt_ja and alt_nein, "Langläufer am echten /proc: das Kind gilt als alt, solange cj_takt jünger ist als sein Start, danach nicht")


def _sandkasten(S, quelle_py, quelle_mjs):
    """Kopien von cj_takt.py/.mjs mit ALLEN /tmp-Pfaden auf S umgebogen (die echte Stempeluhr bleibt unberührt), dazu die zu prüfenden
    Reserve-Dateien aus HIER und leere dropship/ + automation/ (REPO=S, damit auch der Rückfall-Pfad des Hakens nicht ins echte Repo greift)."""
    for d in ("dropship", "automation"):
        os.makedirs(os.path.join(S, d), exist_ok=True)
    for q, n in ((quelle_py, "cj_takt.py"), (quelle_mjs, "cj_takt.mjs")):
        with open(q, encoding="utf-8") as a, open(os.path.join(S, n), "w", encoding="utf-8") as b:
            b.write(a.read().replace("/tmp/", S.rstrip("/") + "/"))
    for n in ("cj_punkte_reserve.py", "cj_punkte_reserve.mjs"):
        with open(os.path.join(HIER, n), encoding="utf-8") as a, open(os.path.join(S, n), "w", encoding="utf-8") as b:
            b.write(a.read())


def _test_integration(ok, T, regel):
    """Der echte Weg: takt() aus einer Kopie von cj_takt.py bzw. cj_takt.mjs, gerufen von Skripten mit echten Namen."""
    S = os.path.join(T, "sandkasten")
    os.makedirs(S)
    quelle_py = os.environ.get("CJ_RESERVE_TAKT_QUELLE_PY") or os.path.join(_repo(), "automation", "cj_takt.py")
    quelle_mjs = os.environ.get("CJ_RESERVE_TAKT_QUELLE_MJS") or os.path.join(_repo(), "automation", "cj_takt.mjs")
    _sandkasten(S, quelle_py, quelle_mjs)
    rp = os.path.join(S, "regel.json")
    umg = {k: v for k, v in os.environ.items() if k not in ("CJ_KLASSE", "GITHUB_ACTIONS")}
    umg.update({"CJ_RESERVE_TMP": S, "CJ_RESERVE_REGEL": rp, "CJ_TAKT_S": "0.01", "REPO": S,
                "CJ_RESERVE_SONDE_ATTRAPPE": json.dumps({"code": 200, "pointsInfo": {"remaining": 5000, "total": 83589}})})
    basis = dict(regel)
    basis["warte_takt_s"] = 1                       # kleinster erlaubter Wert (Regel-Mindestwert, Prüfer 21.12.)

    def regel_setzen(**aend):
        x = dict(basis)
        x.update(aend)
        _json_schreiben(rp, x)

    def treiber(name, art):
        p = os.path.join(S, name)
        with open(p, "w") as f:
            f.write(f"import os, sys\nsys.path.insert(0, {S!r})\nimport cj_takt\nopen(sys.argv[0] + '.start', 'w').close()\n"
                    f"cj_takt.takt()\nprint('FERTIG')\n" if art == "py"
                    else "import fs from 'node:fs';\nimport { takt } from './cj_takt.mjs';\nfs.writeFileSync(process.argv[1] + '.start', '');\n"
                         "await takt();\nconsole.log('FERTIG');\n")
        return ["python3", p] if art == "py" else ["/opt/node22/bin/node", p]

    def lauf(name, art):
        try:
            p = subprocess.run(treiber(name, art), capture_output=True, text=True, timeout=10, env=umg, cwd=S)
            return "FERTIG" in p.stdout
        except subprocess.TimeoutExpired:
            return False

    def stand_weg():
        for f in (STAND, VERSUCH):
            try:
                os.remove(os.path.join(S, f))
            except FileNotFoundError:
                pass

    heute = _tag(time.time())
    for art in ("py", "mjs"):
        regel_setzen(aktiv=True)
        stand_weg()
        ok(lauf(f"cj_order_engine.{art}", art) and not os.path.exists(os.path.join(S, STAND)),
           f"[{art}] scharf: takt() für cj_order_engine kehrt sofort zurück, ohne Sonde")
        regel_setzen(aktiv=False)
        stand_weg()
        fertig = lauf(f"cj_category_fill.{art}", art)
        tl_p = os.path.join(S, f"cj_takt_{heute}.log")
        tl = open(tl_p).read() if os.path.exists(tl_p) else ""
        ok(fertig and (_json_lesen(os.path.join(S, STAND)) or {}).get("rest") == 5000 and f"\tcj_category_fill.{art}\n" in tl
           and "\tcj_takt_sonde\n" in tl, f"[{art}] Schatten: Import (Rest 5'000) läuft durch; die Sonde misst über den Takt")
        regel_setzen(aktiv=True)
        ok(lauf(f"unbekannt_xyz.{art}", art), f"[{art}] scharf, Rest 5'000: unbekanntes Skript zieht (Pflicht-Boden 500, nicht Import-Reserve)")
        p = subprocess.Popen(treiber(f"cj_category_fill.{art}", art), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                             env=umg, cwd=S)
        time.sleep(2.5)
        blockiert = p.poll() is None
        regel_setzen(aktiv=False)
        try:
            out, err = p.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()
            out, err = p.communicate()
        ok(blockiert and "FERTIG" in out and "wartet seit" in err,
           f"[{art}] scharf: Import wartet bei Rest 5'000 (Meldung auf stderr) und läuft nach dem Zurückschalten weiter")
        heil = open(os.path.join(S, f"cj_punkte_reserve.{art}"), encoding="utf-8").read()
        with open(os.path.join(S, f"cj_punkte_reserve.{art}"), "w") as f:
            f.write("def warten(*a, **k):\n    raise RuntimeError('Attrappe kaputt')\n" if art == "py"
                    else "export async function warten() { throw new Error('Attrappe kaputt'); }\n")
        regel_setzen(aktiv=True)
        try:
            os.remove(os.path.join(S, FEHLER_LOG))
        except FileNotFoundError:
            pass
        fertig = lauf(f"cj_category_fill.{art}", art)
        fl = open(os.path.join(S, FEHLER_LOG)).read() if os.path.exists(os.path.join(S, FEHLER_LOG)) else ""
        ok(fertig and "Attrappe kaputt" in fl, f"[{art}] Reserve-Modul wirft → takt() läuft trotzdem, Zeile in cj_reserve_fehler.log")
        os.remove(os.path.join(S, f"cj_punkte_reserve.{art}"))
        ok(lauf(f"cj_category_fill.{art}", art), f"[{art}] Reserve-Modul fehlt → takt() läuft wie vor dem 21.12.")
        with open(os.path.join(S, f"cj_punkte_reserve.{art}"), "w") as f:
            f.write(heil)
        with open(rp, "w") as f:
            f.write("{kaputt")
        ok(lauf(f"cj_category_fill.{art}", art), f"[{art}] unlesbare Regeldatei → takt() läuft wie vor dem 21.12. (fail-open)")
    _test_vorrang(ok, S, umg, regel_setzen, treiber)
    py = open(quelle_py, encoding="utf-8").read()
    mjs = open(quelle_mjs, encoding="utf-8").read()
    k_py = py.split("\ndef takt(", 1)[-1].split("\ndef ", 1)[0]
    k_js = mjs.split("export async function takt(", 1)[-1].split("\n}\n", 1)[0]
    ok("_reserve_warten()" in k_py and "_vorrang_warten()" in k_py and k_py.index("_reserve_warten()") < k_py.index("_vorrang_warten()"),
       "cj_takt.py: takt() ruft _reserve_warten() VOR _vorrang_warten()")
    ok("reserveWarten()" in k_js and "vorrangWarten()" in k_js and k_js.index("reserveWarten()") < k_js.index("vorrangWarten()"),
       "cj_takt.mjs: takt() ruft reserveWarten() VOR vorrangWarten()")


def _test_vorrang(ok, S, umg, regel_setzen, treiber):
    """Prüfer-Befund 21.12. (mittel): der alte Vorrang darf die SCHARFE Reserve nicht aushebeln. (a) Wer in der Reserve wartet, setzt
    weder die Vorrang-Datei noch eine Anteil- oder Bremsuhr; (b) bei scharfer Regel ziehen Pflicht (auch unbekannte Skripte) und
    Bestellung trotz frischer Vorrang-Datei; (c) Import wartet weiter hinter dem Vorrang; (d) im Schatten bleibt alles wie vor dem 21.12.;
    (e) nach einer Vorrang-Wartezeit wird die Reserve noch einmal gefragt (kein Import-Aufruf mit altem Entscheid); (f) im Schatten wird
    ein Aufruf dabei nicht doppelt gezählt. Gewartet wird auf Zeichen der Prozesse (Startmarke, Ereignis «wartet-…»), nicht auf feste
    Zeiten — die Maschine läuft oft unter Last."""
    vorrang_p, specs_uhr, bremse_uhr, anteil_uhr = (os.path.join(S, n) for n in ("cj_vorrang", "cj_specs_anteil_letzter", "cj_bremse_letzter",
                                                                             "cj_anteil_letzter"))
    global_p = os.path.join(S, "dropship", "_cj_vorrang_global")

    def aufraeumen():
        for q in (vorrang_p, specs_uhr, bremse_uhr, anteil_uhr, global_p):
            try:
                os.remove(q)
            except FileNotFoundError:
                pass

    def stand_fest(rest, basis=S):                 # frischer Stand + frische Versuchsmarke: keine Sonde in diesem Abschnitt
        t = time.time()
        _json_schreiben(os.path.join(basis, STAND), {"zeit": t, "rest": rest, "tag": _tag(t)})
        _json_schreiben(os.path.join(basis, VERSUCH), {"zeit": t, "ergebnis": "ok", "rest": rest})

    def starten(namen, umgebung=None):
        for n in namen:
            try:
                os.remove(os.path.join(S, n + ".start"))
            except FileNotFoundError:
                pass
        return {n: subprocess.Popen(treiber(n, n.rsplit(".", 1)[1]), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                    env=umgebung or umg, cwd=S) for n in namen}

    def bis(bedingung, frist=45.0):
        ende = time.time() + frist
        while time.time() < ende and not bedingung():
            time.sleep(0.1)
        return bedingung()

    def gestartet(namen):                          # Startmarke = Modul geladen, takt() wird gleich gerufen
        return lambda: all(os.path.exists(os.path.join(S, n + ".start")) for n in namen)

    def ereignisse(basis=S):
        ev = []
        for tg in {_tag(time.time()), _tag(time.time() - 300)}:
            try:
                ev += [z.split("\t") for z in open(os.path.join(basis, f"cj_reserve_{tg}.log"), encoding="utf-8").read().splitlines()]
            except FileNotFoundError:
                pass
        return [z for z in ev if len(z) >= 8]

    def wartet_in_reserve(namen, basis=S):
        return lambda: all(any(z[1] == n and z[4].startswith("wartet-") for z in ereignisse(basis)) for n in namen)

    def bleibt_stehen(prozesse, sekunden=3.0):
        """True, wenn nach «sekunden» noch alle laufen (wer durchkäme, wäre nach Bruchteilen einer Sekunde fertig)."""
        ende = time.time() + sekunden
        while time.time() < ende:
            if any(pr.poll() is not None for pr in prozesse.values()):
                return False
            time.sleep(0.1)
        return True

    def ernten(prozesse, frist):
        """→ {Name: True, wenn bis zur Frist mit FERTIG beendet}; die übrigen werden getötet."""
        ende, fertig = time.time() + frist, {}
        for n, pr in prozesse.items():
            try:
                out, _e = pr.communicate(timeout=max(0.05, ende - time.time()))
                fertig[n] = "FERTIG" in out
            except subprocess.TimeoutExpired:
                pr.kill()
                pr.communicate()
                fertig[n] = False
        return fertig

    def vorrang_frisch():
        with open(vorrang_p, "w") as f:
            f.write("auswahl_fehlt_messen.py")

    # (a) scharf, Rest 5'000 (Import wartet), globale Bremse an: Vorrang-Skripte (py/mjs), Specs-Nachtrag und Reel-Motor (eigene Uhren),
    #     Import mit Bremsuhr
    aufraeumen()
    regel_setzen(aktiv=True)
    stand_fest(5000)
    with open(global_p, "w") as f:
        f.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 3600)))
    namen = ["auswahl_fehlt_messen.py", "auswahl_fehlt_messen.mjs", "cj_specs_backfill.mjs", "cj_video_reel_engine.mjs", "cj_category_fill.py"]
    wartend = starten(namen)
    in_reserve = bis(wartet_in_reserve(namen))
    laufen = [n for n, pr in wartend.items() if pr.poll() is None]
    gesetzt = [os.path.basename(q) for q in (vorrang_p, specs_uhr, anteil_uhr, bremse_uhr) if os.path.exists(q)]
    ernten(wartend, 0)
    ok(in_reserve and len(laufen) == 5 and not gesetzt, "scharf, Rest 5'000: wer in der Reserve wartet, setzt weder Vorrang-Datei noch "
       f"Specs-, Anteil- oder Bremsuhr (in der Reserve {in_reserve}, wartend {len(laufen)}/5, gesetzt {gesetzt})")
    # nach der Reserve setzt ein Vorrang-Skript seine Datei wie bisher (der alte Vorrang gilt unter den Import-Skripten weiter)
    aufraeumen()
    regel_setzen(aktiv=False)
    fertig = ernten(starten(["auswahl_fehlt_messen.py"]), 45)
    ok(all(fertig.values()) and os.path.exists(vorrang_p), "nach der Reserve setzt ein Vorrang-Skript die Vorrang-Datei wie bisher")
    # (b)+(c) scharf, frische Vorrang-Datei, Rest 50'000 (über jeder Schwelle): Pflicht/Bestellung ziehen, Import wartet hinter dem Vorrang
    regel_setzen(aktiv=True)
    stand_fest(50000)
    vorrang_frisch()
    imp_namen = ["cj_versand_ch_sichtbar.py", "cj_versand_ch_sichtbar.mjs"]
    imp = starten(imp_namen)
    fertig = ernten(starten(["cj_verfuegbarkeit.py", "cj_varianten_wache.py", "cj_lager_abgleich.py", "neues_werkzeug_2212.py",
                             "cj_stock_guard.mjs", "neues_werkzeug_2212.mjs", "cj_ausgelistet_sichtbar.py", "cj_order_engine.mjs"]), 45)
    vorrang_frisch()
    imp_steht = bis(gestartet(imp_namen)) and bleibt_stehen(imp)
    ernten(imp, 0)
    ok(all(fertig.values()), "scharf, frische Vorrang-Datei: Pflicht (cj_verfuegbarkeit, cj_varianten_wache, cj_lager_abgleich, cj_stock_guard, "
       f"unbekannte Skripte) und Bestellung ziehen — hängen: {[n for n, v in fertig.items() if not v]}")
    ok(imp_steht, "scharf, frische Vorrang-Datei, Rest 50'000: Import wartet weiter hinter dem Vorrang")
    # (d) Schatten, frische Vorrang-Datei: Pflicht ausserhalb IMMER_FREI wartet wie vor dem 21.12.
    regel_setzen(aktiv=False)
    vorrang_frisch()
    sch_namen = ["cj_verfuegbarkeit.py", "cj_verfuegbarkeit.mjs"]
    sch = starten(sch_namen)
    sch_steht = bis(gestartet(sch_namen)) and bleibt_stehen(sch)
    ernten(sch, 0)
    ok(sch_steht, "Schatten, frische Vorrang-Datei: Pflicht ausserhalb IMMER_FREI wartet wie vor dem 21.12.")
    # (e)+(f) nach der Vorrang-Wartezeit (≥ eine 10-s-Runde) wird die Reserve NOCH EINMAL gefragt.
    #   (e) scharf: Import geht mit Rest 50'000 in den Vorrang; währenddessen fällt der Rest auf 5'000 → nach dem Vorrang wartet er in der Reserve.
    #   (f) Schatten (eigener Stand-Ordner, eigene Regel): der Aufruf ist vor dem Vorrang als «hätte gewartet» gezählt → danach nicht noch einmal.
    F = os.path.join(S, "schatten")
    os.makedirs(F, exist_ok=True)
    rp_f = os.path.join(F, "regel.json")
    with open(umg["CJ_RESERVE_REGEL"], encoding="utf-8") as f:
        r_f = json.load(f)
    r_f.update(aktiv=False, aus=False)
    _json_schreiben(rp_f, r_f)
    umg_f = dict(umg, CJ_RESERVE_TMP=F, CJ_RESERVE_REGEL=rp_f)
    regel_setzen(aktiv=True)
    stand_fest(50000)
    stand_fest(5000, F)
    vorrang_frisch()
    e_namen, f_namen = ["cj_versand_ch_guard.py", "cj_bild_backfill.mjs"], ["cj_versand_ch_revive.py", "cj_reviews_import.mjs"]
    e_pr, f_pr = starten(e_namen), starten(f_namen, umg_f)
    da = bis(gestartet(e_namen + f_namen))
    vorrang_frisch()
    steht = da and bleibt_stehen(dict(e_pr, **f_pr), 2.0)
    stand_fest(5000)                               # der Rest ist inzwischen unter die Reserve gefallen
    alt_t = time.time() - 300
    os.utime(vorrang_p, (alt_t, alt_t))            # der Vorrang ist vorbei (Datei älter als 120 s) → die Warteschleife endet in ≤ 10 s
    e_wartet = bis(wartet_in_reserve(e_namen), 60)
    e_laeuft = [n for n, pr in e_pr.items() if pr.poll() is None]
    f_fertig = ernten(f_pr, 60)
    ernten(e_pr, 0)
    ok(steht and e_wartet and len(e_laeuft) == 2, "scharf: nach der Vorrang-Wartezeit fragt takt() die Reserve noch einmal — der Rest fiel "
       f"inzwischen auf 5'000, der Import wartet (im Vorrang {steht}, wartet in der Reserve {e_wartet}, läuft noch {len(e_laeuft)}/2)")
    gezaehlt = {n: sum(int(z[7]) if z[7].isdigit() else 1 for z in ereignisse(F) if z[1] == n and z[4].startswith("haette-")) for n in f_namen}
    ok(all(f_fertig.values()) and all(v == 1 for v in gezaehlt.values()),
       f"Schatten: ein Aufruf mit Vorrang-Wartezeit wird als «hätte gewartet» EINMAL gezählt, nicht doppelt — {gezaehlt}, fertig {f_fertig}")
    aufraeumen()


def _test_gleichlauf(ok, T, regel):
    namen, entsch, vorrang = _faelle()
    p = os.path.join(T, "faelle.json")
    with open(p, "w") as f:
        json.dump({"regel": regel, "namen": namen, "entscheide": entsch, "vorrang": vorrang}, f)
    r = subprocess.run(["/opt/node22/bin/node", os.path.join(HIER, "cj_punkte_reserve.mjs"), "--faelle", p],
                       capture_output=True, text=True, timeout=60)
    try:
        js = json.loads(r.stdout)
    except Exception:
        js = None
    py = _ergebnisse_py(regel, namen, entsch, vorrang)
    abw = []
    if isinstance(js, dict):
        abw = [f"K{i}" for i, (a, b) in enumerate(zip(py["klassen"], js.get("klassen", []))) if a != b]
        abw += [f"E{i}" for i, (a, b) in enumerate(zip(py["entscheide"], js.get("entscheide", []))) if a != b]
        abw += [f"V{i}" for i, (a, b) in enumerate(zip(py["vorrang"], js.get("vorrang", []))) if a != b]
    ok(isinstance(js, dict) and len(js.get("klassen", [])) == len(namen) and len(js.get("entscheide", [])) == len(entsch)
       and len(js.get("vorrang", [])) == len(vorrang) and not abw,
       f"Gleichlauf Python = Node: {len(namen)} Klassen + {len(entsch)} Entscheidungen + {len(vorrang)} Vorrang-Fälle gleich {abw[:6]}"
       + ("" if isinstance(js, dict) else f" — Node: {(r.stderr or r.stdout)[-200:]}"))


# ── Mutationsprobe ───────────────────────────────────────────────────────────────────────────────────────────────────────
MUTANTEN = [
    # (Name, Datei, Marke, alt, neu, Teil) — jede Kopie MUSS den Selbsttest rot machen
    ("Reserve ignoriert", "py", "reserve", "if rest > s:", "if True:", "kern"),
    ("Bestellung gebremst (Entscheidung)", "py", "bestellung_frei", "return True, \"bestellung\", None, None", "pass", "kern"),
    ("Bestellung löst Sonde/Warten aus", "py", "bestellung_warten", "return \"bestellung\"", "pass", "kern"),
    ("unbekannter Stand lässt Import laufen", "py", "unbekannt_import", "return False, \"unbekannt\"", "return True, \"unbekannt\"", "kern"),
    ("Tageswechsel setzt nicht zurück", "py", "tageswechsel", "if _tag(zeit) != _tag(jetzt):", "if False:", "kern"),
    ("unbekanntes Skript als Import", "py", "unbekannt_pflicht", "return \"pflicht\"", "return \"import\"", "kern"),
    ("unbekannter Stand bremst Pflicht", "py", "pflicht_unbekannt", "return True, \"unbekannt-pflicht\"", "return False, \"unbekannt-pflicht\"", "kern"),
    ("Pflicht an der Import-Reserve", "py", "boden_pflicht", "return regel[\"boden_pflicht\"]", "return regel[\"reserve_import\"]", "kern"),
    ("23-Uhr-Rampe fehlt", "py", "rampe", "return time.gmtime(jetzt).tm_hour >= regel[\"import_rampe_ab_uhr_utc\"]", "return False", "kern"),
    ("Stand gilt beliebig lange", "py", "stand_alter", "alter > gueltig", "alter > 10 ** 9", "kern"),
    ("Schatten bremst doch", "py", "schatten", "if not regel.get(\"aktiv\"):", "if False:", "kern"),
    ("Sonde auf kostenpflichtigem Endpunkt", "py", "sonde_url", "/product/productComments", "/product/query", "kern"),
    ("Sonde ohne Ratenbremse", "py", "sonde_rate", "return jetzt - os.stat(_pfad(VERSUCH)).st_mtime >= regel[\"stand_frisch_s\"]", "return True", "kern"),
    ("16900500-Meldung nicht gelesen", "py", "sonde_meldung", "m = re.search(r\"Remaining:\\s*(\\d+)\", msg)", "m = None", "kern"),
    ("Ampel: Sonde blind ohne ⚠️", "py", "ampel_blind", "if t - blind >= 600:", "if False:", "kern"),
    ("Ampel: Stufe A ohne ⚠️", "py", "ampel_stufe_a", "and not voll_heute:", "and False:", "kern"),
    ("Ampel: 20-%-Grenze ohne ⚠️", "py", "ampel_import_anteil", "and n1 < anteil * basis and n2 < anteil * basis):", "and False):", "kern"),
    ("JS: Reserve ignoriert", "mjs", "reserve", "if (rest > s)", "if (true)", "kern"),
    ("JS: Bestellung gebremst", "mjs", "bestellung_frei", "return [true, 'bestellung', null, null];", ";", "kern"),
    ("JS: unbekannter Stand lässt Import laufen", "mjs", "unbekannt_import", "return [false, 'unbekannt',", "return [true, 'unbekannt',", "kern"),
    ("JS: Tageswechsel setzt nicht zurück", "mjs", "tageswechsel", "if (tag(zeit) !== tag(jetzt))", "if (false)", "kern"),
    ("JS: unbekanntes Skript als Import", "mjs", "unbekannt_pflicht", "return 'pflicht';", "return 'import';", "kern"),
    ("JS: 23-Uhr-Rampe fehlt", "mjs", "rampe", "new Date(jetzt * 1000).getUTCHours() >= regel.import_rampe_ab_uhr_utc", "false", "kern"),
    ("JS: Schatten bremst doch", "mjs", "schatten", "if (!regel.aktiv)", "if (false)", "kern"),
    ("Takt-Haken (py) ohne try", "takt_py", "haken_try", "except Exception as _e:", "except ZeroDivisionError as _e:", "integration"),
    ("Takt-Haken (py) fehlt", "takt_py", "haken_ruf", "_reserve_warten()", "None", "integration"),
    ("Takt-Haken (mjs) ohne catch", "takt_mjs", "haken_try", "} catch (e) { reserveFehler(e); }", "} catch (e) { throw e; }", "integration"),
    ("Takt-Haken (mjs) fehlt", "takt_mjs", "haken_ruf", "await reserveWarten()", "null", "integration"),
    # Prüfer-Nachtrag 21.12.
    ("Rampe nutzt den Bestell-Boden", "py", "rampe_boden", 'return regel["boden_import_rampe"]', 'return regel["boden_pflicht"]', "kern"),
    ("Regel: Mindestwerte fehlen", "py", "regel_mindest", "if r[k] < mindest:", "if False:", "kern"),
    ("Regel: Stand gilt kürzer als frisch", "py", "regel_gueltig",
     'if not r["stand_frisch_s"] <= r["stand_gueltig_rampe_s"] <= r["stand_gueltig_s"]:', "if False:", "kern"),
    ("Rampe: Stand gilt 300 s statt 120 s", "py", "rampe_gueltig", 'regel["stand_gueltig_rampe_s"] if kl == "import" and in_rampe(jetzt, regel) else None',
     "None", "kern"),
    ("JS: Rampe: Stand gilt 300 s statt 120 s", "mjs", "rampe_gueltig", "kl === 'import' && inRampe(jetzt, regel) ? regel.stand_gueltig_rampe_s : regel.stand_gueltig_s",
     "regel.stand_gueltig_s", "kern"),
    ("JS: Regel: Stand gilt kürzer als frisch", "mjs", "regel_gueltig",
     "if (!(r.stand_frisch_s <= r.stand_gueltig_rampe_s && r.stand_gueltig_rampe_s <= r.stand_gueltig_s))", "if (false)", "kern"),
    ("Regel: Rampen-Boden ungeprüft", "py", "regel_rampe_boden",
     'if not r["boden_pflicht"] <= r["boden_import_rampe"] <= r["reserve_import"]:', "if False:", "kern"),
    ("Vorrang-Umgehung auch im Schatten", "py", "vorrang_schatten", 'if regel.get("aus") or not regel.get("aktiv"):', 'if regel.get("aus"):', "kern"),
    ("Vorrang-Umgehung auch für Import", "py", "vorrang_klasse", 'in ("bestellung", "pflicht")', 'in ("bestellung", "pflicht", "import")', "kern"),
    ("Ampel: Fehler ausserhalb der Regel heisst «Regel unlesbar»", "py", "ampel_fehler", "⚠️ Ampel-Fehler (", "⚠️ Regel unlesbar (", "kern"),
    ("Ampel: Regel nicht zuerst gelesen", "py", "ampel_regel_zuerst", "regel_lesen()", "pass", "kern"),
    ("Ampel: Langläufer bei scharfer Regel ohne ⚠️", "py", "ampel_alt", "if aktiv:", "if False:", "kern"),
    ("Langläufer: alter Takt nicht erkannt", "py", "altlaeufer", "if start < stand_ab - 1:", "if False:", "kern"),
    ("Scharf-Prüfung übersieht Langläufer", "py", "scharf_alt", "if alt:", "if False:", "kern"),
    ("Schalten: scharf trotz nicht bestandener Scharf-Prüfung", "py", "schalten_tor", "if not bereit:", "if False:", "kern"),
    ("JS: Rampe nutzt den Bestell-Boden", "mjs", "rampe_boden", "return regel.boden_import_rampe;", "return regel.boden_pflicht;", "kern"),
    ("JS: Sonde ohne Ratenbremse", "mjs", "sonde_rate", "return jetzt - fs.statSync(pfad(VERSUCH)).mtimeMs / 1000 >= regel.stand_frisch_s;",
     "return true;", "kern"),
    ("JS: Regel-Mindestwerte fehlen", "mjs", "regel_mindest", "if (r[k] < m) throw", "if (false) throw", "kern"),
    ("JS: Vorrang-Umgehung auch im Schatten", "mjs", "vorrang_schatten", "if (r.aus || !r.aktiv) return false;", "if (r.aus) return false;", "kern"),
    ("JS: Vorrang-Umgehung auch für Import", "mjs", "vorrang_klasse", "['bestellung', 'pflicht'].includes(",
     "['bestellung', 'pflicht', 'import'].includes(", "kern"),
    ("Takt (py): Vorrang vor der Reserve", "takt_py", "haken_ruf", "_reserve_warten()", "(_vorrang_warten(), _reserve_warten())[1]", "integration"),
    ("Takt (py): nach der Vorrang-Wartezeit kein neuer Reserve-Entscheid", "takt_py", "nach_vorrang",
     "if time.monotonic() - t0 >= NACH_VORRANG_S and grund in RESERVE_NEU_FRAGEN:", "if False:", "integration"),
    ("Takt (py): Schatten-Aufruf nach der Vorrang-Wartezeit doppelt gezählt", "takt_py", "nach_vorrang", "and grund in RESERVE_NEU_FRAGEN", "and True",
     "integration"),
    ("Takt (py): Pflicht wartet im alten Vorrang", "takt_py", "vorrang_pflicht", "if _reserve_vorrang_frei(name):", "if False:", "integration"),
    ("Takt (py): Vorrang-Umgehung ohne try", "takt_py", "vorrang_try", "except Exception:", "except ZeroDivisionError:", "integration"),
    ("Takt (mjs): Vorrang vor der Reserve", "takt_mjs", "haken_ruf", "await reserveWarten()", "(await vorrangWarten(), await reserveWarten())",
     "integration"),
    ("Takt (mjs): nach der Vorrang-Wartezeit kein neuer Reserve-Entscheid", "takt_mjs", "nach_vorrang",
     "if (Date.now() - t0 >= NACH_VORRANG_MS && RESERVE_NEU_FRAGEN.includes(grund))", "if (false)", "integration"),
    ("Takt (mjs): Schatten-Aufruf nach der Vorrang-Wartezeit doppelt gezählt", "takt_mjs", "nach_vorrang", "&& RESERVE_NEU_FRAGEN.includes(grund)", "&& true",
     "integration"),
    ("Takt (mjs): Pflicht wartet im alten Vorrang", "takt_mjs", "vorrang_pflicht", "if (await reserveVorrangFrei(name)) return;",
     "if (false) return;", "integration"),
    ("Takt (mjs): Vorrang-Umgehung ohne catch", "takt_mjs", "vorrang_try", "} catch { return false; }", "} catch (e) { throw e; }", "integration"),
]


def _syntax_ok(pfad):
    if pfad.endswith(".py"):
        try:
            compile(open(pfad, encoding="utf-8").read(), pfad, "exec")
            return True
        except SyntaxError:
            return False
    try:
        return subprocess.run(["/opt/node22/bin/node", "--check", pfad], capture_output=True, timeout=120).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def _mutiert(txt, marke, alt, neu):
    zeilen = txt.split("\n")
    treffer = [i for i, z in enumerate(zeilen) if re.search(r"(#|//) MUT " + re.escape(marke) + r"\b", z)]
    if len(treffer) != 1 or alt not in zeilen[treffer[0]]:
        return None
    zeilen[treffer[0]] = zeilen[treffer[0]].replace(alt, neu, 1)
    return "\n".join(zeilen)


def mutation():
    import shutil
    import tempfile
    rot, fehler = 0, []
    quellen = {"py": os.path.join(HIER, "cj_punkte_reserve.py"), "mjs": os.path.join(HIER, "cj_punkte_reserve.mjs"),
               "takt_py": os.path.join(_repo(), "automation", "cj_takt.py"),
               "takt_mjs": os.path.join(_repo(), "automation", "cj_takt.mjs")}
    basis = tempfile.mkdtemp(prefix="cj_reserve_mut_")
    try:
        def kopie(name, aenderung=None):
            d = os.path.join(basis, name)
            os.makedirs(d)
            pfade = {}
            for art, q in quellen.items():
                txt = open(q, encoding="utf-8").read()
                if aenderung and aenderung[0] == art:
                    txt = aenderung[1]
                zn = {"py": "cj_punkte_reserve.py", "mjs": "cj_punkte_reserve.mjs", "takt_py": "takt_quelle.py",
                      "takt_mjs": "takt_quelle.mjs"}[art]
                with open(os.path.join(d, zn), "w", encoding="utf-8") as f:
                    f.write(txt)
                pfade[art] = os.path.join(d, zn)
            return d, pfade

        def selbsttest_in(d, pfade, teil):
            umg = dict(os.environ)
            tmpdir = os.path.join(d, "tmp")       # Wegwerf-Ordner der Kopie liegen IN der Mutationsprobe: schreibt eine Waise (Attrappen-Sonde
            os.makedirs(tmpdir, exist_ok=True)     # eines getöteten Test-Kinds) noch nach dem Aufräumen der Kopie, bleibt nichts in /tmp liegen
            umg.update({"CJ_RESERVE_TEIL": teil, "CJ_RESERVE_TAKT_QUELLE_PY": pfade["takt_py"],
                        "CJ_RESERVE_TAKT_QUELLE_MJS": pfade["takt_mjs"], "TMPDIR": tmpdir})
            try:
                p = subprocess.run(["python3", pfade["py"], "--selbsttest"], capture_output=True, text=True, timeout=300,
                                   env=umg, cwd=_repo())
            except subprocess.TimeoutExpired:                 # hängt = hat gewartet, wo es nicht durfte → rot
                return 124, "Zeitüberschreitung"
            return p.returncode, p.stdout

        d, pf = kopie("gegenprobe")
        rc, out = selbsttest_in(d, pf, "alles")
        gruen = rc == 0
        print(f"  {'OK  ' if gruen else 'FEHL'} Gegenprobe: unveränderte Kopie an anderem Pfad ({d}) — Selbsttest {'grün' if gruen else 'ROT'}")
        if not gruen:
            fehler.append("Gegenprobe rot")
            print("\n".join(z for z in out.splitlines() if "FEHL" in z)[:2000])
        jobs = []
        for i, (name, art, marke, alt, neu, teil) in enumerate(MUTANTEN):
            txt = _mutiert(open(quellen[art], encoding="utf-8").read(), marke, alt, neu)
            if txt is None:
                fehler.append(f"Mutante «{name}»: Marke/Text nicht gefunden")
                print(f"  FEHL Mutante «{name}»: Marke «MUT {marke}» oder Text nicht eindeutig gefunden")
                continue
            d, pf = kopie(f"m{i:02d}", (art, txt))
            if not _syntax_ok(pf[art]):                        # sonst wäre der Selbsttest aus dem falschen Grund rot
                fehler.append(f"Mutante «{name}»: kein gültiger Code")
                print(f"  FEHL Mutante «{name}»: die mutierte Datei ist kein gültiger Code (rot aus dem falschen Grund zählt nicht)")
                continue
            jobs.append((name, d, pf, teil))
        from concurrent.futures import ThreadPoolExecutor   # je Kopie eigene Wegwerf-Ordner und eigenes Prozess-Kind: unabhängig
        with ThreadPoolExecutor(max_workers=max(1, int(os.environ.get("CJ_RESERVE_MUT_PARALLEL", "4")))) as ex:
            ergebnisse = list(ex.map(lambda j: selbsttest_in(j[1], j[2], j[3]), jobs))
        for (name, _d, _pf, _teil), (rc, out) in zip(jobs, ergebnisse):
            if rc != 0:
                rot += 1
                print(f"  OK   Mutante «{name}» → Selbsttest rot")
            else:
                fehler.append(f"Mutante «{name}» überlebt")
                print(f"  FEHL Mutante «{name}» überlebt (Selbsttest grün)")
    finally:
        for _ in range(3):                         # eine späte Waise kann noch schreiben: bis zu dreimal aufräumen
            shutil.rmtree(basis, ignore_errors=True)
            if not os.path.exists(basis):
                break
            time.sleep(1)
    print(f"MUTATION cj_punkte_reserve: {rot}/{len(MUTANTEN)} Mutanten rot, Gegenprobe {'grün' if 'Gegenprobe rot' not in fehler else 'ROT'}"
          f" — {'GRÜN' if not fehler else 'ROT'}")
    return 0 if not fehler else 1


# ── Befehlszeile ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--mutation" in argv:
        return mutation()
    if "--tage" in argv:
        i = argv.index("--tage")
        print(tage_bericht(int(argv[i + 1]) if i + 1 < len(argv) and argv[i + 1].isdigit() else 8))
        return 0
    if "--zeile" in argv:
        try:
            print(zeile())
        except Exception as e:                                   # die Ampel darf nie still fehlen
            print(f"CJ-RESERVE: unklar (Ampel: {type(e).__name__}: {str(e)[:80]})")
        return 0
    if "--scharf-pruefen" in argv:
        bereit, gruende = scharf_pruefen()
        print("SCHARF-PRÜFUNG: " + ("technisch BEREIT (kein alter Takt im Speicher, /tmp-Spiegel aktuell, Sonde ok, 0 Haken-Fehler heute) — "
                                    "Schattentag auswerten (--tage 3), dann in data/cj_punkte_regel.json «aktiv»: true und «aktiv_seit» (ISO UTC) setzen"
                                    if bereit else "NICHT BEREIT — " + " · ".join(gruende)))
        return 0 if bereit else 1
    if "--scharf-schalten" in argv or "--schatten-schalten" in argv:
        ok_, text = schalten("--scharf-schalten" in argv)
        print("CJ-RESERVE schalten: " + text)
        return 0 if ok_ else 1
    if "--sonde" in argv:
        skript = argv[argv.index("--skript") + 1] if "--skript" in argv and argv.index("--skript") + 1 < len(argv) else "sonde-cli"
        regel = regel_lesen()
        neu = sonde(skript, regel)
        st = neu or stand_lesen()
        frisch = stand_frisch(st, time.time(), regel)
        print(json.dumps({"neu": neu is not None, "frisch": frisch, "stand": st,
                          "versuch": _json_lesen(_pfad(VERSUCH))}, ensure_ascii=False))
        return 0 if frisch else 1
    if "--klasse" in argv:
        name = argv[argv.index("--klasse") + 1] if argv.index("--klasse") + 1 < len(argv) else "?"
        regel = regel_lesen()
        kl = klasse(name, regel)
        print(json.dumps({"name": name, "klasse": kl, "aktiv": regel.get("aktiv"),
                          "entscheid": entscheid(kl, stand_lesen(), time.time(), regel)}, ensure_ascii=False))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
