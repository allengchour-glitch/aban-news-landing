"""CJ-Bestell-Automatik — ersetzt die kaputte CJ-Shopify-Produktverbindung.

HINTERGRUND (2026-08-09): CJs Connector kann Bestellungen nur bepreisen, wenn jedes Shopify-
Produkt in der CJ-Weboberflaeche manuell mit dem CJ-Produkt "verbunden" wurde. Unsere ~23'000
Produkte wurden per Shopify-API angelegt, sind also unverbunden -> CJ legt fuer jede Bestellung
nur eine leere Huelle an (vid: null, productAmount: 0.0), die nie bezahlbar ist. Eine API zum
Verbinden existiert nicht (alle Endpunkte: "Interface not found").

Dieser Engine geht den anderen Weg: Die CJ-pid steckt bereits in unserer SKU (CJ-<pid>), also
kann die Bestellung direkt per createOrderV2 angelegt werden — ganz ohne Verbindung.

Ablauf je bezahlter, unfulfillter Shopify-Bestellung:
  1. SKU -> CJ-pid -> vid (product/variant/query)
  2. Fracht rechnen (logistic/freightCalculate), guenstigste Option waehlen, die das
     Lieferversprechen haelt; Vollkosten gegen den Verkaufspreis pruefen
  3. createOrderV2 mit orderNumber LX<Nr>  -> Bestellung liegt bezahlbereit im CJ-Warenkorb
  4. Betrag + CJ-ID melden. Bezahlt wird seit 22.12.2026 von automation/cj_autozahlung.py aus dem CJ-Guthaben (Grenzen dort);
     nur was darueber liegt oder gesperrt ist, bezahlt der Betreiber von Hand.

Idempotent ueber dropship/_cj_orders_done.txt (Shopify-Bestellnummer -> CJ-Order-ID).
DRY=1 rechnet nur durch, ohne bei CJ anzulegen.

13.10.2026 (Hetzner-Plan Schritt 3, Doppelbestellung): Der Automat laeuft auf ZWEI Rechnern (Server ubuntu-4gb-*
und Cloud-Container), die flock-Sperre gilt nur je Rechner. Deshalb: der Server legt sofort an, die Cloud erst,
wenn die Shopify-Bestellung aelter als CLOUD_WARTE_MIN (45) Minuten ist; und JEDER Rechner liest die CJ-Liste
direkt vor createOrderV2 noch einmal. Von Hand sofort anlegen in der Cloud: CLOUD_WARTE_MIN=0 — ⚠️ NUR wenn feststeht,
dass der Server die Bestellung nicht schon anlegt (Server aus, oder LX<nr> nicht in der CJ-Liste UND kein Server-Lauf
in den letzten 20 min); sonst schuetzt nur noch der zweite Blick (~2 s Fenster + unbekannter Verzug der CJ-Liste).
createOrderV2 wird NIE wiederholt, wenn die Antwort verloren geht (cj(..., einmal=True)) — Ergebnis «unklar», Push
«nicht bezahlen, bis cj_zahlung_offen geprueft hat». Nach der Anlage liest der Automat die CJ-Liste nochmals: liegen
fuer LX<nr> zwei verschiedene Auftraege (cjOrderId-Staemme), geht statt des Zahl-Pushes eine ⛔-Warnung OHNE Link raus.
`--selbsttest` prueft das ohne einen einzigen echten CJ- oder Shopify-Aufruf.

08.12.2026 (Betreiber «1057 push»): Die Cloud-Wartezeit gilt nur noch, wenn der Server LEBT — d. h. wenn in den letzten SERVER_LEBT_STUNDEN (6) ein Commit
der Server-Kennungen luxe-waechter/luxe-agent im Repo steht (letzter: 16.10./03.11., seitdem schrieb nur die Cloud). Sonst legt die Cloud eine frische Bestellung im
nächsten 5-Minuten-Lauf an statt erst nach 10 min (#1057: Bestellung 09:19, Push 09:32). Im Zweifel (git-Fehler, flacher Klon, SERVER_LEBT=1) wird gewartet wie bisher.
"""
import json, subprocess, time, os, re, sys, socket
import datetime as dt
import urllib.parse
import os as _os_takt, sys as _sys_takt
_sys_takt.path.insert(0, _os_takt.path.join(_os_takt.environ.get('REPO', '/home/user/aban-news-landing'), 'automation'))
from cj_takt import takt  # 21.09.: reservierte Startzeiten gegen CJs 1/s-Drossel
import cj_sku  # 20.10.2026: EINE Quelle für «ist das eine CJ-SKU?» (siehe dort)
import versand_risiko  # 16.12.2026: Drohne/Li-Akkupack nie über equick (LX1061 zurück nach Shanghai) — gleiche Regel wie bestell_ampel
# 07.10.2026 (Betreiber «bei bestellung sofort alles erledigen und mir den paylink schicken»): jede Bestellung, die
# den Betreiber braucht (bezahlen ODER Fehler), geht sofort als Handy-Nachricht raus (ntfy, einmal je Schlüssel).
try:
    from betreiber_push import senden as _push, CJ_BESTELLUNGEN
except Exception:          # Push darf den Bestell-Automaten nie aufhalten
    _push, CJ_BESTELLUNGEN = None, "https://cjdropshipping.com/mine/dropshipping/orderList?orderType=5"


def melde(schluessel, titel, text, mit_link=True, **kw):
    """mit_link=False: Warnung OHNE Klick auf die CJ-Zahlliste (13.10.2026: Doppel-Auftrag darf keinen Zahllink haben)."""
    if _push and not DRY:
        try:
            _push(schluessel, titel, text, klick=CJ_BESTELLUNGEN if mit_link else None, **kw)
        except Exception as e:
            print(f"    (Push gescheitert: {type(e).__name__})", flush=True)


def auto_zahlt(betrag_usd, marge_chf):
    """22.12.2026: True = cj_autozahlung.py bezahlt diesen Auftrag voraussichtlich selbst (an, innerhalb der Grenze, Marge nicht negativ). Im Zweifel False = Zahl-Push."""
    try:
        import cj_autozahlung
        return marge_chf >= 0 and cj_autozahlung.automatik_fuer(betrag_usd)
    except Exception:
        return False


# 13.10.2026: Selbsttest ohne Token-Dateien und ohne Kurs-Abruf (kein Netz, kein CJ).
SELBSTTEST = __name__ == "__main__" and "--selbsttest" in sys.argv
CJTOK = "" if SELBSTTEST else open("/tmp/_cjtok").read().strip()
STOK  = "" if SELBSTTEST else open("/tmp/cj_shop_token.txt").read().strip()
SHOP  = "au3j0y-hq.myshopify.com"
DRY   = os.environ.get("DRY") == "1"
LEDGER = "dropship/_cj_orders_done.txt"
ERSATZ_DATEI = "dropship/_cj_ersatz_sku.tsv"      # 08.12.2026 (#1060): belegter Ersatz je BESTELLUNG, siehe ersatz_anwenden()

MAX_TAGE = int(os.environ.get("MAX_TAGE", "20"))       # Obergrenze fuers Lieferversprechen

# 13.10.2026 (Hetzner-Plan Schritt 3): zeitliche Trennung Server/Cloud gegen eine doppelte CJ-Bestellung (echtes Geld).
# 13.10.2026 abends (Pruefer-Befund): 15 min war KUERZER als der gemessene Server-Zyklus. Gemessen in den Takt-Berichten
# dropship/_cj_takt_ubuntu-4gb-nbg1-1.json (09–20 UTC): cj_order_engine auf dem Server 6–12 CJ-Aufrufe/h bei 2 Aufrufen je
# Leerlauf = 3–6 Laeufe/h, also alle 10–20 min (17-Uhr-Fenster: 20 min); die Cloud ~20–22 Aufrufe/h = alle ~5,5 min.
# Der Server holt eine neue Bestellung also oft erst nach 12–20 min ab — mit 15 min legte die Cloud im selben Fenster an.
# 45 min = 2 volle Server-Zyklen + Reserve; faellt der Server aus, kommt die Bestellung trotzdem nach ~45 min zu CJ.
CLOUD_WARTE_MIN = float(os.environ.get("CLOUD_WARTE_MIN", "45"))
# Legt der Server an, schreibt ER die Ledger-Zeile mit SD-Nummer (kommt per git). Eine zusaetzliche «(bereits-bei-cj)»-
# Zeile der Cloud waere im Ledger ein falscher Doppel-Treffer — die Cloud schreibt sie erst, wenn die Bestellung
# aelter als LEDGER_NACHZUG_MIN ist (dann ist der Server vermutlich zwischen Anlage und Ledger gestorben).
# Muss groesser sein als Cloud-Wartezeit + Server-Zyklus + git-Verzug (45 + 20 + ~10–20) → 90 (13.10.2026, vorher 60).
LEDGER_NACHZUG_MIN = float(os.environ.get("LEDGER_NACHZUG_MIN", "90"))

# 08.12.2026 (Betreiber «1057 push»): Die Cloud wartete 10 min auf einen Server, der seit Wochen nichts mehr anlegt. Gemessen: das Ledger schrieben seit
# dem 24.10. nur «Claude»; der letzte Commit der Server-Kennungen luxe-waechter (CJ-Ledger auto) ist vom 16.10., der letzte von luxe-agent vom 03.11.
# #1057 (09:19:22) legte die Cloud erst um 09:32 an — der Push kam 13 min nach der Bestellung. Jetzt gilt der Server nur dann als lebendig (= Cloud wartet
# CLOUD_WARTE_MIN), wenn in den letzten SERVER_LEBT_STUNDEN (6) ein Commit von luxe-waechter/luxe-agent im Repo steht. Im Zweifel (git-Fehler, flacher Klon,
# SERVER_LEBT=1) gilt er als lebendig = wie bisher warten. Der zweite Blick in die CJ-Liste vor createOrderV2 und die Doppel-Warnung danach bleiben.
# Fenster 6 h: ein lebender Server committet im Takt von Minuten bis Stunden (13.–16.10.: 160–236 Commits/Tag); der flache Klon muss ausserdem lückenlos sein
# (jüngste Grenze älter als Fenster + 1 h, siehe _git_autoren). Mit 12 h hätte die Grenze vom 07.12. 22:26 bis 11:26 UTC alles auf «lebt» gehalten.
SERVER_LEBT_STUNDEN = float(os.environ.get("SERVER_LEBT_STUNDEN", "6"))
SERVER_AUTOREN = ("luxe-waechter", "luxe-agent")
REPO_WURZEL = os.environ.get("REPO", "/home/user/aban-news-landing")


def _grenzen_ok(grenz_zeiten, stunden, jetzt=None):
    """True = das Fenster der letzten `stunden` ist lückenlos: jede Grenze des flachen Klons ist älter als Fenster + 1 h (eine Grenze im Fenster
    oder knapp davor heisst: Commits davor fehlen womöglich). Leere oder riesige Grenzliste = nicht belegbar = False."""
    if not grenz_zeiten or len(grenz_zeiten) > 500:
        return False
    return max(grenz_zeiten) <= (jetzt if jetzt is not None else time.time()) - stunden * 3600 - 3600


def _git_autoren(stunden):
    """Autorennamen aller Commits der letzten `stunden`; wirft bei jedem Zweifel (git-Fehler, Fenster nicht lückenlos).
    Flacher Klon (hier der Normalfall: 57 Grenz-Commits vom 05./06.12.): die Commits NEUER als alle Grenzen sind vollständig — siehe _grenzen_ok."""
    def git(*a):
        return subprocess.run(["git", "-C", REPO_WURZEL, *a], capture_output=True, text=True, timeout=30, check=True).stdout
    if git("rev-parse", "--is-shallow-repository").strip() != "false":
        try:
            grenzen = open(os.path.join(git("rev-parse", "--absolute-git-dir").strip(), "shallow")).read().split()
        except OSError:
            raise RuntimeError("flacher Klon ohne lesbare Grenzliste")
        zeiten = [int(t) for t in git("log", "--no-walk=unsorted", "--format=%ct", *grenzen).split()] if 0 < len(grenzen) <= 500 else []
        if not _grenzen_ok(zeiten, stunden):
            raise RuntimeError("flacher Klon: Grenze im Fenster oder Liste unbrauchbar — Server-Commits könnten fehlen")
    out = git("log", f"--since={int(stunden * 60)} minutes ago", "--format=%an")
    return out.splitlines()


def server_lebt(stunden=None, autoren=None):
    """True = der Hetzner-Server könnte noch anlegen (die Cloud wartet dann). False NUR mit Beleg: im Fenster kein Commit einer Server-Kennung."""
    if os.environ.get("SERVER_LEBT") == "1":
        return True
    try:
        namen = (autoren or _git_autoren)(SERVER_LEBT_STUNDEN if stunden is None else stunden)
    except Exception:
        return True                       # im Zweifel warten wie bisher
    return any(n.strip().lower() in SERVER_AUTOREN for n in namen)


def ist_server(host=None):
    """Hetzner-Server = Hostname ubuntu-4gb-* (wie engine_keepalive.sh); alles andere ist die Cloud."""
    return (host if host is not None else socket.gethostname()).startswith("ubuntu-4gb-")


def alter_min(created_at, jetzt=None):
    """Shopify createdAt («2026-10-12T15:57:03Z») → Minuten seit der Bestellung; None, wenn unlesbar."""
    try:
        t = dt.datetime.fromisoformat(str(created_at).replace("Z", "+00:00"))
    except Exception:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone.utc)
    return ((jetzt or dt.datetime.now(dt.timezone.utc)) - t).total_seconds() / 60


def cloud_wartet(o, server, jetzt=None, server_tot=False):
    """'' = dieser Rechner darf anlegen; sonst der Grund, warum die Cloud (noch) nicht anlegt. server_tot: kein Server-Commit im Fenster (08.12.2026)."""
    if server or CLOUD_WARTE_MIN <= 0 or server_tot:
        return ""
    a = alter_min(o.get("createdAt"), jetzt)
    if a is None:
        return f"createdAt «{o.get('createdAt')}» unlesbar — Cloud legt nicht an, der Server übernimmt"
    if a < CLOUD_WARTE_MIN:
        return f"erst {a:.0f} min alt — Cloud wartet {CLOUD_WARTE_MIN:.0f} min, der Server legt an"
    return ""


try:  # 03.10.2026: Eimer-Etikette im gemeinsamen gql-Helfer (Regel «helfer-ohne-eimer»)
    from eimer_etikette import nachlauf as _nachlauf
except Exception:  # pragma: no cover
    def _nachlauf(d):
        return 0


def usd_chf():
    """Kurs live holen — geschaetzte Kurse verfaelschen die Margenrechnung sofort:
    mit 0.85 statt der echten 0.810 wurde eine Bestellung als Minusgeschaeft ausgewiesen,
    die in Wahrheit knapp im Plus lag."""
    if os.environ.get("USD_CHF"):
        return float(os.environ["USD_CHF"])
    for u in ("https://api.frankfurter.dev/v1/latest?base=USD&symbols=CHF",
              "https://open.er-api.com/v6/latest/USD"):
        try:
            out = subprocess.run(["curl", "-s", "--max-time", "20", u],
                                 capture_output=True, text=True).stdout
            r = (json.loads(out).get("rates") or {}).get("CHF")
            if r:
                return float(r)
        except Exception:
            pass
    raise SystemExit("Kein USD→CHF-Kurs abrufbar — lieber abbrechen als mit geratenem Kurs rechnen.")


USD_CHF = 0.80 if SELBSTTEST else usd_chf()


UNKLAR = "unklar"


