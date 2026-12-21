#!/usr/bin/env python3
"""reel_neu_rendern.py — wartende Reels mit zu kleinem Videofenster neu rendern (28.09.2026).

Anlass: Betreiber-Screenshot TikTok «das video ist sehr klein?» — der Lederrucksack (9:16-Quelle) stand in make_reel.sh als
326×580 px im Bild (9 % der Fläche). make_reel.sh hat seit 28.09. das Band 390-1170 (Hochformat 600×780, quadratisch 780×780,
Querformat volle Breite). Dieses Skript rendert die WARTENDEN Reels (status ready, social/reels/reel_<pid>.mp4) neu, deren
scharfes Fenster schmaler als 700 px ist — mit denselben Texten, demselben Preis und derselben Musik; die Adresse bleibt gleich.

Quelle: auftraege/ergebnis/*-rq-<pid>.mp4 (Server-Weg vom 28.09.). Ohne Quelle bleibt das Reel, wie es ist (gemeldet).
Nach dem Render muss `meisterwerk_tor.py` bestehen (mit PREIS_SOLL aus der Caption), sonst bleibt die alte Datei.

  python3 automation/reel/reel_neu_rendern.py          → Trockenlauf: Liste mit Fensterbreite, Quelle, Hook, Musik
  SCHARF=1 python3 automation/reel/reel_neu_rendern.py → rendern, Tor, Datei ersetzen (git add/commit macht der Aufrufer)

MODUS=hook (30.09.2026): statt «Fenster zu schmal» die vom Meisterwerk-Tor gesperrten Reels (status meisterwerk-tor-skip)
neu schneiden — Einstieg = bewegteste Sekunde der Quelle (reel/hook_start.py). Besteht das Tor, geht die Zeile zurück auf
`ready` (Datei frisch gelesen, nur Zeilen, die noch meisterwerk-tor-skip stehen, atomar geschrieben — Lost-Update-Lehre 28.09.).
Seit 30.09. nimmt auch der Fenster-Modus den gefundenen Einstieg statt min(2, Dauer/4).

MODUS=preis (30.09.2026, Verbesserungsrunde): 36 Reels standen auf `preis-veraltet-skip` — post_guard.preisVeraltet sperrt
sie zu Recht (Preis in Caption UND im Bild ≠ Live-Preis), aber niemand reparierte sie: gesperrt ≠ verloren (Lehre 28.09.).
Hier: Live-Preis aus Shopify (Handle aus dem Caption-Link), Video mit neuem Preis neu rendern, Tor mit PREIS_SOLL = Live,
Caption-Preis ersetzen (Versand-Schwellen bleiben), Zeile atomar zurück auf `ready`. Ohne Quelle: tor_quellen_anfragen.mjs
fordert sie über den Server an (STATUS enthält preis-veraltet-skip).

CDN-ERSATZ (05.10.2026, Social-Gesundheit): seit dem CDN-Umzug (02.10.) zeigt `video_url` auf cdn.shopify.com — dieses Skript
ersetzte aber nur social/reels/… Die Poster holen das Video von der Adresse (Metricool ebenso) → Meisterwerk-Tor sah den
ALTEN Bildpreis, Zeile zurück auf meisterwerk-tor-skip, MODUS=hook rendert neu, «wieder ready», und so weiter: 9 Reels drehten
sich im Kreis, IG/FB 12,8 h · TikTok 12,8 h · YouTube 23,8 h ohne Post. Jetzt: nach jedem bestandenen Render wird die
CDN-Datei per fileUpdate(originalSource) ERSETZT (gleiche Datei-ID, gleicher Dateiname → Doppelpost-Sperre bleibt, kein
zweiter Speicherplatz; upload_to_shopify_cdn.mjs ERSETZE_FILE_ID), die neue ?v=-Adresse kommt in die Zeile; Altwerte in
dropship/_reel_cdn_ersatz_<datum>.tsv. Gelingt der Ersatz nicht, bleibt der Sperr-Status (gesperrt ≠ verloren).

MESSLAUF (20.12.2026): `python3 automation/reel/reel_neu_rendern.py --liste auftraege.json` (oder --quelle/--titel/--preis/--hook/
--pid/--out) rendert ueber DIESELBE Funktion render_eins() wie SCHARF (hook_start-Tor vor dem Render, BG ruhig bei Fremdtext,
meisterwerk_tor, fremdmarke.py), ohne Queue/CDN/Shopify; MUSIK_VERLAUF=<kopie> haelt den echten Musik-Verlauf unberuehrt.

MODUS=cdn: nur abgleichen — `ready`-Zeilen mit CDN-Adresse, deren lokale Datei eine andere Grösse hat als die CDN-Kopie
(= lokal neu gerendert, CDN veraltet), hochladen und Adresse nachtragen. Kein Render.
"""
import csv, glob, json, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
SCHARF = os.environ.get("SCHARF") == "1"
MODUS = os.environ.get("MODUS", "fenster")
MIN_BREITE = 700
CSV = "automation/reels_seed.csv"
# 14.10.2026 (Lost-Update-Klasse): Queue-Schreiben nur noch über automation/queue_csv.py — gemeinsame Sperre mit allen
# Postern/Motoren, frisch lesen, atomar über eine Nachbardatei je Prozess (die feste reels_seed.csv.tmp konnte kollidieren).
sys.path.insert(0, os.path.join(REPO, "automation"))
from queue_csv import umbauen as queue_umbauen
# 21.12.2026 (Pruefer-Befund): der Hook kam unbesehen aus der alten Caption («10 Minuten, jeden Tag» auf dem Yoga-Rueckenstab, eine
# unbelegte Zahl, die der Motor seit 20.12. verbietet). Jetzt dieselbe Pruefung wie im Motor (reel/reel_hook.py = Port von
# hookPruefen/hookFuer mit Gleichlauf-Test gegen cj_video_reel_engine.mjs): alter Hook besteht → bleibt, sonst Ersatz aus den
# Motor-Familien, sonst leer. Nichts erfinden.
sys.path.insert(0, os.path.join(REPO, "automation", "reel"))
from reel_hook import hook_neurender, caption_hook_setzen, caption_teile


def hook_start_info(quelle, d):
    """20.12.2026 (Werbestil §4 Punkte 7-9): hook_start.py v2 liefert neben dem Start auch «bg_modus» (ruhig = kein gespiegelter
    Hintergrund, Fremdtext stuende sonst unscharf doppelt im Bild) und «verwerfen» (Fremdtext/Fremdpreis/Fremdlogo im scharfen
    Fenster an jeder Stelle — Skill videoschnitt Regel 5: nie mit Fremdmaterial rendern). Fehler/OCR-Ausfall → None: dann wird
    NICHT gerendert (Regel 6: OCR-Ausfall ist kein «sauber»; vorher fiel der Lauf still auf Sekunde min(2, Dauer/4) zurueck)."""
    try:
        p = subprocess.run(["python3", "automation/reel/hook_start.py", quelle], capture_output=True, text=True, timeout=900)
        r = json.loads(p.stdout.strip().split("\n")[-1])
        if p.returncode != 0 or "start" not in r:
            return None
        return r
    except Exception:
        return None


