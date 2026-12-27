"""Prüft, ob CJ-Ware überhaupt in die Schweiz versendet werden kann — und nimmt den Rest raus.

BELEG FÜR DIE NOTWENDIGKEIT: Das negative Auszahlungsguthaben vom 10.08. (−CHF 32.69) ist die
Rechnung für fünf Bestellungen über zusammen CHF 955, die alle erstattet werden mussten, weil
die Ware nicht lieferbar war. Die Zahlungsgebühren (CHF 31.22) bleiben beim Shop hängen, und
fünf Kundinnen und Kunden haben bezahlt und nichts bekommen.

Für BigBuy gibt es diese Prüfung längst (`bigbuy_viability_guard.mjs`, «404 No shipping options
= nie in die CH versendbar»). Für CJ fehlte sie — obwohl CJ inzwischen den weitaus grössten
Teil des Sortiments stellt.

METHODE, und warum sie belastbar ist: `logistic/freightCalculate` liefert für einen 500-g-
Artikel **11 Versandoptionen** (USD 13–15, 5–17 Tage), für einen 18-kg-Kletterbaum dagegen
**null Optionen — bei identischem `code: 200`**. Die leere Liste ist also eine echte Aussage
(«nicht versendbar») und kein Fehler. Diese Gegenprobe ist Pflicht: Bei erschöpftem Punkte-
budget antwortet CJ ebenfalls mit leerer Liste, dann aber mit `code 16900500`. Ohne die
Unterscheidung würde das Skript bei leerem Budget den halben Katalog draften.

Geprüft wird von teuer nach günstig — dort ist der Schaden pro Fehlbestellung am grössten und
das Gewicht am ehesten kritisch.

DRY=1 meldet nur. REVIVE=1 holt zurück, was inzwischen wieder versendbar ist.
"""
import json, os, re, subprocess, time, urllib.parse

TOK = open("/tmp/cj_shop_token.txt").read().strip()
def _cj_token():
    """28.09.2026: nur /tmp/cj_token_shared.txt (schreiben die Grind-Runner) — im frischen Container bei pausiertem Grind fehlt
    sie, das Modul brach beim Import ab (auch besuchte_seiten_lieferbar.py). Reihenfolge: shared → _cjtok → cj_token.json."""
    for f in ("/tmp/cj_token_shared.txt", "/tmp/_cjtok"):
        if os.path.exists(f) and open(f).read().strip():
            return open(f).read().strip()
    try:
        return json.load(open("/tmp/cj_token.json"))["accessToken"]
    except Exception:
        return ""


CJT = _cj_token()
DRY = os.environ.get("DRY") == "1"
REVIVE = os.environ.get("REVIVE") == "1"
MINPREIS = float(os.environ.get("MINPREIS", "100"))
SENSIBEL = re.compile(r"akku|batterie|powerbank|lithium|ladeger|ladestation|ladekabel|projektor|beamer|lautsprecher|kopfh[oö]rer|"
                      r"smartwatch|kamera|drohne|parfum|[äa]therisch|\b[öo]l\b|spray|fl[üu]ssig|magnet|e-bike|scooter|heizdecke|"
                      r"heizkissen|massagege|haartrockner|f[öo]hn|rasierer|epilierer|led-", re.I)
LEDGER = "dropship/_cj_versand_ch.txt"
TAG = "cj-nicht-versendbar-ch"
USD_CHF = float(os.environ.get("USD_CHF", "0.81"))
# Anteil des Verkaufspreises, den die Fracht höchstens ausmachen darf. 50 % lässt bei der
# üblichen CJ-Marge noch Luft; darüber ist jeder Verkauf ein sicheres Minus.
FRACHT_ANTEIL = float(os.environ.get("FRACHT_ANTEIL", "0.5"))


def gql(q, v=None):
    with open("/tmp/_cv.json", "w") as f:
        f.write(json.dumps({"query": q, "variables": v or {}}))
    grund = "kein Versuch ausgefuehrt"
    drossel = 0; versuche = 0       # Drosselungen zaehlen nicht als Fehlversuch
    while versuche < 4:
        r = subprocess.run(["curl", "-s", "--max-time", "60",
                            "https://au3j0y-hq.myshopify.com/admin/api/2026-01/graphql.json",
                            "-H", "X-Shopify-Access-Token: " + TOK,
                            "-H", "Content-Type: application/json",
                            "--data-binary", "@/tmp/_cv.json"], capture_output=True, text=True)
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


