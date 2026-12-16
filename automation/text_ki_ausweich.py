#!/usr/bin/env python3
"""text_ki_ausweich.py — gemeinsamer Ausweichweg der Python-Automatiken, wenn das Groq-Gratis-Kontingent leer ist (17.12.2026).

ANLASS (gemessen 16.12.2026): Seit ~14.12. ist das Groq-Tageskontingent (200'000 Tokens je Modell und Organisation) oft schon
morgens leer — /tmp/groq_leer_1..3 tragen am 16.12. Marken von 04:33, 10:35, 16:44, 20:07, 20:29, 20:53 und 21:32 UTC.
kategorie_ki.py brach am 16.12. dreimal ab («ABBRUCH: Prüfer ohne Antwort … Rest (19) morgen»), variantenwert_ki.py endete mit
«KI dreimal in Folge nicht erreichbar», titel_kauderwelsch_wache.py pausierte fünfmal. Der Developer-Tarif bei Groq ist nicht
buchbar, der Betreiber zahlt nicht. Der Gratis-Schlüssel GEMINI_API_KEY_TEXT war zwar gesetzt, aber für gemini-2.5-flash gesperrt
(HTTP 404 «no longer available to new users», Marke /tmp/gemini_text_leer 16.12. 18:35) — gemessen 16.12. 21:50 UTC antworten mit
demselben Schlüssel gemini-flash-latest (= gemini-3.8-flash) und gemini-flash-lite-latest (= gemini-3.5-flash-lite).

KETTE (nur NACH dem eigenen Groq-/ChatGPT-Versuch des Aufrufers — dieses Modul ersetzt den Hauptweg nicht):
  1. Gemini gratis (GEMINI_API_KEY_TEXT, Modell TEXT_KI_GEMINI_MODELL, Vorgabe gemini-flash-lite-latest — bewusst ein ANDERES
     Modell als groq_text.mjs (gemini-flash-latest), weil Google das Gratis-Kontingent je Modell zählt; die CJ-Importer sollen es
     den Wächtern nicht leeren). Tagesdeckel TEXT_KI_GEMINI_TAG_MAX (Vorgabe 400 Aufrufe/UTC-Tag), Zähler in einer Datei mit
     flock (mehrere Prozesse). 429 «PerDay» → 6 h zu, 400/401/403/404 (Schlüssel/Modell) → 2 h zu, Störung → 10 min zu.
     ⛔ NICHT, wenn ohne_gemini=True: wo ein Prüfer Gemini ist (titel_kauderwelsch_wache.gemini als Erstprüfer, gemini_jury für
     Social), darf der zweite Blick nicht auch Gemini sein — sonst prüft dieselbe Modellfamilie sich selbst.
  2. Kimi nur für KURZE Einzel-Ausgaben mit Guard (CLAUDE.md «Kimi-Nutzung — HARTE REGEL» 25.07.): Aufrufer MUSS eine Prüffunktion
     mitgeben, sonst wird Kimi nicht gefragt; Prompt höchstens TEXT_KI_KIMI_MAX_PROMPT Zeichen, Ausgabe höchstens 400 Tokens,
     Denkmodus aus (kimi-k2.6, wie groq_text.mjs); leeres content / reasoning_content = verworfen, nie Denktext als Ergebnis.
     Teilt Tagesdeckel (KIMI_TAG_MAX_USD), Guthaben-Boden (KIMI_MIN_GUTHABEN_USD) und Sperrdatei mit groq_text.mjs
     (/tmp/kimi_text_log.tsv, /tmp/kimi_text_sperre.json) — Kimi kostet Geld, der Deckel gilt für ALLE Aufrufer zusammen.
  3. Sonst KiAussetzen («heute aussetzen»): kein Absturz, kein Raten; der Aufrufer quittiert nichts, der nächste Lauf holt es nach.
     Jede Aussetzung wird gezählt → Ampelzeile «TEXT-KI-AUSWEICH: …» (python3 automation/text_ki_ausweich.py --ampel).

AUFRUF:
    import text_ki_ausweich as tka
    try:
        out = primaer(text)                                # eigener Groq/ChatGPT-Weg
    except Exception as e:
        out = tka.nach_primaer(text, e, wer="kategorie_ki", ohne_gemini=True, kimi_guard=lambda o: "wahl" in o)
    # wirft tka.KiAussetzen, wenn nichts antworten darf/kann; tka.LETZTES_MODELL sagt, wer geantwortet hat.

    python3 automation/text_ki_ausweich.py --test     Selbsttest OHNE Netz (simuliertes 429, Deckel, Sperren, Guard, Gegenprobe)
    python3 automation/text_ki_ausweich.py --ampel    eine Zeile für den Aufseher
    python3 automation/text_ki_ausweich.py --probe    EIN echter Gemini-Gratis-Aufruf (zählt gegen den Deckel)
"""
import datetime as dt
import fcntl
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

