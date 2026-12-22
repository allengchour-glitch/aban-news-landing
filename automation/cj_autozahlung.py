#!/usr/bin/env python3
"""cj_autozahlung.py — bezahlt CJ-Auftraege aus dem CJ-Guthaben (22.12.2026, Betreiber «auto paid machen habe jetzt geld drauf +kk»).

Vorgabe ist TROCKENLAUF; nur SCHARF=1 zahlt. Doku, Grenzen, Not-Aus, Rueckweg: dropship/CJ-AUTOZAHLUNG-2212.md

ABLAUF (CJ-Doku 05. Shopping 1.3 → 1.4 → 1.5 → 2.3, gemessen an LX1069 am 22.12.2026):
  CREATED —addCart→ IN_CART —addCartConfirm→ UNPAID (shipmentsId «CJ…») —saveGenerateParentOrder→ payId «P…» —payBalanceV2→ UNSHIPPED
IDs: order/list.cjOrderId = getOrderDetail.cjOrderCode = «SD…» (Auftrag). getOrderDetail.cjOrderId = «CJ…» = Zahlungsnummer (shipmentsId), erst nach
addCartConfirm gesetzt — so wird ein halb fertiger Auftrag (UNPAID) wieder aufgenommen.

GUTHABEN: getBalance.amount OHNE Bonus (noWithdrawalAmount). LX1069 (USD 15.03) kam aus dem Bonus: billingHistory nachher 2'315.67 = amount 2'290.70 +
Bonus 24.97 — «amount» blieb darum stehen (keine Verzoegerung, keine Kreditkarte; billingHistory paymentTypeDesc «Balance»).

ZWEI RECHNER: Es zahlt NUR die Cloud-Sitzung (Umgebung CLAUDE_CODE_REMOTE=true, nicht ubuntu-4gb-*, nicht GitHub Actions/CI) und nur die auf dem Zweig
der Bestell-Automatik (ZWEIG) — eine parallele Cloud-Sitzung auf anderem Zweig meldet nur. Unbekannter Rechner = zahlt nicht. CJ_AUTOZAHLUNG=0 schaltet
einen Rechner stumm. Grund: Sperre (flock) und frisches Ledger gibt es nur je Rechner, der Server legt seit 24.10. nichts mehr an, und die Bestellungen
legt die Cloud alle 5 min selbst an. Einen Schalter, der den Server ZUSAETZLICH zahlen laesst, gibt es absichtlich nicht.

NIE DOPPELT: flock · Ledger dropship/_cj_autozahlung.tsv, «zahle» steht VOR dem Zahl-Aufruf auf der Platte (fsync) · der Zahl-Aufruf wird nie im selben
Lauf wiederholt · danach zaehlt nur der gelesene CJ-Status · bleibt er UNPAID: hoechstens EIN weiterer Versuch mit derselben payId in einem spaeteren Lauf
und nur, wenn die Buchungsliste (billingHistory) keine Abbuchung zeigt. Die Buchungsliste wird vor JEDEM Zahlen gelesen, auch ohne Ledger-Eintrag: nach
einem Container-Neustart mit altem Schnappschuss fehlt «zahle» im Ledger, und nur CJ weiss noch, dass gebucht wurde.

  python3 automation/cj_autozahlung.py               # Trockenlauf (liest CJ/Shopify, schreibt und zahlt nichts)
  SCHARF=1 python3 automation/cj_autozahlung.py      # zahlt
  python3 automation/cj_autozahlung.py --probe LX1069   # nur lesen: Shopify-, Positions-, Land- und Margenpruefung an EINEM (auch bezahlten) Auftrag
  python3 automation/cj_autozahlung.py --selbsttest  # hermetisch, Attrappen
  python3 automation/cj_autozahlung.py --mutation    # jede Schutzbedingung einzeln ausgebaut → Selbsttest muss rot werden
"""
import collections, datetime as dt, fcntl, json, os, re, socket, sys, time, urllib.request
from decimal import Decimal, InvalidOperation

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
if HIER not in sys.path:
    sys.path.insert(0, HIER)

SCHALTER = os.path.join(REPO, "dropship", "_cj_autozahlung.json")
NOT_AUS = os.path.join(REPO, "dropship", "_cj_autozahlung_aus.txt")
LEDGER = os.path.join(REPO, "dropship", "_cj_autozahlung.tsv")
STAND = "/tmp/cj_autozahlung_stand.json"          # nur dieser Rechner; bewusst nicht im Repo (aendert sich alle 5 min)
SPERRDATEI = "/tmp/cj_autozahlung.lock"
KOPF = "# CJ-Autozahlung"
ZWEIG = "claude/luxestyle-status-tztnn1"          # = repo_vorspulen.sh; neuer Sitzungszweig → hier anpassen, sonst wird nur gemeldet