BG_MODI = ("blur", "ruhig")          # genau die Werte von make_reel.sh (case blur|ruhig)
GESPERRT = "automation/music/_gesperrt.txt"
STIMMUNG = "automation/music/_stimmung.json"


def gesperrte_stuecke():
    try:
        return {z.split("\t")[0].strip() for z in open(GESPERRT, encoding="utf8") if z.strip() and not z.startswith("#")}
    except OSError:
        return set()


# 20.12.2026 (Pruefer-Befund «Rueckfall wechselt je pid» rot gegen den echten Verlauf): musik_waehle nimmt bei echtem Verlauf das am
# laengsten unbenutzte Stueck — ohne Eintrag der eigenen Wahl bekamen ALLE Rueckfall-Reels einer Warengruppe in einem Lauf dasselbe
# Stueck (30 pids → 30× luxe-epic-winter). Jetzt: jede Wahl kommt sofort in die Lauf-Rotation (_MUSIK_LAUF, zaehlt wie ein Verlaufs-
# eintrag «gerade eben»), und nach einem ERSETZTEN Reel kommt sie in den Verlauf (social/_musik_verlauf.txt, Spalte 8 quelle:neurender),
# damit auch der naechste Lauf weiterrotiert. MUSIK_VERLAUF=<pfad> lenkt Lesen UND Schreiben um (Selbsttest: isolierte Kopie).
VERLAUF = os.environ.get("MUSIK_VERLAUF") or os.path.join(REPO, "social", "_musik_verlauf.txt")
_MUSIK_LAUF = []          # [(t_ms, datei, start)] — Wahl dieses Laufs (nur im Speicher)


def _verlauf_lesen(pfad=None):
    """→ [(t_ms, datei, start)] nach Zeit sortiert (Format wie bild_reel_auswahl._verlauf_zeit, Pfad waehlbar)."""
    import calendar, time
    out = []
    try:
        zeilen = open(pfad or VERLAUF, encoding="utf-8").read().splitlines()
    except OSError:
        return out
    for z in zeilen:
        f = z.split("\t")
        if len(f) < 5:
            continue
        try:
            out.append((calendar.timegm(time.strptime(f[0][:19], "%Y-%m-%dT%H:%M:%S")) * 1000.0, f[1].strip(), float(f[2] or 0)))
        except ValueError:
            pass
    return sorted(out)


def _lauf_merken(datei, start):
    import time
    t = time.time() * 1000
    if _MUSIK_LAUF:
        t = max(t, _MUSIK_LAUF[-1][0] + 1)                 # streng steigend: die juengste Wahl ist immer die letzte
    _MUSIK_LAUF.append((t, datei, float(start or 0)))


def musik_pruefen(stueck, pid, titel="", verlauf_pfad=None):
    """20.12.2026 (Betreiber: Musik AN und wechselnd, gesperrte Stuecke bleiben draussen) -> (stueck, start|None).
    Erkanntes Stueck des alten Reels behalten (start=None: Einstieg wie bisher aus _einstiege.json), ausser es fehlt/ist gesperrt —
    dann dieselbe Wahl wie die Bild-Reels: Warengruppen-Pool aus _stimmung.json (bild_reel_auswahl.thema + musik_thema, Uhren ->
    Schmuck), Sperrliste raus, am laengsten nicht benutztes Stueck + Fenster (bild_reel_auswahl.waehle) gegen Verlauf PLUS die
    Wahl dieses Laufs (_MUSIK_LAUF) — so wechselt das Stueck auch innerhalb eines Laufs. Vorher fiel jedes unerkannte Reel auf
    luxe-adventure-uplift.wav = keine Abwechslung."""
    import time
    sperre = gesperrte_stuecke()
    if stueck and stueck not in sperre and os.path.exists(os.path.join(REPO, "automation", "music", stueck)):
        return stueck, None
    try:
        sys.path.insert(0, os.path.join(REPO, "automation"))
        import bild_reel_auswahl as bra
        th = bra.musik_thema(bra.thema(titel or ""), titel or "")
        pool = [x for x in bra._musik_pool(th) if x not in sperre and os.path.exists(os.path.join(REPO, "automation", "music", x))]
        # 21.12.2026: nur Stück + Fenster, ab dem die Musik bis zum Reel-Ende reicht (make_reel.sh DUR 11) — kein stiller Schluss
        pool, fenster = bra.reicht_filter(pool, bra._fenster_lesen(), bra._dauern_lesen(), bra.BILD_REEL_BEDARF_S)
        if pool:
            verlauf = sorted(_verlauf_lesen(verlauf_pfad) + _MUSIK_LAUF)
            m, st = bra.waehle(pool, pid, verlauf, fenster, time.time() * 1000)
            if m and m not in sperre:
                _lauf_merken(m, st)
                return m, st
    except Exception:  # noqa: BLE001  (Rueckfall unten: nie ohne Musik rendern)
        pass
    try:
        pool = (json.load(open(os.path.join(REPO, STIMMUNG), encoding="utf8")).get("pools") or {}).get("allgemein") or []
    except (OSError, ValueError):
        pool = []
    pool = [x for x in pool if x not in sperre and os.path.exists(os.path.join(REPO, "automation", "music", x))] or ["luxe-adventure-uplift.wav"]
    import zlib
    k0 = zlib.crc32(str(pid).encode()) % len(pool)
    letzte = [v[1] for v in _MUSIK_LAUF[-2:]]
    reihe = [pool[(k0 + j) % len(pool)] for j in range(len(pool))]
    m = next((x for x in reihe if x not in letzte), reihe[0])
    _lauf_merken(m, 0)
    return m, None


def musik_verlauf_schreiben(stueck, start, pid, titel="", pfad=None):
    """Ersetztes Reel mit NEU gewaehltem Stueck → Zeile im Musik-Verlauf (Rotation des naechsten Laufs, Lernschleife)."""
    from datetime import datetime, timezone
    th = "allgemein"
    try:
        sys.path.insert(0, os.path.join(REPO, "automation"))
        import bild_reel_auswahl as bra
        th = bra.musik_thema(bra.thema(titel or ""), titel or "")
    except Exception:  # noqa: BLE001
        pass
    zeile = (f"{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')}\t{stueck}\t{start}\t{th}\tcjreel-{pid}\t"
             f"stimme:nein\tanteil\tquelle:neurender")
    try:
        from musik_ab import ab_gruppe, mit_ab_spalte
        zeile = mit_ab_spalte(zeile, ab_gruppe(th, f"cjreel-{pid}"))
    except Exception:  # noqa: BLE001
        pass
    with open(pfad or VERLAUF, "a", encoding="utf-8") as f:
        f.write(zeile + "\n")


def hook_start(quelle, d):
    """Abwaertskompatibel (nur Start-Sekunde) — Rueckfall wie bisher min(2, Dauer/4)."""
    r = hook_start_info(quelle, d)
    return float(r["start"]) if r else min(2, d / 4 if d else 0)