import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cj_takt import takt, frei   # EIN Takt fuer alle CJ-Verbraucher (21.09.)
import cj_sku                    # 20.10.2026: EINE Quelle fuer CJ-SKU-Formen
import cj_risiko_klasse          # 06.12.2026: Reihenfolge nach Risikoklasse (Akku/Powerbank/Drohne zuerst) statt nur nach Preis; KLASSE_MAX=0|1|2 fuer einen gezielten Lauf


def cj(pfad, body=None, params=None):
    """Gibt (code, data, message) zurück. Der Code MUSS ausgewertet werden — siehe Modulkommentar.

    ⚠️ 05.10.2026 (Prüfer, Nachbesserung Lieferbarkeit): `params` werden hier URL-KODIERT angehängt. Vorher hing der
    Aufrufer den Wert roh an (`basis + pfad`) — die verkaufte Reise-Hängematte trägt die Varianten-SKU
    «CJYDQTLY00023-Green + gray» (Leerzeichen und Plus), curl bekam eine URL mit Leerzeichen und die Frage
    kam nie richtig bei CJ an → täglich «unklar», je 2 Aufrufe verbrannt, nie ein Urteil. Fertige Pfade mit
    schon kodiertem Query (cj_ersatz_suche: `quote(w)`) bleiben unverändert — nur `params` wird kodiert."""
    basis = "https://developers.cjdropshipping.com/api2.0/v1"
    if params:
        pfad += ("&" if "?" in pfad else "?") + urllib.parse.urlencode(params, quote_via=urllib.parse.quote, safe="")
    cmd = ["curl", "-s", "--max-time", "45", basis + pfad, "-H", "CJ-Access-Token: " + CJT]
    if body is not None:
        with open("/tmp/_cjb.json", "w") as f:
            f.write(json.dumps(body))
        cmd += ["-X", "POST", "-H", "Content-Type: application/json",
                "--data-binary", "@/tmp/_cjb.json"]
    # 01.09.: 3 Versuche verlieren gegen 4 Grind-Runner (geteiltes 1-req/s-Limit) zu oft
    # das Rennen — 8 Versuche wie in der Fulfill-Engine (Lehre 22.08.).
    for _ in range(8):
        takt()                                   # prozessuebergreifend 1 Anfrage/s
        r = subprocess.run(cmd, capture_output=True, text=True)
        frei()
        try:
            d = json.loads(r.stdout)
            code = int(d.get("code") or 0)
            if code == 1600200:            # QPS-Drossel — mit Takt selten
                time.sleep(1.2); continue
            return code, d.get("data"), str(d.get("message") or "")
        except Exception:
            time.sleep(3)
    return 0, None, "keine Antwort"


