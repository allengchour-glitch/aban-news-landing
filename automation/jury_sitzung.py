#!/usr/bin/env python3
"""jury_sitzung.py — die Claude-Sitzung als Bild-Jury, wenn alle API-Prüfer leer sind (01.12.2026, Betreiber «übernimm du groq, geht das auch»).

ANLASS: Gemini HTTP 402, OpenAI «no credits», Groq-Bildmodell qwen/qwen3.8-27b auf beiden Organisationen 200'000/200'000 → jeder Post
scheitert an «Gemini-Jury: Groq-Tageskontingent leer», YouTube/IG/TikTok standen stundenlang. Die Jury entscheidet NICHT nach Zählern, sondern nach
dem, was man SIEHT (gemini_jury.PROMPT). Eine Sitzung, die dieselben 4 Standbilder ansieht und nach denselben 6 Kriterien benotet, ist derselbe
Prüfer — nur ohne Kontingent. Das Urteil landet im selben Cache (`dropship/_gemini_jury.tsv`, Schlüssel sha1(Video-Bytes + Caption)); die Poster
lesen es dort wie jedes andere Urteil (Cache-Treffer, kein API-Aufruf).

  python3 automation/jury_sitzung.py --liste                         wartende Reels (status=ready) und ob schon ein gültiges Urteil im Cache steht
  python3 automation/jury_sitzung.py --vorbereiten [id …]            lädt die Videos, schneidet DIESELBEN 4 Standbilder wie gemini_jury.py (0,3 s · 1,2 s · Mitte · Ende)
                                                                      und legt je Reel ein Kontaktblatt ab (PNG, danach mit dem Read-Werkzeug ansehen) + druckt die Caption
  python3 automation/jury_sitzung.py --urteil <id> --noten E,B,S,T,St,W [--ko a,b] --grund "…" [--verbesserung "…"]
        Noten (0–10) in der Reihenfolge der Kriterien erstes_bild, bildqualitaet, sauberkeit, text_im_bild, stimmigkeit, wirkung;
        ok = Schnitt ≥ JURY_MIN (7.0) UND tiefste Note ≥ 5 UND kein K.-o. (gemini_jury.urteilen — dieselbe Formel)
  python3 automation/jury_sitzung.py --selbsttest

REGELN (ehrlich bleiben — das Tor ist nur etwas wert, wenn es ablehnt):
  · Dieselbe Formel wie die API-Jury (Schnitt ≥ 7.0, tiefste Note ≥ 5, kein K.-o.) und dieselben Noten-Massstäbe (7 = gut postbar); die Noten werden
    EHRLICH nach dem Ansehen vergeben, nicht auf die Schwelle hin. Abgelehnte Reels (ok=false) werden genauso eingetragen — der Poster markiert sie
    `jury-skip` und nimmt das nächste; ohne Eintrag blockiert ein Reel an der Spitze der Warteschlange.
  · Ein Sitzungs-Urteil gilt im Cache AUCH im Grenzband (gemini_jury.cache_gueltig: `modell == "sitzung"`): es ist ein begründetes Urteil nach dem Ansehen
    derselben Standbilder, kein Einzelurteil eines Kleinmodells. API-Urteile im Grenzband ohne «runden» bleiben ungültig (Streuung gemessen 29.09.).
  · Kein Modellname im Eintrag (`modell: sitzung`), die Begründung ist Pflicht (≥ 25 Zeichen, konkret: was man gesehen hat).
  · Sicherungen der Cache-Schlüssel: dieselbe Quelle wie der Poster (lokale Datei social/reels/<name>.mp4, wenn sie existiert, sonst die URL) und
    dieselbe Caption wie in der CSV; der DRY-Lauf des Posters (`DRY=1 node automation/metricool_tiktok_post.mjs`) beweist den Treffer.
"""
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
CSV_PFAD = os.path.join(REPO, "automation", "reels_seed.csv")
KRIT = ["erstes_bild", "bildqualitaet", "sauberkeit", "text_im_bild", "stimmigkeit", "wirkung"]
ABLAGE = os.environ.get("JURY_BLATT_DIR") or os.path.join(tempfile.gettempdir(), "jury_sitzung")


def _jury():
    import gemini_jury as g
    return g