def status_setzen(ids, alt, neu):
    """Nur Zeilen, die noch `alt` tragen, auf `neu` — Datei frisch lesen, atomar schreiben. Gibt die Zahl zurück."""
    # 14.10.2026: unter der gemeinsamen Sperre auf dem FRISCHEN Stand (queue_csv.umbauen) statt eigenem Lesen + fester
    # reels_seed.csv.tmp; ohne Treffer wird nichts geschrieben.
    n = 0
    def aendern(rows):
        nonlocal n
        h = rows[0]; iid, ist = h.index("id"), h.index("status")
        for r in rows[1:]:
            if len(r) > ist and r[iid] in ids and r[ist] == alt:
                r[ist] = neu; n += 1
        return rows if n else None
    queue_umbauen(CSV, aendern)
    return n


def fensterbreite(video):
    """Breite des scharfen Videofensters im Band (Zeilen 650-1100) bei t=5 s — Gradientenenergie je Spalte."""
    png = tempfile.NamedTemporaryFile(suffix=".png", delete=False).name
    try:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "5", "-i", video, "-frames:v", "1", png], check=True, timeout=120)
        a = np.asarray(Image.open(png).convert("L"), dtype=float)[650:1100]
        g = np.abs(np.diff(a, axis=1)).mean(axis=0)
        cols = np.where(g > max(3, np.percentile(g, 95) * 0.25))[0]
        return int(cols.max() - cols.min()) if len(cols) else 0
    finally:
        os.unlink(png)


def zeilen(titel):
    """Titelzeilen genau wie der Reel-Motor (zeilen() aus cj_video_reel_engine.mjs)."""
    # 14.10.2026: echter Import aus automation/lib/reel_titel.mjs statt Regex-Kopie aus dem Motor — die Kopie verlor PRAEP
    # (ReferenceError seit 13.10., jede Preis-/Tor-Reparatur brach ab). argv[1] im ESM-Modus = erstes Argument nach «-e».
    js = ("import('./automation/lib/reel_titel.mjs').then(m => "
          "console.log(JSON.stringify(m.zeilen(process.argv[1]))))")
    return json.loads(subprocess.run(["/opt/node22/bin/node", "-e", js, titel], capture_output=True, text=True, check=True,
                                     cwd=REPO).stdout)


def dauer(p):
    import av
    with av.open(p) as c:
        return float(c.duration / 1e6) if c.duration else 0.0


def live_preis(handle):
    """Günstigste Variante (CHF, 2 Stellen) + Status aus Shopify — None bei Fehler (dann kein Urteil, keine Änderung)."""
    sys.path.insert(0, os.path.join(REPO, "automation"))
    import heilversprechen_wache as hw
    r = hw.gql('query($h:String!){productByHandle(handle:$h){status priceRangeV2{minVariantPrice{amount} maxVariantPrice{amount}}}}',
               {"h": handle})
    p = ((r.get("data") or {}).get("productByHandle")) if isinstance(r, dict) else None
    if not p:
        return None
    return p["status"], f'{float(p["priceRangeV2"]["minVariantPrice"]["amount"]):.2f}', f'{float(p["priceRangeV2"]["maxVariantPrice"]["amount"]):.2f}'


def shopify_quelle(handle, pid):
    """02.10.2026: Rückfall, wenn der Server-Download (auftraege/ergebnis/*-rq-<pid>.mp4) fehlt — die Reels wurden aus dem
    Produktvideo gebaut, das am Shopify-Produkt hängt (Tag video-hit), und das Shopify-CDN ist von hier erreichbar.
    Gemessen nach der Preissenkung: 29 von 31 gesperrten Reels «keine Quelle». Cache /tmp/reel_quellen/ (nie ins Repo)."""
    if not handle:
        return []
    ziel = f"/tmp/reel_quellen/{pid}.mp4"
    if os.path.exists(ziel) and os.path.getsize(ziel) > 100_000:
        return [ziel]
    sys.path.insert(0, os.path.join(REPO, "automation"))
    import heilversprechen_wache as hw
    r = hw.gql('query($h:String!){productByHandle(handle:$h){media(first:20){nodes{... on Video{sources{url mimeType height}}}}}}',
               {"h": handle})
    p = ((r.get("data") or {}).get("productByHandle")) if isinstance(r, dict) else None
    quellen = [s for n in ((p or {}).get("media") or {}).get("nodes", []) for s in (n.get("sources") or [])
               if s.get("mimeType") == "video/mp4"]
    if not quellen:
        return []
    beste = sorted(quellen, key=lambda s: (s.get("height") or 0) > 1080, )
    beste = sorted([s for s in quellen if (s.get("height") or 0) <= 1080] or quellen, key=lambda s: -(s.get("height") or 0))[0]
    os.makedirs("/tmp/reel_quellen", exist_ok=True)
    rc = subprocess.run(["curl", "-sL", "--max-time", "300", "-o", ziel + ".tmp", beste["url"]]).returncode
    if rc != 0 or not os.path.exists(ziel + ".tmp") or os.path.getsize(ziel + ".tmp") < 100_000:
        return []
    os.replace(ziel + ".tmp", ziel)
    return [ziel]


VERSAND = re.compile(r"(?:versand|lieferung|gratis|kostenlos)[^.\n]{0,25}?CHF\s?\d+(?:[.,]\d{2})?", re.I)


def caption_preis(cap, neu):
    """Jede CHF-Angabe mit Rappen ausser Versand-Schwellen (wie post_guard.preisVeraltet) → neuer Preis."""
    # Kanarienvogel 30.09.: «CHF 47.90 statt CHF 59.90» wurde zu «CHF 48.90 statt CHF 48.90» → Streichpreis raus
    cap = re.sub(r"\s*statt\s+CHF\s?\d+[.,]\d{2}\b", "", cap)
    schutz = {m.span() for m in VERSAND.finditer(cap)}
    def ersetze(m):
        if any(a <= m.start() < b for a, b in schutz):
            return m.group(0)
        return f"CHF {neu}"
    return re.sub(r"CHF\s?\d+[.,]\d{2}\b", ersetze, cap)


def zeile_ersetzen(rid, alt_status, neu_status, neue_caption, neue_url=None):
    """Wie status_setzen, aber mit Caption (und optional video_url) — nur wenn die Zeile noch alt_status trägt
    (Lost-Update-Lehre 28.09.). neue_caption=None lässt die Caption stehen."""
    # 14.10.2026: queue_csv.umbauen — Sperre, frisch lesen, nur diese Zeile ändern, atomar (vorher eigenes Lesen +
    # feste reels_seed.csv.tmp ohne Sperre: ein Poster konnte zwischen Lesen und os.replace schreiben → Lost Update).
    n = 0
    def aendern(rows):
        nonlocal n
        h = rows[0]; iid, ist, ica, iur = h.index("id"), h.index("status"), h.index("caption"), h.index("video_url")
        for r in rows[1:]:
            if len(r) > max(ist, ica, iur) and r[iid] == rid and r[ist] == alt_status:
                r[ist] = neu_status; n += 1
                if neue_caption is not None:
                    r[ica] = neue_caption
                if neue_url:
                    r[iur] = neue_url
        return rows if n else None
    queue_umbauen(CSV, aendern)
    return n


