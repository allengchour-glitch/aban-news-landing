#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""erotik_durchsetzen.py — aktive Erwachsenen-Ware auf ENTWURF setzen (21.12.2026, dropship/EROTIK-TOR-2112.md).

HAUSREGEL: Der Shop verkauft keine Erotik-Ware (Regel: data/erotik_regel.json über automation/erotik_regel.py:ist_erotik).
Dessous, «sexy» Kleider, Fasnachtskostüme bleiben — die Regel trifft sie nie (Kanarien).

STANDARD = TROCKENLAUF: liest live, schreibt NICHTS in den Shop, nur die Liste (JSON=…, Standard scratchpad/erotik-2112/trockenlauf.json).
DOPPELTE SICHERUNG (erster Lauf): gesetzt wird NUR, was ist_erotik trifft UND im Korpus-Urteil vom 21.12. als ERWACHSENEN-WARE steht
(URTEIL=…, Standard scratchpad/erotik-2112/korpus_urteil.json, sonst die Repo-Kopie dropship/erotik-tor-2112/urteil_erwachsen.json;
Korrekturen dropship/erotik-tor-2112/urteil_korrekturen.json). Fehlt beides → kein scharfer Lauf.
OHNE_URTEIL=1 (späterer Tageslauf, nur auf Entscheid): ohne Urteil nur die STARKEN Klassen (Wortbelege: sexspielzeug, marke, fetisch,
mittel) — Latex-Masken, Komposita und Einzelurteile brauchen IMMER das Urteil (sie hängen an Kontext bzw. an einem Bild).

  python3 automation/erotik_durchsetzen.py                          Trockenlauf
  SCHARF=1 [PROBE=n] python3 automation/erotik_durchsetzen.py       DRAFT + Tag «erotik-auto-draft»; vorher Sicherung
                                                                    dropship/erotik-tor-2112/sicherung_<zeit>.jsonl (gid, Status, Tags,
                                                                    Kanäle), danach jede Änderung zurückgelesen; Ledger
                                                                    dropship/_erotik_durchsetzen.tsv; Deckel 50 je UTC-Tag (DECKEL=…)
  NUR=gid,gid python3 automation/erotik_durchsetzen.py --zurueck    Rückweg je Produkt, Trockenlauf
  SCHARF=1 NUR=gid python3 automation/erotik_durchsetzen.py --zurueck   Status + Tag wie in der jüngsten Sicherung, zurückgelesen
  python3 automation/erotik_durchsetzen.py --selbsttest             offline: Kanarien, Einteilung, Plan, Schreiben/Rücklesen/Rückweg mit Attrappe
  python3 automation/erotik_durchsetzen.py --mutation               Regel-Mutationsprobe + je Schutzbedingung dieses Werkzeugs eine Kopie
                                                                    ohne sie → ihr --selbsttest MUSS rot werden
Die Kanäle werden NICHT einzeln abgemeldet: Entwurf nimmt die Ware aus allen Kanälen, der Rückweg (ACTIVE) stellt sie in dieselben zurück.
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time


def _repo():
    for k in (os.environ.get("REPO"), os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.getcwd(), "/home/user/aban-news-landing"):
        if k and os.path.isdir(os.path.join(k, "data")) and os.path.isdir(os.path.join(k, "automation")):
            return k
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


REPO = _repo()
sys.path.insert(0, os.path.join(REPO, "automation"))
import erotik_regel as er  # noqa: E402

TAG = "erotik-auto-draft"
ORDNER = os.path.join(REPO, "dropship", "erotik-tor-2112")
LEDGER = os.path.join(REPO, "dropship", "_erotik_durchsetzen.tsv")
JSON_STD = "/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/erotik-2112/trockenlauf.json"
DECKEL = int(os.environ.get("DECKEL", "50"))
STARK = {"sexspielzeug", "marke", "fetisch", "mittel"}
PUB = {"Onlineshop": "301970915713", "POS": "301970981249", "Shop": "301971014017", "TikTok": "302032716161",
       "Facebook & Instagram": "302566834561", "Google & YouTube": "302872297857", "Pinterest": "302994456961",
       "Inbox": "305570283905", "Headless": "391626359175"}
