#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""erotik_durchsetzen.py — aktive Erwachsenen-Ware auf ENTWURF setzen (21.12.2026, dropship/EROTIK-TOR-2112.md).

HAUSREGEL: Der Shop verkauft keine Erotik-Ware (Regel: data/erotik_regel.json über automation/erotik_regel.py:ist_erotik).
Dessous, «sexy» Kleider, Fasnachtskostüme bleiben — die Regel trifft sie nie (Kanarien).

STANDARD = TROCKENLAUF: liest live, schreibt NICHTS in den Shop, nur die Liste (JSON=…, Standard dropship/erotik-tor-2112/trockenlauf.json).
Scharf NUR mit SCHARF=1 (genau «1»). DOPPELTE SICHERUNG (erster Lauf): gesetzt wird NUR, was ist_erotik trifft UND im Korpus-Urteil vom
21.12. als ERWACHSENEN-WARE steht (Standard die Repo-Kopie dropship/erotik-tor-2112/urteil_erwachsen.json, URTEIL=… für das volle Urteil;
Korrekturen dropship/erotik-tor-2112/urteil_korrekturen.json). Fehlt das Urteil → kein Lauf. Einzelurteile treffen auch über die gid.
OHNE_URTEIL=1 (späterer Tageslauf, nur auf Entscheid): ohne Urteil nur die STARKEN Klassen (Wortbelege: sexspielzeug, marke, fetisch,
mittel) — Latex-Masken, Komposita und Einzelurteile brauchen IMMER das Urteil (sie hängen an Kontext bzw. an einem Bild).

  python3 automation/erotik_durchsetzen.py                          Trockenlauf
  SCHARF=1 [PROBE=n] python3 automation/erotik_durchsetzen.py       DRAFT + Tags «erotik-auto-draft» und «adult-auto-draft» (den zweiten
                                                                    kennen die Rückholer cj_versand_ch_revive/cj_verfuegbarkeit); vorher Sicherung
                                                                    dropship/erotik-tor-2112/sicherung_<zeit>.jsonl (gid, Status, Tags,
                                                                    Kanäle), danach jede Änderung zurückgelesen; Ledger
                                                                    dropship/_erotik_durchsetzen.tsv; Deckel 50 je UTC-Tag (DECKEL=…)
  NUR=gid,gid python3 automation/erotik_durchsetzen.py --zurueck    Rückweg je Produkt, Trockenlauf
  SCHARF=1 NUR=gid python3 automation/erotik_durchsetzen.py --zurueck   Status + Tag wie in der jüngsten Sicherung, zurückgelesen
  python3 automation/erotik_durchsetzen.py --selbsttest             offline: Kanarien, Einteilung, Plan, Schreiben/Rücklesen/Rückweg mit Attrappe,
                                                                    dazu lauf() und zurueck() GANZ (Trockenlauf-Standard, Deckel, PROBE, Urteil-Pflicht)
  python3 automation/erotik_durchsetzen.py --mutation               Regel-Mutationsprobe + je Schutzbedingung dieses Werkzeugs eine Kopie
                                                                    ohne sie → ihr --selbsttest MUSS rot werden
NACHBESSERUNG RUNDE 2 (Prüfer R2, 21.12.):
  · REIHENFOLGE Tags → Rücklesen → Entwurf. Vorher Entwurf → Tags: scheiterte tagsAdd, war das Produkt Entwurf OHNE Sperr-Tag, galt beim nächsten
    Lauf als «schon_entwurf» und bekam den Tag nie (die Rückholer hätten es wieder aktivieren können). Jetzt bleibt es ohne Tag AKTIV und
    steht beim nächsten Lauf wieder unter «setzen».
  · «tag_nachholen»: ein Entwurf, den DIESES Werkzeug angefasst hat (Ledger «entwurf»/«fehler», nicht zurückgenommen) und dem ein Sperr-Tag
    fehlt, bekommt nur die Tags nachgesetzt (kein Statuswechsel, zählt nicht gegen den Deckel).
  · «entschaerfen»: GRENZFÄLLE mit Betreiber-Entscheid und «massnahme» in urteil_korrekturen.json (heute: «Date Night Würfel Spiel für Paare»)
    bleiben AKTIV; der scharfe Lauf nimmt nur die genannten Tags weg (Kinder-Einordnung) und setzt den Sperr-Tag adult-nicht-bewerben
    (google_sperrtags_durchsetzen.py nimmt dessen Träger aus dem Google-Kanal). Sicherung, Rücklesen, Ledger «entschaerft», Rückweg wie sonst.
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
TAG_RUECKHOLER = "adult-auto-draft"   # seit 23.09. in den Sperrlisten beider Rückholer (cj_versand_ch_revive.RISIKO, cj_verfuegbarkeit)
TAGS = [TAG, TAG_RUECKHOLER]          # 6 der 13 tragen «rueckhol-0907»: sie waren schon einmal Entwurf und kamen zurück
ORDNER = os.path.join(REPO, "dropship", "erotik-tor-2112")
LEDGER = os.path.join(REPO, "dropship", "_erotik_durchsetzen.tsv")
JSON_STD = os.path.join(ORDNER, "trockenlauf.json")   # kein sitzungsgebundener Pfad im Code
DECKEL = 50   # je UTC-Tag; DECKEL=… im Lauf
PAUSE = 0.3   # s zwischen Shopify-Aufrufen; der Selbsttest (Attrappe) setzt 0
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
def einteilen(p, urteil, ohne_urteil=False, regel=None, angefasst=()):
    """(art, grund) — art: setzen | schon_entwurf | tag_nachholen | regel_nein | nicht_im_urteil. p: live-Produkt (title, productType, tags,
    status, id). angefasst: gid-Zahlen, die dieses Werkzeug laut Ledger auf Entwurf gesetzt hat oder setzen wollte (ledger_angefasst)."""
    regel = regel or er.ist_erotik
    if p.get("status") != "ACTIVE":
        if p.get("status") == "DRAFT" and er.gid_zahl(p.get("id")) in angefasst and not all(t in (p.get("tags") or []) for t in TAGS):
            return "tag_nachholen", "Entwurf ohne Sperr-Tag: " + ", ".join(t for t in TAGS if t not in (p.get("tags") or []))
        return "schon_entwurf", p.get("status") or "?"
    g = regel(p.get("title"), p.get("productType"), p.get("tags"), None, p.get("id"))   # mit gid: Einzelurteil trifft auch ohne Tag/mit ergänztem Titel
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


def ledger_angefasst(ledger=LEDGER):
    """gid-Zahlen, deren JÜNGSTE Ledger-Zeile «entwurf» oder «fehler» ist (ein späteres «zurueck» nimmt sie wieder heraus)."""
    letzte = {}
    if os.path.exists(ledger):
        for z in open(ledger, encoding="utf-8"):
            t = z.rstrip("\n").split("\t")
            if len(t) >= 3 and t[2] in ("entwurf", "fehler", "zurueck", "tag-nachgeholt"):
                letzte[t[1]] = t[2]
    return {g for g, a in letzte.items() if a in ("entwurf", "fehler")}


