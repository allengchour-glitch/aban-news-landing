#!/usr/bin/env python3
"""google_titel_2112.py — Shop-Zusatz «| LuxeStyle (CH)» aus den SEO-Titeln der Google-Produkte nehmen
(21.12.2026, Betreiber «mach mehr verkäufe»; Strang T des Google-Gratis-Plans, Bericht dropship/GOOGLE-TITEL-2112.md).

GEMESSEN 21.12. (Bulk-Export aller aktiven Produkte + 42 Merchant-Angebote): Der Google-Titel IST der SEO-Titel (App «Google & YouTube»,
Einstellung «Search engine product titles»; leer → Produkttitel), bei mehr als einer Variante + « » + Variantentitel. 89,4 % der Google-
Produkte (22'345 von 25'004) tragen « | LuxeStyle CH», weitere 641 « | LuxeStyle»/«– LuxeStyle»/«| LuxeStyle Schweiz». Google-Richtlinie
6324415: «Don't add … your company's name»; die Marke steht ohnehin im brand-Attribut. Bei Mehrvarianten-Angeboten steht die Marke MITTEN
im Titel (vor der Variante), im Schnitt 14,9 Zeichen. Web-SEO verliert nichts: das Theme hängt « – LuxeStyle» selbst an
(snippets/meta-tags.liquid: unless page_title contains shop.name).

REGEL (vorschlag): Zusatz am Ende weg (« | LuxeStyle», « | LuxeStyle CH», « | LuxeStyle Schweiz», « – LuxeStyle», ein kahles «|» am Ende,
halbe Marke «| LuxeSt» nur bei 70 Zeichen = Shopify-Kappung). Ist der Rest gekürzt (endet auf «…»/«...» oder ist ein abgeschnittener Produkt-
titel) → Produkttitel (über 70: seo_titel_grenze.kuerzen). Ein SEO-Titel OHNE Zusatz, der auf «…» endet, bekommt ebenfalls den Produkttitel.
Handgeschriebene SEO-Titel bleiben, nur der Zusatz fällt weg. ⚠️ Ist der neue SEO-Titel = Produkttitel, speichert Shopify null (gemessen
05.10.) — Rücklesen erwartet dann null, Google nimmt den Produkttitel (an 5 Angeboten belegt).

AUSNAHMEN: Tags pod/printful/selbst-gestalten · Sperrliste dropship/_seo_titel_einfrieren.tsv (pid<TAB>bis<TAB>grund) · Kontrollgruppe
sha1(pid) % 10 == 0 (~10 %; NICHT pid % 10 — alle Shopify-IDs sind ungerade) bis einschliesslich 19.01.2027 (Schlussmessung) · Produkte mit Google-Impressionen/Klicks in 90 T (dropship/_google_impr_90t_2112.txt) frühestens ab
28.12.2026 und nur mit «impressionen=ja» in der Freigabe · Ruhefrist: handgeschriebene SEO-Titel, deren title_tag jünger als 7 Tage ist.

SCHUTZ BEIM SCHREIBEN (SCHARF=1):
  · Freigabe dropship/google-titel-2112/frei.txt (Zeilen bis=JJJJ-MM-TT, deckel=N, impressionen=ja|nein). Fehlt/abgelaufen → nichts.
    Datei löschen = Stopp (wie beim GMC-Schaufenster).
  · Shop-Autopilot (Actions shop-autopilot.yml auf main, LIVE=1) füllt bei den 250 zuletzt geänderten aktiven Produkten LEERE SEO-Titel
    mit «clip(titel,57) | LuxeStyle» + Werbe-Beschreibung (WELCOME10). Gemessen 21.12. 16:00 UTC: die 250 reichen nur ~15 min zurück.
    Darum nur schreiben, wenn heute schon ein Autopilot-Lauf ABGESCHLOSSEN ist, keiner läuft und es vor 22:00 UTC ist (sonst Exit 10).
  · Tagesdeckel (Freigabe, DECKEL kann senken), Zähler dropship/google-titel-2112/stand.json.
  · Pakete à 25: live lesen, SEO-Titel und Titel müssen dem Export entsprechen (sonst überspringen — ein anderes Werkzeug war schneller),
    VOR jedem Schreiben eine Zeile in die Sicherung dropship/google-titel-2112/sicherung_JJJJMMTT.jsonl (fsync), productUpdate sendet
    seo{title, description} ZUSAMMEN (SEOInput ersetzt beide Felder, Falle «seo-teil»), Rücklesen aus der Antwort, Abbruch beim ersten
    Fehler im Paket (> 1 %), am Ende Stichprobe 20 frisch zurückgelesen. Ledger dropship/google-titel-2112/ledger.tsv.
  · Rückfall (Ledger-Produkt trägt den Zusatz wieder) kommt zuerst dran; hat der Autopilot die Meta-Beschreibung durch seinen Werbetext
    ersetzt, kommt die alte Beschreibung aus der Sicherung zurück.
  Reihenfolge: Rückfall → am ersten Schreibtag 1'000 zufällig (fester Startwert 2112) → danach Mehrvarianten, dann Einvarianten.

  python3 automation/google_titel_2112.py                  Trockenlauf (Zahlen, Beispiele)
  SCHARF=1 python3 automation/google_titel_2112.py         schreiben (Freigabe + Autopilot-Sperre + Deckel)
  SCHARF=1 python3 automation/google_titel_2112.py --probe 20   Probe: 15 handgeschriebene (bleiben nicht-null → für den Autopilot
                                                            unsichtbar, darum ohne Autopilot-Sperre) + 5 mit null-Ergebnis, Freigabe nötig
  python3 automation/google_titel_2112.py --pruefen        Wächter-Zeile «GOOGLE-TITEL: …» (liest nur, Export ≤ 6 h aus dem Cache)
  python3 automation/google_titel_2112.py --messen         Zahlen in den Bericht (Block zwischen den Messmarken)
  python3 automation/google_titel_2112.py --zurueck [--nur pid,pid] [--scharf]   alte SEO-Titel zurück, nur wo live noch unser Wert steht
                                                            (--nur: nur diese Produkte, z. B. Rückweg-Probe an 2 Produkten; ohne --nur ALLE)
  python3 automation/google_titel_2112.py --t0 [--scharf]  T0: die 5 mitten im Satz abgeschnittenen SEO-Titel der Ads-Produkte (21.12.)
  python3 automation/google_titel_2112.py --t0-zurueck [--scharf]
  python3 automation/google_titel_2112.py --selbsttest     Kanarienvögel + Gegenproben (kein Netz)
  python3 automation/google_titel_2112.py --mutation       Mutationsprobe: Kopie unter einem Wegwerf-Ordner, jede Mutation muss rot werden
Exit: 0 fertig (Deckel erreicht / nichts mehr offen) · 10 wartet (Autopilot, Uhrzeit) · 11 keine gültige Freigabe · 1 Fehler/Abbruch ·
      --pruefen: 0 ok, 2 Warnung, 3 unklar.
"""
import datetime as dt
import fcntl
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
from seo_titel_grenze import kuerzen, GRENZE, ohne_marke_frei  # noqa: E402  dieselbe Wortgrenzen-Kürzung wie seo_titel.mjs (70)

ORDNER = os.path.join(REPO, "dropship", "google-titel-2112")
LEDGER = os.path.join(ORDNER, "ledger.tsv")
STAND = os.path.join(ORDNER, "stand.json")
FREI = os.path.join(ORDNER, "frei.txt")
SPERRE = os.path.join(REPO, "dropship", "_seo_titel_einfrieren.tsv")
IMPR = os.path.join(REPO, "dropship", "_google_impr_90t_2112.txt")
T0_SICHERUNG = os.path.join(REPO, "dropship", "sicherung", "ads-titel-2112.json")
BERICHT = os.path.join(REPO, "dropship", "GOOGLE-TITEL-2112.md")
EXPORT = os.environ.get("GT_EXPORT", "/tmp/google_titel_2112_export.jsonl")
GOOGLE = "302872297857"
KONTROLLE_BIS = "2027-01-20"   # Plan T1 sagte 05.01., der Messplan vergleicht aber noch am 13.01./19.01. gegen sie
IMPR_AB = "2026-12-28"
RUHE_TAGE = 7
SCHLUSS_UTC = 22
PAKET = 25
REPO_GH = "allengchour-glitch/aban-news-landing"
POD = re.compile(r"^(pod|printful|selbst-gestalten)$", re.I)
# Schreib-Sperre IM Werkzeug (21.12.2026 gelernt: der Aufseher-Block startete um 16:29 einen zweiten SCHARF-Lauf, während der Handlauf
# von 16:18 noch schrieb — beide lasen denselben Stand, Welle 1 wurde 1'497 statt 1'000, stand.json verlor einen Lauf). Eigene Datei,
# NICHT die flock-Datei des Aufsehers (dessen fd 9 erbt der Kindprozess, dieselbe Datei würde sich selbst sperren).
SPERR_DATEI = os.environ.get("GT_SPERRE", "/tmp/lock_google_titel_2112_schreiben.lock")

# ── Regel ───────────────────────────────────────────────────────────────────────────────────────────────────
# Trenner PFLICHT («|» oder Leerzeichen + Gedankenstrich) und Ende-Anker: «LuxeStyle Geschenkkarte …» und «Kette – LuxeStyle Edition 2026»
# behalten ihre Marke im Namen, «Socken | 5 Paar | LuxeStyle CH» verliert nur das letzte Stück.
SUF = re.compile(r"(?:\s*\|\s*|\s+[–—-]\s*)LuxeStyle(?:\s+(?:CH|Schweiz))?\s*$")
KAHL = re.compile(r"\s*\|\s*$")                    # «Titel |» (5 Fälle am 21.12., 61–64 Zeichen)
HALB = re.compile(r"\s*\|\s*(?:L|Lu|Lux|Luxe|LuxeS|LuxeSt|LuxeSty|LuxeStyl|LuxeStyle C)\s*$")   # nur bei 70 Zeichen (Kappung)
ELL = re.compile(r"(?:…|\.\.\.)\s*$")
RAND = re.compile(r"[\s,;:–—\-·|]+$")
# Werbetext des Shop-Autopiloten (automation/shop_autopilot.mjs seoFor): «<Titel> – jetzt bei LuxeStyle Schweiz (…). … Code WELCOME10 für –10 %.»
AUTOPILOT_TEXT = re.compile(r"jetzt bei LuxeStyle Schweiz.*(?:WELCOME10|Gratis-Versand ab CHF)", re.S)