def versandfaehig(sku):
    """True / False / None(unklar). None heisst ausdrücklich «nicht entscheidbar» — dann wird
    NICHTS unternommen. Ein Produkt wegen eines API-Fehlers zu draften wäre schlimmer als es
    stehen zu lassen."""
    v = re.sub(r'^CJ-', '', (sku or '').strip(), flags=re.I)
    if not v:
        return None, "keine SKU"
    # ⚠️ DREI SKU-FORMEN (dieselbe Falle wie beim Bestell-Motor, 2026-08-09): rein numerische
    # pid, Varianten-SKU (CJLY…/CJYD…) und UUID-pid. Wer nur `variantSku` abfragt, bekommt für
    # zwei von drei Formen «Product not found» — und hielte das fälschlich für ein totes Produkt.
    if re.fullmatch(r'\d{10,}', v) or re.fullmatch(
            r'[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}', v, re.I):
        pid = v
    else:
        # 01.09.: «CJPB2903732» ist eine PRODUKT-SKU — als `variantSku=` gefragt antwortet
        # CJ «Product not found», und eine ECHTE Auslistung (1602002 auf `productSku=`,
        # live belegt an drei Gaming-Tastaturen) versteckte sich hinter «unklar».
        # Varianten-SKUs erkennt man am Anhang zwei Ziffern + zwei GROSSbuchstaben
        # (Lehre 22.08.); deren Produkt-SKU ist der Stamm ohne Anhang.
        # 05.10.2026 (Prüfer): VIERTE FORM «Stamm-Farbwort» — ältere CJ-Artikel tragen die Varianten-SKU
        # «CJYDQTLY00023-Green + gray» / «CJJJCFCF00364-Red» (Stamm = CJ + 2–8 Buchstaben + ≥ 5 Ziffern, dann
        # «-» und der Variantenname). Die Erkennung oben (zwei Ziffern + zwei GROSSbuchstaben am Ende) greift
        # da nicht, und der alte Rückfall fragte `productSku=<ganze SKU mit Leerzeichen>` — zwei verkaufte
        # ACTIVE-Produkte (Hängematte, Gemüseschneider) blieben so dauerhaft «unklar». Jetzt: zuerst die
        # ganze SKU als variantSku (kodiert), dann der Stamm vor dem ersten «-» als productSku.
        stamm = re.match(r'^(CJ[A-Z]{2,8}\d{5,})-.+$', v)
        if re.search(r'\d{2}[A-Z]{2}$', v):
            versuche = [("variantSku", v), ("productSku", re.sub(r'\d{2}[A-Z]{2}$', '', v))]
        elif stamm:
            versuche = [("variantSku", v), ("productSku", stamm.group(1))]
        else:
            versuche = [("productSku", v), ("variantSku", v)]
        pid = None
        for param, wert in versuche:
            code, data, msg = cj("/product/query", params={param: wert})
            if code == 1602002:
                return False, "vom Lieferanten ausgelistet"
            if code == 200 and data:
                pid = data.get("pid")
                break
            if code != 1602001:
                # Transienter Ausfall (Drossel ausgereizt, Netz): NICHT zum nächsten
                # Parameter durchfallen — dessen «not found» würde ein echtes 1602002
                # überdecken (genau so blieb die ausgelistete Alu-Tastatur «unklar»).
                # Dieser Lauf: unklar; der nächste prüft neu.
                return None, f"Produkt nicht abrufbar ({code} {msg[:40]})"
            time.sleep(1.2)
        if not pid:
            return None, f"Produkt nicht abrufbar ({code} {msg[:40]})"
    time.sleep(1.2)
    code, vs, msg = cj(f"/product/variant/query?pid={pid}")
    if code == 1602002:
        return False, "vom Lieferanten ausgelistet"
    if code != 200 or not vs:
        return None, f"Varianten nicht abrufbar ({code} {msg[:40]})"
    vid = vs[0].get("vid")
    gewicht = vs[0].get("variantWeight")
    time.sleep(1.2)
    code, opts, msg = cj("/logistic/freightCalculate",
                         {"startCountryCode": "CN", "endCountryCode": "CH",
                          "products": [{"quantity": 1, "vid": vid}]})
    if code != 200:
        return None, f"Fracht nicht berechenbar ({code} {msg[:40]})"
    if not opts:
        return False, f"KEINE Versandoption (Gewicht {gewicht} g)"
    guenstigste = min(float(o.get("logisticPrice") or 9999) for o in opts)
    return True, (f"{len(opts)} Optionen, ab USD {guenstigste:.2f}", guenstigste)