_FELDER = " ".join(f'p{i}: publishedOnPublication(publicationId: "gid://shopify/Publication/{v}")' for i, v in enumerate(PUB.values()))
Q_NODES = "query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product { id handle title status productType tags " + _FELDER + " } } }"


def gid_voll(g):
    g = str(g).strip()
    return g if g.startswith("gid://") else "gid://shopify/Product/" + g


def kanaele(n):
    return [name for i, name in enumerate(PUB) if n.get(f"p{i}")]


# ── reine Logik ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def einteilen(p, urteil, ohne_urteil=False, regel=None):
    """(art, grund) — art: setzen | schon_entwurf | regel_nein | nicht_im_urteil. p: live-Produkt (title, productType, tags, status, id)."""
    regel = regel or er.ist_erotik
    if p.get("status") != "ACTIVE":
        return "schon_entwurf", p.get("status") or "?"
    g = regel(p.get("title"), p.get("productType"), p.get("tags"))
    if not g:
        return "regel_nein", ""
    if urteil.get(er.gid_zahl(p["id"])) == "ERWACHSENEN-WARE":
        return "setzen", g
    if ohne_urteil and g.split(":", 1)[0] in STARK:
        return "setzen", g
    return "nicht_im_urteil", g


def plan(setzen, heute_schon, probe=None, deckel=DECKEL):
    """Die ersten min(probe, deckel − heute_schon) Einträge; nie negativ."""
    frei = max(0, deckel - heute_schon)
    if probe is not None:
        frei = min(frei, max(0, probe))
    return setzen[:frei]


def heute_gesetzt(ledger=LEDGER, tag=None):
    tag = tag or time.strftime("%Y-%m-%d", time.gmtime())
    if not os.path.exists(ledger):
        return 0
    return sum(1 for z in open(ledger, encoding="utf-8") if z.startswith(tag) and "\tentwurf\t" in z)


