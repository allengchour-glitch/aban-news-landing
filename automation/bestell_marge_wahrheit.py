#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bestell_marge_wahrheit.py — was bleibt WIRKLICH von jeder bezahlten Bestellung? (02.12.2026)

AUFTRAG (Betreiber 02.12.): «checke wieder kosten preis und lieferung nicht das ich minus mache». Die Preis-Wächter (preis_verlustschutz,
mindest_stueckgewinn, verlustbringer, marge_wahrheit) rechnen mit dem EINKAUFSPREIS im Shop (inventoryItem.unitCost = Ware + Fracht-Schätzung).
Dieses Werkzeug misst das Ergebnis dagegen an den ECHTEN Zahlen jeder Bestellung:

  Einnahme   Shopify totalPrice (Kundin zahlt, nach Rabatt, inkl. Versand)
  − erstattet  totalRefunded
  − Gebühr   die echten Zahlungsgebühren der Transaktionen (`transactions.fees`), sonst 2.9 % + 0.30 der Einnahme
  − CJ-Rechnung  `orderAmount` der CJ-Auftragsliste (Ware + Versand, USD) × USD_CHF × (1 + 1.5 % Wechselverlust)

Nicht erfasst (steht dann «ohne CJ»): Druck auf Bestellung (Printful/Gelato), Schweizer Lager (Fortura), Geschenkkarten — deren Kosten stehen
woanders. Erstattete Bestellungen zählen MIT: wurde erstattet, aber der CJ-Auftrag nicht storniert/zurückbezahlt, ist das der echte Verlust.

  python3 automation/bestell_marge_wahrheit.py              # letzte 40 Bestellungen: Tabelle, Summe, Zeile «BESTELL-MARGE: …»
  python3 automation/bestell_marge_wahrheit.py --n 80
  python3 automation/bestell_marge_wahrheit.py --zeile      # nur die eine Zeile (Aufseher, täglich): ⚠️ bei Minus einer regulären Bestellung der letzten 14 Tage oder Kostenwahrheit < 95 %
  python3 automation/bestell_marge_wahrheit.py --selbsttest # ohne Netz