# Betreiber 22.12.2026: «du kannst alles abbuchen» → keine Betragsgrenze je Auftrag mehr; es begrenzen das Guthaben und die Marge
# (nie mehr, als die Kundin bezahlt hat). 5'000 ist nur noch die Notbremse gegen kaputte Zahlen; die Schalterdatei kann sie SENKEN.
DECKEL_AUFTRAG = Decimal("5000")
DECKEL_TAG = Decimal("5000")
MIN_ALTER_MIN = 5
WARTE_ZWEITER_MIN = 4                             # Abstand zum ersten Zahlversuch
PAYID_GILT_H = 23                                 # CJ: 24 h
LAUF_MAX_S = 200                                  # danach beginnt kein neuer Auftrag mehr (der Aufrufer setzt ein Zeitlimit)
AUTO_GEDULD_MIN = 60                              # so lange heisst es «wird automatisch bezahlt», danach wieder Zahl-Erinnerung

ZAHLBAR = ("CREATED", "IN_CART", "UNPAID")
BEZAHLT = ("UNSHIPPED", "PENDING", "PROCESSING", "SHIPPED", "DELIVERED", "CLOSED")
SPAETER = {"1006", "500", "-98", "601", "1600000", "1600200", "1600201", "16900500", "unklar"}   # CJ beschaeftigt/Antwort weg → naechster Lauf
PERSON_TAG = "personalisierung-ohne-upload-0312"


class Stopp(Exception):
    """Auftrag wird jetzt nicht bezahlt. art: 'gesperrt' (Betreiber muss schauen) | 'wartet' (naechster Lauf) | 'unklar' (Zahlung nicht bestaetigt)."""
    def __init__(self, art, grund):
        super().__init__(grund)
        self.art, self.grund = art, grund


def geld(x):
    try:
        d = Decimal(str(x))
    except (InvalidOperation, ValueError):
        return None
    return d.quantize(Decimal("0.01")) if d.is_finite() else None


# ───────────── Schalter, Rechner, Ledger ─────────────
def schalter():
    """→ (cfg, '') oder (None, Grund). Fehlt/unlesbar/nicht aktiv/Not-Aus → None (fail-closed)."""
    if os.path.lexists(NOT_AUS):
        return None, "Not-Aus-Datei _cj_autozahlung_aus.txt liegt da"
    try:
        c = json.load(open(SCHALTER, encoding="utf-8"))
        a, t = geld(c["max_auftrag_usd"]), geld(c["max_tag_usd"])
        aktiv = c["aktiv"]
    except Exception as e:  # noqa: BLE001
        return None, f"Schalterdatei fehlt oder unlesbar ({type(e).__name__})"
    if aktiv is not True:
        return None, "Schalter aktiv ist nicht true"
    if not a or not t or a <= 0 or t <= 0:
        return None, "Grenzen in der Schalterdatei unbrauchbar"
    return {"auftrag": min(a, DECKEL_AUFTRAG), "tag": min(t, DECKEL_TAG)}, ""


def git_zweig():
    try:
        return open(os.path.join(REPO, ".git", "HEAD"), encoding="utf-8").read().strip().removeprefix("ref: refs/heads/")
    except OSError:                               # Worktree (.git ist eine Datei) oder kein Repo → nie zahlen
        return ""


def rechner_zahlt(host=None, umgebung=None, zweig=None):
    u = os.environ if umgebung is None else umgebung
    if u.get("CJ_AUTOZAHLUNG") == "0" or u.get("GITHUB_ACTIONS") or u.get("CI"):
        return False
    if u.get("CLAUDE_CODE_REMOTE") != "true":     # Positivliste: umbenannter Server, PC oder fremder Klon zahlt nicht
        return False
    if (git_zweig() if zweig is None else zweig) != ZWEIG:
        return False
    return not (host if host is not None else socket.gethostname()).startswith("ubuntu-4gb-")   # = cj_order_engine.ist_server


def ledger_lesen(pfad=None):
    """→ Liste {zeit,lx,sd,ship,pay,betrag,schritt,notiz}, nach Zeit sortiert (merge=union haelt keine Reihenfolge). Wirft bei jedem Zweifel."""
    zeilen = open(pfad or LEDGER, encoding="utf-8").read().splitlines()
    if not any(z.startswith(KOPF) for z in zeilen):
        raise ValueError("Ledger ohne Kopfzeile")
    out = []
    for z in zeilen:
        if not z.strip() or z.startswith("#"):
            continue
        f = z.split("\t")
        if not 7 <= len(f) <= 8 or geld(f[5]) is None or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", f[0]) \
                or f[6] not in ("zahle", "bezahlt", "unklar"):
            raise ValueError("Ledger-Zeile unlesbar")
        out.append(dict(zip(("zeit", "lx", "sd", "ship", "pay"), f[:5]), betrag=geld(f[5]), schritt=f[6], notiz=f[7] if len(f) > 7 else ""))
    return sorted(out, key=lambda e: (e["zeit"], {"zahle": 0, "unklar": 1, "bezahlt": 2}[e["schritt"]]))


def ledger_schreiben(zeit, lx, sd, ship, pay, betrag, schritt, notiz=""):
    roh = open(LEDGER, encoding="utf-8").read()
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(("" if roh.endswith("\n") else "\n") + "\t".join([zeit.strftime("%Y-%m-%dT%H:%M:%SZ"), lx, sd, ship or "-", pay or "-", str(betrag), schritt,
                           re.sub(r"\s+", " ", notiz)[:120]]) + "\n")
        f.flush()
        os.fsync(f.fileno())