def _ledger(ledger, gid, aktion, vorher, grund, titel):
    with open(ledger, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{er.gid_zahl(gid)}\t{aktion}\t{vorher}\t{grund}\t{(titel or '')[:90]}\n")


def sicherung_schreiben(pfad, posten):
    """Alle Posten VOR der ersten Änderung sichern (eine Zeile je Produkt, fsync)."""
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "a", encoding="utf-8") as f:
        for p, g in posten:
            f.write(json.dumps({"gid": p["id"], "handle": p.get("handle"), "titel": p.get("title"), "status": p.get("status"),
                                "tags": p.get("tags") or [], "kanaele": kanaele(p), "grund": g,
                                "zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def setzen_scharf(posten, gql, sicherung, ledger=LEDGER):
    """posten: [(live-Produkt, grund)]. Sicherung zuerst, dann je Produkt DRAFT + Tag, Rücklesen. (ok, fehler)."""
    sicherung_schreiben(sicherung, posten)
    ok = fehl = 0
    for p, g in posten:
        r1 = gql("mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}", {"i": {"id": p["id"], "status": "DRAFT"}})
        r2 = gql("mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}", {"id": p["id"], "t": [TAG]})
        ue = ((r1.get("productUpdate") or {}).get("userErrors") or []) + ((r2.get("tagsAdd") or {}).get("userErrors") or [])
        n = (gql("query($id:ID!){product(id:$id){status tags}}", {"id": p["id"]}) or {}).get("product") or {}
        if ue or n.get("status") != "DRAFT" or TAG not in (n.get("tags") or []):
            fehl += 1
            _ledger(ledger, p["id"], "fehler", p.get("status"), f"{g} {ue[:1]} status={n.get('status')}", p.get("title"))
            print(f"  ⚠️ {er.gid_zahl(p['id'])} «{(p.get('title') or '')[:50]}»: Rücklesen {n.get('status')} / Tag {'da' if TAG in (n.get('tags') or []) else 'fehlt'} {ue[:1]}")
            continue
        ok += 1
        _ledger(ledger, p["id"], "entwurf", p.get("status"), g, p.get("title"))
        print(f"  ✓ {er.gid_zahl(p['id'])} «{(p.get('title') or '')[:55]}» → DRAFT ({g})")
        time.sleep(0.3)
    return ok, fehl


def sicherungen_laden(ordner=ORDNER):
    """{gid: jüngste Sicherungszeile} über alle sicherung_*.jsonl."""
    beste = {}
    for pf in sorted(glob.glob(os.path.join(ordner, "sicherung_*.jsonl"))):
        for z in open(pf, encoding="utf-8"):
            if z.strip():
                x = json.loads(z)
                if x["gid"] not in beste or x["zeit"] >= beste[x["gid"]]["zeit"]:
                    beste[x["gid"]] = x
    return beste


def rueck_plan(gids, sicherungen):
    """[(gid, sicherung | None)] — None = keine Sicherung (nicht anfassen)."""
    return [(gid_voll(g), sicherungen.get(gid_voll(g))) for g in gids]


def zurueck_scharf(paare, gql, ledger=LEDGER):
    ok = fehl = 0
    for gid, s in paare:
        if not s:
            print(f"  ⚠️ {er.gid_zahl(gid)}: keine Sicherung — nicht angefasst"); fehl += 1; continue
        ue = []
        r1 = gql("mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}", {"i": {"id": gid, "status": s["status"]}})
        ue += (r1.get("productUpdate") or {}).get("userErrors") or []
        if TAG not in (s.get("tags") or []):   # Tag nur entfernen, wenn ER ihn gesetzt hat
            r2 = gql("mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{message}}}", {"id": gid, "t": [TAG]})
            ue += (r2.get("tagsRemove") or {}).get("userErrors") or []
        n = (gql("query($id:ID!){product(id:$id){status tags}}", {"id": gid}) or {}).get("product") or {}
        tag_ok = (TAG in (n.get("tags") or [])) == (TAG in (s.get("tags") or []))
        if ue or n.get("status") != s["status"] or not tag_ok:
            fehl += 1
            _ledger(ledger, gid, "zurueck-fehler", n.get("status"), str(ue[:1]), s.get("titel"))
            print(f"  ⚠️ {er.gid_zahl(gid)}: Rücklesen {n.get('status')} (soll {s['status']}), Tag {'ok' if tag_ok else 'falsch'} {ue[:1]}")
            continue
        ok += 1
        _ledger(ledger, gid, "zurueck", "DRAFT", f"→ {s['status']}", s.get("titel"))
        print(f"  ✓ {er.gid_zahl(gid)} «{(s.get('titel') or '')[:55]}» → {s['status']} (Kanäle laut Sicherung: {', '.join(s.get('kanaele') or []) or '—'})")
    return ok, fehl


# ── live ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _gql():
    from kaufwille_zeile import gql
    return gql


def live_lesen(gql, gids):
    out = {}
    gids = list(dict.fromkeys(gid_voll(g) for g in gids))
    for b in range(0, len(gids), 40):
        for n in gql(Q_NODES, {"ids": gids[b:b + 40]})["nodes"]:
            if n:
                out[n["id"]] = n
        time.sleep(0.3)
    return out


def kandidaten(urteil, gql):
    """Urteil-Gids (ERWACHSENEN-WARE) ∪ aktive Regeltreffer im Export ∪ aktive Neuanlagen seit dem Export (live)."""
    gids = {gid_voll(g) for g, u in urteil.items() if u == "ERWACHSENEN-WARE"}
    exp = os.environ.get("EXPORT", "/tmp/export.jsonl")
    hinweis = ""
    if os.path.exists(exp):
        for z in open(exp, encoding="utf-8"):
            if z.strip():
                x = json.loads(z)
                if x.get("status") == "ACTIVE" and er.ist_erotik(x.get("title"), x.get("productType"), x.get("tags")):
                    gids.add(x["id"])
        seit = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(exp) - 3600))
        q = ("query($c:String,$q:String){products(first:250,after:$c,query:$q){pageInfo{hasNextPage endCursor} "
             "nodes{id title productType tags status}}}")
        cur = None
        while True:
            d = gql(q, {"c": cur, "q": f"status:active AND created_at:>'{seit}'"})["products"]
            gids |= {p["id"] for p in d["nodes"] if er.ist_erotik(p["title"], p.get("productType"), p.get("tags"))}
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
        hinweis = f"Export {exp} ({time.strftime('%d.%m. %H:%M', time.gmtime(os.path.getmtime(exp)))} UTC) + Neuanlagen seit {seit}"
    else:
        hinweis = f"⚠️ kein Export {exp} — nur die Urteil-Liste geprüft"
    return gids, hinweis


def lauf():
    scharf = os.environ.get("SCHARF") == "1"
    ohne_urteil = os.environ.get("OHNE_URTEIL") == "1"
    probe = int(os.environ["PROBE"]) if os.environ.get("PROBE") else None
    urteil, quelle = er.urteil_laden()
    if not quelle and not ohne_urteil:
        print("⛔ kein Urteil (Scratchpad-Original fehlt, Repo-Kopie fehlt) — ohne doppelte Sicherung kein Lauf")
        return 3
    gql = _gql()
    gids, hinweis = kandidaten(urteil, gql)
    live = live_lesen(gql, gids)
    teile = {"setzen": [], "schon_entwurf": [], "regel_nein": [], "nicht_im_urteil": []}
    for gid in sorted(gids):
        p = live.get(gid)
        if not p:
            teile["regel_nein"].append(({"id": gid, "title": "(nicht gefunden)", "status": "?"}, "gelöscht/unbekannt"))
            continue
        art, g = einteilen(p, urteil, ohne_urteil)
        teile[art].append((p, g))
    heute = heute_gesetzt()
    jetzt = plan(teile["setzen"], heute, probe)

    def zeile(p, g):
        return {"gid": er.gid_zahl(p["id"]), "titel": p.get("title"), "status": p.get("status"), "typ": p.get("productType"),
                "grund": g, "urteil": urteil.get(er.gid_zahl(p["id"]), "—"), "kanaele": kanaele(p)}
    bericht = {"stand": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "modus": "SCHARF" if scharf else "TROCKENLAUF",
               "urteil": quelle or "(OHNE_URTEIL)", "kandidaten": hinweis, "deckel": DECKEL, "heute_schon": heute, "probe": probe,
               "setzen": [zeile(p, g) for p, g in teile["setzen"]], "in_diesem_lauf": [er.gid_zahl(p["id"]) for p, _ in jetzt],
               "nicht_im_urteil": [zeile(p, g) for p, g in teile["nicht_im_urteil"]],
               "regel_nein": [zeile(p, g) for p, g in teile["regel_nein"]],
               "schon_entwurf": len(teile["schon_entwurf"])}
    pfad = os.environ.get("JSON") or JSON_STD
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    json.dump(bericht, open(pfad, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"EROTIK-DURCHSETZEN {bericht['modus']}: {len(gids)} Kandidaten ({hinweis}); Urteil {quelle or '—'}")
    print(f"  setzen {len(teile['setzen'])} (in diesem Lauf {len(jetzt)}, heute schon {heute}, Deckel {DECKEL}) · "
          f"schon Entwurf/archiviert {len(teile['schon_entwurf'])} · Regel trifft nicht {len(teile['regel_nein'])} · "
          f"nicht im Urteil {len(teile['nicht_im_urteil'])} → {pfad}")
    for p, g in teile["setzen"]:
        print(f"   {'→' if any(p is q for q, _ in jetzt) else ' '} {er.gid_zahl(p['id'])} «{(p.get('title') or '')[:60]}» ({g}) [{', '.join(kanaele(p))}]")
    for p, g in teile["nicht_im_urteil"]:
        print(f"   ? {er.gid_zahl(p['id'])} «{(p.get('title') or '')[:60]}» ({g}) — nicht im Urteil, NICHT gesetzt")
    if not scharf:
        print("TROCKENLAUF — nichts geändert (SCHARF=1 setzt)")
        return 0
    if not jetzt:
        print("SCHARF: nichts zu setzen")
        return 0
    sich = os.path.join(ORDNER, f"sicherung_{time.strftime('%Y%m%d-%H%M%S', time.gmtime())}.jsonl")
    ok, fehl = setzen_scharf(jetzt, gql, sich)
    print(f"SCHARF: {ok} gesetzt, {fehl} Fehler · Sicherung {sich} · Ledger {LEDGER}")
    return 1 if fehl else 0


def zurueck():
    nur = [g for g in (os.environ.get("NUR") or "").split(",") if g.strip()]
    if not nur:
        print("⛔ --zurueck braucht NUR=gid,gid (Rückweg je Produkt, nie pauschal)")
        return 2
    paare = rueck_plan(nur, sicherungen_laden())
    for gid, s in paare:
        print(f"  {er.gid_zahl(gid)}: " + (f"Sicherung {s['zeit']} → Status {s['status']}, Tag {TAG} "
                                            f"{'bleibt (war schon da)' if TAG in (s.get('tags') or []) else 'weg'}" if s else "KEINE Sicherung"))
    if os.environ.get("SCHARF") != "1":
        print("TROCKENLAUF des Rückwegs — nichts geändert (SCHARF=1 führt aus)")
        return 0
    ok, fehl = zurueck_scharf(paare, _gql())
    print(f"RÜCKWEG: {ok} zurück, {fehl} Fehler")
    return 1 if fehl else 0


# ── Selbsttest (offline) ─────────────────────────────────────────────────────────────────────────────────────────────────
class Attrappe:
    """gql-Attrappe: hält Produkte im Speicher, protokolliert Aufrufe; kaputt=True → productUpdate wirkt nicht (Rücklesen MUSS das merken)."""
    def __init__(self, produkte, kaputt=False, sicherung=None):
        self.p = {k: dict(v) for k, v in produkte.items()}
        self.log, self.kaputt, self.sicherung = [], kaputt, sicherung

    def __call__(self, q, v):
        if "productUpdate" in q:
            self.log.append(("update", v["i"]["id"], v["i"]["status"],
                             os.path.exists(self.sicherung) if self.sicherung else None))
            if not self.kaputt:
                self.p[v["i"]["id"]]["status"] = v["i"]["status"]
            return {"productUpdate": {"userErrors": []}}
        if "tagsAdd" in q:
            self.log.append(("tagsAdd", v["id"]))
            t = self.p[v["id"]].setdefault("tags", [])
            for x in v["t"]:
                if x not in t:
                    t.append(x)
            return {"tagsAdd": {"userErrors": []}}
        if "tagsRemove" in q:
            self.log.append(("tagsRemove", v["id"]))
            self.p[v["id"]]["tags"] = [x for x in self.p[v["id"]].get("tags", []) if x not in v["t"]]
            return {"tagsRemove": {"userErrors": []}}
        if "product(id:" in q:
            x = self.p[v["id"]]
            return {"product": {"status": x["status"], "tags": list(x.get("tags", []))}}
        raise AssertionError("unerwartete Abfrage: " + q[:60])


def selbsttest():
    fehler = []

    def gleich(name, ist, soll):
        if ist != soll:
            fehler.append(f"{name}: {ist!r} ≠ {soll!r}")
    kf = er.kanarien_fehler()
    gleich("Kanarien der Regel grün", len(kf), 0)
    U = {"1": "ERWACHSENEN-WARE", "2": "GRENZFALL"}
    P = lambda i, t, s="ACTIVE", ty="", tg=(): {"id": gid_voll(i), "title": t, "status": s, "productType": ty, "tags": list(tg), "handle": "h" + i}
    gleich("aktiv + Regel + Urteil → setzen", einteilen(P("1", "Penispumpe mit Vakuumpumpe"), U)[0], "setzen")
    gleich("Entwurf → schon_entwurf", einteilen(P("1", "Penispumpe mit Vakuumpumpe", "DRAFT"), U)[0], "schon_entwurf")
    gleich("archiviert → schon_entwurf", einteilen(P("1", "Penispumpe", "ARCHIVED"), U)[0], "schon_entwurf")
    gleich("aktiv + Regel, NICHT im Urteil → nicht_im_urteil", einteilen(P("3", "Silikon-Analdildo"), U)[0], "nicht_im_urteil")
    gleich("aktiv + Regel, Urteil GRENZFALL → nicht_im_urteil", einteilen(P("2", "Silikon-Analdildo"), U)[0], "nicht_im_urteil")
    gleich("aktiv, Urteil ERWACHSENEN-WARE, Regel trifft nicht (Titel geändert) → regel_nein", einteilen(P("1", "Ledergürtel braun"), U)[0], "regel_nein")
    gleich("Dessous im Urteil-Fremd → regel_nein", einteilen(P("9", "Spitzen-Body mit Blumenmuster", ty="Damenmode"), U)[0], "regel_nein")
    gleich("OHNE_URTEIL: starke Klasse → setzen", einteilen(P("3", "Silikon-Analdildo"), U, ohne_urteil=True)[0], "setzen")
    gleich("OHNE_URTEIL: Latex-Kompositum → nicht_im_urteil", einteilen(P("4", "Latex Augenmaske", ty="Accessoires"), U, ohne_urteil=True)[0], "nicht_im_urteil")
    gleich("OHNE_URTEIL: Einzelurteil → nicht_im_urteil",
           einteilen(P("5", "Enger Lederhandschuh für Damen", tg=["adult-nicht-bewerben"]), U, ohne_urteil=True)[0], "nicht_im_urteil")
    gleich("OHNE_URTEIL: Entwurf bleibt unberührt", einteilen(P("3", "Silikon-Analdildo", "DRAFT"), U, ohne_urteil=True)[0], "schon_entwurf")
    L = list(range(80))
    gleich("Plan: Deckel 50", len(plan(L, 0)), 50)
    gleich("Plan: Deckel minus heute", len(plan(L, 45)), 5)
    gleich("Plan: Deckel erschöpft", len(plan(L, 50)), 0)
    gleich("Plan: über Deckel nie negativ", len(plan(L, 70)), 0)
    gleich("Plan: PROBE 3", len(plan(L, 0, probe=3)), 3)
    gleich("Plan: PROBE grösser als frei", len(plan(L, 48, probe=10)), 2)
    gleich("Plan: Reihenfolge bleibt", plan(L, 0, probe=2), [0, 1])
    with tempfile.TemporaryDirectory() as d:
        led = os.path.join(d, "l.tsv")
        heute = time.strftime("%Y-%m-%d", time.gmtime())
        open(led, "w").write(f"{heute}T01:00:00Z\t1\tentwurf\tACTIVE\tx\tt\n{heute}T01:00:01Z\t2\tfehler\tACTIVE\tx\tt\n"
                             f"2000-01-01T00:00:00Z\t3\tentwurf\tACTIVE\tx\tt\n{heute}T02:00:00Z\t4\tzurueck\tDRAFT\tx\tt\n")
        gleich("Tageszählung: nur heutige «entwurf»", heute_gesetzt(led), 1)
        # Schreiben: Sicherung VOR der ersten Änderung, DRAFT + Tag, Rücklesen, Ledger
        prod = {gid_voll("1"): P("1", "Penispumpe", tg=["alt"]), gid_voll("2"): P("2", "Dildo")}
        sich = os.path.join(d, "sicherung_x.jsonl")
        a = Attrappe(prod, sicherung=sich)
        ok, fehl = setzen_scharf([(prod[gid_voll("1")], "sexspielzeug:penis")], a, sich, led)
        gleich("scharf: 1 ok, 0 Fehler", (ok, fehl), (1, 0))
        gleich("scharf: Status DRAFT", a.p[gid_voll("1")]["status"], "DRAFT")
        gleich("scharf: Tag gesetzt", TAG in a.p[gid_voll("1")]["tags"], True)
        gleich("scharf: fremdes Produkt unberührt", a.p[gid_voll("2")]["status"], "ACTIVE")
        gleich("scharf: Sicherung lag VOR der ersten Änderung", [x[3] for x in a.log if x[0] == "update"], [True])
        s = [json.loads(z) for z in open(sich)]
        gleich("Sicherung: alter Status + alte Tags + Kanäle", (s[0]["status"], s[0]["tags"], "kanaele" in s[0]), ("ACTIVE", ["alt"], True))
        gleich("Ledger: Zeile «entwurf»", heute_gesetzt(led), 2)
        # Rücklesen merkt eine wirkungslose Änderung
        a2 = Attrappe({gid_voll("7"): P("7", "Dildo")}, kaputt=True, sicherung=os.path.join(d, "sicherung_y.jsonl"))
        ok, fehl = setzen_scharf([(a2.p[gid_voll("7")], "sexspielzeug:dildo")], a2, os.path.join(d, "sicherung_y.jsonl"), led)
        gleich("Rücklesen: wirkungslose Änderung = Fehler", (ok, fehl), (0, 1))
        gleich("Rücklesen-Fehler zählt nicht als «entwurf»", heute_gesetzt(led), 2)
        # Rückweg: Status aus der Sicherung, Tag nur weg, wenn er nicht schon vorher da war
        sicherungen = {}
        for z in open(sich):
            x = json.loads(z)
            sicherungen[x["gid"]] = x
        ok, fehl = zurueck_scharf(rueck_plan(["1"], sicherungen), a, led)
        gleich("Rückweg: 1 ok", (ok, fehl), (1, 0))
        gleich("Rückweg: Status zurück", a.p[gid_voll("1")]["status"], "ACTIVE")
        gleich("Rückweg: Tag weg", TAG in a.p[gid_voll("1")]["tags"], False)
        gleich("Rückweg: alte Tags bleiben", "alt" in a.p[gid_voll("1")]["tags"], True)
        b = Attrappe({gid_voll("8"): P("8", "Dildo", "DRAFT", tg=[TAG, "x"])})
        ok, fehl = zurueck_scharf([(gid_voll("8"), {"status": "ACTIVE", "tags": [TAG, "x"], "titel": "Dildo", "kanaele": []})], b, led)
        gleich("Rückweg: Tag, der schon VOR uns da war, bleibt", TAG in b.p[gid_voll("8")]["tags"], True)
        ok, fehl = zurueck_scharf([(gid_voll("9"), None)], b, led)
        gleich("Rückweg ohne Sicherung: nicht angefasst, Fehler", (ok, fehl, [x for x in b.log if x[1] == gid_voll("9")]), (0, 1, []))
        # jüngste Sicherung gewinnt
        open(os.path.join(d, "sicherung_a.jsonl"), "w").write(json.dumps({"gid": gid_voll("5"), "zeit": "2026-12-21T10:00:00Z", "status": "ACTIVE"}) + "\n")
        open(os.path.join(d, "sicherung_b.jsonl"), "w").write(json.dumps({"gid": gid_voll("5"), "zeit": "2026-12-22T10:00:00Z", "status": "DRAFT"}) + "\n")
        gleich("Sicherungen: jüngste Zeile je gid", sicherungen_laden(d)[gid_voll("5")]["status"], "DRAFT")
    gleich("gid_voll aus Zahl", gid_voll("15486323097985"), "gid://shopify/Product/15486323097985")
    for f in fehler:
        print("  FEHLER", f)
    print(f"SELBSTTEST erotik_durchsetzen: {'grün' if not fehler else 'ROT ' + str(len(fehler))} (Kanarien {len(er.kanarien())})")
    return 1 if fehler else 0


# ── Mutationsprobe (Kopien dieses Werkzeugs ohne je eine Schutzbedingung) ──────────────────────────────────────────────────
SCHUTZ = [
    ("nur ACTIVE wird gesetzt", '    if p.get("status") != "ACTIVE":\n        return "schon_entwurf", p.get("status") or "?"\n', ""),
    ("Regel muss treffen", '    if not g:\n        return "regel_nein", ""\n', ""),
    ("Urteil = doppelte Sicherung", '    if urteil.get(er.gid_zahl(p["id"])) == "ERWACHSENEN-WARE":', '    if True:'),
    ("OHNE_URTEIL nur starke Klassen", '    if ohne_urteil and g.split(":", 1)[0] in STARK:', '    if ohne_urteil:'),
    ("Tagesdeckel", "    frei = max(0, deckel - heute_schon)\n", "    frei = 10 ** 9\n"),
    ("Deckel nie negativ", "    frei = max(0, deckel - heute_schon)\n", "    frei = deckel - heute_schon\n"),
    ("PROBE", "        frei = min(frei, max(0, probe))\n", "        pass\n"),
    ("Tageszählung nur «entwurf»", 'z.startswith(tag) and "\\tentwurf\\t" in z', 'z.startswith(tag)'),
    ("Sicherung vor der Änderung", "    sicherung_schreiben(sicherung, posten)\n    ok = fehl = 0\n", "    ok = fehl = 0\n"),
    ("Rücklesen Status", '        if ue or n.get("status") != "DRAFT" or TAG not in (n.get("tags") or []):', '        if ue:'),
    ("Rückweg: Tag nur weg, wenn wir ihn gesetzt haben", '        if TAG not in (s.get("tags") or []):   # Tag nur entfernen, wenn ER ihn gesetzt hat', '        if True:'),
    ("Rückweg ohne Sicherung nicht anfassen", '        if not s:\n            print(f"  ⚠️ {er.gid_zahl(gid)}: keine Sicherung — nicht angefasst"); fehl += 1; continue\n',
     '        if not s:\n            s = {"status": "ACTIVE", "tags": [], "titel": "", "kanaele": []}\n'),
    ("jüngste Sicherung gewinnt", 'if x["gid"] not in beste or x["zeit"] >= beste[x["gid"]]["zeit"]:', 'if x["gid"] not in beste:'),
]


def mutation():
    r1 = er.mutationsprobe(laut=False)
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    nicht, fehlt = [], []
    with tempfile.TemporaryDirectory() as d:
        for name, alt, neu in SCHUTZ:
            if alt not in quelle:
                fehlt.append(name); continue
            p = os.path.join(d, "mut.py")
            open(p, "w", encoding="utf-8").write(quelle.replace(alt, neu, 1))
            r = subprocess.run([sys.executable, p, "--selbsttest"], capture_output=True, text=True, timeout=300, env={**os.environ, "REPO": REPO})
            if r.returncode == 0:
                nicht.append(name)
    for x in fehlt:
        print(f"  ANKER FEHLT (Probe veraltet): {x}")
    for x in nicht:
        print(f"  NICHT ERKANNT: Selbsttest bleibt grün ohne «{x}»")
    print(f"MUTATION erotik_durchsetzen: Regel {'OK' if r1 == 0 else 'ROT'} · Werkzeug {len(SCHUTZ) - len(nicht) - len(fehlt)}/{len(SCHUTZ)} Schutzbedingungen erkannt")
    return 1 if (r1 or nicht or fehlt) else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--mutation" in a:
        sys.exit(mutation())
    if "--zurueck" in a:
        sys.exit(zurueck())
    sys.exit(lauf())