CJ-Auftragsliste: höchstens 4 Seiten, Zwischenspeicher /tmp/_cj_orders_marge.json (30 min) — die Liste kostet CJ-Punkte und wartet am CJ-Takt.
"""
import calendar, json, os, sys, time, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

SHOP = "au3j0y-hq.myshopify.com"
USD_CHF = float(os.environ.get("USD_CHF", "0.82435"))   # Kurs 23.10. wie cj_varianten_nachziehen
WECHSEL = 0.015                                          # Wechselverlust USD→CHF (wie tools/marge_wahrheit.py)
GEB_P, GEB_F = 0.029, 0.30                               # Rückfall, wenn Shopify keine Gebühr nennt
GELB = 5.0                                               # unter diesem Netto je Bestellung: gelb
ZWISCHEN = "/tmp/_cj_orders_marge.json"
ZWISCHEN_MIN = 30
BEZAHLT = ("PAID", "PARTIALLY_REFUNDED", "REFUNDED", "PARTIALLY_PAID")


def netto_bestellung(einnahme, erstattet, gebuehr, cj_usd, fx=USD_CHF):
    """Rein: was bleibt von einer Bestellung (CHF). cj_usd None = unbekannt → None (nie als 0 rechnen)."""
    if cj_usd is None:
        return None
    return einnahme - erstattet - gebuehr - cj_usd * fx * (1 + WECHSEL)


def gebuehr_von(transaktionen, einnahme):
    """Echte Gebühren aus den Transaktionen; ohne Angabe die Schätzung 2.9 % + 0.30 (nur wenn bezahlt wurde)."""
    echt, gefunden = 0.0, False
    for t in transaktionen or []:
        for f in t.get("fees") or []:
            try:
                echt += float(f["amount"]["amount"]); gefunden = True
            except (KeyError, TypeError, ValueError):
                pass
    if gefunden:
        return echt, True
    return (einnahme * GEB_P + GEB_F if einnahme > 0 else 0.0), False


def cj_betrag(o):
    """USD-Gesamtbetrag eines CJ-Auftrags (Ware + Versand) oder None, wenn die Liste ihn nicht nennt."""
    for k in ("orderAmount", "totalAmount", "amount"):
        if o.get(k) not in (None, ""):
            try:
                return float(o[k])
            except (TypeError, ValueError):
                pass
    try:
        return float(o.get("productAmount") or 0) + float(o.get("postageAmount") or 0)
    except (TypeError, ValueError):
        return None


def zuordnen(shop_nummern, cj_liste):
    """Rein: {Shopify-Nr → [CJ-Aufträge]} über orderNum «LX<Nr>» (auch «LX<Nr>-2» o. ä. zählt dazu)."""
    out = {}
    for o in cj_liste:
        num = str(o.get("orderNum") or "").upper()
        if not num.startswith("LX"):
            continue
        k = num[2:].split("-")[0].split("_")[0]
        if k.isdigit() and int(k) in shop_nummern:
            out.setdefault(int(k), []).append(o)
    return out


def shopify_bestellungen(n):
    import saison_ware_wache as s   # gql mit Eimer-Etikette und Retry, Token /tmp/cj_shop_token.txt
    q = '''query($n:Int!){orders(first:$n, sortKey:CREATED_AT, reverse:true){nodes{name createdAt displayFinancialStatus
      totalPriceSet{shopMoney{amount}} totalShippingPriceSet{shopMoney{amount}} totalDiscountsSet{shopMoney{amount}} totalRefundedSet{shopMoney{amount}}
      transactions(first:8){kind status gateway fees{amount{amount}}}
      lineItems(first:6){nodes{title quantity isGiftCard variant{inventoryItem{unitCost{amount}}}}}}}}'''
    return s.gql(q, {"n": n})["orders"]["nodes"]


def cj_liste(braucht):
    """CJ-Auftragsliste (Seiten à 100), bis alle gesuchten Nummern gefunden sind oder 4 Seiten gelesen wurden."""
    try:
        z = json.load(open(ZWISCHEN))
        if time.time() - z["t"] < ZWISCHEN_MIN * 60 and braucht <= set(z.get("nummern", [])) | set(z.get("gesehen", [])):
            return z["liste"]
    except (OSError, ValueError, KeyError):
        pass
    from cj_takt import takt
    tok = json.load(open("/tmp/cj_token.json"))["accessToken"]
    liste, gesehen = [], set()
    for seite in range(1, 5):
        takt()
        r = urllib.request.Request(f"https://developers.cjdropshipping.com/api2.0/v1/shopping/order/list?pageNum={seite}&pageSize=100",
                                   headers={"CJ-Access-Token": tok})
        d = json.load(urllib.request.urlopen(r, timeout=60)).get("data") or {}
        teil = d.get("list") or []
        liste += teil
        for o in teil:
            num = str(o.get("orderNum") or "").upper()
            if num.startswith("LX") and num[2:].split("-")[0].isdigit():
                gesehen.add(int(num[2:].split("-")[0]))
        if not teil or braucht <= gesehen:
            break
    try:
        json.dump({"t": time.time(), "liste": liste, "gesehen": sorted(gesehen), "nummern": sorted(braucht & gesehen)}, open(ZWISCHEN, "w"))
    except OSError:
        pass
    return liste


ALARM_TAGE = 14           # Fenster für ⚠️: reguläre Bestellungen der letzten 14 Tage
WAHRHEIT_MIN = 0.95       # Shop-Einkaufspreis muss ≥ 95 % der echten CJ-Rechnung treffen, sonst ⚠️
NUR_ZEILE = "--zeile" in sys.argv


def ausgabe(*a):
    if not NUR_ZEILE:
        print(*a)


CJ_ZURUECK = ("CLOSED", "TRASH", "CANCELLED", "CANCELED", "REFUNDED")   # CJ hat den Auftrag geschlossen/gestrichen → Kosten VERMUTLICH zurück (Gutschrift im CJ-Guthaben)


def alarm_entscheid(reg_jung, verhaeltnis):
    """Rein: (⚠️?, Minus-Bestellungen). ⚠️ bei Minus einer regulären Bestellung der letzten Tage ODER Shop-Einkaufspreis < 95 % der CJ-Rechnung.
    Unbekanntes Verhältnis (keine Daten) ist KEIN Alarm und KEINE Entwarnung — die Zeile sagt dann «unbekannt»."""
    minus = [m for m in reg_jung if m[1] < 0]
    return (bool(minus) or (verhaeltnis is not None and verhaeltnis < WAHRHEIT_MIN)), minus


def ek_shop_chf(items):
    """Rein: Σ Menge × unitCost der Positionen (CHF) oder None, wenn eine Position keinen Einkaufspreis trägt (nie als 0 rechnen)."""
    tot = 0.0
    for li in items:
        if li.get("isGiftCard"):
            continue
        try:
            uc = li["variant"]["inventoryItem"]["unitCost"]["amount"]
            tot += float(uc) * int(li["quantity"])
        except (KeyError, TypeError, ValueError):
            return None
    return tot


def main():
    if NUR_ZEILE:
        print(f"START {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} bestell_marge_wahrheit", flush=True)
        try:
            rc = _haupt()
        except Exception as e:  # noqa: BLE001
            print(f"BESTELL-MARGE: unklar ({type(e).__name__}: {str(e)[:80]})")
            rc = 0
        print(f"FERTIG rc={rc} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
        return rc
    return _haupt()


def _haupt():
    n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 40
    bestellungen = [o for o in shopify_bestellungen(n) if o["displayFinancialStatus"] in BEZAHLT]
    nummern = {int(o["name"].lstrip("#")) for o in bestellungen}
    cj = zuordnen(nummern, cj_liste(nummern))
    zeilen, ohne_cj, minus, gelb = [], [], [], []
    reg = []        # regulär (nichts erstattet): Netto je Bestellung
    reg_jung = []   # (Name, Netto) der regulären Bestellungen der letzten ALARM_TAGE Tage
    jetzt = time.time()
    erst = []       # erstattet: (Name, Netto wenn CJ-Kosten verloren, Netto wenn CJ-Kosten zurück)
    wahrheit = []   # (Name, Shop-EK CHF, echte CJ-Rechnung CHF)
    umsatz = gebuehren = kosten = 0.0
    for o in bestellungen:
        nr = int(o["name"].lstrip("#"))
        einnahme = float(o["totalPriceSet"]["shopMoney"]["amount"])
        erstattet = float(o["totalRefundedSet"]["shopMoney"]["amount"])
        geb, echt = gebuehr_von(o.get("transactions"), einnahme)
        auftraege = cj.get(nr)
        betraege = [cj_betrag(a) for a in auftraege] if auftraege else []
        usd = sum(b for b in betraege if b is not None) if betraege and all(b is not None for b in betraege) else None
        items = o["lineItems"]["nodes"]
        if bool(items) and all(li.get("isGiftCard") for li in items):
            usd = 0.0   # Geschenkkarte: kein Einkauf, nur Gebühr
        netto = netto_bestellung(einnahme, erstattet, geb, usd)
        fracht = sum(float(a.get("postageAmount") or 0) for a in auftraege) if auftraege else None
        stati = sorted({str(a.get("orderStatus")) for a in auftraege}) if auftraege else []
        titel = "; ".join(f"{li['quantity']}× {li['title'][:30]}" for li in items)[:52]
        marke = ""
        if netto is None:
            marke = "ohne CJ"
            ohne_cj.append(o["name"])
        else:
            cj_chf = usd * USD_CHF * (1 + WECHSEL)
            umsatz += einnahme - erstattet; gebuehren += geb; kosten += cj_chf
            if erstattet > 0.005:
                zurueck = bool(stati) and all(x in CJ_ZURUECK for x in stati)
                best = netto_bestellung(einnahme, erstattet, geb, 0.0)
                erst.append((o["name"], netto, best, zurueck, stati))
                marke = "↩ erstattet" + (" (CJ zu)" if zurueck else "")
                if netto < 0:
                    minus.append((o["name"], netto))
            else:
                reg.append(netto)
                try:
                    alter_t = (jetzt - calendar.timegm(time.strptime(o['createdAt'][:19], '%Y-%m-%dT%H:%M:%S'))) / 86400.0
                except ValueError:
                    alter_t = 999
                if alter_t <= ALARM_TAGE:
                    reg_jung.append((o['name'], netto))
                if netto < 0:
                    marke = "🔴 MINUS"; minus.append((o["name"], netto))
                elif netto < GELB:
                    marke = "🟡 knapp"; gelb.append((o["name"], netto))
            ek = ek_shop_chf(items)
            if ek is not None and usd and not bool(items and all(li.get("isGiftCard") for li in items)):
                wahrheit.append((o["name"], ek, usd * USD_CHF))
        zeilen.append(f"{o['name']:<6} {o['createdAt'][5:10]} {o['displayFinancialStatus'][:7]:<7} Einn. {einnahme:6.2f} erst. {erstattet:5.2f} Geb. {geb:4.2f}{'' if echt else '~'} "
                      f"CJ ${usd if usd is not None else float('nan'):6.2f} (Fracht ${fracht if fracht is not None else float('nan'):5.2f}) [{','.join(stati)[:9] or '-':<9}] "
                      f"Netto {('%7.2f' % netto) if netto is not None else '      ?'} {marke:<19} {titel}")
    ausgabe("\n".join(zeilen))
    ds = (sum(reg) / len(reg)) if reg else 0.0
    ausgabe(f"\nREGULÄR (nichts erstattet): {len(reg)} Bestellungen · Netto CHF {sum(reg):.2f} · Ø {ds:.2f} · Spanne {min(reg, default=0):.2f} … {max(reg, default=0):.2f} · {sum(1 for x in reg if x < GELB)} unter CHF {GELB:.0f}, {sum(1 for x in reg if x < 0)} im Minus")
    if erst:
        w = sum(x[1] for x in erst); b = sum(x[2] for x in erst)
        wahrsch = sum((x[2] if x[3] else x[1]) for x in erst)
        ausgabe(f"ERSTATTET: {len(erst)} Bestellungen · schlimmster Fall (CJ-Kosten weg) CHF {w:.2f} · bester Fall (CJ zahlt alles zurück, nur Gebühren weg) CHF {b:.2f} · wahrscheinlich CHF {wahrsch:.2f} (CJ-Status CLOSED/TRASH = Kosten zurück)")
        for nm, nw, nb, zu, st in erst:
            ausgabe(f"   {nm}: {nw:7.2f} / {nb:6.2f}  CJ {','.join(st) or '-'}{' → Kosten vermutlich zurück' if zu else ' → CJ-Kosten stehen'}")
    if wahrheit:
        se, sc = sum(x[1] for x in wahrheit), sum(x[2] for x in wahrheit)
        schlecht = [(nm, ek, c) for nm, ek, c in wahrheit if ek < c * 0.9]
        ausgabe(f"KOSTENWAHRHEIT: Shop-Einkaufspreis (unitCost) Σ CHF {se:.2f} gegen echte CJ-Rechnung Σ CHF {sc:.2f} (ohne Wechselverlust) → Shop rechnet {se / sc * 100:.0f} % der Wirklichkeit; "
              f"{len(schlecht)} von {len(wahrheit)} Bestellungen mit Shop-EK > 10 % zu niedrig{' ' + str([(a, round(b, 2), round(c, 2)) for a, b, c in schlecht][:6]) if schlecht else ''}")
    verhaeltnis = (sum(x[1] for x in wahrheit) / sum(x[2] for x in wahrheit)) if wahrheit and sum(x[2] for x in wahrheit) else None
    alarm, minus_jung = alarm_entscheid(reg_jung, verhaeltnis)
    ds14 = (sum(m[1] for m in reg_jung) / len(reg_jung)) if reg_jung else None
    erst_stehen = [x[0] for x in erst if not x[3]]
    print(("\n" if not NUR_ZEILE else "") + ("⚠️ " if alarm else "") +
          f"BESTELL-MARGE: {len(bestellungen)} bezahlte Bestellungen (40er-Fenster), {len(reg) + len(erst)} mit CJ-Rechnung · regulär Ø CHF {ds:.2f} je Bestellung "
          f"({len(reg_jung)} der letzten {ALARM_TAGE} T: Ø {('%.2f' % ds14) if ds14 is not None else '–'}, {len(minus_jung)} im Minus{' ' + str([m[0] for m in minus_jung]) if minus_jung else ''}) · "
          f"Kostenwahrheit {('%.0f' % (verhaeltnis * 100)) + ' %' if verhaeltnis is not None else 'unbekannt'} (Shop-Einkaufspreis gegen CJ-Rechnung; ⚠️ unter {WAHRHEIT_MIN * 100:.0f} %) · "
          f"{len(erst)} erstattet (CJ-Kosten stehen bei {len(erst_stehen)}) · {len(ohne_cj)} ohne CJ-Zuordnung (Druck/Schweizer Lager/Alt)")
    return 0


def selbsttest():
    f, n = [], [0]

    def gl(name, ist, soll):
        n[0] += 1
        if (ist != soll) if not isinstance(soll, float) or ist is None else abs(ist - soll) > 0.005:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")
    # Netto: 33.90 − 0.86 Gebühr − 10 USD·0.82435·1.015
    gl("Netto", netto_bestellung(33.90, 0, 0.86, 10.0), 33.90 - 0.86 - 10 * 0.82435 * 1.015)
    gl("Erstattung zählt", netto_bestellung(35.71, 35.71, 0.0, 12.0), -12 * 0.82435 * 1.015)
    gl("unbekannte CJ-Rechnung ist KEINE 0", netto_bestellung(30, 0, 1, None), None)
    gl("Gebühr echt", gebuehr_von([{"fees": [{"amount": {"amount": "0.86"}}]}, {"fees": []}], 33.9), (0.86, True))
    g = gebuehr_von([{"fees": []}], 100.0)
    gl("Gebühr Rückfall", (round(g[0], 2), g[1]), (3.20, False))
    gl("Gebühr Rückfall ohne Einnahme", gebuehr_von([], 0.0), (0.0, False))
    gl("cj_betrag orderAmount", cj_betrag({"orderAmount": "12.5", "productAmount": 1, "postageAmount": 2}), 12.5)
    gl("cj_betrag Summe", cj_betrag({"productAmount": "9.5", "postageAmount": "3.0"}), 12.5)
    gl("cj_betrag fehlt → 0 (leerer Auftrag)", cj_betrag({}), 0.0)
    z = zuordnen({1050, 1051, 1052}, [{"orderNum": "LX1050"}, {"orderNum": "LX1051-2"}, {"orderNum": "LX1051"}, {"orderNum": "LX999"}, {"orderNum": "XY1052"}, {"orderNum": None}])
    gl("Zuordnung nur LX + gesuchte Nr", sorted(z), [1050, 1051])
    gl("Zuordnung mehrere Aufträge je Bestellung", len(z[1051]), 2)
    gl("Verluststufe: Netto -0.01 ist Minus", netto_bestellung(10, 0, 0.5, 12.0) < 0, True)
    gl("Alarm: alles gut", alarm_entscheid([("#1", 12.0), ("#2", 3.0)], 1.18)[0], False)
    gl("Alarm: Minus einer regulären Bestellung", alarm_entscheid([("#1", 12.0), ("#2", -0.01)], 1.18), (True, [("#2", -0.01)]))
    gl("Alarm: Shop-Einkaufspreis zu optimistisch (94 %)", alarm_entscheid([("#1", 12.0)], 0.94)[0], True)
    gl("Alarm: genau 95 % ist noch kein Alarm", alarm_entscheid([("#1", 12.0)], 0.95)[0], False)
    gl("Alarm: unbekanntes Verhältnis ist kein Alarm", alarm_entscheid([], None)[0], False)
    gl("ek_shop Summe", ek_shop_chf([{"quantity": 2, "variant": {"inventoryItem": {"unitCost": {"amount": "10.5"}}}}, {"quantity": 1, "variant": {"inventoryItem": {"unitCost": {"amount": "4"}}}}]), 25.0)
    gl("ek_shop fehlender Einkaufspreis → None", ek_shop_chf([{"quantity": 1, "variant": {"inventoryItem": {"unitCost": None}}}]), None)
    gl("ek_shop Geschenkkarte zählt nicht", ek_shop_chf([{"quantity": 1, "isGiftCard": True, "variant": None}]), 0.0)
    gl("CJ_ZURUECK kennt CLOSED/TRASH, nicht DELIVERED", ("CLOSED" in CJ_ZURUECK, "TRASH" in CJ_ZURUECK, "DELIVERED" in CJ_ZURUECK), (True, True, False))
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f)); return 1
    print(f"SELBSTTEST OK ({n[0]} Prüfungen)"); return 0


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main())