def cj(path, body=None, einmal=False):
    """einmal=True (13.10.2026, Pflicht fuer createOrderV2): bei leerer/unlesbarer Antwort NICHT nochmals senden — die
    Anlage kann bei CJ angekommen sein (curl --max-time 45 schneidet nur die Antwort ab). Gegenprobe des Pruefers: ohne
    diese Sperre 4 POSTs = 4 Auftraege fuer dieselbe LX. → {'code': 'unklar', ...}; der naechste Lauf sieht in der
    CJ-Liste, ob der Auftrag existiert. Drossel-Codes 1600200/1600201 = CJ hat abgewiesen → Wiederholen ist sicher."""
    a = ["curl", "-s", "--max-time", "45", "-H", "CJ-Access-Token: " + CJTOK]
    if body is not None:
        a += ["-X", "POST", "-H", "Content-Type: application/json", "-d", json.dumps(body)]
    a.append("https://developers.cjdropshipping.com" + path)
    letzte = {}
    for att in range(4):
        takt()
        out = subprocess.run(a, capture_output=True, text=True).stdout
        try:
            d = json.loads(out)
            if not isinstance(d, dict):
                raise ValueError("keine JSON-Objekt-Antwort")
        except Exception:
            if einmal:
                return {"code": UNKLAR, "message": "Antwort leer/unlesbar — Anlage unklar, nächster Lauf prüft die CJ-Liste"}
            time.sleep(4); continue
        # CJ drosselt getAccessToken/Suchen; bei Drossel kurz warten statt aufgeben
        if str(d.get("code")) in ("1600200", "1600201"):
            letzte = d
            time.sleep(8 * (att + 1)); continue
        return d
    return letzte if einmal else {}


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}})
    for versuch in range(4):
        r = subprocess.run(["curl", "-s", "--max-time", "50",
                            f"https://{SHOP}/admin/api/2026-01/graphql.json",
                            "-H", "X-Shopify-Access-Token: " + STOK,
                            "-H", "Content-Type: application/json", "-d", p],
                           capture_output=True, text=True)
        grund = "unbekannt"
        try:
            d = json.loads(r.stdout)
            _nachlauf(d)
            if "data" in d:
                return d
            # ⚠️ 17.09.2026: Hier stand `except Exception: pass` und darunter `return {}`.
            # Der Grund wurde verschluckt UND der Aufrufer bekam ein leeres Ergebnis — ein
            # Waechter, der damit `.get(...)` weiterrechnet, meldet «0 Produkte». Eine Null,
            # die wie eine Messung aussieht und ein Ausfall ist. Deshalb: Grund benennen
            # und LAUT scheitern, statt still eine Null zu liefern.
            grund = str(d.get("errors") or d)[:300]
            if "THROTTLED" in grund.upper():
                # Shopifys Eimer fuellt sich mit restoreRate — kurz warten hilft nicht.
                time.sleep(12)
                continue
        except Exception as e:
            grund = "Antwort unlesbar (" + type(e).__name__ + "): " + (r.stdout or "")[:200]
        time.sleep(3)
    raise RuntimeError("Shopify antwortet nicht (" + str(versuch + 1)
                       + " Versuche). Letzter Grund: " + grund)


def offene_bestellungen():
    q = '''{orders(first:25, query:"financial_status:paid AND fulfillment_status:unfulfilled",
             sortKey:CREATED_AT, reverse:true){nodes{
      id name createdAt totalPriceSet{shopMoney{amount}}
      shippingAddress{name address1 address2 city zip provinceCode province countryCodeV2 phone}
      customer{ defaultAddress{phone} phone }
      lineItems(first:20){nodes{ title quantity sku variantTitle requiresShipping isGiftCard
        originalUnitPriceSet{shopMoney{amount}} }}
    }}}'''
    return ((gql(q).get("data") or {}).get("orders") or {}).get("nodes") or []


def norm(s):
    s = (s or "").lower()
    for a, b in (("ä","ae"),("ö","oe"),("ü","ue"),("ß","ss")):
        s = s.replace(a, b)
    return re.sub(r'[^a-z0-9]', '', s)


# Farbnamen DE->EN, damit die Shopify-Variante gegen CJs englische variantKey matchbar ist
FARBE_EN = {"schwarz":"black","weiss":"white","rot":"red","blau":"blue","gruen":"green",
            "gelb":"yellow","rosa":"pink","pink":"pink","lila":"purple","violett":"purple",
            "grau":"gray","braun":"brown","orange":"orange","beige":"beige","gold":"gold",
            "silber":"silver","marineblau":"navy","tuerkis":"turquoise","weinrot":"wine"}


AUSGELISTET = "⛔ bei CJ AUSGELISTET (1602002) — nicht lieferbar: Ersatz (z. B. Fortura) oder Rückerstattung, Produkt → DRAFT"
# 04.12.2026 (#1053): 16900500 = CJ-Punkte-Topf leer. Die Variantensuche meldete dann «variantSku … bei CJ nicht gefunden» (die Antwort
# trägt data=null) — ein Fehlalarm, der zu «Kunde erstatten» verleiten kann; die Fracht-Stufe kannte den Fall seit dem 27.11. schon.
PUNKTE_KNAPP = "CJ-Punkte knapp (16900500) — nächster Lauf"


def punkte_knapp(d):
    """True, wenn CJ wegen leerem Punkte-Topf abweist (Code 16900500 / «Insufficient API points») — KEINE Aussage über die Ware."""
    return isinstance(d, dict) and (str(d.get("code")) == "16900500" or "Insufficient API points" in str(d.get("message") or ""))


VORRANG_SEK = 200          # so lange bleiben die CJ-Punkte-Verbraucher angehalten (automation/cj_bestell_vorrang.sh)
VORRANG_SAMMELN_SEK = 90   # so lange sammelt der Topf Punkte (~1 je Sekunde), bevor der Lauf einmal wiederholt wird


def vorrang_und_wiederholen():
    """04.12.2026 (#1053): CJ-Punkte-Topf leer, obwohl eine BEZAHLTE Kundenbestellung wartet (Grind, Backfills und Lagerabgleich ziehen jeden
    nachfliessenden Punkt weg; der Topf füllt sich nur mit ~1 Punkt/s, eine Bestellung braucht ~20). Statt bis zum Reset (00:00 UTC) zu warten:
    Verbraucher kurz anhalten, Punkte sammeln, EINEN Lauf wiederholen (CJ_VORRANG_WIEDERHOLT verhindert Schleifen), Verbraucher freigeben.
    Handlauf am 04.12.: LX1053 stand 2 Minuten nach dem Anhalten. → True, wenn der Wiederholungslauf stattfand."""
    skript = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cj_bestell_vorrang.sh")
    if SELBSTTEST or not os.path.exists(skript):
        return False
    print(f"  ⏸️ Bestell-Vorrang: CJ-Punkte knapp → Verbraucher {VORRANG_SEK} s anhalten, {VORRANG_SAMMELN_SEK} s sammeln, Lauf einmal wiederholen", flush=True)
    try:
        r = subprocess.run(["bash", skript, str(VORRANG_SEK)], capture_output=True, text=True, timeout=60)
        zeilen = (r.stdout or "").strip().splitlines()
        print("   " + (zeilen[-1] if zeilen else "(keine Ausgabe)"), flush=True)
        if r.returncode != 0:
            return False          # z. B. 3 Anhalte-Läufe in der letzten Stunde → nächster regulärer Lauf
        time.sleep(VORRANG_SAMMELN_SEK)
        subprocess.run([sys.executable, os.path.abspath(__file__)], env=dict(os.environ, CJ_VORRANG_WIEDERHOLT="1"), timeout=600)
        return True
    except Exception as ex:
        print(f"   ⚠️ Bestell-Vorrang gescheitert ({type(ex).__name__}: {str(ex)[:80]}) — nächster regulärer Lauf", flush=True)
        return False
    finally:
        subprocess.run(["bash", skript, "--weiter"], capture_output=True, text=True, timeout=30)


def zuordnung_vid(sku):
    """01.10.2026: belegte Zuordnung Shop-SKU → CJ-vid aus dropship/_cj_varianten_zuordnung.tsv (auch für Artikel ohne
    CJ-SKU, z. B. hand-kuratierte LX-Produkte mit freigegebenem CJ-Ersatz wie das Kristall-Set #1020). None = kein Eintrag."""
    pfad = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dropship", "_cj_varianten_zuordnung.tsv")
    if not os.path.exists(pfad):
        return None
    for z in open(pfad, encoding="utf-8"):
        f = z.rstrip("\n").split("\t")
        if len(f) >= 2 and not z.startswith("#") and f[0].strip().upper() == (sku or "").strip().upper():
            return f[1].strip()
    return None


# CJ-eigene variantSku (Form b). 20.10.2026: Obergrenze 40 → 80 Zeichen — die längste von 3'466 Optionsanhang-SKUs misst 39 (Messung 20.10.),
# ein Zeichen Luft ist keine Reserve; ein längerer Anhang hätte sonst «passt zu keinem CJ-Schema» gemeldet (laut, aber der Kunde wartet).
# Die URL wird mit quote() gebaut, Leerzeichen sind erlaubt.
SKU_FORM_B = re.compile(r'[A-Za-z0-9._ -]{6,80}')


def ist_cj_sku(sku):
    """Gehört diese Shop-SKU zu CJ? «CJ-…»-Präfix, eine CJ-Form hinter dem Präfix ODER eine belegte Zuordnung.

    20.10.2026 (Vollmessung über 552'927 Varianten): die frühere Regel ^CJ[A-Z]{2}\\d{6,} verfehlte 3'466 nackte CJ-SKUs
    («CJYDQXHB00011-BROWN-39», «CJJJJTJT22925»). Eine Bestellung mit so einer Zeile galt als «anderer Lieferant» und wurde
    übersprungen — der Kunde hätte bezahlt, bei CJ wäre nichts bestellt worden. Die Form prüft jetzt cj_sku.ist_cj_form()."""
    # 06.12.2026 (Lieferanten-Plan Rang 5): EINE Quelle für Motor und Bestell-Ampel (cj_sku.familie). Dazu die Leerzeichen-Form «CJY 104734501AZ» (6 aktive Produkte, u. a. die beworbene Leckmatte) — nur HIER als CJ
    # angenommen: findet CJ die variantSku nicht, meldet vid_fuer() das LAUT («bei CJ nicht gefunden») statt die bezahlte Bestellung als «anderer Lieferant» still zu überspringen.
    return cj_sku.familie(sku, zuordnung_vid) == "cj"


# 06.12.2026 (Lieferanten-Plan Rang 5): bezahlte Ware OHNE Automaten wurde bisher nur mit «keine CJ-Artikel (anderer Lieferant)» übersprungen — eine Zeile im Log, niemand las sie.
# GEMESSEN an den letzten 52 Bestellungen: 10 von 64 Positionen gehörten zu keinem Automaten (Mister-DTF-Transfer, WM-Trikot, BigBuy, Kristall-Set, SKU leer); alle liefen nur,
# weil ein Mensch sie sah. Wer kümmert sich um fremde Ware, steht in cj_sku.eigener_weg() (Fortura, Printful, Prodigi). Für alles andere meldet der Motor nach OHNE_WEG_MIN Minuten LAUT.
OHNE_WEG_MIN = float(os.environ.get("OHNE_WEG_MIN", "45"))


def ersatz_anwenden(bestellname, items, datei=None):
    """08.12.2026 (#1060, Betreiber «bitte drohne für kunde»): die bestellte Akku-Drohne hat bei CJ KEINE Versandlinie in die Schweiz (freightCalculate: 0 Optionen,
    nur China-Lager) — das Produkt ist nie lieferbar. Damit die Kundin trotzdem eine Drohne bekommt, gibt es einen belegten Ersatz JE BESTELLUNG (nie je Produkt):
    Datei dropship/_cj_ersatz_sku.tsv, Zeilen «LX<Nr><TAB>Original-SKU<TAB>Ersatz-SKU<TAB>Beleg» (Zeilen mit # und Leerzeilen zählen nicht). Es greift nur die Zeile
    der eigenen Bestellung UND der eigenen SKU; die Ersatz-SKU geht danach durch dieselbe Varianten-, Fracht- und Margenprüfung wie jede andere.
    Gibt (neue_items, [(alt, neu), …]) zurück; die Items sind Kopien, die Shopify-Bestellung bleibt unverändert. Datei fehlt/unlesbar → nichts ändert sich."""
    try:
        zeilen = open(datei or ERSATZ_DATEI, encoding="utf-8").read().splitlines()
    except OSError:
        return list(items), []
    lx = ("LX" + str(bestellname).lstrip("#")).upper()
    regeln = {}
    for z in zeilen:
        if not z.strip() or z.lstrip().startswith("#"):
            continue
        f = [x.strip() for x in z.split("\t")]
        if len(f) >= 3 and f[0].upper() == lx and f[1] and f[2]:
            regeln[f[1].upper()] = f[2]
    neu, angewandt = [], []
    for li in items:
        s = (li.get("sku") or "").strip()
        if s.upper() in regeln:
            neu.append(dict(li, sku=regeln[s.upper()], variantTitle=None))
            angewandt.append((s, regeln[s.upper()]))
        else:
            neu.append(li)
    return neu, angewandt


def ohne_bestellweg(positionen):
    """Positionen (Shopify-lineItems), um die sich KEIN Automat kümmert: weder CJ (dieser Motor) noch Fortura/Printful/Prodigi, und die Ware wird versendet
    (Geschenkgutscheine und Ware ohne Versand zählen nicht). Jede Bedingung steht einzeln im Selbsttest."""
    return [li for li in positionen
            if not ist_cj_sku(li.get("sku"))
            and not cj_sku.eigener_weg(li.get("sku"))
            and li.get("requiresShipping", True)
            and not li.get("isGiftCard")]


