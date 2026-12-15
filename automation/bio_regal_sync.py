#!/usr/bin/env python3
"""bio_regal_sync.py — das «Link in Bio»-Regal folgt den Posts (15.12.2026).

ANLASS (Codex-Berichte 28.11.–15.12., Lehre 4 in dropship/CODEX-LEHREN-SOCIAL-1512.md): hinter /ig, /tt, /fr/ig, /fr/tt liegt die manuelle
Kollektion 756379189639 («Bio-Regal»). Das gerade beworbene Produkt fehlte dort fast jedes Mal (Cascade, Gemüsebrett, Mandoline, Bürste,
Mondlampe, Lichterkette, Reiseadapter …); Codex setzte es jedes Mal von Hand auf Platz 1. Kein Poster übergab das Produkt.

TUT: liest automation/reels_seed.csv (Status «posted…», posted_at in den letzten TAGE Tagen, Produkt aus «luxestyle.ch/products/<handle>» in
der Caption), jüngster Post zuerst; aktive Produkte, die nicht schon in den ersten VORNE Plätzen stehen, werden aufgenommen
(collectionAddProducts) und nach vorne gesetzt (collectionReorderProducts); übrige Reihenfolge bleibt. Produkte mit Tag auswahl-offen bleiben
draussen (Preis noch offen). Danach Rücklesen.

  python3 automation/bio_regal_sync.py              # Trockenlauf
  SCHARF=1 python3 automation/bio_regal_sync.py     # schreiben + zurücklesen; letzte Zeile «BIO-REGAL: …»
  python3 automation/bio_regal_sync.py --selbsttest
"""
import csv, datetime as dt, os, re, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
SEED = os.path.join(HIER, "reels_seed.csv")
REGAL = "gid://shopify/Collection/756379189639"
TAGE = int(os.environ.get("TAGE", "7"))
VORNE = int(os.environ.get("VORNE", "12"))
SCHARF = os.environ.get("SCHARF") == "1"
HANDLE_RE = re.compile(r"luxestyle\.ch/(?:fr/)?products/([a-z0-9][a-z0-9\-]*)")


def gepostete_handles(zeilen, jetzt, tage=TAGE):
    """Zeilen (dicts aus reels_seed.csv) → Handles, jüngster Post zuerst, ohne Doppel."""
    grenze = jetzt - dt.timedelta(days=tage)
    treffer = []
    for z in zeilen:
        if not (z.get("status") or "").startswith("posted"):
            continue
        try:
            t = dt.datetime.fromisoformat((z.get("posted_at") or "").replace("Z", "+00:00"))
        except ValueError:
            continue
        if t < grenze or t > jetzt + dt.timedelta(hours=1):
            continue
        m = HANDLE_RE.search(z.get("caption") or "")
        if m:
            treffer.append((t, m.group(1)))
    aus, gesehen = [], set()
    for _, h in sorted(treffer, key=lambda x: x[0], reverse=True):
        if h not in gesehen:
            gesehen.add(h)
            aus.append(h)
    return aus


def plan(handles, regal_ids, produkte, vorne=VORNE):
    """handles: jüngste zuerst; regal_ids: aktuelle Reihenfolge (IDs); produkte: handle → (id, aktiv, tags).
    → (neu_aufnehmen [ids], moves [(id, pos)]) — die ersten `vorne` Plätze bekommen die beworbenen Produkte in Post-Reihenfolge."""
    soll = []
    for h in handles:
        p = produkte.get(h)
        if not p or not p[1] or "auswahl-offen" in (p[2] or []):
            continue
        if p[0] not in soll:
            soll.append(p[0])
    soll = soll[:vorne]
    neu = [i for i in soll if i not in regal_ids]
    if regal_ids[:len(soll)] == soll:
        return neu, []
    return neu, [(i, n) for n, i in enumerate(soll)]