def massnahmen_laden(korrektur=None):
    """{gid_voll: {"tags_weg": [...], "tags_dazu": [...], "titel": …}} — GRENZFÄLLE mit Betreiber-Entscheid UND «massnahme» (urteil_korrekturen.json)."""
    pf = korrektur or os.environ.get("KORREKTUR") or er.KORREKTUR_STD
    out = {}
    if os.path.exists(pf):
        for x in json.load(open(pf, encoding="utf-8"))["korrekturen"]:
            m = x.get("massnahme")
            if m and x.get("betreiber_entscheid") and x.get("neu") == "GRENZFALL":
                out[gid_voll(x["gid"])] = {"tags_weg": list(m.get("tags_weg") or []), "tags_dazu": list(m.get("tags_dazu") or []), "titel": x.get("titel")}
    return out


def entschaerfen_plan(p, m):
    """(weg, dazu) für ein LIVE-Produkt — nur AKTIVE, nur Tags, die wirklich da sind bzw. fehlen. ([], []) = nichts zu tun."""
    if p.get("status") != "ACTIVE":
        return [], []
    tg = p.get("tags") or []
    return [t for t in m["tags_weg"] if t in tg], [t for t in m["tags_dazu"] if t not in tg]


def _ledger(ledger, gid, aktion, vorher, grund, titel):
    with open(ledger, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{er.gid_zahl(gid)}\t{aktion}\t{vorher}\t{grund}\t{(titel or '')[:90]}\n")


def sicherung_schreiben(pfad, posten):
    """Alle Posten VOR der ersten Änderung sichern (eine Zeile je Produkt, fsync)."""
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "a", encoding="utf-8") as f:
        for p, g, *vw in posten:
            f.write(json.dumps({"gid": p["id"], "handle": p.get("handle"), "titel": p.get("title"), "status": p.get("status"),
                                "tags": p.get("tags") or [], "kanaele": kanaele(p), "grund": g, **({"verwaltet": vw[0]} if vw else {}),
                                "zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


# productUpdate(product: ProductUpdateInput) — die alte Form productUpdate(input: ProductInput) steht nicht mehr im aktuellen Admin-Schema
# (auf 2026-01 noch angenommen); gleiche Form wie ab_preis_texte_1712.py.
M_UPDATE = "mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{field message}}}"
M_TAGS_ADD = "mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}"
M_TAGS_REMOVE = "mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{message}}}"


def setzen_scharf(posten, gql, sicherung, ledger=LEDGER):
    """posten: [(live-Produkt, grund)]. Sicherung zuerst, dann je Produkt ERST die Sperr-Tags (zurückgelesen), DANN Entwurf, Rücklesen.
    Fehlen die Tags nach tagsAdd, wird der Status NICHT angefasst: das Produkt bleibt aktiv und steht beim nächsten Lauf wieder an
    (Prüfer R2: ein Entwurf ohne Sperr-Tag fiel sonst für immer aus der Liste). (ok, fehler)."""
    sicherung_schreiben(sicherung, posten)
    ok = fehl = 0
    for p, g in posten:
        r2 = gql(M_TAGS_ADD, {"id": p["id"], "t": TAGS})
        ue = (r2.get("tagsAdd") or {}).get("userErrors") or []
        n = (gql("query($id:ID!){product(id:$id){status tags}}", {"id": p["id"]}) or {}).get("product") or {}
        if ue or not all(t in (n.get("tags") or []) for t in TAGS):   # ohne Sperr-Tag kein Entwurf
            fehl += 1
            _ledger(ledger, p["id"], "fehler", p.get("status"), f"{g} {ue[:1]} Tags fehlen nach tagsAdd, Status unberührt ({n.get('status')})", p.get("title"))
            print(f"  ⚠️ {er.gid_zahl(p['id'])} «{(p.get('title') or '')[:50]}»: Sperr-Tags liessen sich nicht setzen {ue[:1]} — Status bleibt {n.get('status')}")
            continue
        r1 = gql(M_UPDATE, {"p": {"id": p["id"], "status": "DRAFT"}})
        ue = (r1.get("productUpdate") or {}).get("userErrors") or []
        n = (gql("query($id:ID!){product(id:$id){status tags}}", {"id": p["id"]}) or {}).get("product") or {}
        status_ok = n.get("status") == "DRAFT"
        tags_ok = all(t in (n.get("tags") or []) for t in TAGS)
        if ue or not status_ok or not tags_ok:
            fehl += 1
            _ledger(ledger, p["id"], "fehler", p.get("status"), f"{g} {ue[:1]} status={n.get('status')} tags_ok={tags_ok}", p.get("title"))
            print(f"  ⚠️ {er.gid_zahl(p['id'])} «{(p.get('title') or '')[:50]}»: Rücklesen {n.get('status')} / Tags {'da' if tags_ok else 'fehlen'} {ue[:1]}")
            continue
        ok += 1
        _ledger(ledger, p["id"], "entwurf", p.get("status"), g, p.get("title"))
        print(f"  ✓ {er.gid_zahl(p['id'])} «{(p.get('title') or '')[:55]}» → DRAFT ({g})")
        time.sleep(PAUSE)
    return ok, fehl


def nachholen_scharf(posten, gql, sicherung, ledger=LEDGER):
    """posten: [(live-Produkt, grund)] — Entwürfe dieses Werkzeugs ohne Sperr-Tag: NUR tagsAdd, Rücklesen. Status bleibt. (ok, fehler)."""
    sicherung_schreiben(sicherung, posten)
    ok = fehl = 0
    for p, g in posten:
        ue = (gql(M_TAGS_ADD, {"id": p["id"], "t": TAGS}).get("tagsAdd") or {}).get("userErrors") or []
        n = (gql("query($id:ID!){product(id:$id){status tags}}", {"id": p["id"]}) or {}).get("product") or {}
        if ue or not all(t in (n.get("tags") or []) for t in TAGS) or n.get("status") != p.get("status"):
            fehl += 1
            _ledger(ledger, p["id"], "fehler", p.get("status"), f"tag-nachholen {ue[:1]} status={n.get('status')}", p.get("title"))
            print(f"  ⚠️ {er.gid_zahl(p['id'])}: Sperr-Tags nachholen gescheitert {ue[:1]}")
            continue
        ok += 1
        _ledger(ledger, p["id"], "tag-nachgeholt", p.get("status"), g, p.get("title"))
        print(f"  ✓ {er.gid_zahl(p['id'])} «{(p.get('title') or '')[:55]}»: Sperr-Tags nachgesetzt (Status bleibt {p.get('status')})")
        time.sleep(PAUSE)
    return ok, fehl


def entschaerfen_scharf(posten, gql, sicherung, ledger=LEDGER):
    """posten: [(live-Produkt, (weg, dazu))] — GRENZFALL bleibt AKTIV: Tags weg/dazu, Rücklesen (Tags UND unveränderter Status). (ok, fehler)."""
    sicherung_schreiben(sicherung, [(p, "entschaerfen", sorted(set(w) | set(d))) for p, (w, d) in posten])
    ok = fehl = 0
    for p, (weg, dazu) in posten:
        ue = []
        if weg:
            ue += (gql(M_TAGS_REMOVE, {"id": p["id"], "t": weg}).get("tagsRemove") or {}).get("userErrors") or []
        if dazu:
            ue += (gql(M_TAGS_ADD, {"id": p["id"], "t": dazu}).get("tagsAdd") or {}).get("userErrors") or []
        n = (gql("query($id:ID!){product(id:$id){status tags}}", {"id": p["id"]}) or {}).get("product") or {}
        tg = n.get("tags") or []
        if ue or any(t in tg for t in weg) or not all(t in tg for t in dazu) or n.get("status") != p.get("status"):
            fehl += 1
            _ledger(ledger, p["id"], "fehler", p.get("status"), f"entschaerfen {ue[:1]} status={n.get('status')}", p.get("title"))
            print(f"  ⚠️ {er.gid_zahl(p['id'])}: Entschärfen gescheitert {ue[:1]}")
            continue
        ok += 1
        _ledger(ledger, p["id"], "entschaerft", p.get("status"), f"weg {','.join(weg) or '—'} · dazu {','.join(dazu) or '—'}", p.get("title"))
        print(f"  ✓ {er.gid_zahl(p['id'])} «{(p.get('title') or '')[:50]}» bleibt {p.get('status')}: Tags weg {weg or '—'}, dazu {dazu or '—'}")
        time.sleep(PAUSE)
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
        r1 = gql(M_UPDATE, {"p": {"id": gid, "status": s["status"]}})
        ue += (r1.get("productUpdate") or {}).get("userErrors") or []
        vw = TAGS + [t for t in (s.get("verwaltet") or []) if t not in TAGS]   # «verwaltet»: Tags einer Entschärfung (weg UND dazu)
        weg = [t for t in vw if t not in (s.get("tags") or [])]   # Tags nur entfernen, wenn ER sie gesetzt hat
        if weg:
            r2 = gql(M_TAGS_REMOVE, {"id": gid, "t": weg})
            ue += (r2.get("tagsRemove") or {}).get("userErrors") or []
        dazu = [t for t in (s.get("verwaltet") or []) if t in (s.get("tags") or [])]   # Tags, die eine Entschärfung weggenommen hat, kommen zurück
        if dazu:
            ue += (gql(M_TAGS_ADD, {"id": gid, "t": dazu}).get("tagsAdd") or {}).get("userErrors") or []
        n = (gql("query($id:ID!){product(id:$id){status tags}}", {"id": gid}) or {}).get("product") or {}
        tag_ok = all((t in (n.get("tags") or [])) == (t in (s.get("tags") or [])) for t in vw)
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
        time.sleep(PAUSE)
    return out


def kandidaten(urteil, gql, exp=None):
    """Urteil-Gids (ERWACHSENEN-WARE) ∪ Einzelurteile ∪ aktive Regeltreffer im Export ∪ aktive Neuanlagen seit dem Export (live)."""
    gids = {gid_voll(g) for g, u in urteil.items() if u == "ERWACHSENEN-WARE"}
    gids |= {gid_voll(e["gid"]) for e in er.REGEL.get("einzel", [])}
    exp = exp or os.environ.get("EXPORT", "/tmp/export.jsonl")
    hinweis = ""
    if os.path.exists(exp):
        for z in open(exp, encoding="utf-8"):
            if z.strip():
                x = json.loads(z)
                if x.get("status") == "ACTIVE" and er.ist_erotik(x.get("title"), x.get("productType"), x.get("tags"), None, x.get("id")):
                    gids.add(x["id"])
        seit = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(exp) - 3600))
        q = ("query($c:String,$q:String){products(first:250,after:$c,query:$q){pageInfo{hasNextPage endCursor} "
             "nodes{id title productType tags status}}}")
        cur = None
        while True:
            d = gql(q, {"c": cur, "q": f"status:active AND created_at:>'{seit}'"})["products"]
            gids |= {p["id"] for p in d["nodes"] if er.ist_erotik(p["title"], p.get("productType"), p.get("tags"), None, p["id"])}
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
        hinweis = f"Export {exp} ({time.strftime('%d.%m. %H:%M', time.gmtime(os.path.getmtime(exp)))} UTC) + Neuanlagen seit {seit}"
    else:
        hinweis = f"⚠️ kein Export {exp} — nur die Urteil-Liste geprüft"
    return gids, hinweis


def lauf(env=None, gql=None, urteil_quelle=None, ordner=ORDNER, ledger=LEDGER, massnahmen=None):
    """env/gql/urteil_quelle/ordner/ledger: nur für den Selbsttest (Attrappe) — live ohne Argumente."""
    env = os.environ if env is None else env
    scharf = env.get("SCHARF") == "1"
    ohne_urteil = env.get("OHNE_URTEIL") == "1"
    probe = int(env["PROBE"]) if env.get("PROBE") else None
    deckel = int(env.get("DECKEL") or DECKEL)
    urteil, quelle = er.urteil_laden() if urteil_quelle is None else urteil_quelle
    if not quelle and not ohne_urteil:
        print("⛔ kein Urteil (dropship/erotik-tor-2112/urteil_erwachsen.json fehlt) — ohne doppelte Sicherung kein Lauf")
        return 3
    gql = gql or _gql()
    gids, hinweis = kandidaten(urteil, gql, env.get("EXPORT"))
    massn = massnahmen_laden(env.get("KORREKTUR")) if massnahmen is None else massnahmen
    angefasst = ledger_angefasst(ledger)
    live = live_lesen(gql, set(gids) | set(massn))
    teile = {"setzen": [], "schon_entwurf": [], "tag_nachholen": [], "regel_nein": [], "nicht_im_urteil": []}
    for gid in sorted(gids):
        p = live.get(gid)
        if not p:
            teile["regel_nein"].append(({"id": gid, "title": "(nicht gefunden)", "status": "?"}, "gelöscht/unbekannt"))
            continue
        art, g = einteilen(p, urteil, ohne_urteil, None, angefasst)
        teile[art].append((p, g))
    entsch = []   # GRENZFÄLLE mit Massnahme: bleiben aktiv, nur Tags (nie ein Produkt, das zugleich gesetzt wird)
    for gid in sorted(massn):
        p = live.get(gid)
        if p and not any(p is q for q, _ in teile["setzen"]):
            weg, dazu = entschaerfen_plan(p, massn[gid])
            if weg or dazu:
                entsch.append((p, (weg, dazu)))
    heute = heute_gesetzt(ledger)
    jetzt = plan(teile["setzen"], heute, probe, deckel)

    def zeile(p, g):
        return {"gid": er.gid_zahl(p["id"]), "titel": p.get("title"), "status": p.get("status"), "typ": p.get("productType"),
                "grund": g, "urteil": urteil.get(er.gid_zahl(p["id"]), "—"), "kanaele": kanaele(p)}
    bericht = {"stand": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "modus": "SCHARF" if scharf else "TROCKENLAUF",
               "urteil": quelle or "(OHNE_URTEIL)", "kandidaten": hinweis, "deckel": deckel, "heute_schon": heute, "probe": probe,
               "setzen": [zeile(p, g) for p, g in teile["setzen"]], "in_diesem_lauf": [er.gid_zahl(p["id"]) for p, _ in jetzt],
               "tag_nachholen": [zeile(p, g) for p, g in teile["tag_nachholen"]],
               "entschaerfen": [{**zeile(p, "GRENZFALL mit Betreiber-Entscheid — bleibt aktiv"), "tags_weg": w, "tags_dazu": d} for p, (w, d) in entsch],
               "nicht_im_urteil": [zeile(p, g) for p, g in teile["nicht_im_urteil"]],
               "regel_nein": [zeile(p, g) for p, g in teile["regel_nein"]],
               "schon_entwurf": len(teile["schon_entwurf"])}
    pfad = env.get("JSON") or os.path.join(ordner, "trockenlauf.json")
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    json.dump(bericht, open(pfad, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"EROTIK-DURCHSETZEN {bericht['modus']}: {len(gids)} Kandidaten ({hinweis}); Urteil {quelle or '—'}")
    print(f"  setzen {len(teile['setzen'])} (in diesem Lauf {len(jetzt)}, heute schon {heute}, Deckel {deckel}) · "
          f"schon Entwurf/archiviert {len(teile['schon_entwurf'])} · Regel trifft nicht {len(teile['regel_nein'])} · "
          f"nicht im Urteil {len(teile['nicht_im_urteil'])} · Tags nachholen {len(teile['tag_nachholen'])} · GRENZFALL entschärfen {len(entsch)} → {pfad}")
    for p, g in teile["setzen"]:
        print(f"   {'→' if any(p is q for q, _ in jetzt) else ' '} {er.gid_zahl(p['id'])} «{(p.get('title') or '')[:60]}» ({g}) [{', '.join(kanaele(p))}]")
    for p, g in teile["nicht_im_urteil"]:
        print(f"   ? {er.gid_zahl(p['id'])} «{(p.get('title') or '')[:60]}» ({g}) — nicht im Urteil, NICHT gesetzt")
    for p, g in teile["tag_nachholen"]:
        print(f"   + {er.gid_zahl(p['id'])} «{(p.get('title') or '')[:60]}» — {g} (nur Tags nachsetzen)")
    for p, (w, d) in entsch:
        print(f"   ~ {er.gid_zahl(p['id'])} «{(p.get('title') or '')[:60]}» GRENZFALL (Betreiber-Entscheid), bleibt aktiv: Tags weg {w or '—'}, dazu {d or '—'} [{', '.join(kanaele(p))}]")
    if not scharf:
        print("TROCKENLAUF — nichts geändert (SCHARF=1 setzt)")
        return 0
    if not jetzt and not teile["tag_nachholen"] and not entsch:
        print("SCHARF: nichts zu setzen")
        return 0
    sich = os.path.join(ordner, f"sicherung_{time.strftime('%Y%m%d-%H%M%S', time.gmtime())}.jsonl")
    ok = fehl = 0
    for fn, posten, was in ((setzen_scharf, jetzt, "gesetzt"), (nachholen_scharf, teile["tag_nachholen"], "Tags nachgeholt"), (entschaerfen_scharf, entsch, "entschärft")):
        if posten:
            o, f_ = fn(posten, gql, sich, ledger)
            ok += o; fehl += f_
            print(f"SCHARF: {o} {was}, {f_} Fehler")
    print(f"SCHARF fertig: {ok} ok, {fehl} Fehler · Sicherung {sich} · Ledger {ledger}")
    return 1 if fehl else 0


def zurueck(env=None, gql=None, ordner=ORDNER, ledger=LEDGER):
    env = os.environ if env is None else env
    nur = [g for g in (env.get("NUR") or "").split(",") if g.strip()]
    if not nur:
        print("⛔ --zurueck braucht NUR=gid,gid (Rückweg je Produkt, nie pauschal)")
        return 2
    paare = rueck_plan(nur, sicherungen_laden(ordner))
    for gid, s in paare:
        print(f"  {er.gid_zahl(gid)}: " + (f"Sicherung {s['zeit']} → Status {s['status']}, Tags weg: "
                                            f"{', '.join(t for t in TAGS if t not in (s.get('tags') or [])) or '— (waren schon da)'}" if s else "KEINE Sicherung"))
    if env.get("SCHARF") != "1":
        print("TROCKENLAUF des Rückwegs — nichts geändert (SCHARF=1 führt aus)")
        return 0
    ok, fehl = zurueck_scharf(paare, gql or _gql(), ledger)
    print(f"RÜCKWEG: {ok} zurück, {fehl} Fehler")
    return 1 if fehl else 0


# ── Selbsttest (offline) ─────────────────────────────────────────────────────────────────────────────────────────────────
class Attrappe:
    """gql-Attrappe: hält Produkte im Speicher, protokolliert Aufrufe; kaputt=True → productUpdate wirkt nicht (Rücklesen MUSS das merken)."""
    def __init__(self, produkte, kaputt=False, sicherung=None, ohne_tags=False, neu=(), update_loescht_tags=False):
        self.p = {k: dict(v) for k, v in produkte.items()}
        self.log, self.kaputt, self.sicherung, self.ohne_tags, self.neu = [], kaputt, sicherung, ohne_tags, list(neu)
        self.update_loescht_tags = update_loescht_tags   # Runde 2: ein fremder Prozess nimmt die Tags zwischen tagsAdd und dem letzten Rücklesen weg

    def schreibend(self):
        return [x for x in self.log if x[0] in ("update", "tagsAdd", "tagsRemove")]

    def __call__(self, q, v=None):
        if "productUpdate" in q:
            if "$p:ProductUpdateInput!" not in q or "productUpdate(product:$p)" not in q:
                raise AssertionError("alte Form productUpdate(input:) — im aktuellen Admin-Schema nicht mehr vorhanden")
            self.log.append(("update", v["p"]["id"], v["p"]["status"],
                             os.path.exists(self.sicherung) if self.sicherung else None))
            if not self.kaputt:
                self.p[v["p"]["id"]]["status"] = v["p"]["status"]
            if self.update_loescht_tags:
                self.p[v["p"]["id"]]["tags"] = []
            return {"productUpdate": {"userErrors": []}}
        if "tagsAdd" in q:
            self.log.append(("tagsAdd", v["id"]))
            t = self.p[v["id"]].setdefault("tags", [])
            for x in v["t"]:
                if x not in t and not self.ohne_tags:
                    t.append(x)
            return {"tagsAdd": {"userErrors": []}}
        if "nodes(ids" in q:
            self.log.append(("nodes", len(v["ids"])))
            return {"nodes": [({"id": i, "handle": "h", **self.p[i], "p0": True, "p2": True} if i in self.p else None) for i in v["ids"]]}
        if "products(first" in q:
            self.log.append(("neu",))
            passt = re.fullmatch(r"status:active AND created_at:>'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ'", str((v or {}).get("q")))   # filtert wie Shopify (Prüfer R3)
            return {"products": {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": self.neu if passt else []}}
        if "tagsRemove" in q:
            self.log.append(("tagsRemove", v["id"]))
            if self.ohne_tags:
                return {"tagsRemove": {"userErrors": []}}
            self.p[v["id"]]["tags"] = [x for x in self.p[v["id"]].get("tags", []) if x not in v["t"]]
            return {"tagsRemove": {"userErrors": []}}
        if "product(id:" in q:
            x = self.p[v["id"]]
            return {"product": {"status": x["status"], "tags": list(x.get("tags", []))}}
        raise AssertionError("unerwartete Abfrage: " + q[:60])


def selbsttest():
    global PAUSE
    PAUSE = 0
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
        # Neuanlagen seit dem Export: nur über die richtige Suchabfrage (Attrappe filtert wie Shopify; Prüfer R3, 22.12.)
        ex = os.path.join(d, "leer.jsonl")
        open(ex, "w").write("")
        neu_da = kandidaten({}, Attrappe({}, neu=[P("77", "Silikon-Analdildo mit Saugnapf"), P("78", "Baumwoll-Shirt")]), ex)[0]
        gleich("Neuanlage mit Erotik-Titel wird Kandidat", gid_voll("77") in neu_da, True)
        gleich("harmlose Neuanlage wird kein Kandidat", gid_voll("78") in neu_da, False)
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
    # Einzelurteil über die gid: Tag entfernt / Titel ergänzt → bleibt Treffer; fremdes Produkt mit gleichem Titel + normalen Tags nicht
    UE = {"15447929979265": "ERWACHSENEN-WARE"}
    gleich("Einzelurteil, Tag entfernt, gleiche gid → setzen",
           einteilen(P("15447929979265", "Enger Lederhandschuh für Damen", tg=["cj-real"]), UE), ("setzen", "einzel:15447929979265"))
    gleich("Einzelurteil, Titel ergänzt, gleiche gid → setzen",
           einteilen(P("15447929979265", "Enger Lederhandschuh für Damen · 2 Stück", tg=["cj-real"]), UE)[0], "setzen")
    gleich("fremdes Produkt, Einzelurteil-Titel, normale Tags → regel_nein",
           einteilen(P("777", "Enger Lederhandschuh für Damen", tg=["cj-real", "dropship"]), UE)[0], "regel_nein")
    # Rücklesen prüft BEIDE Tags (Status allein genügt nicht)
    with tempfile.TemporaryDirectory() as d:
        a3 = Attrappe({gid_voll("6"): P("6", "Dildo")}, ohne_tags=True)
        ok, fehl = setzen_scharf([(a3.p[gid_voll("6")], "sexspielzeug:dildo")], a3, os.path.join(d, "sicherung_z.jsonl"), os.path.join(d, "l.tsv"))
        gleich("Rücklesen: Status DRAFT, aber Tags fehlen = Fehler", (ok, fehl), (0, 1))
        a4 = Attrappe({gid_voll("6"): P("6", "Dildo")})
        setzen_scharf([(a4.p[gid_voll("6")], "sexspielzeug:dildo")], a4, os.path.join(d, "sicherung_w.jsonl"), os.path.join(d, "l.tsv"))
        gleich("scharf: beide Tags gesetzt (Rückholer kennen adult-auto-draft)", sorted(a4.p[gid_voll("6")]["tags"]), sorted(TAGS))
        b2 = Attrappe({gid_voll("8"): P("8", "Dildo", "DRAFT", tg=TAGS + ["x"])})
        zurueck_scharf([(gid_voll("8"), {"status": "ACTIVE", "tags": ["x", TAG_RUECKHOLER], "titel": "Dildo", "kanaele": []})], b2, os.path.join(d, "l.tsv"))
        gleich("Rückweg: nur der Tag weg, den wir gesetzt haben", sorted(b2.p[gid_voll("8")]["tags"]), sorted(["x", TAG_RUECKHOLER]))
    b3 = Attrappe({gid_voll("8"): P("8", "Dildo", "DRAFT", tg=TAGS)}, ohne_tags=True)
    with tempfile.TemporaryDirectory() as d:
        ok, fehl = zurueck_scharf([(gid_voll("8"), {"status": "ACTIVE", "tags": [], "titel": "Dildo", "kanaele": []})], b3, os.path.join(d, "l.tsv"))
    gleich("Rückweg: Tags liessen sich nicht entfernen = Fehler", (ok, fehl), (0, 1))
    # ── lauf() und zurueck() GANZ (Verdrahtung von Trockenlauf, Deckel, PROBE, Urteil-Pflicht) — Prüfer R1 ──
    import contextlib
    import io

    def still(f, *a, **k):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            r = f(*a, **k)
        return r, buf.getvalue()
    UL = ({"11": "ERWACHSENEN-WARE", "12": "ERWACHSENEN-WARE", "13": "ERWACHSENEN-WARE", "14": "ERWACHSENEN-WARE", "15": "GRENZFALL"}, "attrappe-urteil")

    def welt():
        return {gid_voll("11"): P("11", "Penispumpe mit Vakuumpumpe"), gid_voll("12"): P("12", "Silikon-Analdildo"),
                gid_voll("13"): P("13", "Bondage-Set mit Handfesseln"), gid_voll("14"): P("14", "Vibrator in Rosa", "DRAFT"),
                gid_voll("15"): P("15", "Sexy Abendkleid mit schrägen Schulter", ty="Damenmode")}
    with tempfile.TemporaryDirectory() as d:
        led = os.path.join(d, "l.tsv")
        E0 = {"EXPORT": os.path.join(d, "export.jsonl")}   # Export mit den aktiven Produkten der Attrappen-Welt (Kandidaten auch ohne Urteil)
        with open(E0["EXPORT"], "w", encoding="utf-8") as f:
            for x in welt().values():
                f.write(json.dumps(x, ensure_ascii=False) + "\n")
        for name, extra in (("ohne SCHARF", {}), ("SCHARF=0", {"SCHARF": "0"}), ("SCHARF=true", {"SCHARF": "true"}), ("SCHARF leer", {"SCHARF": ""})):
            a = Attrappe(welt())
            (rc, _aus) = still(lauf, {**E0, **extra}, a, UL, d, led)
            gleich(f"lauf {name}: Exit 0", rc, 0)
            gleich(f"lauf {name}: KEINE schreibende Abfrage (Standard = Trockenlauf)", a.schreibend(), [])
            gleich(f"lauf {name}: keine Sicherung, kein Ledger", (glob.glob(os.path.join(d, "sicherung_*")), os.path.exists(led)), ([], False))
        b = json.load(open(os.path.join(d, "trockenlauf.json"), encoding="utf-8"))
        gleich("lauf Trockenlauf: Liste trägt Modus + 3 zu setzende (Entwurf und Kleid nicht)", (b["modus"], sorted(x["gid"] for x in b["setzen"])), ("TROCKENLAUF", ["11", "12", "13"]))
        a = Attrappe(welt())
        (rc, _aus) = still(lauf, {**E0, "SCHARF": "1", "PROBE": "1"}, a, UL, d, led)
        gleich("lauf SCHARF PROBE=1: genau 1 Produkt geändert", [x[1] for x in a.schreibend() if x[0] == "update"], [gid_voll("11")])
        gleich("lauf SCHARF PROBE=1: die anderen bleiben aktiv", (a.p[gid_voll("12")]["status"], a.p[gid_voll("13")]["status"], a.p[gid_voll("15")]["status"]), ("ACTIVE",) * 3)
        gleich("lauf SCHARF: Sicherung im Ordner, 1 Zeile", [sum(1 for _ in open(x)) for x in glob.glob(os.path.join(d, "sicherung_*.jsonl"))], [1])
        a = Attrappe(welt())
        (rc, _aus) = still(lauf, {**E0, "SCHARF": "1", "DECKEL": "2"}, a, UL, d, led)   # heute schon 1 (Ledger) → frei 1
        gleich("lauf SCHARF DECKEL=2, heute schon 1: genau 1 weiteres", len([x for x in a.schreibend() if x[0] == "update"]), 1)
        a = Attrappe(welt())
        (rc, _aus) = still(lauf, {**E0, "SCHARF": "1", "DECKEL": "2"}, a, UL, d, led)   # heute schon 2 → frei 0
        gleich("lauf SCHARF, Deckel erschöpft: nichts geändert", a.schreibend(), [])
        a = Attrappe(welt())
        (rc, _aus) = still(lauf, {**E0, "SCHARF": "1"}, a, ({}, ""), d, led)
        gleich("lauf ohne Urteil: Exit 3, keine einzige Abfrage", (rc, a.log), (3, []))
        a = Attrappe(welt())
        (rc, _aus) = still(lauf, {**E0, "SCHARF": "1", "DECKEL": "50"}, a, ({"15": "GRENZFALL"}, "attrappe-urteil"), d, led)
        gleich("lauf SCHARF, Regel trifft, aber nicht im Urteil: nichts geändert", a.schreibend(), [])
        # Rückweg ganz
        a = Attrappe({gid_voll("11"): P("11", "Penispumpe mit Vakuumpumpe", "DRAFT", tg=TAGS)})
        (rc, _aus) = still(zurueck, {"NUR": "11"}, a, d, led)
        gleich("zurueck ohne SCHARF: Exit 0, KEINE schreibende Abfrage", (rc, a.schreibend()), (0, []))
        (rc, _aus) = still(zurueck, {"SCHARF": "1"}, a, d, led)
        gleich("zurueck ohne NUR: Exit 2, nichts geändert", (rc, a.schreibend()), (2, []))
        (rc, _aus) = still(zurueck, {"NUR": "11", "SCHARF": "1"}, a, d, led)
        gleich("zurueck SCHARF NUR=11: wieder ACTIVE, Tags weg", (rc, a.p[gid_voll("11")]["status"], a.p[gid_voll("11")]["tags"]), (0, "ACTIVE", []))
    # ── Nachbesserung Runde 2 (Prüfer R2) ──
    # (1) Reihenfolge: ERST Sperr-Tags (zurückgelesen), DANN Entwurf — scheitern die Tags, bleibt der Status unberührt
    with tempfile.TemporaryDirectory() as d:
        led = os.path.join(d, "l.tsv")
        a5 = Attrappe({gid_voll("6"): P("6", "Dildo")}, ohne_tags=True)
        ok, fehl = setzen_scharf([(a5.p[gid_voll("6")], "sexspielzeug:dildo")], a5, os.path.join(d, "sicherung_r2a.jsonl"), led)
        gleich("R2 Tags scheitern: Fehler, KEIN productUpdate, Status bleibt ACTIVE",
               ((ok, fehl), [x for x in a5.log if x[0] == "update"], a5.p[gid_voll("6")]["status"]), ((0, 1), [], "ACTIVE"))
        gleich("R2 Tags scheitern: das Produkt steht beim nächsten Lauf wieder unter «setzen»",
               einteilen(a5.p[gid_voll("6")], {"6": "ERWACHSENEN-WARE"}, angefasst=ledger_angefasst(led))[0], "setzen")
        a7 = Attrappe({gid_voll("7"): P("7", "Dildo")}, update_loescht_tags=True)
        ok, fehl = setzen_scharf([(a7.p[gid_voll("7")], "sexspielzeug:dildo")], a7, os.path.join(d, "sicherung_r2d.jsonl"), os.path.join(d, "l2.tsv"))
        gleich("R2 letztes Rücklesen prüft die Tags noch einmal (Entwurf, aber Tags inzwischen weg = Fehler)", (ok, fehl), (0, 1))
        a6 = Attrappe({gid_voll("6"): P("6", "Dildo")})
        setzen_scharf([(a6.p[gid_voll("6")], "sexspielzeug:dildo")], a6, os.path.join(d, "sicherung_r2b.jsonl"), led)
        gleich("R2 Reihenfolge: tagsAdd VOR productUpdate", [x[0] for x in a6.schreibend()], ["tagsAdd", "update"])
        # (2) tag_nachholen: Entwurf ohne Sperr-Tag, den dieses Werkzeug angefasst hat
        gleich("R2 Ledger: jüngste Zeile zählt (entwurf/fehler ja, zurueck nein)", ledger_angefasst(led), {"6"})
        _ledger(led, gid_voll("6"), "zurueck", "DRAFT", "x", "t")
        gleich("R2 Ledger: nach «zurueck» nicht mehr angefasst", ledger_angefasst(led), set())
    U2 = {"21": "ERWACHSENEN-WARE"}
    gleich("R2 Entwurf OHNE Tags, angefasst → tag_nachholen", einteilen(P("21", "Dildo", "DRAFT"), U2, angefasst={"21"})[0], "tag_nachholen")
    gleich("R2 Entwurf mit EINEM der zwei Tags, angefasst → tag_nachholen", einteilen(P("21", "Dildo", "DRAFT", tg=[TAG]), U2, angefasst={"21"})[0], "tag_nachholen")
    gleich("R2 Entwurf mit beiden Tags, angefasst → schon_entwurf", einteilen(P("21", "Dildo", "DRAFT", tg=TAGS), U2, angefasst={"21"})[0], "schon_entwurf")
    gleich("R2 Entwurf ohne Tags, NICHT angefasst (fremder Entwurf) → schon_entwurf", einteilen(P("21", "Dildo", "DRAFT"), U2, angefasst=set())[0], "schon_entwurf")
    gleich("R2 archiviert, angefasst → schon_entwurf", einteilen(P("21", "Dildo", "ARCHIVED"), U2, angefasst={"21"})[0], "schon_entwurf")
    with tempfile.TemporaryDirectory() as d:
        led = os.path.join(d, "l.tsv")
        _ledger(led, gid_voll("14"), "fehler", "ACTIVE", "x", "Vibrator in Rosa")   # Altlast: Entwurf ohne Tag (alte Reihenfolge)
        E0 = {"EXPORT": os.path.join(d, "export.jsonl")}
        open(E0["EXPORT"], "w").write("")
        a = Attrappe(welt())
        (rc, _aus) = still(lauf, dict(E0), a, UL, d, led, {})
        b = json.load(open(os.path.join(d, "trockenlauf.json"), encoding="utf-8"))
        gleich("R2 lauf Trockenlauf: Altlast unter tag_nachholen gelistet, nichts geschrieben", ([x["gid"] for x in b["tag_nachholen"]], a.schreibend()), (["14"], []))
        (rc, _aus) = still(lauf, {**E0, "SCHARF": "1", "PROBE": "0"}, a, UL, d, led, {})
        gleich("R2 lauf SCHARF: Tags nachgesetzt, Status bleibt DRAFT, kein productUpdate",
               (sorted(a.p[gid_voll("14")]["tags"]), a.p[gid_voll("14")]["status"], [x for x in a.schreibend() if x[0] == "update"]), (sorted(TAGS), "DRAFT", []))
        gleich("R2 Nachholen zählt nicht gegen den Tagesdeckel", heute_gesetzt(led), 0)
        (rc, _aus) = still(lauf, dict(E0), a, UL, d, led, {})
        gleich("R2 danach: nichts mehr nachzuholen", json.load(open(os.path.join(d, "trockenlauf.json"), encoding="utf-8"))["tag_nachholen"], [])
        # (3) GRENZFALL entschärfen (Betreiber-Entscheid): bleibt aktiv, nur Tags
        MN = {gid_voll("16"): {"tags_weg": ["kat-kinder-baby", "sort-kinder-baby"], "tags_dazu": ["adult-nicht-bewerben"], "titel": "Date Night"}}

        def welt2(status="ACTIVE"):
            return {**welt(), gid_voll("16"): P("16", "Date Night Würfel Spiel für Paare", status, ty="Spielzeug & Spiele", tg=["kat-kinder-baby", "cj-real"])}
        a = Attrappe(welt2())
        (rc, _aus) = still(lauf, dict(E0), a, UL, d, led, MN)
        b = json.load(open(os.path.join(d, "trockenlauf.json"), encoding="utf-8"))
        gleich("R2 Trockenlauf: GRENZFALL unter «entschaerfen» (nur vorhandene/fehlende Tags), nicht unter «setzen», nichts geschrieben",
               ([(x["gid"], x["tags_weg"], x["tags_dazu"]) for x in b["entschaerfen"]], "16" in [x["gid"] for x in b["setzen"]], a.schreibend()),
               ([("16", ["kat-kinder-baby"], ["adult-nicht-bewerben"])], False, []))
        (rc, _aus) = still(lauf, {**E0, "SCHARF": "1", "PROBE": "0"}, a, UL, d, led, MN)
        gleich("R2 SCHARF entschärfen: bleibt ACTIVE, Kinder-Tag weg, Sperr-Tag da, fremder Tag bleibt, kein productUpdate",
               (a.p[gid_voll("16")]["status"], sorted(a.p[gid_voll("16")]["tags"]), [x for x in a.schreibend() if x[0] == "update"]),
               ("ACTIVE", ["adult-nicht-bewerben", "cj-real"], []))
        (rc, _aus) = still(lauf, dict(E0), a, UL, d, led, MN)
        gleich("R2 danach: nichts mehr zu entschärfen", json.load(open(os.path.join(d, "trockenlauf.json"), encoding="utf-8"))["entschaerfen"], [])
        (rc, _aus) = still(zurueck, {"NUR": "16", "SCHARF": "1"}, a, d, led)
        gleich("R2 Rückweg der Entschärfung: Kinder-Tag zurück, Sperr-Tag weg, Status ACTIVE",
               (rc, a.p[gid_voll("16")]["status"], sorted(a.p[gid_voll("16")]["tags"])), (0, "ACTIVE", ["cj-real", "kat-kinder-baby"]))
        a = Attrappe(welt2())
        (rc, _aus) = still(lauf, dict(E0), a, UL, d, led, {gid_voll("11"): {"tags_weg": [], "tags_dazu": ["adult-nicht-bewerben"], "titel": "x"}})
        gleich("R2 ein Produkt, das gesetzt wird, steht nicht zugleich unter «entschaerfen»",
               json.load(open(os.path.join(d, "trockenlauf.json"), encoding="utf-8"))["entschaerfen"], [])
        a = Attrappe(welt2("DRAFT"))
        (rc, _aus) = still(lauf, {**E0, "SCHARF": "1", "PROBE": "0"}, a, UL, d, led, MN)
        gleich("R2 GRENZFALL als Entwurf: nicht angefasst", [x for x in a.schreibend() if x[1] == gid_voll("16")], [])
        a = Attrappe(welt2(), ohne_tags=True)
        ok, fehl = entschaerfen_scharf([(a.p[gid_voll("16")], (["kat-kinder-baby"], ["adult-nicht-bewerben"]))], a, os.path.join(d, "sicherung_r2c.jsonl"), led)
        gleich("R2 entschärfen: Tags liessen sich nicht ändern = Fehler (Rücklesen)", (ok, fehl), (0, 1))
        kf2 = os.path.join(d, "korr.json")
        json.dump({"korrekturen": [
            {"gid": gid_voll("31"), "neu": "GRENZFALL", "betreiber_entscheid": True, "massnahme": {"tags_weg": ["a"], "tags_dazu": ["b"]}},
            {"gid": gid_voll("32"), "neu": "ERWACHSENEN-WARE", "massnahme": {"tags_weg": ["a"]}},
            {"gid": gid_voll("33"), "neu": "GRENZFALL", "betreiber_entscheid": True}]}, open(kf2, "w"))
        gleich("R2 Massnahme nur bei GRENZFALL + Betreiber-Entscheid + massnahme", sorted(massnahmen_laden(kf2)), [gid_voll("31")])
    # Datenabgleich mit den ECHTEN Listen (dropship/erotik-tor-2112/). Eine Test-Kopie ohne dropship/ überspringt ihn sichtbar; im Repo
    # selbst fehlen die Dateien nie unbemerkt: lauf() verweigert ohne Urteil (Exit 3).
    echt = os.path.exists(er.URTEIL_STD) and os.path.exists(er.KORREKTUR_STD)
    if not echt:
        print("  (Datenabgleich mit urteil_erwachsen.json/urteil_korrekturen.json übersprungen: Dateien fehlen in dieser Kopie)")
    UR = er.urteil_laden(er.URTEIL_STD, er.KORREKTUR_STD)[0] if echt else {}
    for e_ in (er.REGEL.get("einzel", []) if echt else []):
        gleich(f"R2 jedes Einzelurteil der Regel steht im Urteil als ERWACHSENEN-WARE ({e_['gid']} «{e_['titel'][:30]}»)", UR.get(e_["gid"]), "ERWACHSENEN-WARE")
    echt and gleich("R2 echte Korrektur-Liste: «Date Night Würfel Spiel» trägt die Massnahme (Kinder-Tags weg, adult-nicht-bewerben dazu)",
           massnahmen_laden(er.KORREKTUR_STD).get(gid_voll("15450850623873"), {}).get("tags_dazu"), ["adult-nicht-bewerben"])
    echt and gleich("R2 Urteil: «Intim-Pflegeserum für Frauen» = ERWACHSENEN-WARE (Repo-Kopie + Korrektur), Einzelurteil trifft mit Tag",
           (er.urteil_laden(er.URTEIL_STD, er.KORREKTUR_STD)[0].get("15448824807809"),
            einteilen(P("15448824807809", "Intim-Pflegeserum für Frauen", ty="Hautpflege", tg=["intimpflege", "nicht-bewerben"]), er.urteil_laden(er.URTEIL_STD, er.KORREKTUR_STD)[0])),
           ("ERWACHSENEN-WARE", ("setzen", "einzel:15448824807809")))
    echt and gleich("R2 Urteil: «Date Night Würfel Spiel für Paare» = GRENZFALL → wird nie gesetzt",
           (er.urteil_laden(er.URTEIL_STD, er.KORREKTUR_STD)[0].get("15450850623873"),
            einteilen(P("15450850623873", "Date Night Würfel Spiel für Paare", ty="Spielzeug & Spiele"), er.urteil_laden(er.URTEIL_STD, er.KORREKTUR_STD)[0])[0]),
           ("GRENZFALL", "regel_nein"))
    gleich("Standardpfade liegen im Repo, nicht im Scratchpad", [x for x in (JSON_STD, er.URTEIL_STD, LEDGER, ORDNER) if "scratchpad" in x or not x.startswith(REPO)], [])
    gleich("gid_voll aus Zahl", gid_voll("15486323097985"), "gid://shopify/Product/15486323097985")
    for f in fehler:
        print("  FEHLER", f)
    print(f"SELBSTTEST erotik_durchsetzen: {'grün' if not fehler else 'ROT ' + str(len(fehler))} (Kanarien {len(er.kanarien())})")
    return 1 if fehler else 0


# ── Mutationsprobe (Kopien dieses Werkzeugs ohne je eine Schutzbedingung) ──────────────────────────────────────────────────
SCHUTZ = [
    ("Suchabfrage der Neuanlagen: nur aktive", "status:active AND created_at:>", "status:draft AND created_at:>"),
    ("Suchabfrage der Neuanlagen: NACH dem Export", "status:active AND created_at:>", "status:active AND created_at:<"),
    ("nur ACTIVE wird gesetzt", '    if p.get("status") != "ACTIVE":\n        if p.get("status") == "DRAFT" and er.gid_zahl', '    if False:\n        if p.get("status") == "DRAFT" and er.gid_zahl'),
    ("Regel muss treffen", '    if not g:\n        return "regel_nein", ""\n', ""),
    ("Urteil = doppelte Sicherung", '    if urteil.get(er.gid_zahl(p["id"])) == "ERWACHSENEN-WARE":', '    if True:'),
    ("OHNE_URTEIL nur starke Klassen", '    if ohne_urteil and g.split(":", 1)[0] in STARK:', '    if ohne_urteil:'),
    ("Tagesdeckel", "    frei = max(0, deckel - heute_schon)\n", "    frei = 10 ** 9\n"),
    ("Deckel nie negativ", "    frei = max(0, deckel - heute_schon)\n", "    frei = deckel - heute_schon\n"),
    ("PROBE", "        frei = min(frei, max(0, probe))\n", "        pass\n"),
    ("Tageszählung nur «entwurf»", 'z.startswith(tag) and "\\tentwurf\\t" in z', 'z.startswith(tag)'),
    ("Sicherung vor der Änderung", "    sicherung_schreiben(sicherung, posten)\n    ok = fehl = 0\n", "    ok = fehl = 0\n"),
    ("Rücklesen Status", '        status_ok = n.get("status") == "DRAFT"\n', '        status_ok = True\n'),
    ("Rücklesen Tags", '        tags_ok = all(t in (n.get("tags") or []) for t in TAGS)\n', '        tags_ok = True\n'),
    ("zweiter Tag für die Rückholer", 'TAGS = [TAG, TAG_RUECKHOLER] ', 'TAGS = [TAG] '),
    ("Rückweg: Tag nur weg, wenn wir ihn gesetzt haben", '        weg = [t for t in vw if t not in (s.get("tags") or [])]   # Tags nur entfernen, wenn ER sie gesetzt hat', '        weg = list(vw)'),
    ("Rückweg: Rücklesen der Tags", '        tag_ok = all((t in (n.get("tags") or [])) == (t in (s.get("tags") or [])) for t in vw)', '        tag_ok = True'),
    ("lauf: Standard = Trockenlauf (nur SCHARF=1)", '    scharf = env.get("SCHARF") == "1"\n    ohne_urteil', '    scharf = env.get("SCHARF") != "0"\n    ohne_urteil'),
    ("lauf: Deckel und PROBE über plan()", '    jetzt = plan(teile["setzen"], heute, probe, deckel)', '    jetzt = teile["setzen"]'),
    ("lauf: Deckel aus der Umgebung", '    jetzt = plan(teile["setzen"], heute, probe, deckel)', '    jetzt = plan(teile["setzen"], heute, probe)'),
    ("lauf: Tageszählung aus dem Ledger", '    heute = heute_gesetzt(ledger)\n', '    heute = 0\n'),
    ("lauf: ohne Urteil kein Lauf", '    if not quelle and not ohne_urteil:', '    if False:'),
    ("lauf: Urteil-Pflicht auch scharf", '        art, g = einteilen(p, urteil, ohne_urteil, None, angefasst)', '        art, g = einteilen(p, urteil, True, None, angefasst)'),
    ("Rückweg: Standard = Trockenlauf", '    if env.get("SCHARF") != "1":\n        print("TROCKENLAUF des Rückwegs', '    if env.get("SCHARF") == "0":\n        print("TROCKENLAUF des Rückwegs'),
    ("Rückweg: nur mit NUR", '    if not nur:\n        print("⛔ --zurueck braucht NUR=gid,gid (Rückweg je Produkt, nie pauschal)")\n        return 2\n', '    if not nur:\n        nur = ["11"]\n'),
    ("Einzelurteil über die gid", 'p.get("tags"), None, p.get("id"))   # mit gid', 'p.get("tags"))   # mit gid'),
    ("R2 ohne Sperr-Tag kein Entwurf (Tags zuerst, zurückgelesen)", '        if ue or not all(t in (n.get("tags") or []) for t in TAGS):   # ohne Sperr-Tag kein Entwurf', '        if False:   # ohne Sperr-Tag kein Entwurf'),
    ("R2 Tags nachholen überhaupt", '        if p.get("status") == "DRAFT" and er.gid_zahl(p.get("id")) in angefasst and not all(', '        if False and er.gid_zahl(p.get("id")) in angefasst and not all('),
    ("R2 Tags nachholen nur bei eigenen Entwürfen (Ledger)", '        if p.get("status") == "DRAFT" and er.gid_zahl(p.get("id")) in angefasst and not all(', '        if p.get("status") == "DRAFT" and not all('),
    ("R2 Tags nachholen nur bei DRAFT (nicht archiviert)", '        if p.get("status") == "DRAFT" and er.gid_zahl(p.get("id")) in angefasst and not all(', '        if er.gid_zahl(p.get("id")) in angefasst and not all('),
    ("R2 Ledger: «zurueck» nimmt aus «angefasst»", '    return {g for g, a in letzte.items() if a in ("entwurf", "fehler")}', '    return set(letzte)'),
    ("R2 lauf: Ledger an einteilen übergeben", '        art, g = einteilen(p, urteil, ohne_urteil, None, angefasst)', '        art, g = einteilen(p, urteil, ohne_urteil, None, ())'),
    ("R2 entschärfen nur AKTIVE", '    if p.get("status") != "ACTIVE":\n        return [], []\n', ''),
    ("R2 entschärfen: nur vorhandene Tags wegnehmen", 'return [t for t in m["tags_weg"] if t in tg], ', 'return list(m["tags_weg"]), '),
    ("R2 entschärfen: Rücklesen der Tags", '        if ue or any(t in tg for t in weg) or not all(t in tg for t in dazu) or n.get("status") != p.get("status"):', '        if ue:'),
    ("R2 entschärfen: Sicherung trägt die verwalteten Tags", '**({"verwaltet": vw[0]} if vw else {}),', ''),
    ("R2 Rückweg stellt weggenommene Tags wieder her", '        dazu = [t for t in (s.get("verwaltet") or []) if t in (s.get("tags") or [])]', '        dazu = []'),
    ("R2 Massnahme nur bei GRENZFALL mit Betreiber-Entscheid", '            if m and x.get("betreiber_entscheid") and x.get("neu") == "GRENZFALL":', '            if m:'),
    ("R2 ein zu setzendes Produkt wird nicht zugleich entschärft", '        if p and not any(p is q for q, _ in teile["setzen"]):', '        if p:'),
    ("neue Form productUpdate(product:)", 'M_UPDATE = "mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{field message}}}"', 'M_UPDATE = "mutation($p:ProductInput!){productUpdate(input:$p){userErrors{message}}}"'),
    ("Rückweg ohne Sicherung nicht anfassen", '        if not s:\n            print(f"  ⚠️ {er.gid_zahl(gid)}: keine Sicherung — nicht angefasst"); fehl += 1; continue\n',
     '        if not s:\n            s = {"status": "ACTIVE", "tags": [], "titel": "", "kanaele": []}\n'),
    ("jüngste Sicherung gewinnt", 'if x["gid"] not in beste or x["zeit"] >= beste[x["gid"]]["zeit"]:', 'if x["gid"] not in beste:'),
]


def mutation():
    r1 = er.mutationsprobe(laut=False)
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    nicht, fehlt = [], []
    with tempfile.TemporaryDirectory() as d:
        code = quelle[:quelle.index("SCHUTZ = [")]   # der Anker muss im CODE stehen, nicht nur in dieser Liste (Runde 2)
        for name, alt, neu in SCHUTZ:
            if alt not in code:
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