def vid_fuer(sku, variant_title):
    """Shopify-SKU + gewaehlte Variante -> passende CJ-Varianten-ID.

    ⚠️ Frueher wurde blind vs[0] genommen. Bei den 133 CJ-Produkten mit Farb-/Groessenvarianten
    haette der Kunde damit IMMER die erste Variante bekommen — falsche Farbe, falsche Groesse.

    Es gibt ZWEI SKU-Formen im Katalog:
      a) 'CJ-<pid>'          (numerisch) -> Produkt-ID, Variante muss ueber den Titel gesucht werden
      b) '<CJ-variantSku>'   z.B. CJLY291603001AZ -> identifiziert die Variante EXAKT
    Form (b) ist der Normalfall bei Variantenprodukten und wird direkt aufgeloest — kein Raten.
    Nur bei (a) mit mehreren Varianten wird ueber den Variantentitel gematcht; ist die Zuordnung
    nicht eindeutig, wird NICHT bestellt, sondern gemeldet. Lieber ein Mensch schaut drauf,
    als dass das falsche Paket beim Kunden landet."""
    s = (sku or "").strip()
    zv = zuordnung_vid(s)
    if zv and not s.upper().startswith("CJ"):
        # Nicht-CJ-SKU mit freigegebenem Ersatz (Kristall-Set #1020): Variante direkt per vid, Auslistung prüfen.
        d = cj(f"/api2.0/v1/product/variant/queryByVid?vid={urllib.parse.quote(zv)}")
        if punkte_knapp(d):
            return None, PUNKTE_KNAPP
        v = d.get("data") if isinstance(d.get("data"), dict) else None
        if v and (v.get("vid") or "").upper() == zv.upper():
            chk = cj(f"/api2.0/v1/product/query?pid={v.get('pid')}")
            if str(chk.get("code")) == "1602002":
                return None, AUSGELISTET
            return v, None
        return None, f"Ersatz-Zuordnung {zv} bei CJ nicht (mehr) gefunden — manuell prüfen"
    # 01.10.2026 (#1021): CJ-pids gibt es auch als UUID («CJ-65D5329E-AA72-…») — das alte Muster kannte nur Ziffern,
    # hielt die UUID für eine variantSku und meldete «bei CJ nicht gefunden»; die Kundin wartete.
    m = re.match(r'^CJ-([0-9]{10,}|[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12})$', s.upper())

    if not m:
        # Form (b): CJ-eigene variantSku -> exakte Variante
        vsku = re.sub(r'^CJ-', '', s, flags=re.I)
        # CJ-Varianten-SKUs koennen ein Leerzeichen tragen («CJBJMRJF00040-EU plug», Stecker-
        # Varianten, 14.09.) — ohne quote() waere die URL kaputt und die Bestellung stuende still.
        if not SKU_FORM_B.fullmatch(vsku):
            return None, f"SKU «{s}» passt zu keinem CJ-Schema"
        d = cj(f"/api2.0/v1/product/query?variantSku={urllib.parse.quote(vsku)}")
        if punkte_knapp(d):
            return None, PUNKTE_KNAPP
        if str(d.get("code")) == "1602002":
            return None, AUSGELISTET
        data = d.get("data")
        vs = (data or {}).get("variants") or [] if isinstance(data, dict) else []
        if not vs:
            return None, f"variantSku «{vsku}» bei CJ nicht gefunden"
        exakt = [v for v in vs if (v.get("variantSku") or "").upper() == vsku.upper()]
        if len(exakt) == 1:
            return exakt[0], None
        return None, f"variantSku «{vsku}» nicht eindeutig ({len(exakt)} Treffer)"

    # Form (a): numerische pid
    # 27.09.2026 (#1019): variant/query liefert auch für AUSGELISTETE Produkte noch Varianten — LX1019 wurde angelegt,
    # CJ lehnte erst beim Übergeben ab («Produkt entfernt»). Deshalb zuerst product/query: 1602002 = ausgelistet.
    chk = cj(f"/api2.0/v1/product/query?pid={m.group(1)}")
    if punkte_knapp(chk):
        return None, PUNKTE_KNAPP
    if str(chk.get("code")) == "1602002":
        return None, AUSGELISTET
    d = cj(f"/api2.0/v1/product/variant/query?pid={m.group(1)}")
    if punkte_knapp(d):
        return None, PUNKTE_KNAPP
    vs = d.get("data") or []
    if not vs:
        return None, "keine-variante-bei-cj"
    if len(vs) == 1:
        return vs[0], None

    # 01.10.2026 (#1021): Shop-Produkt mit EINER Variante, CJ mit mehreren → belegte Zuordnung aus
    # dropship/_cj_varianten_zuordnung.tsv (Bildvergleich), statt raten oder liegen lassen.
    zuordnung = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dropship", "_cj_varianten_zuordnung.tsv")
    if os.path.exists(zuordnung):
        for z in open(zuordnung, encoding="utf-8"):
            f = z.rstrip("\n").split("\t")
            if len(f) >= 2 and not z.startswith("#") and f[0].strip().upper() == s.upper():
                treffer = [v for v in vs if (v.get("vid") or "").upper() == f[1].strip().upper()]
                if len(treffer) == 1:
                    return treffer[0], None
                return None, f"Zuordnung {f[1]} passt zu keiner aktuellen CJ-Variante — manuell prüfen"

    vt = (variant_title or "").strip()
    if not vt or vt.lower() in ("default title", "standard", "einheitsgrösse", "einheitsgroesse"):
        # 01.10.2026: ~72 % der Einzelvarianten-Produkte (Stichprobe 29/40) haben bei CJ mehrere Varianten →
        # Bildvergleich Shop-Hauptbild vs. CJ-Variantenbilder, Gemini UND ChatGPT müssen sich einig und sicher sein.
        try:
            import cj_variante_bild as cvb
            d = gql('{productVariants(first:1, query:"sku:\\"%s\\""){nodes{product{featuredMedia{preview{image{url}}}}}}}' % s)
            n = (((d.get("data") or {}).get("productVariants") or {}).get("nodes") or [])
            url = ((((n[0].get("product") or {}).get("featuredMedia") or {}).get("preview") or {}).get("image") or {}).get("url") if n else None
            if url:
                v, beleg = cvb.waehlen(url, vs)
                if v:
                    cvb.zuordnung_schreiben(s, v, beleg)
                    print(f"    🖼️ {s}: {beleg[:160]}", flush=True)
                    return v, None
                return None, f"{len(vs)} CJ-Varianten, Shop ohne Variante — {beleg[:200]}"
        except Exception as ex:
            return None, f"{len(vs)} CJ-Varianten, Bildvergleich-Fehler ({type(ex).__name__}: {str(ex)[:80]}) — manuell prüfen"
        return None, f"{len(vs)} CJ-Varianten, aber Bestellung ohne Variantenangabe — manuell prüfen"

    # Kundenwahl "Schwarz / M" -> jeder Teil muss im CJ-variantKey vorkommen,
    # deutsche Farbe ersatzweise auch in ihrer englischen Entsprechung.
    teile = [t for t in re.split(r'\s*/\s*', vt) if t.strip()]

    def teil_passt(teil, key):
        n = norm(teil)
        if n and n in key:
            return True
        en = FARBE_EN.get(n)
        return bool(en and norm(en) in key)

    treffer = [v for v in vs
               if all(teil_passt(t, norm(v.get("variantKey"))) for t in teile)]
    if len(treffer) == 1:
        return treffer[0], None
    keys = ", ".join(str(v.get("variantKey")) for v in vs[:6])
    return None, (f"Variante «{vt}» nicht eindeutig zuzuordnen "
                  f"({len(treffer)} Treffer unter {len(vs)}: {keys}) — manuell bestellen")


LAENDER = {"CH": ("Switzerland", "Bern"), "LI": ("Liechtenstein", "Liechtenstein")}   # 09.10.2026: Markt CH + LI

# 17.12.2026 (Betreiber «test de»): Deutschland VORBEREITET, nicht freigegeben. DE steht bewusst NICHT in LAENDER, damit jeder
# CH/LI-Pfad bitgenau bleibt. Eine DE-Bestellung geht nur zu CJ, wenn BEIDE Dateien da sind:
#   dropship/_markt_de_aktiv.txt   Schalter (fehlt = DE wird gemeldet, NICHT bestellt)
#   dropship/_markt_de_ioss.json   {"iossType": 3, "iossNumber": "CJ-IOSS"} oder {"iossType": 2, "iossNumber": "IM<10 Ziffern>"}
#                                  (fehlt/ungültig = nicht bestellen; iossType 1 = Kundin zahlt MWST an der Tür → nie)
# Linienwahl DE (erkundung_cj.md, Gegenprobe 17.12.): CJ schlägt nach DE Zoll/Abfertigung nur in totalPostageFee auf (3.50–5.80 USD)
# → Preis = totalPostageFee, Lieferversprechen ≤ 25 Tage, Sperrlinien (DHL Official: DDP/IOSS ungeklärt), Abgang fest CN (ein CJ-DE-
# Lager wäre eine DE-Inlandslieferung ohne IOSS), Wertgrenze EUR 150 (IOSS gilt nicht darüber), Drohne/Akkupack nie, Marge netto (÷ 1.19).
DE_SCHALTER = os.path.join(REPO_WURZEL, "dropship", "_markt_de_aktiv.txt")
DE_IOSS = os.path.join(REPO_WURZEL, "dropship", "_markt_de_ioss.json")
DE_MAX_TAGE = 25
DE_MWST = 0.19
DE_CHF_JE_EUR = 0.9326
DE_WERT_MAX_EUR = 150
DE_SPERR_LINIEN = ("DHL Official",)
DE_LAND = ("Germany", "")

# 17.12.2026 (Betreiber «deutschland österreich frankreich»): AT und FR hinter DENSELBEN Toren wie DE, je eigener Schalter.
#   dropship/_markt_at_aktiv.txt / _markt_fr_aktiv.txt   Schalter je Land (fehlt = nicht bestellen, melden)
#   dropship/_markt_eu_ioss.json                         gemeinsame IOSS-Konfiguration (EINE Nummer für die ganze EU); fehlt sie,
#                                                        gilt _markt_de_ioss.json. DE liest weiter nur _markt_de_ioss.json (unverändert).
# Gleiche Regeln wie DE: Linie nach totalPostageFee, ≤ 25 Tage, Sperrlinien, Abgang CN, Wertgrenze EUR 150, Drohne/Akkupack nie,
# Marge netto (÷ 1 + MWST des Landes: AT 20 %, FR 20 % TVA). CH/LI-Pfade bleiben bitgleich (AT/FR stehen nicht in LAENDER).
AT_SCHALTER = os.path.join(REPO_WURZEL, "dropship", "_markt_at_aktiv.txt")
FR_SCHALTER = os.path.join(REPO_WURZEL, "dropship", "_markt_fr_aktiv.txt")
EU_IOSS = os.path.join(REPO_WURZEL, "dropship", "_markt_eu_ioss.json")
# Land → (CJ-Name shippingCountry, deutscher Name für Meldungen, MWST-Satz, Name der Schalter-Konstante)
EU_MAERKTE = {"DE": ("Germany", "Deutschland", DE_MWST, "DE_SCHALTER"),
              "AT": ("Austria", "Österreich", 0.20, "AT_SCHALTER"),
              "FR": ("France", "Frankreich", 0.20, "FR_SCHALTER")}


def de_freigabe(schalter=None, ioss=None, land="DE"):
    """→ (steuerfelder dict, None) wenn DE bestellt werden darf, sonst (None, Grund). Liest nur lokale Dateien.
    17.12.2026: land AT/FR = gleiche Prüfung mit eigenem Schalter und gemeinsamer IOSS-Datei (eu_freigabe)."""
    schalter = schalter or DE_SCHALTER
    ioss = ioss or DE_IOSS
    if not os.path.exists(schalter):
        if land != "DE":
            return None, f"{land}-Markt nicht freigegeben ({os.path.basename(schalter)} fehlt)"
        return None, f"DE-Test nicht freigegeben ({os.path.basename(schalter)} fehlt)"
    try:
        k = json.load(open(ioss, encoding="utf-8"))
    except FileNotFoundError:
        return None, f"IOSS-Konfiguration {os.path.basename(ioss)} fehlt"
    except (OSError, ValueError) as ex:
        return None, f"IOSS-Konfiguration unlesbar ({type(ex).__name__})"
    typ, nummer = k.get("iossType"), str(k.get("iossNumber") or "").strip()
    if typ == 3 and nummer == "CJ-IOSS":
        return {"iossType": 3, "iossNumber": "CJ-IOSS"}, None
    if typ == 2 and re.fullmatch(r"IM\d{10}", nummer):
        return {"iossType": 2, "iossNumber": nummer}, None
    return None, f"IOSS-Konfiguration ungültig (iossType {typ!r}; erlaubt 3 + «CJ-IOSS» oder 2 + IM-Nummer)"


def eu_freigabe(land):
    """DE: genau de_freigabe() (unverändert). AT/FR: eigener Schalter; IOSS aus EU_IOSS, sonst aus DE_IOSS (eine Nummer für die EU)."""
    if land == "DE":
        return de_freigabe()
    g = globals()
    ioss = EU_IOSS if os.path.exists(EU_IOSS) else DE_IOSS
    return de_freigabe(g[EU_MAERKTE[land][3]], ioss, land=land)


def de_preis(o):
    """CJ-Preis einer Linie nach DE: totalPostageFee (inkl. Zoll/Abfertigung), sonst logisticPrice."""
    t = o.get("totalPostageFee")
    try:
        return float(t) if t not in (None, "") else float(o["logisticPrice"])
    except (TypeError, ValueError):
        return float(o["logisticPrice"])


def waehle_versand_de(opts, ware_usd, vk_chf, mwst=None):
    """DE: günstigste Linie nach totalPostageFee, ≤ DE_MAX_TAGE, ohne Sperrlinien. → (Option mit logisticPrice = DE-Preis, Hinweise)
    oder (None, [Grund]). Keine «langsam, aber rentabel»-Ausnahme wie in CH: über 25 Tage wird nicht bestellt."""
    frei = [o for o in opts if not any(s.lower() in str(o.get("logisticName") or "").lower() for s in DE_SPERR_LINIEN)]
    schnell = [o for o in frei if max_tage(o.get("logisticAging")) <= DE_MAX_TAGE]
    if not schnell:
        return None, [f"keine Linie ≤ {DE_MAX_TAGE} Tage ohne Sperrlinie (angeboten: "
                      f"{', '.join(str(o.get('logisticName')) for o in opts)})"]
    o = min(schnell, key=lambda x: (de_preis(x), max_tage(x.get("logisticAging"))))
    wahl = dict(o, logisticPrice=de_preis(o))
    netto = vk_chf / (1 + (DE_MWST if mwst is None else mwst))
    hin = [] if (ware_usd + wahl["logisticPrice"]) * USD_CHF <= netto else ["Verlust: Ware + Fracht über dem Netto-Verkaufspreis"]
    return wahl, hin


def fracht(produkte, land="CH"):
    """Fracht fuer ALLE Artikel der Bestellung zusammen.
    09.10.2026: Ziel = Lieferland der Bestellung. Liechtenstein ist seit heute im Markt; CJ fuehrt dorthin andere
    Linien (gemessen: 4 Optionen ab USD 13.89, 15–60 Tage) als in die Schweiz (16 ab USD 8.66) — mit festem «CH»
    haette der Automat eine Linie gewaehlt, die es nach Vaduz gar nicht gibt.
    ⚠️ Frueher wurde nur der erste Artikel uebergeben — bei Mehrpositions-Bestellungen war die
    Fracht dadurch zu niedrig angesetzt, die Marge zu optimistisch, und CJ verlangte spaeter den
    echten (hoeheren) Betrag."""
    d = cj("/api2.0/v1/logistic/freightCalculate",
           {"startCountryCode": "CN", "endCountryCode": land, "products": produkte})
    # 27.11.2026: 16900500 = CJ-Punkte knapp → None (nächster Lauf), NICHT «keine Versandoption» (Fehlalarm «Kunde erstatten»)
    if str(d.get("code")) == "16900500" or "Insufficient API points" in str(d.get("message") or ""):
        return None
    opts = [o for o in (d.get("data") or []) if o.get("logisticPrice") is not None]
    # 27.11.2026: alle Optionen protokollieren (Workflow zustellung P5 — nur messen, kein Umschalten; Auswertung nach ≥ 4 Wochen)
    try:
        pfad = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dropship", "_cj_versandoptionen.tsv")
        with open(pfad, "a", encoding="utf-8") as f:
            for o in opts:
                f.write("\t".join([time.strftime("%Y-%m-%dT%H:%M", time.gmtime()), FRACHT_KONTEXT.get("lx", ""), land,
                                   str(o.get("logisticName") or ""), str(o.get("logisticPrice")), str(o.get("logisticAging") or "")]) + "\n")
    except OSError:
        pass
    return opts


DROHNE_VORAB = "dropship/_cj_drohne_vorab.jsonl"   # 16.12.2026: Vorab-Fälle für cj_nachfrage_queue (relativ zum Arbeitsordner wie LEDGER)
FRACHT_KONTEXT = {}   # 27.11.: setzt der Aufrufer (lx), damit das Protokoll die Bestellung kennt


def max_tage(aging):
    m = re.findall(r'\d+', aging or "")
    return int(m[-1]) if m else 999


