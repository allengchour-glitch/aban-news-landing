#!/usr/bin/env python3
"""post_adressen_nachtrag.py — öffentliche Post-Adressen zu Metricool-Posts nachtragen (15.12.2026, Musik-Workflow Schritt 5a).

ANLASS (gemessen 15.12.): Seit dem Ende des Meta-Datenzugangs (05.10.) plant metricool_tiktok_post.mjs NETZ=instagram die IG/FB-Reels
über Metricool und schreibt in automation/reels_seed.csv nur «metricool:<id> fb:<id>» — 67 von 67 Zeilen «posted-instagram»
(06.10.–15.12.) ohne Instagram-Adresse. social_lernen.mjs verknüpft IG-Beobachtungen über den Kurzcode (instagram.com/reel/<code>)
mit der Reel-ID → seit 06.10. hatte KEIN IG-Reel eine Reel-ID, also keine Musik, kein Thema aus dem Verlauf. Die PRUEFEN=1-Nachmessung
des Posters trägt nur TikTok/YouTube nach (Muster ^metricool:\\d+$, Fenster 4 Tage).

Dieser Nachtrag liest den Metricool-PLANER (nur GET, schreibt nichts in Metricool), sucht zu jeder offenen Zeile den Post und schreibt
die öffentliche Adresse in social/_post_adressen.tsv (eigene Datei, nur dieses Skript schreibt sie; reels_seed.csv bleibt unberührt,
damit Kadenz-Wache/Ampel/Poster unverändert bleiben):

    reel_id · netz · metricool_id · public_url · termin_utc · nachgetragen_utc

social_lernen.mjs liest die Datei zusätzlich zu post_url (ig:<kurzcode> / tt:<videoId>) und ruft diesen Nachtrag vor jedem Lauf auf.

    python3 automation/post_adressen_nachtrag.py               # nachtragen
    python3 automation/post_adressen_nachtrag.py --trocken     # nur zeigen
    python3 automation/post_adressen_nachtrag.py --messen      # IG-Reels (Metricool-Analyse) mit/ohne Reel-ID, vorher (nur CSV) / nachher (CSV + TSV)
    python3 automation/post_adressen_nachtrag.py --selbsttest  # ohne Netz, mit Gegenprobe
"""
import csv
import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.request

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CSV = os.path.join(REPO, "automation", "reels_seed.csv")
TSV = os.path.join(REPO, "social", "_post_adressen.tsv")
BASE = "https://app.metricool.com/api"
NETZE = {"posted-instagram": "instagram", "posted-tiktok": "tiktok"}
FENSTER_TAGE = 14          # Planer-Abfrage in Stücken (Dezember: 147 Posts in 16 Tagen)
VOR_TAGE, NACH_TAGE = 2, 6  # posted_at = Planungszeit; Vorlauf-Slots liegen bis ~5 Tage danach
MAX_TAGE = 150
IG_KC = re.compile(r"instagram\.com/(?:reel|reels|p)/([\w-]+)")
TT_VID = re.compile(r"tiktok\.com/@[^/\s]+/video/(\d+)")


def hat_adresse(netz, post_url):
    return bool((IG_KC if netz == "instagram" else TT_VID).search(post_url or ""))


def offene(rows, schon):
    """rows = dicts aus reels_seed.csv · schon = {(reel_id, netz)} aus der TSV → [(reel_id, netz, mc_id, posted_at_ms)]"""
    aus = []
    for r in rows:
        netz = NETZE.get((r.get("status") or "").strip())
        if not netz:
            continue
        rid, pu = (r.get("id") or "").strip(), (r.get("post_url") or "")
        m = re.match(r"^\s*metricool:(\d+)", pu)
        if not rid or not m or hat_adresse(netz, pu) or (rid, netz) in schon:
            continue
        try:
            t = dt.datetime.fromisoformat((r.get("posted_at") or "").replace("Z", "+00:00")).timestamp() * 1000
        except ValueError:
            continue
        aus.append((rid, netz, m.group(1), t))
    return aus