CDN_LEDGER = f"dropship/_reel_cdn_ersatz_{__import__('datetime').date.today().isoformat()}.tsv"
NODE = "/opt/node22/bin/node"


def ist_cdn(url):
    return "cdn.shopify.com/" in (url or "")


def cdn_groesse(url):
    """Content-Length der CDN-Kopie (HEAD) an GENAU dieser Adresse, -1 bei Fehler. ⚠️ Shopify hält je ?v= eine eigene
    Fassung vor: die alte ?v=-Adresse liefert nach einem fileUpdate weiter die alten Bytes (gemessen 05.10.: 3'048'119 B,
    auch mit Cache-Brecher &cb=…), erst die neue ?v=-Adresse die neuen. Für «ist die CDN-Kopie aktuell?» darum
    cdn_groesse_wahrheit() nehmen (Admin-API originalFileSize)."""
    try:
        out = subprocess.run(["curl", "-sI", "--max-time", "30", url], capture_output=True, text=True, timeout=40).stdout
        m = re.search(r"content-length:\s*(\d+)", out, re.I)
        return int(m.group(1)) if m else -1
    except Exception:
        return -1


def cdn_groesse_wahrheit(pid, url):
    """Grösse der CDN-Datei laut Admin-API (GenericFile.originalFileSize = Wahrheit am Ursprung), Rückfall HEAD an der
    Queue-Adresse. 05.10.2026 (Prüferbefund): modus_cdn mass an der ALTEN ?v=-Adresse den Edge-Cache und ersetzte denselben
    Reel 02:02 und 02:07 zweimal."""
    try:
        sys.path.insert(0, os.path.join(REPO, "automation"))
        import heilversprechen_wache as hw
        r = hw.gql('query($q:String!){ files(first:10, query:$q){ nodes{ id ... on GenericFile{ url originalFileSize } } } }',
                   {"q": f"filename:reel_{pid}.mp4"})
        nodes = (((r.get("data") or {}).get("files") or {}).get("nodes")) if isinstance(r, dict) else None
        pfad = (url or "").split("?")[0]
        for n in nodes or []:
            if (n.get("url") or "").split("?")[0] == pfad and n.get("originalFileSize"):
                return int(n["originalFileSize"])
    except Exception:
        pass
    return cdn_groesse(url)


def cdn_datei_id(pid, url):
    """GenericFile-GID zur CDN-Adresse (Dateiname reel_<pid>.mp4; Pfad ohne ?v= muss übereinstimmen) — None, wenn unklar."""
    sys.path.insert(0, os.path.join(REPO, "automation"))
    import heilversprechen_wache as hw
    r = hw.gql('query($q:String!){ files(first:10, query:$q){ nodes{ id ... on GenericFile{ url } } } }',
               {"q": f"filename:reel_{pid}.mp4"})
    nodes = (((r.get("data") or {}).get("files") or {}).get("nodes")) if isinstance(r, dict) else None
    pfad = (url or "").split("?")[0]
    for n in nodes or []:
        if (n.get("url") or "").split("?")[0] == pfad and str(n.get("id", "")).startswith("gid://shopify/GenericFile/"):
            return n["id"]
    return None


def cdn_ersetzen(rid, pid, lokal, alt_url):
    """Lokale (neu gerenderte, Tor-geprüfte) Datei in die BESTEHENDE CDN-Datei schreiben. Gibt die neue Adresse zurück
    oder wirft RuntimeError. Altwerte landen in CDN_LEDGER (zeit, id, gid, alt_url, alt_bytes, neu_url, neu_bytes)."""
    gid = cdn_datei_id(pid, alt_url)
    if not gid:
        raise RuntimeError("CDN-Datei nicht gefunden (files filename:… ohne passenden Pfad)")
    alt_bytes = cdn_groesse(alt_url); neu_bytes_lokal = os.path.getsize(lokal)
    env = {k: v for k, v in os.environ.items() if k not in ("SHOPIFY_CLIENT_ID", "SHOPIFY_CLIENT_SECRET")}
    env["SHOPIFY_SHOP"] = os.environ.get("SHOPIFY_SHOP") or "au3j0y-hq.myshopify.com"
    env["SHOPIFY_ADMIN_TOKEN"] = (os.environ.get("SHOPIFY_ADMIN_TOKEN") or open("/tmp/cj_shop_token.txt").read()).strip()
    env["ERSETZE_FILE_ID"] = gid
    p = subprocess.run([NODE, "automation/upload_to_shopify_cdn.mjs", lokal], env=env, capture_output=True, text=True, timeout=600)
    urls = [l.strip() for l in p.stdout.splitlines() if l.strip().startswith("https://cdn.shopify.com/")]
    if p.returncode != 0 or not urls:
        raise RuntimeError(f"Upload rc {p.returncode}: {(p.stderr or p.stdout)[-160:].strip()}")
    neu_url = urls[-1]
    if neu_url.split("?")[0] != alt_url.split("?")[0]:
        raise RuntimeError(f"Pfad hat sich geändert: {neu_url[-60:]}")
    neu_bytes = cdn_groesse(neu_url)
    if neu_bytes != neu_bytes_lokal:
        raise RuntimeError(f"CDN-Grösse {neu_bytes} ≠ lokal {neu_bytes_lokal}")
    neu = not os.path.exists(CDN_LEDGER)
    with open(CDN_LEDGER, "a") as f:
        if neu:
            f.write("zeit\tid\tfile_gid\talt_url\talt_bytes\tneu_url\tneu_bytes\n")
        f.write("\t".join([__import__("datetime").datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), rid, gid, alt_url, str(alt_bytes), neu_url, str(neu_bytes)]) + "\n")
    return neu_url


def modus_cdn():
    """ready-Zeilen mit CDN-Adresse: lokale Datei ≠ CDN-Kopie (Bytes) → hochladen + Adresse nachtragen."""
    rows = list(csv.DictReader(open(CSV)))
    erg = []
    for r in rows:
        if r.get("status") != "ready" or not r["id"].startswith("cjreel-") or not ist_cdn(r.get("video_url")):
            continue
        pid = r["id"][len("cjreel-"):]; lokal = f"social/reels/reel_{pid}.mp4"
        if not os.path.exists(lokal):
            continue
        lb, cb = os.path.getsize(lokal), cdn_groesse_wahrheit(pid, r["video_url"])   # Admin-API = Wahrheit, nicht der Edge-Cache
        if cb < 0:
            erg.append((pid, lb, "UEBERSPRUNGEN", "CDN nicht lesbar")); continue
        if lb == cb:
            continue
        print(f"{pid}: lokal {lb} B ≠ CDN {cb} B → CDN-Ersatz", flush=True)
        if not SCHARF:
            erg.append((pid, lb, "TROCKEN", f"CDN {cb} B")); continue
        try:
            neu_url = cdn_ersetzen(r["id"], pid, lokal, r["video_url"])
            n = zeile_ersetzen(r["id"], "ready", "ready", None, neu_url)
            erg.append((pid, lb, "ERSETZT", f"CDN neu {neu_url[-14:]}" + (" · Adresse nachgetragen" if n else " · ⚠️ Zeile nicht mehr ready")))
        except Exception as e:
            erg.append((pid, lb, "CDN-ERSATZ GESCHEITERT", str(e)[:160]))
    print("\nERGEBNIS:")
    for e in erg:
        print("  " + " · ".join(str(x) for x in e))
    print(f"FERTIG: {sum(1 for e in erg if e[2]=='ERSETZT')} ersetzt, {sum(1 for e in erg if e[2] not in ('ERSETZT','TROCKEN'))} nicht, "
          f"{sum(1 for e in erg if e[2]=='TROCKEN')} im Trockenlauf")


