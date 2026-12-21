#!/usr/bin/env python3
"""haupt_tausch.py — Hauptbild-Tausch von Hand (Sichtung der Sitzung) über die Funktionen von automation/google_bild_tausch.py:
productReorderMedia + Rücklesen (_nach_vorn), Ledger dropship/_google_bild_tausch.tsv (Art «tausch-m»), IDs für die Sperre.
Rückweg: SCHARF=1 python3 automation/google_bild_tausch.py --rueckweg <handle>
  python3 haupt_tausch.py handle alt_suffix neu_suffix "Notiz"        (trocken)    SCHARF=1 … schreibt"""
import os, sys, time
REPO = "/home/user/aban-news-landing"
sys.path.insert(0, REPO + "/automation")
import google_bild_tausch as gbt
import bildtausch_sperre as bs
import werbetest_sperre as wts
h, alt_s, neu_s, notiz = sys.argv[1:5]
SCHARF = os.environ.get("SCHARF") == "1"
if wts.gesperrt(h):
    raise SystemExit("SPERRE (Werbetest) " + h)
p = gbt.hw.gql('query($h:String!){p:productByIdentifier(identifier:{handle:$h}){id status tags onG:publishedOnPublication(publicationId:"%s") '
               'media(first:100){nodes{id}} variants(first:100){nodes{id media(first:1){nodes{id}}}}}}' % gbt.GOOGLE, {"h": h})["data"]["p"]
ids = [m["id"] for m in p["media"]["nodes"]]
alt = [i for i in ids if i.endswith(alt_s)]; neu = [i for i in ids if i.endswith(neu_s)]
vm = [v["media"]["nodes"][0]["id"] for v in p["variants"]["nodes"] if v["media"]["nodes"]]
assert p["status"] == "ACTIVE" and p["onG"], ("nicht lebend", p["status"], p["onG"])
assert "duplikat-auto-draft" not in p["tags"]
assert len(alt) == 1 and len(neu) == 1 and ids[0] == alt[0], ("Bilder passen nicht", ids[0], alt, neu)
assert not vm, f"Varianten mit eigenem Bild ({len(vm)}): Google nimmt das Variantenbild — Hauptbild-Tausch wirkt nicht"
print(f"{'tausche' if SCHARF else 'würde tauschen'} {h}: {alt[0][-8:]} → {neu[0][-8:]} · {len(p['variants']['nodes'])} Variante(n) ohne eigenes Bild")
if SCHARF:
    grund = gbt._nach_vorn(p["id"], neu[0])
    if grund:
        raise SystemExit("FEHLER " + grund)
    with open(gbt.LEDGER, "a", encoding="utf-8") as f:
        f.write(f"{h}\t{time.strftime('%Y-%m-%d')}\ttausch-m\t{alt[0]}\t{neu[0]}\t{notiz}\n")
    bs.ids_merken([(h, p["id"])])
    erst = gbt.hw.gql('{product(id:"%s"){status media(first:1){nodes{id status}}}}' % p["id"])["data"]["product"]
    print("zurückgelesen: erstes Bild", erst["media"]["nodes"][0]["id"][-8:], erst["media"]["nodes"][0]["status"], erst["status"])
