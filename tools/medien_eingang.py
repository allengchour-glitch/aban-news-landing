#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""medien_eingang.py — Eingang für Stimme (ElevenLabs), Avatar (HeyGen) und Suno-Lieder aus dem Drive (21.12.2026).

Betreiber 21.12.2026: «suno.ai elvenlabs und heygen, du darfst alles brauchen für mehr verkäufe», dann «alles einrichten mit
anleitung und link». Die Anleitung legt die Schlüssel als «Network secret» in den Proxy (ElevenLabs: Host api.elevenlabs.io,
Kopfzeile xi-api-key · HeyGen: Host api.heygen.com, Kopfzeile X-Api-Key) und die Suno-Lieder in den Drive-Ordner
«LuxeStyle Musik (für Reels)». Dieses Werkzeug merkt, wann etwas angekommen ist. Doku: dropship/MEDIEN-EINGANG-2112.md

  python3 tools/medien_eingang.py --schluessel [--json]
      Nur Lese-Endpunkte (kosten nichts). In die Kopfzeile geht ein Platzhalter; liegt ein «Network secret» für den Host, setzt
      der Proxy den echten Schlüssel ein (wir sehen ihn nie). 2xx = da · 401 = fehlt · kennt der Dienst den Schlüssel und fehlt nur
      ein Recht = «da, Recht fehlt» (ElevenLabs 401 missing_permissions / 403 insufficient_permissions, HeyGen 403
      insufficient_api_key_scope / forbidden; je mit Gegenprobe an einem Endpunkt ohne Rechte-Bedarf) · Netzfehler,
      Zeitüberschreitung, 429, 5xx und Antworten, die nicht vom Dienst stammen = «unklar» (nie «fehlt»). Azure: AZURE_SPEECH_KEY aus
      der Umgebung (der Wert wird nie gedruckt). «NEU BEREIT: elevenlabs|heygen» genau einmal bei jedem Schritt nach oben: nicht da →
      «da, Recht fehlt» → «da» → mehr erlaubt (ElevenLabs: bezahlter Plan = Werbung erlaubt · HeyGen: ein Probe-Clip möglich); ein
      «unklar» dazwischen zählt nicht. HeyGen «ein Probe-Clip möglich» nur aus vorhandenem API-Guthaben (billing_type wallet,
      Rest ab PROBE_MIN_GUTHABEN = 5, automatisches Nachladen aus) und nur, solange kein Probe-Clip vermerkt ist. ElevenLabs «fehlt»
      nur bei 401 invalid_api_key / needs_authorization; jede andere 401 (gesperrt, Kontingent) = «unklar». Fehlertexte der Dienste
      kommen gekürzt in Zustand und Ausgabe (Zeichenfolgen, die ein Schlüssel sein könnten, werden zu «[gekürzt]»).
      Zustand: dropship/_medien_eingang.json. Exit 0 auch bei «fehlt».
  python3 tools/medien_eingang.py --probe-clip "<Produkt, Länge>" --preis <USD> --look <avatar_id> --engine <engine>
      Vermerkt den EINEN HeyGen-Probe-Clip, BEVOR er beauftragt wird (dropship/_medien_eingang_probeclip.json, nur einmal anlegbar).
      Exit 0 = vermerkt, jetzt genau einen Clip · 3 = schon einer vermerkt · 4 = kein Clip: die letzte --schluessel-Prüfung
      (höchstens 3 h alt) sagt nicht «ein Probe-Clip möglich», der Preis ist unbekannt (--preis fehlt, nan, 0, negativ), liegt über
      dem Guthaben (HeyGen: 402 insufficient_credit) oder über PROBE_MAX_PREIS = 5, oder die Engine passt nicht zum Look: vor dem
      Vermerk liest GET /v3/avatars/looks/<avatar_id> supported_api_engines; --engine (die Engine, für die der Preis gilt) muss
      darin stehen UND die günstigste davon sein (HG_PREIS_MIN). Der bezahlte Aufruf selbst steht fest in PROBE_AUFTRAG und
      wörtlich im Routine-Text der Doku; bei Exit 0 druckt die Zeile «AUFTRAG:» ihn mit avatar_id, Engine und Auflösung.
      HeyGen «fehlt» nur bei 401 unauthorized; jede andere 401 = «unklar».
  python3 tools/medien_eingang.py --drive-neu <drive_suche.json> [--json]
      Gespeicherte Antwort(en) von mcp__Google_Drive__search_files mit der Abfrage DRIVE_ABFRAGE. Neu = Audio, höchstens 50 MB, im
      Musikordner oder einem seiner Unterordner (aus den Ordner-Einträgen der Suche) oder Titel «LuxeStyle · …», keine alte
      Werbe-Tonspur (LuxeStyle_…_atmo.aac), gültige drive_id, nicht im Ledger dropship/_medien_eingang.tsv, kein anderes Konto als
      das des Musikordners. Eine leere Antwort {} zählt als Seite ohne nextPageToken. Fehlt der Musikordner selbst in der Suche:
      «ABFRAGE PRÜFEN». Je neue Datei: drive_id, Titel, Bytes, createdTime, Namensvorschlag (suno-<kebab>) und Endung.
  python3 tools/medien_eingang.py --pruefen <datei> [--drive-id <id>] [--json]
      Exit 3 «schon da: <datei>» (gleiche Bytes oder gleiche Suno-ID in automation/music/) · Exit 4 «vor Pro-Abo erstellt (kein
      Werberecht)» (eingebettete Erstellzeit oder Drive-Anlage vor PRO_AB) · Exit 5 «von Hand prüfen» (keine Erstellzeit in der
      Datei · Zeit ohne Zeitzone oder reines Datum, das je nach Zeitzone eine Abo-Grenze schneidet · erstellt oder in Drive
      angelegt ab dem bekannten Abo-Ende PRO_BIS · die Zeiten in der Datei widersprechen sich · mit --drive-id: Drive-Anlagezeit
      fehlt oder ist nur ein Datum) · Exit 0 «neu». Mit --drive-id (NEU-Eintrag des letzten --drive-neu; die Grösse
      muss passen) dazu je eine Zeile «LIZENZ: …» und «BESCHREIBUNG: …» für musik_aufnehmen.py — nur belegte Angaben.
  python3 tools/medien_eingang.py --erledigt <drive_id> --status <aufgenommen|verweigert|schon-da|von-hand|fehler> [--titel …] [--bytes N] [--notiz …]
      Hängt eine Ledger-Zeile an; derselbe Aufruf ein zweites Mal ändert nichts. Ausnahme «fehler» (Werkzeugfehler): jeder Aufruf
      zählt als ein Versuch; nach dem ersten bleibt die Datei NEU, erst nach dem zweiten (FEHLER_VERSUCHE) ist sie gesperrt («GESPERRT»). Meldet die Notiz einen Aufruffehler von
      musik_aufnehmen.py (Name, Lizenzangabe, Stimmung, Beschreibung, Datei fehlt …), wird nichts eingetragen: Exit 2 «AUFRUFFEHLER».
  python3 tools/medien_eingang.py --selbsttest     Kopie an anderem Pfad, umgelenkte Pfade, Netz-Attrappe statt Netz (Block N: der echte
                                                   curl-Weg gegen ein falsches curl im PATH), Routine-Text der Doku
  python3 tools/medien_eingang.py --mutation       je Schutzbedingung eine Kopie ohne sie — der Selbsttest MUSS rot werden
                                                   (MEDIEN_EINGANG_MUTANT=<Text> = Teil-Lauf beim Entwickeln, kein Gesamturteil)

Umlenkung (Tests): MEDIEN_EINGANG_ZUSTAND, MEDIEN_EINGANG_LEDGER, MEDIEN_EINGANG_PROBECLIP, LUXE_MUSIK_DIR, LUXE_REPO;
MEDIEN_EINGANG_NETZ_ATTRAPPE=<json> ersetzt das Netz (MEDIEN_EINGANG_NETZ_LOG protokolliert die Anfragen). Nur Standardbibliothek und curl.
Exit: 0 ok · 1 Fehler · 2 ungültige Eingabe oder Aufruffehler · 3 schon da · 4 kein Werberecht bzw. kein Probe-Clip · 5 von Hand prüfen.
"""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unicodedata

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("LUXE_REPO") or os.path.dirname(HIER)

# ------------------------------------------------------------------------------------------------ Festwerte
PLATZHALTER = "platzhalter-proxy"   # der Proxy ersetzt ihn durch den gespeicherten Schlüssel (bewusst kein «test»-Muster)
UA = "luxestyle-medien-eingang/1.0"
CA = "/root/.ccr/ca-bundle.crt"
EL_ABO = "https://api.elevenlabs.io/v1/user/subscription"
EL_MODELLE = "https://api.elevenlabs.io/v1/models"
HG_ICH = "https://api.heygen.com/v3/users/me"              # braucht den Scope account:read (Ersatz für v2/user/remaining_quota)
HG_SCHLUESSEL = "https://api.heygen.com/v3/api_keys/self"  # braucht keinen Scope: Gegenprobe, ob HeyGen den Schlüssel kennt
HG_RECHT_FEHLT = ("insufficient_api_key_scope", "forbidden")   # HeyGen 403: Schlüssel gültig, ihm fehlt ein Recht bzw. der Zugriff
AZ_URL = "https://{region}.tts.speech.microsoft.com/cognitiveservices/voices/list"
EL_TARIF_OHNE_WERBERECHT = ("free", "trial")              # Gratis-Plan: keine kommerzielle Lizenz, auch nicht mit Namensnennung
EL_ABO_OHNE_WERBERECHT = ("free", "free_disabled", "incomplete")
EL_RECHT_FEHLT = ("missing_permissions", "insufficient_permissions", "authorization_error")
MELDEN = ("elevenlabs", "heygen")                          # «NEU BEREIT» nur für Dienste mit Folgearbeit
PROBE_FRISCH_S = 3 * 3600                                  # --probe-clip glaubt nur einer --schluessel-Prüfung, die höchstens so alt ist
# Geldschranke des Probe-Clips (Runde 2, Befund 1). HeyGen nennt den Preis für «POST /v3/videos» nicht vorab (pricing/estimate kennt
# den Aufruf nicht; für dieses Konto antwortet es auch sonst 422 not_estimable, gemessen 21.12.2026). Darum zwei Schranken:
PROBE_MIN_GUTHABEN = 5.0   # «ein Probe-Clip möglich» erst ab so viel API-Guthaben (USD bzw. API-Credits; HeyGen: 1 Credit = 1 USD)
PROBE_MAX_PREIS = 5.0      # teurer darf der EINE Probe-Clip nicht sein; ohne Preis (--preis) gibt es keinen Clip
# Der einzige bezahlte Aufruf, fest vorgegeben (Befund 2): POST https://api.heygen.com/v3/videos mit genau diesem Körper. Die Engine
# steht immer ausdrücklich drin (HeyGen stellt den Standard am 01.01.2027 von Avatar IV auf Avatar 6 um), kommt aber aus
# supported_api_engines des gewählten Looks: eine nicht gelistete Engine lehnt HeyGen mit 400 ab. Die Routine-Zeile muss gleich lauten (R14).
PROBE_AUFTRAG = ('{"type": "avatar", "avatar_id": "<avatar_id>", "script": "<Text>", "voice_id": "<voice_id>", '
                 '"engine": {"type": "<engine>"}, "resolution": "<resolution>", "aspect_ratio": "9:16"}')
HG_LOOK = "https://api.heygen.com/v3/avatars/looks/{look}"
# Die Look-Liste der Routine: nur öffentliche HeyGen-Figuren (nie die eigenen des Kontos) und nur die Art mit der günstigsten Engine.
HG_LOOKS_LISTE = "https://api.heygen.com/v3/avatars/looks?ownership=public&avatar_type=digital_twin&limit=50"
HG_LOOK_ID = re.compile(r"[A-Za-z0-9_-]{8,100}")
# Listenpreise in USD je Minute (self serve) nach Look-Art und Engine: help.heygen.com/en/articles/10060327, Seitenstand 15.12.2026,
# gelesen 22.12.2026. Sie ordnen nur, welche Engine die günstigste ist; der Preis für das Geld-Tor kommt weiter vom Betreiber (--preis).
HG_PREIS_MIN = {("digital_twin", "avatar_iii"): 0.60, ("studio_avatar", "avatar_iii"): 0.99, ("photo_avatar", "avatar_iii"): 0.99,
                ("photo_avatar", "avatar_iv"): 2.31, ("digital_twin", "avatar_iv"): 4.83, ("studio_avatar", "avatar_iv"): 4.83,
                ("digital_twin", "heygen-avatar-6-turbo"): 3.00, ("photo_avatar", "heygen-avatar-6-turbo"): 3.00,
                ("digital_twin", "heygen-avatar-6"): 6.00, ("photo_avatar", "heygen-avatar-6"): 6.00,
                ("digital_twin", "avatar_v"): 7.20}
# Auflösung je Engine: Avatar 6 rendert nur 1080p/2K (developers.heygen.com/docs/models/avatar-6), die übrigen nehmen 720p.
HG_AUFLOESUNG = {"avatar_iii": "720p", "avatar_iv": "720p", "avatar_v": "720p",
                 "heygen-avatar-6-turbo": "1080p", "heygen-avatar-6": "1080p"}
HG_SCHLUESSEL_FEHLT = ("unauthorized",)   # nur diese HeyGen-401 heisst «Schlüssel fehlt oder ungültig» (developers.heygen.com/docs/error-codes)
EL_SCHLUESSEL_FEHLT = ("invalid_api_key", "needs_authorization")   # nur diese 401 heissen «Schlüssel fehlt oder ungültig» (Befund 6)
FEHLER_VERSUCHE = 2        # so oft darf musik_aufnehmen.py an einem Lied mit einem Werkzeugfehler scheitern, bevor es gesperrt ist (Befund 3)
FREMD_OPTIONEN = ("--max-time", "--data-binary")                    # curl-Optionen, die der Routine-Text nennt (R12)
TOKEN = re.compile(r"[A-Za-z0-9_\-+/=.~]{12,}")                     # Zeichenfolge, die ein Schlüssel sein könnte (Befund 5)

MUSIK_ORDNER_ID = "1ygbZYokclJeYuT52ynfUIG_KNQtFM20d"     # Drive «LuxeStyle Musik (für Reels)»
ORDNER_MIME = "application/vnd.google-apps.folder"
# Die Abfrage, deren Antwort --drive-neu erwartet (Routine-Text der Doku = wörtlich dieselbe Zeile; der Selbsttest vergleicht):
# Audio und Ordner unter dem Musikordner (Unterordner zählen mit) oder mit «LuxeStyle» im Titel, nur Dateien des Betreiber-Kontos.
DRIVE_ABFRAGE = (f"('{MUSIK_ORDNER_ID}' in ancestors or title contains 'LuxeStyle ·') and "
                 f"(mimeType contains 'audio/' or mimeType = '{ORDNER_MIME}') and owner = 'me'")
TITEL_PRAEFIX = re.compile(r"^\s*LuxeStyle\s*[·•⋅∙]\s*")   # «LuxeStyle · …» (auch mit ähnlichem Punkt)
ATMO = re.compile(r"^\s*LuxeStyle_.+_atmo\.aac\s*$", re.I)   # alte Werbe-Tonspuren vom Mai 2026, keine Suno-Lieder
AUDIO_ENDUNG = re.compile(r"\.(wav|wave|mp3|m4a|aac|flac|ogg|oga|opus|aif|aiff|wma)\s*$", re.I)
MAX_BYTES = 50 * 1024 * 1024
GRUND_FREMD = "weder im Musikordner (oder einem Unterordner) noch Titel «LuxeStyle · …»"
SEED = dict(drive_id="1CCXDXV4g58ofswZp_lb2n5MDt7iocI7U", titel="LuxeStyle · Licht auf Gold.wav", bytes="3162622",
            status="uebernommen-suno-lauf-2112",
            notiz="anderer Lauf 21.12.2026: automation/music/suno-licht-auf-gold.wav (sha256 a7af3a1ba3a5…)")
LEDGER_KOPF = ("zeit_utc", "drive_id", "titel", "bytes", "status", "notiz")
STATUS_ERLEDIGT = ("aufgenommen", "verweigert", "schon-da", "von-hand", "fehler")
# Meldungen von tools/musik_aufnehmen.py (Exit 2), die einen Fehler im AUFRUF melden, nicht im Lied: nie als «verweigert»/«fehler»
# ins Ledger (jede Zeile macht die Datei für immer «bekannt» — ein falsch gebauter Aufruf sperrte sonst ein gutes Lied).
AUFRUFFEHLER = re.compile(r"kein kebab-Name|Quelle «[^»]*» unbekannt|Lizenzangabe|--stimmung fehlt|gibt es nicht — Schlüssel aus "
                          r"_stimmung\.json|Beschreibung/Stimme: eine Zeile|Datei fehlt|liegt schon mit anderem Inhalt|"
                          r"_stimmung\.json fehlt|in keinem Pool wählbar")
# Gründe, die im LIED liegen (werden eingetragen). Der Selbsttest liest tools/musik_aufnehmen.py und verlangt, dass JEDE seiner
# Verweigert-Meldungen in genau eine der beiden Klassen fällt — eine neue Meldung dort macht den Selbsttest rot, statt still falsch zu laufen.
LIED_GRUND = re.compile(r"^Format: |^Dauer |^still: |^Clipping: |^Tempo unsicher|steht in _gesperrt\.txt")
DRIVE_ID = re.compile(r"[A-Za-z0-9_-]{10,128}")
GRUND_EIGNER = "gehört einem anderen Konto als der Musikordner"
PRO_AB = dt.datetime(2026, 12, 20, 13, 55, tzinfo=dt.timezone.utc)   # Suno Pro des Betreibers: Werberecht nur für Lieder ab hier
# Belegt ist «Abo bis 20.01.2027» (dropship/SUNO-MUSIK-2112.md), nur das Datum: der 20.01. selbst zählt vorsichtshalber nicht mehr.
# Verlängert sich das Abo: Quittung ansehen, dann PRO_BIS und ABO_BELEG hier nachtragen (die Tests rechnen relativ zu PRO_BIS).
PRO_BIS = dt.datetime(2027, 1, 20, tzinfo=dt.timezone.utc)
ABO_BELEG = "Quittung vom 20.12.2026 im Gmail des Betreibers, dropship/SUNO-MUSIK-2112.md"
ZONE_VOR, ZONE_NACH = dt.timedelta(hours=14), dt.timedelta(hours=12)   # eine Zeit ohne Zeitzone kann Ortszeit sein: UTC+14 … UTC−12
SUNO_BEDINGUNGEN = ("Suno-Terms (Fassung 03.09.2026) «Pro and Premier Accounts» + «Permitted Commercial Use» (https://suno.com/terms, "
                    "https://help.suno.com/en/articles/9601665, https://help.suno.com/en/articles/2416769)")
FUNDORT_TEXT = {"musikordner": "im Drive-Musikordner «LuxeStyle Musik (für Reels)»",
                "unterordner": "in einem Unterordner des Drive-Musikordners «LuxeStyle Musik (für Reels)»",
                "titel": "gefunden über den Titel «LuxeStyle · …», ausserhalb des Musikordners"}
UNSICHER = '"$`\\'          # Zeichen, die in einem Shell-Argument in Anführungszeichen stören (Beschreibung aus dem Drive-Titel)
FENSTER = 1024 * 1024        # Kopf und Schwanz einer Audiodatei: dort liegen LIST/INFO, ID3 und der C2PA-Block
AUDIO_ENDUNGEN = (".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".aif", ".aiff")
UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
UMLAUTE_ZERLEGT = (("a\u0308", "ae"), ("o\u0308", "oe"), ("u\u0308", "ue"), ("A\u0308", "Ae"), ("O\u0308", "Oe"), ("U\u0308", "Ue"))
UMLAUTE = UMLAUTE_ZERLEGT + (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Ä", "Ae"), ("Ö", "Oe"), ("Ü", "Ue"), ("ß", "ss"), ("ẞ", "SS"))
MIME_ENDUNG = {"audio/wav": ".wav", "audio/x-wav": ".wav", "audio/wave": ".wav", "audio/vnd.wave": ".wav", "audio/mpeg": ".mp3",
               "audio/mp3": ".mp3", "audio/mp4": ".m4a", "audio/x-m4a": ".m4a", "audio/aac": ".aac", "audio/flac": ".flac",
               "audio/x-flac": ".flac", "audio/ogg": ".ogg"}


class Eingabe(Exception):
    """Ungültige Eingabe (Exit 2)."""


# ------------------------------------------------------------------------------------------------ Pfade, Ausgabe, Geheimnisse
def pfad_zustand():
    return os.environ.get("MEDIEN_EINGANG_ZUSTAND") or os.path.join(REPO, "dropship", "_medien_eingang.json")


def pfad_ledger():
    return os.environ.get("MEDIEN_EINGANG_LEDGER") or os.path.join(REPO, "dropship", "_medien_eingang.tsv")


def pfad_probeclip():
    return os.environ.get("MEDIEN_EINGANG_PROBECLIP") or os.path.join(REPO, "dropship", "_medien_eingang_probeclip.json")


def musik_dir():
    return os.environ.get("LUXE_MUSIK_DIR") or os.path.join(REPO, "automation", "music")


def jetzt():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def iso(d):
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def schwaerzen(text):
    """Platzhalter und Azure-Schlüssel kommen nie in eine Ausgabe oder Datei — auch nicht, wenn ein Dienst sie im Fehlertext spiegelt."""
    for w in (PLATZHALTER, (os.environ.get("AZURE_SPEECH_KEY") or "").strip()):
        if len(w) >= 4:
            text = text.replace(w, "***")
    return text


def _meldung(text, laenge=200):
    """Fehlertext eines Dienstes für Zustand und Ausgabe (beides wird committet). Den echten Schlüssel setzt der Proxy ein; spiegelt
    ein Dienst ihn im Fehlertext, erkennen wir ihn nicht am Wert. Darum wird jede Zeichenfolge gekürzt, die ein Schlüssel sein
    könnte: ab 12 Zeichen mit Buchstaben UND Ziffern, oder ab 32 Zeichen. Gewöhnliche Wörter bleiben lesbar."""
    def kurz(m):
        w = m.group(0)
        return "[gekürzt]" if len(w) >= 32 or (re.search(r"\d", w) and re.search(r"[A-Za-z]", w)) else w
    return TOKEN.sub(kurz, str(text or ""))[:laenge]


def _fehlercode(text):
    """error.code eines Dienstes: ein Name aus kurzen Kleinbuchstaben-Wörtern bleibt ganz (HeyGen hat Codes über 31 Zeichen, die
    _meldung als möglichen Schlüssel kürzte), alles andere geht durch _meldung."""
    w = str(text or "")
    return w if re.fullmatch(r"[a-z]{1,16}(_[a-z]{1,16}){0,9}", w) else _meldung(w, 60)


def aus(text=""):
    print(schwaerzen(str(text)))


def json_text(obj):
    return schwaerzen(json.dumps(obj, ensure_ascii=False, indent=1))


def _json(text):
    try:
        return json.loads(text)
    except (TypeError, ValueError):
        return None


def schreibe_atomar(pfad, text):
    os.makedirs(os.path.dirname(os.path.abspath(pfad)), exist_ok=True)
    tmp = pfad + ".neu"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, pfad)


def zustand_lesen():
    try:
        with open(pfad_zustand(), encoding="utf-8") as f:
            z = json.load(f)
    except (OSError, ValueError):
        return {}
    return z if isinstance(z, dict) else {}


def zahl(x):
    """Schweizer Schreibweise: 28'000 · 12.50"""
    if isinstance(x, float) and not x.is_integer():
        return f"{x:,.2f}".replace(",", "'")
    return f"{int(x):,}".replace(",", "'")