def main():
    if REVIVE:
        query = f"status:DRAFT AND tag:{TAG}"
    else:
        # ⚠️ NICHT nach `tag:cj-real` filtern. Der Tag fehlt bei einem Teil der CJ-Ware —
        # das «Ovale Pflanzgefäss» (CHF 529.90, 15 kg, nachweislich NICHT in die CH versendbar)
        # trug nur `heimwerken,neu,werkzeug` und blieb deshalb ausserhalb der Prüfung live.
        # Massgeblich ist die SKU, nicht das Etikett.
        query = "status:ACTIVE"
    cur, kandidaten, gescannt, luecken = None, [], 0, 0
    while True:
        d = gql('query($c:String,$q:String!){products(first:100,after:$c,query:$q){'
                'pageInfo{hasNextPage endCursor} nodes{id title tags '
                'priceRangeV2{minVariantPrice{amount}} variants(first:1){nodes{sku}}}}}',
                {"c": cur, "q": query})
        pg = (d.get("data") or {}).get("products")
        if not pg:
            # ⚠️ NICHT einfach abbrechen. Genau das hat die Prüfliste stillschweigend von 125 auf
            # 13 Produkte verkürzt: eine einzelne gedrosselte Seite beendete die Paginierung, und
            # der Rest des Katalogs wurde nie angesehen — ohne jede Meldung. Eine stille
            # Teilprüfung ist gefährlicher als gar keine, weil sie wie ein Ergebnis aussieht.
            luecken += 1
            if luecken > 3:
                print(f"  ⚠️ Abbruch nach {luecken} Fehlversuchen — Liste ist UNVOLLSTÄNDIG "
                      f"({gescannt} Produkte gesehen)", flush=True)
                break
            time.sleep(10)
            continue
        gescannt += len(pg["nodes"])
        luecken = 0
        for p in pg["nodes"]:
            preis = float(p["priceRangeV2"]["minVariantPrice"]["amount"])
            sku = (p["variants"]["nodes"][0]["sku"] if p["variants"]["nodes"] else "") or ""
            # 24.11.2026 (Betreiber «leute kaufen und es sollte auch haben statt immer rückerstattung»): Akku-, Flüssig- und
            # Magnetware fährt nur über Sensitive-Linien und hat am ehesten GAR KEINE Linie in die CH (#1016; Powerbank
            # 30000 mAh am 24.11. ohne Linie, VK 21.90) → unabhängig vom Preis prüfen, nicht erst ab CHF 100.
            # 06.12.2026 (Lieferanten-Plan Rang 4): Klasse 0/1 (Akku/Powerbank/Drohne, Magnet/Fluessig/Spray) unabhaengig vom Preis — 84 % der aktiven CJ-Ware hatten nie ein CH-Urteil,
            # und genau diese Klassen haben die hoechste Keine-Linie-Rate (64-79 % bei Stichproben).
            kl = cj_risiko_klasse.risikoklasse(p.get("title"), p.get("tags"))
            if (preis >= MINPREIS or SENSIBEL.search(p.get("title") or "") or kl <= 1) and ist_kandidat(sku):
                kandidaten.append((p["id"], p["title"], preis, sku, p.get("tags") or []))
        if not pg["pageInfo"]["hasNextPage"]:
            break
        cur = pg["pageInfo"]["endCursor"]
    # Reihenfolge: Risikoklasse, innerhalb der Klasse teuerste zuerst (dort ist der Schaden je Fehlbestellung am groessten). KLASSE_MAX=0|1|2 begrenzt einen gezielten Lauf.
    kmax = cj_risiko_klasse.klasse_max_aus_env()
    kandidaten = cj_risiko_klasse.sortiere(kandidaten, kmax)
    verteilung = [sum(1 for k in kandidaten if cj_risiko_klasse.risikoklasse(k[1], k[4]) == c) for c in (0, 1, 2)]
    print(f"{gescannt} aktive Produkte durchgesehen | zu prüfen (ab CHF {MINPREIS:.0f} oder Risikoklasse 0/1, "
          f"CJ-SKU): {len(kandidaten)} · Klassen 0/1/2: {verteilung[0]}/{verteilung[1]}/{verteilung[2]} · KLASSE_MAX={kmax}", flush=True)

    done = set()
    if os.path.exists(LEDGER):
        done = {l.split("\t")[0] for l in open(LEDGER)}
    f = open(LEDGER, "a")
    raus = ok = unklar = 0
    punkte_leer = 0
    for gid, titel, preis, sku, _tags in kandidaten:
        if gid in done and not REVIVE:
            continue
        zustand, warum = versandfaehig(sku)
        if zustand is True and isinstance(warum, tuple):
            text, fracht_usd = warum
            fracht_chf = fracht_usd * USD_CHF
            # Eine Versandoption zu HABEN genügt nicht. Beim «Smarten Hantel-Set» (CHF 319.90)
            # kostet der einzige Versandweg USD 373 — jeder Verkauf wäre ein Verlust von
            # Hunderten Franken. Solche Artikel sind so unverkäuflich wie gar nicht versendbare.
            if fracht_chf > preis * FRACHT_ANTEIL:
                zustand = False
                warum = (f"Fracht CHF {fracht_chf:.2f} bei Preis CHF {preis:.2f} "
                         f"= {100*fracht_chf/preis:.0f} % — unrentabel")
            else:
                warum = text
        if zustand is None:
            unklar += 1
            print(f"  ❔ unklar: {titel[:44]} — {warum}", flush=True)
            # 06.12.2026: bei leerem Tagestopf (16900500) antwortet jede weitere Frage genauso — der Lauf fragte am 06.12. 400 Produkte nacheinander ins Leere (je ~3 s,
            # alle «unklar»). Nach 6 solchen Antworten in Folge Abbruch; der Ledger kennt «unklar» nicht, der naechste Lauf macht dort weiter.
            punkte_leer = punkte_leer + 1 if "16900500" in str(warum) else 0
            if punkte_leer >= 6:
                print(f"  ⏹️ CJ-Punkte leer (16900500 sechsmal in Folge) → Abbruch; {unklar} unklar, der Rest bleibt unberührt und kommt beim nächsten Lauf dran", flush=True)
                break
            continue
        punkte_leer = 0
        if zustand:
            ok += 1
            print(f"  ✅ CHF {preis:>6.2f} {titel[:40]} — {warum}", flush=True)
            if REVIVE:      # 27.12.2026: dasselbe Tor wie in cj_versand_ch_revive.py (Klinge, Sperr-Tag, «…-nicht-live»)
                from klinge_ch_wache import klingen_tor
                gesperrt, grund = klingen_tor(titel, _tags)
                if gesperrt:
                    print(f"  ⛔ bleibt Entwurf: {titel[:44]} — {grund}", flush=True)
                    continue
            if REVIVE and not DRY:
                gql('mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}',
                    {"i": {"id": gid, "status": "ACTIVE"}})
                gql('mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t)'
                    '{userErrors{message}}}', {"id": gid, "t": [TAG]})
            elif not REVIVE and not DRY:
                # NICHT im Probelauf schreiben: sonst merkt sich der Ledger ein «ok», das nie
                # geprüft wurde, und der scharfe Lauf überspringt das Produkt stillschweigend.
                f.write(f"{gid}\tok\t{titel}\n"); f.flush()
            continue
        raus += 1
        print(f"  ⛔ CHF {preis:>6.2f} {titel[:40]} — {warum}", flush=True)
        if DRY or REVIVE:
            continue
        gql('mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}',
            {"i": {"id": gid, "status": "DRAFT"}})
        gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}',
            {"id": gid, "t": [TAG]})
        f.write(f"{gid}\tnicht-versendbar\t{titel}\n"); f.flush()
        time.sleep(0.3)
    print(f"{'(DRY) ' if DRY else ''}FERTIG: {ok} versendbar, {raus} nicht versendbar, "
          f"{unklar} unklar (unangetastet)")