def selbsttest():
    """14.10.2026: Titelzeilen kommen aus automation/lib/reel_titel.mjs (eine Quelle mit dem Motor). Prüft (1) Kanarien mit
    festen Erwartungen, (2) dass der Motor die Funktionen IMPORTIERT und nicht wieder selbst definiert (sonst laufen zwei
    Fassungen auseinander), (3) dass keine Datei mehr Funktionen per Regex aus dem Motor kopiert, die PRAEP/kurzTitel brauchen."""
    fehler = 0
    def pr(name, ok):
        nonlocal fehler
        fehler += not ok
        print(f"  {'✓' if ok else '✗'} {name}")
    kan = {"Heizjacke mit USB für Damen und Herren": ["Heizjacke mit USB", "für Damen und Herren"],
           "Samtkleid mit Glockenärmeln und Stickerei": ["Samtkleid", "mit Glockenärmeln"],
           "Multifunktions-Haarklammern-Set aus Edelstahl mit Etui": ["Multifunktions-", "Haarklammern-Set aus Edelstahl"],
           "Löffelfuchs": ["Löffelfuchs", ""]}
    try:
        for t, soll in kan.items():
            pr(f"zeilen({t!r}) = {soll}", zeilen(t) == soll)
    except Exception as e:                       # genau der Fehler vom 14.10. (ReferenceError im node-Aufruf)
        pr(f"zeilen() läuft ({type(e).__name__})", False)
    motor = open(os.path.join(REPO, "automation", "cj_video_reel_engine.mjs"), encoding="utf-8").read()
    pr("Motor importiert kurzTitel/zeilen aus ./lib/reel_titel.mjs", "from './lib/reel_titel.mjs'" in motor)
    pr("Motor definiert zeilen()/kurzTitel() NICHT selbst", not re.search(r"^function (zeilen|kurzTitel)\(", motor, re.M))
    kopien = []
    for wurzel in ("automation", "tools"):
        for d, _, fs in os.walk(os.path.join(REPO, wurzel)):
            for f in fs:
                if f.endswith((".py", ".mjs", ".js")):
                    q = open(os.path.join(d, f), encoding="utf-8", errors="ignore").read()
                    if "cj_video_reel_engine.mjs" in q and re.search(r"function (zeilen|kurzTitel)\\\\?\(", q):
                        kopien.append(os.path.relpath(os.path.join(d, f), REPO))
    kopien = [k for k in kopien if k != "automation/reel/reel_neu_rendern.py"]
    pr(f"keine Regex-Kopie von zeilen/kurzTitel aus dem Motor ({', '.join(kopien) or '0'})", not kopien)
    # 14.10.2026: Queue-Schreiben über queue_csv — auf einer Temp-Kopie (nie die echte Queue): nur die Zielzeile ändert
    # sich, eine Zeile mit anderem Status bleibt, keine Nachbardatei bleibt liegen.
    global CSV
    echt, d = CSV, tempfile.mkdtemp(prefix="reelneu-test-")
    try:
        testkopie = CSV = os.path.join(d, "reels_seed.csv")   # eigener Name, damit queue_schreiber_wache keinen Rohschreiber meldet
        with open(testkopie, "w", encoding="utf-8") as f:
            f.write("id,scheduled_date,video_url,caption,hashtags,platforms,status,posted_at,post_url\n"
                    'cjreel-a,1,u1,"c,1",,"instagram,facebook",meisterwerk-tor-skip,,\n'
                    "cjreel-b,1,u2,c2,,instagram,ready,,\n")
        n = (zeile_ersetzen("cjreel-a", "meisterwerk-tor-skip", "ready", "neu", "u1-neu"),
             zeile_ersetzen("cjreel-b", "meisterwerk-tor-skip", "ready", None),
             status_setzen({"cjreel-b"}, "ready", "posted"))
        z = list(csv.reader(open(CSV, encoding="utf-8")))
        pr("zeile_ersetzen/status_setzen über queue_csv (Temp-Kopie)",
           n == (1, 0, 1) and len(z) == 3 and z[1][2:4] == ["u1-neu", "neu"] and z[1][5:7] == ["instagram,facebook", "ready"]
           and z[2][6] == "posted" and os.listdir(d) == ["reels_seed.csv"])
    except Exception as e:
        pr(f"zeile_ersetzen/status_setzen über queue_csv ({type(e).__name__}: {str(e)[:80]})", False)
    finally:
        CSV = echt
        import shutil
        shutil.rmtree(d, ignore_errors=True)
    # 20.12.2026 (Pruefer-Befund «BG_MODUS-Werte passen nicht»): Verdrahtung gegen make_reel.sh — jeder Wert, den dieser Lauf
    # setzen kann, steht dort im case (sonst exit 2 und check=True bricht den ganzen Lauf ab)
    mr = open(os.path.join(REPO, "automation", "reel", "make_reel.sh"), encoding="utf-8").read()
    bg_case = re.search(r'case "\$\{BG_MODUS:-blur\}" in(.*?)esac', mr, re.S)
    werte = set(re.findall(r"^\s*([a-z]+)\)", bg_case.group(1), re.M)) if bg_case else set()
    pr(f"BG_MODI {BG_MODI} ⊆ make_reel.sh case {sorted(werte)}", bool(werte) and set(BG_MODI) <= werte)
    hs_q = open(os.path.join(REPO, "automation", "reel", "hook_start.py"), encoding="utf-8").read()
    pr("hook_start.py liefert keinen Altwert «spiegel»", "'spiegel'" not in hs_q and '"spiegel"' not in hs_q)
    fps_case = re.search(r'case "\$FPS" in\s*\n\s*([0-9|]+)\)', mr)
    pr("make_reel.sh kennt FPS 25/30/50/60", bool(fps_case) and {"25", "30", "50", "60"} <= set(fps_case.group(1).split("|")))
    # Musik: gesperrte Stuecke nie, Rueckfall wechselt je pid UND innerhalb eines Laufs, erkanntes freies Stueck bleibt.
    # 20.12.2026 (Pruefer-Befund): zweimal — gegen einen ISOLIERTEN leeren Verlauf und gegen eine KOPIE des echten Verlaufs
    # (social/_musik_verlauf.txt; der echte wird nie beschrieben). Gruen nur in leerem social/ war der Fehler der Vorfassung.
    import shutil
    sperre = gesperrte_stuecke()
    frei = [x for x in sorted(os.listdir(os.path.join(REPO, "automation", "music"))) if x.endswith(".wav") and x not in sperre]
    pr(f"gesperrt ({len(sperre)}) gelesen", bool(sperre))
    echt = os.path.join(REPO, "social", "_musik_verlauf.txt")
    with tempfile.TemporaryDirectory() as td:
        leer = os.path.join(td, "leer.txt"); open(leer, "w").close()
        kopie = os.path.join(td, "echt.txt")
        if os.path.exists(echt):
            shutil.copyfile(echt, kopie)
        faelle = [("isoliert", leer)] + ([("echter Verlauf (Kopie)", kopie)] if os.path.exists(kopie) else [])
        pr("echter Verlauf vorhanden und mitgeprueft", len(faelle) == 2)
        for name, vp in faelle:
            vor = open(vp, "rb").read()
            for titel, pool_soll in (("Gartenschere mit Feder", None), ("Kabelhalter Set zu 6 Stück", None),
                                     ("Silbergrüne Sportuhr für Damen", {"luxe-epic-elegant.wav", "luxe-epic-glamour.wav",
                                                                       "luxe-epic-hero.wav", "luxe-epic-winter.wav"})):
                del _MUSIK_LAUF[:]
                reihe = [musik_pruefen("", f"cjreel-{k}", titel, verlauf_pfad=vp)[0] for k in range(30)]
                folgen = sum(1 for x, y in zip(reihe, reihe[1:]) if x == y)
                pr(f"[{name}] «{titel[:22]}»: {len(set(reihe))} Stuecke in 30 Rueckfaellen, {folgen}× gleich hintereinander, nie gesperrt",
                   len(set(reihe)) >= 2 and folgen == 0 and not (set(reihe) & sperre))
                if pool_soll:
                    pr(f"[{name}] Sportuhr → Schmuck-Pool ({sorted(set(reihe))})", set(reihe) <= pool_soll)
            if sperre:
                del _MUSIK_LAUF[:]
                g = sorted(sperre)[0]
                r1 = musik_pruefen(g, "cjreel-x1", "Gartenschere", verlauf_pfad=vp)[0]
                pr(f"[{name}] gesperrtes Stueck {g} → {r1} (nicht gesperrt)", r1 not in sperre)
            # Lauf → Verlauf: ein geschriebener Eintrag zaehlt im naechsten Lauf (neuer Prozess = leere _MUSIK_LAUF)
            del _MUSIK_LAUF[:]
            m1 = musik_pruefen("", "cjreel-v1", "Gartenschere mit Feder", verlauf_pfad=vp)[0]
            musik_verlauf_schreiben(m1, 0.0, "v1", "Gartenschere mit Feder", pfad=vp)
            del _MUSIK_LAUF[:]
            m2 = musik_pruefen("", "cjreel-v1", "Gartenschere mit Feder", verlauf_pfad=vp)[0]
            z = open(vp, encoding="utf-8").read().splitlines()[-1].split("\t")
            pr(f"[{name}] Verlaufszeile geschrieben ({z[1]} · {z[4]} · {z[7] if len(z) > 7 else '?'}) und naechster Lauf wechselt ({m1} → {m2})",
               z[1] == m1 and z[4] == "cjreel-v1" and "quelle:neurender" in z and m2 != m1)
            pr(f"[{name}] Datei nur angehaengt", open(vp, "rb").read().startswith(vor))
        if frei:
            del _MUSIK_LAUF[:]
            pr(f"erkanntes freies Stueck bleibt ({frei[0]})", musik_pruefen(frei[0], "cjreel-y", verlauf_pfad=leer)[0] == frei[0])
    del _MUSIK_LAUF[:]
    # Renderpfad: Fremdmarken-Tor nach dem Meisterwerk-Tor, BG ruhig bei Fremdtext, keine Stimme (Quelltext-Pruefung)
    src = open(os.path.abspath(__file__), encoding="utf-8").read()
    rb = src[src.index("\ndef render_eins("):src.index("\ndef messlauf(")]
    mb = src[src.index("\ndef main():"):]
    pr("render_eins: Fremdtext → BG ruhig; STIMME entfernt", 'bg = "ruhig"' in rb and '"STIMME"' in rb)
    pr("main() rendert nur ueber render_eins", "make_reel.sh" not in mb and "render_eins(" in mb)
    pr("render_eins: Reihenfolge im Code (nicht Docstring)", rb.index("hs = hook_start_info(") < rb.index('"bash", "automation/reel/make_reel.sh"')
       < rb.index('"automation/meisterwerk_tor.py"') < rb.index("fremdmarke_pruefen(out)"))
    # 21.12.2026 (Pruefer-Befund «Hook ohne Motor-Regeln»): EINE Hook-Pruefung fuer Motor und Neu-Render
    h, g = hook_neurender("10 Minuten, jeden Tag", "Haltungskorrektur Yoga-Rückenstab", "29.90", "1590231024234147840")
    pr(f"Hook: Yoga-Rückenstab «10 Minuten, jeden Tag» → «{h}» ({g})", h and "10" not in h and g.startswith("ersetzt"))
    pr("Hook: bestehender Hook bleibt", hook_neurender("Training ohne Studio?", "Yoga-Matte rutschfest", "24.90", "x")[1] == "alt besteht")
    def vor(text, a, b):
        return a in text and b in text and text.index(a) < text.index(b)
    pr("main(): Hook laeuft vor dem Render durch hook_neurender, Caption-Hook zieht mit",
       vor(mb, "= hook_neurender(hook_alt,", "status, info, det = render_eins(") and "caption_hook_setzen(cap, hook)" in mb
       and 'zeile_ersetzen(r["id"], "meisterwerk-tor-skip", "ready", neue_cap' in mb)
    msb = src[src.index("\ndef messlauf("):src.index("\ndef main():")]
    pr("messlauf(): dieselbe Hook-Pruefung", vor(msb, '= hook_neurender(j["hook_alt"]', "status, info, det = render_eins("))
    pr("kein zweiter Hook-Weg: render_eins bekommt nur den geprueften Hook (keine Caption-Zeile im Renderpfad)",
       "cap.split(" not in rb and mb.count("render_eins(") == 1)
    hk = subprocess.run([sys.executable, os.path.join(REPO, "automation", "reel", "reel_hook.py"), "--selbsttest"], capture_output=True,
                        text=True, timeout=600)
    pr(f"reel_hook.py --selbsttest (Gleichlauf py = Motor): {(hk.stdout.strip().splitlines() or ['?'])[-1]}", hk.returncode == 0)
    print(f"SELBSTTEST {'OK' if not fehler else f'ROT ({fehler})'}")
    return 1 if fehler else 0