def waehle_versand(opts, ware_usd, vk_chf):
    """Schnellste Option, die rentabel bleibt UND das Lieferversprechen haelt.
    Gibt zusaetzlich zurueck, welche der beiden Bedingungen ggf. verletzt wird —
    'zu langsam' und 'Verlust' sind verschiedene Probleme und duerfen nicht als
    dasselbe gemeldet werden."""
    def rentabel(o): return (ware_usd + o["logisticPrice"]) * USD_CHF <= vk_chf
    def schnell(o):  return max_tage(o.get("logisticAging")) <= MAX_TAGE

    beides = [o for o in opts if rentabel(o) and schnell(o)]
    if beides:
        # ⚠️ GÜNSTIGSTE, NICHT SCHNELLSTE (15.08.2026, Bestellung #1014). «Schnellste
        # rentable» wählte DHL für $37.19 — Marge CHF 3.77 —, obwohl CJPacket dasselbe
        # Lieferversprechen (10–20 Werktage laut Produktseite) für einen Bruchteil hält.
        # Schnelligkeit ÜBER dem Versprechen ist kein Kundenwert, den der Shop bezahlt
        # bekommt; sie war hier nur ein Geschenk an den Frachtführer. Bei Preisgleichheit
        # entscheidet die Laufzeit.
        return min(beides, key=lambda o: (o["logisticPrice"], max_tage(o.get("logisticAging")))), []
    nur_rentabel = [o for o in opts if rentabel(o)]
    if nur_rentabel:
        # lieber rentabel und langsam als Verlust — aber deutlich melden
        o = min(nur_rentabel, key=lambda o: max_tage(o.get("logisticAging")))
        return o, [f"langsamer als {MAX_TAGE} Tage ({o.get('logisticAging')})"]
    o = min(opts, key=lambda x: x["logisticPrice"])
    hin = ["Verlust: keine Option bleibt unter dem Verkaufspreis"]
    if not schnell(o):
        hin.append(f"zusätzlich langsam ({o.get('logisticAging')})")
    return o, hin


def cj_bestellnummern(streng=False):
    """Die WAHRHEIT liegt bei CJ, nicht im lokalen Ledger. Ein Lauf, der zwischen Anlage und
    Ledger-Schreiben stirbt (passiert hier staendig), wuerde die Bestellung sonst ein zweites
    Mal anlegen — dieselbe Falle wie beim Social-Doppelpost, nur kostet sie hier echtes Geld.
    Darum vor jeder Anlage die komplette CJ-Bestellliste gegenpruefen.
    13.10.2026: streng=True → None, wenn CJ die Liste nicht liefert (sonst sieht ein Ausfall aus wie «leer»)."""
    alle = cj_liste(streng)
    if alle is None:
        return None
    return {n.lstrip("#").upper() for n in ((o.get("orderNum") or "").strip() for o in alle) if n}


def cj_liste(streng=False):
    """Alle CJ-Auftraege (Eintraege mit orderNum, cjOrderId, orderId, orderStatus …); streng=True → None bei Ausfall."""
    alle, seite = [], 1
    while seite <= 10:
        d = cj(f"/api2.0/v1/shopping/order/list?pageNum={seite}&pageSize=100")
        if streng and str(d.get("code")) != "200":
            return None
        lst = (d.get("data") or {}).get("list") or []
        if not lst:
            break
        alle += lst
        if len(lst) < 100:
            break
        seite += 1
        time.sleep(0.5)
    return alle


# 13.10.2026: dieselbe Regel wie cj_zahlung_offen.stamm()/TOT (dort gemessen an LX1013: CJ teilt einen Auftrag VOR dem
# Bezahlen in SD…, SD…-2 — Teile sind kein Doppel; ein zweites createOrderV2 bekommt eine eigene SD-Nummer).
try:
    from cj_zahlung_offen import stamm as _stamm, TOT as _TOT
except Exception:          # pragma: no cover — der Bestell-Automat darf an diesem Import nie scheitern
    _TOT = {"TRASH", "CANCELLED"}

    def _stamm(o):
        c = str(o.get("cjOrderId") or "").strip().upper()
        return re.sub(r"-\d+$", "", c) if c else "orderId " + str(o.get("orderId") or id(o))


def staemme_nach_anlage(nr, cjid, lesen=None):
    """13.10.2026: CJ-Liste NACH createOrderV2 streng neu lesen → Menge der Auftrags-Staemme fuer LX<nr>, None = unlesbar.
    Der eben angelegte Auftrag zaehlt immer mit (die Liste kann ihm hinterherhinken); er wird ueber cjOrderId/orderId
    wiedererkannt, damit er nicht doppelt zaehlt. ≥ 2 Staemme = echtes Doppel → kein Zahl-Push."""
    alle = (lesen or (lambda: cj_liste(streng=True)))()
    if not alle:          # leer ist bei CJ nie echt (28 Auftraege) → wie unlesbar
        return None
    eigene = [o for o in alle if str(o.get("orderNum") or "").strip().lstrip("#").upper() == f"LX{nr}".upper()
              and o.get("orderStatus") not in _TOT]
    staemme = {_stamm(o) for o in eigene}
    ids = {str(o.get(k) or "").strip().upper() for o in eigene for k in ("cjOrderId", "orderId")}
    c = str(cjid or "").strip().upper()
    if c and c not in ids:
        staemme.add(re.sub(r"-\d+$", "", c))
    return staemme


def vor_anlage(nr, lesen=None):
    """13.10.2026 (Hetzner-Plan Schritt 3): CJ-Liste DIREKT vor createOrderV2 neu lesen. Am Laufbeginn gelesen ist sie
    nach Varianten- und Frachtabfragen Minuten alt — in der Zeit kann der andere Rechner LX<nr> angelegt haben.
    → ('frei', '') | ('bereits', Grund) | ('unlesbar', Grund). `lesen` = Testhaken für den Selbsttest."""
    nums = (lesen or (lambda: cj_bestellnummern(streng=True)))()
    # 13.10.2026 (Pruefer): auch eine «erfolgreiche» LEERE Liste (code 200, list []) ist unlesbar — bei CJ liegen
    # 28 Auftraege, leer ist nie echt; als «frei» gewertet waere sie ein Freibrief fuers Doppel-Anlegen.
    if nums is None or not nums:
        return "unlesbar", "CJ-Bestellliste gerade nicht lesbar — lieber nächster Lauf als Doppelbestellung"
    if f"LX{nr}".upper() in nums:
        return "bereits", f"LX{nr} liegt inzwischen bei CJ (anderer Rechner war schneller) — kein Doppel-Anlegen"
    return "frei", ""


def token_pruefen():
    """Ein abgelaufener CJ-Token laesst die Automatik STILL sterben: alle Aufrufe scheitern,
    aber es sieht aus wie 'nichts zu tun'. Darum bei jedem Lauf laut melden, wie lange er noch
    gilt — und rechtzeitig daran erinnern, dass nur der User ihn erneuern kann
    (/tmp/cj_email + /tmp/cj_apikey gingen beim Container-Wipe verloren)."""
    d = cj("/api2.0/v1/setting/get")
    if d.get("code") != 200:
        print(f"🔴 CJ-Token wird nicht akzeptiert ({d.get('message')}) — "
              f"E-Mail + API-Key vom User nötig, sonst läuft nichts.", flush=True)
        return False
    try:
        exp = json.load(open("/tmp/cj_token.json")).get("exp")
        if exp:
            rest = (exp / 1000 - time.time()) / 86400
            if rest < 3:
                print(f"🔴 CJ-Token läuft in {rest:.1f} Tagen ab — /tmp/cj_email + /tmp/cj_apikey "
                      f"fehlen, ohne sie stoppt die Bestell-Automatik.", flush=True)
            elif rest < 7:
                print(f"⚠️ CJ-Token noch {rest:.1f} Tage gültig.", flush=True)
    except Exception:
        pass
    return True