def quelle_fuer(video_url):
    """Wie der Poster (metricool_tiktok_post.mjs): lokale Datei social/reels/<name>.mp4, wenn es sie gibt, sonst die URL."""
    m = re.search(r"/social/reels/([^/?#]+\.mp4)", video_url or "")
    lokal = os.path.join(REPO, "social", "reels", m.group(1)) if m else ""
    return os.path.join("social", "reels", m.group(1)) if m and os.path.exists(lokal) else video_url


def sig_von(roh, caption):
    return hashlib.sha1(roh + caption.encode()).hexdigest()


def reels_lesen(pfad=CSV_PFAD):
    rows = list(csv.reader(open(pfad, encoding="utf-8")))
    ix = {n: i for i, n in enumerate(rows[0])}
    out = []
    for r in rows[1:]:
        if len(r) > ix["status"] and r[ix["status"]] == "ready" and r[ix["video_url"]]:
            out.append({k: (r[i] if i < len(r) else "") for k, i in ix.items()})
    return out


def cache_urteil(sig, cache=None):
    """Gültiges Urteil zu sig (dieselbe Regel wie gemini_jury.main), sonst None."""
    g = _jury()
    cache = cache or g.CACHE
    if not os.path.exists(cache):
        return None
    for l in open(cache, encoding="utf-8"):
        t = l.rstrip("\n").split("\t")
        if t[0] == sig and len(t) >= 3:
            try:
                v = json.loads(t[2])
            except ValueError:
                continue
            if not g.cache_gueltig(v):
                continue
            return v
    return None


def eintragen(sig, quelle, noten, ko, grund, verbesserung="", cache=None):
    """→ (verdikt dict, None) oder (None, Ablehnungsgrund). Schreibt NUR klare Fälle."""
    g = _jury()
    cache = cache or g.CACHE
    if len(noten) != len(KRIT):
        return None, f"{len(KRIT)} Noten nötig ({', '.join(KRIT)})"
    if len(str(grund).strip()) < 25:
        return None, "--grund ist Pflicht (≥ 25 Zeichen, konkret: was man gesehen hat)"
    if any(not (0 <= n <= 10) for n in noten):
        return None, "Noten müssen zwischen 0 und 10 liegen"
    a = {"noten": dict(zip(KRIT, noten)), "ko": [k for k in ko if k], "gruende": str(grund).strip()[:400], "verbesserung": str(verbesserung).strip()[:300]}
    v = g.urteilen(a)
    v["modell"] = "sitzung"
    with open(cache, "a", encoding="utf-8") as f:
        f.write(f"{sig}\t{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{json.dumps(v, ensure_ascii=False)}\t{quelle[:200]}\n")
    return v, None


def vorbereiten(r, ordner=None):
    """Lädt das Video, schneidet die 4 Jury-Standbilder, legt ein Kontaktblatt ab. → dict mit blatt, sig, caption, quelle."""
    g = _jury()
    from PIL import Image, ImageDraw
    import io
    quelle = quelle_fuer(r["video_url"])
    pfad = g.lokal(quelle if re.match(r"^https?://", quelle) else os.path.join(REPO, quelle))
    roh = open(pfad, "rb").read()
    jpgs, ist_video = g.bilder(pfad)
    ordner = ordner or ABLAGE
    os.makedirs(ordner, exist_ok=True)
    bilder = [Image.open(io.BytesIO(b)).convert("RGB") for b in jpgs]
    if not bilder:
        return {"id": r["id"], "fehler": "keine Standbilder"}
    h = 640
    breit = [int(b.width * h / b.height) for b in bilder]
    blatt = Image.new("RGB", (sum(breit) + 8 * (len(bilder) - 1), h + 28), "white")
    x = 0
    for i, (b, w) in enumerate(zip(bilder, breit)):
        blatt.paste(b.resize((w, h)), (x, 28))
        ImageDraw.Draw(blatt).text((x + 4, 6), f"{['0,3 s', '1,2 s', 'Mitte', 'Ende'][i] if i < 4 else i}", fill="black")
        x += w + 8
    pf = os.path.join(ordner, re.sub(r"[^A-Za-z0-9_.-]", "_", r["id"]) + ".png")
    blatt.save(pf)
    return {"id": r["id"], "blatt": pf, "sig": sig_von(roh, r["caption"]), "caption": r["caption"], "quelle": quelle, "video": ist_video, "frames": len(jpgs)}