def fremdmarke_pruefen(video):
    """automation/reel/fremdmarke.py wie im Motor: Exit 5 = Fremdmarke/Fremdpreis im Bild → (False, Liste); 0 sauber; 2 = kein Urteil
    (kein Schluessel/Netz) → (True, Hinweis) wie im Motor (die Jury am Poster bleibt Tor)."""
    fm = subprocess.run(["python3", os.path.join(REPO, "automation", "reel", "fremdmarke.py"), video], capture_output=True, text=True,
                        timeout=600)
    z = (fm.stdout or "").strip().split("\n")[-1] if fm.stdout else ""
    if fm.returncode == 5:
        return False, z[:200]
    return True, ("sauber" if fm.returncode == 0 else f"kein Urteil (Exit {fm.returncode})")


def _weg(p):
    try:
        os.unlink(p)
    except OSError:
        pass


def render_eins(quelle, out, titel, preis, hook, stueck, ein, cap="", pid="", original_suchen=True):
    """EIN Reel ueber den Bestandspfad rendern — derselbe Weg fuer main() (SCHARF) und --quelle (Messlauf ohne Queue/CDN).
    Reihenfolge (Skill videoschnitt Regel 5/6): hook_start (Fremdtext/Fremdpreis/Fremdlogo-Tor VOR dem Render: verwerfen → nichts
    gerendert) → make_reel.sh (BG_MODUS aus der Analyse: ruhig, sobald die Quelle irgendwo Fremdtext traegt) → meisterwerk_tor
    (PREIS_SOLL) → fremdmarke.py (Exit 5 → verworfen). → (status, info, details); status "OK" = Datei `out` bestanden."""
    d = dauer(quelle)
    hs = hook_start_info(quelle, d)
    if hs is None:
        return "EINSTIEG-NICHT-MESSBAR", "hook_start.py ohne Ergebnis (OCR/Datei) — nicht gerendert", {}
    if hs.get("verwerfen"):
        return "QUELLE-FREMDTEXT", str(hs.get("grund", ""))[:200], {"hs": hs}
    # 20.12.2026: schwache Quelle (< 720 px kurze Seite) → das Shopify-Original versuchen; nur nehmen, wenn es GROESSER ist
    # (Betreiber «besseres Original suchen, sonst markieren»). Gemessen wird an der Datei (hook_start.quelle_technik).
    qq = quelle
    if original_suchen and hs.get("schwach") and not qq.startswith("/tmp/reel_quellen/"):
        hd3 = re.search(r"/products/([a-z0-9-]+)", cap or "")
        alt = shopify_quelle(hd3.group(1) if hd3 else "", pid)
        if alt:
            hs2 = hook_start_info(alt[0], dauer(alt[0]))
            if hs2 and not hs2.get("verwerfen") and (hs2.get("kurze_seite") or 0) > (hs.get("kurze_seite") or 0):
                qq, hs = alt[0], hs2
    schwach_txt = f" · Quelle {hs.get('kurze_seite')} px (schwach)" if hs.get("schwach") else ""
    st = hs["start"]
    bg = hs.get("bg_modus") if hs.get("bg_modus") in BG_MODI else "ruhig"     # make_reel.sh kennt nur blur|ruhig (sonst exit 2)
    if hs.get("fremdtext"):
        bg = "ruhig"                  # Fremdtext irgendwo in der Quelle → nie gespiegelt (kein doppelter Untertitel im Blur)
    env = {**os.environ, "START": str(st), "MUSIK_START": str(ein), "BG_MODUS": bg}
    for k in ("STIMME", "FPS"):
        env.pop(k, None)              # Betreiber 20.12.: keine Stimme; FPS nur aus der Messung unten
    if hs.get("fps"):
        env["FPS"] = str(int(hs["fps"]))          # 60/50 nur bei echten 50/60-fps-Quellen; hochgerechnete Quelle zurueck auf 30/25/24
    det = dict(start=st, bg=bg, fps=env.get("FPS", "Quell"), schwach_txt=schwach_txt, quelle=qq, hs=hs, breite=0)
    subprocess.run(["bash", "automation/reel/make_reel.sh", qq, out, *zeilen(titel), f"CHF {preis}", hook, "automation/music/" + stueck],
                   env=env, check=True, capture_output=True, timeout=900)
    tor = subprocess.run(["python3", "automation/meisterwerk_tor.py", out], env={**os.environ, "PREIS_SOLL": preis},
                         capture_output=True, text=True, timeout=900)
    det["breite"] = fensterbreite(out)
    det["tor"] = tor.stdout.strip()[-300:]
    if tor.returncode != 0:
        _weg(out)                     # durchgefallen = keine Datei (vorher in main: os.unlink(tmp))
        return "TOR-DURCHGEFALLEN", tor.stdout.strip()[-200:], det
    ok, fm = fremdmarke_pruefen(out)
    det["fremdmarke"] = fm
    if not ok:
        _weg(out)
        return "FREMDMARKE", fm, det
    return "OK", "", det