def _zahl_ok(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def sha256(pfad):
    h = hashlib.sha256()
    with open(pfad, "rb") as f:
        for teil in iter(lambda: f.read(1 << 20), b""):
            h.update(teil)
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------ Netz (curl, eine Kopfzeile über stdin)
def abruf(url, kopf, wert, zeit=20):
    """GET mit EINER Kopfzeile. Der Kopfwert geht über stdin an curl (steht so in keiner Prozessliste).
    → dict(code=int|None, body=str, fehler=str|None); code None = keine HTTP-Antwort (Netz, Zeitüberschreitung, Proxy)."""
    attrappe = os.environ.get("MEDIEN_EINGANG_NETZ_ATTRAPPE")
    if attrappe:
        return _attrappe(attrappe, url, kopf, wert)
    td = tempfile.mkdtemp(prefix="_medien_eingang_")
    try:
        ziel = os.path.join(td, "antwort")
        cmd = ["curl", "-sS", "--max-time", str(zeit), "-A", UA, "-H", "@-", "-o", ziel, "-w", "%{http_code}", url]
        ca = os.environ.get("CURL_CA_BUNDLE") or (CA if os.path.exists(CA) else "")
        if ca:
            cmd[1:1] = ["--cacert", ca]
        try:
            r = subprocess.run(cmd, input=f"{kopf}: {wert}\n", capture_output=True, text=True, timeout=zeit + 15)
        except (OSError, subprocess.TimeoutExpired) as e:
            return dict(code=None, body="", fehler=f"curl {type(e).__name__}")
        try:
            with open(ziel, encoding="utf-8", errors="replace") as f:
                body = f.read(500_000)
        except OSError:
            body = ""
        code = int(r.stdout.strip()) if r.stdout.strip().isdigit() else 0
        if r.returncode != 0 or not code:
            return dict(code=None, body=body, fehler=f"curl Exit {r.returncode}: {r.stderr.strip()[:160]}")
        return dict(code=code, body=body, fehler=None)
    finally:
        shutil.rmtree(td, ignore_errors=True)


def _attrappe(pfad, url, kopf, wert):
    """Selbsttest: Antworten aus einer JSON-Datei statt Netz; jede Anfrage samt Kopfzeile ins Protokoll MEDIEN_EINGANG_NETZ_LOG."""
    log = os.environ.get("MEDIEN_EINGANG_NETZ_LOG")
    if log:
        with open(log, "a", encoding="utf-8") as f:
            f.write(json.dumps(dict(url=url, kopf=kopf, wert=wert), ensure_ascii=False) + "\n")
    with open(pfad, encoding="utf-8") as f:
        a = json.load(f).get(url)
    if not isinstance(a, dict) or not a.get("code"):
        return dict(code=None, body="", fehler=(a or {}).get("fehler") or "Attrappe: keine Antwort hinterlegt")
    b = a.get("body", "")
    return dict(code=int(a["code"]), body=b if isinstance(b, str) else json.dumps(b), fehler=None)


def _ohne_antwort(a):
    """Keine HTTP-Antwort (Netz, Zeitüberschreitung, Proxy) → «unklar», nie «fehlt»."""
    return dict(status="unklar", http=None, grund=f"Netzfehler ({a['fehler']})") if a["code"] is None else None


# ------------------------------------------------------------------------------------------------ ElevenLabs
def _unix_utc(v):
    try:
        return dt.datetime.fromtimestamp(int(v), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def _detail(j):
    d = j.get("detail") if isinstance(j, dict) else None
    return d if isinstance(d, dict) else {}


def _recht_fehlt(a):
    """Der Dienst kennt den Schlüssel, ihm fehlt nur ein Recht (401 missing_permissions bzw. 403 insufficient_permissions)."""
    return a["code"] in (401, 403) and any(m in a["body"] for m in EL_RECHT_FEHLT)


def elevenlabs():
    a = abruf(EL_ABO, "xi-api-key", PLATZHALTER)
    x = _ohne_antwort(a)
    if x:
        return x
    j = _json(a["body"])
    if 200 <= a["code"] < 300:
        if not isinstance(j, dict) or not j.get("tier"):
            return dict(status="unklar", http=a["code"], grund="Antwort ohne Feld «tier»")
        tarif, abo = str(j["tier"]).lower(), str(j.get("status") or "").lower()
        n, lim = j.get("character_count"), j.get("character_limit")
        return dict(status="da", http=a["code"], kennzahlen=dict(
            plan=tarif, abo_status=abo or None,
            kommerziell=tarif not in EL_TARIF_OHNE_WERBERECHT and abo not in EL_ABO_OHNE_WERBERECHT,
            zeichen_verbraucht=n, zeichen_limit=lim,
            zeichen_frei=lim - n if isinstance(n, int) and isinstance(lim, int) else None,
            reset_utc=_unix_utc(j.get("next_character_count_reset_unix"))))
    if a["code"] in (401, 403) and not isinstance(j, dict):
        return dict(status="unklar", http=a["code"], grund=f"{a['code']} ohne Antwort des Dienstes (Proxy?)")
    roh = str(_detail(j).get("message") or "")[:400]
    meldung = _meldung(roh)
    if _recht_fehlt(a):
        b = abruf(EL_MODELLE, "xi-api-key", PLATZHALTER)          # zweite Probe: kennt der Dienst den Schlüssel wirklich?
        bestaetigt = None if b["code"] is None else (200 <= b["code"] < 300 or _recht_fehlt(b))
        if bestaetigt is False:
            return dict(status="unklar", http=a["code"], meldung=meldung,
                        grund=f"widersprüchlich: Abo-Abfrage «Recht fehlt», Modell-Abfrage HTTP {b['code']}")
        recht = re.search(r"permission\s+([a-z_]+)", roh)
        return dict(status="da, Recht fehlt", http=a["code"], meldung=meldung, kennzahlen=dict(
            plan=None, kommerziell=None, fehlendes_recht=recht.group(1) if recht else None, bestaetigt=bestaetigt))
    if a["code"] == 401:
        d = _detail(j)
        kennung = _meldung(d.get("status") or d.get("code") or "401", 60)
        if kennung in EL_SCHLUESSEL_FEHLT:
            return dict(status="fehlt", http=401, grund=kennung, meldung=meldung)
        # 401 aus einem anderen Grund (gesperrt, Kontingent, ungewöhnliche Aktivität): der Schlüssel kann gültig sein → nie «fehlt»
        return dict(status="unklar", http=401, meldung=meldung,
                    grund=f"401 «{kennung}» (nicht «Schlüssel fehlt»: der Dienst lehnt aus einem anderen Grund ab)")
    return dict(status="unklar", http=a["code"], grund=f"HTTP {a['code']}")


# ------------------------------------------------------------------------------------------------ HeyGen
def heygen_geld(d):
    """→ dict(guthaben, einheit, probe_clip, warum, …). Ein Probe-Clip nur aus VORHANDENEM API-Guthaben: billing_type «wallet»,
    remaining_balance > 0 und kein automatisches Nachladen (ein Nachladen wäre eine Zahlung). Abo-Credits zählen für API-Schlüssel
    nicht (HeyGen: plan_credit gilt nur für OAuth-Apps und MCP-Clients), nutzungsbasiert wird nachträglich belastet (kein Guthaben)."""
    art = d.get("billing_type")
    if art == "wallet":
        w = d.get("wallet") if isinstance(d.get("wallet"), dict) else {}
        v = w.get("remaining_balance") if _zahl_ok(w.get("remaining_balance")) else None
        ar = w.get("auto_reload")       # fehlt/null = nicht eingerichtet · {"enabled": false} = aus · alles andere = an oder unklar
        nachladen = not (ar is None or (isinstance(ar, dict) and ar.get("enabled") is False))
        warum = ("API-Guthaben unbekannt" if v is None else "kein API-Guthaben" if v <= 0
                 else "automatisches Nachladen an oder unklar (ein Clip könnte nachladen = Zahlung)" if nachladen
                 else f"API-Guthaben unter {zahl(PROBE_MIN_GUTHABEN)} (Mindestguthaben für einen Probe-Clip)" if v < PROBE_MIN_GUTHABEN
                 else None)
        return dict(guthaben=v, einheit="USD" if w.get("currency") == "usd" else "API-Credits", nachladen=nachladen,
                    unter_mindest=v is not None and 0 < v < PROBE_MIN_GUTHABEN, probe_clip=warum is None, warum=warum)
    if art == "subscription":
        s = d.get("subscription") if isinstance(d.get("subscription"), dict) else {}
        cr = s.get("credits") if isinstance(s.get("credits"), dict) else {}
        werte = [cr[k].get("remaining") for k in ("premium_credits", "add_on_credits") if isinstance(cr.get(k), dict)]
        werte = [v for v in werte if _zahl_ok(v)]
        return dict(guthaben=None, einheit="Plan-Credits", plan=s.get("plan"), plan_credits=sum(werte) if werte else None,
                    probe_clip=False, warum="Abo-Credits gelten nicht für API-Schlüssel")
    if art == "usage_based":
        u = d.get("usage_based") if isinstance(d.get("usage_based"), dict) else {}
        return dict(guthaben=None, einheit="USD", ausgaben=u.get("spending_current_usd"), deckel=u.get("spending_cap_usd"),
                    probe_clip=False, warum="nutzungsbasiert: wird nachträglich belastet, kein Guthaben")
    return dict(guthaben=None, einheit=None, probe_clip=False, warum=f"Abrechnung «{art}» unbekannt")


def heygen():
    a = abruf(HG_ICH, "X-Api-Key", PLATZHALTER)
    x = _ohne_antwort(a)
    if x:
        return x
    j = _json(a["body"])
    if 200 <= a["code"] < 300:
        daten = j.get("data") if isinstance(j, dict) else None
        if not isinstance(daten, dict):
            return dict(status="unklar", http=a["code"], grund="Antwort ohne «data»")
        return dict(status="da", http=a["code"], kennzahlen=dict(billing_type=daten.get("billing_type"), **heygen_geld(daten)))
    if a["code"] in (401, 403):
        fehler_obj = j.get("error") if isinstance(j, dict) else None
        if not isinstance(fehler_obj, dict):
            return dict(status="unklar", http=a["code"], grund=f"{a['code']} ohne Antwort des Dienstes (Proxy?)")
        code, roh = _fehlercode(fehler_obj.get("code") or a["code"]), str(fehler_obj.get("message") or "")[:400]
        meldung = _meldung(roh)
        if a["code"] == 401:
            if code in HG_SCHLUESSEL_FEHLT:
                return dict(status="fehlt", http=401, grund=code, meldung=meldung)
            # z. B. api_key_owner_workspace_access_revoked: den Schlüssel gibt es, HeyGen lehnt aus einem anderen Grund ab
            return dict(status="unklar", http=401, meldung=meldung,
                        grund=f"401 «{code}» (nicht «Schlüssel fehlt»: der Dienst lehnt aus einem anderen Grund ab)")
        b = abruf(HG_SCHLUESSEL, "X-Api-Key", PLATZHALTER)       # 403: kennt HeyGen den Schlüssel? (Endpunkt ohne Scope-Bedarf)
        jb = _json(b["body"])
        if b["code"] is None:
            bestaetigt = None
        elif 200 <= b["code"] < 300 and isinstance(jb, dict) and isinstance(jb.get("data"), dict):
            bestaetigt = True
        elif (b["code"] == 401 and isinstance(jb, dict) and isinstance(jb.get("error"), dict)
              and jb["error"].get("code") in HG_SCHLUESSEL_FEHLT):
            bestaetigt = False
        else:
            bestaetigt = None
        if bestaetigt is False:
            return dict(status="unklar", http=403, meldung=meldung,
                        grund=f"widersprüchlich: users/me «{code}», api_keys/self HTTP 401")
        if bestaetigt is None and code not in HG_RECHT_FEHLT:
            return dict(status="unklar", http=403, grund=f"HTTP 403 ({code})", meldung=meldung)
        scope = re.search(r"\b[a-z_]+:(?:read|write)\b", roh)
        info = jb["data"] if bestaetigt else {}
        return dict(status="da, Recht fehlt", http=403, grund=code, meldung=meldung, kennzahlen=dict(
            fehlendes_recht=scope.group(0) if scope else ("account:read" if code == "insufficient_api_key_scope" else f"Zugriff ({code})"),
            bestaetigt=bestaetigt, scope_mode=info.get("scope_mode"),
            scopes=[str(s) for s in info["scopes"]][:20] if isinstance(info.get("scopes"), list) else None,
            guthaben=None, probe_clip=False))
    return dict(status="unklar", http=a["code"], grund=f"HTTP {a['code']}" + (" (Endpunkt weg? Doku prüfen)" if a["code"] == 404 else ""))


# ------------------------------------------------------------------------------------------------ Azure (Schlüssel aus der Umgebung)
def azure():
    k = (os.environ.get("AZURE_SPEECH_KEY") or "").strip()
    region = (os.environ.get("AZURE_SPEECH_REGION") or "").strip().lower()
    region = region if re.fullmatch(r"[a-z0-9]{3,40}", region) else "switzerlandnorth"
    if not k:
        return dict(status="fehlt", region=region, grund="AZURE_SPEECH_KEY nicht gesetzt")
    a = abruf(AZ_URL.format(region=region), "Ocp-Apim-Subscription-Key", k)
    x = _ohne_antwort(a)
    if x:
        return dict(x, region=region)
    j = _json(a["body"])
    if 200 <= a["code"] < 300 and isinstance(j, list):
        loc = [str(v.get("Locale") or "") for v in j if isinstance(v, dict)]
        return dict(status="da", http=a["code"], region=region, kennzahlen=dict(
            stimmen=len(loc), deutsch=sum(l.startswith("de-") for l in loc), schweiz=loc.count("de-CH")))
    if a["code"] == 401:
        e = j.get("error") if isinstance(j, dict) and isinstance(j.get("error"), dict) else {}
        return dict(status="abgelehnt", http=401, region=region, grund="Schlüssel abgelehnt (401)", meldung=_meldung(e.get("message")))
    return dict(status="unklar", http=a["code"], region=region, grund=f"HTTP {a['code']}")


# ------------------------------------------------------------------------------------------------ Kurzzeilen und --schluessel
def _hg_geld_text(k):
    art = k.get("billing_type")
    if art == "wallet":
        g = k.get("guthaben")
        t = f"API-Guthaben {zahl(g)} {k.get('einheit')}" if g is not None else "API-Guthaben unbekannt"
        return (t + (f" (unter {zahl(PROBE_MIN_GUTHABEN)} für einen Probe-Clip)" if k.get("unter_mindest") else "")
                + (", automatisches Nachladen an oder unklar" if k.get("nachladen") else ""))
    if art == "subscription":
        pc = k.get("plan_credits")
        return f"Abo {k.get('plan') or '?'}" + (f", {zahl(pc)} Plan-Credits" if pc is not None else "") + " (gelten nicht für API-Schlüssel)"
    if art == "usage_based":
        return "nutzungsbasiert (wird nachträglich belastet, kein Guthaben)"
    return f"Abrechnung «{art}» unbekannt"


def zeile(name, e):
    k, s = e.get("kennzahlen") or {}, e["status"]
    if name == "elevenlabs" and s == "da":
        teile = ["da", f"Plan {k.get('plan')}"]
        if k.get("kommerziell"):
            teile.append("Werbung erlaubt")
            if k.get("zeichen_frei") is not None:
                teile.append(f"{zahl(k['zeichen_frei'])} Zeichen frei")
        else:
            teile.append("nur Hörproben (kein Werberecht)")
        if k.get("abo_status") in ("past_due", "incomplete"):
            teile.append("Zahlung offen")
        return "ELEVENLABS: " + " · ".join(teile)
    if name == "elevenlabs" and s == "da, Recht fehlt":
        return (f"ELEVENLABS: da, Recht fehlt · Schlüssel kommt an, ihm fehlt das Recht «{k.get('fehlendes_recht') or 'user_read'}» · "
                "Plan unbekannt → nur Hörproben · " + ("bestätigt (/v1/models)" if k.get("bestaetigt") else "Bestätigung offen"))
    if name == "heygen" and s == "da":
        teile = ["da", _hg_geld_text(k)]
        if k.get("probe_clip_vermerkt"):
            teile.append(f"Probe-Clip schon vermerkt ({k['probe_clip_vermerkt']})")
        return "HEYGEN: " + " · ".join(teile) + (" → ein Probe-Clip möglich" if k.get("probe_clip") else " → nur auflisten")
    if name == "heygen" and s == "da, Recht fehlt":
        return (f"HEYGEN: da, Recht fehlt · Schlüssel kommt an, ihm fehlt «{k.get('fehlendes_recht')}» · Guthaben unbekannt → nur auflisten · "
                + ("bestätigt (/v3/api_keys/self)" if k.get("bestaetigt") else "Bestätigung offen"))
    if name == "azure" and s == "da":
        return f"AZURE: da · {k.get('stimmen')} Stimmen ({k.get('deutsch')} Deutsch, {k.get('schweiz')} Schweiz) · Region {e.get('region')}"
    if name == "azure" and s == "abgelehnt":
        return "AZURE: Schlüssel abgelehnt (401)"
    if s == "fehlt":
        normal = {"elevenlabs": "invalid_api_key", "heygen": "unauthorized"}.get(name)
        return f"{name.upper()}: fehlt" + ("" if e.get("grund") == normal else f" ({e.get('grund')})")
    return f"{name.upper()}: {s} · {e.get('grund')}"


def probeclip_lesen():
    """Vermerk des EINEN Probe-Clips → dict oder None. Ein unlesbarer Vermerk gilt als vorhanden (lieber kein zweiter Clip)."""
    try:
        with open(pfad_probeclip(), encoding="utf-8") as f:
            v = json.load(f)
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        return dict(utc="?", notiz="Vermerk unlesbar")
    return v if isinstance(v, dict) else dict(utc="?", notiz="Vermerk unlesbar")


def stufe(name, e):
    """Wie viel ein Dienst hergibt: 0 nicht da · 1 da, Recht fehlt · 2 da · 3 da und mehr erlaubt (ElevenLabs: Werbung erlaubt ·
    HeyGen: ein Probe-Clip möglich). «NEU BEREIT» kommt bei jedem Schritt nach oben genau einmal."""
    if e["status"] == "da, Recht fehlt":
        return 1
    if e["status"] != "da":
        return 0
    k = e.get("kennzahlen") or {}
    return 3 if k.get("kommerziell" if name == "elevenlabs" else "probe_clip") is True else 2


def schluessel(als_json):
    alt = zustand_lesen()
    alt_d = alt.get("dienste") if isinstance(alt.get("dienste"), dict) else {}
    t = jetzt()
    vermerk = probeclip_lesen()
    neu_bereit, dienste = [], {}
    for name, e in (("elevenlabs", elevenlabs()), ("heygen", heygen()), ("azure", azure())):
        v = alt_d.get(name) if isinstance(alt_d.get(name), dict) else {}
        letzter = v.get("letzter_bekannter")
        if name == "heygen" and e["status"] == "da" and vermerk is not None:   # der EINE Probe-Clip ist schon vermerkt
            e["kennzahlen"].update(probe_clip=False, probe_clip_vermerkt=str(vermerk.get("utc") or "?"))
        # Stufe des letzten BEKANNTEN Stands (ein «unklar» dazwischen ändert sie nicht); Zustand ohne «stufe» = Fassung vor Runde 1
        alt_stufe = v["stufe"] if type(v.get("stufe")) is int else {"da": 2, "da, Recht fehlt": 1}.get(letzter, 0)
        st = alt_stufe if e["status"] == "unklar" else stufe(name, e)
        if name in MELDEN and st > alt_stufe:
            neu_bereit.append(name)
        e["stufe"] = st
        e["letzter_bekannter"] = letzter if e["status"] == "unklar" else e["status"]
        e["seit_utc"] = v.get("seit_utc") if v.get("status") == e["status"] and v.get("seit_utc") else t
        e["bereit_gemeldet_utc"] = t if name in neu_bereit else v.get("bereit_gemeldet_utc")
        e["zeile"] = zeile(name, e)
        dienste[name] = e
    alt.update(zeit_utc=t, dienste=dienste)
    schreibe_atomar(pfad_zustand(), json_text(alt) + "\n")
    # erst gespeichert, dann gemeldet: scheitert das Speichern, kommt «NEU BEREIT» beim nächsten Lauf — nie zweimal
    if als_json:
        aus(json_text(dict(zeit_utc=t, neu_bereit=neu_bereit, dienste=dienste)))
        return 0
    for n in neu_bereit:
        aus(f"NEU BEREIT: {n}")
    for e in dienste.values():
        aus(e["zeile"])
    return 0


# ------------------------------------------------------------------------------------------------ --probe-clip (der EINE bezahlte Clip)
def _alter_s(zeit):
    try:
        d = dt.datetime.strptime(str(zeit), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return None
    return (dt.datetime.now(dt.timezone.utc) - d).total_seconds()


def guenstigste_engine(art, engines):
    """Die günstigste Engine eines Looks nach Listenpreis → Name oder None (keine bekannte Engine für diese Look-Art)."""
    bekannt = [(HG_PREIS_MIN[(art, e)], e) for e in engines if (art, e) in HG_PREIS_MIN]
    return min(bekannt)[1] if bekannt else None


def look_pruefen(look, engine):
    """GET auf den Look (kostet nichts) → None, wenn «engine» für ihn geht und die günstigste ist, sonst der Grund in Worten."""
    a = abruf(HG_LOOK.format(look=look), "X-Api-Key", PLATZHALTER)
    if a["code"] is None:
        return f"der Look ist nicht prüfbar (Netzfehler: {a['fehler']})"
    j = _json(a["body"])
    d = j.get("data") if isinstance(j, dict) else None
    if a["code"] != 200 or not isinstance(d, dict):
        return f"HeyGen kennt den Look nicht oder antwortet nicht brauchbar (HTTP {a['code']})"
    if d.get("id") != look:
        return "die Antwort gehört nicht zum angefragten Look"
    if d.get("status") not in (None, "completed"):     # status gibt es nur bei eigenen Avataren (processing, failed)
        return "der Look ist noch nicht fertig"
    engines = [e for e in d.get("supported_api_engines") or [] if isinstance(e, str)]
    if engine not in engines:
        return (f"der Look unterstützt die Engine «{engine}» nicht (HeyGen antwortete mit 400); er kann: "
                + (", ".join(engines) or "keine Angabe"))
    billig = guenstigste_engine(d.get("avatar_type"), engines)
    if engine != billig:
        return f"«{engine}» ist nicht die günstigste Engine dieses Looks, das ist «{billig}» (Preis beim Betreiber für diese Engine holen)"
    return None


def probe_clip(notiz, preis=None, look=None, engine=None):
    """Vermerkt den Probe-Clip VOR dem bezahlten Auftrag. Die Datei wird exklusiv angelegt: ein zweiter Vermerk ist unmöglich, auch
    wenn der HeyGen-Schlüssel kurz fehlt und wiederkommt (dann meldet --schluessel zwar wieder «NEU BEREIT: heygen», aber kein Clip).
    Preis-Tor (Runde 2): ohne bekannten Preis, mit einem Preis über dem Guthaben oder über PROBE_MAX_PREIS gibt es keinen Vermerk —
    sonst wäre der EINE Vermerk verbraucht und HeyGen lehnte den Clip mit 402 insufficient_credit ab.
    Engine-Tor: ohne Look und Engine, oder wenn der Look die Engine nicht kann (HeyGen: 400), ebenfalls kein Vermerk."""
    notiz = (notiz or "").strip()
    if not 3 <= len(notiz) <= 200 or re.search(r"[\t\r\n]", notiz):
        raise Eingabe("--probe-clip braucht eine kurze Notiz in einer Zeile (Produkt, Länge), 3–200 Zeichen")
    z = zustand_lesen()
    hg = z["dienste"].get("heygen") if isinstance(z.get("dienste"), dict) else None
    hg = hg if isinstance(hg, dict) else {}
    k = hg.get("kennzahlen") if isinstance(hg.get("kennzahlen"), dict) else {}
    if hg.get("status") != "da" or k.get("probe_clip") is not True:
        aus(f"KEIN PROBE-CLIP: die letzte Prüfung sagt «{hg.get('zeile') or 'keine HEYGEN-Zeile — erst --schluessel'}»")
        return 4
    alter = _alter_s(z.get("zeit_utc"))
    if alter is None or alter > PROBE_FRISCH_S:
        aus("KEIN PROBE-CLIP: die letzte --schluessel-Prüfung ist älter als 3 Stunden — erst neu prüfen")
        return 4
    g = k.get("guthaben")
    if preis is None or not (_zahl_ok(preis) and math.isfinite(preis) and preis > 0):
        aus("KEIN PROBE-CLIP: Preis unbekannt — der Clip braucht einen bekannten Preis (--preis <Betrag in USD>). HeyGen nennt ihn "
            "für POST /v3/videos nicht vorab; ohne Preis vom Betreiber (https://platform.heygen.com/pricing) keinen Clip")
        return 4
    if not _zahl_ok(g) or preis > g:
        aus(f"KEIN PROBE-CLIP: der Clip kostet {zahl(preis)}, das API-Guthaben ist {zahl(g) if _zahl_ok(g) else 'unbekannt'} "
            f"{k.get('einheit') or ''} — HeyGen würde ihn mit 402 insufficient_credit ablehnen".replace("  ", " "))
        return 4
    if preis > PROBE_MAX_PREIS:
        aus(f"KEIN PROBE-CLIP: Preis {zahl(preis)} liegt über der Obergrenze {zahl(PROBE_MAX_PREIS)} für den Probe-Clip — "
            "kürzer oder einfacher bauen, oder der Betreiber entscheidet")
        return 4
    if not look or not engine:
        aus("KEIN PROBE-CLIP: Look und Engine fehlen (--look <avatar_id> --engine <engine>)")
        return 4
    if not HG_LOOK_ID.fullmatch(look):
        raise Eingabe("ungültige avatar_id bei --look")
    grund = look_pruefen(look, engine)
    if grund:
        aus(f"KEIN PROBE-CLIP: {grund}")
        return 4
    p = pfad_probeclip()
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    try:
        fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    except FileExistsError:
        v = probeclip_lesen() or {}
        aus(f"PROBE-CLIP SCHON VERMERKT: {v.get('utc')} · {v.get('notiz')} — keinen weiteren Clip")
        return 3
    vermerk = dict(utc=jetzt(), notiz=notiz, preis=preis, guthaben=g, einheit=k.get("einheit"), look=look, engine=engine)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(json_text(vermerk) + "\n")
    aus(f"PROBE-CLIP FREI: vermerkt {vermerk['utc']} · {notiz} · Preis {zahl(preis)} bei Guthaben {zahl(g)} {k.get('einheit')} — "
        "jetzt genau EINEN Clip beauftragen")
    aus("AUFTRAG: " + PROBE_AUFTRAG.replace("<avatar_id>", look).replace("<engine>", engine)
        .replace("<resolution>", HG_AUFLOESUNG[engine]))
    return 0


# ------------------------------------------------------------------------------------------------ Ledger
def _feld(v):
    return schwaerzen(re.sub(r"[\t\r\n]+", " ", "" if v is None else str(v))).strip()


def ledger_lesen():
    """→ Zeilen (dict) oder None, wenn es das Ledger noch nicht gibt."""
    try:
        with open(pfad_ledger(), encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        return None
    zeilen = []
    for z in text.splitlines():
        teile = z.split("\t")
        if not z.strip() or teile[0] == LEDGER_KOPF[0]:
            continue
        zeilen.append(dict(zip(LEDGER_KOPF, (teile + [""] * len(LEDGER_KOPF))[:len(LEDGER_KOPF)])))
    return zeilen


def zeile_anhaengen(werte):
    p = pfad_ledger()
    try:
        with open(p, encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        text = "\t".join(LEDGER_KOPF) + "\n"
    if text and not text.endswith("\n"):
        text += "\n"
    schreibe_atomar(p, text + "\t".join(_feld(werte.get(k)) for k in LEDGER_KOPF) + "\n")


def ledger_sicherstellen():
    """Legt das Ledger an (Kopfzeile + Seed «Licht auf Gold», das der andere Lauf schon aufgenommen hat) und ergänzt den Seed, wenn er fehlt."""
    zeilen = ledger_lesen()
    if zeilen is None:
        schreibe_atomar(pfad_ledger(), "\t".join(LEDGER_KOPF) + "\n")
        zeilen = []
    if not any(z["drive_id"] == SEED["drive_id"] for z in zeilen):
        zeile_anhaengen(dict(SEED, zeit_utc=jetzt()))
        zeilen = ledger_lesen()
    return zeilen


def erledigt(drive_id, status, titel, groesse, notiz):
    if not DRIVE_ID.fullmatch(drive_id or ""):
        raise Eingabe(f"«{drive_id}» ist keine Drive-ID")
    if status in ("verweigert", "fehler") and AUFRUFFEHLER.search(notiz or ""):
        aus(f"AUFRUFFEHLER (nicht eingetragen): {_feld(notiz)[:200]} — der Fehler liegt im Aufruf, nicht im Lied: den Aufruf "
            "berichtigen und einmal wiederholen; die Datei bleibt neu")
        return 2
    zeilen = ledger_sicherstellen()
    n_fehler = sum(z["drive_id"] == drive_id and z["status"] == "fehler" for z in zeilen)
    schon = any(z["drive_id"] == drive_id and z["status"] == status for z in zeilen)
    if schon and not (status == "fehler" and n_fehler < FEHLER_VERSUCHE):     # «fehler»: jeder Aufruf zählt als ein Versuch
        aus(f"UNVERÄNDERT: {drive_id} steht schon mit Status «{status}» im Ledger")
        return 0
    if not titel or groesse is None:     # Titel und Grösse aus dem letzten --drive-neu (oder einer früheren Ledger-Zeile)
        drive = zustand_lesen().get("drive")
        schnapp = {d.get("drive_id"): d for d in ((drive or {}).get("neu") or []) if isinstance(d, dict)} if isinstance(drive, dict) else {}
        frueher = [z for z in zeilen if z["drive_id"] == drive_id]
        q = schnapp.get(drive_id) or (dict(titel=frueher[-1]["titel"], bytes=frueher[-1]["bytes"]) if frueher else {})
        titel = titel or q.get("titel") or ""
        groesse = groesse if groesse is not None else q.get("bytes")
    zeile_anhaengen(dict(zeit_utc=jetzt(), drive_id=drive_id, titel=titel, bytes=groesse, status=status, notiz=notiz))
    if status == "fehler":
        aus(f"EINGETRAGEN: {drive_id} · fehler · {titel} · Versuch {n_fehler + 1} von {FEHLER_VERSUCHE} — "
            + ("die Datei bleibt NEU, der nächste Lauf versucht es noch einmal" if n_fehler + 1 < FEHLER_VERSUCHE
               else "GESPERRT, bis jemand ihre Zeilen im Ledger löscht: in Schritt 3 melden"))
        return 0
    aus(f"EINGETRAGEN: {drive_id} · {status} · {titel}")
    return 0


# ------------------------------------------------------------------------------------------------ Drive
def drive_eintraege(obj):
    """Datei-Einträge aus einer gespeicherten Drive-Suche: eine Antwort {"files":[…]}, eine Liste solcher Antworten, eine reine
    Dateiliste oder die MCP-Hülle {"content":[{"type":"text","text":"…"}]}. Der Konnektor meldet «keine (weiteren) Treffer» als
    leere Antwort {}: sie zählt als Seite ohne nextPageToken — als ganze Antwort, als Listenelement oder als Text der Hülle, nicht
    als beliebiges leeres Feld darin. → (dateien, seiten, seiten_mit_nextPageToken)"""
    dateien, zaehler = [], [0, 0]

    def geh(o, tiefe, seite):
        if tiefe > 8:
            return
        if isinstance(o, str):
            j = _json(o)
            if j is not None:
                geh(j, tiefe + 1, True)
        elif isinstance(o, list):
            for x in o:
                geh(x, tiefe + 1, seite)
        elif isinstance(o, dict):
            if isinstance(o.get("files"), list):
                zaehler[0] += 1
                zaehler[1] += 1 if o.get("nextPageToken") else 0
                dateien.extend(f for f in o["files"] if isinstance(f, dict))
            elif not o:
                zaehler[0] += 1 if seite else 0
            elif o.get("id") and ("mimeType" in o or "title" in o or "name" in o):
                dateien.append(o)
            else:
                for k in ("content", "text", "result", "structuredContent"):
                    if k in o:
                        geh(o[k], tiefe + 1, False)
    geh(obj, 0, True)
    return dateien, zaehler[0], zaehler[1]


def _groesse(f):
    for k in ("fileSize", "size"):
        try:
            return int(f.get(k))
        except (TypeError, ValueError):
            pass
    return None


def _eltern(f):
    e = {x for x in (f.get("parents") or []) if isinstance(x, str)}
    if isinstance(f.get("parentId"), str):
        e.add(f["parentId"])
    return e


def ordner_baum(dateien):
    """Der Musikordner und alle Unterordner, die die Suche als Ordner-Eintrag mitliefert (Ketten über parentId, beliebig tief,
    in beliebiger Reihenfolge der Einträge)."""
    ordner = [f for f in dateien if str(f.get("mimeType") or "") == ORDNER_MIME and f.get("trashed") is not True
              and isinstance(f.get("id"), str)]
    baum, neu = {MUSIK_ORDNER_ID}, True
    while neu:
        neu = False
        for f in ordner:
            if f["id"] not in baum and _eltern(f) & baum:
                baum.add(f["id"])
                neu = True
    return baum


def fundort(f, baum):
    e = _eltern(f)
    return "musikordner" if MUSIK_ORDNER_ID in e else "unterordner" if e & baum else "titel"


def _titel(f):
    """Titel ohne Tab und Zeilenumbruch (er steht in tabgetrennten Ausgabezeilen)."""
    return re.sub(r"[\t\r\n]+", " ", str(f.get("title") or f.get("name") or "")).strip()


def musikordner_eintrag(dateien):
    """Der Eintrag des Musikordners selbst. Die Abfrage DRIVE_ABFRAGE liefert ihn immer mit (sein Titel beginnt mit «LuxeStyle»):
    fehlt er, stammt die Suche nicht von dieser Abfrage — dann sind Unterordner und Eigentümer nicht prüfbar."""
    for f in dateien:
        if f.get("id") == MUSIK_ORDNER_ID and str(f.get("mimeType") or "") == ORDNER_MIME:
            return f
    return None


def kebab(titel):
    """«LuxeStyle · Glanz für Zürich.wav» → «glanz-fuer-zuerich». Umlaute VOR jeder Unicode-Normalisierung ersetzen (NFKD macht aus
    «ä» sonst «a»); die zerlegte Form (u + U+0308, so liefern Mac-Uploads) zählt mit."""
    t = AUDIO_ENDUNG.sub("", TITEL_PRAEFIX.sub("", str(titel or ""), count=1).strip())
    for alt, neu in UMLAUTE:
        t = t.replace(alt, neu)
    t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))
    t = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    return t[:60].rsplit("-", 1)[0] if len(t) > 60 else t


def eindeutig(basis, vergeben):
    name, n = basis, 1
    while name in vergeben:
        n += 1
        name = f"{basis}-{n}"
    return name


def endung(f, titel):
    e = str(f.get("fileExtension") or "").strip(".").lower()
    if re.fullmatch(r"[a-z0-9]{1,5}", e):
        return "." + e
    m = AUDIO_ENDUNG.search(titel)
    if m:
        return "." + m.group(1).lower()
    return MIME_ENDUNG.get(str(f.get("mimeType") or "").lower(), "")


def einordnen(f, ids, baum, eigner=None):
    """→ (art, grund) mit art «neu» | «bekannt» | «ignoriert» | «ordner» (Ordner-Einträge dienen nur dem Baum).
    eigner = Eigentümer des Musikordners (aus seinem Eintrag): eine Datei eines anderen Kontos wird nicht genommen."""
    titel = _titel(f)
    mime = str(f.get("mimeType") or "").lower()
    if mime == ORDNER_MIME:
        return "ordner", ""
    g = _groesse(f)
    if f.get("trashed") is True:
        return "ignoriert", "im Papierkorb"
    if not mime.startswith("audio/"):
        return "ignoriert", f"kein Audio ({mime or 'ohne mimeType'})"
    if ATMO.match(titel):
        return "ignoriert", "alte Werbe-Tonspur (LuxeStyle_…_atmo.aac), kein Suno-Lied"
    if g is None:
        return "ignoriert", "Grösse unbekannt"
    if g > MAX_BYTES:
        return "ignoriert", f"zu gross ({g / 1048576:.0f} MB > 50 MB)"
    if not (_eltern(f) & baum) and not TITEL_PRAEFIX.match(titel):
        return "ignoriert", GRUND_FREMD
    if eigner and f.get("owner") and str(f["owner"]) != eigner:
        return "ignoriert", GRUND_EIGNER
    if f["id"] in ids:
        return "bekannt", ids[f["id"]]
    return "neu", ""


def drive_neu(pfad, als_json):
    with open(pfad, encoding="utf-8") as fh:
        obj = _json(fh.read())
    if obj is None:
        raise ValueError(f"{pfad} ist kein JSON")
    dateien, seiten, mit_token = drive_eintraege(obj)
    ids, fehler_n, fest = {}, {}, set()
    for z in ledger_sicherstellen():
        ids[z["drive_id"]] = z["status"]
        if z["status"] == "fehler":
            fehler_n[z["drive_id"]] = fehler_n.get(z["drive_id"], 0) + 1
        else:
            fest.add(z["drive_id"])
    for i, n in fehler_n.items():       # nur Werkzeugfehler und noch nicht FEHLER_VERSUCHE davon: die Datei bleibt neu (Befund 3)
        if i not in fest and n < FEHLER_VERSUCHE:
            del ids[i]
    baum = ordner_baum(dateien)
    musik = musikordner_eintrag(dateien)
    eigner = str(musik.get("owner") or "") or None if musik else None
    ordner_fehlt = musik is None
    md = musik_dir()
    vergeben = {os.path.splitext(n)[0] for n in os.listdir(md)} if os.path.isdir(md) else set()
    neu, bekannt, ignoriert, gesehen = [], [], [], set()
    for f in dateien:
        i = f.get("id")
        if not isinstance(i, str) or not i or i in gesehen:
            continue
        gesehen.add(i)
        titel = _titel(f)
        if not DRIVE_ID.fullmatch(i):
            ignoriert.append(dict(drive_id=_feld(i)[:40], titel=titel, grund="ungültige Drive-ID"))
            continue
        art, grund = einordnen(f, ids, baum, eigner)
        if art == "ordner":
            continue
        if art == "ignoriert":
            ignoriert.append(dict(drive_id=i, titel=titel, grund=grund))
        elif art == "bekannt":
            bekannt.append(dict(drive_id=i, titel=titel, status=grund))
        else:
            k = kebab(titel)
            name = eindeutig("suno-" + (k or "lied-" + re.sub(r"[^a-z0-9]", "", i.lower())[:8]), vergeben)
            vergeben.add(name)
            neu.append(dict(drive_id=i, titel=titel, bytes=_groesse(f), createdTime=_feld(f.get("createdTime")) or None, name=name,
                            kebab=k, endung=endung(f, titel), fundort=fundort(f, baum), versuch=fehler_n.get(i, 0) + 1))
    unvollstaendig = bool(seiten) and mit_token == seiten
    gruende = {}
    for x in ignoriert:
        gruende[x["grund"]] = gruende.get(x["grund"], 0) + 1
    t = jetzt()
    z = zustand_lesen()
    z["drive"] = dict(zeit_utc=t, datei=os.path.basename(pfad), neu=neu, bekannt=len(bekannt), ignoriert=gruende,
                      unterordner=len(baum) - 1, unvollstaendig=unvollstaendig, musikordner_gesehen=not ordner_fehlt)
    schreibe_atomar(pfad_zustand(), json_text(z) + "\n")
    if als_json:
        aus(json_text(dict(zeit_utc=t, seiten=seiten, unvollstaendig=unvollstaendig, musikordner_gesehen=not ordner_fehlt,
                           unterordner=len(baum) - 1, neu=neu, bekannt=bekannt, ignoriert=ignoriert)))
        return 0
    for n in neu:
        hinweis = "" if n["endung"] in (".wav", ".mp3") else "\t(musik_aufnehmen nimmt nur WAV/MP3)"
        hinweis += f"\t(Versuch {n['versuch']} nach Werkzeugfehler)" if n["versuch"] > 1 else ""
        aus(f"NEU\t{n['drive_id']}\t{n['titel']}\t{n['bytes']}\t{n['createdTime'] or '?'}\t{n['name']}\t{n['endung']}{hinweis}")
    for b in bekannt:
        aus(f"BEKANNT\t{b['drive_id']}\t{b['titel']}\t{b['status']}")
    for x in ignoriert:
        if x["grund"] in (GRUND_FREMD, GRUND_EIGNER):
            aus(f"IGNORIERT\t{x['drive_id']}\t{x['titel']}\t{x['grund']}")
    aus(f"DRIVE: {len(neu)} neu · {len(bekannt)} bekannt · {len(ignoriert)} ignoriert"
        + (" (" + ", ".join(f"{g}: {n}" for g, n in gruende.items()) + ")" if gruende else "") + f" · Unterordner {len(baum) - 1}")
    if unvollstaendig:
        aus("UNVOLLSTÄNDIG: jede gespeicherte Seite trägt ein nextPageToken — weitere Seiten holen (pageToken) oder pageSize 100")
    if ordner_fehlt:
        aus("ABFRAGE PRÜFEN: die Suche enthält den Musikordner selbst nicht. Die Abfrage der Routine liefert ihn immer mit; ohne ihn "
            "sind Unterordner und Eigentümer nicht prüfbar (falsche Abfrage — oder der Ordner wurde umbenannt, verschoben oder gelöscht)")
    return 0


# ------------------------------------------------------------------------------------------------ --pruefen (Datei)
def kopf_und_schwanz(p):
    g = os.path.getsize(p)
    with open(p, "rb") as f:
        if g <= 2 * FENSTER:
            return f.read()
        kopf = f.read(FENSTER)
        f.seek(g - FENSTER)
        return kopf + f.read()


def riff_info(p):
    """LIST/INFO-Felder einer WAV-Datei, Chunk für Chunk (die Tondaten werden übersprungen, nicht gelesen)."""
    out = {}
    try:
        g = os.path.getsize(p)
        with open(p, "rb") as f:
            k = f.read(12)
            if len(k) < 12 or k[:4] != b"RIFF" or k[8:12] != b"WAVE":
                return out
            pos = 12
            while pos + 8 <= g:
                f.seek(pos)
                h = f.read(8)
                cid, n = h[:4], struct.unpack("<I", h[4:8])[0]
                if cid == b"LIST" and n <= 1 << 20:
                    body = f.read(n)
                    j = 4 if body[:4] == b"INFO" else len(body)
                    while j + 8 <= len(body):
                        sid, sn = body[j:j + 4], struct.unpack("<I", body[j + 4:j + 8])[0]
                        out[sid.decode("latin-1")] = body[j + 8:j + 8 + sn].split(b"\x00")[0].decode("utf-8", "replace")
                        j += 8 + sn + (sn & 1)
                pos += 8 + n + (n & 1)
    except (OSError, struct.error):
        pass
    return out


def _cbor_text(b, i):
    """CBOR-Textelement (Haupttyp 3) an Position i → str oder None."""
    if i >= len(b) or b[i] >> 5 != 3:
        return None
    n, i = b[i] & 0x1F, i + 1
    if n == 24:
        n, i = (b[i] if i < len(b) else 0), i + 1
    elif n > 24:
        return None
    try:
        return b[i:i + n].decode("utf-8")
    except UnicodeDecodeError:
        return None


def _zeit(text):
    """ISO-Zeit → (datetime UTC, nur_tag, ohne_zone) oder None. nur_tag = reines Datum; ohne_zone = keine Zeitzone im Text (die Zeit
    wird als UTC gelesen, kann aber Ortszeit sein — _spanne rechnet den Spielraum)."""
    t = str(text or "").strip()
    try:
        d = dt.datetime.fromisoformat(t.replace("Z", "+00:00"))
    except ValueError:
        return None
    ohne_zone = d.tzinfo is None
    return (d.replace(tzinfo=dt.timezone.utc) if ohne_zone else d).astimezone(dt.timezone.utc), not re.search(r"[T:]", t), ohne_zone


def _spanne(zeit, nur_tag, ohne_zone):
    """Früheste und späteste mögliche UTC-Zeit: mit Zeitzone = der Zeitpunkt selbst · ohne Zeitzone = ± die Zeitzonen der Erde ·
    nur ein Datum = der ganze Tag in jeder Zeitzone."""
    if nur_tag:
        return zeit - ZONE_VOR, zeit + dt.timedelta(days=1) + ZONE_NACH - dt.timedelta(microseconds=1)
    if ohne_zone:
        return zeit - ZONE_VOR, zeit + ZONE_NACH
    return zeit, zeit


def _zeit_text(z):
    if z["nur_tag"]:
        return z["zeit"].strftime("%Y-%m-%d") + " (nur der Tag)"
    if z["ohne_zone"]:
        return z["zeit"].strftime("%Y-%m-%dT%H:%M:%S") + " (ohne Zeitzone)"
    return iso(z["zeit"])


def merkmale(p):
    """Erstellzeit und Suno-ID, bestmöglich: C2PA «com.suno.provenance» (createdAt, contentId), WAV LIST/INFO ICRD und der
    Suno-Kommentar «made with suno; created=…; id=…» (WAV: LIST/INFO ICMT, MP3: ID3). Mehrere Zeiten → die mit der frühesten
    möglichen UTC-Zeit unter den genauen; ein reines Datum zählt nur, wenn es keine genaue Zeit gibt."""
    b = kopf_und_schwanz(p)
    roh, suno_id = [], None
    i = b.find(b"com.suno.provenance")
    if i >= 0:
        prov = b[i:i + 4096]
        j = prov.find(b"\x69createdAt")
        if j >= 0:
            roh.append((_cbor_text(prov, j + 10), "C2PA com.suno.provenance createdAt"))
        j = prov.find(b"\x69contentId")
        if j >= 0:
            suno_id = _cbor_text(prov, j + 10)
    icrd = riff_info(p).get("ICRD")
    if icrd:
        roh.append((icrd, "WAV LIST/INFO ICRD"))
    for m in re.finditer(rb"made with suno;[^\x00]{0,240}", b):
        k = m.group(0).decode("latin-1")
        c = re.search(r"created=([0-9TZ:.+\-]+)", k)
        if c:
            roh.append((c.group(1), "Suno-Kommentar «created=» (WAV LIST/INFO ICMT bzw. ID3)"))
        s = re.search(r"\bid=(" + UUID + ")", k)
        if s and not suno_id:
            suno_id = s.group(1)
    zeiten = []
    for text, quelle in roh:
        z = _zeit(text)
        if z:
            frueh, spaet = _spanne(*z)
            zeiten.append(dict(zeit=z[0], nur_tag=z[1], ohne_zone=z[2], frueh=frueh, spaet=spaet, text=text, quelle=quelle))
    genau = [z for z in zeiten if not z["nur_tag"]]
    wahl = min(genau or zeiten, key=lambda z: z["frueh"]) if zeiten else None
    return dict(erstellt_dt=wahl["zeit"] if wahl else None, frueh=wahl["frueh"] if wahl else None, spaet=wahl["spaet"] if wahl else None,
                erstellt=_zeit_text(wahl) if wahl else None,
                erstellt_quelle=wahl["quelle"] if wahl else None, nur_tag=wahl["nur_tag"] if wahl else None,
                ohne_zone=wahl["ohne_zone"] if wahl else None,
                zeiten=[dict(text=z["text"], quelle=z["quelle"]) for z in zeiten],
                spannen=[dict(frueh=z["frueh"], spaet=z["spaet"], text=z["text"], quelle=z["quelle"]) for z in zeiten],
                suno_id=suno_id if suno_id and re.fullmatch(UUID, suno_id, re.I) else None)


def werberecht(m, drive_angelegt=None, drive_verlangt=False):
    """→ (exit, ergebnis, text). Werberecht nur für Lieder, die in der Pro-Zeit [PRO_AB, PRO_BIS) entstanden (Suno-Hilfe 2416769) und
    in ihr heruntergeladen wurden (Terms «permitted download»). Die Drive-Anlage liegt nach Erstellen und Herunterladen: vor PRO_AB
    heisst sicher «davor», ab PRO_BIS heisst «Herunterladen in der Abo-Zeit nicht belegt». Eine Zeit ohne Zeitzone oder ein reines
    Datum ist eine Spanne (siehe _spanne): liegt sie nicht ganz in der Pro-Zeit, entscheidet ein Mensch."""
    if drive_angelegt is not None and drive_angelegt < PRO_AB:
        return 4, "vor-pro", f"vor Pro-Abo erstellt (kein Werberecht): Drive-Datei angelegt {iso(drive_angelegt)}, Pro-Abo erst ab {iso(PRO_AB)}"
    if m["erstellt_dt"] is None:
        return 5, "von-hand", ("von Hand prüfen: keine Erstellzeit in der Datei (kein C2PA, kein Suno-Kommentar, kein ICRD) — "
                               "Werberecht nur für Lieder aus der Pro-Zeit, so nicht belegbar")
    frueh, spaet = m["frueh"], m["spaet"]
    wann = f"{m['erstellt']} laut {m['erstellt_quelle']}"
    if spaet < PRO_AB:
        return 4, "vor-pro", f"vor Pro-Abo erstellt (kein Werberecht): {wann}, Pro-Abo erst ab {iso(PRO_AB)}"
    if frueh >= PRO_BIS:
        return 5, "von-hand", (f"von Hand prüfen: erstellt {wann}, ab dem bekannten Abo-Ende {iso(PRO_BIS)} — Abo verlängert? "
                               "Dann Quittung prüfen und PRO_BIS nachtragen")
    if frueh < PRO_AB or spaet >= PRO_BIS:
        return 5, "von-hand", (f"von Hand prüfen: Erstellzeit ungenau ({wann}); je nach Zeitzone liegt sie vor dem Beginn "
                               f"({iso(PRO_AB)}) oder nach dem bekannten Ende ({iso(PRO_BIS)}) des Pro-Abos")
    # Widerspruch (Runde 2, Befund 7): die gewählte Zeit liegt in der Pro-Zeit, eine ANDERE Zeit der Datei liegt sicher davor
    # (z. B. ICRD 10.12.) oder sicher nach dem Abo-Ende (z. B. später heruntergeladen) → das entscheidet ein Mensch
    quer = [s for s in m.get("spannen") or [] if s["spaet"] < PRO_AB or s["frueh"] >= PRO_BIS]
    if quer:
        return 5, "von-hand", ("von Hand prüfen: die Zeiten in der Datei widersprechen sich — " + wann + " liegt in der Pro-Zeit, aber "
                               + "; ".join(f"{s['text']} laut {s['quelle']}" for s in quer)
                               + f" liegt ausserhalb ({iso(PRO_AB)} bis {iso(PRO_BIS)})")
    if drive_verlangt and drive_angelegt is None:
        return 5, "von-hand", ("von Hand prüfen: die Drive-Anlagezeit fehlt oder ist ungenau (createdTime im NEU-Eintrag) — ohne sie "
                               "ist nicht belegt, dass das Lied in der Abo-Zeit heruntergeladen wurde")
    if drive_angelegt is not None and drive_angelegt >= PRO_BIS:
        return 5, "von-hand", (f"von Hand prüfen: erst {iso(drive_angelegt)} in Drive angelegt, ab dem bekannten Abo-Ende "
                               f"{iso(PRO_BIS)} — Herunterladen in der Abo-Zeit nicht belegt")
    return 0, "neu", f"neu · erstellt {wann} · in der Pro-Zeit {iso(PRO_AB)} bis {iso(PRO_BIS)}"


def drive_eintrag(drive_id):
    """Der NEU-Eintrag zu drive_id aus dem letzten --drive-neu (Zustand) — sonst Eingabe-Fehler."""
    drive = zustand_lesen().get("drive")
    for d in (drive.get("neu") if isinstance(drive, dict) and isinstance(drive.get("neu"), list) else []):
        if isinstance(d, dict) and d.get("drive_id") == drive_id:
            return d
    raise Eingabe(f"drive_id {drive_id} steht nicht unter NEU im letzten --drive-neu — erst --drive-neu laufen lassen")


def lizenz_zeile(m, d, drive_angelegt):
    """Eine Zeile für musik_aufnehmen.py --lizenz: nur, was geprüft ist (Erstellzeit aus der Datei, Drive-Datei mit Fundort, Abo-Zeit)."""
    teile = [f"Suno Pro des Betreibers, Abo ab {iso(PRO_AB)} bis {PRO_BIS.strftime('%d.%m.%Y')} ({ABO_BELEG})",
             f"Lied erstellt {m['erstellt']} laut {m['erstellt_quelle']}" + (f", Suno-ID {m['suno_id']}" if m["suno_id"] else ""),
             f"Google-Drive-Datei {d['drive_id']} {FUNDORT_TEXT.get(d.get('fundort'), '(Fundort unbekannt)')}"
             + (f", dort angelegt {iso(drive_angelegt)}" if drive_angelegt else ""),
             SUNO_BEDINGUNGEN,
             f"geprüft {dt.datetime.now(dt.timezone.utc).strftime('%d.%m.%Y')} mit tools/medien_eingang.py"]
    return "; ".join(teile)


def beschreibung_zeile(titel):
    t = AUDIO_ENDUNG.sub("", TITEL_PRAEFIX.sub("", str(titel or ""), count=1).strip())
    t = "".join(c for c in t if c not in UNSICHER).replace("BPM", "bpm")
    t = re.sub(r"\s+", " ", t).strip()[:80].strip() or "ohne Titel"
    return f"Suno «{t}»"


def pruefen(datei, als_json, drive_id=None):
    if not os.path.isfile(datei):
        raise FileNotFoundError(f"Datei fehlt: {datei}")
    if drive_id and not DRIVE_ID.fullmatch(drive_id):
        raise Eingabe(f"«{drive_id}» ist keine Drive-ID")
    d = drive_eintrag(drive_id) if drive_id else None
    md = musik_dir()
    groesse, h, m = os.path.getsize(datei), sha256(datei), merkmale(datei)
    if d is not None and isinstance(d.get("bytes"), int) and d["bytes"] != groesse:
        raise Eingabe(f"{os.path.basename(datei)} passt nicht zur Drive-Datei {drive_id}: {groesse} statt {d['bytes']} Bytes")
    z = _zeit(d.get("createdTime")) if d and d.get("createdTime") else None
    drive_angelegt = z[0] if z and not z[1] and not z[2] else None      # nur eine genaue Zeit mit Zeitzone (Drive liefert «…Z»)
    namen = sorted(n for n in os.listdir(md) if os.path.isfile(os.path.join(md, n))) if os.path.isdir(md) else []
    ergebnis, code, text, schon = "neu", 0, "", None
    for n in namen:
        p = os.path.join(md, n)
        if os.path.getsize(p) == groesse and sha256(p) == h:
            ergebnis, code, schon, text = "schon-da", 3, n, f"schon da: {n} (gleiche Bytes, sha256)"
            break
    if code == 0 and m["suno_id"]:
        for n in namen:
            if n.lower().endswith(AUDIO_ENDUNGEN) and m["suno_id"].encode() in kopf_und_schwanz(os.path.join(md, n)):
                ergebnis, code, schon, text = "schon-da", 3, n, f"schon da: {n} (gleiches Suno-Lied, ID {m['suno_id']})"
                break
    if code == 0:
        code, ergebnis, text = werberecht(m, drive_angelegt, drive_verlangt=d is not None)
        text += f" · Suno-ID {m['suno_id']}" if code == 0 and m["suno_id"] else ""
    lizenz = beschreibung = None
    if code == 0 and d is not None:
        lizenz, beschreibung = lizenz_zeile(m, d, drive_angelegt), beschreibung_zeile(d.get("titel"))
    if als_json:
        aus(json_text(dict(datei=datei, bytes=groesse, sha256=h, ergebnis=ergebnis, exit=code, text=text, schon_da=schon,
                           erstellt=m["erstellt"], erstellt_quelle=m["erstellt_quelle"], nur_tag=m["nur_tag"],
                           ohne_zone=m["ohne_zone"], zeiten=m["zeiten"],
                           suno_id=m["suno_id"], drive_id=drive_id, fundort=(d or {}).get("fundort"),
                           drive_angelegt=iso(drive_angelegt) if drive_angelegt else None, lizenz=lizenz, beschreibung=beschreibung)))
    else:
        aus(text)
        if lizenz:
            aus(f"LIZENZ: {lizenz}")
            aus(f"BESCHREIBUNG: {beschreibung}")
    return code


# ------------------------------------------------------------------------------------------------ Routine-Text der Doku (Prüfer 21.12.)
def _optionen(quelle):
    return set(re.findall(r"add_argument\(\s*\"(--[a-z][a-z-]*)\"", quelle))


def verweigert_meldungen(quelle):
    """Anfang jeder Verweigert-Meldung in tools/musik_aufnehmen.py (erstes Zeichenketten-Literal; {…}-Felder werden zu «X»)."""
    out = []
    for m in re.finditer(r'raise Verweigert\(\s*f?"((?:[^"\\]|\\.)*)"', quelle):
        t, vorher = m.group(1), None
        while t != vorher:
            vorher, t = t, re.sub(r"\{[^{}]*\}", "X", t)
        out.append(t)
    return out


def routine_befunde(text, optionen):
    """Prüft den Routine-Text der Doku → [(Name, ok)]. Jede Zeile steht für einen Befund des Prüfers vom 21.12.2026 oder für eine
    Härtung derselben Klasse. R4 vergleicht auf Gleichheit: «enthalten» liess eine verkürzte Abfrage im Werkzeug durch (Mutation)."""
    flach = re.sub(r"\s+", " ", text)

    def abschnitt(von, bis):
        i = flach.find(von)
        j = flach.find(bis, i + 1) if i >= 0 else -1
        return flach[i:j] if i >= 0 and j > i else ""
    el = abschnitt("Bei «NEU BEREIT: elevenlabs»", "Bei «NEU BEREIT: heygen»")
    hg = abschnitt("Bei «NEU BEREIT: heygen»", "Schritt 2")
    ja = "Nichts veröffentlichen und nirgends einplanen (keine Queue, kein Metricool), bis er ausdrücklich Ja sagt."
    genannt = set(re.findall(r"(?<![\w-])--[a-z][a-z-]*", text))
    fehlt = sorted(genannt - optionen)
    return [
        ("R1 HeyGen-Clip: nichts veröffentlichen oder einplanen vor dem ausdrücklichen Ja des Betreibers", ja in hg),
        ("R1 ElevenLabs-Hörproben: dieselbe Ja-Grenze", ja in el),
        ("R2 Schritt 4 nimmt GEDAECHTNIS-JOURNAL.md und dropship/_medien_eingang* in git add auf",
         "git add GEDAECHTNIS-JOURNAL.md dropship/_medien_eingang*" in flach),
        ("R3 jedes Argument in Anführungszeichen steht in EINER Zeile", all(z.count('"') % 2 == 0 for z in text.splitlines())),
        ("R4 Drive-Abfrage steht als eigene Zeile da und ist Zeichen für Zeichen gleich DRIVE_ABFRAGE (Unterordner, owner = 'me')",
         [z.strip() for z in text.splitlines()].count(DRIVE_ABFRAGE) == 1),
        ("R5 UNVOLLSTÄNDIG: höchstens einmal wiederholen", "UNVOLLSTÄNDIG" in flach and "höchstens einmal wiederholen" in flach),
        ("R6 Aufruffehler von musik_aufnehmen.py nicht als «verweigert» (AUFRUFFEHLER)", "AUFRUFFEHLER" in flach),
        ("R7 Probe-Clip nur nach --probe-clip, weiter nur bei Exit 0", "--probe-clip" in hg and "Nur bei Exit 0 weiter" in hg),
        ("R14 Preis-Tor: --probe-clip nur mit --preis; ohne bekannten Preis kein Clip, ein Satz an den Betreiber (Runde 2, Befund 1)",
         '--probe-clip "<Produkt, Länge>" --preis <Preis in USD> --look <avatar_id> --engine avatar_iii' in hg
         and "Preis unbekannt" in hg and "keinen Clip" in hg),
        ("R14 Look-Liste ist gefiltert (HG_LOOKS_LISTE: öffentlich, die Art mit der günstigsten Engine), Auswahl verlangt avatar_iii",
         HG_LOOKS_LISTE in hg and "supported_api_engines avatar_iii" in hg),
        ("R14 die Preisfrage passt zur Engine: Avatar III, Digital Twin, Listenpreis der günstigsten Engine",
         "Avatar III, Digital Twin, 720p" in hg
         and f"{HG_PREIS_MIN[('digital_twin', 'avatar_iii')]:.2f} USD je Minute" in hg
         and min(HG_PREIS_MIN, key=HG_PREIS_MIN.get) == ("digital_twin", "avatar_iii")),
        ("R14 der bezahlte Aufruf steht fest da: POST https://api.heygen.com/v3/videos, Körper als eigene Zeile gleich PROBE_AUFTRAG "
         "(Runde 2, Befund 2)", "POST https://api.heygen.com/v3/videos" in hg
         and [z.strip() for z in text.splitlines()].count(PROBE_AUFTRAG) == 1),
        ("R14 Antwort 402 (insufficient_credit) hat einen eigenen Schritt", "402" in hg),
        ("R15 kein Aufruf von heygen_clone.mjs mehr (dessen v2-Adressen sind abgeschaltet: 410/404)", "heygen_clone" not in text),
        ("R15 Auflisten über v3: /v3/avatars/looks und /v3/models/audio/voices",
         "https://api.heygen.com/v3/avatars/looks" in hg and "https://api.heygen.com/v3/models/audio/voices" in hg),
        ("R16 Werkzeugfehler (Exit 1) von musik_aufnehmen.py: --status fehler zählt Versuche, Schritt 3 meldet «GESPERRT» (Runde 2, Befund 3)",
         "GESPERRT" in abschnitt("Schritt 3", "Schritt 4") and "Versuch 1 von 2" in flach),
        ("R7 Probe-Clip hängt an der HEYGEN-Zeile, in jedem Lauf (ein verlorenes «NEU BEREIT» verliert ihn nicht)",
         "in jedem Lauf zu prüfen, auch ohne «NEU BEREIT»" in hg and "Sagt die HEYGEN-Zeile «ein Probe-Clip möglich»" in hg),
        ("R7 gescheiterter Auftrag: Vermerk bleibt, Betreiber erfährt es", "den Vermerk nicht löschen" in hg),
        ("R7 Vermerk wird gepusht, BEVOR der Clip beauftragt wird (der Container kann jederzeit zurückfallen)",
         "Den Vermerk sofort sichern" in hg and "git push" in hg and "erst danach den Clip beauftragen" in hg),
        ("R8 HeyGen «da, Recht fehlt» hat einen eigenen Schritt", "HEYGEN-Zeile «da, Recht fehlt»" in hg),
        ("R8 HeyGen «automatisches Nachladen» hat einen eigenen Schritt (kein Clip, ein Satz an den Betreiber)",
         "«automatisches Nachladen" in hg),
        ("R9 Exit 5 von --pruefen → --status von-hand", "--status von-hand" in flach),
        ("R9 «Tempo unsicher» → --status von-hand (nicht «verweigert»)", "«Tempo unsicher»" in flach
         and flach.count("--status von-hand") >= 2),
        ("R13 ABFRAGE PRÜFEN: Abfrage wörtlich verwenden, höchstens einmal wiederholen", "ABFRAGE PRÜFEN" in flach),
        ("R10 Lizenz und Beschreibung kommen aus --pruefen --drive-id", "--pruefen <Datei> --drive-id <drive_id>" in flach
         and '--lizenz "<Text nach LIZENZ:>"' in flach and '--beschreibung "<Text nach BESCHREIBUNG:>"' in flach),
        ("R11 keine Backticks", "`" not in text),
        ("R12 jede genannte Option gibt es in medien_eingang.py, musik_aufnehmen.py oder heygen_clone.mjs" + (f" (fehlt: {fehlt})" if fehlt else ""),
         bool(genannt) and not fehlt),
    ]


# ------------------------------------------------------------------------------------------------ Selbsttest
def _wav(info=None, c2pa=None, daten=b"\x00\x00" * 800):
    """Kleine WAV-Datei: fmt, optional LIST/INFO (fourcc → Text), data, optional ein C2PA-Block."""
    def chunk(cid, body):
        return cid + struct.pack("<I", len(body)) + body + (b"\x00" if len(body) % 2 else b"")
    teile = [chunk(b"fmt ", struct.pack("<HHIIHH", 1, 1, 8000, 16000, 2, 16))]
    if info:
        teile.append(chunk(b"LIST", b"INFO" + b"".join(chunk(k.encode(), v.encode() + b"\x00") for k, v in info.items())))
    teile.append(chunk(b"data", daten))
    if c2pa is not None:
        teile.append(chunk(b"C2PA", c2pa))
    body = b"WAVE" + b"".join(teile)
    return b"RIFF" + struct.pack("<I", len(body)) + body


def _c2pa(erstellt, suno_id):
    """Nachbau des Suno-Provenienz-Teils (CBOR-Schlüssel wie in der echten Datei vom 20.12.2026)."""
    def t(s):
        b = s.encode()
        return (bytes([0x60 + len(b)]) if len(b) < 24 else bytes([0x78, len(b)])) + b
    return (b"\x00\x00\x00\x40jumb\x00\x00\x00\x1ejumdc2pa\x00jumdcbor\x00com.suno.provenance\x00\xa5"
            + t("contentId") + t(suno_id) + t("createdAt") + t(erstellt) + t("providerName") + t("Suno, Inc."))


def selbsttest():
    td = tempfile.mkdtemp(prefix="_medien_eingang_test_")
    ok_n, rot = 0, []

    def pr(name, bedingung):
        nonlocal ok_n
        if bedingung:
            ok_n += 1
        else:
            rot.append(name)
        print(f"  {'OK ' if bedingung else 'ROT'}  {name}")

    echt = [os.path.join(REPO, "dropship", n) for n in ("_medien_eingang.json", "_medien_eingang.tsv", "_medien_eingang_probeclip.json")]
    echt_vorher = [sha256(p) if os.path.exists(p) else None for p in echt]
    try:
        kopie = os.path.join(td, "anderswo", "medien_eingang.py")
        os.makedirs(os.path.dirname(kopie))
        shutil.copyfile(os.path.abspath(__file__), kopie)
        md, kd = os.path.join(td, "musik"), os.path.join(td, "kandidaten")
        os.makedirs(md)
        os.makedirs(kd)
        zustand, ledger = os.path.join(td, "z", "zustand.json"), os.path.join(td, "z", "ledger.tsv")
        clip = os.path.join(td, "z", "probeclip.json")
        netz, log = os.path.join(td, "netz.json"), os.path.join(td, "netz.log")
        az_wert = "az-attrappe-7f3c91d0e2"
        basis = {k: v for k, v in os.environ.items() if not k.startswith(("MEDIEN_EINGANG_", "AZURE_SPEECH_", "LUXE_"))}
        basis.update(LUXE_REPO=os.path.join(td, "repo"), MEDIEN_EINGANG_ZUSTAND=zustand, MEDIEN_EINGANG_LEDGER=ledger,
                     MEDIEN_EINGANG_PROBECLIP=clip, LUXE_MUSIK_DIR=md, MEDIEN_EINGANG_NETZ_ATTRAPPE=netz, MEDIEN_EINGANG_NETZ_LOG=log)
        alles = []   # jede Ausgabe der Kopie — am Schluss: nie Platzhalter, nie Azure-Wert

        def lauf(*args, az=None, **env):
            e = dict(basis, **env)
            if az:
                e["AZURE_SPEECH_KEY"] = az
            r = subprocess.run([sys.executable, kopie, *args], capture_output=True, text=True, env=e, timeout=120)
            alles.append(r.stdout + r.stderr)
            return r.returncode, r.stdout, r.stderr

        look_id, look6_id = "a1b2c3d4e5f60718293a4b5c6d7e8f90", "f0e1d2c3b4a5968778695a4b3c2d1e0f"
        dt_engines = ["avatar_v", "avatar_iv", "avatar_iii", "heygen-avatar-6", "heygen-avatar-6-turbo"]
        clip_ok = ("--look", look_id, "--engine", "avatar_iii")

        def look_antwort(i, art="digital_twin", engines=dt_engines, code=200, **mehr):
            return dict(code=code, body=json.dumps({"data": dict({"id": i, "avatar_type": art, "supported_api_engines": engines}, **mehr)}))

        def netz_setzen(el=None, modelle=None, hg=None, hg_self=None, az=None, region="switzerlandnorth", look=None):
            m = {HG_LOOK.format(look=look_id): look or look_antwort(look_id),
                 HG_LOOK.format(look=look6_id): look_antwort(look6_id, "photo_avatar", ["heygen-avatar-6", "heygen-avatar-6-turbo"])}
            for url, a in ((EL_ABO, el), (EL_MODELLE, modelle), (HG_ICH, hg), (HG_SCHLUESSEL, hg_self), (AZ_URL.format(region=region), az)):
                if a is not None:
                    m[url] = a
            with open(netz, "w", encoding="utf-8") as f:
                json.dump(m, f)
            if os.path.exists(log):
                os.unlink(log)

        def log_lesen():
            try:
                with open(log, encoding="utf-8") as f:
                    return [json.loads(z) for z in f if z.strip()]
            except OSError:
                return []

        def zl(out):
            return [z for z in out.splitlines() if z.strip()]

        def zustand_json():
            with open(zustand, encoding="utf-8") as f:
                return json.load(f)

        def schl(el=None, hg=None, az=None, modelle=None, hg_self=None, frisch=True, az_key=None, netz_region="switzerlandnorth", **env):
            netz_setzen(el=el, modelle=modelle, hg=hg, hg_self=hg_self, az=az, region=netz_region)
            if frisch and os.path.exists(zustand):
                os.unlink(zustand)
            rc, out, err = lauf("--schluessel", az=az_key, **env)
            return rc, zl(out), log_lesen()

        def antwort(code, body):
            return dict(code=code, body=body if isinstance(body, str) else json.dumps(body))

        el401 = antwort(401, {"detail": {"type": "authentication_error", "code": "unauthorized", "message": "Invalid API key",
                                         "status": "invalid_api_key", "request_id": "95d651eb82c376a86c54341daa4cb2d4"}})
        el_free = antwort(200, {"tier": "free", "character_count": 120, "character_limit": 10000})
        el_starter = antwort(200, {"tier": "starter", "character_count": 2000, "character_limit": 30000, "status": "active"})
        el_recht = antwort(401, {"detail": {"status": "missing_permissions",
                                            "message": f"The API key {PLATZHALTER} is missing the permission user_read to execute this operation."}})
        el_recht403 = antwort(403, {"detail": {"type": "authorization_error", "code": "insufficient_permissions",
                                               "message": "You do not have the required permissions for this action."}})
        netzfehler = dict(fehler="curl Exit 28: Operation timed out after 20001 milliseconds")
        hg401 = antwort(401, {"error": {"code": "unauthorized", "message": "Unauthorized", "request_id": "390088c5"}})
        hg403_scope = antwort(403, {"error": {"code": "insufficient_api_key_scope", "message":
                                              "The API key is valid but lacks the required scope account:read for this endpoint."}})
        hg_self_ok = antwort(200, {"data": {"key_id": "k1", "key_name": "luxe", "status": "active", "scope_mode": "custom",
                                            "scopes": ["avatars:read", "videos:write"]}})

        def hg_wallet(v, waehrung="credits", nachladen=None, **wallet):
            w = dict({"currency": waehrung, "remaining_balance": v}, **wallet)
            if nachladen is not None:
                w["auto_reload"] = {"enabled": nachladen, "threshold_usd": 10, "amount_usd": 50}
            return antwort(200, {"data": {"username": "x", "email": "x@example.org", "billing_type": "wallet", "wallet": w}})

        # ---- A Schlüssel: je Antwortklasse genau die richtige Zeile, Exit 0
        rc, z, lg = schl(el=el_free, hg=hg401)
        pr("A1 ElevenLabs 200 free → «da · Plan free · nur Hörproben (kein Werberecht)»",
           "ELEVENLABS: da · Plan free · nur Hörproben (kein Werberecht)" in z)
        pr("A1 HeyGen 401 → «HEYGEN: fehlt»", "HEYGEN: fehlt" in z)
        pr("A1 Azure ohne Variable → «fehlt», keine Anfrage", "AZURE: fehlt (AZURE_SPEECH_KEY nicht gesetzt)" in z
           and not any("microsoft" in x["url"] for x in lg))
        pr("A1 erster Lauf mit Schlüssel → genau einmal «NEU BEREIT: elevenlabs», heygen nicht",
           z.count("NEU BEREIT: elevenlabs") == 1 and "NEU BEREIT: heygen" not in z)
        pr("A1 Kopfzeilen: xi-api-key und X-Api-Key mit Platzhalter",
           any(x["url"] == EL_ABO and x["kopf"] == "xi-api-key" and x["wert"] == PLATZHALTER for x in lg)
           and any(x["url"] == HG_ICH and x["kopf"] == "X-Api-Key" and x["wert"] == PLATZHALTER for x in lg))
        pr("A1 HeyGen 401 → keine Gegenprobe api_keys/self", not any(x["url"] == HG_SCHLUESSEL for x in lg))
        pr("A1 Exit 0", rc == 0)
        rc, z, _ = schl(el=el_starter, hg=hg401)
        pr("A2 ElevenLabs 200 starter → «Werbung erlaubt · 28'000 Zeichen frei»",
           "ELEVENLABS: da · Plan starter · Werbung erlaubt · 28'000 Zeichen frei" in z)
        rc, z, _ = schl(el=antwort(200, {"tier": "trial", "character_count": 0, "character_limit": 100, "status": "active"}), hg=hg401)
        pr("A2 Tarif trial → nur Hörproben", "ELEVENLABS: da · Plan trial · nur Hörproben (kein Werberecht)" in z)
        rc, z, _ = schl(el=antwort(200, {"tier": "creator", "character_count": 0, "character_limit": 100, "status": "incomplete"}), hg=hg401)
        pr("A2 Abo «incomplete» → nur Hörproben, Zahlung offen",
           "ELEVENLABS: da · Plan creator · nur Hörproben (kein Werberecht) · Zahlung offen" in z)
        rc, z, _ = schl(el=el401, hg=hg401)
        pr("A3 ElevenLabs 401 invalid_api_key → «ELEVENLABS: fehlt», Exit 0", "ELEVENLABS: fehlt" in z and rc == 0)
        rc, z, _ = schl(el=antwort(401, {"detail": {"status": "needs_authorization", "message": "Missing API key"}}), hg=hg401)
        pr("A3 ElevenLabs 401 needs_authorization (keine Kopfzeile angekommen) → «fehlt (needs_authorization)»",
           "ELEVENLABS: fehlt (needs_authorization)" in z)
        el401_aktiv = antwort(401, {"detail": {"status": "detected_unusual_activity",
                                               "message": "Unusual activity detected. Free Tier usage disabled."}})
        rc, z, _ = schl(el=el401_aktiv, hg=hg401)
        pr("A3 ElevenLabs 401 detected_unusual_activity (Runde 2, Befund 6: Schlüssel kann gültig sein) → «unklar», nicht «fehlt»",
           any(x.startswith("ELEVENLABS: unklar · 401 «detected_unusual_activity»") for x in z) and "ELEVENLABS: fehlt" not in z)
        rc, z, _ = schl(el=antwort(401, {"detail": {"status": "quota_exceeded", "message": "Quota exceeded"}}), hg=hg401)
        pr("A3 ElevenLabs 401 quota_exceeded → «unklar»", any(x.startswith("ELEVENLABS: unklar · 401 «quota_exceeded»") for x in z))
        rc, z, lg = schl(el=el_recht, modelle=antwort(200, []), hg=hg401)
        el_z = [x for x in z if x.startswith("ELEVENLABS:")]
        pr("A4 401 missing_permissions → «da, Recht fehlt», Recht user_read, bestätigt",
           len(el_z) == 1 and el_z[0].startswith("ELEVENLABS: da, Recht fehlt") and "«user_read»" in el_z[0] and "bestätigt (/v1/models)" in el_z[0])
        pr("A4 zweite Probe /v1/models mit derselben Kopfzeile",
           any(x["url"] == EL_MODELLE and x["kopf"] == "xi-api-key" and x["wert"] == PLATZHALTER for x in lg))
        rc, z, _ = schl(el=el_recht403, modelle=el_recht403, hg=hg401)
        pr("A4 403 insufficient_permissions → «da, Recht fehlt»", any(x.startswith("ELEVENLABS: da, Recht fehlt") for x in z))
        rc, z, _ = schl(el=el_recht, modelle=el401, hg=hg401)
        pr("A4 Recht fehlt, aber /v1/models sagt ungültig → «unklar · widersprüchlich»",
           any(x.startswith("ELEVENLABS: unklar · widersprüchlich") for x in z))
        rc, z, _ = schl(el=el_recht, modelle=netzfehler, hg=hg401)
        pr("A4 Recht fehlt, zweite Probe ohne Antwort → «Bestätigung offen»",
           any(x.startswith("ELEVENLABS: da, Recht fehlt") and x.endswith("Bestätigung offen") for x in z))
        rc, z, _ = schl(el=netzfehler, hg=hg401)
        pr("A5 Netzfehler → «unklar», nie «fehlt», Exit 0",
           any(x.startswith("ELEVENLABS: unklar · Netzfehler") for x in z) and "ELEVENLABS: fehlt" not in z and rc == 0)
        rc, z, _ = schl(el=antwort(503, {"detail": {"status": "service_unavailable"}}), hg=hg401)
        pr("A5 HTTP 503 → «unklar»", "ELEVENLABS: unklar · HTTP 503" in z)
        rc, z, _ = schl(el=antwort(429, {"detail": {"status": "rate_limit_exceeded"}}), hg=hg401)
        pr("A5 HTTP 429 → «unklar»", "ELEVENLABS: unklar · HTTP 429" in z)
        rc, z, _ = schl(el=antwort(401, "request blocked: no rule allows host"), hg=hg401)
        pr("A5 401 ohne Dienst-Antwort (Proxy) → «unklar»", "ELEVENLABS: unklar · 401 ohne Antwort des Dienstes (Proxy?)" in z)
        rc, z, _ = schl(el=antwort(403, {"detail": {"status": "forbidden_region", "message": "not here"}}), hg=hg401)
        pr("A5 403 ohne fehlendes Recht → «unklar», nicht «fehlt»", "ELEVENLABS: unklar · HTTP 403" in z)
        rc, z, _ = schl(el=antwort(200, {"hallo": 1}), hg=hg401)
        pr("A5 200 ohne «tier» → «unklar»", "ELEVENLABS: unklar · Antwort ohne Feld «tier»" in z)
        # A6 Geldschranke (Befund 3): ein Probe-Clip nur aus vorhandenem API-Guthaben (wallet > 0, ohne automatisches Nachladen)
        rc, z, _ = schl(el=el401, hg=hg_wallet(0))
        pr("A6 HeyGen API-Guthaben 0 → «nur auflisten», Grund «kein API-Guthaben»", "HEYGEN: da · API-Guthaben 0 API-Credits → nur auflisten" in z
           and zustand_json()["dienste"]["heygen"]["kennzahlen"]["warum"] == "kein API-Guthaben")
        rc, z, _ = schl(el=el401, hg=hg_wallet(25))
        pr("A6 HeyGen API-Guthaben 25 → Probe-Clip möglich", "HEYGEN: da · API-Guthaben 25 API-Credits → ein Probe-Clip möglich" in z)
        rc, z, _ = schl(el=el401, hg=hg_wallet(25, waehrung="usd", nachladen=True))
        pr("A6 API-Guthaben 25 USD, aber automatisches Nachladen an → «nur auflisten» (ein Nachladen wäre eine Zahlung)",
           "HEYGEN: da · API-Guthaben 25 USD, automatisches Nachladen an oder unklar → nur auflisten" in z)
        rc, z, _ = schl(el=el401, hg=hg_wallet(25, waehrung="usd", auto_reload={"threshold_usd": 10}))
        pr("A6 Nachladen-Angabe ohne «enabled» (unklar) → «nur auflisten»",
           "HEYGEN: da · API-Guthaben 25 USD, automatisches Nachladen an oder unklar → nur auflisten" in z)
        rc, z, _ = schl(el=el401, hg=hg_wallet(25, waehrung="usd", auto_reload=None))
        pr("A6 Nachladen null (nicht eingerichtet) → Probe-Clip möglich", "HEYGEN: da · API-Guthaben 25 USD → ein Probe-Clip möglich" in z)
        rc, z, _ = schl(el=el401, hg=hg_wallet("25", waehrung="usd"))
        pr("A6 Guthaben als Text statt Zahl → «API-Guthaben unbekannt → nur auflisten»", "HEYGEN: da · API-Guthaben unbekannt → nur auflisten" in z)
        rc, z, _ = schl(el=el401, hg=hg_wallet(25, waehrung="usd", nachladen=False))
        pr("A6 API-Guthaben 25 USD, Nachladen aus → Probe-Clip möglich", "HEYGEN: da · API-Guthaben 25 USD → ein Probe-Clip möglich" in z)
        rc, z, _ = schl(el=el401, hg=hg_wallet(0.06, waehrung="usd", nachladen=False))
        pr("A6 API-Guthaben 0.06 USD, Nachladen aus (Runde 2, Befund 1: das echte Konto) → «nur auflisten», Stufe 2, kein Probe-Clip",
           "HEYGEN: da · API-Guthaben 0.06 USD (unter 5 für einen Probe-Clip) → nur auflisten" in z
           and zustand_json()["dienste"]["heygen"]["stufe"] == 2
           and zustand_json()["dienste"]["heygen"]["kennzahlen"]["probe_clip"] is False)
        rc, z, _ = schl(el=el401, hg=hg_wallet(4.99, waehrung="usd", nachladen=False))
        pr("A6 API-Guthaben 4.99 USD (knapp unter dem Mindestguthaben) → «nur auflisten»",
           "HEYGEN: da · API-Guthaben 4.99 USD (unter 5 für einen Probe-Clip) → nur auflisten" in z)
        rc, z, _ = schl(el=el401, hg=hg_wallet(5, waehrung="usd", nachladen=False))
        pr("A6 API-Guthaben genau 5 USD → Probe-Clip möglich", "HEYGEN: da · API-Guthaben 5 USD → ein Probe-Clip möglich" in z)
        rc, z, _ = schl(el=el401, hg=antwort(200, {"data": {"billing_type": "wallet", "wallet": {"currency": "usd"}}}))
        pr("A6 Wallet ohne remaining_balance → «API-Guthaben unbekannt → nur auflisten»",
           "HEYGEN: da · API-Guthaben unbekannt → nur auflisten" in z)
        rc, z, _ = schl(el=el401, hg=antwort(200, {"data": {"billing_type": "usage_based", "usage_based": {"spending_current_usd": 3}}}))
        pr("A6 nutzungsbasiert ohne Deckel → «nur auflisten»",
           "HEYGEN: da · nutzungsbasiert (wird nachträglich belastet, kein Guthaben) → nur auflisten" in z)
        rc, z, _ = schl(el=el401, hg=antwort(200, {"data": {"billing_type": "usage_based", "usage_based": {
            "spending_current_usd": 0, "spending_cap_usd": 50}}}))
        pr("A6 nutzungsbasiert MIT Deckel 50 (Prüfer-Fall) → kein Probe-Clip, «nur auflisten»",
           "HEYGEN: da · nutzungsbasiert (wird nachträglich belastet, kein Guthaben) → nur auflisten" in z)
        rc, z, _ = schl(el=el401, hg=antwort(200, {"data": {"billing_type": "subscription", "subscription": {"plan": "pro", "credits": {
            "premium_credits": {"remaining": 500}, "add_on_credits": {"remaining": 20}}}}}))
        pr("A6 Abo-Credits 500 + 20 (Prüfer-Fall) → gelten nicht für API-Schlüssel, «nur auflisten»",
           "HEYGEN: da · Abo pro, 520 Plan-Credits (gelten nicht für API-Schlüssel) → nur auflisten" in z)
        rc, z, _ = schl(el=el401, hg=antwort(401, "<html>blocked</html>"))
        pr("A7 HeyGen 401 ohne Dienst-Antwort → «unklar»", "HEYGEN: unklar · 401 ohne Antwort des Dienstes (Proxy?)" in z)
        rc, z, _ = schl(el=el401, hg=antwort(404, {"error": {"code": "not_found"}}))
        pr("A7 HeyGen 404 → «unklar»", any(x.startswith("HEYGEN: unklar · HTTP 404") for x in z))
        rc, z, _ = schl(el=el401, hg=antwort(200, {"ok": True}))
        pr("A7 HeyGen 200 ohne «data» → «unklar»", "HEYGEN: unklar · Antwort ohne «data»" in z)
        rc, z, _ = schl(el=el401, hg=netzfehler)
        pr("A7 HeyGen Netzfehler → «unklar»", any(x.startswith("HEYGEN: unklar · Netzfehler") for x in z))
        # A10 HeyGen 403 (Befund 2): gültiger Schlüssel ohne Scope account:read ist «da, Recht fehlt», nie «fehlt»
        rc, z, lg = schl(el=el401, hg=hg403_scope, hg_self=hg_self_ok)
        hg_z = [x for x in z if x.startswith("HEYGEN:")]
        pr("A10 HeyGen 403 insufficient_api_key_scope + api_keys/self 200 → «da, Recht fehlt», «account:read», bestätigt, nur auflisten",
           hg_z == ["HEYGEN: da, Recht fehlt · Schlüssel kommt an, ihm fehlt «account:read» · Guthaben unbekannt → nur auflisten · "
                    "bestätigt (/v3/api_keys/self)"])
        pr("A10 … und das ist ein «NEU BEREIT: heygen»", z.count("NEU BEREIT: heygen") == 1)
        pr("A10 Gegenprobe GET /v3/api_keys/self mit X-Api-Key und Platzhalter",
           any(x["url"] == HG_SCHLUESSEL and x["kopf"] == "X-Api-Key" and x["wert"] == PLATZHALTER for x in lg))
        rc, z, _ = schl(el=el401, hg=hg403_scope, hg_self=hg401)
        pr("A10 403 Scope, aber api_keys/self 401 → «unklar · widersprüchlich»",
           any(x.startswith("HEYGEN: unklar · widersprüchlich") for x in z) and "NEU BEREIT: heygen" not in z)
        rc, z, _ = schl(el=el401, hg=hg403_scope, hg_self=netzfehler)
        pr("A10 403 Scope, Gegenprobe ohne Antwort → «da, Recht fehlt · … Bestätigung offen»",
           any(x.startswith("HEYGEN: da, Recht fehlt") and x.endswith("Bestätigung offen") for x in z))
        rc, z, _ = schl(el=el401, hg=antwort(403, {"error": {"code": "forbidden", "message": "Workspace access denied"}}), hg_self=hg_self_ok)
        pr("A10 403 forbidden + api_keys/self 200 → «da, Recht fehlt», «Zugriff (forbidden)»",
           any(x.startswith("HEYGEN: da, Recht fehlt · Schlüssel kommt an, ihm fehlt «Zugriff (forbidden)»") for x in z))
        rc, z, _ = schl(el=el401, hg=antwort(403, {"error": {"code": "region_blocked", "message": "no"}}), hg_self=netzfehler)
        pr("A10 403 mit fremdem Code und Gegenprobe ohne Antwort → «unklar · HTTP 403 (region_blocked)»",
           "HEYGEN: unklar · HTTP 403 (region_blocked)" in z)
        rc, z, _ = schl(el=el401, hg=antwort(403, {"error": {"code": "region_blocked", "message": "no"}}), hg_self=hg_self_ok)
        pr("A10 403 mit fremdem Code, aber api_keys/self 200 → «da, Recht fehlt» (der Schlüssel ist da)",
           any(x.startswith("HEYGEN: da, Recht fehlt") for x in z))
        hg401_weg = antwort(401, {"error": {"code": "api_key_owner_workspace_access_revoked", "message": "Owner access revoked"}})
        rc, z, _ = schl(el=el401, hg=hg401_weg)
        pr("A11 HeyGen 401 mit anderem error.code → «unklar · 401 «…»», nie «fehlt»",
           any(x.startswith("HEYGEN: unklar · 401 «api_key_owner_workspace_access_revoked»") for x in z) and "HEYGEN: fehlt" not in z)
        code_schluessel = "hg" + "_" + "A1b2C3d4E5f6" * 2          # ein Dienst spiegelt den Schlüssel im Feld error.code
        rc, z, _ = schl(el=el401, hg=antwort(401, {"error": {"code": code_schluessel, "message": "nein"}}))
        pr("A11 Schlüssel im Feld error.code wird gekürzt", any(x.startswith("HEYGEN: unklar · 401 «[gekürzt]»") for x in z)
           and code_schluessel not in "".join(z))
        rc, z, _ = schl(el=el401, hg=antwort(401, {"error": {"message": "nein"}}))
        pr("A11 HeyGen 401 ohne error.code → «unklar»", any(x.startswith("HEYGEN: unklar · 401 «401»") for x in z))
        rc, z, _ = schl(el=el401, hg=hg403_scope, hg_self=hg401_weg)
        pr("A11 Gegenprobe 401 mit anderem Code widerspricht nicht: «da, Recht fehlt · … Bestätigung offen»",
           any(x.startswith("HEYGEN: da, Recht fehlt") and x.endswith("Bestätigung offen") for x in z))
        az401 = antwort(401, {"error": {"code": "401", "message": f"Access denied for key {az_wert}"}})
        rc, z, lg = schl(el=el401, hg=hg401, az=az401, az_key=az_wert)
        pr("A8 Azure 401 → «AZURE: Schlüssel abgelehnt (401)»", "AZURE: Schlüssel abgelehnt (401)" in z)
        pr("A8 Azure-Kopfzeile trägt den Wert aus AZURE_SPEECH_KEY",
           any(x["kopf"] == "Ocp-Apim-Subscription-Key" and x["wert"] == az_wert and "switzerlandnorth" in x["url"] for x in lg))
        rc, z, _ = schl(el=el401, hg=hg401, az=antwort(200, [{"Locale": "de-CH"}, {"Locale": "de-DE"}, {"Locale": "en-US"}]), az_key=az_wert)
        pr("A8 Azure 200 → Stimmen gezählt", "AZURE: da · 3 Stimmen (2 Deutsch, 1 Schweiz) · Region switzerlandnorth" in z)
        rc, z, _ = schl(el=el401, hg=hg401, az=netzfehler, az_key=az_wert)
        pr("A8 Azure Netzfehler → «unklar»", any(x.startswith("AZURE: unklar · Netzfehler") for x in z))
        rc, z, _ = schl(el=el401, hg=hg401, az=antwort(200, []), az_key=az_wert, AZURE_SPEECH_REGION="westeurope", netz_region="westeurope")
        pr("A9 Azure-Region aus der Umgebung", "AZURE: da · 0 Stimmen (0 Deutsch, 0 Schweiz) · Region westeurope" in z)
        rc, z, _ = schl(el=el401, hg=hg401, az=antwort(200, []), az_key=az_wert, AZURE_SPEECH_REGION="evil.example/x")
        pr("A9 ungültige Region → switzerlandnorth (nichts Fremdes in der Adresse)",
           "AZURE: da · 0 Stimmen (0 Deutsch, 0 Schweiz) · Region switzerlandnorth" in z)

        # ---- B «NEU BEREIT» genau einmal je Wechsel (Zustand bleibt zwischen den Läufen)
        rc, z, _ = schl(el=el401, hg=hg401)
        pr("B0 beide fehlen → kein «NEU BEREIT»", not any(x.startswith("NEU BEREIT") for x in z))
        rc, z, _ = schl(el=netzfehler, hg=hg401, frisch=False)
        pr("B1 fehlt → unklar → kein «NEU BEREIT»", not any(x.startswith("NEU BEREIT") for x in z))
        rc, z, _ = schl(el=el_starter, hg=hg401, frisch=False)
        pr("B2 Wechsel auf da → genau eine Zeile «NEU BEREIT: elevenlabs»",
           z.count("NEU BEREIT: elevenlabs") == 1 and "NEU BEREIT: heygen" not in z)
        rc, z, _ = schl(el=el_starter, hg=hg401, frisch=False)
        pr("B3 zweiter Lauf → kein «NEU BEREIT» mehr", not any(x.startswith("NEU BEREIT") for x in z))
        rc, z, _ = schl(el=netzfehler, hg=hg401, frisch=False)
        with open(zustand, encoding="utf-8") as f:
            st = json.load(f)
        pr("B4 da → unklar: kein «NEU BEREIT», letzter bekannter Stand bleibt «da»",
           not any(x.startswith("NEU BEREIT") for x in z) and st["dienste"]["elevenlabs"]["status"] == "unklar"
           and st["dienste"]["elevenlabs"]["letzter_bekannter"] == "da")
        rc, z, _ = schl(el=el_starter, hg=hg401, frisch=False)
        pr("B5 unklar → da: kein zweites «NEU BEREIT»", not any(x.startswith("NEU BEREIT") for x in z))
        rc, z, _ = schl(el=el_starter, hg=hg_wallet(0), frisch=False)
        pr("B6 HeyGen kommt dazu → genau «NEU BEREIT: heygen»", z.count("NEU BEREIT: heygen") == 1 and "NEU BEREIT: elevenlabs" not in z)
        rc, z, _ = schl(el=el401, hg=hg_wallet(0), frisch=False)
        rc, z, _ = schl(el=el_starter, hg=hg_wallet(0), frisch=False)
        pr("B7 Schlüssel weg und wieder da → erneut «NEU BEREIT: elevenlabs»", z.count("NEU BEREIT: elevenlabs") == 1)
        rc, z, _ = schl(el=el_recht, modelle=antwort(200, []), hg=hg_wallet(0), frisch=False)
        pr("B8 da → da, Recht fehlt: kein «NEU BEREIT»", not any(x.startswith("NEU BEREIT") for x in z))
        rc, z, _ = schl(el=el_free, hg=hg_wallet(0), frisch=False)
        pr("B11 da, Recht fehlt → da (Recht ergänzt, Befund 8b): genau «NEU BEREIT: elevenlabs», Plan und «nur Hörproben» in der Zeile",
           z.count("NEU BEREIT: elevenlabs") == 1 and "ELEVENLABS: da · Plan free · nur Hörproben (kein Werberecht)" in z)
        rc, z, _ = schl(el=el_free, hg=hg_wallet(0), frisch=False)
        pr("B11 danach kein weiteres «NEU BEREIT»", not any(x.startswith("NEU BEREIT") for x in z))
        rc, z, _ = schl(el=el_starter, hg=hg_wallet(0), frisch=False)
        pr("B13 Gratis-Plan → bezahlter Plan (Werbung neu erlaubt): «NEU BEREIT: elevenlabs»",
           z.count("NEU BEREIT: elevenlabs") == 1 and "NEU BEREIT: heygen" not in z)
        rc, z, _ = schl(el=el_starter, hg=hg_wallet(25), frisch=False)
        pr("B14 HeyGen-Guthaben 0 → 25 (Probe-Clip neu möglich): «NEU BEREIT: heygen»",
           z.count("NEU BEREIT: heygen") == 1 and "NEU BEREIT: elevenlabs" not in z)
        rc, z, _ = schl(el=el_free, hg=hg_wallet(0), frisch=False)
        pr("B15 Schritt nach unten (bezahlt → gratis, Guthaben 25 → 0): kein «NEU BEREIT»", not any(x.startswith("NEU BEREIT") for x in z))
        rc, z, _ = schl(el=netzfehler, hg=netzfehler, frisch=False)
        rc, z, _ = schl(el=el_free, hg=hg_wallet(0), frisch=False)
        pr("B15 … «unklar» dazwischen, dann derselbe Stand: weiter kein «NEU BEREIT»", not any(x.startswith("NEU BEREIT") for x in z))
        rc, z, _ = schl(el=el401, hg=hg401, az=az401, az_key=az_wert, frisch=False)
        rc, z, _ = schl(el=el401, hg=hg401, az=antwort(200, []), az_key=az_wert, frisch=False)
        pr("B9 Azure wird da → kein «NEU BEREIT: azure»", "NEU BEREIT: azure" not in z)
        rc, z, _ = schl(el=el401, hg=hg403_scope, hg_self=hg_self_ok, frisch=False)
        pr("B12 HeyGen fehlt → da, Recht fehlt: «NEU BEREIT: heygen»", z.count("NEU BEREIT: heygen") == 1)
        rc, z, _ = schl(el=el401, hg=hg_wallet(0), frisch=False)
        pr("B12 HeyGen da, Recht fehlt → da (Recht ergänzt): erneut «NEU BEREIT: heygen»", z.count("NEU BEREIT: heygen") == 1)
        rc, z, _ = schl(el=el401, hg=hg_wallet(0.06, waehrung="usd", nachladen=False))
        pr("B16 Schlüssel neu da mit Guthaben 0.06 → «NEU BEREIT: heygen» (Stufe 2), Zeile «nur auflisten»",
           z.count("NEU BEREIT: heygen") == 1 and any(x.startswith("HEYGEN:") and x.endswith("→ nur auflisten") for x in z))
        rc, z, _ = schl(el=el401, hg=hg_wallet(25, waehrung="usd", nachladen=False), frisch=False)
        pr("B16 … später echt aufgeladen (0.06 → 25): erneut «NEU BEREIT: heygen» und «ein Probe-Clip möglich» (Runde 2, Befund 1)",
           z.count("NEU BEREIT: heygen") == 1 and "HEYGEN: da · API-Guthaben 25 USD → ein Probe-Clip möglich" in z)
        rc, z, _ = schl(el=el_starter, hg=hg401)
        rc, z, _ = schl(el=el401_aktiv, hg=hg401, frisch=False)
        rc, z, _ = schl(el=el_starter, hg=hg401, frisch=False)
        pr("B17 bezahlter Plan → 401 «ungewöhnliche Aktivität» → wieder da: kein zweites «NEU BEREIT» (Runde 2, Befund 6)",
           not any(x.startswith("NEU BEREIT") for x in z) and zustand_json()["dienste"]["elevenlabs"]["stufe"] == 3)
        sperre = os.path.join(td, "datei_statt_ordner")
        with open(sperre, "w") as f:
            f.write("x")
        rc, z, _ = schl(el=el_starter, hg=hg401, MEDIEN_EINGANG_ZUSTAND=os.path.join(sperre, "zustand.json"))
        pr("B10 Zustand nicht schreibbar → Exit ≠ 0 und kein «NEU BEREIT» (sonst käme es beim nächsten Lauf doppelt)",
           rc != 0 and not any(x.startswith("NEU BEREIT") for x in z))

        # ---- P der EINE Probe-Clip (Befund 8a): vermerkt vor dem Auftrag, überlebt Schlüssel weg/wieder da
        rc, z, _ = schl(el=el401, hg=hg_wallet(25))
        pr("P0 Guthaben 25 → «ein Probe-Clip möglich»", "HEYGEN: da · API-Guthaben 25 API-Credits → ein Probe-Clip möglich" in z)
        rc, out, _ = lauf("--probe-clip", "Uhr Classic, 15 s", "--preis", "2", *clip_ok)
        pr("P1 --probe-clip → Exit 0 «PROBE-CLIP FREI», Vermerk angelegt", rc == 0 and out.startswith("PROBE-CLIP FREI") and os.path.exists(clip))
        with open(clip, encoding="utf-8") as f:
            pr("P1 Vermerk trägt Preis 2 und Guthaben 25", (lambda v: v.get("preis") == 2 and v.get("guthaben") == 25)(json.load(f)))
        vorher_clip = sha256(clip) if os.path.exists(clip) else None
        rc, out, _ = lauf("--probe-clip", "Uhr Classic, 15 s, zweiter Versuch", "--preis", "2", *clip_ok)
        pr("P2 zweiter --probe-clip → Exit 3 «SCHON VERMERKT», Vermerk unverändert",
           rc == 3 and out.startswith("PROBE-CLIP SCHON VERMERKT") and os.path.exists(clip) and sha256(clip) == vorher_clip)
        rc, z, _ = schl(el=el401, hg=hg_wallet(25), frisch=False)
        pr("P3 --schluessel nach dem Vermerk → «Probe-Clip schon vermerkt (…) → nur auflisten»",
           any(x.startswith("HEYGEN: da · API-Guthaben 25 API-Credits · Probe-Clip schon vermerkt (") and x.endswith("→ nur auflisten") for x in z))
        rc, z, _ = schl(el=el401, hg=hg401, frisch=False)
        rc, z, _ = schl(el=el401, hg=hg_wallet(25), frisch=False)
        pr("P4 Schlüssel weg und wieder da: «NEU BEREIT: heygen», aber weiter «nur auflisten» (kein zweiter Clip)",
           z.count("NEU BEREIT: heygen") == 1 and any(x.startswith("HEYGEN: da") and "Probe-Clip schon vermerkt" in x
                                                      and x.endswith("→ nur auflisten") for x in z))
        rc, out, _ = lauf("--probe-clip", "Uhr Classic, 15 s, dritter Versuch", "--preis", "2", *clip_ok)
        pr("P4 … und --probe-clip bleibt verweigert", rc in (3, 4) and sha256(clip) == vorher_clip)
        os.unlink(clip)
        rc, z, _ = schl(el=el401, hg=hg_wallet(0))
        rc, out, _ = lauf("--probe-clip", "Uhr Classic, 15 s", "--preis", "2", *clip_ok)
        pr("P5 kein Guthaben → --probe-clip Exit 4, kein Vermerk", rc == 4 and out.startswith("KEIN PROBE-CLIP") and not os.path.exists(clip))
        rc, z, _ = schl(el=el401, hg=hg_wallet(25))
        with open(zustand, encoding="utf-8") as f:
            st = json.load(f)
        st["zeit_utc"] = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=4)).strftime("%Y-%m-%dT%H:%M:%SZ")
        with open(zustand, "w", encoding="utf-8") as f:
            json.dump(st, f)
        rc, out, _ = lauf("--probe-clip", "Uhr Classic, 15 s", "--preis", "2", *clip_ok)
        pr("P6 letzte Prüfung 4 h alt → Exit 4, kein Vermerk", rc == 4 and "älter als 3 Stunden" in out and not os.path.exists(clip))
        rc, z, _ = schl(el=el401, hg=hg403_scope, hg_self=hg_self_ok)
        rc, out, _ = lauf("--probe-clip", "Uhr Classic, 15 s", "--preis", "2", *clip_ok)
        pr("P7 HeyGen «da, Recht fehlt» → Exit 4, kein Vermerk", rc == 4 and not os.path.exists(clip))
        with open(clip, "w", encoding="utf-8") as f:
            f.write("{kaputt")
        rc, z, _ = schl(el=el401, hg=hg_wallet(25))
        rc2, out, _ = lauf("--probe-clip", "Uhr Classic, 15 s", "--preis", "2", *clip_ok)
        with open(clip, encoding="utf-8") as f:
            kaputt_bleibt = f.read() == "{kaputt"
        pr("P8 unlesbarer Vermerk gilt als vorhanden: «schon vermerkt (?) → nur auflisten», --probe-clip verweigert, Vermerk unverändert",
           any("Probe-Clip schon vermerkt (?)" in x and x.endswith("→ nur auflisten") for x in z) and rc2 in (3, 4) and kaputt_bleibt)
        os.unlink(clip)
        rc, out, _ = lauf("--probe-clip", "a\tb", "--preis", "2", *clip_ok)
        pr("P9 Notiz mit Tab → Exit 2", rc == 2 and not os.path.exists(clip))
        # P10–P15 Preis-Tor (Runde 2, Befund 1): ohne bekannten Preis, über dem Guthaben oder über der Obergrenze kein Vermerk
        rc, z, _ = schl(el=el401, hg=hg_wallet(25, waehrung="usd", nachladen=False))
        rc, out, _ = lauf("--probe-clip", "Uhr Classic, 15 s", *clip_ok)
        pr("P10 --probe-clip ohne --preis → Exit 4 «Preis unbekannt», kein Vermerk",
           rc == 4 and out.startswith("KEIN PROBE-CLIP: Preis unbekannt") and not os.path.exists(clip))
        rc_n, out_n, _ = lauf("--probe-clip", "Uhr Classic, 15 s", "--preis", "nan", *clip_ok)
        rc_0, out_0, _ = lauf("--probe-clip", "Uhr Classic, 15 s", "--preis", "0", *clip_ok)
        rc_m, out_m, _ = lauf("--probe-clip", "Uhr Classic, 15 s", "--preis=-1", *clip_ok)
        pr("P11 --preis nan, 0 oder negativ → Exit 4 «Preis unbekannt», kein Vermerk",
           (rc_n, rc_0, rc_m) == (4, 4, 4) and all("Preis unbekannt" in o for o in (out_n, out_0, out_m)) and not os.path.exists(clip))
        rc, out, _ = lauf("--probe-clip", "Uhr Classic, 15 s", "--preis", "6", *clip_ok)
        pr("P12 Preis 6 über der Obergrenze 5 (Guthaben 25) → Exit 4, kein Vermerk",
           rc == 4 and "über der Obergrenze 5" in out and not os.path.exists(clip))
        st = zustand_json()                      # Zustand, wie ihn die Fassung vor Runde 2 für das echte Konto schrieb (Prüfer-Fall)
        st["dienste"]["heygen"]["kennzahlen"].update(guthaben=0.06, probe_clip=True)
        with open(zustand, "w", encoding="utf-8") as f:
            json.dump(st, f)
        rc, out, _ = lauf("--probe-clip", "Uhr Classic, 20 s", "--preis", "2", *clip_ok)
        pr("P13 alter Zustand «ein Probe-Clip möglich» bei Guthaben 0.06, Preis 2 → Exit 4 «402 insufficient_credit», kein Vermerk",
           rc == 4 and "402 insufficient_credit" in out and "0.06" in out and not os.path.exists(clip))
        rc, z, _ = schl(el=el401, hg=hg_wallet(25, waehrung="usd", nachladen=True))
        rc, out, _ = lauf("--probe-clip", "Uhr Classic, 15 s", "--preis", "2", *clip_ok)
        pr("P14 Guthaben 25 reicht für Preis 2, aber Nachladen an («nur auflisten») → Exit 4, kein Vermerk",
           rc == 4 and out.startswith("KEIN PROBE-CLIP: die letzte Prüfung sagt") and not os.path.exists(clip))
        rc, z, _ = schl(el=el401, hg=hg_wallet(25, waehrung="usd", nachladen=False))
        rc, out, _ = lauf("--probe-clip", "Uhr Classic, 15 s", "--preis", "5", *clip_ok)
        pr("P15 Preis genau an der Obergrenze 5, Guthaben 25 → Exit 0, Vermerk", rc == 0 and os.path.exists(clip))
        os.unlink(clip)

        # P16–P24 Engine-Tor: der Look entscheidet, welche Engine geht (400 bei nicht gelisteter); ohne Prüfung kein Vermerk
        def engine_fall(*args, **netz_extra):
            if os.path.exists(clip):
                os.unlink(clip)
            schl(el=el401, hg=hg_wallet(25, waehrung="usd", nachladen=False))
            netz_setzen(el=el401, hg=hg_wallet(25, waehrung="usd", nachladen=False), **netz_extra)
            rc, out, _ = lauf("--probe-clip", "Uhr Classic, 15 s", "--preis", "2", *args)
            return rc, out, os.path.exists(clip), log_lesen()
        rc, out, da, lg = engine_fall(*clip_ok)
        pr("P16 Look mit avatar_iii → Exit 0, GET auf den Look mit X-Api-Key und Platzhalter",
           rc == 0 and da and any(x["url"] == HG_LOOK.format(look=look_id) and x["kopf"] == "X-Api-Key"
                                  and x["wert"] == PLATZHALTER for x in lg))
        erwartet = ('AUFTRAG: {"type": "avatar", "avatar_id": "' + look_id + '", "script": "<Text>", "voice_id": "<voice_id>", '
                    '"engine": {"type": "avatar_iii"}, "resolution": "720p", "aspect_ratio": "9:16"}')
        pr("P16 AUFTRAG-Zeile trägt avatar_id, avatar_iii und 720p; der Vermerk Look und Engine",
           erwartet in zl(out) and da and (lambda v: (v.get("look"), v.get("engine")) == (look_id, "avatar_iii"))(json.loads(open(clip).read())))
        rc, out, da, _ = engine_fall("--look", look6_id, "--engine", "avatar_iv")
        pr("P17 Look kann nur heygen-avatar-6/-turbo, Engine avatar_iv (HeyGen: 400) → Exit 4, kein Vermerk",
           rc == 4 and "unterstützt die Engine «avatar_iv» nicht" in out and not da)
        rc, out, da, _ = engine_fall("--look", look6_id, "--engine", "heygen-avatar-6-turbo")
        pr("P17 derselbe Look mit heygen-avatar-6-turbo (günstigste) → Exit 0, AUFTRAG mit 1080p",
           rc == 0 and da and '"engine": {"type": "heygen-avatar-6-turbo"}, "resolution": "1080p"' in out)
        rc, out, da, _ = engine_fall("--look", look_id, "--engine", "avatar_iv")
        pr("P18 unterstützte, aber nicht die günstigste Engine → Exit 4, kein Vermerk",
           rc == 4 and "nicht die günstigste" in out and "«avatar_iii»" in out and not da)
        rc, out, da, _ = engine_fall(*clip_ok, look=look_antwort(look_id, code=404))
        pr("P19 Look 404 → Exit 4, kein Vermerk", rc == 4 and "HTTP 404" in out and not da)
        rc, out, da, _ = engine_fall(*clip_ok, look=netzfehler)
        pr("P20 Look nicht erreichbar → Exit 4, kein Vermerk", rc == 4 and "nicht prüfbar" in out and not da)
        rc, out, da, _ = engine_fall(*clip_ok, look=look_antwort("ein_anderer_look_123"))
        pr("P21 Antwort zu einem anderen Look → Exit 4, kein Vermerk", rc == 4 and "nicht zum angefragten" in out and not da)
        rc, out, da, _ = engine_fall(*clip_ok, look=look_antwort(look_id, status="processing"))
        pr("P22 Look noch nicht fertig → Exit 4, kein Vermerk", rc == 4 and "noch nicht fertig" in out and not da)
        rc, out, da, lg = engine_fall("--look", look_id)
        rc2, out2, da2, _ = engine_fall("--engine", "avatar_iii")
        pr("P23 ohne --engine oder ohne --look → Exit 4 «Look und Engine fehlen», kein Vermerk, keine Anfrage",
           (rc, rc2) == (4, 4) and "Look und Engine fehlen" in out and "Look und Engine fehlen" in out2 and not da and not da2 and not lg)
        rc, out, da, lg = engine_fall("--look", "../users/me?x=1", "--engine", "avatar_iii")
        rc2, _, da2, lg2 = engine_fall("--look", look_id + "/../x?y=1", "--engine", "avatar_iii")
        pr("P24 avatar_id mit Pfadzeichen (am Anfang oder hinten angehängt) → Exit 2, keine Anfrage, kein Vermerk",
           (rc, rc2) == (2, 2) and not da and not da2 and not lg and not lg2)
        pr("P25 Look-Adresse ist die gemessene (200 am 22.12.): /v3/avatars/looks/<avatar_id>",
           HG_LOOK == "https://api.heygen.com/v3/avatars/looks/" + "{look}")
        if os.path.exists(clip):
            os.unlink(clip)

        # ---- C Geheimnisse: Meldungen der Dienste spiegeln Platzhalter und Azure-Wert — nichts davon in Ausgabe oder Zustand
        netz_setzen(el=el_recht, modelle=antwort(200, []), hg=hg401, az=az401)
        rc, out, _ = lauf("--schluessel", "--json", az=az_wert)
        j = _json(out)
        pr("C1 --json ist gültiges JSON mit drei Diensten", isinstance(j, dict) and set(j.get("dienste", {})) == {"elevenlabs", "heygen", "azure"})
        pr("C1 gespiegelte Meldungen geschwärzt", isinstance(j, dict) and "***" in j["dienste"]["elevenlabs"].get("meldung", "")
           and "[gekürzt]" in j["dienste"]["azure"].get("meldung", "") and az_wert not in out)
        with open(zustand, encoding="utf-8") as f:
            zt = f.read()
        pr("C2 Zustand ohne Platzhalter und ohne Azure-Wert", PLATZHALTER not in zt and az_wert not in zt)
        # C3 (Runde 2, Befund 5): ein Dienst spiegelt den ECHTEN Schlüssel (den wir nicht kennen) im Fehlertext
        # zur Laufzeit zusammengesetzt: im Quelltext steht keine Zeichenfolge, die ein Geheimnis-Scanner für einen Schlüssel hält
        echt_el, echt_hg, echt_az = "sk" + "_" + "9f8e7d6c5b4a" * 3, "hg" + "_" + "A1b2C3d4E5f6" * 2, "0123456789abcdef" * 2
        netz_setzen(el=antwort(401, {"detail": {"status": "invalid_api_key", "message": f"Invalid API key: {echt_el}"}}),
                    hg=antwort(401, {"error": {"code": "unauthorized", "message": f"Unauthorized key {echt_hg} for this workspace"}}),
                    az=antwort(401, {"error": {"code": "401", "message": f"Access denied due to invalid subscription key {echt_az}."}}))
        rc, out, _ = lauf("--schluessel", "--json", az=az_wert)
        j = _json(out) or {}
        with open(zustand, encoding="utf-8") as f:
            zt = f.read()
        pr("C3 vom Dienst gespiegelte Schlüssel-Zeichenfolgen stehen weder in der Ausgabe noch im Zustand",
           rc == 0 and not any(w in out or w in zt for w in (echt_el, echt_hg, echt_az)))
        pr("C3 die Meldung bleibt lesbar («Invalid API key: [gekürzt]»), Status weiter «fehlt»",
           j.get("dienste", {}).get("elevenlabs", {}).get("meldung") == "Invalid API key: [gekürzt]"
           and j["dienste"]["elevenlabs"]["status"] == "fehlt" and j["dienste"]["heygen"]["status"] == "fehlt"
           and "[gekürzt]" in j["dienste"]["heygen"].get("meldung", "") and "[gekürzt]" in j["dienste"]["azure"].get("meldung", ""))
        pr("C3 gewöhnliche Wörter werden nicht gekürzt", _meldung("The API key is valid but lacks insufficient_api_key_scope account:read")
           == "The API key is valid but lacks insufficient_api_key_scope account:read")

        # ---- N der echte curl-Weg (Runde 2, Befund 4): falsches curl im PATH protokolliert Argumente und stdin
        fake = os.path.join(td, "fakebin")
        os.makedirs(fake)
        f_argv, f_stdin = os.path.join(td, "curl_argv.log"), os.path.join(td, "curl_stdin.log")
        with open(os.path.join(fake, "curl"), "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\n"
                    "printf '%s\\n' \"$@\" >> \"$FAKE_ARGV\"\nprintf '%s\\n' '=====' >> \"$FAKE_ARGV\"\ncat >> \"$FAKE_STDIN\"\n"
                    "while [ $# -gt 0 ]; do\n  if [ \"$1\" = \"-o\" ]; then shift; "
                    "printf '%s' '{\"detail\":{\"status\":\"invalid_api_key\",\"message\":\"Invalid API key\"}}' > \"$1\"; fi\n  shift\ndone\n"
                    "printf '401'\n")
        os.chmod(os.path.join(fake, "curl"), 0o755)
        rc, out, _ = lauf("--schluessel", az=az_wert, MEDIEN_EINGANG_NETZ_ATTRAPPE="", PATH=fake + os.pathsep + basis.get("PATH", ""),
                          FAKE_ARGV=f_argv, FAKE_STDIN=f_stdin)
        try:
            with open(f_argv, encoding="utf-8") as f:
                argv_t = f.read()
            with open(f_stdin, encoding="utf-8") as f:
                stdin_t = f.read()
        except OSError:
            argv_t = stdin_t = ""
        aufrufe = [a for a in argv_t.split("=====\n") if a.strip()]
        pr("N1 ohne Attrappe läuft der echte curl-Weg: drei Aufrufe, «ELEVENLABS: fehlt», «AZURE: Schlüssel abgelehnt (401)»",
           rc == 0 and len(aufrufe) == 3 and "ELEVENLABS: fehlt" in out and "AZURE: Schlüssel abgelehnt (401)" in out)
        pr("N2 kein Kopfwert in der Befehlszeile (Prozessliste): weder Azure-Wert noch Platzhalter noch der Kopfname mit Wert",
           bool(aufrufe) and az_wert not in argv_t and PLATZHALTER not in argv_t and "Ocp-Apim-Subscription-Key" not in argv_t
           and "xi-api-key" not in argv_t)
        pr("N3 die Kopfzeile geht über stdin (-H @-): Azure-Wert, xi-api-key und X-Api-Key mit Platzhalter",
           f"Ocp-Apim-Subscription-Key: {az_wert}\n" in stdin_t and f"xi-api-key: {PLATZHALTER}\n" in stdin_t
           and f"X-Api-Key: {PLATZHALTER}\n" in stdin_t and all("-H\n@-\n" in a for a in aufrufe))
        pr("N4 jeder Aufruf mit Zeitgrenze (--max-time 20), eigenem User-Agent und der Adresse als letztem Argument",
           bool(aufrufe) and all("--max-time\n20\n" in a and f"-A\n{UA}\n" in a and a.strip().splitlines()[-1].startswith("https://")
                                 for a in aufrufe))
        for p_log in (f_argv, f_stdin):
            if os.path.exists(p_log):
                os.unlink(p_log)

        # ---- E --erledigt (vor D: legt das Ledger an und macht «Alt.wav» bekannt)
        f6 = "1FFFFFFFFFFFbekannt6"
        rc, out, _ = lauf("--erledigt", f6, "--status", "aufgenommen", "--titel", "Alt.wav", "--bytes", "1000")
        with open(ledger, encoding="utf-8") as f:
            lt = f.read()
        pr("E1 --erledigt hängt eine Zeile an (Ledger mit Kopf und Seed angelegt)", rc == 0 and f"\t{f6}\tAlt.wav\t1000\taufgenommen\t" in lt
           and lt.startswith("\t".join(LEDGER_KOPF) + "\n") and f"\t{SEED['drive_id']}\t" in lt)
        vorher = sha256(ledger)
        rc, out, _ = lauf("--erledigt", f6, "--status", "aufgenommen", "--titel", "Alt.wav")
        pr("E2 zweiter Aufruf, gleiche ID und Status → ändert nichts", rc == 0 and sha256(ledger) == vorher and out.startswith("UNVERÄNDERT"))
        rc, out, _ = lauf("--erledigt", "kaputt\tid12345", "--status", "fehler")
        pr("E3 ungültige Drive-ID → Exit 2, Ledger unverändert", rc == 2 and sha256(ledger) == vorher)
        rc, out, _ = lauf("--erledigt", f6, "--status", "unbekannt")
        pr("E4 unbekannter Status → Exit 2, Ledger unverändert", rc == 2 and sha256(ledger) == vorher)
        # E7–E9 Aufruffehler von musik_aufnehmen.py (Befund 7): nicht eintragen, die Datei bleibt neu; Lied-Gründe werden eingetragen
        fa = "1AUFRUFFEHLER0000007"
        rc, out, _ = lauf("--erledigt", fa, "--status", "verweigert", "--notiz",
                          "VERWEIGERT: Lizenzangabe: eine Zeile, ohne das Wort «BPM» (schnitt.py liest das Tempo aus derselben Zeile)")
        pr("E7 verweigert mit Notiz «Lizenzangabe: eine Zeile …» → Exit 2 AUFRUFFEHLER, Ledger unverändert",
           rc == 2 and out.startswith("AUFRUFFEHLER") and sha256(ledger) == vorher)
        rc, out, _ = lauf("--erledigt", fa, "--status", "fehler", "--notiz", "VERWEIGERT: Name «Suno Lied» ist kein kebab-Name (klein, …)")
        pr("E8 fehler mit «kein kebab-Name» → Exit 2 AUFRUFFEHLER", rc == 2 and out.startswith("AUFRUFFEHLER") and sha256(ledger) == vorher)
        rc, out, _ = lauf("--erledigt", fa, "--status", "verweigert", "--notiz",
                          "VERWEIGERT: Stimmung ['party'] gibt es nicht — Schlüssel aus _stimmung.json: schmuck, beauty (oder nur «ruht»)")
        pr("E8 unbekannte Stimmung → Exit 2 AUFRUFFEHLER", rc == 2 and sha256(ledger) == vorher)
        rc, out, _ = lauf("--erledigt", fa, "--status", "verweigert", "--notiz",
                          "VERWEIGERT: Tempo unsicher (Kamm 117 BPM, librosa 0) — mit --bpm N festlegen")
        pr("E9 Lied-Grund (Tempo unsicher) → eingetragen", rc == 0 and out.startswith("EINGETRAGEN") and sha256(ledger) != vorher)
        rc, out, _ = lauf("--erledigt", "1VONHANDvonhand00010", "--status", "von-hand", "--notiz", "von Hand prüfen: keine Erstellzeit")
        pr("E10 Status «von-hand» → eingetragen", rc == 0 and out.startswith("EINGETRAGEN"))
        try:
            with open(os.path.join(REPO, "tools", "musik_aufnehmen.py"), encoding="utf-8") as f:
                meldungen = verweigert_meldungen(f.read())
        except OSError:
            meldungen = []
        unklar = [t for t in meldungen if bool(AUFRUFFEHLER.search(t)) == bool(LIED_GRUND.search(t))]
        pr(f"E11 jede der {len(meldungen)} Verweigert-Meldungen von tools/musik_aufnehmen.py ist genau eines: Aufruffehler oder Lied-Grund"
           + (f" (offen: {unklar})" if unklar else ""), len(meldungen) >= 20 and not unklar)
        pr("E11 Gegenprobe: «Tempo unsicher» ist ein Lied-Grund, «kein kebab-Name» ein Aufruffehler",
           LIED_GRUND.search("Tempo unsicher (Kamm 117 BPM)") and not AUFRUFFEHLER.search("Tempo unsicher (Kamm 117 BPM)")
           and AUFRUFFEHLER.search("Name «X» ist kein kebab-Name") and not LIED_GRUND.search("Name «X» ist kein kebab-Name"))
        vorher = sha256(ledger)

        # ---- D --drive-neu
        O = MUSIK_ORDNER_ID

        def d(i, titel, mime="audio/wav", groesse=5_000_000, eltern=O, **x):
            r = dict(id=i, title=titel, mimeType=mime, parentId=eltern, createdTime="2026-12-22T10:00:00.000Z")
            if groesse is not None:
                r["fileSize"] = str(groesse)
            r.update(x)
            return r
        f1 = d("1AAAAAAAAAAAordner01", "Glanz für Zürich.wav")
        f2 = d("1BBBBBBBBBBBpraefix2", "LuxeStyle · Mondlicht Boulevard.mp3", mime="audio/mpeg", groesse=3_000_000, eltern="1ANDERERordner000000")
        f3 = d("1CCCCCCCCCCCatmo0003", "LuxeStyle_HEPA_Ad_9x16_atmo.aac", mime="audio/vnd.dlna.adts", groesse=130625)
        f4 = d("1DDDDDDDDDDDbild0004", "Cover.png", mime="image/png", groesse=20000)
        f5 = d("1EEEEEEEEEEEgross005", "Langes Stück.wav", groesse=60 * 1048576)
        f6d = d(f6, "Alt.wav", groesse=1000)
        f7 = d(SEED["drive_id"], SEED["titel"], mime="audio/x-wav", groesse=3162622, eltern="1ICebHRWL0R3sIZBAqsKMOM2vRhdNSK0L")
        f8 = d("1GGGGGGGGGGGfremd008", "Random Song.wav", groesse=1000, eltern="1ANDERERordner000000")
        f9 = d("1HHHHHHHHHHHnfd00009", "Fu\u0308r Zu\u0308rich.wav")
        f10 = d("1IIIIIIIIIIIpapier10", "Gelöscht.wav", trashed=True)
        f11 = d("1JJJJJJJJJJJohne0011", "Ohne Grösse.wav", groesse=None)
        seite1 = {"content": [{"type": "text", "text": json.dumps({"files": [f1, f2, f3, f4, f5], "nextPageToken": "weiter"})}]}
        seite2 = {"files": [f1, f6d, f7, f8, f9, f10, f11]}
        dj = os.path.join(td, "drive.json")
        with open(dj, "w", encoding="utf-8") as f:
            json.dump([seite1, seite2], f, ensure_ascii=False)
        with open(os.path.join(md, "suno-glanz-fuer-zuerich.wav"), "wb") as f:
            f.write(b"vergeben")
        rc, out, _ = lauf("--drive-neu", dj, "--json")
        j = _json(out) or {}
        neu = {n["drive_id"]: n for n in j.get("neu", [])}
        ign = {x["drive_id"]: x["grund"] for x in j.get("ignoriert", [])}
        bek = {x["drive_id"]: x["status"] for x in j.get("bekannt", [])}
        pr("D1 neu = Ordnerdatei, Titel-Präfix, NFD-Titel (und nichts sonst)", rc == 0 and set(neu) == {f1["id"], f2["id"], f9["id"]})
        n1 = neu.get(f1["id"], {})
        pr("D2 kebab «Glanz für Zürich» → «glanz-fuer-zuerich», Name eindeutig (…-2), Endung, Bytes, createdTime",
           n1.get("kebab") == "glanz-fuer-zuerich" and n1.get("name") == "suno-glanz-fuer-zuerich-2" and n1.get("endung") == ".wav"
           and n1.get("bytes") == 5_000_000 and n1.get("createdTime") == "2026-12-22T10:00:00.000Z")
        pr("D3 zerlegte Umlaute (u + U+0308) → «fuer-zuerich»", neu.get(f9["id"], {}).get("kebab") == "fuer-zuerich")
        pr("D4 Präfix «LuxeStyle ·» und Endung weg → «mondlicht-boulevard», Endung .mp3",
           neu.get(f2["id"], {}).get("kebab") == "mondlicht-boulevard" and neu.get(f2["id"], {}).get("endung") == ".mp3")
        pr("D4 Fundort: Musikordner bzw. Titel", n1.get("fundort") == "musikordner" and neu.get(f2["id"], {}).get("fundort") == "titel")
        pr("D5 atmo.aac im Musikordner → ignoriert (alte Werbe-Tonspur)", "alte Werbe-Tonspur" in ign.get(f3["id"], ""))
        pr("D6 Nicht-Audio → ignoriert", ign.get(f4["id"], "").startswith("kein Audio"))
        pr("D7 über 50 MB → ignoriert", ign.get(f5["id"], "").startswith("zu gross"))
        pr("D8 weder Musikordner noch Präfix → ignoriert", ign.get(f8["id"]) == GRUND_FREMD)
        pr("D9 Papierkorb → ignoriert", ign.get(f10["id"]) == "im Papierkorb")
        pr("D9 Grösse unbekannt → ignoriert", ign.get(f11["id"]) == "Grösse unbekannt")
        pr("D10 Seed «Licht auf Gold» bekannt (uebernommen-suno-lauf-2112)", bek.get(SEED["drive_id"]) == SEED["status"])
        pr("D11 Ledger-Treffer → bekannt, nicht neu", bek.get(f6) == "aufgenommen")
        pr("D12 doppelt gelieferte Datei nur einmal", len(j.get("neu", [])) == 3)
        pr("D13 --drive-neu schreibt keine Ledger-Zeile", sha256(ledger) == vorher)
        rc, out, _ = lauf("--drive-neu", dj)
        nz = [x.split("\t") for x in zl(out) if x.startswith("NEU\t")]
        pr("D14 Textausgabe: 3 Zeilen NEU mit id, Titel, Bytes, createdTime, Name, Endung",
           len(nz) == 3 and all(len(x) == 7 for x in nz) and any(x[1:] == [f1["id"], "Glanz für Zürich.wav", "5000000",
                                                                         "2026-12-22T10:00:00.000Z", "suno-glanz-fuer-zuerich-2", ".wav"] for x in nz)
           and "UNVOLLSTÄNDIG" not in out)
        einzel = os.path.join(td, "drive_eine_seite.json")
        with open(einzel, "w", encoding="utf-8") as f:
            json.dump({"files": [f1], "nextPageToken": "weiter"}, f)
        rc, out, _ = lauf("--drive-neu", einzel)
        pr("D15 Seite mit nextPageToken → «UNVOLLSTÄNDIG»", "UNVOLLSTÄNDIG" in out)
        # D19 leere Antwort {} nach einer Seite mit Token (Befund 6) = Ende, nicht «UNVOLLSTÄNDIG»
        for nr, (ende, name) in enumerate(((({}), "{}"), ({"content": [{"type": "text", "text": "{}"}]}, "Hülle mit Text «{}»"),
                                           ({"files": []}, "{\"files\": []}"))):
            p19 = os.path.join(td, f"drive_token_dann_leer_{nr}.json")
            with open(p19, "w", encoding="utf-8") as f:
                json.dump([{"files": [f1], "nextPageToken": "weiter"}, ende], f)
            rc, out, _ = lauf("--drive-neu", p19)
            pr(f"D19 Seite mit Token, dann {name} → kein «UNVOLLSTÄNDIG»", rc == 0 and "UNVOLLSTÄNDIG" not in out and "DRIVE: 1 neu" in out)
        # D18 Unterordner (Befund 4): Datei im Unterordner und im Unter-Unterordner → neu; fremder Ordner → nicht; Ordner zählen nicht als Datei
        sub = dict(id="1SSSSSSSSSSSunter018", title="Weihnachten", mimeType=ORDNER_MIME, parentId=O)
        subsub = dict(id="1TTTTTTTTTTTunter019", title="Alt", mimeType=ORDNER_MIME, parentId=sub["id"])
        fremd_o = dict(id="1UUUUUUUUUUUfremd020", title="LuxeStyle Buchhaltung", mimeType=ORDNER_MIME, parentId="1ANDERERordner000000")
        musik_o = dict(id=O, title="LuxeStyle Musik (für Reels)", mimeType=ORDNER_MIME, parentId="0AGynT0Eg_4JJUk9PVA")
        g1 = d("1VVVVVVVVVVVunter021", "Weihnachtslied.wav", eltern=sub["id"])
        g2 = d("1WWWWWWWWWWWunter022", "Glocken.mp3", mime="audio/mpeg", eltern=subsub["id"])
        g3 = d("1XXXXXXXXXXXfremd023", "Rechnung Song.wav", eltern=fremd_o["id"])
        dj18 = os.path.join(td, "drive_unterordner.json")
        with open(dj18, "w", encoding="utf-8") as f:
            json.dump({"files": [subsub, g1, g2, g3, fremd_o, musik_o, sub]}, f)   # Unter-Unterordner VOR seinem Elternordner
        rc, out, _ = lauf("--drive-neu", dj18, "--json")
        j18 = _json(out) or {}
        neu18 = {n["drive_id"]: n for n in j18.get("neu", [])}
        ign18 = {x["drive_id"]: x["grund"] for x in j18.get("ignoriert", [])}
        pr("D18 Datei im Unterordner und im Unter-Unterordner → neu (Fundort «unterordner»), fremder Ordner → ignoriert",
           set(neu18) == {g1["id"], g2["id"]} and all(neu18[i]["fundort"] == "unterordner" for i in neu18) and ign18.get(g3["id"]) == GRUND_FREMD)
        pr("D18 Ordner-Einträge sind weder neu noch ignoriert; 2 Unterordner gezählt",
           not ({sub["id"], subsub["id"], fremd_o["id"], O} & (set(neu18) | set(ign18))) and j18.get("unterordner") == 2)
        rc, out18, _ = lauf("--drive-neu", dj18)
        pr("D22 Suche MIT dem Eintrag des Musikordners → kein «ABFRAGE PRÜFEN»", rc == 0 and "ABFRAGE PRÜFEN" not in out18
           and j18.get("musikordner_gesehen") is True)
        rc, out, _ = lauf("--drive-neu", dj)
        pr("D22 Suche OHNE den Eintrag des Musikordners (alte Abfrage) → «ABFRAGE PRÜFEN»", rc == 0 and "ABFRAGE PRÜFEN" in out)
        # D20 ungültige Drive-ID, Tab im Titel · D21 Datei eines anderen Kontos (Eigentümer des Musikordners = Massstab)
        musik_e = dict(musik_o, owner="betreiber@example.org")
        h1 = d("1YYYYYYYYYYYeigen024", "Eigenes Lied.wav", owner="betreiber@example.org")
        h2 = d("1ZZZZZZZZZZZfremd025", "Fremdes Lied.wav", owner="jemand@example.org")
        h3 = d('kurz"; rm', "Kaputte ID.wav")
        h4 = d("1aaaaaaaaaaatab00026", "Tab\tim Titel.wav", owner="betreiber@example.org", createdTime=None)
        h5 = d("1bbbbbbbbbbbend00027", "Endung.wav", owner="betreiber@example.org", fileExtension='wav";x')
        dj20 = os.path.join(td, "drive_eigner.json")
        with open(dj20, "w", encoding="utf-8") as f:
            json.dump({"files": [musik_e, h1, h2, h3, h4, h5]}, f)
        rc, out, _ = lauf("--drive-neu", dj20, "--json")
        j20 = _json(out) or {}
        neu20 = {n["drive_id"]: n for n in j20.get("neu", [])}
        ign20 = {x["drive_id"]: x["grund"] for x in j20.get("ignoriert", [])}
        pr("D21 Datei eines anderen Kontos als der Musikordner → ignoriert; eigenes Konto → neu",
           h1["id"] in neu20 and ign20.get(h2["id"]) == GRUND_EIGNER and h2["id"] not in neu20)
        pr("D20 ungültige Drive-ID → ignoriert, nie unter NEU", "ungültige Drive-ID" in ign20.values() and len(neu20) == 3
           and all(DRIVE_ID.fullmatch(i) for i in neu20))
        pr("D20 Tab im Titel entschärft, unsaubere Endung aus Drive verworfen (Endung aus dem Titel)",
           neu20.get(h4["id"], {}).get("titel") == "Tab im Titel.wav" and neu20.get(h5["id"], {}).get("endung") == ".wav")
        rc, out, _ = lauf("--drive-neu", dj20)
        pr("D21 Textausgabe nennt die fremde Datei als IGNORIERT mit Grund; jede NEU-Zeile hat genau 7 Felder",
           any(x.startswith(f"IGNORIERT\t{h2['id']}\t") and x.endswith(GRUND_EIGNER) for x in zl(out))
           and all(len(x.split("\t")) == 7 for x in zl(out) if x.startswith("NEU\t")))
        pr("D20 NEU-Zeile ohne createdTime zeigt «?» (nicht «None»)",
           [x.split("\t")[4] for x in zl(out) if x.startswith(f"NEU\t{h4['id']}\t")] == ["?"])
        frisch = os.path.join(td, "z", "frisch.tsv")
        rc, out, _ = lauf("--drive-neu", dj, MEDIEN_EINGANG_LEDGER=frisch)
        with open(frisch, encoding="utf-8") as f:
            fz = f.read().splitlines()
        pr("D16 erstes Anlegen: Ledger = Kopfzeile + Seed, sonst nichts",
           len(fz) == 2 and fz[0] == "\t".join(LEDGER_KOPF) and fz[1].split("\t")[1:5] == [SEED["drive_id"], SEED["titel"], SEED["bytes"], SEED["status"]])
        ohne = os.path.join(td, "z", "ohne_seed.tsv")
        with open(ohne, "w", encoding="utf-8") as f:
            f.write("\t".join(LEDGER_KOPF) + "\n2026-12-21T10:00:00Z\t" + f6 + "\tAlt.wav\t1000\taufgenommen\t\n")
        rc, out, _ = lauf("--drive-neu", dj, "--json", MEDIEN_EINGANG_LEDGER=ohne)
        pr("D17 bestehendes Ledger ohne Seed → Seed ergänzt", {x["drive_id"]: x["status"] for x in (_json(out) or {}).get("bekannt", [])}.get(SEED["drive_id"]) == SEED["status"])
        rc, out, _ = lauf("--drive-neu", dj)    # Schnappschuss für E5
        rc, out, _ = lauf("--erledigt", f1["id"], "--status", "verweigert", "--notiz", "Grund\tmit Tab")
        with open(ledger, encoding="utf-8") as f:
            zeilen = [x.split("\t") for x in f.read().splitlines()]
        z1 = [x for x in zeilen if len(x) > 1 and x[1] == f1["id"]]
        pr("E5 --erledigt ohne --titel: Titel und Bytes aus dem letzten --drive-neu; Tab in der Notiz entschärft",
           len(z1) == 1 and z1[0][2:5] == ["Glanz für Zürich.wav", "5000000", "verweigert"] and all(len(x) == 6 for x in zeilen))
        rc, out, _ = lauf("--drive-neu", dj, "--json")
        pr("E6 nach --erledigt ist die Datei nicht mehr neu", f1["id"] not in {n["drive_id"] for n in (_json(out) or {}).get("neu", [])})

        # E12–E14 Werkzeugfehler (Runde 2, Befund 3): der erste sperrt das Lied nicht, erst der zweite
        fw = d("1WWWWWWWWWWWfehler12", "Werkzeugfehler.wav", groesse=4321)
        djw = os.path.join(td, "drive_fehler.json")
        with open(djw, "w", encoding="utf-8") as f:
            json.dump({"files": [fw]}, f)

        def neu_ids():
            rc_, out_, _ = lauf("--drive-neu", djw, "--json")
            return {n["drive_id"]: n for n in (_json(out_) or {}).get("neu", [])}
        pr("E12 Ausgangslage: die Datei ist neu (Versuch 1)", neu_ids().get(fw["id"], {}).get("versuch") == 1)
        rc, out, _ = lauf("--erledigt", fw["id"], "--status", "fehler", "--notiz", "FEHLER: OSError: [Errno 28] No space left on device")
        n12 = neu_ids()
        pr("E12 erster Werkzeugfehler: eingetragen «Versuch 1 von 2», die Datei bleibt NEU (Versuch 2)",
           rc == 0 and "Versuch 1 von 2" in out and "bleibt NEU" in out and n12.get(fw["id"], {}).get("versuch") == 2)
        rc, out, _ = lauf("--drive-neu", djw)
        pr("E12 NEU-Zeile nennt den zweiten Versuch", any(x.startswith("NEU\t" + fw["id"]) and "(Versuch 2 nach Werkzeugfehler)" in x for x in zl(out)))
        rc, out, _ = lauf("--erledigt", fw["id"], "--status", "fehler", "--notiz", "FEHLER: OSError: [Errno 28] No space left on device")
        pr("E13 zweiter Werkzeugfehler: «Versuch 2 von 2 — GESPERRT … in Schritt 3 melden», die Datei ist bekannt",
           rc == 0 and "Versuch 2 von 2" in out and "GESPERRT" in out and "in Schritt 3 melden" in out and fw["id"] not in neu_ids())
        vorher_f = sha256(ledger)
        rc, out, _ = lauf("--erledigt", fw["id"], "--status", "fehler", "--notiz", "noch einmal")
        pr("E13 dritter Aufruf ändert nichts mehr", rc == 0 and out.startswith("UNVERÄNDERT") and sha256(ledger) == vorher_f)
        fw2 = d("1XXXXXXXXXXXfehler14", "Fehler dann gut.wav", groesse=4322)
        with open(djw, "w", encoding="utf-8") as f:
            json.dump({"files": [fw2]}, f)
        rc, out, _ = lauf("--erledigt", fw2["id"], "--status", "fehler", "--notiz", "FEHLER: ffmpeg Exit 1")
        rc, out, _ = lauf("--erledigt", fw2["id"], "--status", "aufgenommen", "--notiz", "automation/music/suno-fehler-dann-gut.wav")
        pr("E14 Werkzeugfehler, im zweiten Versuch aufgenommen → bekannt", rc == 0 and fw2["id"] not in neu_ids())

        # ---- F --pruefen
        ua, ub, uc, ud, ue = ("11111111-2222-4333-8444-555555555555", "22222222-3333-4444-8555-666666666666",
                              "33333333-4444-4555-8666-777777777777", "44444444-5555-4666-8777-888888888888",
                              "55555555-6666-4777-8888-999999999999")
        vorhanden = _wav(info={"ICMT": f"made with suno; created=2026-12-20T15:00:00Z; id={ua}"})
        with open(os.path.join(md, "vorhanden.wav"), "wb") as f:
            f.write(vorhanden)
        with open(os.path.join(md, "anders.mp3"), "wb") as f:
            f.write(bytes(range(256)) * 12)

        def kand(name, inhalt):
            p = os.path.join(kd, name)
            with open(p, "wb") as f:
                f.write(inhalt)
            return p

        def md_abdruck():
            return {n: sha256(os.path.join(md, n)) for n in sorted(os.listdir(md))}
        abdruck = md_abdruck()

        def pf(p, *extra):
            rc, out, _ = lauf("--pruefen", p, *extra)
            return rc, (zl(out) or [""])[0]
        rc, t = pf(kand("k1.wav", vorhanden))
        pr("F1 gleiche Bytes → Exit 3 «schon da: vorhanden.wav (gleiche Bytes, sha256)»", rc == 3 and t == "schon da: vorhanden.wav (gleiche Bytes, sha256)")
        rc, t = pf(kand("k2.mp3", bytes(reversed(range(256))) * 12))
        pr("F2 gleiche Grösse, anderer Inhalt, keine Erstellzeit (Befund 5) → Exit 5 «von Hand prüfen», nicht «neu»",
           rc == 5 and t.startswith("von Hand prüfen: keine Erstellzeit"))
        rc, t = pf(kand("k3.wav", _wav(info={"ICMT": f"made with suno; created=2026-12-19T10:00:00Z; id={ub}"})))
        pr("F3 Suno-Kommentar vor dem Pro-Abo → Exit 4", rc == 4 and t.startswith("vor Pro-Abo erstellt (kein Werberecht)"))
        rc, t = pf(kand("k4.wav", _wav(info={"ICMT": f"made with suno; created=2026-12-20T14:10:00Z; id={uc}"},
                                       c2pa=_c2pa("2026-12-20T13:30:00Z", uc))))
        pr("F4 C2PA 13:30 (vor Pro) schlägt den späteren Kommentar → Exit 4", rc == 4 and "13:30:00Z" in t)
        rc, t = pf(kand("k5.wav", _wav(info={"ICMT": f"made with suno; created=2026-12-20T14:14:03Z; id={ud}"},
                                       c2pa=_c2pa("2026-12-20T14:04:25Z", ud))))
        pr("F5 wie die echte Datei (C2PA 14:04:25, Kommentar 14:14:03) → Exit 0, erstellt 14:04:25",
           rc == 0 and "erstellt 2026-12-20T14:04:25Z" in t and ud in t)
        rc, t = pf(kand("k6.mp3", b"ID3\x04\x00\x00\x00\x00\x01\x00COMM" + b"\x00" * 10
                        + f"made with suno; created=2026-12-21T08:00:00Z; id={ua}".encode() + b"\x00" + bytes(range(256)) * 4))
        pr("F6 andere Datei, gleiches Suno-Lied (ID) → Exit 3 «schon da: vorhanden.wav»", rc == 3 and t.startswith("schon da: vorhanden.wav"))
        rc, t = pf(kand("k7.wav", _wav(info={"ICRD": "2026-12-18"})))
        pr("F7 nur ICRD 2026-12-18 → Exit 4", rc == 4)
        rc, t = pf(kand("k8.wav", _wav(info={"ICRD": "2026-12-20"}, c2pa=_c2pa("2026-12-20T14:04:25Z", ue))))
        pr("F8 ICRD nur Tag am Pro-Tag + genaue C2PA-Zeit danach → Exit 0", rc == 0)
        rc, t = pf(os.path.join(kd, "gibt_es_nicht.wav"))
        pr("F9 fehlende Datei → Exit 1", rc == 1)
        rc, t = pf(kand("k16.wav", _wav(info={"ICRD": "2026-12-20"})))
        pr("F16 nur der Tag 20.12.2026 bekannt (an ihm beginnt das Pro-Abo) → Exit 5",
           rc == 5 and t.startswith("von Hand prüfen: Erstellzeit ungenau (2026-12-20 (nur der Tag)"))
        rc, t = pf(kand("k20.wav", _wav(info={"ICRD": "2026-12-21"}, daten=b"\x05\x00" * 805)))
        pr("F20 nur der Tag 21.12.2026: in UTC+14 beginnt er am 20.12. 10:00 UTC, vor dem Pro-Abo → Exit 5", rc == 5)
        rc, t = pf(kand("k21.wav", _wav(info={"ICRD": "2026-12-22"}, daten=b"\x06\x00" * 806)))
        pr("F21 nur der Tag 22.12.2026: in jeder Zeitzone in der Pro-Zeit → Exit 0 «2026-12-22 (nur der Tag)»",
           rc == 0 and "erstellt 2026-12-22 (nur der Tag) laut WAV LIST/INFO ICRD" in t)
        rc, t = pf(kand("k22.wav", _wav(info={"ICMT": "made with suno; created=2026-12-20T20:00:00; id=" + ub}, daten=b"\x07\x00" * 807)))
        pr("F22 genaue Zeit OHNE Zeitzone 20.12. 20:00 (kann 06:00 UTC sein) → Exit 5 «ohne Zeitzone»",
           rc == 5 and "(ohne Zeitzone)" in t)
        rc, t = pf(kand("k23.wav", _wav(info={"ICMT": "made with suno; created=2026-12-21T06:00:00; id=" + uc}, daten=b"\x08\x00" * 808)))
        pr("F23 genaue Zeit ohne Zeitzone 21.12. 06:00 (frühestens 20.12. 16:00 UTC) → Exit 0", rc == 0 and "(ohne Zeitzone)" in t)
        nach_ende = (PRO_BIS + dt.timedelta(days=5, hours=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
        rc, t = pf(kand("k14.wav", _wav(c2pa=_c2pa(nach_ende, "66666666-7777-4888-8999-aaaaaaaaaaaa"))))
        pr("F14 erstellt nach dem bekannten Abo-Ende (Befund 5) → Exit 5", rc == 5 and "Abo-Ende" in t and nach_ende in t)
        kurz_vor_ende = (PRO_BIS - dt.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        rc, t = pf(kand("k24.wav", _wav(c2pa=_c2pa(kurz_vor_ende, "cccccccc-dddd-4eee-8fff-000000000000"), daten=b"\x09\x00" * 809)))
        pr("F24 erstellt eine Stunde vor dem bekannten Abo-Ende → Exit 0", rc == 0)
        rc, t = pf(kand("k25.wav", _wav(info={"ICRD": "2026-12-10", "ICMT": "made with suno; created=2026-12-25T09:00:00Z; id=" + ud},
                                        daten=b"\x0a\x00" * 810)))
        pr("F25 ICRD 10.12. (sicher vor dem Pro-Abo) + Suno-Kommentar 25.12. (Runde 2, Befund 7) → Exit 5 «widersprechen sich», nicht «neu»",
           rc == 5 and t.startswith("von Hand prüfen: die Zeiten in der Datei widersprechen sich") and "2026-12-10" in t)
        rc, t = pf(kand("k26.wav", _wav(info={"ICMT": f"made with suno; created={nach_ende}; id={ue}"},
                                        c2pa=_c2pa("2026-12-22T09:00:00Z", ue), daten=b"\x0b\x00" * 811)))
        pr("F26 erstellt in der Pro-Zeit, zweite Zeit nach dem bekannten Abo-Ende → Exit 5 «widersprechen sich»",
           rc == 5 and "widersprechen sich" in t and nach_ende in t)
        # F11–F19 mit --drive-id: Drive-Anlage, Grösse, Lizenz- und Beschreibungszeile aus dem letzten --drive-neu
        uf, ug, uh, uj, uk = ("77777777-8888-4999-8aaa-bbbbbbbbbbbb", "88888888-9999-4aaa-8bbb-cccccccccccc",
                              "99999999-aaaa-4bbb-8ccc-dddddddddddd", "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
                              "bbbbbbbb-cccc-4ddd-8eee-ffffffffffff")
        p_ok = kand("k11.wav", _wav(info={"ICMT": f"made with suno; created=2026-12-21T09:10:00Z; id={uf}"}, c2pa=_c2pa("2026-12-21T09:00:00Z", uf)))
        p_ordner = kand("k12.wav", _wav(c2pa=_c2pa("2026-12-21T10:00:00Z", ug), daten=b"\x01\x00" * 801))
        p_vorpro = kand("k13.wav", _wav(c2pa=_c2pa("2026-12-21T11:00:00Z", uh), daten=b"\x02\x00" * 802))
        p_spaet = kand("k15.wav", _wav(c2pa=_c2pa("2026-12-22T12:00:00Z", uj), daten=b"\x03\x00" * 803))
        p_bpm = kand("k17.wav", _wav(c2pa=_c2pa("2026-12-22T08:00:00Z", uk), daten=b"\x04\x00" * 804))

        def de(i, titel, p, eltern, erstellt):
            return d(i, titel, groesse=os.path.getsize(p), eltern=eltern, createdTime=erstellt)
        e_ok = de("1KKKKKKKKKKKlizenz11", "LuxeStyle · Licht Test.wav", p_ok, "1ANDERERordner000000", "2026-12-21T09:30:00.000Z")
        e_ordner = de("1LLLLLLLLLLLordner12", "Abendglanz.wav", p_ordner, O, "2026-12-21T10:30:00.000Z")
        e_vorpro = de("1MMMMMMMMMMMvorpro13", "Frueh.wav", p_vorpro, O, "2026-12-19T09:00:00.000Z")
        drive_spaet = (PRO_BIS + dt.timedelta(days=1, hours=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
        e_spaet = de("1NNNNNNNNNNNspaet015", "Spaet.wav", p_spaet, O, drive_spaet)
        e_bpm = de("1OOOOOOOOOOObpm00017", 'LuxeStyle · Neon "120" BPM $HOME.wav', p_bpm, O, "2026-12-22T09:00:00.000Z")
        e_falsch = d("1PPPPPPPPPPPfalsch18", "Falsch.wav", groesse=999)
        djf = os.path.join(td, "drive_pruefen.json")
        with open(djf, "w", encoding="utf-8") as f:
            json.dump({"files": [e_ok, e_ordner, e_vorpro, e_spaet, e_bpm, e_falsch]}, f, ensure_ascii=False)
        rc, out, _ = lauf("--drive-neu", djf)
        rc, out, _ = lauf("--pruefen", p_ok, "--drive-id", e_ok["id"])
        zf = zl(out)
        liz = [x[len("LIZENZ: "):] for x in zf if x.startswith("LIZENZ: ")]
        bes = [x[len("BESCHREIBUNG: "):] for x in zf if x.startswith("BESCHREIBUNG: ")]
        pr("F11 mit --drive-id → Exit 0, genau eine Zeile LIZENZ und BESCHREIBUNG «Suno «Licht Test»»",
           rc == 0 and len(liz) == 1 and bes == ["Suno «Licht Test»"])
        li = liz[0] if liz else ""
        pr("F11 LIZENZ belegt: Erstellzeit + Quelle, Suno-ID, Drive-Datei mit Fundort «Titel», Anlage, Abo-Zeit, Link; kein «BPM»",
           "Lied erstellt 2026-12-21T09:00:00Z laut C2PA com.suno.provenance createdAt" in li and uf in li
           and f"Google-Drive-Datei {e_ok['id']} {FUNDORT_TEXT['titel']}, dort angelegt 2026-12-21T09:30:00Z" in li
           and f"Abo ab 2026-12-20T13:55:00Z bis {PRO_BIS.strftime('%d.%m.%Y')} ({ABO_BELEG})" in li
           and "https://suno.com/terms" in li and "BPM" not in li and len(li) >= 15 and not any(c in li for c in UNSICHER + "\n\t"))
        pr("F11 LIZENZ ohne unbelegte Behauptung (kein «vom Betreiber … geladen», kein Musikordner bei Titel-Fund)",
           "vom Betreiber" not in li and "geladen" not in li and FUNDORT_TEXT["musikordner"] not in li)
        rc, out, _ = lauf("--pruefen", p_ok, "--drive-id", e_ok["id"], "--json")
        jf = _json(out) or {}
        pr("F11 --json: exit 0, lizenz, beschreibung, fundort", jf.get("exit") == 0 and jf.get("lizenz") == li and jf.get("fundort") == "titel")
        rc, out, _ = lauf("--pruefen", p_ordner, "--drive-id", e_ordner["id"])
        pr("F12 Datei im Musikordner → LIZENZ nennt den Musikordner", rc == 0 and f"{e_ordner['id']} {FUNDORT_TEXT['musikordner']}" in out)
        rc, t = pf(p_vorpro, "--drive-id", e_vorpro["id"])
        pr("F13 Drive-Anlage vor dem Pro-Abo (Befund 5) → Exit 4, obwohl die Datei eine spätere Zeit trägt",
           rc == 4 and t.startswith("vor Pro-Abo erstellt (kein Werberecht): Drive-Datei angelegt 2026-12-19T09:00:00Z"))
        rc, t = pf(p_spaet, "--drive-id", e_spaet["id"])
        pr("F15 Drive-Anlage ab dem bekannten Abo-Ende → Exit 5", rc == 5 and f"erst {drive_spaet} in Drive angelegt" in t)
        rc, out, _ = lauf("--pruefen", p_bpm, "--drive-id", e_bpm["id"])
        pr("F17 BESCHREIBUNG ohne «BPM», ohne Anführungszeichen und $", rc == 0 and "BESCHREIBUNG: Suno «Neon 120 bpm HOME»" in out)
        rc, t = pf(p_ok, "--drive-id", e_falsch["id"])
        pr("F18 Datei passt nicht zur Drive-Datei (Grösse) → Exit 2", rc == 2)
        rc, t = pf(p_ok, "--drive-id", "1QQQQQQQQQQQnichtda19")
        pr("F19 drive_id nicht im letzten --drive-neu → Exit 2", rc == 2)
        rc, out, err = lauf("--pruefen", p_ok, "--drive-id", 'kurz"; rm')
        pr("F19 ungültige Drive-ID → Exit 2 «ist keine Drive-ID»", rc == 2 and "ist keine Drive-ID" in err)
        # F27 (Runde 2, Befund 7): mit --drive-id muss die Drive-Anlagezeit da und genau sein
        p_oz = kand("k27.wav", _wav(c2pa=_c2pa("2026-12-22T13:00:00Z", "dddddddd-eeee-4fff-8000-111111111111"), daten=b"\x0c\x00" * 812))
        p_tag = kand("k28.wav", _wav(c2pa=_c2pa("2026-12-22T14:00:00Z", "eeeeeeee-ffff-4000-8111-222222222222"), daten=b"\x0d\x00" * 813))
        e_oz = de("1QQQQQQQQQQQohnezeit", "Ohne Zeit.wav", p_oz, O, "2026-12-22T15:00:00.000Z")
        del e_oz["createdTime"]
        e_tag = de("1RRRRRRRRRRRnurtag28", "Nur Tag.wav", p_tag, O, "2026-12-22")
        with open(djf, "w", encoding="utf-8") as f:
            json.dump({"files": [e_oz, e_tag]}, f, ensure_ascii=False)
        rc, out, _ = lauf("--drive-neu", djf)
        rc_a, out_a, _ = lauf("--pruefen", p_oz, "--drive-id", e_oz["id"])
        rc_b, out_b, _ = lauf("--pruefen", p_tag, "--drive-id", e_tag["id"])
        pr("F27 Drive-Eintrag ohne createdTime bzw. nur mit Datum → Exit 5 «Drive-Anlagezeit fehlt oder ist ungenau», keine LIZENZ-Zeile",
           (rc_a, rc_b) == (5, 5) and all("Drive-Anlagezeit fehlt oder ist ungenau" in o and "LIZENZ:" not in o for o in (out_a, out_b)))
        rc, t = pf(p_oz)
        pr("F27 dieselbe Datei ohne --drive-id → Exit 0 (die Drive-Zeit wird nur mit --drive-id verlangt)", rc == 0)
        pr("F10 --pruefen schreibt nichts in den Musikordner", md_abdruck() == abdruck)

        # ---- R Routine-Text der Doku (Befunde 1, 4, 6, 7, 8, 9 und Gleichlauf mit dem Werkzeug)
        doku = os.path.join(REPO, "dropship", "MEDIEN-EINGANG-2112.md")
        try:
            with open(doku, encoding="utf-8") as f:
                dtext = f.read()
        except OSError:
            dtext = ""
        k_i = dtext.find("\n## Routine-Text")
        rtext = dtext[k_i:] if k_i >= 0 else ""
        e_i = rtext.find("\n## ", 5)
        rtext = rtext[:e_i] if e_i > 0 else rtext
        pr("R0 Doku mit Abschnitt «Routine-Text» gefunden", len(rtext) > 500)
        with open(os.path.abspath(__file__), encoding="utf-8") as f:
            opt = _optionen(f.read())
        try:
            with open(os.path.join(REPO, "tools", "musik_aufnehmen.py"), encoding="utf-8") as f:
                opt |= _optionen(f.read())
            with open(os.path.join(REPO, "automation", "heygen_clone.mjs"), encoding="utf-8") as f:
                opt |= set(re.findall(r"(?<![\w-])--[a-z][a-z-]*", f.read()))      # (Fassung vor Runde 2: der Clip-Auftrag nutzte dessen Optionen)
        except OSError:
            pass
        opt |= set(FREMD_OPTIONEN)
        for name, ok in routine_befunde(rtext, opt):
            pr(name, ok)

        # ---- G/H echte Dateien unberührt, nie ein Geheimnis in einer Ausgabe
        pr("G echter Zustand, echtes Ledger und echter Probe-Clip-Vermerk unberührt",
           [sha256(p) if os.path.exists(p) else None for p in echt] == echt_vorher)
        pr(f"H keine der {len(alles)} Ausgaben enthält den Platzhalter oder den Azure-Wert",
           not any(PLATZHALTER in a or az_wert in a for a in alles))
        with open(ledger, encoding="utf-8") as f:
            pr("H Ledger ohne Platzhalter und Azure-Wert", not any(x in f.read() for x in (PLATZHALTER, az_wert)))
    except Exception as e:  # ein Absturz im Test ist ein roter Test, kein grüner
        pr(f"Selbsttest ohne Absturz ({type(e).__name__}: {e})", False)
    finally:
        shutil.rmtree(td, ignore_errors=True)
    gesamt = ok_n + len(rot)
    if rot:
        print(f"MEDIEN-EINGANG-SELBSTTEST: ROT — {len(rot)} von {gesamt}: {rot}")
        return 1
    print(f"MEDIEN-EINGANG-SELBSTTEST: {ok_n}/{gesamt} grün")
    return 0


# ------------------------------------------------------------------------------------------------ Mutation
MUTANTEN = [
    # (Schutzbedingung, Stelle im Code, Ersatz) — jede Stelle kommt im Code vor der Liste genau einmal vor
    ("Netzfehler gilt nicht als «unklar»", 'if a["code"] is None else None', 'if False else None'),
    ("401/403 ohne Dienst-Antwort (Proxy) gilt als Antwort", 'if a["code"] in (401, 403) and not isinstance(j, dict):', 'if False:'),
    ("fehlendes Recht wird nicht erkannt", 'return a["code"] in (401, 403) and any(m in a["body"] for m in EL_RECHT_FEHLT)', 'return False'),
    ("403 insufficient_permissions wird nicht erkannt", 'return a["code"] in (401, 403) and any(', 'return a["code"] == 401 and any('),
    ("Widerspruch der zweiten Probe wird übergangen", 'if bestaetigt is False:\n            return dict(status="unklar", http=a["code"]',
     'if False:\n            return dict(status="unklar", http=a["code"]'),
    ("zweite Probe ohne Antwort gilt als Widerspruch", 'bestaetigt = None if b["code"] is None else', 'bestaetigt = False if b["code"] is None else'),
    ("403 gilt als «fehlt»", 'if a["code"] == 401:\n        d = _detail(j)', 'if a["code"] in (401, 403):\n        d = _detail(j)'),
    ("200 ohne «tier» gilt als da", 'if not isinstance(j, dict) or not j.get("tier"):', 'if not isinstance(j, dict):'),
    ("Tarif «trial» mit Werberecht", 'EL_TARIF_OHNE_WERBERECHT = ("free", "trial")', 'EL_TARIF_OHNE_WERBERECHT = ("free",)'),
    ("Tarif «free» mit Werberecht", 'EL_TARIF_OHNE_WERBERECHT = ("free", "trial")', 'EL_TARIF_OHNE_WERBERECHT = ("trial",)'),
    ("Abo-Status wird nicht beachtet", ' and abo not in EL_ABO_OHNE_WERBERECHT', ''),
    ("HeyGen 401 ohne Dienst-Antwort gilt als «fehlt»", 'if not isinstance(fehler_obj, dict):', 'if False:'),
    ("HeyGen 200 ohne «data» gilt als da", 'if not isinstance(daten, dict):', 'if False:'),
    ("HeyGen 403 (Scope fehlt) gilt als «fehlt»", 'if a["code"] == 401:\n            if code in HG_SCHLUESSEL_FEHLT:',
     'if True:\n            if True:'),
    ("HeyGen: jede 401 gilt als «fehlt»", 'if code in HG_SCHLUESSEL_FEHLT:\n                return', 'if True:\n                return'),
    ("HeyGen: keine 401 gilt als «fehlt»", 'HG_SCHLUESSEL_FEHLT = ("unauthorized",)', 'HG_SCHLUESSEL_FEHLT = ()'),
    ("HeyGen: jede 401 der Gegenprobe gilt als Widerspruch", '\n              and jb["error"].get("code") in HG_SCHLUESSEL_FEHLT):', '):'),
    ("HeyGen: langer error.code wird als Schlüssel gekürzt", 'return w if re.fullmatch(r"[a-z]{1,16}(_[a-z]{1,16}){0,9}", w) else', 'return w if False else'),
    ("Engine-Tor: Look wird nicht geprüft", 'if grund:\n        aus(f"KEIN PROBE-CLIP: {grund}")', 'if False:\n        aus(f"KEIN PROBE-CLIP: {grund}")'),
    ("Engine-Tor: nicht unterstützte Engine erlaubt", 'if engine not in engines:', 'if False:'),
    ("Engine-Tor: teurere Engine erlaubt", 'if engine != billig:', 'if False:'),
    ("Engine-Tor: teuerste statt günstigste Engine", 'return min(bekannt)[1] if bekannt else None', 'return max(bekannt)[1] if bekannt else None'),
    ("Engine-Tor: Netzfehler gilt als geprüft", 'return f"der Look ist nicht prüfbar (Netzfehler: {a[\'fehler\']})"', 'return None'),
    ("Engine-Tor: HTTP-Code des Looks ungeprüft", 'if a["code"] != 200 or not isinstance(d, dict):', 'if not isinstance(d, dict):'),
    ("Engine-Tor: fremder Look in der Antwort", 'if d.get("id") != look:', 'if False:'),
    ("Engine-Tor: unfertiger Look erlaubt", 'if d.get("status") not in (None, "completed"):', 'if False:'),
    ("Engine-Tor: ohne Look/Engine trotzdem weiter", 'if not look or not engine:', 'if False:'),
    ("Engine-Tor: avatar_id nur am Anfang geprüft", 'HG_LOOK_ID.fullmatch(look)', 'HG_LOOK_ID.match(look)'),
    ("Engine-Tor: falsche Look-Adresse", 'v3/avatars/looks/{look}"', 'v3/avatars/{look}"'),
    ("HeyGen: error.code geht ungekürzt in Ausgabe und Zustand", 'else _meldung(w, 60)\n', 'else w\n'),
    ("Engine-Tor: avatar_id ungeprüft in der Adresse", 'if not HG_LOOK_ID.fullmatch(look):', 'if False:'),
    ("Engine-Tor: Look-Abfrage mit falscher Kopfzeile", 'abruf(HG_LOOK.format(look=look), "X-Api-Key", PLATZHALTER)',
     'abruf(HG_LOOK.format(look=look), "Authorization", PLATZHALTER)'),
    ("Engine-Tor: Avatar 6 mit 720p beauftragt", '"heygen-avatar-6-turbo": "1080p"', '"heygen-avatar-6-turbo": "720p"'),
    ("R14: Auftrag wieder mit fester Engine avatar_iv", '"engine": {"type": "<engine>"}', '"engine": {"type": "avatar_iv"}'),
    ("R14: Look-Liste ohne Filter", '"https://api.heygen.com/v3/avatars/looks?ownership=public&avatar_type=digital_twin&limit=50"',
     '"https://api.heygen.com/v3/avatars/looks?limit=50"'),
    ("R14: günstigste Engine ist eine andere als in der Preisfrage", '("digital_twin", "avatar_iii"): 0.60', '("digital_twin", "avatar_iii"): 1.60'),
    ("HeyGen: Widerspruch der Gegenprobe wird übergangen", 'if bestaetigt is False:\n            return dict(status="unklar", http=403',
     'if False:\n            return dict(status="unklar", http=403'),
    ("HeyGen: fremder 403-Code ohne Gegenprobe gilt als da", 'if bestaetigt is None and code not in HG_RECHT_FEHLT:', 'if False:'),
    ("HeyGen: bekannte Rechte-Codes nicht erkannt", 'HG_RECHT_FEHLT = ("insufficient_api_key_scope", "forbidden")', 'HG_RECHT_FEHLT = ()'),
    ("HeyGen: Gegenprobe mit falscher Kopfzeile", 'abruf(HG_SCHLUESSEL, "X-Api-Key", PLATZHALTER)', 'abruf(HG_SCHLUESSEL, "Authorization", PLATZHALTER)'),
    ("HeyGen Guthaben 0 erlaubt einen Clip", 'else "kein API-Guthaben" if v <= 0', 'else "kein API-Guthaben" if v < 0'),
    ("HeyGen: unbekanntes Guthaben erlaubt einen Clip", '"API-Guthaben unbekannt" if v is None else', 'None if v is None else'),
    ("HeyGen: automatisches Nachladen wird übersehen", '(ein Clip könnte nachladen = Zahlung)" if nachladen\n',
     '(ein Clip könnte nachladen = Zahlung)" if False\n'),
    ("HeyGen: unklare Nachladen-Angabe gilt als aus", 'nachladen = not (ar is None or (isinstance(ar, dict) and ar.get("enabled") is False))',
     'nachladen = isinstance(ar, dict) and ar.get("enabled") is True'),
    ("HeyGen: Abo-Credits zählen als Guthaben", 'probe_clip=False, warum="Abo-Credits gelten nicht für API-Schlüssel")',
     'probe_clip=bool(werte), warum=None)'),
    ("HeyGen: nutzungsbasiert zählt als Guthaben", 'probe_clip=False, warum="nutzungsbasiert: wird nachträglich belastet, kein Guthaben")',
     'probe_clip=True, warum=None)'),
    ("Azure ohne Schlüssel wird trotzdem abgefragt", 'if not k:\n        return dict(status="fehlt"', 'if False:\n        return dict(status="fehlt"'),
    ("Azure: Region ungeprüft in der Adresse", 'region = region if re.fullmatch(r"[a-z0-9]{3,40}", region) else "switzerlandnorth"', 'region = region or "switzerlandnorth"'),
    ("Azure: Platzhalter statt Schlüssel", 'abruf(AZ_URL.format(region=region), "Ocp-Apim-Subscription-Key", k)', 'abruf(AZ_URL.format(region=region), "Ocp-Apim-Subscription-Key", PLATZHALTER)'),
    ("ElevenLabs: falsche Kopfzeile", 'abruf(EL_ABO, "xi-api-key", PLATZHALTER)', 'abruf(EL_ABO, "Authorization", PLATZHALTER)'),
    ("HeyGen: falsche Kopfzeile", 'abruf(HG_ICH, "X-Api-Key", PLATZHALTER)', 'abruf(HG_ICH, "Authorization", PLATZHALTER)'),
    ("NEU BEREIT bei jedem Lauf", 'if name in MELDEN and st > alt_stufe:', 'if name in MELDEN and st > 0:'),
    ("NEU BEREIT auch für Azure", 'if name in MELDEN and st > alt_stufe:', 'if st > alt_stufe:'),
    ("«unklar» setzt die Stufe zurück (danach käme NEU BEREIT doppelt)", 'st = alt_stufe if e["status"] == "unklar" else stufe(name, e)',
     'st = stufe(name, e)'),
    ("Recht ergänzt (da, Recht fehlt → da) wird nicht gemeldet", 'if e["status"] == "da, Recht fehlt":\n        return 1',
     'if e["status"] == "da, Recht fehlt":\n        return 2'),
    ("mehr erlaubt (Werbung, Probe-Clip) wird nicht gemeldet", 'is True else 2\n\n\ndef schluessel', 'is True else 3\n\n\ndef schluessel'),
    ("«unklar» überschreibt den letzten bekannten Stand", 'e["letzter_bekannter"] = letzter if e["status"] == "unklar" else e["status"]', 'e["letzter_bekannter"] = e["status"]'),
    ("gemeldet vor dem Speichern",
     '    alt.update(zeit_utc=t, dienste=dienste)\n    schreibe_atomar(pfad_zustand(), json_text(alt) + "\\n")\n',
     '    for n in neu_bereit:\n        aus(f"NEU BEREIT: {n}")\n    alt.update(zeit_utc=t, dienste=dienste)\n    schreibe_atomar(pfad_zustand(), json_text(alt) + "\\n")\n'),
    ("Probe-Clip-Vermerk wird in --schluessel übersehen", 'if name == "heygen" and e["status"] == "da" and vermerk is not None:', 'if False:'),
    ("unlesbarer Vermerk gilt als fehlend", 'except (OSError, ValueError):\n        return dict(utc="?", notiz="Vermerk unlesbar")',
     'except (OSError, ValueError):\n        return None'),
    ("zweiter Probe-Clip-Vermerk überschreibt den ersten", 'os.O_WRONLY | os.O_CREAT | os.O_EXCL', 'os.O_WRONLY | os.O_CREAT | os.O_TRUNC'),
    ("Probe-Clip ohne «ein Probe-Clip möglich»", 'if hg.get("status") != "da" or k.get("probe_clip") is not True:', 'if False:'),
    ("Probe-Clip nach veralteter Prüfung", 'if alter is None or alter > PROBE_FRISCH_S:', 'if False:'),
    ("Runde 2: Mindestguthaben entfällt (0.06 USD = ein Probe-Clip möglich)", 'if v < PROBE_MIN_GUTHABEN\n', 'if False\n'),
    ("Runde 2: Probe-Clip ohne Preis", 'if preis is None or not (_zahl_ok(preis) and math.isfinite(preis) and preis > 0):',
     'if preis is not None and not (_zahl_ok(preis) and math.isfinite(preis) and preis > 0):'),
    ("Runde 2: Preis nan/0/negativ gilt als Preis", 'if preis is None or not (_zahl_ok(preis) and math.isfinite(preis) and preis > 0):',
     'if preis is None:'),
    ("Runde 2: Preis über dem Guthaben erlaubt", 'if not _zahl_ok(g) or preis > g:', 'if False:'),
    ("Runde 2: Preis-Obergrenze entfällt", 'if preis > PROBE_MAX_PREIS:', 'if False:'),
    ("Runde 2: Kopfwert in der Befehlszeile statt über stdin", '"-H", "@-", ', '"-H", f"{kopf}: {wert}", '),
    ("Runde 2: curl ohne Zeitgrenze", '"--max-time", str(zeit), ', ''),
    ("Runde 2: Meldungen der Dienste ungekürzt (gespiegelter Schlüssel im Zustand)",
     'return "[gekürzt]" if len(w) >= 32 or (re.search(r"\\d", w) and re.search(r"[A-Za-z]", w)) else w', 'return w'),
    ("Runde 2: jede ElevenLabs-401 gilt als «fehlt»", 'if kennung in EL_SCHLUESSEL_FEHLT:', 'if True:'),
    ("Runde 2: needs_authorization gilt nicht als «fehlt»", 'EL_SCHLUESSEL_FEHLT = ("invalid_api_key", "needs_authorization")',
     'EL_SCHLUESSEL_FEHLT = ("invalid_api_key",)'),
    ("Runde 2: erster Werkzeugfehler sperrt das Lied", 'if i not in fest and n < FEHLER_VERSUCHE:', 'if False:'),
    ("Runde 2: Werkzeugfehler sperrt nie", 'FEHLER_VERSUCHE = 2 ', 'FEHLER_VERSUCHE = 99 '),
    ("Runde 2: zweiter Werkzeugfehler wird nicht eingetragen", 'if schon and not (status == "fehler" and n_fehler < FEHLER_VERSUCHE):',
     'if schon:'),
    ("Runde 2: widersprüchliche Zeiten gelten als «neu»", 'if quer:\n', 'if False:\n'),
    ("Runde 2: Widerspruch nur für Zeiten vor dem Pro-Abo", 'if s["spaet"] < PRO_AB or s["frueh"] >= PRO_BIS]', 'if s["spaet"] < PRO_AB]'),
    ("Runde 2: fehlende Drive-Anlagezeit wird übergangen", 'if drive_verlangt and drive_angelegt is None:', 'if False:'),
    ("Runde 2: Drive-Zeit nur als Datum gilt als genau", 'drive_angelegt = z[0] if z and not z[1] and not z[2] else None',
     'drive_angelegt = z[0] if z else None'),
    ("Schwärzen aus", 'text = text.replace(w, "***")', 'text = text'),
    ("Schwärzen ersetzt auch einen leeren Wert", 'if len(w) >= 4:', 'if True:'),
    ("Papierkorb wird genommen", 'if f.get("trashed") is True:\n        return "ignoriert"', 'if False:\n        return "ignoriert"'),
    ("Nicht-Audio wird genommen", 'if not mime.startswith("audio/"):', 'if False:'),
    ("alte Werbe-Tonspur wird genommen", 'if ATMO.match(titel):', 'if False:'),
    ("unbekannte Grösse wird genommen", 'if g is None:\n        return "ignoriert", "Grösse unbekannt"', 'if False:\n        return "ignoriert", "Grösse unbekannt"'),
    ("über 50 MB wird genommen", 'if g > MAX_BYTES:', 'if False:'),
    ("Ordner und Präfix werden nicht geprüft", 'if not (_eltern(f) & baum) and not TITEL_PRAEFIX.match(titel):', 'if False:'),
    ("Musikordner zählt nicht (nur Präfix)", 'if not (_eltern(f) & baum) and not', 'if True and not'),
    ("Präfix zählt nicht (nur Ordner)", 'and not TITEL_PRAEFIX.match(titel):', ':'),
    ("Unterordner zählen nicht", 'baum = ordner_baum(dateien)', 'baum = {MUSIK_ORDNER_ID}'),
    ("Unterordner nur eine Ebene", 'while neu:\n        neu = False', 'for _ in (1,):\n        neu = False'),
    ("Ordner-Eintrag gilt als Datei", 'if mime == ORDNER_MIME:\n        return "ordner", ""', 'if False:\n        return "ordner", ""'),
    ("Unterordner gilt als Musikordner", '"musikordner" if MUSIK_ORDNER_ID in e else', '"musikordner" if e & baum else'),
    ("Ledger-Treffer gilt als neu", 'if f["id"] in ids:', 'if False:'),
    ("Seed fehlt", 'if not any(z["drive_id"] == SEED["drive_id"] for z in zeilen):', 'if False:'),
    ("Seed nur beim ersten Anlegen", 'if not any(z["drive_id"] == SEED["drive_id"] for z in zeilen):', 'if not zeilen:'),
    ("doppelt gelieferte Datei doppelt", 'if not isinstance(i, str) or not i or i in gesehen:', 'if not isinstance(i, str) or not i:'),
    ("Umlaute erst nach NFKD",
     '    for alt, neu in UMLAUTE:\n        t = t.replace(alt, neu)\n    t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))\n',
     '    t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))\n    for alt, neu in UMLAUTE:\n        t = t.replace(alt, neu)\n'),
    ("zerlegte Umlaute (Mac) nicht ersetzt", 'UMLAUTE = UMLAUTE_ZERLEGT + (', 'UMLAUTE = ('),
    ("Präfix «LuxeStyle ·» bleibt im Namen", 'AUDIO_ENDUNG.sub("", TITEL_PRAEFIX.sub("", str(titel or ""), count=1).strip())\n    for',
     'AUDIO_ENDUNG.sub("", str(titel or "").strip())\n    for'),
    ("Name nicht eindeutig", 'while name in vergeben:', 'while False:'),
    ("unvollständige Suche nicht erkannt", 'unvollstaendig = bool(seiten) and mit_token == seiten', 'unvollstaendig = False'),
    ("leere Antwort {} zählt nicht als Seite", 'zaehler[0] += 1 if seite else 0', 'zaehler[0] += 0'),
    ("zweiter --erledigt-Aufruf schreibt doch", 'if schon and not (status == "fehler" and n_fehler < FEHLER_VERSUCHE):', 'if False:'),
    ("Drive-ID ungeprüft", 'if not DRIVE_ID.fullmatch(drive_id or ""):', 'if False:'),
    ("--pruefen: Drive-ID ungeprüft", 'if drive_id and not DRIVE_ID.fullmatch(drive_id):', 'if False:'),
    ("ungültige Drive-ID aus der Suche wird genommen", 'if not DRIVE_ID.fullmatch(i):', 'if False:'),
    ("Datei eines anderen Kontos wird genommen", 'if eigner and f.get("owner") and str(f["owner"]) != eigner:', 'if False:'),
    ("fehlender Musikordner-Eintrag (falsche Abfrage) wird nicht gemeldet", 'ordner_fehlt = musik is None', 'ordner_fehlt = False'),
    ("Tab im Titel bleibt", r'return re.sub(r"[\t\r\n]+", " ", str(f.get("title") or f.get("name") or "")).strip()',
     'return str(f.get("title") or f.get("name") or "")'),
    ("unsaubere Endung aus Drive wird übernommen", 'if re.fullmatch(r"[a-z0-9]{1,5}", e):', 'if e:'),
    ("Aufruffehler-Liste kennt «in keinem Pool wählbar» nicht", '|"\n                          r"_stimmung\\.json fehlt|in keinem Pool wählbar")',
     '|"\n                          r"_stimmung\\.json fehlt")'),
    ("Lied-Grund-Liste kennt «Tempo unsicher» nicht", '|^Tempo unsicher|steht in _gesperrt', '|steht in _gesperrt'),
    ("Aufruffehler wird als «verweigert» eingetragen", 'if status in ("verweigert", "fehler") and AUFRUFFEHLER.search(notiz or ""):', 'if False:'),
    ("Tabs bleiben im Ledger-Feld", r'return schwaerzen(re.sub(r"[\t\r\n]+", " ", "" if v is None else str(v))).strip()', 'return schwaerzen("" if v is None else str(v)).strip()'),
    ("gleiche Bytes nicht erkannt", 'if os.path.getsize(p) == groesse and sha256(p) == h:', 'if os.path.getsize(p) == groesse and False:'),
    ("gleiche Grösse reicht für «schon da»", 'if os.path.getsize(p) == groesse and sha256(p) == h:', 'if os.path.getsize(p) == groesse:'),
    ("gleiches Suno-Lied (ID) nicht erkannt", 'if code == 0 and m["suno_id"]:', 'if False:'),
    ("vor dem Pro-Abo erstellt wird nicht geprüft", 'if spaet < PRO_AB:', 'if False:'),
    ("Pro-Beginn zu früh (13:00 statt 13:55)", 'PRO_AB = dt.datetime(2026, 12, 20, 13, 55,', 'PRO_AB = dt.datetime(2026, 12, 20, 13, 0,'),
    ("ohne Zeitstempel gilt als neu", 'if m["erstellt_dt"] is None:\n        return 5, "von-hand"',
     'if m["erstellt_dt"] is None:\n        return 0, "neu"'),
    ("Zeit ohne Zeitzone gilt als UTC", 'ohne_zone = d.tzinfo is None', 'ohne_zone = False'),
    ("reines Datum ohne Zeitzonen-Spielraum", 'ZONE_VOR, ZONE_NACH = dt.timedelta(hours=14), dt.timedelta(hours=12)',
     'ZONE_VOR, ZONE_NACH = dt.timedelta(0), dt.timedelta(0)'),
    ("Drive-Anlage vor dem Pro-Abo nicht geprüft", 'if drive_angelegt is not None and drive_angelegt < PRO_AB:', 'if False:'),
    ("Abo-Ende nicht geprüft", 'if frueh >= PRO_BIS:', 'if False:'),
    ("nur der Tag am Pro-Beginn gilt als im Abo", 'if frueh < PRO_AB or spaet >= PRO_BIS:', 'if False:'),
    ("Drive-Anlage nach dem Abo-Ende nicht geprüft", 'if drive_angelegt is not None and drive_angelegt >= PRO_BIS:', 'if False:'),
    ("Grösse gegen die Drive-Datei nicht geprüft", 'if d is not None and isinstance(d.get("bytes"), int) and d["bytes"] != groesse:', 'if False:'),
    ("LIZENZ nennt immer den Musikordner", 'FUNDORT_TEXT.get(d.get(\'fundort\'), \'(Fundort unbekannt)\')', 'FUNDORT_TEXT[\'musikordner\']'),
    ("BESCHREIBUNG behält «BPM»", '.replace("BPM", "bpm")', '.replace("BPM", "BPM")'),
    ("BESCHREIBUNG behält Anführungszeichen und $", 'if c not in UNSICHER', 'if True'),
    ("Drive-Abfrage ohne owner = 'me' (Doku und Werkzeug laufen auseinander)", " and owner = 'me'\")", "\")"),
    ("späteste statt früheste Zeit", 'wahl = min(genau or zeiten,', 'wahl = max(genau or zeiten,'),
    ("reines Datum schlägt genaue Zeit", 'wahl = min(genau or zeiten,', 'wahl = min(zeiten,'),
    ("C2PA createdAt wird nicht gelesen", 'roh.append((_cbor_text(prov, j + 10), "C2PA com.suno.provenance createdAt"))', 'pass'),
    ("ICRD wird nicht gelesen", 'roh.append((icrd, "WAV LIST/INFO ICRD"))', 'pass'),
    ("Suno-Kommentar «created=» wird nicht gelesen", 'roh.append((c.group(1), "Suno-Kommentar', 'pass  # ((c.group(1), "Suno-Kommentar'),
]


def mutation():
    """Kopien dieses Werkzeugs an anderem Pfad: erst unverändert (muss grün sein), dann je Schutzbedingung eine Mutante (muss rot sein)."""
    from concurrent.futures import ThreadPoolExecutor
    with open(os.path.abspath(__file__), encoding="utf-8") as f:
        quelle = f.read()
    kopf, _, rest = quelle.partition("\nMUTANTEN = [")      # nur der Code VOR der Liste wird verändert
    td = tempfile.mkdtemp(prefix="_medien_eingang_mut_")
    env = dict(os.environ, LUXE_REPO=REPO)
    nur = (os.environ.get("MEDIEN_EINGANG_MUTANT") or "").strip().lower()      # Teil-Lauf beim Entwickeln: nur Mutanten mit diesem Text im Namen

    def lauf(i, text):
        d = os.path.join(td, f"m{i}")
        os.makedirs(d)
        p = os.path.join(d, "medien_eingang.py")
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        c = subprocess.run([sys.executable, "-m", "py_compile", p], capture_output=True, text=True)
        if c.returncode != 0:
            return None, "kompiliert nicht: " + c.stderr.strip()[-200:]
        r = subprocess.run([sys.executable, p, "--selbsttest"], capture_output=True, text=True, env=env, timeout=900)
        return r.returncode, (r.stdout.strip().splitlines() or [""])[-1][:300]
    try:
        rc, z = lauf("ohne", quelle)
        print(f"Kopie an anderem Pfad, unverändert: {'GRÜN' if rc == 0 else 'ROT'} — {z}")
        if rc != 0:
            print("MEDIEN-EINGANG-MUTATION: ROT — schon die unveränderte Kopie besteht nicht")
            return 1
        fehler, auftraege = [], []
        for i, (name, alt, neu) in enumerate(MUTANTEN):
            if kopf.count(alt) != 1:
                fehler.append(f"{name}: Stelle kommt {kopf.count(alt)}× vor (erwartet 1)")
                continue
            if nur and nur not in name.lower():
                continue
            auftraege.append((i, name, kopf.replace(alt, neu) + "\nMUTANTEN = [" + rest))
        if nur and not auftraege and not fehler:
            print(f"MEDIEN-EINGANG-MUTATION (TEIL-LAUF «{nur}»): kein Mutant trägt diesen Text im Namen")
            return 2
        with ThreadPoolExecutor(max_workers=4) as ex:
            erg = list(ex.map(lambda t: (t[1], lauf(t[0], t[2])), auftraege))
        ueberlebt = []
        for name, (rc, z) in erg:
            if rc is None:
                fehler.append(f"{name}: {z}")
            elif rc == 0:
                ueberlebt.append(name)
            print(f"  {'ROT (gut)      ' if rc not in (0, None) else 'GRÜN (schlecht)' if rc == 0 else 'UNGÜLTIG       '} {name}"
                  + (f" — {z[:150]}" if rc not in (0, None) else ""))
        if fehler or ueberlebt:
            print(f"MEDIEN-EINGANG-MUTATION: ROT — überlebt: {ueberlebt} · ungültig: {fehler}")
            return 1
        if nur:
            print(f"MEDIEN-EINGANG-MUTATION (TEIL-LAUF «{nur}», kein Gesamturteil): {len(erg)} von {len(MUTANTEN)} Mutanten geprüft, alle rot")
            return 0
        print(f"MEDIEN-EINGANG-MUTATION: {len(erg)} von {len(MUTANTEN)} Mutanten rot (jede Schutzbedingung wird vom Selbsttest gebraucht)")
        return 0
    finally:
        shutil.rmtree(td, ignore_errors=True)


# ------------------------------------------------------------------------------------------------ Aufruf
def main():
    ap = argparse.ArgumentParser(description="Eingang für Stimme, Avatar und Suno-Lieder (siehe Kopf der Datei)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--schluessel", action="store_true", help="Schlüssel ElevenLabs/HeyGen (Proxy) und Azure prüfen")
    g.add_argument("--probe-clip", metavar="NOTIZ", help="den EINEN HeyGen-Probe-Clip vor dem Auftrag vermerken")
    g.add_argument("--drive-neu", metavar="DRIVE_SUCHE_JSON", help="neue Suno-Lieder aus einer gespeicherten Drive-Suche")
    g.add_argument("--pruefen", metavar="DATEI", help="heruntergeladene Datei: schon da? Werberecht (Pro-Zeit)?")
    g.add_argument("--erledigt", metavar="DRIVE_ID", help="Ledger-Zeile anhängen (mit --status)")
    g.add_argument("--selbsttest", action="store_true")
    g.add_argument("--mutation", action="store_true")
    ap.add_argument("--preis", type=float, help="zu --probe-clip: bekannter Preis des Clips in USD (ohne ihn Exit 4)")
    ap.add_argument("--look", help="zu --probe-clip: avatar_id des gewählten Looks")
    ap.add_argument("--engine", choices=sorted(HG_AUFLOESUNG), help="zu --probe-clip: Engine, für die der Preis gilt")
    ap.add_argument("--drive-id", help="zu --pruefen: NEU-Eintrag des letzten --drive-neu (Drive-Anlage, LIZENZ, BESCHREIBUNG)")
    ap.add_argument("--status", choices=STATUS_ERLEDIGT)
    ap.add_argument("--titel", default="")
    ap.add_argument("--bytes", type=int)
    ap.add_argument("--notiz", default="")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        if a.schluessel:
            return schluessel(a.json)
        if a.probe_clip is not None:
            return probe_clip(a.probe_clip, a.preis, a.look, a.engine)
        if a.drive_neu is not None:
            return drive_neu(a.drive_neu, a.json)
        if a.pruefen is not None:
            return pruefen(a.pruefen, a.json, a.drive_id)
        if a.erledigt is not None:
            if not a.status:
                raise Eingabe("--erledigt braucht --status <" + "|".join(STATUS_ERLEDIGT) + ">")
            return erledigt(a.erledigt, a.status, a.titel, a.bytes, a.notiz)
        if a.selbsttest:
            return selbsttest()
        return mutation()
    except Eingabe as e:
        print(schwaerzen(f"UNGÜLTIG: {e}"), file=sys.stderr)
        return 2
    except (OSError, ValueError) as e:
        print(schwaerzen(f"FEHLER: {type(e).__name__}: {e}"), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
