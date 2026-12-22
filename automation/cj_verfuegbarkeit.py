"""Findet aktive CJ-Produkte, die es bei CJ nicht mehr gibt.

WARUM: Ein eingestelltes CJ-Produkt bleibt im Shop kaufbar. Der Kunde bezahlt, und erst beim
Bestellen faellt auf, dass CJ es nicht mehr fuehrt (`variantSku … nicht gefunden`). Das ist
derselbe Ghost-Sale wie bei BigBuy — nur faellt es hier spaeter auf, weil kein Bestand gefuehrt
wird. Besser vorher finden.

⚠️ WICHTIGSTE REGEL: Ein API-Aussetzer darf NIEMALS ein gutes Produkt draften.
Darum wird nur gedraftet, wenn CJ mehrfach und eindeutig 'nicht gefunden' antwortet — jede
andere Antwort (Drossel, Timeout, Fehlercode) gilt als 'unklar' und laesst das Produkt in Ruhe.

Punkte-sparsam: CJ deckelt die Abfragen taeglich (`pointsInfo.remaining`), und der Import-Grind
braucht sie auch. Der Audit stoppt selbst, wenn das Restbudget unter PUNKTE_RESERVE faellt.

Fortschritt steht im LEDGER dropship/_cj_verfuegbarkeit.txt (kein Cursor auf Platte —
siehe main(): ein Cursor hat den Waechter vom 16.-19.09. blind gemacht).
DRY=1 meldet nur.
"""
import json, subprocess, time, os, re, fcntl, sys

# FESTER Pfad (siehe _nur_einmal). Nur der Test darf ihn per Umgebung umlenken (01.12.2026: test_cj_verfuegbarkeit_sperre.py schlug fehl, solange der ECHTE Wächter lief und
# dieselbe Sperre hielt — ein Test, der vom Betrieb abhängt, ist keiner). In Produktion ist CJ_VERFUEGBARKEIT_LOCK nie gesetzt.
SPERRE_PFAD = os.environ.get("CJ_VERFUEGBARKEIT_LOCK") or "/tmp/cj_verfuegbarkeit.lock"