GEMINI_MODELL = (os.environ.get("TEXT_KI_GEMINI_MODELL") or "gemini-flash-lite-latest").strip()
GEMINI_TAG_MAX = int(os.environ.get("TEXT_KI_GEMINI_TAG_MAX") or 400)
ZAEHLER = os.environ.get("TEXT_KI_ZAEHLER") or "/tmp/text_ki_ausweich_zaehler.json"
GEMINI_SPERRE = os.environ.get("TEXT_KI_GEMINI_SPERRE") or "/tmp/text_ki_gemini_frei_sperre.json"
SPERRE_SEK = {"tageslimit": 6 * 3600, "konfiguration": 2 * 3600, "stoerung": 600}

KIMI_MODELL = (os.environ.get("KIMI_TEXT_MODELL") or "kimi-k2.6").strip()
KIMI_TMP = os.environ.get("KIMI_TMP_DIR") or "/tmp"
KIMI_LOG = os.environ.get("KIMI_LOG_DATEI") or KIMI_TMP + "/kimi_text_log.tsv"
KIMI_SPERRE = os.environ.get("KIMI_SPERRE_DATEI") or KIMI_TMP + "/kimi_text_sperre.json"
KIMI_TAG_MAX = float(os.environ.get("KIMI_TAG_MAX_USD") or 1.0)
KIMI_BODEN = float(os.environ.get("KIMI_MIN_GUTHABEN_USD") or 8)
KIMI_PREIS = {"ein": 0.95, "cache": 0.16, "aus": 4.0}           # USD je Mio. Tokens (wie groq_text.mjs, 06.12.)
KIMI_MAX_PROMPT = int(os.environ.get("TEXT_KI_KIMI_MAX_PROMPT") or 6000)
KIMI_MAX_TOKENS = 400

LETZTES_MODELL = ""
_urlopen = urllib.request.urlopen          # Selbsttest ersetzt das (kein Netz)


class KiAussetzen(RuntimeError):
    """Keine erlaubte Text-KI frei → heute aussetzen (nichts quittieren, nächster Lauf holt es nach)."""


# ── Schlüssel ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _env_oder_datei(name):
    k = (os.environ.get(name) or "").strip()
    if not k and os.path.exists("/tmp/dienste.env"):
        m = re.search(r"(?m)^\s*(?:export\s+)?" + re.escape(name) + r"=['\"]?([^\s'\"]+)", open("/tmp/dienste.env").read())
        k = m.group(1) if m else ""
    return k


def gemini_schluessel():
    return _env_oder_datei("GEMINI_API_KEY_TEXT")


def kimi_schluessel():
    k = _env_oder_datei("KIMI_API_KEY")
    if not k and os.path.exists("/tmp/kimi.env"):
        m = re.search(r"KIMI_API_KEY=(\S+)", open("/tmp/kimi.env").read())
        k = m.group(1) if m else ""
    return k


# ── Zähler (Datei, flock — mehrere Prozesse) ─────────────────────────────────────────────────────────────────────
def _heute():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