def norm(s):
    s = (s or "").lower().replace("ß", "ss")
    s = re.sub(r"[«»\"'’‚‘“”„]", "", s)
    s = re.sub(r"[·–—\-|,:;/()+&!?.…]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def zusatz_weg(seo):
    """→ (kern, hatte_zusatz). Zusatz am Ende weg (höchstens dreimal: «X | LuxeStyle | LuxeStyle CH»)."""
    kern, hatte = (seo or "").strip(), False
    for i in range(3):
        neu = SUF.sub("", kern)
        if neu == kern and i == 0 and len(kern) == GRENZE:
            neu = HALB.sub("", kern)
        if neu == kern:
            neu = KAHL.sub("", kern)
        if neu == kern:
            break
        kern, hatte = neu.rstrip(), True
    return kern.strip(), hatte


def vorschlag(titel, seo):
    """→ (neu, regel) oder (None, grund). neu == Produkttitel heisst: Shopify speichert null, Google nimmt den Produkttitel."""
    t = re.sub(r"\s+", " ", titel or "").strip()
    s = re.sub(r"\s+", " ", seo or "").strip()
    if not s:
        return None, "leer"
    kern, hatte = zusatz_weg(s)
    if not hatte and not ELL.search(s):
        return None, "ohne Zusatz"
    kern = RAND.sub("", kern).strip() if not ELL.search(kern) else kern
    roh = norm(ELL.sub("", kern))
    gekuerzt = bool(ELL.search(kern)) or (len(roh) >= 3 and norm(kern) != norm(t) and norm(t).startswith(roh) and len(roh) < len(norm(t)))
    if gekuerzt:
        if len(t) == GRENZE:
            # Produkttitel mit GENAU 70 Zeichen ist oft selbst gekappt («…Kalender, Was», «…Sommer Mi», gemessen 21.12.: 3 von 6) —
            # dann wäre der saubere «…»-SEO-Titel besser als der Produkttitel. Nicht raten: liegen lassen (von Hand).
            return None, "Produkttitel genau 70 (evtl. selbst gekappt)"
        neu = t if len(t) <= GRENZE else kuerzen(t, GRENZE)
        regel = "aus Produkttitel (Kern gekürzt)" if hatte else "aus Produkttitel (… ohne Zusatz)"
    else:
        neu, regel = kern, "Zusatz weg"
    if not neu or len(neu) < 8 or ELL.search(neu) or len(neu) > GRENZE:
        return None, "Ergebnis unbrauchbar"
    if neu == s:
        return None, "unverändert"
    return neu, regel


def pid_von(gid):
    return int(str(gid).rsplit("/", 1)[-1])


def kontrollgruppe(pid):
    """~10 % Kontrollgruppe über sha1(pid). NICHT «pid % 10 == 0»: alle Shopify-Produkt-IDs sind ungerade (gemessen 21.12.: 25'007 von
    25'007 Google-Produkten, Endziffern nur 1/3/5/7/9) — die Plan-Regel hätte eine LEERE Kontrollgruppe ergeben. sha1 → 2'521 (10,1 %)."""
    return int(hashlib.sha1(str(int(pid)).encode()).hexdigest()[:8], 16) % 10 == 0


def ausnahme(k, heute, sperre, impr, frei):
    """k: dict mit pid, tags, titel, neu, tt (updatedAt des title_tag). → Grund oder None (= Kandidat)."""
    if any(POD.match(x or "") for x in k.get("tags") or []):
        return "pod"
    bis = sperre.get(k["pid"])
    if bis and bis >= heute:
        return "gesperrt"
    if heute < KONTROLLE_BIS and kontrollgruppe(k["pid"]):
        return "kontrolle"
    if k["pid"] in impr and (heute < IMPR_AB or (frei or {}).get("impressionen") != "ja"):
        return "impressionen"
    if k["neu"] != k["titel"] and k.get("tt"):
        try:
            alter = (dt.datetime.strptime(heute, "%Y-%m-%d") - dt.datetime.strptime(k["tt"][:10], "%Y-%m-%d")).days
        except ValueError:
            alter = 99
        if alter < RUHE_TAGE:
            return "ruhefrist"
    return None


def reihenfolge(kand, rueckfall, erster_tag, seed=2112):
    """Rückfall zuerst; am ersten Schreibtag zufällig (fester Startwert), danach Mehrvarianten vor Einvarianten."""
    rk = sorted((k for k in kand if k["pid"] in rueckfall), key=lambda k: k["pid"])
    rest = sorted((k for k in kand if k["pid"] not in rueckfall), key=lambda k: k["pid"])
    if erster_tag:
        random.Random(seed).shuffle(rest)
    else:
        rest.sort(key=lambda k: (0 if k.get("nvar", 1) > 1 else 1, k["pid"]))
    return rk + rest


def bewerte_autopilot(runs, jetzt):
    """runs: Liste {status, conclusion, created_at} der Läufe von HEUTE (UTC). → (darf_schreiben, text). Rein, ohne Netz."""
    if jetzt.hour >= SCHLUSS_UTC:
        return False, f"nach {SCHLUSS_UTC}:00 UTC (der nächste Autopilot-Lauf käme zu nah)"
    if any(r.get("status") != "completed" for r in runs):
        return False, "Shop-Autopilot läuft gerade"
    fertig = [r for r in runs if r.get("status") == "completed"]
    if not fertig:
        return False, "Shop-Autopilot heute noch nicht gelaufen"
    return True, "Shop-Autopilot heute fertig um " + max(r.get("created_at", "")[11:16] for r in fertig) + " UTC"


def autopilot_heute(jetzt):
    heute = jetzt.strftime("%Y-%m-%d")
    if ohne_marke_frei():   # 29.12.2026: der Autopilot auf main setzt seit dem 21.12. keinen Zusatz mehr → die Sperre kostete nur Zeit (Rest 15'254)
        return True, "nicht nötig, der Autopilot auf main setzt keinen Zusatz mehr"
    try:
        p = subprocess.run(["gh", "api", f"repos/{REPO_GH}/actions/workflows/shop-autopilot.yml/runs?created=>={heute}&per_page=20",
                            "--jq", "[.workflow_runs[] | {status, conclusion, created_at}]"], capture_output=True, text=True, timeout=90)
    except Exception as e:  # gh fehlt / hängt → nicht schreiben
        return False, f"gh-Fehler ({type(e).__name__})"
    if p.returncode != 0:
        return False, "gh-Fehler: " + (p.stderr or p.stdout or "").strip()[:100]
    try:
        runs = json.loads(p.stdout or "[]")
    except ValueError:
        return False, "gh-Antwort unlesbar"
    return bewerte_autopilot([r for r in runs if (r.get("created_at") or "")[:10] == heute], jetzt)


def schreib_sperre(pfad=None):
    """→ offene Datei mit exklusivem flock (bis Prozessende halten) oder None, wenn schon ein Schreiblauf läuft."""
    fh = open(pfad or SPERR_DATEI, "a")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.close()
        return None
    return fh


def lies_freigabe(pfad, heute):
    """→ dict (bis, deckel, gesamt, impressionen) oder None, wenn die Datei fehlt, kein bis= hat oder abgelaufen ist.
    deckel = höchstens so viele je UTC-Tag; gesamt (optional) = höchstens so viele verschiedene Produkte insgesamt (Welle 1: 1000,
    danach erst nach der 24–48-h-Prüfung eine neue Freigabe ohne gesamt)."""
    try:
        roh = open(pfad, encoding="utf-8").read()
    except OSError:
        return None
    f = {}
    for z in roh.splitlines():
        z = z.split("#", 1)[0].strip()
        if "=" in z:
            k, v = z.split("=", 1)
            f[k.strip().lower()] = v.strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", f.get("bis", "")) or f["bis"] < heute:
        return None
    for schl in ("deckel", "gesamt"):
        try:
            f[schl] = max(0, int(f[schl])) if schl in f else (0 if schl == "deckel" else None)
        except ValueError:
            f[schl] = 0
    f["impressionen"] = f.get("impressionen", "nein").lower()
    return f


def antwort_ok(neu, titel, desc_soll, ret):
    """Rücklesen = Gleichheit. ret = product{title seo{title description}} aus der Mutation oder einer frischen Abfrage.
    null ist nur dann richtig, wenn der neue SEO-Titel = Produkttitel sein soll (Shopify speichert dann null)."""
    if not ret:
        return False
    st = (ret.get("seo") or {}).get("title")
    sd = (ret.get("seo") or {}).get("description")
    titel_ok = st == neu or (st is None and neu == (ret.get("title") or titel))
    return bool(titel_ok and (sd or "") == (desc_soll or ""))


def lies_sperre(pfad=SPERRE):
    out = {}
    try:
        for z in open(pfad, encoding="utf-8"):
            if z.startswith("#") or not z.strip():
                continue
            teile = z.rstrip("\n").split("\t")
            if len(teile) >= 2 and teile[0].strip().isdigit():
                out[int(teile[0])] = teile[1].strip()
    except OSError:
        pass
    return out


def lies_impr(pfad=IMPR):
    out = set()
    try:
        for z in open(pfad, encoding="utf-8"):
            z = z.split("#", 1)[0].strip().split("\t")[0]
            if z.isdigit():
                out.add(int(z))
    except OSError:
        pass
    return out


def lies_ledger():
    """→ {pid: (zeit, seo_alt, seo_neu, status)} — letzte Zeile je pid."""
    out = {}
    try:
        for z in open(LEDGER, encoding="utf-8"):
            t = z.rstrip("\n").split("\t")
            if len(t) >= 6 and t[1].isdigit():
                out[int(t[1])] = (t[0], t[2], t[3], t[5])
    except OSError:
        pass
    return out


def lies_sicherung(ordner=None):
    """→ {pid: erste Sicherungszeile} (die erste = Zustand vor T1, auch wenn später ein Rückfall gesichert wurde).
    ordner nur für den Selbsttest (sonst ORDNER)."""
    ordner = ordner or ORDNER
    out = {}
    try:
        namen = sorted(n for n in os.listdir(ordner) if n.startswith("sicherung_") and n.endswith(".jsonl"))
    except OSError:
        namen = []
    for n in namen:
        for z in open(os.path.join(ordner, n), encoding="utf-8"):
            try:
                d = json.loads(z)
            except ValueError:
                continue
            out.setdefault(int(d["pid"]), d)
    return out


def heute_im_ledger(heute, pfad=None):
    """Zahl der heute geschriebenen Zeilen («ok»). stand.json wird erst am Laufende geschrieben, ein Container-Neustart löschte den Zähler."""
    try:
        return sum(1 for z in open(pfad or LEDGER, encoding="utf-8") if z.startswith(heute) and z.rstrip("\n").split("\t")[5:6] == ["ok"])
    except OSError:
        return 0


def letzter_nachlauf(stand, pfad=None):
    """Jüngerer Zeitpunkt aus stand.json und Ledger (bis 29.12.2026 stand hier der 22.12., obwohl täglich geschrieben wurde)."""
    try:
        l = max((z[:20] for z in open(pfad or LEDGER, encoding="utf-8") if z[:2] == "20"), default="")
    except OSError:
        l = ""
    return max((stand.get("letzter_lauf") or {}).get("zeit") or "", l) or None


def lies_stand():
    try:
        return json.load(open(STAND, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def schreib_stand(s):
    os.makedirs(ORDNER, exist_ok=True)
    tmp = STAND + ".teil"
    json.dump(s, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, STAND)


# ── Varianten (T2-Kennzahl im Wächter, nur zählen) — dieselben Klassen wie die Messung vom 21.12. (titel_messen.py) ──────────────────
EN_WORT = {"black", "white", "red", "blue", "green", "yellow", "pink", "purple", "grey", "gray", "brown", "orange", "gold", "silver",
           "color", "colour", "style", "type", "size", "free", "picture", "set", "of", "for", "or", "steel", "belt", "strap", "rose",
           "light", "dark", "dog", "cat", "pet", "love", "box", "neutral", "brush", "bag", "socket", "packaging", "english", "kid",
           "dad", "mom", "raw", "velvet", "beige", "moonlight", "sunset", "plate", "cone", "pine", "paket", "packs", "pcs", "piece",
           "pieces", "pair", "pairs", "with", "and", "without", "small", "large", "medium", "big", "long", "short"}
DEUTSCH_GLEICH = {"gold", "orange", "beige", "set", "box", "pink", "rose", "paket", "pine"}
EN_PHRASE = re.compile(r"(?i)\bset of\b|\bas (?:picture|shown)\b|\bone size\b|\bfree size\b|\bdefault title\b")
EN_MUSTER = re.compile(r"(?i)^(?:set\d+|\d+(?:pcs|pc|cps|pieces|pairs?|packs?)|size\d+|\d{1,2}(?:to|or)\d{1,2}y?|\d+colou?rs?)$")
WEISS = re.compile(r"(?i)^(?:\d+(?:[.,]\d+)?(?:mm|cm|m|ml|l|g|kg|gb|tb|mah|w|v|a|hz|zoll|inch|x|er|°c)?"
                   r"|\d+(?:[.,]\d+)?(?:mm|cm|m)?(?:x\d+(?:[.,]\d+)?(?:mm|cm|m)?)+|\d?x{0,4}[sl]|\d+xl|xs|xxs|[2-5]g|usb-?c|type-?c"
                   r"|(?:us|eu|uk)\d{1,2}(?:[.,]5)?w?)$")
CODE = [re.compile(r"^[A-Z]{2,}\d{2,}[A-Za-z0-9]*$"), re.compile(r"^[A-Z]\d{3,}[A-Za-z0-9]*$"),
        re.compile(r"^\d+[A-Za-z]{3,}-[A-Za-z0-9]+$"), re.compile(r"^[A-Za-z]{2,}\d{3,}[A-Za-z]+\d*$")]
TOK = re.compile(r"[A-Za-zÄÖÜäöü0-9][A-Za-zÄÖÜäöü0-9.,'’°-]*")


def varianten_klassen(v):
    """→ Teilmenge von {'EN','CODE'} für einen Variantentitel. Grob (Untergrenze), nur für die Wächter-Kennzahl."""
    out = set()
    if EN_PHRASE.search(v or ""):
        out.add("EN")
    for roh in TOK.findall((v or "").replace("’", "'")):
        t = roh.strip(".,-")
        if not t:
            continue
        for teil in t.split("-"):
            k = teil.lower()
            if (k in EN_WORT and k not in DEUTSCH_GLEICH) or EN_MUSTER.match(k):
                out.add("EN")
        if WEISS.match(t):
            continue
        if any(rx.match(x) for x in [t] + t.split("-") for rx in CODE if x and not WEISS.match(x)):
            out.add("CODE")
    return out


# ── Shopify ─────────────────────────────────────────────────────────────────────────────────────────────────
BULK_Q = ('{ products(query: "status:active AND publication_ids:%s") { edges { node { id title createdAt tags seo { title description } '
          'tt: metafield(namespace: "global", key: "title_tag") { updatedAt } variants { edges { node { id title } } } } } } }') % GOOGLE


def _gql():
    from kaufwille_zeile import gql   # Eimer-Etikette (nachlauf) steckt im Helfer
    return gql


def export(max_alter_s=0):
    """Bulk-Export der aktiven Google-Produkte nach EXPORT (atomar über bulk_laden). max_alter_s > 0: Cache nutzen, wenn jünger."""
    if max_alter_s and os.path.exists(EXPORT) and time.time() - os.path.getmtime(EXPORT) < max_alter_s:
        return EXPORT
    from bulk_laden import bulk_laden
    gql = _gql()
    for _ in range(40):
        m = gql("mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}", {"q": BULK_Q})
        ue = m["bulkOperationRunQuery"]["userErrors"]
        if not ue:
            break
        if re.search(r"(?i)in progress|already|bereits", str(ue)):
            time.sleep(30)
            continue
        raise RuntimeError(f"Bulk-Start: {ue}")
    else:
        raise RuntimeError("Bulk: andere Abfrage läuft seit 20 min")
    bid = m["bulkOperationRunQuery"]["bulkOperation"]["id"]
    t0 = time.time()
    while time.time() - t0 < 1800:
        time.sleep(10)
        b = gql("query($i:ID!){node(id:$i){... on BulkOperation{status objectCount url errorCode}}}", {"i": bid})["node"]
        if b["status"] == "COMPLETED":
            if not b.get("url"):
                raise RuntimeError("Bulk: leer (0 Objekte) — unplausibel")
            if not bulk_laden(b["url"], EXPORT):
                raise RuntimeError("Bulk-Download abgelehnt (Grund in der Zeile davor)")
            return EXPORT
        if b["status"] in ("FAILED", "CANCELED", "EXPIRED"):
            raise RuntimeError(f"Bulk {b['status']} {b.get('errorCode')}")
    raise RuntimeError("Bulk: Zeitüberschreitung 30 min")


def lade_export(pfad):
    """→ {pid: {pid, gid, titel, seo, desc, tags, tt, created, nvar, varianten[]}}"""
    prod = {}
    for z in open(pfad, encoding="utf-8"):
        d = json.loads(z)
        if "__parentId" in d:
            p = prod.get(pid_von(d["__parentId"]))
            if p is not None:
                p["varianten"].append(d.get("title") or "")
            continue
        pid = pid_von(d["id"])
        prod[pid] = {"pid": pid, "gid": d["id"], "titel": d.get("title") or "", "seo": (d.get("seo") or {}).get("title"),
                     "desc": (d.get("seo") or {}).get("description"), "tags": d.get("tags") or [],
                     "tt": ((d.get("tt") or {}).get("updatedAt")), "created": d.get("createdAt") or "", "varianten": []}
    for p in prod.values():
        p["nvar"] = len(p["varianten"]) or 1
    return prod


def klassifiziere(prod, heute, sperre, impr, frei, zurueckgenommen=frozenset()):
    """→ (kandidaten, ausgenommen{grund: [k]}, ohne{grund: n}). zurueckgenommen = pids, deren letzte Ledger-Zeile «zurueck» ist
    (Rückweg von Hand) — sonst würde der nächste Lauf den Rückweg wieder rückgängig machen."""
    kand, aus, ohne = [], {}, {}
    for p in prod.values():
        neu, regel = vorschlag(p["titel"], p["seo"])
        if neu is None:
            ohne[regel] = ohne.get(regel, 0) + 1
            continue
        k = dict(p, neu=neu, regel=regel)
        g = "zurueckgenommen" if p["pid"] in zurueckgenommen else ausnahme(k, heute, sperre, impr, frei)
        if g:
            aus.setdefault(g, []).append(k)
        else:
            kand.append(k)
    return kand, aus, ohne


LIVE_Q = """query($ids:[ID!]!){nodes(ids:$ids){... on Product{id title status tags seo{title description}
  g:publishedOnPublication(publicationId:"gid://shopify/Publication/%s")}}}""" % GOOGLE
MUT = "mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id title seo{title description}} userErrors{field message}}}"


def lies_live(gids):
    gql = _gql()
    return {n["id"]: n for n in (gql(LIVE_Q, {"ids": gids})["nodes"] or []) if n}


def _sicherung_schreiben(fh, zeile):
    fh.write(json.dumps(zeile, ensure_ascii=False) + "\n")
    fh.flush()
    os.fsync(fh.fileno())


def schreibe(reihe, deckel, zeit, sicherung_alt, nur=None):
    """Schreibt bis `deckel` Produkte aus `reihe`. → (ok, fehler, uebersprungen{grund:n}, geschriebene_pids)"""
    gql = _gql()
    os.makedirs(ORDNER, exist_ok=True)
    heute = zeit[:10].replace("-", "")
    sich = open(os.path.join(ORDNER, f"sicherung_{heute}.jsonl"), "a", encoding="utf-8")
    led = open(LEDGER, "a", encoding="utf-8")
    ok = fehler = 0
    weg, pids = {}, []
    for i in range(0, len(reihe), PAKET):
        if ok >= deckel:
            break
        paket = reihe[i:i + PAKET]
        live = lies_live([k["gid"] for k in paket])
        fehler_paket = 0
        for k in paket:
            if ok >= deckel:
                break
            L = live.get(k["gid"])
            grund = None
            if not L or L.get("status") != "ACTIVE" or not L.get("g"):
                grund = "nicht mehr aktiv/Google"
            elif (L["seo"] or {}).get("title") != k["seo"] or (L.get("title") or "") != k["titel"]:
                grund = "seit Export geändert"
            elif any(POD.match(x or "") for x in L.get("tags") or []):
                grund = "pod"
            if grund:
                weg[grund] = weg.get(grund, 0) + 1
                continue
            neu, regel = vorschlag(L["title"], (L["seo"] or {}).get("title"))
            if neu is None:
                weg["Regel live: " + regel] = weg.get("Regel live: " + regel, 0) + 1
                continue
            desc = (L["seo"] or {}).get("description") or ""
            alt_desc = (sicherung_alt.get(k["pid"]) or {}).get("seo_text") or ""
            desc_soll = desc
            if k.get("rueckfall") and AUTOPILOT_TEXT.search(desc) and alt_desc and not AUTOPILOT_TEXT.search(alt_desc):
                desc_soll = alt_desc          # Werbetext des Autopiloten raus, alte Beschreibung zurück
            _sicherung_schreiben(sich, {"zeit": zeit, "pid": k["pid"], "titel": L["title"], "seo_titel": (L["seo"] or {}).get("title"),
                                        "seo_text": (L["seo"] or {}).get("description"), "neu": neu, "regel": regel,
                                        "rueckfall": bool(k.get("rueckfall"))})
            try:
                r = gql(MUT, {"p": {"id": k["gid"], "seo": {"title": neu, "description": desc_soll}}})["productUpdate"]
            except RuntimeError as e:
                r = {"userErrors": [{"message": str(e)[:120]}], "product": None}
            gut = not r.get("userErrors") and antwort_ok(neu, L["title"], desc_soll, r.get("product"))
            led.write("\t".join([zeit, str(k["pid"]), (L["seo"] or {}).get("title") or "", neu, regel,
                                 "ok" if gut else f"FEHLER {json.dumps(r.get('userErrors'), ensure_ascii=False)[:80]} live={((r.get('product') or {}).get('seo') or {}).get('title')!r}",
                                 "rueckfall" if k.get("rueckfall") else ""]) + "\n")
            led.flush()
            if gut:
                ok += 1
                pids.append(k["pid"])
            else:
                fehler += 1
                fehler_paket += 1
                print(f"   ⚠️ {k['pid']}: {r.get('userErrors')} live {((r.get('product') or {}).get('seo') or {})!r}", flush=True)
            time.sleep(0.15)
        if fehler_paket:
            print(f"ABBRUCH: Fehler im Paket {i // PAKET + 1} ({fehler_paket} von {len(paket)} > 1 %)", flush=True)
            break
        if (i // PAKET) % 8 == 0:
            print(f"   … {ok} geschrieben, {fehler} Fehler, übersprungen {sum(weg.values())}", flush=True)
    sich.close()
    led.close()
    return ok, fehler, weg, pids


def stichprobe(pids, n=20):
    """Frisch zurücklesen (nicht die Mutationsantwort): stimmt der Live-Wert mit dem Ledger?"""
    if not pids:
        return 0, 0
    led = lies_ledger()
    zufall = random.Random(int(time.time())).sample(pids, min(n, len(pids)))
    live = lies_live([f"gid://shopify/Product/{p}" for p in zufall])
    gut = 0
    for p in zufall:
        L = live.get(f"gid://shopify/Product/{p}")
        neu = led.get(p, ("", "", "", ""))[2]
        st = ((L or {}).get("seo") or {}).get("title")
        gut += bool(L) and (st == neu or (st is None and neu == L.get("title")))
    return gut, len(zufall)


# ── T0: fünf abgeschnittene SEO-Titel der Ads-Produkte (21.12.) ─────────────────────────────────────────────────
T0 = [  # (pid, SEO-Titel vorher (live 21.12. 16:05 UTC, abgeschnitten seit 18.12. 16:22), neu, Beleg)
    ("16592643817863", "Rizinusöl-Wickel wiederverwendbar für Bauch und Nacken, Stoff mit",
     "Rizinusöl-Wickel Schweiz: Bauch & Nacken | LuxeStyle",
     "bester gemessener Titel (Journal 21.12.: 238 Impr./17 Klicks, 7,1 %), einziger organischer Verkäufer → gesperrt bis 18.01.2027"),
    ("15499700142465", "Qi2 Ladestation 3-in-1 magnetisch für Smartphone, Kopfhörer und",
     "Qi2-Ladestation 3-in-1 magnetisch für Handy, Kopfhörer und Smartwatch",
     "Text: «Qi2-zertifizierte Ladestation … Smartphones, Kopfhörern und Smartwatches»"),
    ("15497421062529", "Kubanische Gliederkette mit Zirkonia-Schmetterlingen, Armband oder",
     "Kubanische Gliederkette mit Zirkonia-Schmetterlingen, Armband & Kette",
     "Text: «Verfügbar als Armband (7 oder 8 Zoll) oder Halskette (16–24 Zoll)»"),
    ("16603690762631", "Fusskette doppellagig aus Edelstahl, goldfarben, 24 cm mit 5 cm",
     "Fusskette doppellagig aus Edelstahl, goldfarben, 24–29 cm",
     "Text: «24 cm lang … 5 cm lange Verlängerung»; gender = unisex → ohne «Damen» (Plan-Vorschlag)"),
    ("15525493113217", "Silikonform Buchstaben und Zahlen für Epoxidharz, Set mit 10",
     "Silikonform Buchstaben und Zahlen für Epoxidharz, mit Schlüsselringen",
     "Text: «Im Set sind eine Silikonform, 10 Pipetten …, 10 Schlüsselringe und 100 Schraubösen»"),
]
T0_SPERRE = [("16592643817863", "2027-01-18", "T0 21.12.2026: bester gemessener Titel, einziger organischer Verkäufer — 28 T nicht anfassen")]


def t0(scharf, zurueck=False):
    gql = _gql()
    q = "query($id:ID!){product(id:$id){id title seo{title description}}}"
    if zurueck:
        s = json.load(open(T0_SICHERUNG, encoding="utf-8"))
        for e in s["produkte"]:
            L = gql(q, {"id": e["id"]})["product"]
            neu = next(n for p, _, n, _ in T0 if f"gid://shopify/Product/{p}" == e["id"])
            if (L["seo"]["title"] or "") != neu:
                print(f"  {e['id']}: live {L['seo']['title']!r} ≠ unser Wert → nicht zurück")
                continue
            print(f"  {e['id']}: {neu!r} → {e['seo']['title']!r}" + ("" if scharf else " (trocken)"))
            if scharf:
                r = gql(MUT, {"p": {"id": e["id"], "seo": {"title": e["seo"]["title"] or "", "description": L["seo"]["description"] or ""}}})
                print("    ", r["productUpdate"]["userErrors"] or "ok")
        return 0
    vorher, fehler = [], 0
    for pid, alt, neu, beleg in T0:
        L = gql(q, {"id": f"gid://shopify/Product/{pid}"})["product"]
        st = L["seo"]["title"]
        print(f"== {pid} {L['title']}\n   alt {st!r}\n   neu {neu!r} ({len(neu)}) — {beleg}")
        if len(neu) > GRENZE or neu == L["title"]:
            print("   ⛔ neu > 70 oder = Produkttitel (würde null) — übersprungen"); fehler += 1; continue
        if st == neu:
            print("   schon gesetzt"); continue
        if st != alt:
            print("   ⛔ live ≠ erwarteter Altwert (jemand war schneller) — übersprungen"); fehler += 1; continue
        vorher.append({"id": L["id"], "title": L["title"], "seo": L["seo"]})
        if not scharf:
            continue
        os.makedirs(os.path.dirname(T0_SICHERUNG), exist_ok=True)
        if not os.path.exists(T0_SICHERUNG):
            json.dump({"gelesen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "produkte": []}, open(T0_SICHERUNG, "w"), ensure_ascii=False)
        s = json.load(open(T0_SICHERUNG, encoding="utf-8"))
        if not any(e["id"] == L["id"] for e in s["produkte"]):
            s["produkte"].append({"id": L["id"], "title": L["title"], "seo": L["seo"]})
            json.dump(s, open(T0_SICHERUNG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        r = gql(MUT, {"p": {"id": L["id"], "seo": {"title": neu, "description": L["seo"]["description"] or ""}}})["productUpdate"]
        R = gql(q, {"id": L["id"]})["product"]
        gut = not r["userErrors"] and R["seo"]["title"] == neu and (R["seo"]["description"] or "") == (L["seo"]["description"] or "")
        print("   zurückgelesen:", "OK (gleich)" if gut else f"ABWEICHUNG {r['userErrors']} {R['seo']!r}")
        fehler += not gut
    if scharf:
        sperre = lies_sperre()
        neu_zeilen = [z for z in T0_SPERRE if int(z[0]) not in sperre]
        if neu_zeilen:
            kopf = not os.path.exists(SPERRE)
            with open(SPERRE, "a", encoding="utf-8") as f:
                if kopf:
                    f.write("# pid\tbis (JJJJ-MM-TT, einschliesslich)\tgrund — SEO-Titel dieser Produkte fasst kein Massen-Werkzeug an "
                            "(automation/google_titel_2112.py liest die Datei)\n")
                for z in neu_zeilen:
                    f.write("\t".join(z) + "\n")
            print(f"Sperrliste: {len(neu_zeilen)} Zeile(n) → {os.path.relpath(SPERRE, REPO)}")
    print(f"T0 {'SCHARF' if scharf else 'TROCKEN'}: {len(vorher)} zu ändern, {fehler} Fehler")
    return 1 if fehler else 0


# ── Läufe ───────────────────────────────────────────────────────────────────────────────────────────────────
def zeile_zaehlen(kand, aus, ohne, prod):
    z = {g: len(v) for g, v in aus.items()}
    nullfall = sum(1 for k in kand if k["neu"] == k["titel"])
    return (f"{len(prod)} Google-Produkte · Kandidaten {len(kand)} (davon null-Ergebnis {nullfall}, handgeschrieben {len(kand) - nullfall}) · "
            f"ausgenommen " + ", ".join(f"{g} {n}" for g, n in sorted(z.items())) +
            f" · ohne Zusatz/leer {ohne.get('ohne Zusatz', 0) + ohne.get('leer', 0)}")


def lauf(scharf, probe=0):
    jetzt = dt.datetime.utcnow()
    heute = jetzt.strftime("%Y-%m-%d")
    zeit = jetzt.strftime("%Y-%m-%dT%H:%M:%SZ")
    frei = lies_freigabe(FREI, heute)
    sperre = None
    if scharf:
        sperre = schreib_sperre()
        if sperre is None:
            print("LÄUFT SCHON: ein anderer SCHARF-Lauf hält die Schreib-Sperre — nichts geschrieben")
            return 12
        if not frei:
            print(f"KEINE FREIGABE: {os.path.relpath(FREI, REPO)} fehlt, ohne bis= oder abgelaufen — nichts geschrieben")
            return 11
        if not probe:
            darf, text = autopilot_heute(jetzt)
            if not darf:
                print(f"WARTET: {text} — nichts geschrieben (nächster Versuch in einer Stunde)")
                return 10
            print("Autopilot-Sperre:", text)
    stand = lies_stand()
    if stand.get("datum") != heute:
        stand.update({"datum": heute, "geschrieben": 0})
    stand["geschrieben"] = max(stand.get("geschrieben", 0), heute_im_ledger(heute))   # ein abgebrochener Lauf schreibt stand.json nicht mehr
    deckel = (frei or {}).get("deckel", 0)
    if os.environ.get("DECKEL", "").isdigit():
        deckel = min(deckel, int(os.environ["DECKEL"])) if scharf else int(os.environ["DECKEL"])
    rest = max(0, deckel - stand.get("geschrieben", 0))
    gesamt_rest = None
    if (frei or {}).get("gesamt") is not None:
        schon = sum(1 for v in lies_ledger().values() if v[3] == "ok")
        gesamt_rest = max(0, frei["gesamt"] - schon)
        if not gesamt_rest:
            print(f"Freigabe-Gesamtzahl {frei['gesamt']} erreicht ({schon} Produkte bearbeitet) — nur noch Rückfall-Reparatur, Neues erst mit neuer Freigabe")
    if scharf and rest <= 0 and not probe:
        print(f"FERTIG: Tagesdeckel {deckel} erreicht ({stand.get('geschrieben')} heute)")
        return 0
    try:
        pfad = export(max_alter_s=0 if scharf else 6 * 3600)
        prod = lade_export(pfad)
    except Exception as e:
        print(f"ABBRUCH: Export ({str(e)[:140]})")
        return 1
    if len(prod) < 15000:
        print(f"ABBRUCH: Export unplausibel klein ({len(prod)} Google-Produkte, erwartet ~25'000)")
        return 1
    led = lies_ledger()
    kand, aus, ohne = klassifiziere(prod, heute, lies_sperre(), lies_impr(), frei, {p for p, v in led.items() if v[3] == "zurueck"})
    rueckfall = {k["pid"] for k in kand if led.get(k["pid"], ("", "", "", ""))[3] == "ok"}
    for k in kand:
        k["rueckfall"] = k["pid"] in rueckfall
    erster = not stand.get("tage") or stand["tage"][0] == heute
    reihe = reihenfolge(kand, rueckfall, erster)
    if gesamt_rest is not None and not probe:   # Rückfall zählt nicht gegen die Gesamtzahl (dieselben Produkte), Neues höchstens gesamt_rest
        reihe = [k for k in reihe if k["rueckfall"]] + [k for k in reihe if not k["rueckfall"]][:gesamt_rest]
    print(f"START {zeit} {'SCHARF' if scharf else 'TROCKEN'}: " + zeile_zaehlen(kand, aus, ohne, prod) +
          f" · Rückfall {len(rueckfall)} · Deckel {deckel} (heute schon {stand.get('geschrieben', 0)})", flush=True)
    regeln = {}
    for k in kand:
        regeln[k["regel"]] = regeln.get(k["regel"], 0) + 1
    print("   Regeln: " + ", ".join(f"{r} {n}" for r, n in sorted(regeln.items())))
    if probe:
        hand = [k for k in reihe if k["neu"] != k["titel"] and not k["rueckfall"]]
        null = [k for k in reihe if k["neu"] == k["titel"] and not k["rueckfall"]]
        z = random.Random(2112)
        reihe = z.sample(hand, min(len(hand), probe - probe // 4)) + z.sample(null, min(len(null), probe // 4))
        rest = len(reihe)
        print(f"   PROBE: {len(reihe)} Produkte ({probe - probe // 4} handgeschrieben → bleiben nicht-null, {probe // 4} null-Ergebnis)")
    for k in reihe[:12]:
        print(f"   {k['pid']} [{k['regel']}{', Rückfall' if k['rueckfall'] else ''}] {k['seo']!r}\n      → {k['neu']!r}" +
              (" (= Produkttitel → null)" if k["neu"] == k["titel"] else ""))
    if not scharf:
        print(f"FERTIG (trocken): {len(kand)} Kandidaten, davon heute erlaubt {min(rest, len(reihe)) if frei else 0}"
              + ("" if frei else " (keine gültige Freigabe)"))
        return 0
    ok, fehler, weg, pids = schreibe(reihe, rest, zeit, lies_sicherung())
    stand["geschrieben"] = stand.get("geschrieben", 0) + ok
    stand.setdefault("tage", [])
    if ok and heute not in stand["tage"]:
        stand["tage"].append(heute)
    stand["letzter_lauf"] = {"zeit": zeit, "ok": ok, "fehler": fehler, "uebersprungen": weg, "probe": probe}
    stand["offen_nach_lauf"] = max(0, len(kand) - ok)
    if not probe and stand["offen_nach_lauf"] == 0 and not stand.get("durch"):
        stand["durch"] = heute      # alle Wellen durch: ab jetzt meldet der Wächter auch unbearbeitete Neuware > 48 h
    schreib_stand(stand)
    gut, n = stichprobe(pids)
    try:
        from eimer_etikette import bilanz
        eimer = " · " + bilanz()
    except Exception:
        eimer = ""
    print(f"FERTIG {time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())}: {ok} geschrieben (Rücklesen gleich), {fehler} Fehler, "
          f"übersprungen {json.dumps(weg, ensure_ascii=False)} · Stichprobe frisch zurückgelesen {gut}/{n}{eimer}")
    if fehler or gut < n:
        return 1
    return 0


def rueckweg_ids(sich, led, nur=None):
    """→ pids für den Rückweg: in der Sicherung UND letzte Ledger-Zeile «ok». nur (--nur) = Menge von pids, sonst alle.
    (21.12.2026, Prüfer: ohne --nur gab es nur «alles zurück» — die Rückweg-Probe an 2 Produkten war nicht möglich.)"""
    return [p for p in sich if led.get(p, ("", "", "", ""))[3] == "ok" and (nur is None or p in nur)]


def zurueck(scharf, nur=None):
    sperre = schreib_sperre() if scharf else None
    if scharf and sperre is None:
        print("LÄUFT SCHON: ein anderer SCHARF-Lauf hält die Schreib-Sperre — Rückweg später")
        return 12
    sich = lies_sicherung()
    led = lies_ledger()
    gql = _gql()
    ids = rueckweg_ids(sich, led, nur)
    if nur is not None and len(ids) != len(nur):
        print(f"   --nur: {sorted(set(nur) - set(ids))} nicht mit Ledger «ok» in der Sicherung (nie bearbeitet oder schon zurück) — übersprungen")
    zur = nicht = 0
    for i in range(0, len(ids), PAKET):
        live = lies_live([f"gid://shopify/Product/{p}" for p in ids[i:i + PAKET]])
        for p in ids[i:i + PAKET]:
            L = live.get(f"gid://shopify/Product/{p}")
            neu = led[p][2]
            st = ((L or {}).get("seo") or {}).get("title")
            if not L or not (st == neu or (st is None and neu == L.get("title"))):
                nicht += 1
                continue
            alt = sich[p].get("seo_titel") or ""
            zur += 1
            if scharf:
                desc_live = (L["seo"] or {}).get("description") or ""
                r = gql(MUT, {"p": {"id": L["id"], "seo": {"title": alt, "description": desc_live}}})["productUpdate"]
                # antwort_ok statt Textvergleich: alt = Produkttitel speichert Shopify als null (wäre sonst «FEHLER Rückweg»), und die
                # Beschreibung muss unverändert zurückkommen (SEOInput ersetzt beide Felder)
                gut = not r["userErrors"] and antwort_ok(alt, L.get("title") or "", desc_live, r.get("product"))
                if not gut:
                    print(f"   ⚠️ {p}: {r['userErrors']}")
                with open(LEDGER, "a", encoding="utf-8") as fl:   # «zurueck» = nie wieder automatisch anfassen (klassifiziere)
                    fl.write("\t".join([time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), str(p), st or "", alt, "Rückweg",
                                         "zurueck" if gut else "FEHLER Rückweg", ""]) + "\n")
                time.sleep(0.15)
    print(f"ZURÜCK {'SCHARF' if scharf else 'TROCKEN'}: {zur} zurück, {nicht} nicht (live nicht mehr unser Wert)")
    return 0


def warnungen(rueck_n, letzter, jetzt, durch, offen_alt_n):
    """Rein: Warngründe des Wächters. Einzelne Rückfälle sind Alltag (der Autopilot füllt leere SEO-Titel der zuletzt geänderten Produkte,
    der Nachlauf repariert sie nach dem Autopilot-Lauf samt Beschreibung) — ⚠️ nur, wenn der Nachlauf > 26 h nicht lief oder > 50 betroffen
    sind; Neuware > 48 h unbearbeitet erst nach Abschluss der Wellen (stand.durch) und ab 51."""
    g = []
    lauf_alt = (letzter or "") < (jetzt - dt.timedelta(hours=26)).strftime("%Y-%m-%dT%H:%M:%SZ")
    if rueck_n and (lauf_alt or rueck_n > 50):
        g.append(f"Rückfall {rueck_n} (Ledger-Produkte tragen den Zusatz nach > 24 h wieder; letzter Nachlauf {(letzter or 'nie')[:16]})")
    if durch and offen_alt_n > 50:
        g.append(f"{offen_alt_n} Google-Produkte älter als 48 h mit Zusatz, nie bearbeitet (Nachlauf hält nicht Schritt)")
    return g


def pruefen(nur_zahlen=False, frisch=False):
    """Wächter (liest nur). Zusatz im Google-Kanal je Klasse, Rückfall, Rest, Varianten Code/EN. frisch=True: neuer Export statt Cache."""
    jetzt = dt.datetime.utcnow()
    heute = jetzt.strftime("%Y-%m-%d")
    try:
        try:
            pfad = export(max_alter_s=0 if frisch else 6 * 3600)
        except Exception:
            # Bulk belegt/gestört: ein Export bis 30 h genügt für den Wächter (die Zeile nennt sein Alter), sonst «unklar»
            if frisch or not os.path.exists(EXPORT) or time.time() - os.path.getmtime(EXPORT) > 30 * 3600:
                raise
            pfad = EXPORT
        prod = lade_export(pfad)
        if len(prod) < 15000:
            raise RuntimeError(f"Export unplausibel klein ({len(prod)})")
    except Exception as e:
        print(f"GOOGLE-TITEL: unklar ({str(e)[:120]})")
        return 3, {}
    led = lies_ledger()
    frei = lies_freigabe(FREI, heute)
    kand, aus, ohne = klassifiziere(prod, heute, lies_sperre(), lies_impr(), frei, {p for p, v in led.items() if v[3] == "zurueck"})
    alle_mit = len(kand) + sum(len(v) for v in aus.values())
    grenze = (jetzt - dt.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    rueck = [k for k in kand if led.get(k["pid"], ("", "", "", ""))[3] == "ok" and led[k["pid"]][0] < grenze]
    alt48 = (jetzt - dt.timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%SZ")
    offen_alt = [k for k in kand if k["created"] < alt48 and k["pid"] not in led]
    var_off = var_bef = 0
    for p in prod.values():
        if p["nvar"] > 1:
            for v in p["varianten"]:
                var_off += 1
                var_bef += bool(varianten_klassen(v))
    stand = lies_stand()
    a = {g: len(v) for g, v in aus.items()}
    z = {"export": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime(os.path.getmtime(pfad))), "google": len(prod), "mit_zusatz": alle_mit,
         "offen": len(kand), "ausgenommen": a, "rueckfall": len(rueck), "offen_aelter_48h": len(offen_alt),
         "varianten_angebote": var_off, "varianten_code_en": var_bef, "geschrieben_gesamt": sum(1 for v in led.values() if v[3] == "ok")}
    if nur_zahlen:
        return 0, z
    text = (f"Zusatz im Google-Kanal {alle_mit} (offen {len(kand)}, Kontrollgruppe {a.get('kontrolle', 0)}, Ruhefrist {a.get('ruhefrist', 0)}, "
            f"gesperrt {a.get('gesperrt', 0)}, Impressionen {a.get('impressionen', 0)}, POD {a.get('pod', 0)}) · Rückfall {len(rueck)} · "
            f"bearbeitet {z['geschrieben_gesamt']} · Varianten Code/EN {var_bef} von {var_off} Angeboten · Export {z['export']}")
    warn = []
    letzter = letzter_nachlauf(stand)
    for grund in warnungen(len(rueck), letzter, jetzt, bool(stand.get("durch")), len(offen_alt)):
        warn.append(grund + (f" (z. B. {rueck[0]['pid']} {rueck[0]['seo']!r})" if grund.startswith("Rückfall") else ""))
    if warn:
        print("⚠️ GOOGLE-TITEL: " + " · ".join(warn) + " → SCHARF=1 python3 automation/google_titel_2112.py (Freigabe nötig) · " + text)
        return 2, z
    print("GOOGLE-TITEL: ok · " + text)
    return 0, z


def messen():
    rc, z = pruefen(nur_zahlen=True, frisch=True)
    if rc:
        print("Messung unklar — Bericht nicht geändert")
        return rc
    block = (f"<!-- MESSUNG-START -->\n**Letzte Messung {z['export']}** (Werkzeug `--messen`, Bulk-Export der aktiven Google-Produkte): "
             f"{z['google']} Google-Produkte · Zusatz im SEO-Titel {z['mit_zusatz']} · davon offen {z['offen']} · ausgenommen "
             + ", ".join(f"{g} {n}" for g, n in sorted(z["ausgenommen"].items())) +
             f" · Rückfall {z['rueckfall']} · bearbeitet (Ledger ok) {z['geschrieben_gesamt']} · Varianten mit Code/EN {z['varianten_code_en']} "
             f"von {z['varianten_angebote']} Mehrvarianten-Angeboten.\n<!-- MESSUNG-ENDE -->")
    try:
        alt = open(BERICHT, encoding="utf-8").read()
    except OSError:
        alt = ""
    if "<!-- MESSUNG-START -->" in alt and "<!-- MESSUNG-ENDE -->" in alt:
        neu = re.sub(r"<!-- MESSUNG-START -->.*?<!-- MESSUNG-ENDE -->", lambda _: block, alt, flags=re.S)
    else:
        neu = alt + ("\n" if alt and not alt.endswith("\n") else "") + "\n" + block + "\n"
    open(BERICHT, "w", encoding="utf-8").write(neu)
    print(block.splitlines()[1])
    return 0


# ── Selbsttest + Mutationsprobe ─────────────────────────────────────────────────────────────────────────────
def selbsttest():
    import tempfile
    f = []
    n = [0]

    def soll(name, ist, erwartet):
        n[0] += 1
        if ist != erwartet:
            f.append(f"{name}: {ist!r} ≠ {erwartet!r}")
    V = lambda t, s: vorschlag(t, s)[0]   # noqa: E731
    lang = "Ergonomisches Kopfkissen aus Memory-Schaum mit Armauflagen (Schmetterlingsform) für Rücken- und Seitenschläfer"
    # Kanarienvögel (müssen sich ändern)
    soll("Wimpern", V("Magnetische Wimpern «Set» · natürlich", "Magnetische Wimpern «Set» – natürlich | LuxeStyle CH"),
         "Magnetische Wimpern «Set» – natürlich")
    soll("Leine (null)", V("Haustier Leine", "Haustier Leine | LuxeStyle CH"), "Haustier Leine")
    soll("| LuxeStyle", V("Passwort-Notizbuch A5 mit Hexenmotiv", "Passwort-Notizbuch A5 mit Hexenmotiv | LuxeStyle"),
         "Passwort-Notizbuch A5 mit Hexenmotiv")
    soll("Schweiz", V("iPhone-Hülle selbst gestalten", "iPhone-Hülle selbst gestalten | LuxeStyle Schweiz"), "iPhone-Hülle selbst gestalten")
    soll("– LuxeStyle", V("Damen-Stoffhose gerades Bein ohne Stretch", "Damen-Stoffhose gerades Bein ohne Stretch – LuxeStyle"),
         "Damen-Stoffhose gerades Bein ohne Stretch")
    soll("Marke im Namen bleibt", V("LuxeStyle Geschenkkarte", "LuxeStyle Geschenkkarte – digital | LuxeStyle CH"), "LuxeStyle Geschenkkarte – digital")
    soll("nur letztes Stück", V("Socken", "Socken | 5 Paar | LuxeStyle CH"), "Socken | 5 Paar")
    soll("Marke mitten im Namen (Ende-Anker)", V("Kette LuxeStyle Edition", "Kette – LuxeStyle Edition 2026 | LuxeStyle CH"),
         "Kette – LuxeStyle Edition 2026")
    soll("doppelter Zusatz", V("Herren Armbanduhr", "Herren Armbanduhr | LuxeStyle | LuxeStyle CH"), "Herren Armbanduhr")
    soll("Kern mit … → Titel", V("Reise-Tasche Wasserdicht XL – mit Schultergurt & Schuhfach",
                                 "Reise-Tasche Wasserdicht XL – mit Schultergurt & Schuhfa… | LuxeStyle"),
         "Reise-Tasche Wasserdicht XL – mit Schultergurt & Schuhfach")
    soll("… ohne Zusatz → Titel", V("Land Rover Defender, Einachsanhänger, JCB Mikrobag.+Bauarbeiter", "Land Rover Defender, Einachsanhänger, JCB…"),
         "Land Rover Defender, Einachsanhänger, JCB Mikrobag.+Bauarbeiter")
    soll("Kern abgeschnitten (Präfix) → Titel", V("Fitness-Tracker mit Herzfrequenz, Schrittzähler und Schlafanalyse",
                                                  "Fitness-Tracker mit Herzfrequenz | LuxeStyle CH"),
         "Fitness-Tracker mit Herzfrequenz, Schrittzähler und Schlafanalyse")
    soll("langer Titel → Wortgrenze", V(lang, "Ergonomisches Kopfkissen aus Memory-Schaum mit Armauflagen… | LuxeStyle"),
         "Ergonomisches Kopfkissen aus Memory-Schaum mit Armauflagen")
    soll("kahles | am Ende", V("Schulrucksack für Kinder · leicht & rückenschonend", "Schulrucksack für Mädchen & Jungen – leicht & rückenschonend |"),
         "Schulrucksack für Mädchen & Jungen – leicht & rückenschonend")
    h70 = "Hunde-Kostüm «Prisoner»: gestreifter Strickpullover mit Mütze | LuxeSt"
    soll("halbe Marke bei 70", (len(h70), V("Hunde-Kostüm «Prisoner»: gestreifter Strickpullover mit Mütze", h70)),
         (70, "Hunde-Kostüm «Prisoner»: gestreifter Strickpullover mit Mütze"))
    # Gegenproben (bleiben)
    soll("Gegenprobe: ohne Zusatz", V("Herren-Uhr", "Herren-Uhr – Edelstahl, 42 mm"), None)
    soll("Gegenprobe: handgeschrieben ohne Zusatz", V("Tech Hero Geschenkbox – Smartwatch Pro", "Tech-Geschenkbox: Smartwatch, ANC-Kopfhörer & 3-in-1-Lader"), None)
    soll("Gegenprobe: leer", V("Rundes Haustierbett aus Cord", ""), None)
    soll("Gegenprobe: None", V("Rundes Haustierbett aus Cord", None), None)
    soll("Gegenprobe: «Luxe» im Namen", V("Chenille-Vorhang «French-Style Luxe» – 200 × 250 cm", "Chenille-Vorhang «French-Style Luxe» – 200 × 250 cm"), None)
    soll("Gegenprobe: Marke ohne Trenner", V("Geschenkkarte von LuxeStyle", "Geschenkkarte von LuxeStyle"), None)
    soll("Gegenprobe: Marke ohne Trenner, handgeschrieben", V("Schmuckbox", "Schmuckbox Edition LuxeStyle"), None)
    soll("Gegenprobe: «| L» = Grösse (nicht 70 Zeichen)", V("Herren T-Shirt", "Herren T-Shirt | L"), None)
    soll("Gegenprobe: Bindestrich ohne Leerzeichen", V("Uhr Mini-LuxeStyle", "Uhr Mini-LuxeStyle"), None)
    soll("Gegenprobe: Titel selbst mit …", V("Weihnachtsdeko…", "Weihnachtsdeko… | LuxeStyle CH"), None)
    soll("Gegenprobe: Produkttitel genau 70 (gekappt)", V("Multifunktionaler Herren-Armbanduhr mit Sonne Mond Stern Kalender, Was",
                                                          "Multifunktionaler Herren-Armbanduhr mit Sonne Mond Stern…"), None)
    # Prüfer 21.12.2026: drei eigene Mutanten überlebten den Selbsttest (89/89 grün) — ASCII-«...», Mindestlänge 8, erste Sicherungszeile
    soll("... (ASCII) ohne Zusatz → Titel", V("Land Rover Defender, Einachsanhänger, JCB Mikrobag.+Bauarbeiter", "Land Rover Defender, Einachsanhänger, JCB..."),
         "Land Rover Defender, Einachsanhänger, JCB Mikrobag.+Bauarbeiter")
    soll("Gegenprobe: Rest unter 8 Zeichen bleibt (von Hand: «Bulle», «Lacetop»)", V("Bulle", "Bulle | LuxeStyle CH"), None)
    soll("70er-Produkttitel, Zusatz am handgeschriebenen Kern bleibt Regel «Zusatz weg»",
         V("High-quality Slanted-button Placket Design Straight-leg No-stretch Sho", "Damen-Stoffhose gerades Bein ohne Stretch – LuxeStyle"),
         "Damen-Stoffhose gerades Bein ohne Stretch")
    soll("Regel-Name null-Fall", vorschlag("Haustier Leine", "Haustier Leine | LuxeStyle CH")[1], "Zusatz weg")
    # Ausnahmen
    heute = "2026-12-21"
    k = lambda pid, tags=(), neu="A neuer Titel", titel="A neuer Titel", tt=None: {"pid": pid, "tags": list(tags), "neu": neu, "titel": titel, "tt": tt}  # noqa: E731
    soll("POD", ausnahme(k(11, ["pod"]), heute, {}, set(), None), "pod")
    soll("POD Kompositum zählt nicht", ausnahme(k(11, ["pod-zubehoer"]), heute, {}, set(), None), None)
    soll("gesperrt", ausnahme(k(11), heute, {11: "2027-01-18"}, set(), None), "gesperrt")
    soll("Sperre abgelaufen", ausnahme(k(11), "2027-01-19", {11: "2027-01-18"}, set(), None), None)
    soll("Kontrollgruppe (echte ID)", ausnahme(k(15447924375937), heute, {}, set(), None), "kontrolle")
    soll("Kontrollgruppe bis 19.01. einschliesslich", ausnahme(k(15447924375937), "2027-01-19", {}, set(), None), "kontrolle")
    soll("Kontrollgruppe ab 20.01. frei", ausnahme(k(15447924375937), "2027-01-20", {}, set(), None), None)
    soll("nicht Kontrollgruppe (echte ID)", ausnahme(k(15448827036033), heute, {}, set(), None), None)
    ungerade = list(range(15448827036001, 15448827038001, 2))
    anteil = sum(kontrollgruppe(p) for p in ungerade) / len(ungerade)
    soll("Kontrollgruppe trifft ungerade IDs (8–12 %)", 0.08 <= anteil <= 0.12, True)
    soll("Impressionen vor 28.12.", ausnahme(k(11), heute, {}, {11}, {"impressionen": "ja"}), "impressionen")
    soll("Impressionen ab 28.12. ohne Freigabe", ausnahme(k(11), "2026-12-28", {}, {11}, {"impressionen": "nein"}), "impressionen")
    soll("Impressionen ab 28.12. mit Freigabe", ausnahme(k(11), "2026-12-28", {}, {11}, {"impressionen": "ja"}), None)
    soll("Ruhefrist handgeschrieben", ausnahme(k(11, neu="Hand", titel="Titel", tt="2026-12-18T16:22:55Z"), heute, {}, set(), None), "ruhefrist")
    soll("Ruhefrist abgelaufen", ausnahme(k(11, neu="Hand", titel="Titel", tt="2026-12-10T00:00:00Z"), heute, {}, set(), None), None)
    soll("Ruhefrist gilt nicht für null-Fall", ausnahme(k(11, tt="2026-12-20T00:00:00Z"), heute, {}, set(), None), None)
    soll("Kandidat", ausnahme(k(11), heute, {}, set(), None), None)
    _p = {"pid": 11, "gid": "gid://shopify/Product/11", "titel": "Haustier Leine", "seo": "Haustier Leine | LuxeStyle CH", "tags": [], "tt": None}
    soll("Rückweg wird respektiert", sorted(klassifiziere({11: _p}, heute, {}, set(), None, {11})[1]), ["zurueckgenommen"])
    soll("ohne Rückweg Kandidat", len(klassifiziere({11: _p}, heute, {}, set(), None)[0]), 1)
    # Reihenfolge
    kk = [{"pid": p, "nvar": nv} for p, nv in ((1, 1), (2, 3), (3, 1), (4, 2), (5, 1))]
    soll("Reihenfolge später: Rückfall, dann Mehrvarianten", [x["pid"] for x in reihenfolge(kk, {5}, False)], [5, 2, 4, 1, 3])
    soll("Reihenfolge erster Tag: Rückfall vorn, Rest fest gemischt",
         [x["pid"] for x in reihenfolge(kk, {5}, True)][0], 5)
    soll("Reihenfolge erster Tag: reproduzierbar", reihenfolge(kk, set(), True), reihenfolge(list(reversed(kk)), set(), True))
    # Autopilot-Sperre
    with tempfile.TemporaryDirectory() as td:
        lp = os.path.join(td, "ledger.tsv")
        open(lp, "w", encoding="utf-8").write("zeit\tpid\talt\tneu\tregel\tstand\tnotiz\n2026-12-28T20:13:22Z\t1\ta\tb\tZusatz weg\tok\t\n"
                                              "2026-12-29T09:00:00Z\t2\ta\tb\tZusatz weg\tok\t\n2026-12-29T09:00:01Z\t3\ta\tb\tRückweg\tzurueck\t\n")
        soll("Ledger zählt nur heute geschriebene", heute_im_ledger("2026-12-29", lp), 1)
        soll("Ledger fehlt → 0", heute_im_ledger("2026-12-29", lp + "x"), 0)
        soll("letzter Nachlauf aus dem Ledger", letzter_nachlauf({"letzter_lauf": {"zeit": "2026-12-22T15:26:43Z"}}, lp), "2026-12-29T09:00:01Z")
        soll("letzter Nachlauf aus dem Stand", letzter_nachlauf({"letzter_lauf": {"zeit": "2026-12-30T01:00:00Z"}}, lp), "2026-12-30T01:00:00Z")
        soll("nie gelaufen", letzter_nachlauf({}, lp + "x"), None)
    j = dt.datetime(2026, 12, 21, 16, 0)
    soll("Autopilot: kein Lauf", bewerte_autopilot([], j)[0], False)
    soll("Autopilot: läuft", bewerte_autopilot([{"status": "in_progress"}], j)[0], False)
    soll("Autopilot: fertig + noch einer wartet", bewerte_autopilot([{"status": "completed", "created_at": "2026-12-21T12:50:00Z"},
                                                                   {"status": "queued"}], j)[0], False)
    soll("Autopilot: fertig", bewerte_autopilot([{"status": "completed", "created_at": "2026-12-21T12:50:00Z"}], j)[0], True)
    soll("Autopilot: fertig, aber 22:00", bewerte_autopilot([{"status": "completed", "created_at": "2026-12-21T12:50:00Z"}],
                                                            dt.datetime(2026, 12, 21, 22, 0))[0], False)
    # Freigabe
    with tempfile.TemporaryDirectory() as td:
        fp = os.path.join(td, "frei.txt")
        soll("Freigabe fehlt", lies_freigabe(fp, heute), None)
        open(fp, "w").write("bis=2026-12-21\ndeckel=1000  # Welle 1\nimpressionen=nein\n")
        soll("Freigabe gültig", lies_freigabe(fp, heute), {"bis": "2026-12-21", "deckel": 1000, "gesamt": None, "impressionen": "nein"})
        open(fp, "w").write("bis=2026-12-23\ndeckel=1000\ngesamt=1000\n")
        soll("Freigabe mit gesamt", (lies_freigabe(fp, heute) or {}).get("gesamt"), 1000)
        soll("Freigabe abgelaufen", lies_freigabe(fp, "2026-12-24"), None)
        open(fp, "w").write("deckel=3000\n")
        soll("Freigabe ohne bis", lies_freigabe(fp, heute), None)
    # Schreib-Sperre: zweiter Schreiblauf darf nicht starten
    with tempfile.TemporaryDirectory() as td:
        sp = os.path.join(td, "sperre.lock")
        a = schreib_sperre(sp)
        soll("Sperre: erster Lauf bekommt sie", a is not None, True)
        soll("Sperre: zweiter Lauf wird abgewiesen", schreib_sperre(sp), None)
        a.close()
        b = schreib_sperre(sp)
        soll("Sperre: nach Ende wieder frei", b is not None, True)
        b.close()
    # Sicherung: die ERSTE Zeile je Produkt ist der Zustand vor T1 — ein später gesicherter Rückfall (Autopilot-Zusatz) darf sie nicht ersetzen
    with tempfile.TemporaryDirectory() as td:
        open(os.path.join(td, "sicherung_20261221.jsonl"), "w", encoding="utf-8").write(
            json.dumps({"pid": 7, "seo_titel": "Leine | LuxeStyle CH"}) + "\n" + json.dumps({"pid": 7, "seo_titel": "zweite Zeile"}) + "\n")
        open(os.path.join(td, "sicherung_20261222.jsonl"), "w", encoding="utf-8").write(
            json.dumps({"pid": 7, "seo_titel": "Leine | LuxeStyle"}) + "\n" + json.dumps({"pid": 8, "seo_titel": "Napf | LuxeStyle CH"}) + "\n")
        s = lies_sicherung(td)
        soll("Sicherung: erste Zeile gewinnt (über Dateien und in der Datei)", (s[7]["seo_titel"], sorted(s)), ("Leine | LuxeStyle CH", [7, 8]))
    # Rückweg-Auswahl (--nur)
    _s, _l = {1: {}, 2: {}, 3: {}, 4: {}}, {1: ("", "", "", "ok"), 2: ("", "", "", "ok"), 3: ("", "", "", "zurueck")}
    soll("Rückweg: alle Ledger-«ok» der Sicherung", rueckweg_ids(_s, _l), [1, 2])
    soll("Rückweg --nur: nur die genannten", rueckweg_ids(_s, _l, {2, 4}), [2])
    soll("Rückweg --nur: schon zurück bleibt draussen", rueckweg_ids(_s, _l, {3}), [])
    # Rücklesen
    soll("Rücklesen gleich", antwort_ok("Hand", "Titel", "d", {"title": "Titel", "seo": {"title": "Hand", "description": "d"}}), True)
    soll("Rücklesen null = Titel", antwort_ok("Titel", "Titel", "d", {"title": "Titel", "seo": {"title": None, "description": "d"}}), True)
    soll("Rücklesen null ≠ Titel", antwort_ok("Hand", "Titel", "d", {"title": "Titel", "seo": {"title": None, "description": "d"}}), False)
    soll("Rücklesen Beschreibung weg", antwort_ok("Hand", "Titel", "d", {"title": "Titel", "seo": {"title": "Hand", "description": None}}), False)
    soll("Rücklesen leer = null", antwort_ok("Hand", "Titel", "", {"title": "Titel", "seo": {"title": "Hand", "description": None}}), True)
    soll("Rücklesen gekappt", antwort_ok("Hand mit langem Titel", "T", "", {"title": "T", "seo": {"title": "Hand mit", "description": ""}}), False)
    soll("Rücklesen ohne Produkt", antwort_ok("Hand", "Titel", "", None), False)
    # Wächter-Regeln
    jw = dt.datetime(2026, 12, 23, 10, 0)
    soll("Wächter: ruhig", warnungen(0, "2026-12-23T09:00:00Z", jw, True, 0), [])
    soll("Wächter: 3 Rückfälle, Nachlauf frisch → ruhig", warnungen(3, "2026-12-23T09:00:00Z", jw, False, 0), [])
    soll("Wächter: 3 Rückfälle, Nachlauf alt → ⚠️", len(warnungen(3, "2026-12-22T07:00:00Z", jw, False, 0)), 1)
    soll("Wächter: 51 Rückfälle → ⚠️", len(warnungen(51, "2026-12-23T09:00:00Z", jw, False, 0)), 1)
    soll("Wächter: nie gelaufen + Rückfall → ⚠️", len(warnungen(1, "", jw, False, 0)), 1)
    soll("Wächter: Neuware offen vor Abschluss → ruhig", warnungen(0, "2026-12-23T09:00:00Z", jw, False, 500), [])
    soll("Wächter: Neuware offen nach Abschluss → ⚠️", len(warnungen(0, "2026-12-23T09:00:00Z", jw, True, 51)), 1)
    # Werbetext des Autopiloten
    soll("Autopilot-Text erkannt", bool(AUTOPILOT_TEXT.search("Leine – jetzt bei LuxeStyle Schweiz (Hund). Gratis-Versand ab CHF 50, 30 Tage "
                                                              "Rückgabe, sichere Zahlung. Code WELCOME10 für –10 %.")), True)
    soll("Importer-Text kein Autopilot-Text", bool(AUTOPILOT_TEXT.search("Wiederverwendbarer Rizinusöl-Wickel aus Stoff: Bauch oder Nacken.")), False)
    # T0-Tabelle: ≤ 70, nie = Altwert
    soll("T0 ≤ 70 und neu", [p for p, a, nn, _ in T0 if len(nn) > GRENZE or nn == a], [])
    # Varianten-Kennzahl
    for v, k2 in (("KS02 4Fuller-A Set Of Neutral Box", {"EN", "CODE"}), ("AUI22 / S", {"CODE"}), ("Black / XL", {"EN"}),
                  ("Rosa / 2.4mx9mm", set()), ("Schwarz / US10", set()), ("iPhone 15 Pro Max", set()), ("Gold", set()), ("Modell 1", set()),
                  ("USB-C", set()), ("2er-Pack", set())):
        soll(f"Variante {v!r}", varianten_klassen(v), k2)
    if f:
        print("\n".join("❌ " + x for x in f))
        print(f"SELBSTTEST: {len(f)} von {n[0]} Prüfungen rot")
        return 1
    print(f"SELBSTTEST: {n[0]}/{n[0]} grün")
    return 0


MUTATIONEN = [
    ("Tageszähler zählt alle Tage", "if z.startswith(heute) and", "if"),
    ("Tageszähler zählt den Rückweg mit", '.split("\\t")[5:6] == ["ok"])', '.split("\\t")[5:6])'),
    ("Ende-Anker weg", r'LuxeStyle(?:\s+(?:CH|Schweiz))?\s*$")', r'LuxeStyle(?:\s+(?:CH|Schweiz))?\s*")'),
    ("Trenner weg", r'SUF = re.compile(r"(?:\s*\|\s*|\s+[–—-]\s*)LuxeStyle', r'SUF = re.compile(r"(?:\s*\|\s*|\s*)LuxeStyle'),
    ("halbe Marke ohne 70er-Grenze", "if neu == kern and i == 0 and len(kern) == GRENZE:", "if neu == kern and i == 0:"),
    ("Kontrollgruppe weg", 'if heute < KONTROLLE_BIS and kontrollgruppe(k["pid"]):', "if False:"),
    ("Kontrollgruppe wie im Plan (pid % 10)", 'return int(hashlib.sha1(str(int(pid)).encode()).hexdigest()[:8], 16) % 10 == 0', "return int(pid) % 10 == 0"),
    ("Sperrliste weg", "if bis and bis >= heute:", "if False:"),
    ("POD weg", 'if any(POD.match(x or "") for x in k.get("tags") or []):\n        return "pod"', 'if False:\n        return "pod"'),
    ("Impressionen weg", 'if k["pid"] in impr and', 'if False and'),
    ("Ruhefrist weg", "if alter < RUHE_TAGE:", "if False:"),
    ("Autopilot 22-Uhr-Grenze weg", "if jetzt.hour >= SCHLUSS_UTC:", "if False:"),
    ("Autopilot laufend egal", 'if any(r.get("status") != "completed" for r in runs):', "if False:"),
    ("Rücklesen: null immer ok", "titel_ok = st == neu or (st is None and neu == (ret.get(\"title\") or titel))", "titel_ok = st == neu or st is None"),
    ("Rücklesen: Beschreibung egal", 'return bool(titel_ok and (sd or "") == (desc_soll or ""))', "return bool(titel_ok)"),
    ("Gekürzt-Erkennung weg", "if gekuerzt:", "if False:"),
    ("Freigabe ohne Ablauf", 'or f["bis"] < heute:', ":"),
    ("Rückweg nicht respektiert", 'g = "zurueckgenommen" if p["pid"] in zurueckgenommen else ausnahme(', 'g = ausnahme('),
    ("Wächter: Rückfall-Schwelle weg", "if rueck_n and (lauf_alt or rueck_n > 50):", "if False:"),
    ("Wächter: Nachlauf-Alter egal", "if rueck_n and (lauf_alt or rueck_n > 50):", "if rueck_n and rueck_n > 50:"),
    ("Schreib-Sperre wirkungslos", "        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)", "        pass"),
    ("70er-Wache weg", "if len(t) == GRENZE:\n            # Produkttitel", "if False:\n            # Produkttitel"),
    # Prüfer 21.12.2026 (überlebten vorher alle drei):
    ("ELL ohne ASCII-Punkte", r'ELL = re.compile(r"(?:…|\.\.\.)\s*$")', r'ELL = re.compile(r"(?:…)\s*$")'),
    ("Mindestlänge 8 weg", "if not neu or len(neu) < 8 or", "if not neu or len(neu) < 0 or"),
    ("Sicherung: letzte statt erste Zeile", 'out.setdefault(int(d["pid"]), d)', 'out[int(d["pid"])] = d'),
    ("Rückweg --nur wirkungslos", "and (nur is None or p in nur)]", "]"),
]


def mutation():
    import shutil
    import tempfile
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    kopf, trenner, rest = quelle.partition("\nMUTATIONEN = [")   # nur den Code VOR der Liste mutieren (die Liste enthält die Ankertexte selbst)
    rot = 0
    with tempfile.TemporaryDirectory(prefix="gt2112_mut_") as td:
        for name in ("seo_titel_grenze.py",):
            shutil.copy(os.path.join(HIER, name), os.path.join(td, name))
        for name, alt, neu in MUTATIONEN:
            if kopf.count(alt) != 1:
                print(f"❌ Mutation «{name}»: Ankertext {kopf.count(alt)}× statt 1× — Mutationsprobe veraltet")
                continue
            p = os.path.join(td, "google_titel_2112.py")
            open(p, "w", encoding="utf-8").write(kopf.replace(alt, neu) + trenner + rest)
            r = subprocess.run([sys.executable, p, "--selbsttest"], capture_output=True, text=True, timeout=120, cwd=td)
            gefangen = r.returncode != 0
            rot += gefangen
            print(f"{'✓' if gefangen else '❌'} Mutation «{name}»: Selbsttest {'rot (gefangen)' if gefangen else 'GRÜN — Lücke!'}")
    print(f"MUTATION: {rot}/{len(MUTATIONEN)} gefangen")
    return 0 if rot == len(MUTATIONEN) else 1


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a:
        return selbsttest()
    if "--mutation" in a:
        return mutation()
    scharf = os.environ.get("SCHARF") == "1" or "--scharf" in a
    if "--t0" in a:
        return t0(scharf)
    if "--t0-zurueck" in a:
        return t0(scharf, zurueck=True)
    if "--pruefen" in a:
        return pruefen()[0]
    if "--messen" in a:
        return messen()
    nur = None
    if "--nur" in a:
        i = a.index("--nur") + 1
        nur = {int(x) for x in (a[i] if i < len(a) else "").split(",") if x.strip().isdigit()}
        if not nur or "--zurueck" not in a:   # sonst liefe z. B. «SCHARF=1 … --nur 123» als VOLLER Schreiblauf
            print("--nur braucht eine Liste pid,pid,… und gilt nur mit --zurueck — nichts getan")
            return 1
    if "--zurueck" in a:
        return zurueck(scharf, nur)
    if selbsttest() != 0:
        print("ABBRUCH: Selbsttest rot")
        return 1
    probe = int(a[a.index("--probe") + 1]) if "--probe" in a else 0
    return lauf(scharf, probe)


if __name__ == "__main__":
    sys.exit(main())
