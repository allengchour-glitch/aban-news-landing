"""Nimmt Produkte ohne jede Lieferanten-Referenz aus dem Verkauf.

WARUM (belegt, nicht vermutet): Bestellung **#1008** ging über ein Produkt ohne SKU ein und
konnte nie ausgeliefert werden — der Kunde hatte bezahlt, und niemand konnte feststellen, wo
die Ware zu bestellen wäre. Seither steht die Regel im Projekt-Gedächtnis (§14): «Produkte
OHNE Lieferanten-SKU sind unprüfbar = unverkäuflich». Für BigBuy setzt der Viability-Guard sie
schon um; ein Alt-Bestand vom 21.05.2026 ist damals durchgerutscht.

Der Katalog-Audit vom 10.08. hat **266 aktive Produkte ohne SKU auf JEDER Variante** gefunden
(nicht nur auf der ersten — das wurde eigens nachgeprüft). Ein Blick in die Bestellhistorie
bestätigt das Muster: von zehn Bestellungen ist genau die eine ohne SKU (#1008) bis heute
unerfüllt.

Diese Produkte sehen gut aus — gepflegte Titel, schöne Bilder, teils als «bestseller»
markiert. Genau das macht sie gefährlich: sie werden bevorzugt gekauft und können dann nicht
geliefert werden. Ein Verkauf, der zurückabgewickelt werden muss, kostet mehr als ein Verkauf,
der nie zustande kommt.

REVERSIBEL: Es wird nur auf DRAFT gesetzt und mit `keine-lieferanten-ref` markiert — nichts
gelöscht. Sobald eine Bezugsquelle eingetragen ist, holt `REVIVE=1` das Produkt zurück.
Print-on-Demand ist ausgenommen: dort ist Printful die Quelle, die Variantennummer steht in
der SKU-Spalte des Fulfillment-Dienstes (Regel 4 — der Editor ist heilig).

DRY=1 meldet nur. REVIVE=1 macht die Änderung rückgängig.
"""
import json, os, re, subprocess, time

TOK = open("/tmp/cj_shop_token.txt").read().strip()
DRY = os.environ.get("DRY") == "1"
REVIVE = os.environ.get("REVIVE") == "1"
LEDGER = "dropship/_ohne_lieferantenref.txt"
TAG = "keine-lieferanten-ref"
# 29.09.2026: frei getippte LX-Slugs der Juni-Handkuratierung (LX-23-…, LX-DIFF-WHITE, LXSCH-GIFT-…); Bündel ausgenommen.
LX_HAND = re.compile(r'^lx-(?!bundle-)', re.I)   # nur zur Meldung
POD = re.compile(r'printful|^fertig-|^pod-|selbstgestalten', re.I)

# ⚠️ 20.08.2026: Eine SKU zu HABEN ist nicht dasselbe wie eine QUELLE zu haben.
# Der Juni-Import legte 65 Produkte mit frei getippten Slugs an, die sich als Referenz
# tarnen: «CJ-ANTIGRAV-HUMID», «cj-bag-capri», «cool-turtle», «FENRIR-BLK». Das Präfix
# «CJ-» kann jeder tippen; bei CJ existiert dahinter nichts (API: 1602001 Product not
# found). Deshalb wird hier die FORM geprüft, nicht der Anfangsbuchstabe.
_KERN = [
    re.compile(r'^CJ[A-Z]{2}[0-9A-Z]{6,}', re.I),          # CJ-Varianten-SKU: CJYD…/CJBQ…/CJSL…
    re.compile(r'^\d{9,}'),                                # CJ-pid (lange Zahl)
    re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-', re.I),   # UUID (CJ + Gelato-POD)
]