def _zaehler_aendern(fn):
    """fn(dict) ändert den Tageszähler; gibt den neuen Stand zurück. Neuer UTC-Tag = frischer Zähler."""
    os.makedirs(os.path.dirname(ZAEHLER) or ".", exist_ok=True)
    with open(ZAEHLER, "a+", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        try:
            d = json.loads(f.read() or "{}")
        except ValueError:
            d = {}
        if d.get("tag") != _heute():
            d = {"tag": _heute(), "gemini": 0, "gemini_fehler": 0, "kimi": 0, "aussetzen": {}, "ausweich_ok": {}}
        fn(d)
        f.seek(0); f.truncate(); f.write(json.dumps(d, ensure_ascii=False)); f.flush()
        fcntl.flock(f, fcntl.LOCK_UN)
        return d


def zaehler():
    try:
        d = json.load(open(ZAEHLER, encoding="utf-8"))
        return d if d.get("tag") == _heute() else {}
    except (OSError, ValueError):
        return {}


def _gemini_platz_nehmen():
    """Reserviert einen Aufruf unter dem Tagesdeckel. False = Deckel erreicht."""
    ok = [False]

    def f(d):
        if d.get("gemini", 0) < GEMINI_TAG_MAX:
            d["gemini"] = d.get("gemini", 0) + 1
            ok[0] = True
    _zaehler_aendern(f)
    return ok[0]


def _aussetzen_buchen(wer, grund):
    def f(d):
        a = d.setdefault("aussetzen", {})
        a[wer] = a.get(wer, 0) + 1
        d["letzter_grund"] = f"{wer}: {grund}"[:200]
    _zaehler_aendern(f)


def _ok_buchen(wer, modell):
    def f(d):
        a = d.setdefault("ausweich_ok", {})
        a[f"{wer}:{modell}"] = a.get(f"{wer}:{modell}", 0) + 1
    _zaehler_aendern(f)


# ── Gemini gratis ────────────────────────────────────────────────────────────────────────────────────────────────
def _sperre_lesen(pfad):
    try:
        return json.load(open(pfad, encoding="utf-8")) or {}
    except (OSError, ValueError):
        return {}


def _sperre_setzen(pfad, art, grund, sek=None):
    sek = sek if sek is not None else SPERRE_SEK.get(art, 600)
    alt = _sperre_lesen(pfad)
    alt.update({"bis": time.time() + sek, "art": art, "grund": str(grund)[:200], "gesetzt": time.time()})
    tmp = f"{pfad}.{os.getpid()}"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(alt, f, ensure_ascii=False)
    os.replace(tmp, pfad)


def gemini_frei_offen():
    """(offen, grund) — Schlüssel da, nicht gesperrt, Deckel nicht erreicht."""
    if not gemini_schluessel():
        return False, "kein GEMINI_API_KEY_TEXT"
    s = _sperre_lesen(GEMINI_SPERRE)
    if s.get("bis", 0) > time.time():
        return False, f"Gemini gratis gesperrt bis {time.strftime('%H:%M', time.gmtime(s['bis']))} UTC ({s.get('art')})"
    if zaehler().get("gemini", 0) >= GEMINI_TAG_MAX:
        return False, f"Tagesdeckel {GEMINI_TAG_MAX} erreicht"
    return True, ""


def json_aus_text(txt):
    """Erstes vollständiges JSON-Objekt im Text (Gemini hängt gelegentlich ein zweites an → «Extra data», 16.12.)."""
    txt = txt or ""
    i = txt.find("{")
    if i < 0:
        raise ValueError("kein JSON in der Antwort")
    obj, _ = json.JSONDecoder().raw_decode(txt[i:])
    if not isinstance(obj, dict):
        raise ValueError("JSON ist kein Objekt")
    return obj


def gemini_frei_json(text, max_tokens=4000):
    """Ein Aufruf Gemini gratis → dict. Wirft KiAussetzen bei Sperre/Deckel, RuntimeError bei unbrauchbarer Antwort."""
    global LETZTES_MODELL
    offen, grund = gemini_frei_offen()
    if not offen:
        raise KiAussetzen(grund)
    if not _gemini_platz_nehmen():
        raise KiAussetzen(f"Tagesdeckel {GEMINI_TAG_MAX} erreicht")
    k = gemini_schluessel()
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"temperature": 0, "maxOutputTokens": max_tokens, "responseMimeType": "application/json"}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODELL}:generateContent?key={k}"
    letzter = ""
    for a in range(2):
        try:
            r = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            j = json.load(_urlopen(r, timeout=120))
            if (j.get("promptFeedback") or {}).get("blockReason") and not j.get("candidates"):
                raise RuntimeError(f"Gemini sperrt die Anfrage ({j['promptFeedback']['blockReason']})")
            txt = "".join(p.get("text", "") for p in j["candidates"][0]["content"]["parts"])
            out = json_aus_text(txt)
            LETZTES_MODELL = "gemini-frei:" + GEMINI_MODELL
            return out
        except urllib.error.HTTPError as e:
            koerper = e.read()[:400].decode("utf-8", "replace")
            letzter = f"HTTP {e.code}: {koerper[:160]}"
            if e.code == 429 and re.search(r"per ?day|daily", koerper, re.I):
                _sperre_setzen(GEMINI_SPERRE, "tageslimit", letzter); break
            if e.code in (400, 401, 403, 404):
                _sperre_setzen(GEMINI_SPERRE, "konfiguration", letzter); break
            if a == 0:
                time.sleep(5); continue
            _sperre_setzen(GEMINI_SPERRE, "stoerung", letzter)
        except (ValueError, KeyError, IndexError) as e:
            letzter = f"unbrauchbare Antwort: {type(e).__name__}: {str(e)[:120]}"
            if a == 0:
                continue
        except Exception as e:  # noqa: BLE001 — Netz/Proxy
            letzter = f"{type(e).__name__}: {str(e)[:120]}"
            if a == 0:
                time.sleep(5); continue
            _sperre_setzen(GEMINI_SPERRE, "stoerung", letzter)
    _zaehler_aendern(lambda d: d.__setitem__("gemini_fehler", d.get("gemini_fehler", 0) + 1))
    raise KiAussetzen("Gemini gratis ohne Antwort — " + letzter)