# ───────────── Auskunft fuer cj_zahlung_offen.py und cj_order_engine.py (nur lokale Dateien) ─────────────
def automatik_fuer(betrag):
    """True, wenn die Automatik an ist und der Betrag innerhalb der Auftragsgrenze liegt."""
    c, _ = schalter()
    b = geld(betrag)
    return bool(c and b and 0 < b <= c["auftrag"])


def offener_versuch(lx):
    """Grund, warum dieser bei CJ noch unbezahlte Auftrag NICHT von Hand bezahlt werden darf (es gab schon einen Zahlversuch), sonst ''."""
    try:
        if any(e["lx"] == lx for e in ledger_lesen()):
            return "Zahlversuch laut Ledger, CJ zeigt unbezahlt — zuerst die CJ-Buchungsliste ansehen"
    except Exception:  # noqa: BLE001
        return "Zahl-Ledger unlesbar — zuerst die CJ-Buchungsliste ansehen"
    return ""


# Gruende, bei denen auch der Betreiber nicht einfach zahlen soll (erstattet, storniert, evtl. schon gebucht) → Meldung ohne Zahllink
NICHT_ZAHLEN = re.compile(r"erstattet|storniert|Zahlstatus|Testbestellung|Zahlversuch|nicht bestätigt|schon bezahlt|meldete Erfolg|Buchungsliste|Zahlungsnummer abgelaufen|zweiter bepreister")


def auskunft(order_id, betrag, alter_min, jetzt=None, lx=""):
    """→ (True, '') «wird automatisch bezahlt» oder (False, Grund) «Betreiber». Im Zweifel False: lieber eine Erinnerung zu viel."""
    if lx and offener_versuch(lx):
        return False, offener_versuch(lx)
    c, grund = schalter()
    if not c:
        return False, "Automatik aus: " + grund
    if not automatik_fuer(betrag):
        return False, f"Betrag über USD {c['auftrag']:.0f} je Auftrag"
    e = None
    try:
        s = json.load(open(STAND, encoding="utf-8"))
        if 0 <= (jetzt or time.time()) - s["zeit"] <= 45 * 60:
            e = s["auftraege"].get(str(order_id))
    except Exception:  # noqa: BLE001
        pass
    if e and e["art"] in ("gesperrt", "unklar"):
        return False, e["grund"]
    if alter_min is None or alter_min > AUTO_GEDULD_MIN:
        return False, (e or {}).get("grund") or f"Automatik hat seit {AUTO_GEDULD_MIN} min nicht bezahlt"
    return True, ""