def gueltige_ref(sku):
    """True, wenn die SKU die FORM einer echten Lieferantenreferenz hat.

    Bewusst grosszügig: lieber eine erfundene SKU durchlassen als ein bestellbares
    Produkt draften. Bekannte Formen (Stand 20.08.2026, gegen den Live-Katalog geprüft):
      CJ-2606160740461633600 · cj-CJBQ2934265 · CJ-CJYD292641701AZ-Black · CJYD291508502BY
      bb-S3414715 · BB-V0100921 · fortura-… · LX-… · 5599797_4012 (Printful)
      aee8d787-63c4-41a9-… (Gelato-POD)
    """
    s = (sku or "").strip()
    if not s:
        return False
    low = s.lower()
    # 29.09.2026: «lx-» galt pauschal als Quelle. Echt ist nur das eigene Bündel «LX-BUNDLE-…» (aus eigenen, belegten
    # Artikeln). «LX-23-KRISTALL-SET-3-TEILIG», «LX-DIFF-WHITE», «LXSCH-GIFT-…» sind frei getippte Slugs der Juni-
    # Handkuratierung — COWORK-AUFTRAEGE.md: «handkuratierte Altprodukte ohne Lieferanten dahinter»; 0 Bestellungen je.
    # Das Kristall-Set hatte am 29.09. einen Warenkorb UND eine Kasse (die #1008-Klasse, fast ausgelöst).
    if low.startswith(("bb-", "fortura-", "lx-bundle-", "lxsch-gift-")):   # eigene Bündel (Journal 28.08.)
        return True
    if re.match(r'^\d{6,}_\d+$', s):                       # Printful <sync>_<variant>
        return True
    kern = re.sub(r'^cj-', '', s, flags=re.I)               # Präfix abziehen, Kern prüfen
    return any(k.match(kern) for k in _KERN)


def dsers_artikel(pfad="dropship/_dsers_artikel.tsv"):
    """29.12.2026: Artikel aus der App DSers — ihre Quelle steht in DSers, nicht in der Artikelnummer (Verzeichnis: dsers_pflege.py)."""
    try:
        return {z.split("\t")[0] for z in open(pfad, encoding="utf-8") if z[:1].isdigit()}
    except OSError:
        return set()


def hat_quelle(p, dsers=None):
    """Produkt gilt als bestellbar, wenn IRGENDEINE Variante eine formgültige Referenz trägt oder es im DSers-Verzeichnis steht."""
    return any(gueltige_ref(v["sku"]) for v in p["variants"]["nodes"]) or \
        str(p.get("id") or "").split("/")[-1] in (dsers_artikel() if dsers is None else dsers)


def ist_dienstleistung(p):
    """29.12.2026: Der Betreiber legt über die App Muse eigene Dienstleistungen an (Typ «Dienstleistung», kein Versand, keine Artikelnummer).
    Dahinter steht kein Lieferant; ob sie verkauft werden, entscheidet er. Nur der genaue Typ zählt."""
    return str(p.get("productType") or "").strip().lower() == "dienstleistung"