# ── Kimi (nur kurz, nur mit Guard) ───────────────────────────────────────────────────────────────────────────────
def kimi_heute_usd():
    tag, usd = _heute(), 0.0
    try:
        for z in open(KIMI_LOG, encoding="utf-8"):
            if z.startswith(tag):
                try:
                    usd += float(z.split("\t")[1])
                except (IndexError, ValueError):
                    pass
    except OSError:
        pass
    return usd


def _kimi_guthaben(k):
    """Guthaben (USD) — höchstens alle 10 min gelesen, Zwischenspeicher in derselben Datei wie groq_text.mjs."""
    s = _sperre_lesen(KIMI_SPERRE)
    if s.get("guthabenT") and time.time() * 1000 - float(s["guthabenT"]) < 600e3 and s.get("guthaben") is not None:
        return float(s["guthaben"])
    try:
        r = urllib.request.Request("https://api.moonshot.ai/v1/users/me/balance", headers={"Authorization": "Bearer " + k})
        g = float(json.load(_urlopen(r, timeout=30))["data"]["available_balance"])
    except Exception:  # noqa: BLE001
        return None
    s.update({"guthaben": g, "guthabenT": time.time() * 1000})
    tmp = f"{KIMI_SPERRE}.{os.getpid()}"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(s, f)
        os.replace(tmp, KIMI_SPERRE)
    except OSError:
        pass
    return g


def kimi_offen():
    k = kimi_schluessel()
    if not k:
        return False, "kein KIMI_API_KEY"
    s = _sperre_lesen(KIMI_SPERRE)
    if float(s.get("bis") or 0) > time.time() * 1000:          # groq_text.mjs schreibt Millisekunden
        return False, f"Kimi gesperrt ({s.get('grund')})"
    if kimi_heute_usd() >= KIMI_TAG_MAX:
        return False, f"Kimi-Tagesdeckel USD {KIMI_TAG_MAX:.2f} erreicht"
    g = _kimi_guthaben(k)
    if g is None:
        return False, "Kimi-Guthaben unbekannt"
    if g <= KIMI_BODEN:
        return False, f"Kimi-Guthaben USD {g:.2f} am Boden USD {KIMI_BODEN:.0f}"
    return True, ""