def main(host=None):
    if not token_pruefen():
        return
    server = ist_server(host)      # 13.10.2026: Server legt sofort an, Cloud erst nach CLOUD_WARTE_MIN
    server_tot = (not server) and (not server_lebt())     # 08.12.2026: kein Server-Commit im Fenster → die Cloud legt sofort an
    done = {}
    if os.path.exists(LEDGER):
        for l in open(LEDGER):
            t = l.strip().split("\t")
            if t: done[t[0]] = t[1] if len(t) > 1 else ""
    bei_cj = cj_bestellnummern()
    print(f"CJ kennt bereits {len(bei_cj)} Bestellnummern", flush=True)
    f = open(LEDGER, "a")
    bestellungen = offene_bestellungen()
    print(f"offene bezahlte Bestellungen: {len(bestellungen)} | schon angelegt: {len(done)} | DRY={DRY} | "
          f"Rechner: {'Server (legt sofort an)' if server else ('Cloud (Server seit ' + format(SERVER_LEBT_STUNDEN, '.0f') + ' h ohne Commit — legt sofort an)' if server_tot else f'Cloud (wartet {CLOUD_WARTE_MIN:.0f} min)')}", flush=True)

    punkte_gesehen = False        # 04.12.2026 (#1053): Punkte-Topf leer bei einer wartenden Bestellung → Bestell-Vorrang nach der Schleife
    for o in bestellungen:
        nr = o["name"].lstrip("#")
        if o["name"] in done:
            print(f"  {o['name']}: schon angelegt ({done[o['name']]})", flush=True)
            continue
        if f"LX{nr}".upper() in bei_cj:
            a = alter_min(o.get("createdAt"))
            if not server and a is not None and a < LEDGER_NACHZUG_MIN:
                # 13.10.2026: die Ledger-Zeile mit SD-Nummer schreibt der Rechner, der angelegt hat (kommt per git)
                print(f"  {o['name']}: ⏭️ LX{nr} liegt bereits bei CJ — Ledger-Zeile kommt vom anlegenden Rechner", flush=True)
                continue
            print(f"  {o['name']}: ⏭️ LX{nr} liegt bereits bei CJ — kein Doppel-Anlegen", flush=True)
            f.write(f"{o['name']}\t(bereits-bei-cj)\tLX{nr}\n"); f.flush()
            continue
        warte = cloud_wartet(o, server, server_tot=server_tot)
        if warte:
            # 13.10.2026 (Hetzner-Plan Schritt 3): VOR Varianten-/Frachtabfragen — eine wartende Bestellung kostet keine CJ-Punkte.
            print(f"  {o['name']}: ⏳ {warte}", flush=True)
            continue
        sa = o.get("shippingAddress") or {}
        cust = o.get("customer") or {}
        tel = (sa.get("phone") or cust.get("phone")
               or ((cust.get("defaultAddress") or {}).get("phone")) or "")
        if not re.fullmatch(r'[\d +\-()]{6,32}', tel or ""):
            # ⚠️ HÄNDLER-NUMMER ALS RÜCKFALL (15.08.2026, Bestellung #1014). Die Kundin hatte
            # keine Nummer hinterlegt und CJ lehnt Bestellungen ohne ab — der Lauf stand.
            # Für die Zustellung in die Schweiz ruft ohnehin niemand an; als Kontakt gehört
            # dann der HÄNDLER hinein, nicht eine erfundene Nummer. Die Nummer des Betreibers
            # stammt aus seinen eigenen Bestellungen (#1010/#1013).
            tel = os.environ.get("FALLBACK_TEL", "+41795382814")
            print(f"  {o['name']}: ℹ️ keine Kunden-Telefonnummer — Händler-Nummer als Kontakt", flush=True)
        if not re.fullmatch(r'[\d +\-()]{6,32}', tel or ""):
            print(f"  {o['name']}: ⚠️ keine brauchbare Telefonnummer — CJ lehnt das ab, User fragen", flush=True)
            melde(f"{o['name']}-tel", f"⚠️ Bestellung {o['name']}: Telefonnummer fehlt", "CJ nimmt die Bestellung ohne Telefonnummer nicht an — bitte in Shopify ergänzen.")
            continue

        de_steuer = None
        eu_land = (sa.get("countryCodeV2") or "CH").upper()
        if eu_land in EU_MAERKTE:
            # 17.12.2026: DE (und AT/FR) nur hinter Schalter + IOSS-Konfiguration — VOR Varianten-/Frachtabfragen (kostet sonst bei jedem Lauf CJ-Punkte)
            de_steuer, grund = eu_freigabe(eu_land)
            vk_de = float(o["totalPriceSet"]["shopMoney"]["amount"])
            texte_de = [f"{li.get('title') or ''} {li.get('variantTitle') or ''}" for li in o["lineItems"]["nodes"]]
            if de_steuer is None:
                pass
            elif vk_de > DE_WERT_MAX_EUR * DE_CHF_JE_EUR:
                de_steuer, grund = None, f"Bestellwert CHF {vk_de:.2f} über EUR {DE_WERT_MAX_EUR} (IOSS gilt nicht)"
            elif versand_risiko.ist_drohne_akku(texte_de):
                de_steuer, grund = None, f"Drohne/Akkupack nach {eu_land} nicht freigegeben"
            if de_steuer is None:
                print(f"  {o['name']}: ⚠️ Lieferland {eu_land} nicht bestellt: {grund}", flush=True)
                melde(f"{o['name']}-{eu_land.lower()}", f"⚠️ Bestellung {o['name']}: {EU_MAERKTE[eu_land][1]} nicht bestellt",
                      f"{grund} — nicht an CJ geschickt; Kundin informieren oder erstatten.", mit_link=False)
                continue
        alle = o["lineItems"]["nodes"]
        # ⚠️ Es gibt CJ-SKUs OHNE das «CJ-»-Präfix im Katalog («CJLS291603531EV», Bestellung
        # #1014) — die nackte CJ-Varianten-SKU. Der Präfix-Test allein liess den Lauf sie als
        # «anderer Lieferant» überspringen, obwohl vid_fuer() genau diese Form (b) längst kann.
        ist_cj = ist_cj_sku   # 20.10.2026: modulweit, damit der Selbsttest dieselbe Prüfung ausführt wie die Bestellschleife
        items = [li for li in alle if ist_cj(li.get("sku"))]
        if not items:
            ohne = ohne_bestellweg(alle)
            if ohne:
                # 06.12.2026 (Rang 5): kein Automat zuständig → nach OHNE_WEG_MIN Minuten LAUT melden (einmal je Bestellung, Schlüssel «<nr>-ohneweg»); davor nur warten,
                # weil Printful/Fortura-Mischkörbe und frisch geänderte SKUs kurz brauchen können. Die Zeile beginnt mit «#nr:», damit die Ampel sie als Grund zeigt.
                a = alter_min(o.get("createdAt"))
                skus = ", ".join(sorted({(li.get("sku") or "").strip() or "ohne SKU" for li in ohne}))[:120]
                if a is None or a >= OHNE_WEG_MIN:
                    print(f"  {o['name']}: ⚠️ Ware ohne Bestellweg ({skus}) — von Hand bestellen oder erstatten", flush=True)
                    melde(f"{o['name']}-ohneweg", f"⚠️ Bestellung {o['name']}: kein Bestellweg",
                          f"Bezahlte Ware ({skus}) wird von keinem Automaten bestellt (nicht CJ, nicht Fortura, nicht Printful, nicht Prodigi) — bitte von Hand beim Lieferanten bestellen oder erstatten.",
                          mit_link=False)
                else:
                    print(f"  {o['name']}: ⏳ Ware ohne Bestellweg ({skus}) — meldet sich nach {OHNE_WEG_MIN:.0f} min", flush=True)
                continue
            print(f"  {o['name']}: keine CJ-Artikel (anderer Lieferant)", flush=True)
            continue
        if len(items) != len(alle):
            # Gemischte Bestellung: der Nicht-CJ-Teil muss separat beim anderen Lieferanten
            # bestellt werden. Automatisch nur den CJ-Teil anzulegen wuerde spaeter beim
            # Fulfillment eine "versendet"-Mail fuer Ware ausloesen, die nie bestellt wurde.
            fremd = [li.get("sku") for li in alle if li not in items]
            print(f"  {o['name']}: ⚠️ gemischte Bestellung (auch {fremd}) — manuell aufteilen", flush=True)
            melde(f"{o['name']}-gemischt", f"⚠️ Bestellung {o['name']}: gemischt", f"Enthält auch Nicht-CJ-Ware ({', '.join(str(x) for x in fremd)[:120]}) — bitte manuell aufteilen.")
            continue

        items, ersetzt = ersatz_anwenden(o["name"], items)
        for alt_sku, neu_sku in ersetzt:
            print(f"  {o['name']}: 🔁 Ersatz laut {ERSATZ_DATEI}: {alt_sku} → {neu_sku}", flush=True)
        produkte, ware_usd, fehler = [], 0.0, None
        for li in items:
            v, err = vid_fuer(li["sku"], li.get("variantTitle"))
            if err:
                fehler = f"{li['sku']}: {err}"; break
            produkte.append({"vid": v["vid"], "quantity": li["quantity"]})
            ware_usd += float(v.get("variantSellPrice") or 0) * li["quantity"]
            time.sleep(0.5)
        if fehler and PUNKTE_KNAPP in fehler:
            print(f"  {o['name']}: {PUNKTE_KNAPP}", flush=True)
            punkte_gesehen = True
            continue
        if fehler:
            print(f"  {o['name']}: ⚠️ {fehler}", flush=True)
            melde(f"{o['name']}-variante", f"⚠️ Bestellung {o['name']}: Variante nicht gefunden", f"{fehler[:180]}")
            continue

        land = (sa.get("countryCodeV2") or "CH").upper()
        if land in EU_MAERKTE:
            pass                                   # 17.12.2026: Freigabe schon oben geprüft (de_steuer gesetzt; DE/AT/FR)
        elif land not in LAENDER:
            print(f"  {o['name']}: ⚠️ Lieferland {land} ist nicht freigegeben", flush=True)
            melde(f"{o['name']}-land", f"⚠️ Bestellung {o['name']}: Lieferland {land}", "Nur CH und LI sind freigegeben — manuell prüfen.")
            continue
        FRACHT_KONTEXT["lx"] = o["name"]
        opts = fracht(produkte, land)
        if opts is None:
            print(f"  {o['name']}: CJ-Punkte knapp (16900500) — nächster Lauf", flush=True)
            punkte_gesehen = True
            continue
        if not opts:
            print(f"  {o['name']}: ⚠️ keine Versandoption nach {land}", flush=True)
            ln = LAENDER[land][0] if land in LAENDER else EU_MAERKTE[land][1]
            melde(f"{o['name']}-versand", f"⚠️ Bestellung {o['name']}: kein CJ-Versand nach {ln}", f"CJ bietet für diese Ware keine Versandoption nach {ln} — Kunde informieren oder erstatten.")
            continue
        vk = float(o["totalPriceSet"]["shopMoney"]["amount"])
        texte = [f"{li.get('title') or ''} {li.get('variantTitle') or ''}" for li in items]
        if de_steuer is not None:
            wahl, hinweise = waehle_versand_de(opts, ware_usd, vk, EU_MAERKTE[land][2])
            if wahl is None:
                print(f"  {o['name']}: ⚠️ {land}: {hinweise[0]} — nicht angelegt", flush=True)
                melde(f"{o['name']}-{land.lower()}-linie", f"⚠️ Bestellung {o['name']}: keine {land}-Linie", f"{hinweise[0][:160]} — nicht an CJ geschickt.", mit_link=False)
                continue
        elif versand_risiko.ist_drohne_akku(texte):
            # 16.12.2026 (LX1061/LX1064/LX1066): «CJPacket (EQ) Sensitive»/«Ordinary VIP» = equick, equick weist Drohnen ab. Nur Vorzugslinien
            # (Z → YunExpress Sensitive → YT/Yun) ohne Sperrliste dropship/_versand_sperre_drohne.txt; keine erlaubte → NICHT anlegen, CJ-Mail vorab.
            wahl, dh = versand_risiko.waehle_drohne(opts)
            if wahl is None:
                ware = next((t.strip() for t in texte if versand_risiko.ist_text(t)), "")
                print(f"  {o['name']}: ⚠️ DROHNE: keine drohnentaugliche Linie → CJ-Mail (angeboten: "
                      f"{', '.join(str(x.get('logisticName')) for x in opts)}) — nicht angelegt", flush=True)
                if not DRY:
                    versand_risiko.vorab_merken(f"LX{nr}", ware, opts, pfad=DROHNE_VORAB)
                    melde(f"{o['name']}-drohne-linie", f"⚠️ Bestellung {o['name']}: Drohne, keine sichere Linie",
                          "CJ bietet nach CH nur Linien über equick (weist Drohnen ab, vgl. LX1061). Auftrag NICHT angelegt; "
                          "die CJ-Mail «drohne_linie_vorab» liegt in der Queue (cj_nachfrage_queue.py).", mit_link=False)
                continue
            _, hinweise = waehle_versand([wahl], ware_usd, vk)      # Verlust-/Laufzeit-Hinweise wie bisher, nur für die gewählte Linie
            hinweise = dh + hinweise
        else:
            wahl, hinweise = waehle_versand(opts, ware_usd, vk)
        gesamt = ware_usd + wahl["logisticPrice"]
        marge = vk - gesamt * USD_CHF
        if de_steuer is not None:
            marge = vk / (1 + EU_MAERKTE[land][2]) - gesamt * USD_CHF      # DE/AT/FR: MWST geht an den Fiskus (IOSS)
            hinweise = hinweise + [f"{land} IOSS {de_steuer['iossType']}"]
        flag = ("  ⚠️ " + " · ".join(hinweise)) if hinweise else ""
        print(f"  {o['name']}: Ware ${ware_usd:.2f} + {wahl['logisticName']} ${wahl['logisticPrice']:.2f}"
              f" = ${gesamt:.2f} | VK CHF {vk} → Marge CHF {marge:.2f} ({wahl['logisticAging']} Tage){flag}", flush=True)
        if DRY:
            continue

        body = {
            "orderNumber": f"LX{nr}",
            "shippingZip": sa.get("zip") or "",
            "shippingCountryCode": land,
            "shippingCountry": LAENDER.get(land, DE_LAND)[0],
            "shippingProvince": sa.get("province") or LAENDER.get(land, DE_LAND)[1],
            "shippingCity": sa.get("city") or "",
            "shippingAddress": " ".join(x for x in [sa.get("address1"), sa.get("address2")] if x),
            "shippingCustomerName": sa.get("name") or "",
            "shippingPhone": tel,
            "remark": f"Shopify {o['name']}",
            "fromCountryCode": "CN",
            "logisticName": wahl["logisticName"],
            "products": produkte,
        }
        if de_steuer is not None:
            eu_name = EU_MAERKTE[land][0]
            body.update(shippingCountry=eu_name, shippingProvince=sa.get("province") or sa.get("city") or eu_name, **de_steuer)
        # 13.10.2026 (Hetzner-Plan Schritt 3): zweiter Blick auf die CJ-Liste unmittelbar vor dem Anlegen. Keine
        # Ledger-Zeile bei «bereits» — die schreibt der Rechner, der angelegt hat; der nächste Lauf prüft erneut.
        stand, grund = vor_anlage(nr)
        if stand != "frei":
            print(f"  {o['name']}: ⏭️ {grund}", flush=True)
            continue
        # 13.10.2026 (Pruefer-Befund): einmal=True — geht die Antwort verloren, wird NICHT nochmals angelegt.
        r = cj("/api2.0/v1/shopping/order/createOrderV2", body, einmal=True)
        if r.get("code") == UNKLAR:
            # Keine Ledger-Zeile: der naechste Lauf (dieser oder der andere Rechner) sieht in der CJ-Liste, ob LX<nr>
            # existiert, und schreibt dann «(bereits-bei-cj)». Bezahlt wird erst, wenn cj_zahlung_offen EINEN Auftrag zeigt.
            print(f"    ⚠️ Anlage unklar: {r.get('message')}", flush=True)
            melde(f"{o['name']}-anlage-unklar", f"⚠️ Bestellung {o['name']}: Anlage bei CJ unklar",
                  f"createOrderV2 für LX{nr} ohne lesbare Antwort — nicht bezahlen, bis cj_zahlung_offen geprüft hat "
                  f"(zeigt genau EINEN Auftrag LX{nr} unter «Zu bezahlen»). Kein zweiter Versuch, damit kein Doppel entsteht.",
                  mit_link=False, tags="warning")
            continue
        if r.get("code") != 200:
            print(f"    ❌ CJ lehnt ab: {r.get('message')}", flush=True)
            melde(f"{o['name']}-abgelehnt", f"❌ Bestellung {o['name']}: CJ lehnt ab", f"{str(r.get('message'))[:180]}")
            continue
        d = r.get("data") or {}
        cjid = d.get("orderId") or ""
        f.write(f"{o['name']}\t{cjid}\tLX{nr}\t${gesamt:.2f}\n"); f.flush()
        print(f"    ✅ angelegt LX{nr} ({cjid}) — liegt im CJ-Warenkorb, zu zahlen ${gesamt:.2f}", flush=True)
        # 13.10.2026 (Pruefer-Befund): vor dem Zahl-Push die CJ-Liste streng neu lesen. Zwei verschiedene Auftraege
        # (Staemme) fuer LX<nr> = Doppel (beide Rechner gleichzeitig) → ⛔-Warnung OHNE Zahllink statt «bezahlen».
        staemme = staemme_nach_anlage(nr, cjid)
        if staemme is not None and len(staemme) >= 2:
            print(f"    ⛔ DOPPELT bei CJ: LX{nr} hat {len(staemme)} Aufträge ({', '.join(sorted(staemme))}) — kein Zahl-Push", flush=True)
            melde(f"LX{nr}-doppelt-angelegt", f"⛔ DOPPELT bei CJ: LX{nr} — NICHTS bezahlen",
                  f"Für {o['name']} liegen {len(staemme)} Aufträge bei CJ ({', '.join(sorted(staemme))}). Nichts bezahlen, "
                  f"bis cj_zahlung_offen genau EINEN zum Bezahlen vorlegt; die anderen erst prüfen (Betrag/Artikel), dann "
                  f"in der CJ-Konsole löschen.", mit_link=False, tags="warning")
        elif cjid and auto_zahlt(gesamt, marge):
            melde(f"LX{nr}-angelegt", f"🕒 Bestellung {o['name']}: ${gesamt:.2f} wird automatisch bezahlt",
                  f"CJ-Auftrag LX{nr} ({cjid}) ist angelegt und wird aus dem CJ-Guthaben bezahlt — nichts tun. Kunde zahlte "
                  f"CHF {vk:.2f}, Marge ≈ CHF {marge:.2f}, Versand {wahl['logisticName']} ({wahl['logisticAging']} Tage).",
                  mit_link=False, prio="default")
        else:
            sd = cjid or "(SD-Nummer fehlt — erst cj_zahlung_offen prüfen)"
            melde(f"LX{nr}-angelegt", f"💳 Bestellung {o['name']} bezahlen: nur {sd} · ${gesamt:.2f}",
                  f"CJ-Auftrag LX{nr} ({sd}) liegt bezahlbereit im Warenkorb — nur {sd} bezahlen. Kunde zahlte "
                  f"CHF {vk:.2f}, Marge ≈ CHF {marge:.2f}, Versand {wahl['logisticName']} ({wahl['logisticAging']} Tage). "
                  f"Tippen → CJ → Bestellungen → LX{nr} → {sd} → Pay."
                  + (" (CJ-Liste nach der Anlage nicht lesbar — Doppel-Prüfung macht cj_zahlung_offen.)" if staemme is None else ""))
        time.sleep(1)
    f.close()
    if punkte_gesehen and not DRY and not os.environ.get("CJ_VORRANG_WIEDERHOLT"):
        vorrang_und_wiederholen()


def selbsttest_cj_einmal():
    """13.10.2026: cj() selbst, mit gefälschtem curl (subprocess) — kein Netz. «Antwort verloren» → genau 1 POST."""
    import types
    g = globals()
    alt = {k: g[k] for k in ("subprocess", "time", "takt")}
    faelle = [  # (Name, Antworten von curl der Reihe nach, einmal, soll Anzahl Aufrufe, soll code)
        ("Antwort verloren → genau 1 POST",       ["", "", "", ""],                                   True,  1, UNKLAR),
        ("Antwort unlesbar (HTML) → genau 1 POST", ["<html>502</html>", "", "", ""],                   True,  1, UNKLAR),
        ("Drossel 1600200, dann OK → 2 POSTs",     ['{"code":1600200}', '{"code":200,"data":{}}'],     True,  2, 200),
        ("Drossel 4× → abgewiesen, kein unklar",   ['{"code":1600201}'] * 4,                           True,  4, 1600201),
        ("Lesen ohne einmal: leer → 4 Versuche",   ["", "", "", ""],                                   False, 4, None),
    ]
    fehler = 0
    try:
        for name, antworten, einmal, soll_n, soll_code in faelle:
            aufrufe = []

            def run(a, **kw):
                aufrufe.append(a)
                return types.SimpleNamespace(stdout=antworten[len(aufrufe) - 1] if len(aufrufe) <= len(antworten) else "")
            g.update(subprocess=types.SimpleNamespace(run=run), time=types.SimpleNamespace(sleep=lambda s: None),
                     takt=lambda: None)
            r = cj("/api2.0/v1/shopping/order/createOrderV2", {"orderNumber": "LX9001"}, einmal=einmal)
            ok = len(aufrufe) == soll_n and r.get("code") == soll_code
            fehler += not ok
            print(f"  {'OK  ' if ok else 'FEHL'} cj(): {name}: Aufrufe={len(aufrufe)} code={r.get('code')}")
    finally:
        g.update(alt)
    return fehler


def selbsttest_punkte():
    """04.12.2026 (#1053): vid_fuer() mit gefälschtem cj() — «Insufficient API points» darf NIE als «nicht gefunden» durchgehen,
    eine echte leere Antwort aber weiterhin. Kein Netz."""
    g = globals()
    alt = g["cj"]
    leer = {"code": 16900500, "result": False, "message": "Insufficient API points. Used today: 157430, Remaining: 0, Required: 10", "data": None}
    echt_leer = {"code": 200, "result": True, "message": "Success", "data": {"variants": []}}
    ok200 = {"code": 200, "result": True, "message": "Success", "data": {}}
    faelle = [  # (Name, Antworten je Aufruf der Reihe nach, SKU, soll Fehler-Teil, soll Aufrufe)
        ("Form b: Punkte leer → PUNKTE_KNAPP", [leer], "CJNS220155703CX", PUNKTE_KNAPP, 1),
        ("Form b: echte leere Antwort bleibt «nicht gefunden»", [echt_leer], "CJNS220155703CX", "bei CJ nicht gefunden", 1),
        ("Form a: product/query leer → PUNKTE_KNAPP", [leer], "CJ-1234567890123", PUNKTE_KNAPP, 1),
        ("Form a: variant/query leer → PUNKTE_KNAPP", [ok200, leer], "CJ-1234567890123", PUNKTE_KNAPP, 2),
        ("Form a: variant/query echt leer bleibt «keine-variante»", [ok200, {"code": 200, "data": []}], "CJ-1234567890123", "keine-variante-bei-cj", 2),
    ]
    fehler = 0
    try:
        for name, antworten, sku, soll, soll_n in faelle:
            aufrufe = []

            def fake(path, body=None, einmal=False):
                aufrufe.append(path)
                return antworten[len(aufrufe) - 1] if len(aufrufe) <= len(antworten) else {"code": 200, "data": {}}
            g["cj"] = fake
            v, err = vid_fuer(sku, None)
            ok = v is None and soll in (err or "") and len(aufrufe) == soll_n
            fehler += not ok
            print(f"  {'OK  ' if ok else 'FEHL'} vid_fuer(): {name}: Fehler={str(err)[:60]!r} Aufrufe={len(aufrufe)}")
    finally:
        g["cj"] = alt
    for d, soll in ((leer, True), ({"code": "16900500"}, True), ({"code": 200, "message": "Insufficient API points left"}, True),
                    (echt_leer, False), ({}, False), (None, False)):
        ok = punkte_knapp(d) is soll
        fehler += not ok
        print(f"  {'OK  ' if ok else 'FEHL'} punkte_knapp({str(d)[:40]}) → {soll}")
    return fehler