# ───────────── Aussenwelt (im Test durch Attrappe ersetzt) ─────────────
class Echt:
    def __init__(self):
        if TEST:
            raise RuntimeError("Echt() im Test gesperrt")
        self._eng = None
        self._tok = None

    def jetzt(self):
        return dt.datetime.now(dt.timezone.utc)

    def schlafen(self, s):
        time.sleep(s)

    def tok(self):
        if not self._tok:
            try:
                self._tok = open("/tmp/_cjtok").read().strip()        # der Bestell-Runner frischt ihn alle 5 min auf
            except OSError:
                pass
            if not self._tok:
                import cj_zahlung_offen as cz
                self._tok = cz.token()
        return self._tok

    def lesen(self, pfad):
        import cj_zahlung_offen as cz
        d = cz.cj("shopping/" + pfad, self.tok())
        if str(d.get("code")) != "200":
            raise RuntimeError(f"CJ-Code {d.get('code')} bei {pfad.split('?')[0]}")
        return d.get("data") or {}

    def liste(self):
        """Alle CJ-Auftraege — unvollstaendig = Fehler, denn dann bliebe ein Doppel unsichtbar."""
        alle, total = {}, None
        for seite in range(1, 31):
            d = self.lesen(f"order/list?pageNum={seite}&pageSize=100")
            total = int(d["total"])
            l = d.get("list") or []
            for o in l:
                alle[str(o["orderId"])] = o
            if len(l) < 100:
                break
        if not alle or len(alle) < total:
            raise RuntimeError(f"CJ-Liste unvollständig ({len(alle)} von {total})")
        return list(alle.values())

    def detail(self, order_id):
        return self.lesen(f"order/getOrderDetail?orderId={order_id}")

    def guthaben(self):
        return geld(self.lesen("pay/getBalance").get("amount"))

    def post(self, pfad, body):
        """GENAU EIN Aufruf. Keine lesbare Antwort → {'code': 'unklar'} (die Aktion kann bei CJ angekommen sein)."""
        from cj_takt import takt
        takt()
        req = urllib.request.Request("https://developers.cjdropshipping.com/api2.0/v1/shopping/" + pfad, data=json.dumps(body).encode(),
                                     headers={"CJ-Access-Token": self.tok(), "Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                d = json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            try:
                d = json.loads(e.read().decode())
            except Exception:  # noqa: BLE001
                d = None
        except Exception:  # noqa: BLE001
            d = None
        return d if isinstance(d, dict) and "code" in d else {"code": "unklar"}

    def abgebucht(self, ship, seit):
        """True, wenn die Buchungsliste eine nicht gescheiterte Zahlung fuer diese Zahlungsnummer zeigt. Unlesbar → wirft."""
        d = self.post("wallet/billingHistory", {"pageNum": 1, "pageSize": 100, "startDay": seit[:10], "endDay": self.jetzt().strftime("%Y-%m-%d")})
        if str(d.get("code")) != "200":
            raise RuntimeError("Buchungsliste nicht lesbar")
        l = d["data"]["list"]
        if len(l) < int(d["data"]["total"]):
            raise RuntimeError("Buchungsliste unvollständig")
        return any(str(b.get("cjOrderId")) == ship and str(b.get("status")) not in ("2", "4") for b in l)

    def eng(self):
        if not self._eng:
            try:
                import cj_order_engine as e          # holt beim Import den Tageskurs USD→CHF (SystemExit, wenn keiner da ist)
            except SystemExit as ex:
                raise RuntimeError(str(ex))
            self._eng = e
        return self._eng

    def shopify(self, nr):
        q = '''query($q:String!){orders(first:5, query:$q){nodes{ name createdAt cancelledAt test displayFinancialStatus displayFulfillmentStatus
          totalPriceSet{shopMoney{amount currencyCode}} totalRefundedSet{shopMoney{amount}}
          risk{recommendation assessments{riskLevel}} shippingAddress{countryCodeV2}
          lineItems(first:50){pageInfo{hasNextPage} nodes{ title sku variantTitle currentQuantity customAttributes{key}
            product{handle tags options{values}} }} }}}'''
        r = self.eng().gql(q, {"q": f"name:{nr}"})
        if r.get("errors") or not (r.get("data") or {}).get("orders"):       # z. B. fehlendes Leserecht: nicht als «keine Bestellung» melden
            raise RuntimeError("Shopify-Abfrage abgewiesen")
        n = r["data"]["orders"]["nodes"]
        n = [o for o in n if o["name"] == f"#{nr}"]
        return n[0] if len(n) == 1 else None

    def push(self, schluessel, titel, text, **kw):
        from betreiber_push import senden
        try:
            senden(schluessel, titel, text, **kw)
        except Exception as e:  # noqa: BLE001
            print(f"   (Push gescheitert: {type(e).__name__})")


TEST = False


# ───────────── Pruefungen ─────────────
def zeit(s):
    try:
        return dt.datetime.strptime(str(s)[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return None


def tagessumme(alle, ledger, heute, ohne_sd):
    """USD, die heute (UTC) schon bezahlt sind oder sein koennten: CJ-Liste (paymentDate, auch Handzahlungen) ∪ Ledger, je Auftrag einmal."""
    s = {}
    for o in alle:
        if str(o.get("paymentDate") or "")[:10] == heute:
            b = geld(o.get("orderAmount"))
            if b is None:
                raise Stopp("gesperrt", "heute bezahlter CJ-Auftrag ohne Betrag — Tagessumme unklar")
            s[o.get("cjOrderId") or o.get("orderId")] = b
    for e in ledger:
        if e["zeit"][:10] == heute:
            s[e["sd"]] = max(s.get(e["sd"], Decimal(0)), e["betrag"])
    s.pop(ohne_sd, None)
    return sum(s.values(), Decimal(0))


def pruefe_cj(o, alle, sperre, jetzt):
    """Bedingungen aus der CJ-Liste allein. → (nr, sd)"""
    import cj_zahlung_offen as cz
    num, sd = str(o.get("orderNum") or "").strip().upper(), str(o.get("cjOrderId") or "")
    m = re.fullmatch(r"LX(\d{4,})", num)
    if not m:
        raise Stopp("gesperrt", "Auftragsnummer ist nicht LX<Nummer>")
    if o.get("orderStatus") not in ZAHLBAR:
        raise Stopp("gesperrt", f"CJ-Status {o.get('orderStatus')}")
    if str(o.get("orderId")) in sperre or sd in sperre:
        raise Stopp("gesperrt", "steht in _cj_nicht_bezahlen.txt")
    if not re.fullmatch(r"SD\d+", sd):
        raise Stopp("gesperrt", "keine ganze SD-Nummer (geteilter oder fremder Auftrag)")
    leb = [x for x in alle if x.get("orderStatus") not in cz.TOT]
    if len({cz.stamm(x) for x in leb if cz.lx_nr(x) == num}) != 1:
        raise Stopp("gesperrt", "mehrere Aufträge für diese LX-Nummer (Doppel)")
    if sum(cz.lx_nr(x) == num for x in leb) != 1:
        raise Stopp("gesperrt", "CJ hat den Auftrag geteilt — von Hand bezahlen")
    # Zwilling unter anderer Schreibweise: bepreister Connector-Auftrag «#1070» oder Ersatz «LX1070E»
    if any(re.search(rf"(?<!\d){m.group(1)}(?!\d)", str(x.get("orderNum") or "")) and x is not o
           and ((geld(x.get("orderAmount")) or 0) > 0 or x.get("paymentDate")) for x in leb):
        raise Stopp("gesperrt", "zweiter bepreister CJ-Auftrag für dieselbe Bestellung")
    t = zeit(o.get("createDate"))
    if t is None:
        raise Stopp("gesperrt", "Anlagezeit unlesbar")
    if (jetzt - t).total_seconds() < MIN_ALTER_MIN * 60:
        raise Stopp("wartet", f"jünger als {MIN_ALTER_MIN} min")
    return m.group(1), sd


def pruefe_detail(d, num, sd):
    if str(d.get("orderNum") or "").upper() != num or d.get("cjOrderCode") != sd:
        raise Stopp("gesperrt", "Detail gehört nicht zum Listeneintrag")
    if d.get("isSandbox") not in (0, "0", False):
        raise Stopp("gesperrt", "Sandbox-Auftrag oder Sandbox-Feld fehlt")
    if d.get("orderStatus") not in ZAHLBAR:
        raise Stopp("wartet", f"Status inzwischen {d.get('orderStatus')}")
    b = geld(d.get("orderAmount"))
    if not b or b <= 0:
        raise Stopp("gesperrt", "kein Betrag im CJ-Auftrag")
    return b


def pruefe_grenzen(b, cfg, alle, ledger, sd, heute, guthaben):
    if b > cfg["auftrag"]:
        raise Stopp("gesperrt", f"über der Grenze von USD {cfg['auftrag']:.0f} je Auftrag")
    if tagessumme(alle, ledger, heute, sd) + b > cfg["tag"]:
        raise Stopp("gesperrt", f"Tagesgrenze USD {cfg['tag']:.0f} erreicht")
    if guthaben is None or guthaben < b:
        raise Stopp("gesperrt", "CJ-Guthaben reicht nicht")


def pruefe_bestellstand(s):
    """Bezahlt, nichts erstattet, nicht storniert, unerfuellt — wird unmittelbar vor dem Zahlen noch einmal gelesen."""
    if not s:
        raise Stopp("gesperrt", "keine passende Shopify-Bestellung (handangelegt?)")
    if s.get("displayFinancialStatus") != "PAID":
        raise Stopp("gesperrt", f"Shopify-Zahlstatus {s.get('displayFinancialStatus')}")
    if geld(s["totalRefundedSet"]["shopMoney"]["amount"]) != 0:
        raise Stopp("gesperrt", "Shopify-Bestellung (teil-)erstattet")
    if s.get("cancelledAt"):
        raise Stopp("gesperrt", "Shopify-Bestellung storniert")
    if s.get("test") is not False:
        raise Stopp("gesperrt", "Shopify-Testbestellung")
    if s.get("displayFulfillmentStatus") != "UNFULFILLED":
        raise Stopp("gesperrt", f"Shopify-Versandstatus {s.get('displayFulfillmentStatus')}")


def pruefe_shopify(s, d, b, eng):
    pruefe_bestellstand(s)
    risk = s.get("risk")
    if not risk or risk.get("recommendation") is None:
        raise Stopp("gesperrt", "Shopify-Risiko nicht lesbar")
    stufen = [a.get("riskLevel") for a in risk.get("assessments") or []]
    if "HIGH" in stufen or risk["recommendation"] == "CANCEL":
        raise Stopp("gesperrt", "Shopify-Risiko HOCH")
    if "PENDING" in stufen:
        raise Stopp("wartet", "Shopify prüft das Risiko noch")
    land = str((s.get("shippingAddress") or {}).get("countryCodeV2") or "").upper()
    if not land or land != str(d.get("shippingCountryCode") or "").upper():
        raise Stopp("gesperrt", "Lieferland bei CJ und Shopify verschieden")
    teiler = Decimal(1)
    if land in eng.EU_MAERKTE:
        frei, grund = eng.eu_freigabe(land)
        if frei is None:
            raise Stopp("gesperrt", f"Lieferland {land}: {grund}")
        teiler += Decimal(str(eng.EU_MAERKTE[land][2]))
    elif land not in eng.LAENDER:
        raise Stopp("gesperrt", f"Lieferland {land} nicht freigegeben")
    # Positionen
    if s["lineItems"]["pageInfo"]["hasNextPage"]:
        raise Stopp("gesperrt", "mehr als 50 Positionen")
    pos = [li for li in s["lineItems"]["nodes"] if li["currentQuantity"] > 0]
    if any(not eng.ist_cj_sku(li.get("sku")) for li in pos):
        raise Stopp("gesperrt", "gemischte Bestellung (auch Nicht-CJ-Ware)")
    personalisierung(pos)
    pos, _ = eng.ersatz_anwenden(s["name"], pos)
    soll = collections.Counter()
    for li in pos:
        v, err = eng.vid_fuer(li["sku"], li.get("variantTitle"))
        if err:
            raise Stopp("wartet" if eng.PUNKTE_KNAPP in err else "gesperrt", "Zuordnung: " + str(err)[:90])
        soll[str(v["vid"]).upper()] += li["currentQuantity"]
    ist = collections.Counter()
    for p in d.get("productList") or []:
        ist[str(p.get("vid") or "").upper()] += int(p.get("quantity") or 0)
    if not soll or soll != ist:
        raise Stopp("gesperrt", "CJ-Artikel oder Mengen passen nicht zur Shopify-Bestellung")
    # Marge
    vk = s["totalPriceSet"]["shopMoney"]
    if vk.get("currencyCode") != "CHF":
        raise Stopp("gesperrt", "Bestellung nicht in CHF")
    if b * Decimal(str(eng.USD_CHF)) > geld(vk["amount"]) / teiler:
        raise Stopp("gesperrt", "Einkauf teurer als der Verkaufspreis (Marge negativ)")


def personalisierung(pos):
    """Kundenwunsch (Name/Foto/Gravur) geht mit dem Auftrag nicht zu CJ — die Engine hat dafuer keine eigene Sperre, darum hier (gleiche Regel wie
    personalisierung_alle_0712.urteil + Sperr-Tag): so ein Auftrag wird nie ungesehen bezahlt."""
    import personalisierung_alle_0712 as pa
    for li in pos:
        if any(not str(a.get("key") or "").startswith("_") for a in li.get("customAttributes") or []):
            raise Stopp("gesperrt", "Kundin hat einen Wunsch eingegeben (Personalisierung)")
        p = li.get("product") or {}
        tags = set(p.get("tags") or [])
        if PERSON_TAG in tags:
            raise Stopp("gesperrt", "Personalisierungsware ohne Eingabefeld (Sperr-Tag)")
        v = pa.urteil({"title": li.get("title"), "handle": p.get("handle"), "tags": tags | {"cj-real"}, "status": "ACTIVE", "options": p.get("options")})[0]
        if v in ("draft", "ergaenzung"):
            raise Stopp("gesperrt", "Artikel verspricht Personalisierung")


# ───────────── Zahlen ─────────────
def nur_wenn_an():
    _, grund = schalter()
    if grund:
        raise Stopp("wartet", "während des Laufs abgeschaltet: " + grund)


def antwort(r, schritt):
    """data einer erfolgreichen Antwort; abgefangene Auftraege werden NIE akzeptiert oder umgangen."""
    code = str(r.get("code"))
    if code != "200":
        raise Stopp("wartet" if code in SPAETER else "gesperrt", f"{schritt}: CJ-Code {code}")
    d = r.get("data")
    if not isinstance(d, dict):
        raise Stopp("wartet", f"{schritt}: Antwort ohne Daten")
    if d.get("interceptOrders") or d.get("unMatchOrderCodes") or d.get("unMatchProductCodes"):
        gr = [f"{g.get('interceptReasonCode')} {str(g.get('simpleTip') or '')[:50]}" for x in d.get("interceptOrders") or [] for g in x.get("interceptReason") or []]
        raise Stopp("gesperrt", f"{schritt}: von CJ abgefangen ({'; '.join(gr[:2]) or 'ohne Grund'})")
    return d


def zahlung_erzeugen(w, o, d, sd, b):
    """CREATED/IN_CART/UNPAID → (shipmentsId, payId). Bucht noch nichts ab."""
    st, ship = d["orderStatus"], None
    if st == "CREATED":
        nur_wenn_an()
        a = antwort(w.post("order/addCart", {"cjOrderIdList": [sd]}), "addCart")
        if sd not in (a.get("addSuccessOrders") or []):
            raise Stopp("wartet", "addCart: Auftrag nicht im Warenkorb bestätigt")
        st = "IN_CART"
    if st == "IN_CART":
        nur_wenn_an()
        a = antwort(w.post("order/addCartConfirm", {"cjOrderIdList": [sd]}), "addCartConfirm")
        if a.get("result") == 3:
            raise Stopp("wartet", "addCartConfirm: schon bestätigt, nächster Lauf liest nach")
        if a.get("result") != 0:
            raise Stopp("gesperrt", f"addCartConfirm: result {a.get('result')}")
        ship = str(a.get("shipmentsId") or "")
    else:
        ship = str(d.get("cjOrderId") or "")          # UNPAID: Zahlungsnummer steht im Detail
    if not re.fullmatch(r"CJ\d+", ship):
        raise Stopp("gesperrt", "keine CJ-Zahlungsnummer")
    for v in range(3):
        nur_wenn_an()
        a = antwort(w.post("order/saveGenerateParentOrder", {"shipmentOrderId": ship}), "Zahlung erzeugen")
        if a.get("result") in (5, 9) and v < 2:       # CJ rechnet neu: laut Doku unveraendert wiederholen
            w.schlafen(3)
            continue
        break
    if a.get("result") != 0 or not a.get("payId"):
        raise Stopp("gesperrt", f"Zahlung erzeugen: result {a.get('result')}")
    if any(str(x) not in (sd, str(o["orderId"])) for x in a.get("successOrders") or []):
        raise Stopp("gesperrt", "Zahlung enthält noch andere Aufträge")
    if geld(a.get("orderMoney")) != b:
        raise Stopp("gesperrt", f"CJ verlangt USD {geld(a.get('orderMoney'))} statt USD {b}")
    return ship, str(a["payId"])


def zahlen(w, o, num, sd, ship, pay, b, versuch):
    """Letzter Blick, Ledger «zahle», GENAU EIN payBalanceV2, Status lesen."""
    if w.abgebucht(ship, str(o["createDate"])):   # schuetzt auch ohne Ledger-Eintrag (Neustart mit altem Schnappschuss, zweiter Rechner)
        raise Stopp("gesperrt", "Abbuchung schon in der CJ-Buchungsliste")
    pruefe_bestellstand(w.shopify(num[2:]))
    d = w.detail(o["orderId"])
    if d.get("orderStatus") != "UNPAID" or d.get("cjOrderCode") != sd or d.get("cjOrderId") != ship or geld(d.get("orderAmount")) != b:
        raise Stopp("wartet", "Auftrag hat sich vor dem Zahlen geändert")
    nur_wenn_an()
    ledger_schreiben(w.jetzt(), num, sd, ship, pay, b, "zahle", f"Versuch {versuch}")
    code = str(w.post("pay/payBalanceV2", {"shipmentOrderId": ship, "payId": pay}).get("code"))
    st = "?"
    for _ in range(3):
        w.schlafen(4)
        try:
            st = str(w.detail(o["orderId"]).get("orderStatus"))
        except Exception:  # noqa: BLE001
            st = "nicht lesbar"
        if st in BEZAHLT:
            ledger_schreiben(w.jetzt(), num, sd, ship, pay, b, "bezahlt", st)
            return
    ledger_schreiben(w.jetzt(), num, sd, ship, pay, b, "unklar", f"code={code} status={st}")
    raise Stopp("unklar", f"Zahlung nicht bestätigt (Code {code}, Status {st})")


def bearbeiten(w, o, alle, ledger, cfg, sperre, scharf, guthaben):
    """Zahlt einen Auftrag oder wirft Stopp. → Betrag"""
    num = str(o.get("orderNum") or "").strip().upper()
    nr, sd = pruefe_cj(o, alle, sperre, w.jetzt())
    mein = [e for e in ledger if e["sd"] == sd or e["lx"] == num]
    zahle = [e for e in mein if e["schritt"] == "zahle"]
    if any(e["schritt"] == "bezahlt" for e in mein):
        raise Stopp("gesperrt", "laut Ledger schon bezahlt, CJ zeigt unbezahlt")
    if len(zahle) >= 2:
        raise Stopp("gesperrt", "zwei Zahlversuche ohne Bestätigung")
    d = w.detail(o["orderId"])
    b = pruefe_detail(d, num, sd)
    pruefe_grenzen(b, cfg, alle, ledger, sd, w.jetzt().strftime("%Y-%m-%d"), guthaben)
    pruefe_shopify(w.shopify(nr), d, b, w.eng())
    if not zahle:
        if not scharf:
            return b
        ship, pay = zahlung_erzeugen(w, o, d, sd, b)
        zahlen(w, o, num, sd, ship, pay, b, 1)
        return b
    # zweiter und letzter Versuch, dieselbe payId
    e = zahle[0]
    alter = (w.jetzt() - zeit(e["zeit"])).total_seconds()
    if alter < WARTE_ZWEITER_MIN * 60:
        raise Stopp("wartet", "erster Zahlversuch gerade erst")
    if any("code=200" in x["notiz"] for x in mein):
        raise Stopp("gesperrt", "CJ meldete Erfolg, zeigt aber unbezahlt")
    if alter > PAYID_GILT_H * 3600:
        raise Stopp("gesperrt", "Zahlungsnummer abgelaufen")
    if d["orderStatus"] != "UNPAID" or d.get("cjOrderId") != e["ship"] or b != e["betrag"]:
        raise Stopp("gesperrt", "Auftrag passt nicht mehr zum ersten Zahlversuch")
    if scharf:
        zahlen(w, o, num, sd, e["ship"], e["pay"], b, 2)
    return b


def meldung_bezahlt(w, num, sd, b):
    w.push(f"{num}-autobezahlt-{sd}", f"✅ {num} automatisch bezahlt · ${b}", "CJ-Auftrag aus dem Guthaben bezahlt. Nichts zu tun.",
           prio="default", tags="white_check_mark")


def nachlesen(w, alle, ledger):
    """Lauf nach «zahle» gestorben oder Antwort verloren, CJ zeigt inzwischen «bezahlt» → Ledger abschliessen. → [LX]"""
    fertig = {e["sd"] for e in ledger if e["schritt"] == "bezahlt"}
    status = {o.get("cjOrderId"): o.get("orderStatus") for o in alle}
    out = []
    for e in [e for e in ledger if e["schritt"] == "zahle"]:
        if e["sd"] in fertig or status.get(e["sd"]) not in BEZAHLT:
            continue
        ledger_schreiben(w.jetzt(), e["lx"], e["sd"], e["ship"], e["pay"], e["betrag"], "bezahlt", "nachgelesen " + status[e["sd"]])
        meldung_bezahlt(w, e["lx"], e["sd"], e["betrag"])
        fertig.add(e["sd"])
        out.append(e["lx"])
    return out


def lauf(w, scharf, zahlrechner=True):
    """→ Ausgabezeile"""
    P = "CJ-AUTOZAHLUNG: "
    cfg, grund = schalter()
    if not cfg:
        return f"{P}aus ({grund}) — bezahlt wird nichts"
    scharf = scharf and zahlrechner
    import cj_zahlung_offen as cz
    if not os.path.exists(cz.SPERRE):
        return f"{P}aus (Sperrliste _cj_nicht_bezahlen.txt fehlt) — bezahlt wird nichts"
    start = w.jetzt()
    ledger = ledger_lesen()
    alle = w.liste()
    bezahlt = nachlesen(w, alle, ledger) if scharf else []
    kand = [o for o in alle if o.get("orderStatus") in ZAHLBAR and str(o.get("orderNum") or "").strip().upper().startswith("LX")]
    sperre, stand, guthaben = cz.sperrliste(), {}, w.guthaben() if kand else None
    for o in sorted(kand, key=lambda x: str(x.get("createDate"))):
        num = str(o.get("orderNum")).strip().upper()
        try:
            if (w.jetzt() - start).total_seconds() > LAUF_MAX_S:
                raise Stopp("wartet", "Laufzeit erreicht")
            b = bearbeiten(w, o, alle, ledger_lesen(), cfg, sperre, scharf, guthaben)
            guthaben -= b
            stand[str(o["orderId"])] = {"lx": num, "art": "bezahlt" if scharf else "wartet", "grund": f"${b}"}
            if scharf:
                bezahlt.append(f"{num} ${b}")
                meldung_bezahlt(w, num, o["cjOrderId"], b)
        except Stopp as s:
            stand[str(o["orderId"])] = {"lx": num, "art": s.art, "grund": s.grund}
            if s.art == "unklar":
                w.push(f"{num}-auto-unklar-{o.get('cjOrderId')}", f"⚠️ {num}: Zahlung unklar — nicht selbst bezahlen",
                       f"{s.grund}. Der Automat liest nach und versucht es höchstens noch einmal.", prio="high", tags="warning")
        except Exception as ex:  # noqa: BLE001 — Lesefehler: nie zahlen, naechster Lauf
            stand[str(o["orderId"])] = {"lx": num, "art": "wartet", "grund": f"nicht prüfbar ({type(ex).__name__}: {str(ex)[:70]})"}
    if scharf:
        stand_schreiben(w.jetzt().timestamp(), stand)
    teile = [f"✅ bezahlt: {', '.join(bezahlt)}"] if bezahlt else []
    for art, wort in (("wartet", "wartet" if scharf else "würde bezahlen/wartet"), ("gesperrt", "⚠️ nicht automatisch"), ("unklar", "⚠️ unklar")):
        teile += [f"{wort}: {e['lx']} ({e['grund']})" for e in stand.values() if e["art"] == art]
    modus = "" if scharf else (" [Trockenlauf]" if zahlrechner else " [dieser Rechner meldet nur]")
    return P + (" · ".join(teile) or "nichts offen") + modus


def stand_schreiben(t, stand):
    with open(STAND + ".neu", "w", encoding="utf-8") as f:
        json.dump({"zeit": t, "auftraege": stand}, f, ensure_ascii=False)
    os.replace(STAND + ".neu", STAND)


def probe(num):
    """Lesende Echtprobe ohne Kundendaten; zahlt und schreibt nichts."""
    os.chdir(REPO)
    w = Echt()
    o = [x for x in w.liste() if x.get("orderNum") == num]
    d = w.detail(o[0]["orderId"]) if len(o) == 1 else None
    if not d:
        print(f"PROBE {num}: {len(o)} CJ-Aufträge")
        return 1
    try:
        pruefe_shopify(w.shopify(num[2:]), d, geld(d["orderAmount"]), w.eng())
        print(f"PROBE {num}: Shopify, Land, Positionen, Personalisierung und Marge stimmen (CJ {d['orderStatus']})")
        return 0
    except Stopp as s:
        print(f"PROBE {num}: {s.art} — {s.grund}")
        return 1


def main():
    os.chdir(REPO)                                # die Engine liest ihre Dateien relativ zum Repo
    with open(SPERRDATEI, "a") as sp:
        try:
            fcntl.flock(sp, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            print("CJ-AUTOZAHLUNG: läuft gerade in einem anderen Prozess")
            return 0
        try:
            print(lauf(Echt(), os.environ.get("SCHARF") == "1", rechner_zahlt()))
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"CJ-AUTOZAHLUNG: unklar ({type(e).__name__}: {str(e)[:100]}) — Zahlstand: dropship/_cj_autozahlung.tsv, nächster Lauf liest nach")
            return 1


if __name__ == "__main__":
    if "--selbsttest" in sys.argv or "--mutation" in sys.argv:
        import cj_autozahlung_test as t
        sys.exit(t.mutation() if "--mutation" in sys.argv else t.selbsttest())
    if "--probe" in sys.argv:
        sys.exit(probe(sys.argv[sys.argv.index("--probe") + 1].upper()))
    sys.exit(main())