def fenster(offen, jetzt_ms):
    """Planer-Zeitfenster (Datum von/bis, je ≤ FENSTER_TAGE), die alle offenen Zeilen abdecken."""
    if not offen:
        return []
    tag = 86400000
    von = max(min(o[3] for o in offen) - VOR_TAGE * tag, jetzt_ms - MAX_TAGE * tag)
    bis = min(max(o[3] for o in offen) + NACH_TAGE * tag, jetzt_ms + 2 * tag)
    aus, a = [], von
    while a < bis:
        b = min(a + FENSTER_TAGE * tag, bis)
        aus.append((dt.datetime.utcfromtimestamp(a / 1000).strftime("%Y-%m-%d"), dt.datetime.utcfromtimestamp(b / 1000).strftime("%Y-%m-%d")))
        a = b + tag
    return aus


def zuordnen(offen, planer):
    """planer = Liste Metricool-Planer-Posts → [(reel_id, netz, mc_id, url, termin)] für PUBLISHED mit publicUrl des Netzes."""
    nach_id = {str(p.get("id")): p for p in planer}
    aus = []
    for rid, netz, mid, _ in offen:
        p = nach_id.get(mid)
        if not p:
            continue
        prov = next((x for x in p.get("providers") or [] if x.get("network") == netz), None)
        url = (prov or {}).get("publicUrl") or ""
        if (prov or {}).get("status", "").upper() != "PUBLISHED" or not hat_adresse(netz, url):
            continue
        pd = p.get("publicationDate") or {}
        termin = (pd.get("dateTime") if isinstance(pd, dict) else pd) or ""
        aus.append((rid, netz, mid, url, str(termin)))
    return aus


def tsv_lesen(pfad=TSV):
    out = {}
    try:
        for z in open(pfad, encoding="utf-8"):
            f = z.rstrip("\n").split("\t")
            if len(f) >= 4 and f[0] and f[3]:
                out[(f[0], f[1])] = f
    except OSError:
        pass
    return out


def token():
    t = os.environ.get("METRICOOL_USER_TOKEN", "").strip()
    if t:
        return t
    try:
        m = re.search(r"METRICOOL_USER_TOKEN=([^\s'\"]+)", open("/tmp/metricool.env", encoding="utf-8").read())
        return m.group(1) if m else ""
    except OSError:
        return ""