def selbsttest():
    """13.10.2026 (Hetzner-Plan Schritt 3): main() mit gefälschtem CJ/Shopify/Push — KEIN echter Aufruf, kein Push.
    Je Fall: Rechner, Alter der Shopify-Bestellung, was die CJ-Liste beim 1./2./3. Lesen zeigt (3. = nach der Anlage),
    Antwort von createOrderV2 → angelegt ja/nein, Ledger-Zeile, Text im Log, Push (Titel-Teil, mit Zahllink ja/nein)."""
    import tempfile, io, contextlib
    g = globals()
    alt = {k: g[k] for k in ("cj", "offene_bestellungen", "vid_fuer", "fracht", "token_pruefen", "LEDGER", "DRY", "_push", "vorrang_und_wiederholen", "auto_zahlt", "server_lebt", "DROHNE_VORAB", "DE_SCHALTER", "DE_IOSS", "AT_SCHALTER", "FR_SCHALTER", "EU_IOSS")}
    jetzt = dt.datetime.now(dt.timezone.utc)
    SV, CL = "ubuntu-4gb-nbg1-1", "vm"
    EIGEN = {"orderNum": "LX9001", "cjOrderId": "SDTESTLX9001", "orderId": "SDTESTLX9001", "orderStatus": "UNPAID"}
    ANDERER = {"orderNum": "LX9001", "cjOrderId": "SDANDERS0001", "orderId": "SDANDERS0001", "orderStatus": "UNPAID"}
    TEIL2 = dict(EIGEN, cjOrderId="SDTESTLX9001-2", orderId="SDTESTLX9001-2")
    VERW = dict(ANDERER, orderStatus="TRASH")
    OK200 = None   # createOrderV2 → code 200 mit SDTEST<LX>
    ZAHL = ("bezahlen: nur SDTESTLX9001", True)
    OHNEWEG = ("kein Bestellweg", False)   # 06.12.2026: Push OHNE Zahllink; der Text muss «nicht» enthalten (siehe push_ok unten)
    STDF = [{"logisticName": "CJPacket", "logisticPrice": 6.0, "logisticAging": "6-10"}]
    DE_IOSS3 = {"iossType": 3, "iossNumber": "CJ-IOSS"}
    DE_FRACHT = [{"logisticName": "CJPacket Ordinary VIP", "logisticPrice": 6.10, "totalPostageFee": 12.33, "logisticAging": "7-12"},
                 {"logisticName": "CJPacket Ordinary I", "logisticPrice": 7.20, "totalPostageFee": 8.25, "logisticAging": "8-14"},
                 {"logisticName": "DHL Official", "logisticPrice": 3.00, "totalPostageFee": 4.00, "logisticAging": "5-8"},
                 {"logisticName": "Billig Langsam", "logisticPrice": 2.00, "totalPostageFee": 3.00, "logisticAging": "20-30"}]
    faelle = [  # (Name, Host, Alter, Liste 1, 2, 3, createOrderV2-Antwort, soll angelegt, soll Ledger, Text im Log, soll Push)
        ("frisch, Cloud wartet",            CL, 5,   [],         None,                None,              OK200, False, None, "Cloud wartet 45 min", None),
        ("30 min alt, Cloud wartet noch",   CL, 30,  [],         None,                None,              OK200, False, None, "Cloud wartet 45 min", None),
        ("alt, Cloud legt an",              CL, 50,  [],         ["LX1000"],          ["LX1000", EIGEN], OK200, True,  "SD",  "angelegt LX9001", ZAHL),
        ("AUTO: Automatik an → «wird automatisch bezahlt» ohne Zahllink", SV, 1, [], ["LX1000"], ["LX1000", EIGEN], OK200, True, "SD", "angelegt LX9001",
         ("wird automatisch bezahlt", False)),
        ("AUTO: Doppel schlägt Automatik", SV, 1, [], ["LX1000"], [EIGEN, ANDERER], OK200, True, "SD", "DOPPELT", ("DOPPELT", False)),
        ("frisch, Server legt sofort an",   SV, 1,   [],         ["LX1000"],          ["LX1000", EIGEN], OK200, True,  "SD",  "angelegt LX9001", ZAHL),
        ("LX schon bei CJ (Laufbeginn)",    CL, 50,  ["LX9001"], None,                None,              OK200, False, None, "Ledger-Zeile kommt", None),
        ("LX schon bei CJ, Server",         SV, 1,   ["LX9001"], None,                None,              OK200, False, "(bereits-bei-cj)", "kein Doppel", None),
        ("LX bei CJ seit > 90 min, Cloud",  CL, 120, ["LX9001"], None,                None,              OK200, False, "(bereits-bei-cj)", "kein Doppel", None),
        ("LX taucht vor Anlage auf",        CL, 50,  [],         ["LX1000", "LX9001"], None,             OK200, False, None, "anderer Rechner war schneller", None),
        ("CJ-Liste vor Anlage unlesbar",    CL, 50,  [],         "FEHLER",            None,              OK200, False, None, "nicht lesbar", None),
        ("2. Lesen leer (code 200) → nicht anlegen", CL, 50, [], [],                  None,              OK200, False, None, "nicht lesbar", None),
        ("Antwort verloren → unklar, kein Ledger", SV, 1, [],    ["LX1000"],          None,              "UNKLAR", True, None, "Anlage unklar",
         ("Anlage bei CJ unklar", False)),
        ("Doppel nach Anlage → ⛔ ohne Link", SV, 1, [],         ["LX1000"],          [EIGEN, ANDERER],  OK200, True,  "SD",  "DOPPELT bei CJ",
         ("DOPPELT bei CJ: LX9001", False)),
        ("CJ-Teilung SD…-2 ist kein Doppel", SV, 1, [],          ["LX1000"],          [EIGEN, TEIL2],    OK200, True,  "SD",  "angelegt LX9001", ZAHL),
        ("verworfener Zweitauftrag zählt nicht", SV, 1, [],      ["LX1000"],          [EIGEN, VERW],     OK200, True,  "SD",  "angelegt LX9001", ZAHL),
        ("Liste hinkt nach (eigener fehlt)", SV, 1, [],          ["LX1000"],          ["LX1000"],        OK200, True,  "SD",  "angelegt LX9001", ZAHL),
        ("Liste nach Anlage unlesbar → Zahl-Push mit SD", SV, 1, [], ["LX1000"],      "FEHLER",          OK200, True,  "SD",  "angelegt LX9001", ZAHL),
        # 20.10.2026: nackte CJ-SKUs mit Optionsanhang / langem Buchstabenstamm (3'466 Varianten) wurden als «anderer Lieferant» übersprungen
        ("nackte SKU mit Anhang «CJYDQXHB00011-BROWN-39»", SV, 1, [], ["LX1000"], ["LX1000", EIGEN], OK200, True, "SD", "angelegt LX9001", ZAHL,
         "CJYDQXHB00011-BROWN-39"),
        ("nackter Stamm «CJJJJTJT22925»", SV, 1, [], ["LX1000"], ["LX1000", EIGEN], OK200, True, "SD", "angelegt LX9001", ZAHL, "CJJJJTJT22925"),
        ("Leerzeichen im Anhang «CJBJPFMZ00313-S0482A813 STYLE-Q10PCS»", SV, 1, [], ["LX1000"], ["LX1000", EIGEN], OK200, True, "SD", "angelegt LX9001",
         ZAHL, "CJBJPFMZ00313-S0482A813 STYLE-Q10PCS"),
        ("Fremd-SKU «fortura-1234» bleibt «anderer Lieferant»", SV, 1, [], None, None, OK200, False, None, "keine CJ-Artikel (anderer Lieferant)", None,
         "fortura-1234"),
        # 06.12.2026 (Lieferanten-Plan Rang 5): Leerzeichen-Form der beworbenen Leckmatte → wird als CJ bestellt, nicht still übersprungen
        ("Leerzeichen-Form «CJY 104734501AZ» (Leckmatte) ist CJ → angelegt", SV, 1, [], ["LX1000"], ["LX1000", EIGEN], OK200, True, "SD", "angelegt LX9001", ZAHL,
         "CJY 104734501AZ"),
        # 06.12.2026 (Rang 5): bezahlte Ware OHNE Automaten wurde still übersprungen → jetzt nach 45 min EINE Meldung (ohne Zahllink), davor nur «wartet»
        ("Rang 5: «SET-AURA-3» ohne Automaten, 50 min alt → genau 1 Meldung, nichts angelegt", SV, 50, [], None, None, OK200, False, None,
         "Ware ohne Bestellweg (SET-AURA-3)", OHNEWEG, "SET-AURA-3", None, False, STDF, False, {}),
        ("Rang 5: dieselbe Ware erst 10 min alt → still, nur «meldet sich nach 45 min»", SV, 10, [], None, None, OK200, False, None,
         "meldet sich nach 45 min", None, "SET-AURA-3", None, False, STDF, False, {}),
        ("Rang 5: createdAt unlesbar → sofort gemeldet (ein unlesbares Alter ist kein Grund zu schweigen)", SV, None, [], None, None, OK200, False, None,
         "Ware ohne Bestellweg (SET-AURA-3)", OHNEWEG, "SET-AURA-3", None, False, STDF, False, {}),
        ("Rang 5: SKU leer → als «ohne SKU» gemeldet", SV, 50, [], None, None, OK200, False, None,
         "Ware ohne Bestellweg (ohne SKU)", OHNEWEG, "", None, False, STDF, False, {}),
        ("Rang 5: Fortura + SET-AURA-3 → gemeldet wird NUR das SET", SV, 50, [], None, None, OK200, False, None,
         "Ware ohne Bestellweg (SET-AURA-3)", OHNEWEG, ["fortura-1234", "SET-AURA-3"], None, False, STDF, False, {}),
        ("Rang 5: Printful «5599797_4012» bleibt still (eigener Weg)", SV, 50, [], None, None, OK200, False, None,
         "keine CJ-Artikel (anderer Lieferant)", None, "5599797_4012", None, False, STDF, False, {}),
        ("Rang 5: Editor-Ware «9000001_10163» bleibt still (eigener Weg)", SV, 50, [], None, None, OK200, False, None,
         "keine CJ-Artikel (anderer Lieferant)", None, "9000001_10163", None, False, STDF, False, {}),
        ("Rang 5: Prodigi «GLOBAL-FAP-A4» bleibt still (eigener Weg)", SV, 50, [], None, None, OK200, False, None,
         "keine CJ-Artikel (anderer Lieferant)", None, "GLOBAL-FAP-A4", None, False, STDF, False, {}),
        ("Rang 5: Ware ohne Versand (requiresShipping=false) bleibt still", SV, 50, [], None, None, OK200, False, None,
         "keine CJ-Artikel (anderer Lieferant)", None, "GIFT-25", None, False, STDF, False, {"requiresShipping": False}),
        ("Rang 5: Geschenkgutschein (isGiftCard) bleibt still", SV, 50, [], None, None, OK200, False, None,
         "keine CJ-Artikel (anderer Lieferant)", None, "GIFT-50", None, False, STDF, False, {"isGiftCard": True}),
        # 04.12.2026 (#1053): Punkte-Topf leer bei der Variantensuche → nichts anlegen, NICHT «Variante nicht gefunden» melden (kein Push)
        ("CJ-Punkte knapp bei der Variantensuche → still auf den nächsten Lauf, Bestell-Vorrang EINMAL", SV, 1, [], None, None, OK200, False, None,
         "CJ-Punkte knapp (16900500)", None, "CJNS220155703CX", (None, PUNKTE_KNAPP), True),
        ("CJ-Punkte knapp bei der Fracht → Bestell-Vorrang EINMAL", SV, 1, [], None, None, OK200, False, None,
         "CJ-Punkte knapp (16900500)", None, "CJ-1234567890123", None, True, None),
        ("Punkte knapp, aber Wiederholungslauf (CJ_VORRANG_WIEDERHOLT) → KEIN Vorrang (keine Schleife)", SV, 1, [], None, None, OK200, False, None,
         "CJ-Punkte knapp (16900500)", None, "CJ-1234567890123", None, False, None, True),
        # 08.12.2026 (#1057): kein Server-Commit im Fenster → die Cloud legt eine FRISCHE Bestellung sofort an (vorher: 13 min bis zum Push)
        ("Server TOT: 1 min alte Bestellung → die Cloud legt sofort an", CL, 1, [], ["LX1000"], ["LX1000", EIGEN], OK200, True, "SD",
         f"Server seit {SERVER_LEBT_STUNDEN:.0f} h ohne Commit — legt sofort an", ZAHL, "CJ-1234567890123", None, False, STDF, False, {}, False),
        ("Server TOT, createdAt unlesbar → die Cloud legt trotzdem an (kein Warten auf einen toten Rechner)", CL, None, [], ["LX1000"], ["LX1000", EIGEN], OK200,
         True, "SD", "angelegt LX9001", ZAHL, "CJ-1234567890123", None, False, STDF, False, {}, False),
        ("Server TOT, aber LX liegt schon bei CJ (zweiter Blick bleibt) → kein Doppel", CL, 1, ["LX9001"], None, None, OK200, False, None,
         "Ledger-Zeile kommt", None, "CJ-1234567890123", None, False, STDF, False, {}, False),
        ("Server TOT, LX taucht vor der Anlage auf (zweiter Blick bleibt) → nicht anlegen", CL, 1, [], ["LX1000", "LX9001"], None, OK200, False, None,
         "anderer Rechner war schneller", None, "CJ-1234567890123", None, False, STDF, False, {}, False),
        ("Server LEBT: 1 min alte Bestellung → die Cloud wartet weiter (wie bisher)", CL, 1, [], None, None, OK200, False, None,
         "Cloud wartet 45 min", None, "CJ-1234567890123", None, False, STDF, False, {}, True),
        # 16.12.2026 (LX1061/LX1064/LX1066): Drohne/Akkupack nie über equick — Optionen GEMESSEN (versand_risiko.M22/F8/KLEIN)
        ("Drohne M22: nur Vorzugslinie → YunExpress Sensitive statt EQ Sensitive 14.65", SV, 1, [], ["LX1000"], ["LX1000", EIGEN], OK200, True, "SD",
         "+ YunExpress Sensitive $16.47", ZAHL, "CJ-1234567890123", None, False, versand_risiko.M22, False, {}, True,
         "M22 Drohne mit 4K- oder 6K-Kamera und bürstenlosem Motor"),
        ("Drohne F8: YunExpress Sensitive 26.04 (nicht CJPacket Sensitive 24.45)", SV, 1, [], ["LX1000"], ["LX1000", EIGEN], OK200, True, "SD",
         "+ YunExpress Sensitive $26.04", ZAHL, "CJ-1234567890123", None, False, versand_risiko.F8, False, {}, True,
         "8K Drohne für Profi-Aufnahmen F8"),
        ("Drohne, nur equick/Ordinary angeboten → NICHT angelegt, CJ-Mail vorab, Push ohne Link", SV, 1, [], None, None, OK200, False, None,
         "DROHNE: keine drohnentaugliche Linie → CJ-Mail", ("Drohne, keine sichere Linie", False), "CJ-1234567890123", None, False,
         versand_risiko.NUR_ORD_EQ, False, {}, True, "M22 Drohne", True),
        ("Kinderuhr (keine Risikoklasse): billigste Linie wie bisher (CJPacket YT Ordinary 7.86)", SV, 1, [], ["LX1000"], ["LX1000", EIGEN], OK200, True, "SD",
         "+ CJPacket YT Ordinary $7.86", ZAHL, "CJ-1234567890123", None, False, versand_risiko.KLEIN, False, {}, True,
         "Kinder-Telefonuhr mit vielen Sprachen"),
        ("Powerbank: YunExpress Sensitive 9.03 statt YT Ordinary 7.86", SV, 1, [], ["LX1000"], ["LX1000", EIGEN], OK200, True, "SD",
         "+ YunExpress Sensitive $9.03", ZAHL, "CJ-1234567890123", None, False, versand_risiko.KLEIN, False, {}, True,
         "Powerbank 20000 mAh"),
        # 17.12.2026 (DE-Test vorbereitet): DE nur mit Schalter + IOSS; Linie nach totalPostageFee (Gegenprobe Kleid: VIP 12.33 vs. Ordinary I 8.25)
        ("DE ohne Schalter → nicht an CJ, Meldung ohne Link", SV, 1, [], None, None, OK200, False, None,
         "Lieferland DE nicht bestellt: DE-Test nicht freigegeben", ("Deutschland nicht bestellt", False), "CJ-1234567890123", None, False,
         DE_FRACHT, False, {}, True, "T", False, "DE", {"schalter": False, "ioss": DE_IOSS3}),
        ("DE mit Schalter, IOSS-Datei fehlt → nicht an CJ", SV, 1, [], None, None, OK200, False, None,
         "_markt_de_ioss.json fehlt", ("Deutschland nicht bestellt", False), "CJ-1234567890123", None, False,
         DE_FRACHT, False, {}, True, "T", False, "DE", {"schalter": True, "ioss": None}),
        ("DE mit Schalter, iossType 1 (Kundin zahlt an der Tür) → nicht an CJ", SV, 1, [], None, None, OK200, False, None,
         "IOSS-Konfiguration ungültig", ("Deutschland nicht bestellt", False), "CJ-1234567890123", None, False,
         DE_FRACHT, False, {}, True, "T", False, "DE", {"schalter": True, "ioss": {"iossType": 1, "iossNumber": ""}}),
        ("DE frei: Ordinary I (total 8.25) statt VIP (logistic 6.10, total 12.33), DHL Official gesperrt, 30-Tage-Linie raus", SV, 1, [],
         ["LX1000"], ["LX1000", EIGEN], OK200, True, "SD", "+ CJPacket Ordinary I $8.25", ZAHL, "CJ-1234567890123", None, False,
         DE_FRACHT, False, {}, True, "T", False, "DE", {"schalter": True, "ioss": DE_IOSS3}),
        ("DE frei, Bestellwert über EUR 150 → nicht an CJ", SV, 1, [], None, None, OK200, False, None,
         "über EUR 150", ("Deutschland nicht bestellt", False), "CJ-1234567890123", None, False,
         DE_FRACHT, False, {}, True, "T", False, "DE", {"schalter": True, "ioss": DE_IOSS3}, "149.90"),
        ("DE frei, Drohne → nicht an CJ", SV, 1, [], None, None, OK200, False, None,
         "Drohne/Akkupack nach DE nicht freigegeben", ("Deutschland nicht bestellt", False), "CJ-1234567890123", None, False,
         DE_FRACHT, False, {}, True, "M22 Drohne", False, "DE", {"schalter": True, "ioss": DE_IOSS3}),
        ("DE frei, nur Linien > 25 Tage → nicht an CJ", SV, 1, [], ["LX1000"], None, OK200, False, None,
         "keine Linie ≤ 25 Tage", ("keine DE-Linie", False), "CJ-1234567890123", None, False,
         [{"logisticName": "CJPacket Ordinary", "logisticPrice": 5.0, "totalPostageFee": 8.0, "logisticAging": "20-30"}],
         False, {}, True, "T", False, "DE", {"schalter": True, "ioss": DE_IOSS3}),
        # 17.12.2026 (Betreiber «deutschland österreich frankreich»): AT/FR hinter denselben Toren, je eigener Schalter, gemeinsame IOSS
        ("AT ohne eigenen Schalter (DE-Schalter da) → nicht an CJ, Meldung ohne Link", SV, 1, [], None, None, OK200, False, None,
         "Lieferland AT nicht bestellt: AT-Markt nicht freigegeben (", ("Österreich nicht bestellt", False), "CJ-1234567890123", None, False,
         DE_FRACHT, False, {}, True, "T", False, "AT", {"schalter": False, "ioss": DE_IOSS3, "de_schalter": True}),
        ("AT frei, IOSS nur in der DE-Datei (Rückfall) → Ordinary I, Austria + IOSS 3, Marge ÷ 1.20", SV, 1, [],
         ["LX1000"], ["LX1000", EIGEN], OK200, True, "SD", f"+ CJPacket Ordinary I $8.25 = $13.25 | VK CHF 40.0 → Marge CHF {40 / 1.20 - 13.25 * USD_CHF:.2f}",
         ZAHL, "CJ-1234567890123", None, False, DE_FRACHT, False, {}, True, "T", False, "AT", {"schalter": True, "ioss": DE_IOSS3}),
        ("FR frei, gemeinsame EU-IOSS (IM-Nummer) → France + iossType 2, Marge ÷ 1.20", SV, 1, [],
         ["LX1000"], ["LX1000", EIGEN], OK200, True, "SD", f"Marge CHF {40 / 1.20 - 13.25 * USD_CHF:.2f}", ZAHL, "CJ-1234567890123", None, False,
         DE_FRACHT, False, {}, True, "T", False, "FR", {"schalter": True, "ioss": None, "eu_ioss": {"iossType": 2, "iossNumber": "IM2500000001"}}),
        ("FR frei, EU-IOSS ungültig (DE-Datei gültig) → EU-Datei gilt, nicht an CJ", SV, 1, [], None, None, OK200, False, None,
         "IOSS-Konfiguration ungültig", ("Frankreich nicht bestellt", False), "CJ-1234567890123", None, False,
         DE_FRACHT, False, {}, True, "T", False, "FR", {"schalter": True, "ioss": DE_IOSS3, "eu_ioss": {"iossType": 1, "iossNumber": ""}}),
        ("FR frei, Bestellwert über EUR 150 → nicht an CJ", SV, 1, [], None, None, OK200, False, None,
         "über EUR 150", ("Frankreich nicht bestellt", False), "CJ-1234567890123", None, False,
         DE_FRACHT, False, {}, True, "T", False, "FR", {"schalter": True, "ioss": DE_IOSS3}, "149.90"),
        ("AT frei, Drohne → nicht an CJ", SV, 1, [], None, None, OK200, False, None,
         "Drohne/Akkupack nach AT nicht freigegeben", ("Österreich nicht bestellt", False), "CJ-1234567890123", None, False,
         DE_FRACHT, False, {}, True, "M22 Drohne", False, "AT", {"schalter": True, "ioss": DE_IOSS3}),
        ("FR frei, nur Linien > 25 Tage → nicht an CJ", SV, 1, [], ["LX1000"], None, OK200, False, None,
         "keine Linie ≤ 25 Tage", ("keine FR-Linie", False), "CJ-1234567890123", None, False,
         [{"logisticName": "CJPacket Ordinary", "logisticPrice": 5.0, "totalPostageFee": 8.0, "logisticAging": "20-30"}],
         False, {}, True, "T", False, "FR", {"schalter": True, "ioss": DE_IOSS3}),
        ("IT (kein Markt) bleibt beim alten Tor", SV, 1, [], None, None, OK200, False, None,
         "Lieferland IT ist nicht freigegeben", ("Lieferland IT", True), "CJ-1234567890123", None, False,
         STDF, False, {}, True, "T", False, "IT", {"schalter": True, "ioss": DE_IOSS3}),
    ]
    fehler = selbsttest_cj_einmal() + selbsttest_punkte()
    # 06.12.2026 (Rang 5): jede Bedingung von ohne_bestellweg() einzeln — die Bestellfälle unten fangen nur Körbe OHNE CJ-Position, die CJ-Bedingung braucht diesen Direktaufruf
    pos = [{"sku": "CJYD225829901AZ"}, {"sku": "CJY 104734501AZ"}, {"sku": "fortura-1"}, {"sku": "5599797_4012"}, {"sku": "GLOBAL-FAP-A4"},
           {"sku": "GIFT-25", "requiresShipping": False}, {"sku": "GIFT-50", "isGiftCard": True}, {"sku": "SET-AURA-3"}, {"sku": ""}, {"sku": None}, {"title": "ohne Schlüssel"}]
    soll_ohne = ["SET-AURA-3", "", None, None]
    ist_ohne = [li.get("sku") for li in ohne_bestellweg(pos)]
    ok_ohne = ist_ohne == soll_ohne
    fehler += not ok_ohne
    print(f"  {'OK  ' if ok_ohne else 'FEHL'} ohne_bestellweg(): nur SET-AURA-3, leere und fehlende SKU bleiben übrig → {ist_ohne}")
    # 06.12.2026 (Rang 5): die Bestell-Abfrage MUSS requiresShipping + isGiftCard liefern — fehlen sie, gälte jeder Gutschein als «ohne Bestellweg» (die Fälle unten füttern die Felder von Hand)
    erfasst = []
    g["gql"], alt_gql = (lambda q, v=None: erfasst.append(q) or {"data": {"orders": {"nodes": []}}}), g["gql"]
    try:
        alt["offene_bestellungen"]()
    finally:
        g["gql"] = alt_gql
    ok_q = len(erfasst) == 1 and "requiresShipping" in erfasst[0] and "isGiftCard" in erfasst[0]
    fehler += not ok_q
    print(f"  {'OK  ' if ok_q else 'FEHL'} offene_bestellungen(): Abfrage nennt requiresShipping und isGiftCard")
    # 08.12.2026: server_lebt() einzeln — jeder Zweig mit eigenem Fall; «False» nur mit Beleg
    def _wirft(_h):
        raise RuntimeError("git kaputt")
    for name, argumente, soll in (
            ("nur Cloud-Autoren im Fenster → Server tot", dict(autoren=lambda h: ["Claude", "luxe-keepalive", "claude"]), False),
            ("leeres Fenster → Server tot", dict(autoren=lambda h: []), False),
            ("luxe-waechter im Fenster → lebt", dict(autoren=lambda h: ["Claude", "luxe-waechter"]), True),
            ("luxe-agent im Fenster → lebt", dict(autoren=lambda h: ["luxe-agent"]), True),
            ("Schreibweise «Luxe-Waechter » → lebt", dict(autoren=lambda h: [" Luxe-Waechter "]), True),
            ("Betreiber-Commits zählen NICHT als Server", dict(autoren=lambda h: ["alleng chour", "allengchour-glitch", "GitHub"]), False),
            ("git wirft → im Zweifel lebt (wie bisher warten)", dict(autoren=_wirft), True)):
        ist = server_lebt(**argumente)
        ok = ist is soll
        fehler += not ok
        print(f"  {'OK  ' if ok else 'FEHL'} server_lebt(): {name} → {ist}")
    os.environ["SERVER_LEBT"] = "1"
    try:
        ok = server_lebt(autoren=lambda h: []) is True
    finally:
        os.environ.pop("SERVER_LEBT", None)
    fehler += not ok
    print(f"  {'OK  ' if ok else 'FEHL'} server_lebt(): SERVER_LEBT=1 erzwingt «lebt»")
    gesehen_h = []
    server_lebt(autoren=lambda h: gesehen_h.append(h) or [])
    ok = gesehen_h == [SERVER_LEBT_STUNDEN]
    fehler += not ok
    print(f"  {'OK  ' if ok else 'FEHL'} server_lebt(): Fenster = SERVER_LEBT_STUNDEN ({SERVER_LEBT_STUNDEN:.0f} h) → {gesehen_h}")
    # _grenzen_ok(): Fenster 6 h, Marge 1 h → Grenze muss älter als 7 h sein
    jt = 1_800_000_000
    for name, zeiten, soll in (("Grenze 30 min alt (im Fenster)", [jt - 1800], False), ("Grenze 6,5 h alt (Fenster + 0,5 h) → Marge verletzt", [jt - int(6.5 * 3600)], False),
                               ("Grenze genau 7 h alt → gerade noch lückenlos", [jt - 7 * 3600], True), ("Grenze 8 h alt", [jt - 8 * 3600], True),
                               ("mehrere Grenzen: eine davon im Fenster → False", [jt - 40 * 3600, jt - 2 * 3600], False),
                               ("mehrere Grenzen, alle alt → True", [jt - 40 * 3600, jt - 9 * 3600], True),
                               ("leere Liste → nicht belegbar", [], False), ("501 Grenzen → nicht belegbar", [jt - 99 * 3600] * 501, False)):
        ist = _grenzen_ok(zeiten, 6, jetzt=jt)
        ok = ist is soll
        fehler += not ok
        print(f"  {'OK  ' if ok else 'FEHL'} _grenzen_ok(): {name} → {ist}")
    # echte git-Abfrage auf diesem Klon: darf nicht abstürzen, liefert ein bool
    ok = isinstance(server_lebt(), bool)
    fehler += not ok
    print(f"  {'OK  ' if ok else 'FEHL'} server_lebt(): echte Abfrage liefert bool")
    # _git_autoren gegen ein ECHTES Wegwerf-Repo: das Zeitfenster zählt (alter Server-Commit fällt heraus), ein flacher Klon wirft
    import shutil
    wd = tempfile.mkdtemp(prefix="srvlebt_")
    try:
        def gt(*a, cwd=None, env=None):
            return subprocess.run(["git", *a], cwd=cwd or wd + "/voll", capture_output=True, text=True, check=True, env=dict(os.environ, **(env or {})))
        os.makedirs(wd + "/voll")
        gt("init", "-q")
        for datei, name, alter_h in (("r", "Wurzel", 200), ("a", "luxe-waechter", 72), ("b", "Claude", 0)):
            open(wd + "/voll/" + datei, "w").write(datei)
            gt("add", datei)
            t = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=alter_h)).strftime("%Y-%m-%dT%H:%M:%S+00:00")
            gt("-c", "user.name=" + name, "-c", "user.email=x@x.x", "commit", "-q", "-m", datei, "--date", t,
               env={"GIT_COMMITTER_DATE": t})
        alt_wurzel = g["REPO_WURZEL"]
        g["REPO_WURZEL"] = wd + "/voll"
        try:
            namen = _git_autoren(12)
            ok = namen == ["Claude"] and server_lebt() is False
            fehler += not ok
            print(f"  {'OK  ' if ok else 'FEHL'} _git_autoren(): 72 h alter luxe-waechter-Commit liegt ausserhalb des 12-h-Fensters → {namen}, server_lebt()=False")
            namen72 = _git_autoren(96)
            ok = sorted(namen72) == ["Claude", "luxe-waechter"]
            fehler += not ok
            print(f"  {'OK  ' if ok else 'FEHL'} _git_autoren(): im 96-h-Fenster steht er drin → {sorted(namen72)}")
            subprocess.run(["git", "clone", "-q", "--depth", "1", "file://" + wd + "/voll", wd + "/flach"], capture_output=True, check=True)
            g["REPO_WURZEL"] = wd + "/flach"
            try:
                _git_autoren(12)
                ok = False
            except RuntimeError:
                ok = server_lebt() is True      # Grenze (jüngster Commit) im Fenster → Beleg fehlt → «lebt» (warten wie bisher)
            fehler += not ok
            print(f"  {'OK  ' if ok else 'FEHL'} _git_autoren(): flacher Klon, Grenze im Fenster → wirft → server_lebt()=True")
            # Commit c «jetzt» + Klon mit Tiefe 3 (c, b, a): Grenze = a, 72 h alt (ausserhalb Fenster + 1 h) → Fenster vollständig → kein Server-Commit → False
            open(wd + "/voll/c", "w").write("c")
            gt("add", "c")
            t = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")
            gt("-c", "user.name=Claude", "-c", "user.email=x@x.x", "commit", "-q", "-m", "c", "--date", t, env={"GIT_COMMITTER_DATE": t})
            subprocess.run(["git", "clone", "-q", "--depth", "3", "file://" + wd + "/voll", wd + "/flach2"], capture_output=True, check=True)
            g["REPO_WURZEL"] = wd + "/flach2"
            namen2 = _git_autoren(12)
            ok = sorted(set(namen2)) == ["Claude"] and server_lebt() is False
            fehler += not ok
            print(f"  {'OK  ' if ok else 'FEHL'} _git_autoren(): flacher Klon mit alter Grenze (72 h) → Fenster vollständig → {sorted(set(namen2))}, server_lebt()=False")
            # …und ein neuer Server-Commit d in der flachen Spitze (Tiefe 4: d, c, b, a; Grenze a 72 h alt) zählt als lebendig
            open(wd + "/voll/d", "w").write("d")
            gt("add", "d")
            gt("-c", "user.name=luxe-waechter", "-c", "user.email=x@x.x", "commit", "-q", "-m", "d", "--date", t, env={"GIT_COMMITTER_DATE": t})
            subprocess.run(["git", "clone", "-q", "--depth", "4", "file://" + wd + "/voll", wd + "/flach3"], capture_output=True, check=True)
            g["REPO_WURZEL"] = wd + "/flach3"
            namen3 = _git_autoren(12)
            ok = "luxe-waechter" in namen3 and server_lebt() is True
            fehler += not ok
            print(f"  {'OK  ' if ok else 'FEHL'} server_lebt(): flacher Klon (Grenze 72 h alt) + neuer luxe-waechter-Commit → {sorted(set(namen3))}, True")
            g["REPO_WURZEL"] = wd + "/nichtda"
            ok = server_lebt() is True          # kein Repo → git-Fehler → «lebt»
            fehler += not ok
            print(f"  {'OK  ' if ok else 'FEHL'} server_lebt(): kein Repo am Pfad → True (im Zweifel warten)")
        finally:
            g["REPO_WURZEL"] = alt_wurzel
    finally:
        shutil.rmtree(wd, ignore_errors=True)
    # 20.10.2026: Zeichensatz/Länge der variantSku (Form b)
    for sku, soll in (("CJYDQXHB00011-BROWN-39", True), ("CJBJPFMZ00313-S0482A813 STYLE-Q10PCS", True), ("CJJZGJSD00802-7.5X7.5CM-Q4PCS", True),
                      ("CJ" + "X" * 70, True), ("CJ" + "X" * 90, False), ("CJ;DROP", False), ("CJ/../x", False), ("ab", False)):
        ok = bool(SKU_FORM_B.fullmatch(sku)) is soll
        fehler += not ok
        print(f"  {'OK  ' if ok else 'FEHL'} variantSku-Zeichensatz {sku[:40]!r} → {soll}")
    try:
        for fall in faelle:
            name, host, alter, liste1, liste2, liste3, antwort, soll_an, soll_ledger, soll_text, soll_push = fall[:11]
            fall_sku = fall[11] if len(fall) > 11 else "CJ-1234567890123"
            fall_vid = fall[12] if len(fall) > 12 and fall[12] is not None else ({"vid": "V1", "variantSellPrice": 5}, None)
            fall_vorrang = fall[13] if len(fall) > 13 else False
            fall_fracht = fall[14] if len(fall) > 14 else [{"logisticName": "CJPacket", "logisticPrice": 6.0, "logisticAging": "6-10"}]
            fall_wiederholt = fall[15] if len(fall) > 15 else False
            fall_li = fall[16] if len(fall) > 16 else {}                      # 06.12.2026 (Rang 5): zusätzliche Positionsfelder (requiresShipping, isGiftCard)
            fall_server_lebt = fall[17] if len(fall) > 17 else True           # 08.12.2026: Vorgabe «Server lebt» → die Cloud wartet wie in allen älteren Fällen
            fall_titel = fall[18] if len(fall) > 18 else "T"                   # 16.12.2026: Titel der Position (Drohnen-Linie)
            fall_vorab = fall[19] if len(fall) > 19 else False               # 16.12.2026: Vorab-Fall für die CJ-Mail erwartet
            fall_land = fall[20] if len(fall) > 20 else "CH"                  # 17.12.2026: Lieferland (DE-Test)
            fall_de = fall[21] if len(fall) > 21 else {"schalter": False, "ioss": None}   # DE-Schalter + IOSS-Datei (Vorgabe: beides fehlt)
            fall_vk = fall[22] if len(fall) > 22 else "40.00"
            bodies = []
            fall_skus = list(fall_sku) if isinstance(fall_sku, (list, tuple)) else [fall_sku]   # … und Körbe mit mehreren Positionen
            vorrang_aufrufe = []
            lesungen, angelegt, pushes = [liste1, liste2, liste3], [], []

            def fake_cj(path, body=None, einmal=False):
                if "shopping/order/list" in path:
                    l = lesungen.pop(0) if lesungen else None
                    if l is None:
                        raise AssertionError("CJ-Liste öfter gelesen als erwartet")
                    if l == "FEHLER":
                        return {"code": 1600100, "message": "Testausfall"}
                    return {"code": 200, "data": {"list": [x if isinstance(x, dict) else {"orderNum": x, "cjOrderId": "SDX" + x}
                                                           for x in l]}}
                if "createOrderV2" in path:
                    if not einmal:
                        raise AssertionError("createOrderV2 ohne einmal=True")
                    angelegt.append(body["orderNumber"])
                    bodies.append(dict(body))
                    if antwort == "UNKLAR":
                        return {"code": UNKLAR, "message": "Testausfall: Antwort verloren"}
                    return {"code": 200, "data": {"orderId": "SDTEST" + body["orderNumber"]}}
                raise AssertionError("unerwarteter CJ-Aufruf im Selbsttest: " + path)

            created = None if alter is None else (jetzt - dt.timedelta(minutes=alter)).strftime("%Y-%m-%dT%H:%M:%SZ")   # alter=None: createdAt fehlt (Rang 5)
            bestellung = {"name": "#9001", "createdAt": created, "totalPriceSet": {"shopMoney": {"amount": fall_vk}},
                          "shippingAddress": {"name": "Test", "address1": "Weg 1", "city": "Bern", "zip": "3000",
                                              "countryCodeV2": fall_land, "phone": "+41 79 000 00 00"},
                          "customer": {}, "lineItems": {"nodes": [dict({"title": fall_titel, "quantity": 1, "sku": sk, "variantTitle": None}, **fall_li)
                                                                   for sk in fall_skus]}}
            ledger = tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt"); ledger.close()
            vorab_pfad = ledger.name + ".vorab.jsonl"
            de_schalter, de_ioss = ledger.name + ".de_aktiv.txt", ledger.name + "._markt_de_ioss.json"
            # 17.12.2026: «schalter» gilt für das Lieferland, wenn es ein EU-Markt ist (sonst DE); «de_schalter» zusätzlich DE; «eu_ioss» = gemeinsame Datei
            schalter_pfade = {"DE": de_schalter, "AT": ledger.name + ".at_aktiv.txt", "FR": ledger.name + ".fr_aktiv.txt"}
            eu_ioss = ledger.name + "._markt_eu_ioss.json"
            if fall_de["schalter"]:
                open(schalter_pfade[fall_land if fall_land in EU_MAERKTE else "DE"], "w").write("test\n")
            if fall_de.get("de_schalter"):
                open(de_schalter, "w").write("test\n")
            if fall_de["ioss"] is not None:
                json.dump(fall_de["ioss"], open(de_ioss, "w"))
            if fall_de.get("eu_ioss") is not None:
                json.dump(fall_de["eu_ioss"], open(eu_ioss, "w"))
            g.update(cj=fake_cj, offene_bestellungen=lambda: [bestellung], token_pruefen=lambda: True,
                     vid_fuer=lambda sku, vt, _v=fall_vid: _v,
                     fracht=lambda p, land="CH", _f=fall_fracht: _f,
                     vorrang_und_wiederholen=lambda: vorrang_aufrufe.append(1) or True,
                     server_lebt=lambda _l=fall_server_lebt: _l,
                     auto_zahlt=lambda b, marge, _a=name.startswith("AUTO"): _a and b == 11.0 and marge > 0,
                     LEDGER=ledger.name, DRY=False, DROHNE_VORAB=vorab_pfad, DE_SCHALTER=de_schalter, DE_IOSS=de_ioss,
                     AT_SCHALTER=schalter_pfade["AT"], FR_SCHALTER=schalter_pfade["FR"], EU_IOSS=eu_ioss,
                     _push=lambda schl, titel, text, klick=None, **kw: pushes.append((titel, text, klick)))
            log = io.StringIO()
            if fall_wiederholt:
                os.environ["CJ_VORRANG_WIEDERHOLT"] = "1"
            try:
                with contextlib.redirect_stdout(log):
                    main(host=host)
            except Exception as ex:          # z. B. CJ-Liste öfter gelesen als erwartet → Fall gilt als FEHL
                log.write(f"\nAUSNAHME {type(ex).__name__}: {ex}")
                angelegt.append("AUSNAHME")
            os.environ.pop("CJ_VORRANG_WIEDERHOLT", None)
            zeilen = open(ledger.name).read().splitlines()
            os.unlink(ledger.name)
            for _p in (*schalter_pfade.values(), de_ioss, eu_ioss):
                if os.path.exists(_p):
                    os.unlink(_p)
            # DE/AT/FR angelegt → Body trägt Germany/Austria/France (fest erwartet, nicht aus EU_MAERKTE: Prüfer 17.12.) + IOSS aus der geltenden Datei; CH/LI/sonst → OHNE iossType (CH bitgenau)
            soll_ioss = (fall_de["ioss"] if fall_land == "DE" else (fall_de.get("eu_ioss") or fall_de["ioss"])) or {}
            body_ok = all(("iossType" in b) == (fall_land in EU_MAERKTE) and (fall_land not in EU_MAERKTE or (
                          b.get("shippingCountry") == {"DE": "Germany", "AT": "Austria", "FR": "France"}[fall_land] and b.get("iossType") == soll_ioss.get("iossType")
                          and b.get("iossNumber") == soll_ioss.get("iossNumber") and b.get("fromCountryCode") == "CN"))
                          for b in bodies)
            vorab_da = os.path.exists(vorab_pfad)
            if vorab_da:
                os.unlink(vorab_pfad)
            ist_ledger = None if not zeilen else zeilen[0].split("\t")[1]
            if soll_push is None:
                push_ok = not pushes
            else:
                push_ok = (len(pushes) == 1 and soll_push[0] in pushes[0][0] and bool(pushes[0][2]) == soll_push[1]
                           and (soll_push[1] or "nicht" in pushes[0][1].lower() or "nichts" in pushes[0][0].lower()))
            ok = ((bool(angelegt) == soll_an) and len(angelegt) <= 1 and len(zeilen) <= 1
                  and (ist_ledger is None if soll_ledger is None else (ist_ledger or "").startswith(soll_ledger))
                  and soll_text in log.getvalue() and push_ok and len(vorrang_aufrufe) == (1 if fall_vorrang else 0)
                  and vorab_da == fall_vorab and body_ok)
            fehler += not ok
            print(f"  {'OK  ' if ok else 'FEHL'} {name}: angelegt={angelegt or '—'} Ledger={zeilen or '—'} "
                  f"Push={[(p[0], 'Link' if p[2] else 'ohne Link') for p in pushes] or '—'}")
            if not ok:
                print("       Log: " + log.getvalue().strip().replace("\n", "\n            "))
    finally:
        g.update(alt)
    # 08.12.2026 (#1060): belegter Ersatz je Bestellung — jede Bedingung einzeln
    wd_e = tempfile.mkdtemp(prefix="ersatz_")
    try:
        pe = os.path.join(wd_e, "e.tsv")
        open(pe, "w", encoding="utf-8").write("# Kopf\n\nLX1060\tCJ-2611040949101629800\tCJWJWJRC00139-Black-A-USB\tBeleg\nLX1061\tCJ-123\tCJ-999\tBeleg\nkaputt\n\tx\ty\n")
        eing = [{"sku": "CJ-2611040949101629800", "variantTitle": "X", "quantity": 1}, {"sku": "CJ-123", "quantity": 2}]
        neu, ang = ersatz_anwenden("#1060", eing, pe)
        ok = (neu[0]["sku"] == "CJWJWJRC00139-Black-A-USB" and neu[0]["variantTitle"] is None and neu[0]["quantity"] == 1 and neu[1] == eing[1]
              and ang == [("CJ-2611040949101629800", "CJWJWJRC00139-Black-A-USB")] and eing[0]["sku"] == "CJ-2611040949101629800" and eing[0]["variantTitle"] == "X")
        fehler += not ok
        print(f"  {'OK  ' if ok else 'FEHL'} ersatz_anwenden(): #1060 → Original-SKU ersetzt, Menge bleibt, die andere Position und die Eingabe bleiben → {ang}")
        for name, arg, soll_ang in (("andere Bestellung (#1062) bleibt unberührt", ("#1062", eing, pe), []),
                                    ("Regel von #1061 greift nicht für #1060 (andere SKU)", ("1061", [{"sku": "CJ-2611040949101629800"}], pe), []),
                                    ("Datei fehlt → nichts ändert sich", ("#1060", eing, os.path.join(wd_e, "gibt-es-nicht.tsv")), [])):
            neu2, ang2 = ersatz_anwenden(*arg)
            ok = ang2 == soll_ang and neu2 == list(arg[1])
            fehler += not ok
            print(f"  {'OK  ' if ok else 'FEHL'} ersatz_anwenden(): {name}")
        neu3, ang3 = ersatz_anwenden("#1061", [{"sku": "cj-123", "quantity": 1}], pe)
        ok = ang3 == [("cj-123", "CJ-999")] and neu3[0]["sku"] == "CJ-999"
        fehler += not ok
        print(f"  {'OK  ' if ok else 'FEHL'} ersatz_anwenden(): Gross-/Kleinschreibung der SKU egal (#1061 «cj-123» → CJ-999)")
    finally:
        shutil.rmtree(wd_e, ignore_errors=True)
    print("SELBSTTEST", "OK" if not fehler else f"FEHLER ({fehler})")
    return 0 if not fehler else 1


if __name__ == "__main__":
    if SELBSTTEST:
        sys.exit(selbsttest())
    main()