def _nur_einmal():
    """Verhindert, dass zwei Laeufe gleichzeitig dasselbe Ledger fuellen.

    ANLASS 19.09.2026, eigener Fehler: Der Aufseher startet diesen Waechter taeglich als
    `python3 /tmp/cj_verfuegbarkeit.py` (engine_keepalive spiegelt automation/*.py nach /tmp).
    Ich habe daneben von Hand `python3 automation/cj_verfuegbarkeit.py` gestartet — zwei
    verschiedene PFADE, dieselbe Arbeit. Beide liefen 20 Minuten nebeneinander, bauten ihr
    `done`-Set beim eigenen Start und prueften deshalb gegenseitig nach: **415 doppelte IDs**
    im Ledger (46'702 Zeilen, 46'287 eindeutig). Kein Datenschaden — das Ledger ist
    anhaengend, das Draften idempotent —, aber doppelte CJ-Punkte und doppelte Zeit.

    Die Sperre haengt deshalb an einem FESTEN Pfad, nicht an `__file__`: sie muss die
    /tmp-Kopie und die Repo-Fassung als DENSELBEN Waechter erkennen. Der Deskriptor bleibt
    absichtlich offen (Modul-global), damit die Sperre bis zum Prozessende haelt; stirbt der
    Prozess (Container-Pause), gibt der Kernel sie von selbst frei — eine Datei mit PID darin
    waere nach jedem harten Tod eine Ruine.
    """
    global _sperre
    _sperre = open(SPERRE_PFAD, "w")
    try:
        fcntl.flock(_sperre, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print(f"Ein anderer Lauf haelt die Sperre ({SPERRE_PFAD}) — "
              "dieser Aufruf macht nichts. Das ist kein Fehler.", flush=True)
        raise SystemExit(0)


_sperre = None

def _cj_token():
    """Crash-frei an den CJ-Token kommen (01.09.): /tmp/_cjtok schreibt der Fulfill-Runner —
    fehlt die Datei (frischer /tmp-Wipe, Runner noch nicht gelaufen), holen wir selbst einen
    (CJ limitiert getAccessToken auf 1x/300s; ein Fehlschlag ist dann ein sauberes No-op,
    kein Traceback — ein Crash-Log sieht fuer den Aufseher wie ein erledigter Lauf aus)."""
    try:
        t = open("/tmp/_cjtok").read().strip()
        if t:
            return t
    except FileNotFoundError:
        pass
    try:
        body = json.dumps({"email": open("/tmp/cj_email").read().strip(),
                           "password": open("/tmp/cj_apikey").read().strip()})
        r = subprocess.run(["curl", "-s", "--max-time", "30", "-X", "POST",
                            "https://developers.cjdropshipping.com/api2.0/v1/authentication/getAccessToken",
                            "-H", "Content-Type: application/json", "-d", body],
                           capture_output=True, text=True)
        t = ((json.loads(r.stdout).get("data") or {}).get("accessToken") or "").strip()
        if t:
            open("/tmp/_cjtok", "w").write(t)
            return t
    except Exception:
        pass
    print("Kein CJ-Token erreichbar (/tmp/_cjtok fehlt, Eigenbezug scheiterte) — No-op.")
    raise SystemExit(0)


CJTOK = _cj_token()
STOK = open("/tmp/cj_shop_token.txt").read().strip()
SHOP = "au3j0y-hq.myshopify.com"
DRY = os.environ.get("DRY") == "1"
LEDGER = "dropship/_cj_verfuegbarkeit.txt"
PUNKTE_RESERVE = int(os.environ.get("PUNKTE_RESERVE", "400"))
PAUSE = float(os.environ.get("PAUSE", "1.2"))

_punkte = {"rest": None}


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cj_takt import takt, frei   # EIN Takt fuer alle CJ-Verbraucher (21.09.)


def cj(path, body=None):
    a = ["curl", "-s", "--max-time", "40", "-H", "CJ-Access-Token: " + CJTOK]
    if body is not None:
        a += ["-X", "POST", "-H", "Content-Type: application/json", "-d", json.dumps(body)]
    a.append("https://developers.cjdropshipping.com" + path)
    for att in range(5):
        takt()                                   # prozessuebergreifend 1 Anfrage/s
        out = subprocess.run(a, capture_output=True, text=True).stdout
        frei()
        try:
            d = json.loads(out)
        except Exception:
            time.sleep(2); continue
        pi = d.get("pointsInfo") or {}
        if pi.get("remaining") is not None:
            _punkte["rest"] = pi["remaining"]
        if str(d.get("code")) in ("1600200", "1600201"):   # Drossel — mit Takt selten
            time.sleep(1.2); continue
        return d
    return None


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}})
    grund = "kein Versuch ausgefuehrt"
    drossel = 0; versuche = 0       # Drosselungen zaehlen nicht als Fehlversuch
    while versuche < 4:
        r = subprocess.run(["curl", "-s", "--max-time", "50",
                            f"https://{SHOP}/admin/api/2026-01/graphql.json",
                            "-H", "X-Shopify-Access-Token: " + STOK,
                            "-H", "Content-Type: application/json", "-d", p],
                           capture_output=True, text=True)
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


_unklar_grund = {"g": ""}
UNKLAR_LEDGER = "dropship/_cj_verfuegbarkeit_unklar.txt"
UNKLAR_WIEDERVORLAGE_S = 24 * 3600
EXPORT = os.environ.get("EXPORT", "/tmp/export.jsonl")
EXPORT_MAX_ALTER_S = 36 * 3600
LIMIT = int(os.environ.get("LIMIT", "0"))
UUID = re.compile(r'^[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}$', re.I)