def ist_kandidat(sku):
    """Gehört die Erst-SKU zu CJ und damit in diese Prüfung? 20.10.2026: bisher nur «CJ-…» — ALLE nackten CJ-SKUs (23'286 Varianten,
    «CJYD…», «CJLS…», «CJYDQXHB00011-BROWN-39») wurden nie auf Auslistung/CH-Versandlinie geprüft; ein teurer Artikel ohne Linie CN→CH
    (Klasse #1017) blieb im Verkauf. versandfaehig() kennt alle Formen längst; Slugs wie «CJ-ANTIGRAV-HUMID» lässt es als «unklar» liegen."""
    return bool(re.match(r'^CJ-', sku or '', re.I)) or cj_sku.ist_cj_form(sku)


def selbsttest():
    f = [("CJ-CJYD225829901AZ", True), ("CJYD225829901AZ", True), ("CJYDQXHB00011-BROWN-39", True), ("CJJJJTJT22925", True), ("CJ-2608071241571604000", True),
         ("cj-bag-capri", True), ("fortura-1", False), ("bb-123456", False), ("", False), (None, False), ("5599797_4012", False)]
    fehl = 0
    for sku, soll in f:
        ok = ist_kandidat(sku) is soll
        fehl += not ok
        print(("  OK   " if ok else "  FEHL ") + f"{sku!r} → {ist_kandidat(sku)}")
    return 1 if fehl else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    main()