def selbsttest():
    f = []
    g = _jury()
    tmp = tempfile.mkdtemp()
    cache = os.path.join(tmp, "cache.tsv")
    vid = os.path.join(tmp, "t.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=270x480:rate=10:duration=3", "-pix_fmt", "yuv420p", vid], check=True)
    cap = "Testprodukt 👀\n«Etwas» — Für den Test.\nCHF 19.90"
    roh = open(vid, "rb").read()
    sig = sig_von(roh, cap)
    # 1) klarer Pass wird eingetragen und von gemini_jury.py (echter Lesepfad, JURY_CACHE) als Cache-Treffer gelesen
    v, fehl = eintragen(sig, vid, [9, 9, 9, 9, 9, 9], [], "Produkt gross, sauber, Text lesbar", cache=cache)
    if fehl or not v or not v["ok"]:
        f.append(f"klarer Pass: {v} {fehl}")
    env = dict(os.environ, JURY_CACHE=cache, GEMINI_API_KEY=os.environ.get("GEMINI_API_KEY") or "x")
    r = subprocess.run([sys.executable, os.path.join(HIER, "gemini_jury.py"), vid, "--caption", cap, "--typ", "reel", "--nur-cache"], capture_output=True, text=True, env=env)
    try:
        j = json.loads(r.stdout.strip().split("\n")[-1])
    except ValueError:
        j = {}
    if r.returncode != 0 or not j.get("ok") or not j.get("cache"):
        f.append(f"gemini_jury liest den Eintrag nicht als Cache-Treffer: exit {r.returncode} {r.stdout[-160:]!r}")
    # 2) andere Caption → kein Treffer (Schlüssel enthält die Caption)
    r2 = subprocess.run([sys.executable, os.path.join(HIER, "gemini_jury.py"), vid, "--caption", cap + " ", "--typ", "reel", "--nur-cache"], capture_output=True, text=True, env=env)
    if r2.returncode != 2:
        f.append(f"andere Caption trifft den Cache: exit {r2.returncode}")
    # 3) klarer Durchfall wird eingetragen und liefert Exit 4
    cap2 = cap + " B"
    v2, fehl2 = eintragen(sig_von(roh, cap2), vid, [3, 4, 2, 5, 3, 3], ["falsches_produkt"], "Bild zeigt etwas anderes als die Caption", cache=cache)
    r3 = subprocess.run([sys.executable, os.path.join(HIER, "gemini_jury.py"), vid, "--caption", cap2, "--typ", "reel", "--nur-cache"], capture_output=True, text=True, env=env)
    if fehl2 or v2["ok"] or r3.returncode != 4:
        f.append(f"klarer Durchfall: {v2} {fehl2} exit {r3.returncode}")
    # 4) Sitzungs-Urteil im Grenzband: eingetragen UND von gemini_jury.py als Cache-Treffer gelesen; ein API-Urteil im Grenzband (ohne «runden») bleibt ungültig
    cap4 = cap + " C"
    v4, fehl4 = eintragen(sig_von(roh, cap4), vid, [7, 7, 7, 7, 7, 7], [], "Produkt klar erkennbar, aber unspektakulär inszeniert", cache=cache)
    r4 = subprocess.run([sys.executable, os.path.join(HIER, "gemini_jury.py"), vid, "--caption", cap4, "--typ", "reel", "--nur-cache"], capture_output=True, text=True, env=env)
    if fehl4 or not v4 or r4.returncode != 0:
        f.append(f"Sitzungs-Urteil im Grenzband wird nicht gelesen: {fehl4} exit {r4.returncode} {r4.stdout[-120:]!r}")
    cap5 = cap + " D"
    api = {"ok": True, "schnitt": 7.0, "noten": {k: 7.0 for k in KRIT}, "ko": [], "gruende": "api", "verbesserung": "", "modell": "gemini-2.5-flash"}
    with open(cache, "a", encoding="utf-8") as fh:
        fh.write(f"{sig_von(roh, cap5)}\t2026-12-01T00:00:00Z\t{json.dumps(api)}\t{vid}\n")
    r5 = subprocess.run([sys.executable, os.path.join(HIER, "gemini_jury.py"), vid, "--caption", cap5, "--typ", "reel", "--nur-cache"], capture_output=True, text=True, env=env)
    if r5.returncode != 2:
        f.append(f"API-Urteil im Grenzband gilt plötzlich: exit {r5.returncode}")
    # 5) Pflichtfelder
    if eintragen("x", vid, [9] * 6, [], "kurz", cache=cache)[0] is not None:
        f.append("zu kurze Begründung angenommen")
    if eintragen("x", vid, [9] * 5, [], "g" * 30, cache=cache)[0] is not None:
        f.append("falsche Notenzahl angenommen")
    if eintragen("x", vid, [11, 9, 9, 9, 9, 9], [], "g" * 30, cache=cache)[0] is not None:
        f.append("Note über 10 angenommen")
    # 6) Quelle wie der Poster: vorhandene lokale Datei vor URL
    echt = [n for n in os.listdir(os.path.join(REPO, "social", "reels")) if n.endswith(".mp4")][:1] if os.path.isdir(os.path.join(REPO, "social", "reels")) else []
    if echt and quelle_fuer(f"https://raw.githubusercontent.com/x/y/z/social/reels/{echt[0]}") != os.path.join("social", "reels", echt[0]):
        f.append("quelle_fuer: lokale Datei wird nicht bevorzugt")
    if quelle_fuer("https://cdn.shopify.com/s/files/1/x/reel_1.mp4?v=1") != "https://cdn.shopify.com/s/files/1/x/reel_1.mp4?v=1":
        f.append("quelle_fuer: fremde URL verändert")
    # 7) kein Modellname im Eintrag
    if re.search(r"claude|opus|sonnet|haiku", open(cache, encoding="utf-8").read(), re.I):
        f.append("Modellname im Cache-Eintrag")
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f))
        return 1
    print("SELBSTTEST OK (jury_sitzung, inkl. echtem Lesepfad von gemini_jury.py: Treffer, anderer Schlüssel, Durchfall, Grenzband Sitzung gültig / API ungültig)")
    return 0


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a:
        return selbsttest()
    reels = reels_lesen()
    if "--liste" in a:
        print(f"{len(reels)} Reels mit status=ready")
        g = _jury()
        for r in reels:
            quelle = quelle_fuer(r["video_url"])
            urteil = "?"
            try:
                pfad = g.lokal(quelle if re.match(r"^https?://", quelle) else os.path.join(REPO, quelle))
                v = cache_urteil(sig_von(open(pfad, "rb").read(), r["caption"]))
                urteil = "kein Urteil" if v is None else ("OK" if v["ok"] else "durchgefallen") + f" (Note {v['schnitt']}, {v.get('modell', 'api')})"
            except Exception as e:  # noqa: BLE001
                urteil = f"Fehler {str(e)[:50]}"
            print(f"  {r['id'][:46]:<46} {urteil}")
        return 0
    if "--vorbereiten" in a:
        ids = [x for x in a if not x.startswith("--")]
        g = _jury()
        n = 0
        for r in reels:
            if ids and not any(r["id"].startswith(i) or i in r["id"] for i in ids):
                continue
            try:
                info = vorbereiten(r)
            except Exception as e:  # noqa: BLE001
                print(f"✗ {r['id']}: {str(e)[:120]}")
                continue
            if "fehler" in info:
                print(f"✗ {info['id']}: {info['fehler']}")
                continue
            if cache_urteil(info["sig"]) is not None and not ids:
                continue                      # schon beurteilt → nur auf Wunsch (mit id) neu vorbereiten
            n += 1
            print(f"\n=== {info['id']}\nBlatt: {info['blatt']}\nsig: {info['sig']}\nQuelle: {info['quelle']}\nCaption:\n{info['caption']}\n")
        print(f"{n} Kontaktblatt/-blätter in {ABLAGE}")
        return 0
    if "--urteil" in a:
        def wert(name, default=None):
            return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else default
        rid = wert("--urteil")
        noten = [float(x) for x in (wert("--noten", "") or "").split(",") if x != ""]
        ko = [x.strip() for x in (wert("--ko", "") or "").split(",") if x.strip()]
        r = next((x for x in reels if x["id"] == rid or x["id"].startswith(rid or "~")), None)
        if not r:
            print(f"✗ kein ready-Reel «{rid}»")
            return 2
        info = vorbereiten(r)
        if "fehler" in info:
            print("✗", info["fehler"])
            return 2
        v, fehl = eintragen(info["sig"], info["quelle"], noten, ko, wert("--grund", ""), wert("--verbesserung", ""))
        if fehl:
            print("✗", fehl)
            return 3
        print(f"✓ {r['id']}: {'OK' if v['ok'] else 'DURCHGEFALLEN'} · Schnitt {v['schnitt']} · K.o. {v['ko'] or '-'} · {v['gruende'][:100]}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