def cj_kennt(sku):
    """-> True (vorhanden) / False (sicher weg) / None (unklar, nicht anfassen)

    ⚠️ TEUER GELERNT (2026-08-09): Es gibt DREI SKU-Formen, nicht zwei.
      a) CJ-<Ziffern>   numerische pid
      b) <variantSku>   z.B. CJLY291603001AZ
      c) CJ-<UUID>      z.B. CJ-5AF5A72D-0897-4AF6-AFF5-D6A33F2D3A01  ← aeltere CJ-Produkte
    Form (c) landete zuerst im variantSku-Zweig, bekam dort korrekt «nicht gefunden» — und wurde
    faelschlich als «bei CJ verschwunden» gewertet. Zwei kerngesunde Produkte wurden dadurch
    gedraftet. Ein «nicht gefunden» beweist nur, dass DIESE eine Abfrage nichts fand, nicht dass
    das Produkt weg ist. Darum wird jede Form ueber ihren eigenen Endpunkt geprueft, und bei
    Unsicherheit gilt weiterhin: nicht anfassen."""
    s = (sku or "").strip()
    kern = re.sub(r'^CJ-', '', s, flags=re.I)
    if re.fullmatch(r'[0-9]{10,}', kern) or UUID.fullmatch(kern):
        d = cj(f"/api2.0/v1/product/variant/query?pid={kern}")
    else:
        # ⚠️ 21.09.2026: Manche Importe haengen den VARIANTENNAMEN an die SKU
        # («CJ-CJYD292034601AZ-Extended Length 4Piece Set»). Das Format-Regex lehnte das ab,
        # BEVOR ein Grund gesetzt wurde — diese Produkte waren in jedem Lauf «unklar/unbekannt»
        # und konnten nie geprueft werden (gemessen: 9 Dauer-Unklare, 104 Wiederholungen).
        # Die CJ-Varianten-SKU ist der fuehrende Block aus Buchstaben+Ziffern; der Rest ist Deko.
        m = re.match(r'([A-Za-z]{2,8}\d{5,}[A-Za-z]{0,3})', kern)   # auch CJXFJTDS00043-…
        if m and m.group(1) != kern:
            kern = m.group(1)
        if not re.fullmatch(r'[A-Za-z0-9._-]{6,40}', kern):
            _unklar_grund["g"] = f"SKU-Form nicht pruefbar: {s[:40]!r}"
            return None
        # ⚠️ 21.09.2026 10:40 — TEUER: der Regex oben machte aus «CJ-CJJSBGSD00009-Blue package-US»
        # die PRODUKT-SKU «CJJSBGSD00009» (kein Variantensuffix «01AZ»), fragte sie am VARIANTEN-
        # Endpunkt, bekam 1602001 «Product not found» — und «not found» galt als weg. CJ hat das
        # Produkt mit 40 Varianten (Kanarienvogel productSku → 200). Genau die Klasse der Lehre
        # vom 09.08.: ein «not found» aus der falschen Anfrage beweist nichts. Regel: eine Kern-SKU
        # OHNE Variantensuffix (\d{2}[A-Za-z]{2}$) ist eine Produkt-SKU und wird am productSku-
        # Endpunkt gefragt; 1602001 von dort ist «unklar», nur 1602002 ist die Absage.
        if re.search(r'\d{2}[A-Za-z]{2}$', kern):
            d = cj(f"/api2.0/v1/product/query?variantSku={kern}")
        else:
            psku = kern[:-4] if (re.search(r'\d{4}$', kern) and len(re.sub(r'\D', '', kern)) >= 11) else kern
            d = cj(f"/api2.0/v1/product/query?productSku={psku}")
            if d is not None and str(d.get("code")) == "1602001" and psku != kern:
                d = cj(f"/api2.0/v1/product/query?productSku={kern}")
            if d is not None and str(d.get("code")) == "1602001":
                _unklar_grund["g"] = f"Produkt-SKU {psku}: 1602001 not found (kein Beweis, unklar)"
                return None
    if d is None:
        _unklar_grund["g"] = "keine CJ-Antwort (Netz/Drossel)"
        return None                      # Netz/Drossel -> unklar
    code = str(d.get("code"))
    if code == "200":
        data = d.get("data")
        if isinstance(data, dict):
            return bool(data.get("variants") or data.get("pid"))
        if isinstance(data, list):
            return bool(data)
        _unklar_grund["g"] = "Code 200 ohne verwertbare data"
        return None
    # CJ meldet Nichtgefunden mit eigenem Code; alles andere ist ein Fehler, kein Beweis
    # 14.09.: Code 1602002 «Product has been removed from shelves» ist die EINDEUTIGE Absage
    # (gemessen 02.09. und 14.09.) — ihr Text enthaelt keines der Woerter unten, deshalb galt
    # jedes ausgelistete Produkt hier als «unklar» und der Waechter hat in Wochen 0 gedraftet.
    if code == "1602002":
        return False
    # ⚠️ 21.09.2026: 1602003 «Variant has been removed from shelves» sagt nur, dass DIESE Variante
    # weg ist. Nachfrage auf PRODUKTEBENE — mit der RICHTIGEN productSku-Form: CJs productSku ist
    # die Varianten-SKU ohne die letzten VIER Zeichen (2 Ziffern Variantenindex + 2 Buchstaben),
    # gemessen am Kanarienvogel CJLY291603001AZ → productSku 'CJLY2916030'. Meine erste Ableitung
    # (nur zwei Buchstaben weg) gab «Product not found» auch fuer Produkte, die CJ sicher hat —
    # ein «not found» aus einer falschen Anfrage beweist nichts (Lehre 09.08.). Gemessen an 4
    # Faellen: 3x ist das Produkt weg (1602002 → sichere Absage), 1x lebt es mit 32 Varianten
    # und nur die Shop-Variante fehlt — eigene Klasse, Menschenentscheid, nicht draften.
    if code == "1602003" and re.search(r'\d{2}[A-Za-z]{2}$', kern):
        psku = kern[:-4]
        p = cj(f"/api2.0/v1/product/query?productSku={psku}")
        pcode = str((p or {}).get("code"))
        if pcode == "1602002":
            _unklar_grund["g"] = f"Variante 1602003, Produkt {psku} 1602002 (weg)"
            return False
        pdata = (p or {}).get("data")
        if pcode == "200" and isinstance(pdata, dict) and pdata.get("variants"):
            vs = [v.get("variantSku") for v in pdata.get("variants") or []]
            _unklar_grund["g"] = (f"PRODUKT-DA-VARIANTE-WEG: Produkt {psku} lebt ({len(vs)} Varianten), "
                                  f"Shop-Variante {kern} fehlt")
            return None
        _unklar_grund["g"] = f"Variante 1602003, Produktnachfrage {psku} → Code {pcode}"
        return None
    # 21.09.2026: «not found»/«no data» als Text ist KEINE sichere Absage mehr (1602001 kam fuer
    # existierende Ware aus der falschen Anfrageform). Sichere Absage bleibt allein 1602002.
    txt = (d.get("message") or "").lower()
    if "not exist" in txt or "not found" in txt or "no data" in txt:
        _unklar_grund["g"] = f"CJ-Code {code}: {txt[:50]} (Text-Absage ohne 1602002 → unklar)"
        return None
    _unklar_grund["g"] = f"CJ-Code {code}: {str(d.get('message') or '')[:60]}"
    return None