def _get(pfad, params):
    # 21.12.2026: leere Umgebungsvariable = Vorgabe (sie steht leer in der Umgebung; os.environ.get(…, Vorgabe) gäbe "" → Standard-Marke)
    q = urllib.parse.urlencode({"userId": os.environ.get("METRICOOL_USER_ID") or "4801419", "blogId": os.environ.get("METRICOOL_BLOG_ID") or "6227837", **params})
    req = urllib.request.Request(f"{BASE}/{pfad}?{q}", headers={"X-Mc-Auth": token(), "User-Agent": "luxestyle-messung/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        j = json.load(r)
    return j if isinstance(j, list) else (j.get("data") or j.get("posts") or [])


def planer_holen(fen):
    posts = []
    for von, bis in fen:
        posts += _get("v2/scheduler/posts", {"start": f"{von}T00:00:00", "end": f"{bis}T23:59:59", "timezone": "Europe/Zurich"})
    return posts


def seed_lesen():
    with open(CSV, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def nachtragen(trocken=False):
    if not token():
        print("POST-ADRESSEN: kein Metricool-Token → nichts nachgetragen")
        return 0
    rows, schon = seed_lesen(), set(tsv_lesen())
    offen = offene(rows, schon)
    if not offen:
        print(f"POST-ADRESSEN: nichts offen ({len(schon)} schon nachgetragen)")
        return 0
    fen = fenster(offen, dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    try:
        planer = planer_holen(fen)
    except Exception as e:   # Netz/HTTP: nächster Lauf versucht es wieder
        print(f"POST-ADRESSEN: Planer nicht lesbar ({type(e).__name__}: {str(e)[:80]}) → nichts nachgetragen")
        return 0
    neu = zuordnen(offen, planer)
    jetzt = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if neu and not trocken:
        os.makedirs(os.path.dirname(TSV), exist_ok=True)
        with open(TSV, "a", encoding="utf-8") as f:
            for rid, netz, mid, url, termin in neu:
                f.write(f"{rid}\t{netz}\t{mid}\t{url}\t{termin}\t{jetzt}\n")
    je = {n: sum(1 for x in neu if x[1] == n) for n in ("instagram", "tiktok")}
    print(f"POST-ADRESSEN: {len(neu)} von {len(offen)} offenen nachgetragen (IG {je['instagram']}, TikTok {je['tiktok']}; "
          f"{len(planer)} Planer-Posts in {len(fen)} Fenstern){' [trocken]' if trocken else ''}")
    return 0


def ig_schluessel(rows, tsv):
    """Kurzcode → Reel-ID, wie social_lernen.mjs (post_url) plus TSV."""
    m = {}
    for r in rows:
        for kc in IG_KC.findall(r.get("post_url") or ""):
            m[kc] = r.get("id")
    for f in tsv.values():
        if f[1] == "instagram":
            for kc in IG_KC.findall(f[3]):
                m.setdefault(kc, f[0])
    return m


def messen(tage=90):
    """Metricool-Analyse reels/instagram (nur lesen) → wie viele IG-Reels finden ihre Reel-ID (vorher: nur CSV, nachher: CSV + TSV)."""
    jetzt = dt.datetime.now(dt.timezone.utc)
    von = (jetzt - dt.timedelta(days=tage)).strftime("%Y-%m-%d")
    reels = _get("v2/analytics/reels/instagram", {"from": f"{von}T00:00:00", "to": f"{(jetzt + dt.timedelta(days=1)):%Y-%m-%d}T23:59:59", "timezone": "Europe/Zurich"})
    rows = seed_lesen()
    vorher, nachher = ig_schluessel(rows, {}), ig_schluessel(rows, tsv_lesen())
    kcs = [k for k in (IG_KC.findall(p.get("url") or "")[:1] for p in reels) if k]
    kcs = [k[0] for k in kcs]
    seit = [p for p in reels if str((p.get("publishedAt") or {}).get("dateTime", p.get("publishedAt") or ""))[:10] >= "2026-10-06"]
    kcs_seit = [k[0] for k in (IG_KC.findall(p.get("url") or "")[:1] for p in seit) if k]
    print(f"IG-REELS (Metricool-Analyse, {tage} T): {len(reels)} · mit Reel-ID vorher {sum(k in vorher for k in kcs)} / nachher {sum(k in nachher for k in kcs)}"
          f" · davon seit 06.10.: {len(seit)}, vorher {sum(k in vorher for k in kcs_seit)} / nachher {sum(k in nachher for k in kcs_seit)}")
    return 0


def selbsttest():
    fehler = []

    def t(n, soll, ist):
        if soll != ist:
            fehler.append(f"{n}: erwartet {soll!r}, gemessen {ist!r}")

    rows = [
        {"id": "cjreel-1", "status": "posted-instagram", "post_url": "metricool:100 fb:101", "posted_at": "2026-12-01T10:00:00Z"},
        {"id": "cjreel-2", "status": "posted-instagram", "post_url": "metricool:200", "posted_at": "2026-12-02T10:00:00Z"},
        {"id": "cjreel-3", "status": "posted-ig-fb", "post_url": "https://www.instagram.com/reel/ABC/", "posted_at": "2026-09-01T10:00:00Z"},
        {"id": "cjreel-4", "status": "posted-tiktok", "post_url": "metricool:400", "posted_at": "2026-12-03T10:00:00Z"},
        {"id": "cjreel-5", "status": "posted-tiktok", "post_url": "metricool:500 tiktok:https://www.tiktok.com/@luxestyle.ch/video/555", "posted_at": "2026-12-03T10:00:00Z"},
        {"id": "cjreel-6", "status": "posted-youtube", "post_url": "metricool:600", "posted_at": "2026-12-03T10:00:00Z"},
        {"id": "cjreel-7", "status": "posted-instagram", "post_url": "metricool:700", "posted_at": "2026-12-03T10:00:00Z"},
        {"id": "cjreel-8", "status": "posted-instagram", "post_url": "metricool:800", "posted_at": "kaputt"},
    ]
    o = offene(rows, {("cjreel-7", "instagram")})
    t("offen", ["cjreel-1", "cjreel-2", "cjreel-4"], [x[0] for x in o])
    t("mc-id mit fb", "100", o[0][2])
    planer = [
        {"id": 100, "providers": [{"network": "instagram", "status": "PUBLISHED", "publicUrl": "https://www.instagram.com/reel/KC1/"}, {"network": "facebook", "status": "PUBLISHED", "publicUrl": "https://fb"}],
         "publicationDate": {"dateTime": "2026-12-01T12:00:00"}},
        {"id": 200, "providers": [{"network": "instagram", "status": "ERROR", "publicUrl": None}]},
        {"id": 400, "providers": [{"network": "tiktok", "status": "PUBLISHED", "publicUrl": "https://www.tiktok.com/@luxestyle.ch/video/4444"}]},
        {"id": 999, "providers": [{"network": "instagram", "status": "PUBLISHED", "publicUrl": "https://www.instagram.com/reel/FREMD/"}]},
    ]
    z = zuordnen(o, planer)
    t("zugeordnet", [("cjreel-1", "instagram", "https://www.instagram.com/reel/KC1/"), ("cjreel-4", "tiktok", "https://www.tiktok.com/@luxestyle.ch/video/4444")],
      [(a, b, d) for a, b, _, d, _ in z])
    t("Termin", "2026-12-01T12:00:00", z[0][4])
    # Story-Adresse ist keine Reel-Adresse
    t("Story nicht", [], zuordnen([("x", "instagram", "1", 0)], [{"id": 1, "providers": [{"network": "instagram", "status": "PUBLISHED", "publicUrl": "https://www.instagram.com/stories/luxestyle.ch/123"}]}]))
    jetzt = dt.datetime(2026, 12, 15, tzinfo=dt.timezone.utc).timestamp() * 1000
    f = fenster(o, jetzt)
    t("Fenster Anfang", "2026-11-29", f[0][0])
    t("Fenster Ende ≥ letzter+6", True, f[-1][1] >= "2026-12-09")
    t("Fenster ≤ 14 T", True, all((dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days <= FENSTER_TAGE for a, b in f))
    t("leer", [], fenster([], jetzt))
    # TSV → Kurzcode-Zuordnung
    tsv = {("cjreel-1", "instagram"): ["cjreel-1", "instagram", "100", "https://www.instagram.com/reel/KC1/", "", ""]}
    t("ig_schluessel", {"ABC": "cjreel-3", "KC1": "cjreel-1"}, ig_schluessel(rows, tsv))
    # Gegenprobe: ohne TSV fehlt KC1 (das ist der Befund vom 15.12.)
    t("Gegenprobe ohne TSV", {"ABC": "cjreel-3"}, ig_schluessel(rows, {}))
    print(("post_adressen_nachtrag Selbsttest ROT:\n  " + "\n  ".join(fehler)) if fehler else "post_adressen_nachtrag Selbsttest grün (12 Prüfungen)")
    return 1 if fehler else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--messen" in sys.argv:
        sys.exit(messen())
    sys.exit(nachtragen(trocken="--trocken" in sys.argv))