def kimi_kurz_json(text, guard):
    """Kimi für EINE kurze JSON-Ausgabe. guard(dict) -> bool ist Pflicht; ohne Guard, zu langer Prompt, Denktext oder
    Guard-Fehlschlag → KiAussetzen (verworfen, nicht geraten)."""
    global LETZTES_MODELL
    if not callable(guard):
        raise KiAussetzen("Kimi nur mit Guard (Hausregel 25.07.)")
    if len(text) > KIMI_MAX_PROMPT:
        raise KiAussetzen(f"Kimi nur für kurze Aufträge (Prompt {len(text)} > {KIMI_MAX_PROMPT} Zeichen)")
    offen, grund = kimi_offen()
    if not offen:
        raise KiAussetzen(grund)
    k = kimi_schluessel()
    body = {"model": KIMI_MODELL, "temperature": 0.6, "max_tokens": KIMI_MAX_TOKENS, "thinking": {"type": "disabled"},
            "response_format": {"type": "json_object"}, "messages": [{"role": "user", "content": text}]}
    try:
        r = urllib.request.Request("https://api.moonshot.ai/v1/chat/completions", data=json.dumps(body).encode(),
                                   headers={"Content-Type": "application/json", "Authorization": "Bearer " + k})
        j = json.load(_urlopen(r, timeout=90))
    except urllib.error.HTTPError as e:
        raise KiAussetzen(f"Kimi HTTP {e.code}: {e.read()[:160].decode('utf-8', 'replace')}")
    except Exception as e:  # noqa: BLE001
        raise KiAussetzen(f"Kimi Störung: {type(e).__name__}")
    u = j.get("usage") or {}
    ein, aus = int(u.get("prompt_tokens") or 0), int(u.get("completion_tokens") or 0)
    cache = int(u.get("cached_tokens") or (u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0)
    usd = ((ein - cache) * KIMI_PREIS["ein"] + cache * KIMI_PREIS["cache"] + aus * KIMI_PREIS["aus"]) / 1e6
    try:
        with open(KIMI_LOG, "a", encoding="utf-8") as f:     # gleiches Format wie groq_text.mjs (Tagesdeckel gemeinsam)
            f.write("\t".join([dt.datetime.now(dt.timezone.utc).isoformat(), f"{usd:.6f}", str(ein), str(cache), str(aus),
                               KIMI_MODELL, "ok"]) + "\n")
    except OSError:
        pass
    _zaehler_aendern(lambda d: d.__setitem__("kimi", d.get("kimi", 0) + 1))
    m = ((j.get("choices") or [{}])[0].get("message") or {})
    inhalt = (m.get("content") or "").strip()
    if not inhalt:                                       # Denktext ist kein Ergebnis (Kimi-Regel)
        raise KiAussetzen("Kimi: leeres content (nur Denktext) — verworfen")
    try:
        out = json_aus_text(inhalt)
    except ValueError as e:
        raise KiAussetzen(f"Kimi: kein JSON ({e}) — verworfen")
    try:
        gut = bool(guard(out))
    except Exception:  # noqa: BLE001
        gut = False
    if not gut:
        raise KiAussetzen("Kimi: Guard verwirft die Antwort")
    LETZTES_MODELL = "kimi:" + KIMI_MODELL
    return out


# ── Kette ────────────────────────────────────────────────────────────────────────────────────────────────────────
def ist_kontingent_fehler(e):
    """Primärweg scheiterte am Kontingent/Guthaben (nicht an einem Programmfehler)."""
    try:
        import zweitmodell
        if isinstance(e, (zweitmodell.TagesKontingentLeer, zweitmodell.OpenAILeer)):
            return True
    except Exception:  # noqa: BLE001
        pass
    t = f"{type(e).__name__} {e}".lower()
    return any(w in t for w in ("429", "402", "kontingent", "per day", "quota", "guthaben", "rate limit", "ohne antwort",
                                "nicht erreichbar", "groq_api_key fehlt"))


def nach_primaer(text, fehler, *, wer, ohne_gemini, kimi_guard=None, max_tokens=4000):
    """Ausweichweg, nachdem der eigene Weg des Aufrufers mit `fehler` scheiterte. → dict oder KiAussetzen."""
    if fehler is not None and not ist_kontingent_fehler(fehler):
        raise fehler                                     # echter Fehler: nicht verschleiern
    gruende = []
    if ohne_gemini:
        gruende.append("Gemini ausgeschlossen (Prüfer ist Gemini)")
    else:
        try:
            out = gemini_frei_json(text, max_tokens=max_tokens)
            _ok_buchen(wer, "gemini-frei")
            return out
        except KiAussetzen as e:
            gruende.append(str(e))
    if kimi_guard is not None:
        try:
            out = kimi_kurz_json(text, kimi_guard)
            _ok_buchen(wer, "kimi")
            return out
        except KiAussetzen as e:
            gruende.append(str(e))
    else:
        gruende.append("Kimi nicht erlaubt (kein Guard)")
    grund = " · ".join(gruende)
    _aussetzen_buchen(wer, grund)
    raise KiAussetzen(f"heute aussetzen — {grund}")


def ampel():
    d = zaehler()
    g_off, g_grund = gemini_frei_offen()
    teile = [f"Gemini gratis {d.get('gemini', 0)}/{GEMINI_TAG_MAX}" + ("" if g_off else f" ({g_grund})")]
    if d.get("kimi"):
        teile.append(f"Kimi kurz {d['kimi']}")
    ok = d.get("ausweich_ok") or {}
    if ok:
        teile.append("getragen: " + ", ".join(f"{k} {v}" for k, v in sorted(ok.items())))
    a = d.get("aussetzen") or {}
    if a:
        teile.append("ausgesetzt: " + ", ".join(f"{k} {v}×" for k, v in sorted(a.items())))
    warn = "⚠️ " if a and not ok else ""
    return f"TEXT-KI-AUSWEICH: {warn}" + " · ".join(teile)


# ── Selbsttest (kein Netz) ───────────────────────────────────────────────────────────────────────────────────────
class _Antwort:
    def __init__(self, obj):
        self._b = json.dumps(obj).encode()

    def read(self, *a):
        return self._b


def _http(code, text):
    import io
    return urllib.error.HTTPError("https://x", code, "x", {}, io.BytesIO(text.encode()))


def selbsttest():
    import tempfile
    global _urlopen, ZAEHLER, GEMINI_SPERRE, KIMI_LOG, KIMI_SPERRE
    alt = (_urlopen, ZAEHLER, GEMINI_SPERRE, KIMI_LOG, KIMI_SPERRE, os.environ.get("GEMINI_API_KEY_TEXT"),
           os.environ.get("KIMI_API_KEY"))
    tmp = tempfile.mkdtemp(prefix="tka_test_")
    ZAEHLER, GEMINI_SPERRE = tmp + "/z.json", tmp + "/gs.json"
    KIMI_LOG, KIMI_SPERRE = tmp + "/kimi.tsv", tmp + "/kimi_sperre.json"
    os.environ["GEMINI_API_KEY_TEXT"] = "TEST"
    os.environ["KIMI_API_KEY"] = "TEST"
    fehler, n = [], [0]
    aufrufe = []
    plan = {}

    def fake(req, timeout=0):
        url = req.full_url if hasattr(req, "full_url") else str(req)
        aufrufe.append(url)
        for muster, antwort in plan.items():
            if muster in url:
                a = antwort() if callable(antwort) else antwort
                if isinstance(a, Exception):
                    raise a
                return _Antwort(a)
        raise AssertionError("unerwarteter Aufruf " + url)
    _urlopen = fake

    def pruefe(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append(f"{name}: {ist!r} statt {soll!r}")

    gem_ok = {"candidates": [{"content": {"parts": [{"text": '{"wahl": {"1": 2}}\n{"wahl": {"1": 9}}'}]}}]}
    kimi_ok = {"choices": [{"message": {"content": '{"wahl": {"1": 3}}'}}], "usage": {"prompt_tokens": 1000, "completion_tokens": 50}}
    kimi_denk = {"choices": [{"message": {"content": "", "reasoning_content": "Ich denke…"}}], "usage": {}}
    import zweitmodell
    groq429 = zweitmodell.TagesKontingentLeer("Groq-Tageskontingent leer (openai/gpt-oss-120b) — HTTP 429: tokens per day (TPD)")
    try:
        # 1 Gegenprobe: echter Programmfehler wird NICHT verschluckt, kein Ausweich-Aufruf
        try:
            nach_primaer("x", KeyError("feld"), wer="t", ohne_gemini=False)
            pruefe("Programmfehler durchgereicht", "kein Fehler", "KeyError")
        except KeyError:
            pruefe("Programmfehler durchgereicht", "KeyError", "KeyError")
        pruefe("Programmfehler: kein Netzaufruf", len(aufrufe), 0)
        # 2 simuliertes Groq-429 → Gemini gratis trägt; zweites angehängtes JSON stört nicht («Extra data»)
        plan = {"generativelanguage": gem_ok}
        out = nach_primaer("x", groq429, wer="kategorie_ki", ohne_gemini=False)
        pruefe("429 → Gemini gratis", (out, LETZTES_MODELL), ({"wahl": {"1": 2}}, "gemini-frei:" + GEMINI_MODELL))
        pruefe("Zähler +1", zaehler().get("gemini"), 1)
        # 3 Prüfer ist Gemini → Gemini ausgeschlossen, ohne Guard kein Kimi → aussetzen, KEIN Gemini-Aufruf
        vorher = len(aufrufe)
        try:
            nach_primaer("x", groq429, wer="kategorie_ki", ohne_gemini=True)
            pruefe("ohne_gemini ohne Guard", "Antwort", "KiAussetzen")
        except KiAussetzen:
            pruefe("ohne_gemini ohne Guard", "KiAussetzen", "KiAussetzen")
        pruefe("ohne_gemini: kein Gemini-Aufruf", len(aufrufe) - vorher, 0)
        # 4 ohne_gemini + Guard, Kimi-Guthaben über dem Boden → Kimi trägt, Kosten im gemeinsamen Log
        plan = {"users/me/balance": {"data": {"available_balance": 20.0}}, "moonshot.ai/v1/chat": kimi_ok}
        out = nach_primaer("x", groq429, wer="kategorie_ki", ohne_gemini=True,
                           kimi_guard=lambda o: isinstance(o.get("wahl"), dict))
        pruefe("Kimi mit Guard", (out, LETZTES_MODELL), ({"wahl": {"1": 3}}, "kimi:" + KIMI_MODELL))
        pruefe("Kimi-Kosten gebucht", kimi_heute_usd() > 0, True)
        # 5 Guard verwirft → aussetzen
        try:
            nach_primaer("x", groq429, wer="t", ohne_gemini=True, kimi_guard=lambda o: "anderes" in o)
            pruefe("Guard verwirft", "Antwort", "KiAussetzen")
        except KiAussetzen:
            pruefe("Guard verwirft", "KiAussetzen", "KiAussetzen")
        # 6 Kimi-Denktext (leeres content) → verworfen
        plan = {"users/me/balance": {"data": {"available_balance": 20.0}}, "moonshot.ai/v1/chat": kimi_denk}
        try:
            kimi_kurz_json("x", lambda o: True)
            pruefe("Denktext verworfen", "Antwort", "KiAussetzen")
        except KiAussetzen as e:
            pruefe("Denktext verworfen", "Denktext" in str(e), True)
        # 7 Kimi-Guthaben am Boden (USD 8.00, wie am 16.12. gemessen) → zu, kein Chat-Aufruf
        json.dump({"guthaben": 8.0, "guthabenT": time.time() * 1000}, open(KIMI_SPERRE, "w"))
        vorher = len(aufrufe)
        pruefe("Boden 8.00 schliesst Kimi", kimi_offen()[0], False)
        pruefe("Boden: kein Aufruf", len(aufrufe) - vorher, 0)
        # 8 langer Prompt → kein Kimi
        try:
            kimi_kurz_json("x" * (KIMI_MAX_PROMPT + 1), lambda o: True)
            pruefe("langer Prompt", "Antwort", "KiAussetzen")
        except KiAussetzen as e:
            pruefe("langer Prompt", "kurze" in str(e), True)
        # 9 Gemini 429 «PerDay» → 6 h Sperre, danach kein Aufruf mehr
        plan = {"generativelanguage": lambda: _http(429, '{"error":{"message":"Quota exceeded for metric generate_content_free_tier_requests, limit: PerDay"}}')}
        try:
            gemini_frei_json("x")
            pruefe("Gemini 429 PerDay", "Antwort", "KiAussetzen")
        except KiAussetzen:
            pruefe("Gemini 429 PerDay", "KiAussetzen", "KiAussetzen")
        s = _sperre_lesen(GEMINI_SPERRE)
        pruefe("Sperre tageslimit ~6 h", (s.get("art"), 21000 < s.get("bis", 0) - time.time() <= 21600), ("tageslimit", True))
        vorher = len(aufrufe)
        pruefe("gesperrt: nicht offen", gemini_frei_offen()[0], False)
        try:
            gemini_frei_json("x")
        except KiAussetzen:
            pass
        pruefe("gesperrt: kein Aufruf", len(aufrufe) - vorher, 0)
        # 10 Gemini 404 (Modell gesperrt wie 2.5-flash am 16.12.) → 2 h Sperre
        os.remove(GEMINI_SPERRE)
        plan = {"generativelanguage": lambda: _http(404, '{"error":{"message":"no longer available to new users"}}')}
        try:
            gemini_frei_json("x")
        except KiAussetzen:
            pass
        pruefe("404 → konfiguration 2 h", _sperre_lesen(GEMINI_SPERRE).get("art"), "konfiguration")
        # 11 Tagesdeckel: bei erreichtem Deckel kein Aufruf
        os.remove(GEMINI_SPERRE)
        _zaehler_aendern(lambda d: d.__setitem__("gemini", GEMINI_TAG_MAX))
        plan = {"generativelanguage": gem_ok}
        vorher = len(aufrufe)
        try:
            nach_primaer("x", groq429, wer="deckel", ohne_gemini=False)
            pruefe("Deckel", "Antwort", "KiAussetzen")
        except KiAussetzen as e:
            pruefe("Deckel", "Tagesdeckel" in str(e), True)
        pruefe("Deckel: kein Aufruf", len(aufrufe) - vorher, 0)
        # 12 Ampel nennt Aussetzungen und getragene Aufrufe
        z = ampel()
        pruefe("Ampel", ("ausgesetzt:" in z and "kategorie_ki" in z and "getragen:" in z), True)
        # 13 Kontingent-Erkennung
        pruefe("429-Text erkannt", ist_kontingent_fehler(RuntimeError("Groq ohne Antwort — HTTP 429")), True)
        pruefe("KeyError kein Kontingent", ist_kontingent_fehler(KeyError("x")), False)
    finally:
        _urlopen, ZAEHLER, GEMINI_SPERRE, KIMI_LOG, KIMI_SPERRE = alt[:5]
        for name, wert in (("GEMINI_API_KEY_TEXT", alt[5]), ("KIMI_API_KEY", alt[6])):
            if wert is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = wert
    print(f"SELBSTTEST text_ki_ausweich: {n[0] - len(fehler)}/{n[0]} ok" + ("" if not fehler else " — " + "; ".join(fehler)))
    return 1 if fehler else 0


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(selbsttest())
    if "--ampel" in sys.argv:
        print(ampel()); sys.exit(0)
    if "--probe" in sys.argv:
        try:
            print(gemini_frei_json('Antworte NUR als JSON {"ok": true}', max_tokens=50), LETZTES_MODELL)
        except KiAussetzen as e:
            print("AUSSETZEN:", e); sys.exit(2)
        sys.exit(0)
    print(__doc__)