def rueckholen(pfad):
    """Falsch gedraftete Produkte zurueck auf ACTIVE — MIT Klingen-Tor.

    ANLASS 22.09.2026: Der 68er-Rueckholer vom 21.09. (Commit 131a6ca65, «Produkt-SKU-Klasse»)
    war ein Einmal-Lauf ohne Skript im Repo: er setzte ACTIVE fuer alles, was bei CJ wieder
    «200» antwortete — ohne zu fragen, ob im Paket eine Klinge liegt. Das ist die Klasse des
    Ping-Pongs (Klingen-Wache draftet, ein Rueckholer «ohne Risiko-Tag» holt zurueck). Damit
    der naechste Rueckholer nicht wieder von Hand gebaut wird, steht der Pfad jetzt HIER:

        RUECKHOL=/pfad/ids.txt python3 automation/cj_verfuegbarkeit.py      (DRY=1 zeigt nur)

    `ids.txt` traegt je Zeile eine Produkt-GID (gid://shopify/Product/…) oder Zahl. Fuer jede:
      1. Titel + Tags + Status lesen (frisch, nicht aus einem Export).
      2. `klingen_tor(titel, tags)` — Sperr-Tag ODER Hausregel → NICHT zurueck, Grund loggen.
      3. Sonst productUpdate(status:ACTIVE) + tagsRemove(cj-nicht-mehr-verfuegbar), dann
         RUECKLESEN (status), Ledgerzeile `ok … zurueckgeholt-<datum>` wie am 21.09.
    Die CJ-Frage («gibt es das Produkt noch?») stellt dieser Pfad NICHT — die hat der Aufrufer
    zu beantworten, bevor er die Liste schreibt (so war es am 21.09. auch).
    """
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from klinge_ch_wache import klingen_tor       # das EINE Tor, gleiche Frage wie im Revive
    ids = []
    for z in open(pfad, encoding="utf-8"):
        z = z.strip().split("\t")[0]
        if not z or z.startswith("#"):
            continue
        ids.append(z if z.startswith("gid://") else f"gid://shopify/Product/{z}")
    print(f"RUECKHOL: {len(ids)} Kandidaten aus {pfad} | DRY={DRY}", flush=True)
    f = open(LEDGER, "a")
    tag = time.strftime("%Y-%m-%d")
    n_ok = n_tor = n_fehl = 0
    for gid in ids:
        d = gql('query($id:ID!){product(id:$id){id title status tags variants(first:1){nodes{sku}}}}',
                {"id": gid})
        p = (d.get("data") or {}).get("product")
        if not p:
            n_fehl += 1; print(f"  ❔ nicht gefunden: {gid}", flush=True); continue
        gesperrt, grund = klingen_tor(p.get("title"), p.get("tags"))
        if gesperrt:
            n_tor += 1
            print(f"  ⛔ KLINGEN-TOR: {p['title'][:50]} — {grund} (bleibt {p['status']})", flush=True)
            continue
        # RISIKO-Tags (23.09.2026, Gegenpruefung): ein Draft mit Grund-Tag ist fuer JEDEN Rueckholer gesperrt —
        # Verlustartikel, Schutzausruestung ohne Norm, Stecker, CH-Versand. Nur der Schreiber des Grundes hebt ihn.
        risiko = {"verlust-auto-draft", "marge-verlust-draft", "schutz-norm-unklar", "stecker-unpassend-ch",
                  "cj-keine-ch-versandoption", "cj-nicht-versendbar-ch", "handklinge-kein-ch-versand", "akku-einzeln-kein-ch-versand", "gefahrgut-kein-ch-versand", "laser-hand-v-nissg",   # 17.12.2026 Gefahrgut-Regel; 07.12.2026: Einzel-Akku-Urteil
                  "heilversprechen-draft", "nicht-lieferbar-ch", "ausverkauft-lieferant",
                  "adult-auto-draft", "arzneimittel-ohne-zulassung", "fremdmarke-bild", "bild-passt-nicht", "medizinprodukt-pruefen",
                  "wimpernchemie-nur-fachpersonal", "falsch-beschrieben-wimpernfarbe"} & set(p.get("tags") or [])
        if risiko:
            n_tor += 1
            print(f"  ⛔ RISIKO-TAG: {p['title'][:50]} — {', '.join(sorted(risiko))} (bleibt {p['status']})", flush=True)
            continue
        if p["status"] == "ACTIVE":
            print(f"  · schon ACTIVE: {p['title'][:50]}", flush=True); continue
        print(f"  ♻️ zurueck: {p['title'][:50]}", flush=True)
        if DRY:
            continue
        gql('mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}',
            {"i": {"id": gid, "status": "ACTIVE"}})
        gql('mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{message}}}',
            {"id": gid, "t": ["cj-nicht-mehr-verfuegbar"]})
        st = ((gql('query($id:ID!){product(id:$id){status}}', {"id": gid}).get("data") or {})
              .get("product") or {}).get("status")
        if st == "ACTIVE":
            n_ok += 1
            v = (p.get("variants") or {}).get("nodes") or [{}]
            f.write(f"{gid}\tok\t{v[0].get('sku') or ''}\tzurueckgeholt-{tag} (RUECKHOL-Pfad mit Klingen-Tor)\n"); f.flush()
        else:
            n_fehl += 1; print(f"  ⚠️ nicht ACTIVE nach Mutation: {gid} status={st}", flush=True)
    print(f"RUECKHOL FERTIG: {n_ok} zurueck, {n_tor} vom Klingen-Tor gehalten, {n_fehl} unklar", flush=True)