def messlauf():
    """--quelle <mp4> --titel T --preis 24.90 --hook H --pid P --out <mp4>: EIN Reel ueber render_eins() (derselbe Pfad wie SCHARF),
    ohne Queue, CDN und Shopify. Musik: Rueckfall-Wahl (musik_pruefen) gegen MUSIK_VERLAUF; mehrere --quelle-Laeufe in EINEM Prozess
    ueber --liste <json> ([{quelle,titel,preis,hook,pid,out}]) — so zeigt sich die Lauf-Rotation. Ausgabe: je Reel eine JSON-Zeile."""
    a = sys.argv
    def arg(n, d=""):
        return a[a.index(n) + 1] if n in a else d
    if "--liste" in a:
        auftraege = json.load(open(arg("--liste"), encoding="utf-8"))
    else:
        auftraege = [dict(quelle=arg("--quelle"), titel=arg("--titel"), preis=arg("--preis"), hook=arg("--hook"), pid=arg("--pid", "test"),
                          out=arg("--out", "/tmp/reelneu_test.mp4"))]
    for j in auftraege:
        j["hook_alt"] = j.get("hook", "")
        j["hook"], j["hook_grund"] = hook_neurender(j["hook_alt"], j["titel"], j["preis"], j["pid"])   # dieselbe Pruefung wie main()
        stueck, ein_wahl = musik_pruefen("", j["pid"], j["titel"])
        ein = ein_wahl if ein_wahl is not None else \
            json.load(open("automation/music/_einstiege.json")).get(stueck, {}).get("einstiege", [0])[0]
        try:
            status, info, det = render_eins(j["quelle"], j["out"], j["titel"], j["preis"], j["hook"], stueck, ein, pid=j["pid"],
                                            original_suchen=False)
        except subprocess.CalledProcessError as e:
            status, info, det = "RENDER-FEHLER", (e.stderr or b"")[-200:].decode("utf-8", "replace"), {}
        hs = det.pop("hs", {}) if det else {}
        print(json.dumps(dict(pid=j["pid"], status=status, info=info, hook=j["hook"], hook_alt=j["hook_alt"], hook_grund=j["hook_grund"],
                              musik=stueck, musik_start=ein, out=j["out"] if status == "OK" else "",
                              fremdtext=(hs or {}).get("fremdtext"), **{k: v for k, v in (det or {}).items() if k != "schwach_txt"}),
                         ensure_ascii=False), flush=True)
    return 0


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--quelle" in sys.argv or "--liste" in sys.argv:
        sys.exit(messlauf())
    if MODUS == "cdn":
        return modus_cdn()
    rows = list(csv.DictReader(open("automation/reels_seed.csv")))
    erg = []
    for r in rows:
        soll = {"hook": "meisterwerk-tor-skip", "preis": "preis-veraltet-skip"}.get(MODUS, "ready")
        if r.get("status") != soll or not r["id"].startswith("cjreel-"):
            continue
        pid = r["id"][len("cjreel-"):]
        lokal = f"social/reels/reel_{pid}.mp4"
        if not os.path.exists(lokal):
            if MODUS != "preis":
                continue
            b = 0      # 02.10.2026: Preis-Reparatur braucht das alte Reel nicht (Quelle reicht), nur Musik-Erkennung fällt weg
        else:
            b = fensterbreite(lokal)
        if MODUS == "fenster" and b >= MIN_BREITE:
            continue
        q = sorted(glob.glob(f"auftraege/ergebnis/*-rq-{pid.lower()}.mp4"))
        cap = r["caption"]
        hook = re.sub(r"\s*👀\s*$", "", cap.split("\n")[0]).strip()
        m = re.search(r"«([^»]+)»", cap); titel = m.group(1) if m else ""
        p = re.search(r"CHF (\d+\.\d\d)", cap); preis = p.group(1) if p else ""
        hook_alt = hook
        if MODUS == "preis":
            hd = re.search(r"/products/([a-z0-9-]+)", cap)
            lp = live_preis(hd.group(1)) if hd else None
            if not lp or lp[0] != "ACTIVE":
                erg.append((pid, b, "UEBERSPRUNGEN", "kein Live-Preis" if not lp else f"Produkt {lp[0]}")); continue
            if lp[1] != lp[2]:
                erg.append((pid, b, "UEBERSPRUNGEN", f"Preisspanne {lp[1]}–{lp[2]} (Variantenpreise) — von Hand")); continue
            preis = lp[1]; cap = caption_preis(cap, preis)
        if not q:
            hd2 = re.search(r"/products/([a-z0-9-]+)", cap)
            q = shopify_quelle(hd2.group(1) if hd2 else "", pid)
        if not (q and titel and preis):
            erg.append((pid, b, "UEBERSPRUNGEN", "keine Quelle" if not q else "Caption ohne Titel/Preis")); continue
        mus = subprocess.run(["python3", "automation/music/produce/musik_erkennen.py", lokal], capture_output=True,
                             text=True).stdout.split("\t") if os.path.exists(lokal) else []
        stueck = mus[1] if len(mus) >= 5 and mus[4].strip() == "sicher" else ""
        stueck, ein_wahl = musik_pruefen(stueck, pid, titel)
        ein = ein_wahl if ein_wahl is not None else \
            json.load(open("automation/music/_einstiege.json")).get(stueck, {}).get("einstiege", [0])[0]
        # Hook durch die Motor-Pruefung (nach einer Preis-Reparatur mit dem NEUEN Preis; «ab CHF» = Spanne → kein Anlass-Hook)
        hook, hook_grund = hook_neurender(hook_alt, titel, caption_teile(cap)[2] if MODUS != "preis" else float(preis), pid)
        if hook != hook_alt:
            cap = caption_hook_setzen(cap, hook)
        z1, z2 = zeilen(titel)
        print(f"{pid}: Fenster {b} px → neu · «{titel[:40]}» CHF {preis} · Hook «{hook}» ({hook_grund}) · {stueck} ab {ein}s", flush=True)
        if not SCHARF:
            erg.append((pid, b, "TROCKEN", "")); continue
        tmp = f"/tmp/reelneu_{pid}.mp4"
        status, info, det = render_eins(q[0], tmp, titel, preis, hook, stueck, ein, cap=cap, pid=pid)
        if status != "OK":
            erg.append((pid, b, status, info)); continue
        nb = det["breite"]; st = det["start"]; bg = det["bg"]; schwach_txt = det["schwach_txt"]; fps_txt = det["fps"]
        os.replace(tmp, lokal)
        if ein_wahl is not None:      # neu gewaehltes Stueck (Rueckfall) → Verlauf, damit der naechste Lauf weiterrotiert
            try:
                musik_verlauf_schreiben(stueck, ein, pid, titel)
            except OSError as e:
                print(f"   ⚠ Musik-Verlauf nicht geschrieben: {e}", flush=True)
        # 05.10.2026: zeigt die Zeile aufs CDN, muss die CDN-Kopie mit — sonst posten die Poster das alte Video (alter Preis).
        neue_url = None; cdn_info = ""
        if ist_cdn(r.get("video_url")):
            try:
                neue_url = cdn_ersetzen(r["id"], pid, lokal, r["video_url"]); cdn_info = f" · CDN {neue_url[-14:]}"
            except Exception as e:
                erg.append((pid, b, "CDN-ERSATZ GESCHEITERT", f"lokal neu, Status bleibt {soll}: {str(e)[:140]}")); continue
        try:
            neue_cap = cap if cap != r["caption"] else None          # Hook ersetzt → Caption-Hook mit (Video und Text gleich)
            if MODUS == "hook":
                zurueck = zeile_ersetzen(r["id"], "meisterwerk-tor-skip", "ready", neue_cap, neue_url)
            elif MODUS == "preis":
                zurueck = zeile_ersetzen(r["id"], "preis-veraltet-skip", "ready", cap, neue_url)
            else:
                zurueck = zeile_ersetzen(r["id"], "ready", "ready", neue_cap, neue_url) if (neue_url or neue_cap) else 0
        except RuntimeError as e:
            # 14.10.2026 (Prüfer): Queue-Sperre belegt / Datei halb — nicht den ganzen Lauf abbrechen; neue URL steht im CDN-Ledger
            erg.append((pid, b, "ZEILE NICHT NACHGETRAGEN", f"{neue_url or 'lokal'} · {str(e)[:120]}")); continue
        erg.append((pid, b, "ERSETZT", f"neu {nb} px · Einstieg {st}s · {bg} · {fps_txt}-fps · {stueck}{schwach_txt}{cdn_info}"
                    + (f" · Hook «{hook_alt}» → «{hook}»" if hook != hook_alt else "")
                    + (" · wieder ready" if zurueck and MODUS in ("hook", "preis") else "")))
    print("\nERGEBNIS:")
    for e in erg:
        print("  " + " · ".join(str(x) for x in e))
    print(f"FERTIG: {sum(1 for e in erg if e[2]=='ERSETZT')} ersetzt, {sum(1 for e in erg if e[2]!='ERSETZT' and e[2]!='TROCKEN')} nicht, "
          f"{sum(1 for e in erg if e[2]=='TROCKEN')} im Trockenlauf")


if __name__ == "__main__":
    main()