def gql(q, v=None):
    with open("/tmp/_or.json", "w") as f:
        f.write(json.dumps({"query": q, "variables": v or {}}))
    grund = "kein Versuch ausgefuehrt"
    drossel = 0; versuche = 0       # Drosselungen zaehlen nicht als Fehlversuch
    while versuche < 4:
        r = subprocess.run(["curl", "-s", "--max-time", "60",
                            "https://au3j0y-hq.myshopify.com/admin/api/2026-01/graphql.json",
                            "-H", "X-Shopify-Access-Token: " + TOK,
                            "-H", "Content-Type: application/json",
                            "--data-binary", "@/tmp/_or.json"], capture_output=True, text=True)
        # ⚠️ 17.09.2026: Hier stand `except Exception: pass` — der GRUND wurde
        # verschluckt. 15 Waechter meldeten «Shopify antwortet nicht», und keiner
        # konnte sagen warum. Ein Fehler ohne Grund ist eine Sackgasse fuer den,
        # der ihn als naechstes liest.
        try:
            d = json.loads(r.stdout)
            if "data" in d:
                return d
            grund = str(d.get("errors") or d)[:300]
            # THROTTLED ist kein Fehler, sondern eine Bitte um Geduld: der Eimer
            # fuellt sich mit restoreRate pro Sekunde, eine teure Abfrage braucht
            # laenger als der feste Kurzschlaf.
            if "THROTTLED" in grund.upper():
                # ⚠️ 21.09.2026: der feste 12-s-Schlaf reichte nicht. Nach JEDEM stuendlichen
                # Container-Neustart startet der Aufseher ~25 Waechter auf EINEN 2000-Punkte-
                # Eimer (100/s Nachlauf); wer hier nach 4 Versuchen aufgab, schrieb einen
                # Traceback ins Log und wartete auf den naechsten Aufseher-Zyklus — 30 min fuer
                # die 13 Reiniger, 24 h fuer die Tageswaechter (Start nach Log-ALTER). Gemessen
                # 09:08-Runde: 4 von 21 Waechtern so gestorben. Shopify sagt
                # in throttleStatus, wie lange es dauert — fragen statt raten (menue_links, frueh).
                drossel += 1
                wartezeit = 12.0
                try:
                    _k = (d.get("extensions") or {}).get("cost") or {}
                    _t = _k.get("throttleStatus") or {}
                    _fehlt = max(float(_k.get("requestedQueryCost") or 0), 600.0) - float(_t.get("currentlyAvailable") or 0)  # 03.10.: bis zum Eimer-Boden warten, nicht nur bis zur eigenen Anfrage
                    _rate = float(_t.get("restoreRate") or 0)
                    if _fehlt > 0 and _rate > 0:
                        wartezeit = min(30.0, _fehlt / _rate + 0.5)
                except Exception:
                    pass
                time.sleep(wartezeit)
                if drossel < 40:
                    continue
                grund = "40x gedrosselt (Eimer dauerhaft leer): " + grund
                break
        except Exception as e:
            roh = (r.stdout or "")[:200]
            grund = "Antwort unlesbar (" + type(e).__name__ + "): " + roh
        versuche += 1
        time.sleep(3)
    # ⚠️ 05.09.2026: Hier stand `return {}`. Faellt die Anmeldung aus (die Custom-App
    # war weg), kann der Aufrufer ein leeres Dict nicht von einer geglueckten Mutation
    # ohne userErrors unterscheiden — er quittiert dann Arbeit, die nie stattfand.
    # Ein lauter Abbruch ist hier richtig: eine falsche Quittung ueberspringt den Fall
    # fuer immer, ein Absturz nur diesen Lauf.
    raise RuntimeError("Shopify antwortet nicht (alle Versuche erschoepft) — Lauf abgebrochen, damit nichts falsch quittiert wird. Letzter Grund: " + grund)


def wiederbeleben():
    cur, n = None, 0
    while True:
        d = gql('query($c:String){products(first:100,after:$c,query:"status:DRAFT AND tag:'
                + TAG + '"){pageInfo{hasNextPage endCursor} nodes{id title tags '
                'variants(first:50){nodes{sku}}}}}', {"c": cur})
        pg = (d.get("data") or {}).get("products")
        if not pg:
            break
        for p in pg["nodes"]:
            if not hat_quelle(p):
                continue          # immer noch keine (formgültige) Quelle -> bleibt draussen
            from klinge_ch_wache import klingen_tor          # 27.12.2026: Klinge, Sperr-Tag oder «…-nicht-live» → nie zurück
            gesperrt, grund = klingen_tor(p["title"], p.get("tags"))
            if gesperrt:
                print(f"  ⛔ bleibt Entwurf: {p['title'][:50]} — {grund}", flush=True)
                continue
            n += 1
            print(f"  ♻️ zurück: {p['title'][:56]}", flush=True)
            if DRY:
                continue
            gql('mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}',
                {"i": {"id": p["id"], "status": "ACTIVE"}})
            gql('mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t)'
                '{userErrors{message}}}', {"id": p["id"], "t": [TAG]})
            time.sleep(0.25)
        if not pg["pageInfo"]["hasNextPage"]:
            break
        cur = pg["pageInfo"]["endCursor"]
    print(f"{'(DRY) ' if DRY else ''}FERTIG: {n} wiederbelebt")