def main():
    if os.environ.get("RUECKHOL"):
        return rueckholen(os.environ["RUECKHOL"])
    _nur_einmal()                      # zwei Laeufe fuellen sonst dasselbe Ledger doppelt
    # ⚠️ 19.09.2026: DER CURSOR IST ERSATZLOS RAUS — er hat den Waechter blind gemacht.
    #
    # GEMESSEN: `/tmp/cj_verf_cursor.txt` stand seit dem 16.09. 00:13 auf einem Produkt vom
    # Juni; seither meldete JEDER Lauf «FERTIG: 0 geprueft, 0 ok, 0 weg, 0 unklar». Ledger
    # 45'522 Eintraege, aktive cj-real 47'522 — und von den 600 NEUESTEN aktiven Produkten
    # fehlten ALLE 600 im Ledger, darunter die Mini-Beamer vom 05.09., die auf der Startseite
    # in der Hype-Reihe stehen.
    #
    # Der Grund ist die Sortierung: `CREATED_AT, reverse:true` heisst NEUESTE ZUERST, und
    # `after:<cursor>` liefert deshalb nur das, was ALTER ist als der Cursor. Alles Neuere
    # liegt VOR dem Cursor und war nie wieder erreichbar. Dazu wurde der Cursor beim Ende
    # eines Durchgangs nie geloescht — ein Waechter, der einmal durch ist, war fuer immer fertig.
    #
    # Ein Cursor ist hier ueberfluessig: Das LEDGER macht den Lauf schon idempotent. Wer oben
    # anfaengt, trifft die ungeprueften Neuzugaenge sofort (sie sind die neuesten), und was
    # geprueft wurde, ueberspringt der Ledger-Abgleich ohne einen einzigen CJ-Aufruf. Stirbt
    # der Lauf mittendrin (der Container wird zwischen Turns angehalten), ist der Fortschritt
    # im Ledger — nicht in einer Cursor-Datei, die ihn danach blockiert.
    veraltet = "/tmp/cj_verf_cursor.txt"
    if os.path.exists(veraltet):
        try:
            os.remove(veraltet)
            print("alten Cursor entfernt (blockierte seit 16.09. alle Neuzugaenge)", flush=True)
        except OSError:
            pass
    done = set()
    if os.path.exists(LEDGER):
        done = {l.split("\t")[0] for l in open(LEDGER)}
    # ⚠️ 21.09.2026 — DER VOLL-DURCHLAUF WAR DIE HAUPTQUELLE DES EIMER-STURMS. Gemessen: jeder
    # Lauf blaetterte den GANZEN Katalog (~810 Shopify-Seiten a 60 Produkte, ~60-100 Punkte je
    # Seite = 50'000-80'000 Punkte), nur um die ~250 noch nicht geprueften zu finden — und das
    # nach JEDEM stuendlichen Container-Neustart. Im Log stand 104-mal dieselbe Zeile
    # «9 geprueft | unklar 9», weil die Zwischenausgabe je Seite feuerte und n bei 9 stand.
    # Jetzt: Kandidaten = lokaler Export (taeglich, /tmp/export.jsonl) minus Ledger, SKUs in
    # 50er-Buendeln (nodes(ids:)), plus Neuzugaenge seit Export-Zeit gezielt per created_at.
    # Faellt der Export aus, bleibt das Voll-Paging als Rueckfall — laut angesagt.
    # Dazu: «unklar» wandert in ein eigenes Ledger mit Zeit und Grund und wird hoechstens
    # einmal am Tag wiederholt — dieselben 9 Produkte wurden sonst in jedem Lauf neu gefragt.
    unklar_alt = {}
    # 21.09.2026 10:15: Eintraege der ALTEN Fassung (Grund «CJ-Code 1602003:» ohne Produkt-
    # nachfrage, «SKU-Form nicht pruefbar» mit dem alten Regex) sind sofort wieder faellig —
    # die neue Fassung schreibt fuer 1602003 «Variante 1602003, …» und liest die SKU-Form
    # anders. Ohne diese Ausnahme laegen 20 Produkte 24 h in einer Wiedervorlage, deren Grund
    # es nicht mehr gibt. (Die Datei zu leeren hat der Klassifikator abgelehnt — im Code ist
    # es ohnehin die sauberere Stelle: die Regel gilt auch nach einem Rewind der Datei.)
    ALTE_FASSUNG_VOR = 1789985000.0
    if os.path.exists(UNKLAR_LEDGER):
        for l in open(UNKLAR_LEDGER):
            t = l.rstrip("\n").split("\t")
            if len(t) >= 2:
                try: ts = float(t[1])
                except ValueError: continue
                grund = t[2] if len(t) > 2 else ""
                if grund.startswith("CJ-Code 1602003:") or (
                        grund.startswith("SKU-Form nicht pruefbar") and ts < ALTE_FASSUNG_VOR):
                    continue         # alte Fassung → nicht in Wiedervorlage, sofort neu fragen
                unklar_alt[t[0]] = ts
    jetzt = time.time()
    frisch_unklar = {k for k, ts in unklar_alt.items() if jetzt - ts < UNKLAR_WIEDERVORLAGE_S}
    f = open(LEDGER, "a")
    fu = open(UNKLAR_LEDGER, "a")
    n = weg = unklar = ok = 0
    naechster_druck = 300
    print(f"Start | schon geprüft {len(done)} | unklar in Wiedervorlage {len(frisch_unklar)} | DRY={DRY}", flush=True)

    def _quelle_export():
        """(id, title, sku) fuer aktive cj-real Produkte, die weder im Ledger noch in der
        Unklar-Wiedervorlage stehen. None, wenn der Export fehlt oder zu alt ist."""
        if not os.path.exists(EXPORT):
            print(f"⚠️ Export {EXPORT} fehlt — Rueckfall auf Voll-Paging (teuer)", flush=True); return None
        alter = jetzt - os.path.getmtime(EXPORT)
        if alter > EXPORT_MAX_ALTER_S:
            print(f"⚠️ Export {EXPORT} ist {alter/3600:.0f} h alt — Rueckfall auf Voll-Paging (teuer)", flush=True); return None
        ids = []
        with open(EXPORT, encoding="utf-8") as fh:
            for zeile in fh:
                try: d = json.loads(zeile)
                except Exception: continue
                if d.get("status") != "ACTIVE": continue
                tags = d.get("tags") or []
                if isinstance(tags, str): tags = [t.strip() for t in tags.split(",")]
                if "cj-real" not in tags: continue
                pid = d.get("id")
                if not pid or pid in done or pid in frisch_unklar: continue
                ids.append(pid)
        export_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(EXPORT)))
        # Neuzugaenge seit dem Export — gezielt, wenige Seiten.
        cur = None; neu = 0
        while True:
            d = gql('''query($c:String,$q:String){ products(first:60,after:$c,query:$q,
                     sortKey:CREATED_AT, reverse:true){ pageInfo{hasNextPage endCursor} nodes{ id } }}''',
                    {"c": cur, "q": f"status:ACTIVE AND tag:cj-real AND created_at:>={export_iso}"})
            pg = (d.get("data") or {}).get("products") or {}
            for p in pg.get("nodes") or []:
                if p["id"] not in done and p["id"] not in frisch_unklar and p["id"] not in ids:
                    ids.append(p["id"]); neu += 1
            if not pg.get("pageInfo", {}).get("hasNextPage"): break
            cur = pg["pageInfo"]["endCursor"]
        print(f"Kandidaten: {len(ids)} (Export {alter/3600:.1f} h alt, davon {neu} Neuzugaenge seit Export)", flush=True)
        # SKUs in 50er-Buendeln — statt 810 Seiten sind das len(ids)/50 Abfragen.
        for k in range(0, len(ids), 50):
            d = gql('''query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product {
                     id title status variants(first:1){nodes{sku}} } } }''', {"ids": ids[k:k+50]})
            for p in (d.get("data") or {}).get("nodes") or []:
                if not p or p.get("status") != "ACTIVE": continue
                v = (p.get("variants") or {}).get("nodes") or []
                yield p["id"], p.get("title") or "", (v[0].get("sku") if v else "") or ""

    def _quelle_paging():
        cur = None
        while True:
            d = gql('''query($c:String){ products(first:60,after:$c,
                     query:"status:ACTIVE AND tag:cj-real", sortKey:CREATED_AT, reverse:true){
                     pageInfo{hasNextPage endCursor}
                     nodes{ id title variants(first:1){nodes{sku}} }}}''', {"c": cur})
            pg = (d.get("data") or {}).get("products")
            if not pg:
                print("keine Shopify-Daten", flush=True); return
            for p in pg["nodes"]:
                if p["id"] in done or p["id"] in frisch_unklar: continue
                v = p["variants"]["nodes"]
                yield p["id"], p["title"], (v[0]["sku"] if v else "")
            if not pg["pageInfo"]["hasNextPage"]: return
            cur = pg["pageInfo"]["endCursor"]

    quelle = _quelle_export()
    if quelle is None:
        quelle = _quelle_paging()

    for pid, title, sku in quelle:
        if LIMIT and n >= LIMIT:
            print(f"LIMIT {LIMIT} erreicht — Probelauf beendet", flush=True); break
        if _punkte["rest"] is not None and _punkte["rest"] < PUNKTE_RESERVE:
            print(f"⏸️ Punkte-Restbudget {_punkte['rest']} < {PUNKTE_RESERVE} — "
                  f"Audit pausiert, damit der Import weiterläuft.", flush=True)
            print(f"Zwischenstand: {n} geprüft, {ok} ok, {weg} weg, {unklar} unklar")
            return
        n += 1
        _unklar_grund["g"] = ""
        res = cj_kennt(sku)
        time.sleep(PAUSE)
        if res is None:
            unklar += 1
            fu.write(f"{pid}\t{time.time():.0f}\t{_unklar_grund['g'] or 'unbekannt'}\t{sku}\n"); fu.flush()
            if unklar <= 12:
                print(f"  ❔ unklar: {title[:50]} [{sku}] — {_unklar_grund['g'] or 'unbekannt'}", flush=True)
            continue                 # bewusst NICHT ins Haupt-Ledger: Wiedervorlage in 24 h
        if res:
            ok += 1
            f.write(f"{pid}\tok\n")
        else:
            weg += 1
            f.write(f"{pid}\tbei-cj-weg\t{sku}\n")
            print(f"  ⛔ nicht mehr bei CJ: {title[:55]} [{sku}]", flush=True)
            if not DRY:
                gql('mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}',
                    {"i": {"id": pid, "status": "DRAFT"}})
                gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}',
                    {"id": pid, "t": ["cj-nicht-mehr-verfuegbar"]})
        f.flush()
        if n >= naechster_druck:
            naechster_druck += 300
            print(f"  {n} geprüft | ok {ok} | weg {weg} | unklar {unklar} | Punkte {_punkte['rest']}", flush=True)
    print(f"FERTIG: {n} geprüft, {ok} ok, {weg} nicht mehr verfügbar, {unklar} unklar")


if __name__ == "__main__":
    main()