def main():
    from kaufwille_zeile import gql
    jetzt = dt.datetime.now(dt.timezone.utc)
    zeilen = list(csv.DictReader(open(SEED, encoding="utf-8")))
    handles = gepostete_handles(zeilen, jetzt)
    produkte = {}
    for h in handles:
        p = gql('query($h:String!){productByHandle(handle:$h){id status tags}}', {"h": h})
        p = (p or {}).get("productByHandle")
        if p:
            produkte[h] = (p["id"], p["status"] == "ACTIVE", p["tags"])

    def regal():
        out, cur = [], None
        while True:
            d = gql('query($id:ID!,$a:String){collection(id:$id){products(first:250,after:$a,sortKey:COLLECTION_DEFAULT){pageInfo{hasNextPage endCursor} nodes{id}}}}',
                    {"id": REGAL, "a": cur})["collection"]["products"]
            out += [n["id"] for n in d["nodes"]]
            if not d["pageInfo"]["hasNextPage"]:
                return out
            cur = d["pageInfo"]["endCursor"]
    ids = regal()
    neu, moves = plan(handles, ids, produkte)
    print(f"Posts {TAGE} T: {len(handles)} Produkte · im Shop aktiv: {sum(1 for p in produkte.values() if p[1])} · Regal {len(ids)} · neu {len(neu)} · Umstellung {len(moves)}"
          + ("" if SCHARF else " · TROCKEN"))
    if not SCHARF or (not neu and not moves):
        print(f"BIO-REGAL: {'ok' if not neu and not moves else 'offen'} ({len(handles)} beworbene, Regal {len(ids)})")
        return 0
    if neu:
        r = gql('mutation($id:ID!,$p:[ID!]!){collectionAddProducts(id:$id,productIds:$p){userErrors{message}}}', {"id": REGAL, "p": neu})
        if r["collectionAddProducts"]["userErrors"]:
            print("BIO-REGAL: ⚠️ Aufnahme abgelehnt", r["collectionAddProducts"]["userErrors"]); return 1
        time.sleep(3)
    if moves:
        r = gql('mutation($id:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$id,moves:$m){userErrors{message}}}',
                {"id": REGAL, "m": [{"id": i, "newPosition": str(n)} for i, n in moves]})
        if r["collectionReorderProducts"]["userErrors"]:
            print("BIO-REGAL: ⚠️ Umstellung abgelehnt", r["collectionReorderProducts"]["userErrors"]); return 1
        time.sleep(6)
    ids2 = regal()
    soll = [i for i, _ in moves] or neu
    ok = ids2[:len(soll)] == soll if moves else all(i in ids2 for i in neu)
    print(f"BIO-REGAL: {'✅' if ok else '⚠️'} {len(neu)} aufgenommen, vorne {len(soll)} (zurückgelesen {'ok' if ok else 'ABWEICHEND'}), Regal {len(ids2)}")
    return 0 if ok else 1


def selbsttest():
    f = []
    j = dt.datetime(2026, 12, 15, 20, 0, tzinfo=dt.timezone.utc)
    Z = lambda h, t, s="posted": {"status": s, "posted_at": t, "caption": f"Text 🔗 luxestyle.ch/products/{h} (Link in Bio)"}
    z = [Z("alt", "2026-12-01T10:00:00Z"), Z("a", "2026-12-14T10:00:00Z"), Z("b", "2026-12-15T19:00:00.000Z"), Z("a", "2026-12-13T10:00:00Z"),
         Z("c", "2026-12-15T18:00:00Z", "ready"), {"status": "posted", "posted_at": "kaputt", "caption": "luxestyle.ch/products/x"},
         {"status": "posted-youtube", "posted_at": "2026-12-12T10:00:00Z", "caption": "luxestyle.ch/fr/products/d-fr"}]
    h = gepostete_handles(z, j)
    if h != ["b", "a", "d-fr"]:
        f.append(f"A Handles {h} (soll b, a, d-fr: jüngste zuerst, ohne alt/ready/kaputt, Doppel einmal)")
    P = {"a": ("A", True, []), "b": ("B", True, []), "d": ("D", False, []), "o": ("O", True, ["auswahl-offen"])}
    neu, mv = plan(["b", "a", "d", "o", "fehlt"], ["X", "A", "Y"], P)
    if neu != ["B"] or mv != [("B", 0), ("A", 1)]:
        f.append(f"B Plan {neu} {mv} (B neu, B/A nach vorne; Entwurf, auswahl-offen und Fehlendes draussen)")
    neu, mv = plan(["b", "a"], ["B", "A", "X"], P)
    if neu or mv:
        f.append("C schon richtig → nichts tun")
    neu, mv = plan(["a", "b"], ["B", "A"], P, vorne=1)
    if mv != [("A", 0)]:
        f.append(f"D Deckel vorne=1: {mv}")
    if f:
        print("SELBSTTEST FEHLGESCHLAGEN:\n  " + "\n  ".join(f)); return 1
    print("SELBSTTEST OK: 4 Fälle"); return 0


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main())