def main():
    if REVIVE:
        return wiederbeleben()
    cur, treffer, geprueft, pod = None, [], 0, 0
    gk = 0        # 29.11.2026: Geschenkkarten haben nie eine Lieferanten-SKU (Shopify liefert den Code) -> verschont
    dienst = 0
    schein = []   # SKU sieht aus wie eine Referenz, ist aber keine
    while True:
        d = gql('query($c:String){products(first:100,after:$c,query:"status:ACTIVE"){'
                'pageInfo{hasNextPage endCursor} nodes{id title tags isGiftCard productType '
                'variants(first:60){nodes{sku}}}}}', {"c": cur})
        pg = (d.get("data") or {}).get("products")
        if not pg:
            break
        for p in pg["nodes"]:
            geprueft += 1
            if p.get("isGiftCard"):
                gk += 1                        # 29.11.2026: luxestyle-gutschein wurde 11:36 UTC gedraftet (Seite 404)
                continue
            if ist_dienstleistung(p):
                dienst += 1                    # 29.12.2026: Dienstleistung des Betreibers (App Muse), nie eine Lieferanten-SKU
                continue
            if any((v["sku"] or "").strip() for v in p["variants"]["nodes"]):
                # SKU vorhanden — aber trägt sie die FORM einer echten Referenz?
                # Diese Klasse wird NUR GEMELDET, nicht gedraftet: ein zu strenges
                # Formmuster über 41'000 Produkte würde gültige Ware aus dem Verkauf
                # nehmen. Erst mit DRY-Ausgabe gegenprüfen, dann von Hand entscheiden.
                if not hat_quelle(p) and not any(POD.search(t) for t in p["tags"]):
                    skus = [v["sku"].strip() for v in p["variants"]["nodes"] if (v["sku"] or "").strip()]
                    # LX-Hand-Slugs werden GEMELDET, nicht gedraftet: Journal 28.08. — die Handkuratierung trägt
                    # Bewertungen (Jade Roller 5,0★), pauschales Draften ist Betreiber-Entscheid.
                    schein.append((p["id"], p["title"], skus[:1]))
                continue
            if any(POD.search(t) for t in p["tags"]):
                pod += 1                       # Printful liefert — Quelle ist dort hinterlegt
                continue
            treffer.append((p["id"], p["title"]))
        if geprueft % 5000 < 100:
            print(f"  … {geprueft} geprüft | ohne Quelle {len(treffer)} | POD verschont {pod}",
                  flush=True)
        if not pg["pageInfo"]["hasNextPage"]:
            break
        cur = pg["pageInfo"]["endCursor"]

    print(f"{geprueft} aktive Produkte | ohne jede Lieferanten-SKU: {len(treffer)} "
          f"| POD ausgenommen: {pod} | Geschenkkarten verschont: {gk} | Dienstleistungen verschont: {dienst}", flush=True)
    if schein:
        print(f"⚠️ {len(schein)} Produkte tragen eine SKU OHNE gültige Referenzform "
              f"(getarnte Slugs wie 'CJ-ANTIGRAV-HUMID' / 'cool-turtle') — nur gemeldet:",
              flush=True)
        for gid, titel, sku in schein[:15]:
            print(f"  ❓ {gid.split('/')[-1]} {sku} {titel[:52]}", flush=True)
    f = open(LEDGER, "a")
    n = 0
    for gid, titel in treffer:
        n += 1
        if n <= 15 or DRY:
            print(f"  ⛔ {titel[:60]}", flush=True)
        if DRY:
            continue
        gql('mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}',
            {"i": {"id": gid, "status": "DRAFT"}})
        gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}',
            {"id": gid, "t": [TAG]})
        f.write(f"{gid}\tdraft-ohne-quelle\t{titel}\n"); f.flush()
        time.sleep(0.25)
    print(f"{'(DRY) ' if DRY else ''}FERTIG: {n} auf DRAFT (rückholbar mit REVIVE=1)")


if __name__ == "__main__":
    main()
