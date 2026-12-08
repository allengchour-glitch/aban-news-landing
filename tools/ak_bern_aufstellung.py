#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ak_bern_aufstellung.py — «Aufstellung der Einnahmen und Ausgaben» für die Ausgleichskasse (Brief vom 09.07.2026, Frist 31.01.2027).

WAS ES TUT: liest die Shopify-Bestellungen (Einnahmen) und die CJ-Aufträge (Ware, USD) und baut daraus eine «professionelle Abrechnung» als Excel (Einnahmen-/Ausgabenrechnung eines
Einzelunternehmens nach Zufluss-/Abflussprinzip, ohne Mehrwertsteuer) mit vier Blättern:
  Zusammenfassung  Hochformat A4, 1 Seite: Briefkopf, EINNAHMEN, AUSGABEN, ERGEBNIS, Kennzahlen, Annahmen (Kurs USD→CHF, Wechselverlust); alles Formeln auf die Einzelblätter
  Einnahmen        Querformat: eine Zeile je Bestellung (Kunden anonym «K1», «K2» …), Summenzeile nur über Kundenzeilen, Eigenbestellungen («Inhaber») grau/kursiv und ungezählt
  Ausgaben         Querformat, chronologisch: Nr. | Datum | Kategorie | Empfänger/Anbieter | Zahlungsgrund | Beleg | Betrag Original | Währung | Betrag CHF | Bemerkung,
                   Summe je Kategorie und Gesamtsumme (Formeln; USD wird über die Annahmen der Zusammenfassung umgerechnet, ausser der Beleg nennt den belasteten Frankenbetrag;
                   Zahlungsgebühren von Shopify als Monatssummen)
  Hinweise         Methodik in ganzen Sätzen (Zufluss-/Abflussprinzip, Anonymisierung, Eigenbestellungen, Rückerstattungen, USD, MWST, Belege)
Werbeausgaben und weitere Posten kommen aus einer JSON-Datei (--extern), die die Sitzung aus den Werbekonten (Google, Microsoft, TikTok, Meta) und dem Postfach füllt.
Nach dem Speichern rechnet LibreOffice (falls vorhanden) die Formeln nach und legt die Ergebnisse als Zwischenwerte in die Datei: Excel im geschützten Modus, Vorschaufenster und
Handy-Viewer rechnen nicht selbst und zeigten sonst leere Summen. Die Formeln bleiben; Excel rechnet beim Bearbeiten neu.

⛔ DATENSCHUTZ: Ohne --kopf enthält das Excel KEINE Personendaten (keine Kundennamen, Adressen, E-Mails; Kunden heissen «K1», «K2», … je Kunden-ID; Eigenbestellungen des Inhabers sind
gekennzeichnet und zählen nicht als Einnahmen). Mit --kopf DATEI.json erscheinen Name, Adresse, AHV-Nummer (und Ort) des Inhabers AUSSCHLIESSLICH im Briefkopf des Blatts
«Zusammenfassung» — nie in Fuss-/Kopfzeilen, nie auf anderen Blättern, nie im Log. Die Kopf-Datei liegt AUSSERHALB des Repos (das Werkzeug verweigert Pfade im Repo, auch über
Symlinks); ihre Werte werden weder gedruckt noch gespeichert. Das Ergebnis gehört NICHT ins Repo: Ausgabe nach /tmp oder ins Scratchpad und per SendUserFile liefern.

  python3 tools/ak_bern_aufstellung.py --von 2026-06-10 --bis 2026-12-31 --ausgabe /pfad/Aufstellung.xlsx [--extern extern.json] [--ohne-cj] [--kopf kopf.json] [--vorlagen]
  python3 tools/ak_bern_aufstellung.py --selbsttest

extern.json: {"ausgaben":[{"datum":"2026-11-25","kategorie":"Werbung","anbieter":"Google Ads","beschreibung":"Zeitraum 10.10.–06.12.2026 (Suche)","beleg":"Anhang 03, S. 5","betrag":28.35,"waehrung":"CHF","bemerkung":""}, …]}
  kategorie: Ware | Zahlungsgebühren | Werbung | Software | Übrige · waehrung: CHF | USD
  «anbieter» ist OPTIONAL: fehlt er, nimmt das Werkzeug den Text der beschreibung bis zum ersten « – » oder Komma; beginnt die Beschreibung mit «<anbieter>, », fällt dieser Anfang weg
  (der Name steht schon in der Spalte «Empfänger/Anbieter»).
  «betrag_chf» ist OPTIONAL und nur für waehrung USD: der laut Beleg (Quittung, Kartenauszug) tatsächlich belastete Frankenbetrag. Er steht dann fest in der Spalte «Betrag CHF»,
  der USD-Betrag bleibt in «Betrag Original» sichtbar; ohne betrag_chf gilt Kurs × Wechselverlust der Annahmen. (Bei CHF muss er dem Betrag gleichen oder fehlen.)
  Vor dem Speichern WARNT das Werkzeug auf stderr (ohne Zelleninhalt, nur Nummer und Stichwort), wenn Beschreibung/Beleg/Bemerkung Arbeitssprache enthalten (gemessen, →, UTC, Mail,
  Balance Due) oder keine Ausgabe der Kategorie «Ware» da ist: das gehört nicht in ein Papier für die Kasse — in ganzen Sätzen umschreiben.
kopf.json (optional, ausserhalb des Repos, alle Schlüssel optional): {"name":"…","adresse":"Strasse Nr., PLZ Ort","ahv":"756.xxxx.xxxx.xx","ort":"Ort für «Aufgestellt in <ort> am …»"}
--vorlagen schaltet die gelben «von dir zu ergänzen»-Leerzeilen im Blatt «Ausgaben» ein (Arbeitsfassung; für die Kasse AUS lassen — Standard).
Entwicklung: Eine Kopie des Werkzeugs ausserhalb von tools/ findet das Repo über das aktuelle Verzeichnis oder über AK_REPO=/pfad/zum/repo.
"""
import argparse
import atexit
import datetime as dt
import json
import os
import sys
import zoneinfo

HIER = os.path.dirname(os.path.abspath(__file__))


def _repo_ort():
    """Wo liegt das Repo (für automation/ und dropship/)? AK_REPO, sonst der Elternordner von tools/, sonst das aktuelle Verzeichnis oder eines seiner Eltern."""
    if os.environ.get("AK_REPO"):
        return os.environ["AK_REPO"]
    kandidat = os.path.dirname(HIER)
    if os.path.isdir(os.path.join(kandidat, "automation")):
        return kandidat
    d = os.getcwd()
    while os.path.dirname(d) != d:
        if os.path.isdir(os.path.join(d, "automation")) and os.path.isdir(os.path.join(d, "tools")):
            return d
        d = os.path.dirname(d)
    return kandidat


REPO = _repo_ort()
sys.path.insert(0, os.path.join(REPO, "automation"))
ZH = zoneinfo.ZoneInfo("Europe/Zurich")
USD_CHF = float(os.environ.get("USD_CHF", "0.82435"))   # wie automation/bestell_marge_wahrheit.py (Kurs 23.10.2026)
WECHSEL = 0.015                                         # 1,5 % Wechselverlust der Karte (Näherung, wie dort)
UNBEZAHLT = {"CREATED", "IN_CART", "UNPAID"}
TOT = {"TRASH", "CANCELLED"}
KATEGORIEN = ["Ware", "Werbung", "Software", "Zahlungsgebühren", "Übrige"]
# Reihenfolge und Beschriftung im Block AUSGABEN der Zusammenfassung (Schlüssel = Kategorie in den Ausgaben)
AUSGABEN_BLOCK = [("Ware", "Ware und Versand CJ Dropshipping"), ("Zahlungsgebühren", "Zahlungsgebühren"), ("Werbung", "Werbung"),
                  ("Software", "Software, Abos, Server, Domain"), ("Übrige", "Übrige Aufwände")]
FIRMA = "LuxeStyle CH"
TITEL = "Aufstellung der Einnahmen und Ausgaben"
UNTERTITEL = "Einzelunternehmen — Onlineshop LuxeStyle CH (luxestyle.ch)"
RECHNUNGSART = "Einnahmen-/Ausgabenrechnung nach Zufluss-/Abflussprinzip, Beträge in CHF, ohne Mehrwertsteuer."
KOPF_SCHLUESSEL = ("name", "adresse", "ahv", "ort")
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
STATUS_DE = {"PAID": "bezahlt", "PARTIALLY_PAID": "teilweise bezahlt", "REFUNDED": "erstattet", "PARTIALLY_REFUNDED": "teilweise erstattet",
             "EXPIRED": "abgelaufen", "PENDING": "ausstehend", "AUTHORIZED": "autorisiert", "VOIDED": "annulliert"}
ZAHLART_DE = {"shopify_payments": "Shopify Payments", "shop_cash": "Shop Cash", "paypal": "PayPal", "klarna": "Klarna", "twint": "TWINT",
              "apple_pay": "Apple Pay", "bogus": "Testzahlung", "manual": "manuell", "gift_card": "Geschenkkarte"}
# Beschriftungen der Zusammenfassung — Schreiber und Formelprobe suchen die Zellen über diese Texte (keine festen Adressen)
ZL = {"umsatz": "Umsatz brutto (inkl. Versand)", "erstattet": "– Rückerstattungen an Kundinnen und Kunden",
      "netto": "Einnahmen netto (Umsatz minus Rückerstattungen)", "ausgaben": "Ausgaben total",
      "ergebnis": "Ergebnis (Einnahmen netto abzüglich Ausgaben total)",
      "bestellungen": "Anzahl Bestellungen (bezahlt, ohne Eigenbestellungen)", "kunden": "Anzahl Kundinnen und Kunden (verschiedene, anonym)",
      "eigen": "Nicht gezählt: Eigenbestellungen des Inhabers (Anzahl)",
      "kurs": "Kurs USD → CHF (Annahme dieser Aufstellung)", "wechsel": "Wechselverlust der Karte (Zuschlag auf Beträge in USD)"}
SUMMENZEILE_E = "Summe Kundenbestellungen"
SUMMENZEILE_A = "Gesamtsumme Ausgaben (CHF)"
# Spaltenbreiten (Excel-Zeichen). Gemessen (LibreOffice-PDF): Querformat A4 bei 1,5 cm Rand druckt bis Σ ≈ 169 Zeichen mit 8,0 pt (172: 7,9 · 175: 7,6); Zusammenfassung/Hinweise füllen die Satzbreite A4 hoch (≈ 95).
BREITEN_Z = (76, 19)
BREITEN_E = [10, 14, 10, 9.5, 8, 26, 17, 6.5, 10, 9.5, 9.5, 14, 24]
BREITEN_A = [5, 10, 15.5, 20, 33, 26.5, 9.5, 8.5, 10, 30]
BREITEN_H = (20, 75)
EIGEN_KUNDE = "Inhaber"                                # Spalte «Kunde (anonym)» bei Eigenbestellungen (Spalte «Art» sagt schon «Eigenbestellung»)
GELD = '#,##0.00;-#,##0.00;"–"'                        # Geldbeträge: Null als Strich (ruhiger als 40× «0.00»), Minus mit Vorzeichen
# CJ-Status (Liste «shopping/order/list») auf Deutsch; was hier fehlt, bleibt in der Bemerkung LEER (nie roher englischer Status in einem Papier für eine Behörde)
CJ_STATUS_DE = {"UNSHIPPED": "bezahlt, noch nicht versandt", "SHIPPED": "versandt", "DELIVERED": "geliefert"}
# Arbeitssprache, die in einer Aufstellung für die Kasse nichts verloren hat: Wort/Zeichen → (Bezeichnung, Muster). Das Werkzeug WARNT (stderr), es ändert nichts.
ARBEITSSPRACHE = [("gemessen", r"\bgemessen\b"), ("→", r"→"), ("UTC", r"\bUTC\b"), ("Mail", r"(?<!Zoho )(?<!«)\bMail\b"), ("Balance Due", r"Balance Due")]

Q_ORDERS = '''query($a:String,$q:String){orders(first:100,after:$a,query:$q,sortKey:CREATED_AT){pageInfo{hasNextPage endCursor}nodes{
 name createdAt cancelledAt test displayFinancialStatus
 totalPriceSet{shopMoney{amount currencyCode}} totalRefundedSet{shopMoney{amount}}
 paymentGatewayNames customer{id} shippingAddress{countryCodeV2}
 lineItems(first:50){nodes{quantity}}
 transactions{kind status gateway fees{amount{amount}}}
}}}'''


def eigene_kunden_id():
    p = os.path.join(REPO, "dropship", "_grow_bedingung.txt")
    if os.path.exists(p):
        for z in open(p, encoding="utf-8"):
            if z.startswith("eigene_kunden_id"):
                return z.split("\t", 1)[1].strip()
    return ""


def lokal_datum(iso):
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ZH).date()


def shopify_orders(von, bis):
    import shop_gql
    rows, a = [], None
    while True:
        r = shop_gql.gql(Q_ORDERS, {"a": a, "q": f"created_at:>={(von - dt.timedelta(days=2)).isoformat()}"})
        if r.get("errors") and not r.get("data"):
            raise RuntimeError(str(r["errors"])[:300])
        d = r["data"]["orders"]
        rows += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        a = d["pageInfo"]["endCursor"]
    return [o for o in rows if von <= lokal_datum(o["createdAt"]) <= bis]


def einnahmen_zeilen(orders, eigene_id):
    """→ Liste von Zeilen (dict); Kundennamen kommen nicht vor, Kunden heissen K1, K2, …"""
    kn, out = {}, []
    for o in sorted(orders, key=lambda x: x["createdAt"]):
        kid = (o.get("customer") or {}).get("id") or ""
        eigen = bool(o.get("test")) or (bool(eigene_id) and kid == eigene_id)
        if eigen:
            kunde = EIGEN_KUNDE
        else:
            kn.setdefault(kid or o["name"], f"K{len(kn) + 1}")
            kunde = kn[kid or o["name"]]
        total = float(o["totalPriceSet"]["shopMoney"]["amount"])
        erst = float(((o.get("totalRefundedSet") or {}).get("shopMoney") or {}).get("amount") or 0)
        status = o["displayFinancialStatus"]
        bezahlt = status in ("PAID", "PARTIALLY_REFUNDED", "REFUNDED", "PARTIALLY_PAID")
        gebuehr = 0.0
        for t in o.get("transactions") or []:
            if t.get("status") == "SUCCESS":
                for f in t.get("fees") or []:
                    gebuehr += float(f["amount"]["amount"])
        out.append({
            "datum": lokal_datum(o["createdAt"]), "art": "Eigenbestellung" if eigen else "Kunde", "name": o["name"], "kunde": kunde,
            "land": ((o.get("shippingAddress") or {}).get("countryCodeV2") or ""), "zahlart": ", ".join(o.get("paymentGatewayNames") or []),
            "status": status, "stueck": sum(n["quantity"] for n in (o.get("lineItems") or {}).get("nodes", [])),
            "total": total if bezahlt else 0.0, "erstattet": erst if bezahlt else 0.0, "gebuehr": round(gebuehr, 2) if bezahlt else 0.0,
            "bemerkung": "" if bezahlt else "unbezahlt, keine Einnahme",
        })
    return out


def cj_zeilen(von, bis):
    """CJ-Aufträge mit LX-Nummer, die bezahlt wurden (USD). Nur Lesen."""
    import cj_zahlung_offen as cz
    tok = cz.token()
    alle = []
    for seite in range(1, 8):
        d = cz.cj(f"shopping/order/list?pageNum={seite}&pageSize=100", tok)
        lst = ((d.get("data") or {}).get("list")) or []
        alle += lst
        if len(lst) < 100:
            break
    return cj_aus_liste(alle, von, bis)


def cj_aus_liste(alle, von, bis):
    out = []
    for o in alle:
        nr = str(o.get("orderNum") or "").strip().lstrip("#").upper()
        st = str(o.get("orderStatus") or "")
        if not nr.startswith("LX") or st in UNBEZAHLT or st in TOT:
            continue
        betrag = float(o.get("orderAmount") or 0)
        if betrag <= 0:
            continue
        ds = str(o.get("createDate") or "")[:10]
        try:
            d = dt.date.fromisoformat(ds)
        except ValueError:
            continue
        if von <= d <= bis:
            out.append({"datum": d, "kategorie": "Ware", "anbieter": "CJ Dropshipping", "beschreibung": f"CJ Dropshipping, Auftrag {nr} (Ware und Versand)",
                        "beleg": "CJ-Auftragsübersicht, Auszug auf Verlangen", "betrag": betrag, "waehrung": "USD", "bemerkung": CJ_STATUS_DE.get(st, "")})
    return sorted(out, key=lambda z: (z["datum"], z["beschreibung"]))


VORLAGEN = [
    ("Ware", "CJ-Erstattungen/Streitfälle (als MINUS-Betrag, in USD)", "CJ-Konto → Zahlungsverlauf / Dispute"),
    ("Software", "Shopify-Abo (monatliche Rechnungen)", "Shopify-Admin → Einstellungen → Abrechnung → Rechnungsverlauf (PDF)"),
    ("Software", "Shopify-Apps (z. B. Klaviyo, Judge.me, weitere)", "Rechnungen oder Kartenauszug"),
    ("Software", "Domain luxestyle.ch / E-Mail (Zoho)", "Rechnung des Anbieters"),
    ("Software", "Server (Hetzner)", "Hetzner-Rechnungen"),
    ("Software", "KI- und Werkzeug-Abos (Anthropic/Claude, OpenAI, Gemini, Groq, Kimi, Metricool, OpenSEO, Opus Growth, vidIQ, Higgsfield …)", "Kreditkartenauszug"),
    ("Werbung", "TikTok Ads (altes Konto, Aug.–Sep. 2026)", "TikTok-Ads-Manager → Abrechnung → Rechnungen (Login des alten Kontos)"),
    ("Werbung", "Meta Ads", "Meta-Rechnungen (bisher keine Ausgabe)"),
    ("Übrige", "Weitere Aufwände (Verpackung, Muster, Gebühren, Porto …)", "Beleg"),
    ("Übrige", "", ""), ("Übrige", "", ""), ("Übrige", "", ""),
]


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
# Hilfsfunktionen für Text und Eingaben
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def anbieter_aus_beschreibung(text):
    """Fehlt «anbieter» in einer Ausgabenzeile: Text der Beschreibung bis zum ersten « – » (Gedankenstrich mit Leerzeichen) oder Komma."""
    t = str(text or "").strip()
    stellen = [p for p in (t.find(" – "), t.find(" — "), t.find(",")) if p > 0]
    return t[:min(stellen)].strip() if stellen else t


def status_de(status):
    s = str(status or "")
    return STATUS_DE.get(s, s.replace("_", " ").lower())


def zahlart_de(gateways):
    teile = [p.strip() for p in str(gateways or "").split(",") if p.strip()]
    return ", ".join(ZAHLART_DE.get(p.lower(), p.replace("_", " ")) for p in teile)


def im_repo(pfad):
    """Liegt `pfad` im Repo? Symlinks werden aufgelöst (ein Link nach aussen, der ins Repo zeigt, zählt als Repo)."""
    echt, repo = os.path.realpath(pfad), os.path.realpath(REPO)
    return echt == repo or echt.startswith(repo + os.sep)


def lade_kopf(pfad):
    """Liest die Kopf-Datei (JSON, Schlüssel name/adresse/ahv/ort, alle optional). Verweigert Pfade im Repo. Werte werden NIE ausgegeben —
    Fehlermeldungen nennen höchstens Schlüsselnamen."""
    echt = os.path.realpath(pfad)
    if im_repo(echt):
        raise SystemExit("⛔ Die Kopf-Datei enthält Personendaten und gehört NICHT ins Repo: Datei ausserhalb des Repos ablegen (z. B. /tmp oder Scratchpad).")
    try:
        with open(echt, encoding="utf-8") as fh:
            d = json.load(fh)
    except (OSError, ValueError) as e:
        raise SystemExit(f"⛔ Kopf-Datei nicht lesbar ({type(e).__name__}).")
    if not isinstance(d, dict):
        raise SystemExit("⛔ Kopf-Datei: erwartet ein JSON-Objekt mit den Schlüsseln " + ", ".join(KOPF_SCHLUESSEL) + ".")
    klein = {str(k).strip().lower(): v for k, v in d.items()}
    out = {}
    for k in KOPF_SCHLUESSEL:
        v = klein.get(k)
        if v is None or v == "":
            continue
        if not isinstance(v, str):
            raise SystemExit(f"⛔ Kopf-Datei: «{k}» muss ein Text sein.")
        v = ", ".join(t.strip() for t in v.replace("\r", "\n").split("\n") if t.strip())
        if v:
            out[k] = v
    unbekannt = sorted(k for k in klein if k not in KOPF_SCHLUESSEL)
    if unbekannt:
        print("Hinweis: unbekannte Schlüssel in der Kopf-Datei ignoriert: " + ", ".join(unbekannt))
    return out


def _datum_von(wert):
    if isinstance(wert, dt.datetime):
        return wert.date()
    if isinstance(wert, dt.date):
        return wert
    if isinstance(wert, str) and wert.strip():
        return dt.date.fromisoformat(wert.strip()[:10])
    return None


# Zeichenbreiten von Calibri Regular in Tausendstel Schriftgrösse (gemessen an Carlito, der metrikgleichen Ersatzschrift) — für die Zeilenhöhen mehrzeiliger Zellen
_CAL_ZEICHEN = ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~äöüÄÖÜßéèàçñ«»–—·→…€‹›„“”’‘'
_CAL_BREITEN = (226, 326, 401, 498, 507, 715, 682, 221, 303, 303, 498, 498, 250, 306, 252, 386, 507, 507, 507, 507, 507, 507, 507, 507, 507, 507, 268, 268, 498, 498, 498, 463,
                894, 579, 544, 533, 615, 488, 459, 631, 623, 252, 319, 520, 420, 855, 646, 662, 517, 673, 543, 459, 487, 642, 567, 890, 519, 487, 468, 307, 386, 307, 498, 498,
                291, 479, 525, 423, 525, 498, 305, 471, 525, 230, 239, 455, 230, 799, 525, 527, 525, 525, 349, 391, 335, 525, 452, 715, 433, 453, 395, 314, 460, 314, 498, 479,
                527, 525, 579, 662, 642, 527, 498, 498, 479, 423, 525, 512, 512, 498, 905, 252, 905, 690, 507, 339, 339, 418, 418, 418, 250, 250)
_CAL = dict(zip(_CAL_ZEICHEN, _CAL_BREITEN))


def _zeilenzahl(text, spaltenbreite, einzug=0, groesse=10):
    """Geschätzte Zeilenzahl eines umbrochenen Texts (Calibri, Schriftgrösse `groesse`, Standard 10) in einer Spalte der Excel-Breite `spaltenbreite`: Wort-Umbruch mit den echten
    Zeichenbreiten, Umbruch nur an Leerzeichen und 3 % Sicherheit — lieber eine Zeile zu viel als zu wenig (nichts wird abgeschnitten)."""
    def px(t):
        return sum(_CAL.get(c, 520) for c in t) * groesse * 96 / 72 / 1000
    frei = (spaltenbreite * 7 - 6 - 9 * einzug) * 0.97     # 7 Pixel je Zeichen der Standardschrift, 6 Pixel Zellrand, 9 Pixel je Einzug
    leer = px(" ")
    n = 0
    for absatz in str(text or "").split("\n"):
        n += 1
        zeile = 0.0
        for wort in absatz.split(" "):
            w = px(wort)
            if zeile and zeile + leer + w <= frei:
                zeile += leer + w
            else:
                if zeile:
                    n += 1
                zeile = w
            while zeile > frei:                            # überlanges Wort wird im Notfall gebrochen
                n += 1
                zeile -= frei
    return n


def _zeilenhoehe(paare, linie=12.8):
    """Zeilenhöhe in Punkten für Zellen mit Zeilenumbruch: `paare` = [(Text, Spaltenbreite[, Einzug])]. Einzeilige Zeilen → None (Excel/LibreOffice bestimmen die Höhe
    selbst). Grund: LibreOffice setzt die automatische Höhe mehrzeiliger Zeilen so knapp, dass die letzte Zeile auf der Trennlinie sitzt."""
    mehr = max(_zeilenzahl(*p) for p in paare)
    return None if mehr < 2 else round(linie * mehr + 3, 1)


def _aufgestellt_datum(stand):
    """Datum für «Aufgestellt am …»: der Datumsteil von «stand» (TT.MM.JJJJ …), sonst heute (Schweizer Zeit)."""
    try:
        return dt.datetime.strptime(str(stand)[:10], "%d.%m.%Y").strftime("%d.%m.%Y")
    except ValueError:
        return dt.datetime.now(ZH).strftime("%d.%m.%Y")


def _ohne_anbieter_anfang(beschreibung, anbieter):
    """Beginnt die Beschreibung mit «<Anbieter>, » (oder « – », « — »), fällt dieser Anfang weg: der Name steht schon in der Spalte «Empfänger/Anbieter». Bleibt nichts übrig
    oder ist der Anbieter nicht der Anfang, bleibt die Beschreibung unverändert."""
    for trenner in (", ", " – ", " — "):
        anfang = anbieter + trenner
        if anbieter and beschreibung.startswith(anfang) and beschreibung[len(anfang):].strip():
            return beschreibung[len(anfang):].strip()
    return beschreibung


def _ausgaben_aufbereiten(einnahmen, ausgaben, bis, vorlagen, von=None):
    """Prüft die Ausgabenzeilen, ergänzt «anbieter» (und kürzt dessen Wiederholung am Anfang der Beschreibung), übernimmt einen belegten Frankenbetrag («betrag_chf», nur bei USD),
    hängt die Shopify-Zahlungsgebühren als Monatssummen an, sortiert chronologisch (ohne Datum zuletzt), nummeriert (Nr.) und hängt – nur mit vorlagen=True – die gelben
    Leerzeilen an. → Liste von dict"""
    zeilen = []
    for z in ausgaben or []:
        kat = str(z.get("kategorie") or "").strip()
        kanon = next((k for k in KATEGORIEN if k.casefold() == kat.casefold()), None)
        beschr = str(z.get("beschreibung") or "").strip()
        if kanon is None:
            raise ValueError("Ausgabe «%s»: unbekannte Kategorie «%s» (erlaubt: %s)" % (beschr[:50], kat, ", ".join(KATEGORIEN)))
        waehrung = str(z.get("waehrung") or "CHF").strip().upper()
        if waehrung not in ("CHF", "USD"):
            raise ValueError("Ausgabe «%s»: Währung «%s» wird nicht umgerechnet (erlaubt: CHF, USD)" % (beschr[:50], waehrung))
        betrag = z.get("betrag")
        betrag = None if betrag is None or betrag == "" else float(betrag)
        fest = z.get("betrag_chf")                         # tatsächlich belasteter Frankenbetrag laut Beleg (nur sinnvoll bei USD); sonst gilt der Kurs der Annahmen
        fest = None if fest is None or fest == "" else float(fest)
        if fest is not None:
            if waehrung == "CHF":
                if betrag is None or abs(fest - betrag) > 0.005:
                    raise ValueError("Ausgabe «%s»: «betrag_chf» gilt nur für Beträge in USD (bei CHF ist der Betrag selbst der Frankenbetrag)" % beschr[:50])
                fest = None
            elif betrag is None:
                raise ValueError("Ausgabe «%s»: «betrag_chf» ohne «betrag»" % beschr[:50])
        anbieter = str(z.get("anbieter") or "").strip() or anbieter_aus_beschreibung(beschr)
        zeilen.append({"nr": None, "datum": _datum_von(z.get("datum")), "kategorie": kanon, "anbieter": anbieter,
                       "beschreibung": _ohne_anbieter_anfang(beschr, anbieter), "beleg": str(z.get("beleg") or "").strip(), "betrag": betrag, "fest": fest, "waehrung": waehrung,
                       "bemerkung": str(z.get("bemerkung") or "").strip(), "leer": False, "monat": None})
    # Zahlungsgebühren Shopify Payments: je Monat eine Zeile, Betrag = Formel auf die Spalte «Zahlungsgebühr CHF» des Blatts «Einnahmen» (nur Kundenzeilen).
    # Jeder Monat mit einer Gebühr UNGLEICH null bekommt eine Zeile (auch eine negative Einzelgebühr), sonst ginge die Summe gegen die Spalte «Zahlungsgebühr CHF» nicht auf.
    monate = sorted({(e["datum"].year, e["datum"].month) for e in einnahmen or [] if e.get("art") == "Kunde" and float(e.get("gebuehr") or 0) != 0})
    for j, m in monate:
        letzter = (dt.date(j + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1))
        ab = von is not None and (von.year, von.month) == (j, m) and von.day > 1       # angebrochener erster Monat des Zeitraums
        bis_ = letzter > bis                                                           # angebrochener letzter Monat des Zeitraums
        zusatz = (f" ({von.strftime('%d.%m.')}–{bis.strftime('%d.%m.')})" if ab and bis_ else f" (ab {von.strftime('%d.%m.')})" if ab
                  else f" (bis {bis.strftime('%d.%m.')})" if bis_ else "")
        zeilen.append({"nr": None, "datum": min(letzter, bis), "kategorie": "Zahlungsgebühren", "anbieter": "Shopify Payments",
                       "beschreibung": f"Gebühren auf Kundenzahlungen, {MONATE[m - 1]} {j}{zusatz}",
                       "beleg": f"Shopify-Auszahlungsbericht {MONATE[m - 1]} {j}, auf Verlangen", "betrag": None, "fest": None, "waehrung": "CHF",
                       "bemerkung": "siehe Einnahmen", "leer": False, "monat": (j, m, letzter.day)})
    zeilen.sort(key=lambda z: (z["datum"] is None, z["datum"] or dt.date.min, KATEGORIEN.index(z["kategorie"]), z["anbieter"], z["beschreibung"]))
    for i, z in enumerate(zeilen, 1):
        z["nr"] = i
    if vorlagen:
        for k, b, q in VORLAGEN:
            zeilen.append({"nr": None, "datum": None, "kategorie": k, "anbieter": "", "beschreibung": b, "beleg": q, "betrag": None, "fest": None, "waehrung": "CHF",
                           "bemerkung": "von dir zu ergänzen (Kartenauszug)", "leer": True, "monat": None})
    return zeilen


def _hinweise_vor_dem_speichern(zeilen):
    """Warnungen (Text, nie ein Zelleninhalt — nur Nummern und Stichworte) vor dem Speichern. Das Werkzeug ändert deswegen nichts:
    · Arbeitssprache (gemessen, →, UTC, Mail, Balance Due …) in Beschreibung, Beleg oder Bemerkung — das gehört nicht in ein Papier für die Kasse;
    · keine Ausgabe der Kategorie «Ware»: bei einem Dropshipper wirkt das wie ein vergessener Posten (z. B. wenn --ohne-cj ohne CJ-Zeilen in der extern.json gebaut wurde)."""
    import re
    out = []
    for wort, muster in ARBEITSSPRACHE:
        treffer = {}
        for z in zeilen:
            if z["leer"]:
                continue
            for feld, name in (("beschreibung", "Beschreibung"), ("beleg", "Beleg"), ("bemerkung", "Bemerkung")):
                if re.search(muster, z[feld] or ""):
                    treffer.setdefault(name, []).append(z["nr"])
        if treffer:
            out.append("Hinweis: «%s» (Arbeitssprache) in %s — für die Kasse in ganzen Sätzen umschreiben." % (
                wort, "; ".join("%s Nr. %s" % (n, ", ".join(str(x) for x in nrn[:12]) + (" …" if len(nrn) > 12 else "")) for n, nrn in treffer.items())))
    if not any(z["kategorie"] == "Ware" and not z["leer"] for z in zeilen):
        out.append("Hinweis: keine Ausgabe der Kategorie «Ware» (CJ Dropshipping) — für die Kasse unvollständig? (CJ-Zeilen fehlen: ohne --ohne-cj bauen oder in die extern.json aufnehmen.)")
    return out


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
# Excel
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def schreibe_xlsx(pfad, von, bis, stand, einnahmen, ausgaben, kopf=None, vorlagen=False):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.workbook.properties import CalcProperties
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.worksheet.filters import FilterColumn
    from openpyxl.worksheet.page import PageMargins
    from openpyxl.worksheet.properties import PageSetupProperties

    kopf = {k: str(v) for k, v in (kopf or {}).items() if v}
    zeilen = _ausgaben_aufbereiten(einnahmen, ausgaben, bis, vorlagen, von=von)
    for h in _hinweise_vor_dem_speichern(zeilen):
        print(h, file=sys.stderr)
    hat_fest = any(z.get("fest") is not None for z in zeilen)         # mindestens ein USD-Posten mit belegtem Frankenbetrag

    DATUM = "DD.MM.YYYY"
    DUNKEL, HELL, EINGABE, GELB, GRAU, LINIE = "404040", "EDEDED", "F2F2F2", "FFF4C2", "595959", "D0D0D0"     # GRAU 595959 auf Weiss: Kontrast ≈ 7:1
    RAND_ZOLL = 1.5 / 2.54                                 # Seitenränder 1,5 cm

    def font(size=10, bold=False, italic=False, color="000000"):      # einheitlich Calibri 10/11, Titel 16
        return Font(name="Calibri", size=size, bold=bold, italic=italic, color=color)

    def fuell(farbe):
        return PatternFill("solid", fgColor=farbe)

    unten = Border(bottom=Side(style="thin", color=LINIE))
    rechts = Alignment(horizontal="right", vertical="top")
    mitte = Alignment(horizontal="center", vertical="top")
    links = Alignment(horizontal="left", vertical="top", wrap_text=True)
    links_ein = Alignment(horizontal="left", vertical="top", wrap_text=True, indent=1)     # Text direkt hinter einer Zahlenspalte

    # ---- Geometrie der Einzelblätter (die Zusammenfassung rechnet mit diesen Bereichen) ----------------------------------------------------------------
    e1 = 5                                                 # erste Datenzeile «Einnahmen»
    e2 = e1 + max(len(einnahmen), 1) - 1                   # letzte Datenzeile
    e_ende = e2 + 1                                        # Platzhalterzeile: zählt in den Formeln mit (Zeilen darüber einfügen = Summen wachsen mit)
    e_summe = e_ende + 1
    a1 = 5
    a2 = a1 + max(len(zeilen), 1) - 1
    a_ende = a2 + 1

    def ER(sp):
        return f"Einnahmen!${sp}${e1}:${sp}${e_ende}"

    def AR(sp):
        return f"Ausgaben!${sp}${a1}:${sp}${a_ende}"

    wb = Workbook()
    wb.properties.creator = FIRMA
    wb.properties.lastModifiedBy = FIRMA
    wb.properties.title = TITEL
    wb.calculation = CalcProperties(fullCalcOnLoad=True)

    def druck(ws, quer, bereich, titelzeilen=None, eine_seite=False):
        ws.page_setup.orientation = "landscape" if quer else "portrait"
        ws.page_setup.paperSize = 9                        # A4
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 1 if eine_seite else 0
        ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
        ws.page_margins = PageMargins(left=RAND_ZOLL, right=RAND_ZOLL, top=RAND_ZOLL, bottom=RAND_ZOLL, header=0.25, footer=0.25)
        ws.print_area = bereich
        if titelzeilen:
            ws.print_title_rows = titelzeilen
        for teil, text in ((ws.oddHeader.left, TITEL), (ws.oddHeader.right, "&A"), (ws.oddFooter.center, f"{FIRMA} · Seite &P von &N")):
            teil.text, teil.size, teil.font = text, 9, "Calibri,Regular"
        ws.sheet_view.showGridLines = False

    def tabellenkopf(ws, zeile, titel, ausrichtung, filter_an):
        """Kopfzeile + Autofilter über alle Spalten; der Filterknopf bleibt NUR in den Spalten `filter_an` (1-basiert) — in den übrigen (Zahlen, Freitext) nützt er nichts und
        würde in Excel rechtsbündige Kopftexte überdecken."""
        for i, t in enumerate(titel, 1):
            c = ws.cell(zeile, i, t)
            c.fill, c.font = fuell(DUNKEL), font(10, True, color="FFFFFF")
            h, einzug = ausrichtung.get(i, ("left", 0))
            c.alignment = Alignment(wrap_text=True, vertical="center", horizontal=h, indent=einzug)
        ws.row_dimensions[zeile].height = 30
        ws.auto_filter.filterColumn = [FilterColumn(colId=i - 1, hiddenButton=True, showButton=False) for i in range(1, len(titel) + 1) if i not in filter_an]

    def breiten(ws, werte):
        for i, w in enumerate(werte, 1):
            ws.column_dimensions[get_column_letter(i)].width = w

    # ===================================================================== Zusammenfassung =====================================================================
    wz = wb.active
    wz.title = "Zusammenfassung"
    breiten(wz, BREITEN_Z)
    breite_z = sum(BREITEN_Z)
    zr = {}
    r = 1
    wz.cell(r, 1, TITEL).font = font(16, True)
    wz.row_dimensions[r].height = 26
    r += 1

    def verbinden(text, size, hoehe_pro_zeile):
        """Text über beide Spalten legen (verbunden, umbrochen), wenn er nicht in eine Zeile passt; die Höhe kommt aus der Zeilenzahl mit den echten Zeichenbreiten."""
        n = _zeilenzahl(text, breite_z, groesse=size)
        if n > 1:
            wz.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
            wz.cell(r, 1).alignment = Alignment(wrap_text=True, vertical="top")
            wz.row_dimensions[r].height = round(hoehe_pro_zeile * n + 3, 1)

    def kopfzeile(text, size=11, color="000000", linie=False):
        """Eine Zeile des Briefkopfs; Text, der nicht in die beiden Spalten passt, wird verbunden und umbrochen (nichts wird abgeschnitten)."""
        nonlocal r
        c = wz.cell(r, 1, text)
        c.font = font(size, color=color)
        if linie:
            for sp in (1, 2):
                wz.cell(r, sp).border = Border(bottom=Side(style="medium", color=DUNKEL))
        verbinden(text, size, round(size * 1.3, 1))
        r += 1

    kopfzeile(UNTERTITEL)
    for schluessel, beschriftung in (("name", "Inhaber"), ("adresse", "Adresse"), ("ahv", "AHV-Nummer")):
        if kopf.get(schluessel):
            kopfzeile(f"{beschriftung}: {kopf[schluessel]}")
    kopfzeile(f"Zeitraum: {von.strftime('%d.%m.%Y')} bis {bis.strftime('%d.%m.%Y')}")
    wo = f" in {kopf['ort']}" if kopf.get("ort") else ""
    kopfzeile(f"Aufgestellt{wo} am {_aufgestellt_datum(stand)}, Stand der Daten {stand}", size=10, color=GRAU, linie=True)
    r += 1

    def band(titel, spalte_b="CHF"):
        nonlocal r
        for c in (1, 2):
            wz.cell(r, c).fill = fuell(DUNKEL)
        wz.cell(r, 1, titel).font = font(10, True, color="FFFFFF")
        if spalte_b:
            b = wz.cell(r, 2, spalte_b)
            b.font, b.alignment = font(10, True, color="FFFFFF"), Alignment(horizontal="right")
        r += 1

    def posten(schluessel, label, wert, fmt=GELD, fett=False, summe=False, gross=False, eingabe=False):
        nonlocal r
        a, b = wz.cell(r, 1, label), wz.cell(r, 2, wert)
        a.font = font(11 if gross else 10, fett)
        b.font, b.number_format, b.alignment = font(11 if gross else 10, fett), fmt, Alignment(horizontal="right")
        for c in (a, b):
            c.border = Border(bottom=Side(style="thin", color=LINIE), top=Side(style="thin", color=DUNKEL) if summe else None)
        if gross:
            a.fill = b.fill = fuell(HELL)
            for c in (a, b):
                c.border = Border(top=Side(style="medium", color=DUNKEL), bottom=Side(style="double", color=DUNKEL))
        if eingabe:
            b.fill = fuell(EINGABE)
            b.border = Border(left=Side(style="thin", color=GRAU), right=Side(style="thin", color=GRAU), top=Side(style="thin", color=GRAU), bottom=Side(style="thin", color=GRAU))
        zr[schluessel] = r
        r += 1

    band("EINNAHMEN")
    posten("umsatz", ZL["umsatz"], f'=SUMIFS({ER("I")},{ER("B")},"Kunde")')
    posten("erstattet", ZL["erstattet"], f'=SUMIFS({ER("J")},{ER("B")},"Kunde")')
    posten("netto", ZL["netto"], f"=B{zr['umsatz']}-B{zr['erstattet']}", fett=True, summe=True)
    r += 1
    band("AUSGABEN")
    erste = r
    for kat, label in AUSGABEN_BLOCK:
        posten("aus_" + kat, label, f'=SUMIFS({AR("I")},{AR("C")},"{kat}")')
    posten("ausgaben", ZL["ausgaben"], f"=SUM(B{erste}:B{r - 1})", fett=True, summe=True)
    r += 1
    band("ERGEBNIS")
    posten("ergebnis", ZL["ergebnis"], f"=B{zr['netto']}-B{zr['ausgaben']}", fett=True, gross=True)
    r += 1
    band("KENNZAHLEN", "Anzahl")
    posten("bestellungen", ZL["bestellungen"], f'=COUNTIFS({ER("B")},"Kunde",{ER("I")},">0")', fmt="0")
    bk, ik, dk = ER("B"), ER("I"), ER("D")
    posten("kunden", ZL["kunden"], f'=SUMPRODUCT((({bk}="Kunde")*({ik}>0))/(COUNTIFS({dk},{dk}&"",{bk},"Kunde",{ik},">0")+((({bk}="Kunde")*({ik}>0))=0)))', fmt="0")
    posten("eigen", ZL["eigen"], f'=COUNTIFS({ER("B")},"Eigenbestellung")', fmt="0")
    r += 1
    band("ANNAHMEN", "Wert")
    posten("kurs", ZL["kurs"], USD_CHF, fmt="0.00000", eingabe=True)
    posten("wechsel", ZL["wechsel"], WECHSEL, fmt="0.0%", eingabe=True)

    def notiz(text):
        """Kleingedruckter Satz über beide Spalten (verbunden, grau kursiv) — nie ein Einzelwort in einer zweiten Zeile."""
        nonlocal r
        c = wz.cell(r, 1, text)
        c.font, c.alignment = font(10, italic=True, color=GRAU), Alignment(wrap_text=True, vertical="top")
        wz.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        h = _zeilenhoehe([(text, breite_z)])
        if h:
            wz.row_dimensions[r].height = h
        r += 1

    notiz("Die Annahmen gelten für Beträge in US-Dollar, soweit der Beleg keinen Frankenbetrag nennt (Blatt «Ausgaben»)." if hat_fest
          else "Die Annahmen gelten für Beträge in US-Dollar; die Umrechnung steht im Blatt «Ausgaben».")
    r += 1
    zr["rechnungsart"] = r
    notiz(RECHNUNGSART)
    druck(wz, False, f"A1:B{r - 1}", eine_seite=True)

    kurs_ref = f"Zusammenfassung!$B${zr['kurs']}"
    wechsel_ref = f"Zusammenfassung!$B${zr['wechsel']}"

    # ======================================================================== Einnahmen ========================================================================
    we = wb.create_sheet("Einnahmen")
    breiten(we, BREITEN_E)
    we.cell(1, 1, "Einnahmen — Bestellungen im Onlineshop " + FIRMA).font = font(16, True)
    we.row_dimensions[1].height = 26
    we.cell(2, 1, f"Zeitraum {von.strftime('%d.%m.%Y')} bis {bis.strftime('%d.%m.%Y')} · Beträge in CHF · Kundinnen und Kunden anonym (K1, K2 …) · "
                  "Eigenbestellungen (grau, kursiv) zählen nicht").font = font(10, italic=True, color=GRAU)
    tabellenkopf(we, 4, ["Datum", "Art", "Bestellung", "Kunde (anonym)", "Land", "Zahlart", "Status", "Stück", "Total CHF", "Erstattet CHF", "Netto CHF",
                         "Zahlungsgebühr CHF", "Bemerkung"], {8: ("right", 0), 9: ("right", 0), 10: ("right", 0), 11: ("right", 0), 12: ("right", 0), 13: ("left", 1)},
                 filter_an=(1, 2, 5, 6, 7))               # Datum, Art, Land, Zahlart, Status
    for i, z in enumerate(einnahmen):
        rr = e1 + i
        eigen = z["art"] == "Eigenbestellung"
        f = font(10, italic=eigen, color=GRAU if eigen else "000000")
        bem = z["bemerkung"] or ("zählt nicht als Einnahme" if eigen else "")
        werte = [z["datum"], z["art"], z["name"], z["kunde"], z["land"], zahlart_de(z["zahlart"]), status_de(z["status"]), z["stueck"],
                 z["total"], z["erstattet"], f"=I{rr}-J{rr}", z["gebuehr"], bem]
        for col, w in enumerate(werte, 1):
            c = we.cell(rr, col, w if w != "" else None)
            c.font, c.border = f, unten
            c.alignment = rechts if col in (8, 9, 10, 11, 12) else (links_ein if col == 13 else links)
            if col == 1:
                c.number_format = DATUM
            elif col in (9, 10, 11, 12):
                c.number_format = GELD
        h = _zeilenhoehe([(werte[3], BREITEN_E[3]), (werte[5], BREITEN_E[5]), (werte[6], BREITEN_E[6]), (werte[12], BREITEN_E[12], 1)])
        if h:
            we.row_dimensions[rr].height = h
    for col in range(1, 14):
        c = we.cell(e_summe, col)
        c.fill, c.font = fuell(HELL), font(10, True)
        c.border = Border(top=Side(style="thin", color=DUNKEL), bottom=Side(style="double", color=DUNKEL))
    we.cell(e_summe, 1, SUMMENZEILE_E + " (ohne Eigenbestellungen und nicht bezahlte Bestellungen)")
    we.cell(e_summe, 8, f'=SUMIFS($H${e1}:$H${e_ende},$B${e1}:$B${e_ende},"Kunde",$I${e1}:$I${e_ende},">0")').number_format = "0"
    for col, sp in ((9, "I"), (10, "J"), (11, "K"), (12, "L")):
        we.cell(e_summe, col, f'=SUMIFS(${sp}${e1}:${sp}${e_ende},$B${e1}:$B${e_ende},"Kunde")').number_format = GELD
    for col in range(8, 13):
        we.cell(e_summe, col).alignment = Alignment(horizontal="right")
    we.freeze_panes = f"A{e1}"
    we.auto_filter.ref = f"A4:M{e2}"
    druck(we, True, f"A1:M{e_summe}", titelzeilen="4:4")

    # ======================================================================== Ausgaben =========================================================================
    wa = wb.create_sheet("Ausgaben")
    breiten(wa, BREITEN_A)
    wa.cell(1, 1, "Ausgaben — Belegliste").font = font(16, True)
    wa.row_dimensions[1].height = 26
    wa.cell(2, 1, f"Zeitraum {von.strftime('%d.%m.%Y')} bis {bis.strftime('%d.%m.%Y')} · chronologisch · Beträge in USD sind mit Kurs und Wechselverlust der "
                  "Zusammenfassung umgerechnet" + (" (ausser wo der Beleg den Frankenbetrag nennt)" if hat_fest else "") + " · Belege im Anhang nach Nr. geordnet").font = font(10, italic=True, color=GRAU)
    tabellenkopf(wa, 4, ["Nr.", "Datum", "Kategorie", "Empfänger/Anbieter", "Zahlungsgrund (Beschreibung)", "Beleg (Datei und Seite im Anhang)",
                         "Betrag Original", "Währung", "Betrag CHF", "Bemerkung"], {1: ("center", 0), 7: ("right", 0), 8: ("center", 0), 9: ("right", 0), 10: ("left", 1)},
                 filter_an=(2, 3, 4))                       # Datum, Kategorie, Empfänger/Anbieter
    for i, z in enumerate(zeilen):
        rr = a1 + i
        if z["monat"]:
            j, m, letzter = z["monat"]
            original = (f'=SUMIFS(Einnahmen!$L${e1}:$L${e_ende},Einnahmen!$B${e1}:$B${e_ende},"Kunde",'
                        f'Einnahmen!$A${e1}:$A${e_ende},">="&DATE({j},{m},1),Einnahmen!$A${e1}:$A${e_ende},"<="&DATE({j},{m},{letzter}))')
        else:
            original = z["betrag"]
        if z.get("fest") is not None:                      # belasteter Frankenbetrag laut Beleg: fest, der USD-Betrag bleibt in «Betrag Original» sichtbar
            chf = z["fest"]
        else:
            chf = f'=IF(G{rr}="","",IF(H{rr}="USD",ROUND(G{rr}*{kurs_ref}*(1+{wechsel_ref}),2),G{rr}))'
        werte = [z["nr"], z["datum"], z["kategorie"], z["anbieter"], z["beschreibung"], z["beleg"], original, z["waehrung"], chf, z["bemerkung"]]
        for col, w in enumerate(werte, 1):
            c = wa.cell(rr, col, w if w != "" else None)
            c.font, c.border = font(10), unten
            c.alignment = {1: mitte, 7: rechts, 8: mitte, 9: rechts, 10: links_ein}.get(col, links)
            if col == 2:
                c.number_format = DATUM
            elif col in (7, 9):
                c.number_format = GELD
            if z["leer"]:
                c.fill = fuell(GELB)
        h = _zeilenhoehe([(werte[2], BREITEN_A[2]), (werte[3], BREITEN_A[3]), (werte[4], BREITEN_A[4]), (werte[5], BREITEN_A[5]), (werte[9], BREITEN_A[9], 1)])
        if h:
            wa.row_dimensions[rr].height = h
    dv_kat = DataValidation(type="list", formula1='"' + ",".join(KATEGORIEN) + '"', allow_blank=True, showErrorMessage=True,
                            errorTitle="Kategorie", error="Bitte eine Kategorie aus der Liste wählen.")
    dv_wae = DataValidation(type="list", formula1='"CHF,USD"', allow_blank=True, showErrorMessage=True, errorTitle="Währung", error="Erlaubt sind CHF und USD.")
    wa.add_data_validation(dv_kat)
    wa.add_data_validation(dv_wae)
    dv_kat.add(f"C{a1}:C{a_ende}")
    dv_wae.add(f"H{a1}:H{a_ende}")
    # Summe je Kategorie und Gesamtsumme
    rr = a_ende + 2
    for col in range(1, 11):
        wa.cell(rr, col).fill = fuell(DUNKEL)
    wa.cell(rr, 1, "Summe nach Kategorie").font = font(10, True, color="FFFFFF")
    wa.cell(rr, 9, "Betrag CHF").font = font(10, True, color="FFFFFF")
    wa.cell(rr, 9).alignment = Alignment(horizontal="right")
    rr += 1
    erste_k = rr
    for kat, label in AUSGABEN_BLOCK:
        wa.cell(rr, 3, kat).font = font(10, True)
        if label != kat:                                    # die Beschriftung nur, wo sie etwas Neues sagt (nicht «Werbung | Werbung»)
            wa.cell(rr, 4, label).font = font(10)
        c = wa.cell(rr, 9, f"=SUMIFS($I${a1}:$I${a_ende},$C${a1}:$C${a_ende},$C{rr})")
        c.font, c.number_format, c.alignment = font(10), GELD, Alignment(horizontal="right")
        for col in range(1, 11):
            wa.cell(rr, col).border = unten
        rr += 1
    for col in range(1, 11):
        c = wa.cell(rr, col)
        c.fill, c.border = fuell(HELL), Border(top=Side(style="thin", color=DUNKEL), bottom=Side(style="double", color=DUNKEL))
    wa.cell(rr, 1, SUMMENZEILE_A).font = font(10, True)       # am Tabellenrand (läuft über die leeren Zellen nach rechts)
    c = wa.cell(rr, 9, f"=SUM(I{erste_k}:I{rr - 1})")
    c.font, c.number_format, c.alignment = font(10, True), GELD, Alignment(horizontal="right")
    a_summe = rr
    wa.freeze_panes = f"A{a1}"
    wa.auto_filter.ref = f"A4:J{a2}"
    druck(wa, True, f"A1:J{a_summe}", titelzeilen="4:4")

    # ======================================================================== Hinweise =========================================================================
    wh = wb.create_sheet("Hinweise")
    breiten(wh, BREITEN_H)
    wh.cell(1, 1, "Hinweise zur Aufstellung").font = font(16, True)
    wh.row_dimensions[1].height = 26
    usd_text = ("Rechnungen in US-Dollar, vor allem des Lieferanten CJ Dropshipping, sind mit dem Kurs und dem Wechselverlust der Kreditkarte umgerechnet, die auf dem Blatt "
                "«Zusammenfassung» unter «Annahmen» stehen. Der Betrag in der Originalwährung bleibt in der Spalte «Betrag Original» sichtbar. "
                + ("Wo der Beleg den tatsächlich belasteten Frankenbetrag nennt, ist dieser in der Spalte «Betrag CHF» übernommen. " if hat_fest else "")
                + "Die tatsächliche Belastung der Karte kann geringfügig abweichen.")
    hin = [
        ("Rechnungsart", "Diese Aufstellung ist eine Einnahmen-/Ausgabenrechnung eines Einzelunternehmens (Onlineshop LuxeStyle CH, luxestyle.ch). Sie folgt dem "
                         "Zufluss-/Abflussprinzip: Als Einnahmen erfasst sind die bezahlten Bestellungen, als Ausgaben die bezahlten Aufwände. Alle Beträge sind in "
                         "Schweizer Franken (CHF) angegeben; ein Strich (–) steht für null."),
        ("Datenquelle und Zeitraum", f"Die Einnahmen stammen aus den Bestellungen des Onlineshops (Shopify) vom {von.strftime('%d.%m.%Y')} bis {bis.strftime('%d.%m.%Y')}; "
                                     "massgebend ist das Datum der Bestellung nach Schweizer Zeit. Die Ausgaben sind im Blatt «Ausgaben» einzeln aufgeführt und nach Datum geordnet."),
        ("Kundschaft", "Kundinnen und Kunden erscheinen aus Datenschutzgründen nicht mit Namen, sondern als K1, K2 und so weiter; dieselbe Nummer bezeichnet dieselbe Person. "
                       "Die Zuordnung der Nummern zu den Namen kann auf Verlangen der Kasse nachgereicht werden."),
        ("Eigenbestellungen", "Eigenbestellungen des Inhabers selbst sind im Blatt «Einnahmen» grau und kursiv gekennzeichnet. Sie zählen weder als Einnahme noch in den Kennzahlen."),
        ("Rückerstattungen", "Rückerstattungen an Kundinnen und Kunden sind je Bestellung ausgewiesen und von den Einnahmen abgezogen. Bestellungen, die nicht bezahlt wurden oder abgelaufen "
                             "sind, bleiben sichtbar, bringen aber keine Einnahme."),
        ("Zahlungsgebühren", "Die Gebühren des Zahlungsdienstes (Shopify Payments) stammen aus den einzelnen Zahlungsvorgängen. Sie sind je Bestellung im Blatt «Einnahmen» und als "
                             "Monatssumme im Blatt «Ausgaben» ausgewiesen."),
        ("Rechnungen in US-Dollar", usd_text),
        ("Mehrwertsteuer", "Die Aufwände sind Bruttobeträge, einschliesslich einer allfälligen Mehrwertsteuer der Lieferanten (kein Vorsteuerabzug). Auf den Einnahmen ist keine "
                           "Mehrwertsteuer ausgewiesen, da der Umsatz unter der Grenze für die Steuerpflicht liegt."),
        ("Belege", "Die Belege zu den Ausgaben liegen im Anhang und sind nach der Nummer in der Spalte «Nr.» des Blatts «Ausgaben» geordnet. Wo «auf Verlangen» steht, "
                   "wird der Beleg nachgereicht."),
    ]
    for i, (thema, text) in enumerate(hin, 3):
        a, b = wh.cell(i, 1, thema), wh.cell(i, 2, text)
        a.font, b.font = font(10, True), font(10)
        a.alignment = Alignment(wrap_text=True, vertical="top")
        b.alignment = Alignment(wrap_text=True, vertical="top", indent=1)
        for c in (a, b):
            c.border = unten
        h = _zeilenhoehe([(thema, BREITEN_H[0]), (text, BREITEN_H[1], 1)])
        if h:
            wh.row_dimensions[i].height = h
    druck(wh, False, f"A1:B{2 + len(hin)}")

    wb.active = 0
    wb.save(pfad)
    _werte_einbetten(pfad)
    return pfad


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
# LibreOffice: nachrechnen, Zwischenwerte einbetten, Formelprobe
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
_TEMP_ORDNER = []


def _aufraeumen():
    import shutil
    for d in _TEMP_ORDNER:
        shutil.rmtree(d, ignore_errors=True)


atexit.register(_aufraeumen)


def _lo():
    import shutil
    return shutil.which("soffice") or shutil.which("libreoffice")


def _lo_befehl(so, profil, ziel, pfade, outdir, which=None):
    """Kommandozeile für LibreOffice (eigenes Profil, ohne Oberfläche). `nice` und `timeout` stehen nur davor, wenn es sie im PATH gibt — sonst startet LibreOffice direkt."""
    import shutil
    which = which or shutil.which
    vor = ([which("nice"), "-n", "15"] if which("nice") else []) + ([which("timeout"), "150"] if which("timeout") else [])
    return vor + [so, f"-env:UserInstallation=file://{profil}", "--headless", "--norestore", "--convert-to", ziel, "--outdir", outdir, *pfade]


def _libreoffice(ziel, pfade, outdir):
    """Konvertiert mit LibreOffice in einem EIGENEN Profil (stört andere Läufe nicht). → True wenn der Aufruf sauber endete, False wenn LibreOffice fehlt, nicht startbar ist,
    mit Fehler endet oder die Zeitgrenze riss (best effort: nie ein Absturz; `nice`/`timeout` werden nur benutzt, wenn es sie gibt — die Zeitgrenze gilt sonst über Python selbst)."""
    import shutil
    import signal
    import subprocess
    import tempfile
    so = _lo()
    if not so:
        return False
    prof = tempfile.mkdtemp(prefix="ak_lo_profil_")
    os.makedirs(os.path.join(prof, "user"), exist_ok=True)
    with open(os.path.join(prof, "user", "registrymodifications.xcu"), "w", encoding="utf-8") as fh:     # LibreOffice rechnet beim Laden IMMER neu (sonst traut es zwischengespeicherten Werten)
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<oor:items xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema" '
                 'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">\n<item oor:path="/org.openoffice.Office.Calc/Formula/Load"><prop oor:name="OOXMLRecalcMode" oor:op="fuse">'
                 '<value>0</value></prop></item>\n</oor:items>\n')
    cmd = _lo_befehl(so, prof, ziel, pfade, outdir)
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            p.communicate(timeout=170)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, signal.SIGKILL)               # die ganze Prozessgruppe (soffice startet einen Kindprozess)
            except OSError:
                pass
            p.communicate()
        return p.returncode == 0
    except OSError:                                        # Programm nicht startbar (z. B. Pfad weg, kein Recht)
        return False
    finally:
        shutil.rmtree(prof, ignore_errors=True)


def _nachrechnen(pfade):
    """Rechnet Excel-Dateien mit LibreOffice nach. → (Liste der neu gerechneten Pfade | None, Hinweis)"""
    import tempfile
    if not _lo():
        return None, "LibreOffice fehlt"
    out = tempfile.mkdtemp(prefix="ak_recalc_")
    _TEMP_ORDNER.append(out)
    _libreoffice("xlsx", list(pfade), out)
    neu = [os.path.join(out, os.path.basename(p)) for p in pfade]
    if not all(os.path.exists(n) for n in neu):
        return None, "LibreOffice lieferte keine Datei"
    return neu, ""


def _werte_einbetten(pfad):
    """Legt die von LibreOffice nachgerechneten Ergebnisse als Zwischenwerte in die Formelzellen (die Formeln bleiben unverändert). Grund: Excel im
    geschützten Modus, Vorschaufenster und Handy-Viewer rechnen nicht selbst und zeigten sonst leere Summen. Best effort: ohne LibreOffice bleibt die Datei,
    wie sie ist. → True wenn eingebettet"""
    import re
    import zipfile
    from xml.sax.saxutils import escape
    from openpyxl import load_workbook
    neu, _ = _nachrechnen([pfad])
    if neu is None:
        return False
    gerechnet = load_workbook(neu[0], data_only=True)
    if _fehlerzellen(gerechnet):
        return False                                       # Fehlerwerte werden nicht zwischengespeichert; die Formelprobe meldet sie
    namen = load_workbook(pfad).sheetnames
    muster = re.compile(r'<c r="([A-Z]+[0-9]+)"([^>]*)><f>(.*?)</f>(?:<v\s*/>|<v></v>)</c>', re.S)
    tmp = pfad + ".tmp"
    with zipfile.ZipFile(pfad) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            daten = zin.read(item.filename)
            m = re.fullmatch(r"xl/worksheets/sheet(\d+)\.xml", item.filename)
            if m:
                blatt = gerechnet[namen[int(m.group(1)) - 1]]

                def setze(tr):
                    ref, formel = tr.group(1), tr.group(3)
                    attrs = re.sub(r'\s+t="[^"]*"', "", tr.group(2))
                    wert = blatt[ref].value
                    if isinstance(wert, (int, float)) and not isinstance(wert, bool):
                        return f'<c r="{ref}"{attrs}><f>{formel}</f><v>{wert!r}</v></c>'
                    return f'<c r="{ref}"{attrs} t="str"><f>{formel}</f><v>{escape("" if wert is None else str(wert))}</v></c>'
                daten = muster.sub(setze, daten.decode("utf-8")).encode("utf-8")
            zout.writestr(item, daten)
    os.replace(tmp, pfad)
    return True


def _zeile_suchen(ws, beginnt, spalte=1):
    """Zellen suchen statt feste Adressen: Zeilennummer der ersten Zelle in `spalte`, deren Text mit `beginnt` anfängt (Gross-/Kleinschreibung egal)."""
    b = beginnt.casefold()
    for row in ws.iter_rows(min_col=spalte, max_col=spalte):
        c = row[0]
        if isinstance(c.value, str) and c.value.casefold().startswith(b):
            return c.row
    return None


def _kennzahlen(wb):
    """Liest die Zusammenfassung eines nachgerechneten Excels über ihre Beschriftungen. → dict"""
    z = wb["Zusammenfassung"]

    def w(label):
        r = _zeile_suchen(z, label)
        return z.cell(r, 2).value if r else None

    k = {n: w(ZL[n]) for n in ZL}
    k["kat"] = {kat: w(label) for kat, label in AUSGABEN_BLOCK}
    ea, aa = wb["Einnahmen"], wb["Ausgaben"]
    re_ = _zeile_suchen(ea, SUMMENZEILE_E)
    k["einnahmen_summe"] = {sp: ea[f"{sp}{re_}"].value for sp in "HIJKL"} if re_ else None
    ra = _zeile_suchen(aa, SUMMENZEILE_A)
    k["ausgaben_summe"] = aa[f"I{ra}"].value if ra else None
    return k


def _fehlerzellen(wb):
    return [f"{ws.title}!{c.coordinate}={c.value}" for ws in wb for row in ws.iter_rows() for c in row
            if isinstance(c.value, str) and c.value[:2] in ("#D", "#V", "#N", "#R", "#E") and c.value.endswith(("!", "?", "A"))]


def _nahe(a, b, eps=0.006):
    return isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) <= eps


def formelprobe(pfad):
    """Rechnet das Excel mit LibreOffice nach, sucht Formelfehler (#DIV/0!, #VALUE!, #NAME? …) und prüft die Summen gegeneinander. → (ok, Text)"""
    neu, grund = _nachrechnen([pfad])
    if neu is None:
        return None, ("LibreOffice fehlt — Formelprobe übersprungen" if grund == "LibreOffice fehlt" else grund)
    from openpyxl import load_workbook
    wb = load_workbook(neu[0], data_only=True)
    fehler = _fehlerzellen(wb)
    if fehler:
        return False, "Formelfehler: " + "; ".join(fehler[:6])
    if not all(b in wb.sheetnames for b in ("Zusammenfassung", "Einnahmen", "Ausgaben")):
        return False, "Formelprobe: Blätter «Zusammenfassung», «Einnahmen», «Ausgaben» erwartet (gefunden: %s)" % ", ".join(wb.sheetnames)
    k = _kennzahlen(wb)
    if None in (k["umsatz"], k["erstattet"], k["netto"], k["ausgaben"], k["ergebnis"], k["kunden"]):
        return False, "Formelprobe: Zusammenfassung unvollständig (Beschriftung nicht gefunden)"
    abw = []
    if not _nahe(k["netto"], k["umsatz"] - k["erstattet"]):
        abw.append("Netto ≠ Umsatz − Erstattungen")
    if not _nahe(k["ausgaben"], sum(v or 0 for v in k["kat"].values())):
        abw.append("Ausgaben total ≠ Summe der Kategorien")
    if not _nahe(k["ergebnis"], k["netto"] - k["ausgaben"]):
        abw.append("Ergebnis ≠ Netto − Ausgaben")
    es = k["einnahmen_summe"]
    if es is None or not _nahe(es["I"], k["umsatz"]) or not _nahe(es["J"], k["erstattet"]) or not _nahe(es["K"], k["netto"]):
        abw.append("Summenzeile Einnahmen ≠ Zusammenfassung")
    if not _nahe(k["ausgaben_summe"], k["ausgaben"]):
        abw.append("Gesamtsumme Ausgaben ≠ Zusammenfassung")
    if abw:
        return False, "Formelprobe: Abweichung: " + "; ".join(abw)
    return True, ("Formelprobe ok: Umsatz %.2f, Netto %.2f, Ausgaben %.2f, Ergebnis %.2f, Kunden %d" % (k["umsatz"], k["netto"], k["ausgaben"], k["ergebnis"], k["kunden"]))


def bauen(von, bis, pfad, extern=None, mit_cj=True, kopf=None, vorlagen=False):
    stand = dt.datetime.now(ZH).strftime("%d.%m.%Y %H:%M")
    eig = eigene_kunden_id()
    ein = einnahmen_zeilen(shopify_orders(von, bis), eig)
    aus = []
    if mit_cj:
        aus += cj_zeilen(von, bis)
    if extern:
        with open(extern, encoding="utf-8") as fh:
            for z in json.load(fh).get("ausgaben", []):
                z = dict(z)
                z["datum"] = dt.date.fromisoformat(str(z["datum"])[:10]) if z.get("datum") else None
                aus.append(z)
    schreibe_xlsx(pfad, von, bis, stand, ein, aus, kopf=kopf, vorlagen=vorlagen)
    k = [z for z in ein if z["art"] == "Kunde" and z["total"] > 0]
    return {"bestellungen_kunden": len(k), "brutto": round(sum(z["total"] for z in k), 2), "erstattet": round(sum(z["erstattet"] for z in k), 2),
            "eigen": sum(1 for z in ein if z["art"] == "Eigenbestellung"), "cj_auftraege": sum(1 for z in aus if z["kategorie"] == "Ware"), "ausgaben_zeilen": len(aus),
            "kopf": bool(kopf), "vorlagen": bool(vorlagen)}


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
# Selbsttest
# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def selbsttest():
    """Selbsttest ohne die Warnungen der Testdaten auf stderr (die Warnungen selbst werden im Test geprüft); der Temp-Ordner verschwindet auch nach einem Absturz."""
    import io
    import shutil
    import tempfile
    alt = sys.stderr
    sys.stderr = io.StringIO()
    tmp = tempfile.mkdtemp(prefix="ak_test_")
    try:
        return _selbsttest(tmp)
    finally:
        sys.stderr = alt
        shutil.rmtree(tmp, ignore_errors=True)


def _selbsttest(tmp):
    import contextlib
    import io
    import re
    import shutil
    import subprocess
    import zipfile
    from decimal import Decimal, ROUND_HALF_UP
    from openpyxl import load_workbook

    f = []

    def ok(name, ist, soll):
        if ist != soll:
            f.append(f"{name}: {ist!r} != {soll!r}")

    def wahr(name, bedingung):
        if not bedingung:
            f.append(f"{name}: nicht erfüllt")

    def versuche(fn):                                       # Ausnahme als Text zurückgeben: ein Fehler im Werkzeug soll als Prüfmeldung erscheinen, nicht als Absturz des Tests
        try:
            return fn()
        except Exception as e:
            return f"{type(e).__name__}: {e}"

    def r2(x):                                              # wie Excel ROUND(x;2): kaufmännisch
        return float(Decimal(repr(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

    # Testwerte sind erfunden und als Test erkennbar (keine echten Personendaten)
    T_NAME, T_ADR, T_AHV, T_ORT = "TESTNAME TESTFAMILIE", "TESTSTRASSE 1, 0000 TESTORT", "756.0000.0000.00", "TESTORTSCHAFT"
    T_ALLE = (T_NAME, T_ADR, T_AHV, T_ORT)
    T_ADR_LANG = "TESTSTRASSE 1, " + ", ".join(f"TESTZUSATZ{i}" for i in range(1, 15)) + ", 0000 TESTORT"      # länger als die Spalten breit sind
    # Vorgaben aus dem Auftrag im Wortlaut — absichtlich NICHT aus den Konstanten des Werkzeugs gelesen
    S_TITEL = "Aufstellung der Einnahmen und Ausgaben"
    S_UNTER = "Einzelunternehmen — Onlineshop LuxeStyle CH (luxestyle.ch)"
    S_ART = "Einnahmen-/Ausgabenrechnung nach Zufluss-/Abflussprinzip, Beträge in CHF, ohne Mehrwertsteuer"
    S_FUSS = "LuxeStyle CH · Seite &P von &N"
    S_AUSGABEN = ["Ware und Versand CJ Dropshipping", "Zahlungsgebühren", "Werbung", "Software, Abos, Server, Domain", "Übrige Aufwände"]

    # ---- 1. Einnahmen: Anonymisierung, Eigenbestellung, unbezahlt, Zeitzone -------------------------------------------------------------------------------
    def bestellung(nr, erstellt, status, total, erst, kunde, land, menge, gebuehr=None, gate=("shopify_payments",)):
        return {"name": f"#{nr}", "createdAt": erstellt, "test": False, "displayFinancialStatus": status, "totalPriceSet": {"shopMoney": {"amount": total}},
                "totalRefundedSet": {"shopMoney": {"amount": erst}}, "paymentGatewayNames": list(gate), "customer": {"id": f"gid://shopify/Customer/{kunde}"},
                "shippingAddress": {"countryCodeV2": land} if land else None, "lineItems": {"nodes": [{"quantity": menge}]},
                "transactions": [{"kind": "SALE", "status": "SUCCESS", "fees": [{"amount": {"amount": gebuehr}}]}] if gebuehr else []}

    orders = [
        bestellung(1001, "2026-06-20T10:00:00Z", "PAID", "50.00", "0.0", 1, "CH", 2, "1.60"),
        bestellung(1002, "2026-07-01T10:00:00Z", "REFUNDED", "30.00", "30.00", 2, "CH", 1, "1.00"),
        bestellung(1003, "2026-07-02T10:00:00Z", "PAID", "20.00", "0", 9, "CH", 1, "0.90", gate=("shop_cash", "shopify_payments")),     # Eigenbestellung MIT Gebühr: zählt nirgends
        bestellung(1004, "2026-07-03T10:00:00Z", "EXPIRED", "99.00", "0", 3, None, 1, "0.70", gate=()),                              # abgelaufen MIT Gebühr: zählt nirgends
        bestellung(1005, "2026-07-03T23:30:00Z", "PAID", "10.00", "0", 1, "LI", 1),
        bestellung(1006, "2026-12-05T10:00:00Z", "PAID", "40.00", "0", 4, "CH", 1, "1.50"),
    ]
    z = einnahmen_zeilen(orders, "gid://shopify/Customer/9")
    ok("Zeilen", len(z), 6)
    ok("Art Kunde", [x["art"] for x in z], ["Kunde", "Kunde", "Eigenbestellung", "Kunde", "Kunde", "Kunde"])
    ok("Kunden anonym, derselbe Kunde = dieselbe Nummer; Eigenbestellung heisst nur «Inhaber»", [x["kunde"] for x in z], ["K1", "K2", "Inhaber", "K3", "K1", "K4"])
    ok("unbezahlt = 0, Bemerkung ohne Arbeitsjargon", (z[3]["total"], z[3]["status"], z[3]["bemerkung"]), (0.0, "EXPIRED", "unbezahlt, keine Einnahme"))
    ok("Gebühr", z[0]["gebuehr"], 1.6)
    ok("Gebühr der Eigenbestellung steht in ihrer Zeile, die der abgelaufenen Bestellung nicht", (z[2]["gebuehr"], z[3]["gebuehr"]), (0.9, 0.0))
    ok("Datum nach Schweizer Zeit (23:30 UTC am 03.07. = 04.07. 01:30)", z[4]["datum"], dt.date(2026, 7, 4))
    ok("Stück", z[0]["stueck"], 2)
    ok("keine E-Mail im Ergebnis", "@" in json.dumps(z, default=str), False)

    # ---- 2. CJ-Filter ------------------------------------------------------------------------------------------------------------------------------------
    cj = cj_aus_liste([
        {"orderNum": "LX1010", "orderStatus": "DELIVERED", "orderAmount": 12.5, "createDate": "2026-08-01 10:00:00"},
        {"orderNum": "LX1011", "orderStatus": "UNPAID", "orderAmount": 40, "createDate": "2026-08-02 10:00:00"},
        {"orderNum": "#1012", "orderStatus": "CREATED", "orderAmount": 0, "createDate": "2026-08-03 10:00:00"},
        {"orderNum": "LX1013", "orderStatus": "CANCELLED", "orderAmount": 9, "createDate": "2026-08-04 10:00:00"},
        {"orderNum": "LX1014", "orderStatus": "SHIPPED", "orderAmount": 7.25, "createDate": "2025-01-01 10:00:00"},
    ], dt.date(2026, 6, 10), dt.date(2026, 12, 31))
    ok("CJ nur bezahlte LX im Zeitraum", [("LX1010" in c["beschreibung"]) for c in cj], [True])
    ok("CJ Betrag/Währung/Anbieter", (cj[0]["betrag"], cj[0]["waehrung"], cj[0]["anbieter"]), (12.5, "USD", "CJ Dropshipping"))
    cj2 = cj_aus_liste([{"orderNum": f"LX20{i}", "orderStatus": st_, "orderAmount": 5, "createDate": "2026-09-01 10:00:00"}
                        for i, st_ in enumerate(("DELIVERED", "SHIPPED", "UNSHIPPED", "CLOSED", "WAS_NEUES"))], dt.date(2026, 6, 10), dt.date(2026, 12, 31))
    ok("CJ-Status auf Deutsch; unbekannte oder mehrdeutige Status bleiben leer (nie roher englischer Status)", [c["bemerkung"] for c in cj2],
       ["geliefert", "versandt", "bezahlt, noch nicht versandt", "", ""])
    wahr("CJ-Zeilen: Beleg ohne Pfeil und Klickpfad", all("→" not in c["beleg"] and "Auszug auf Verlangen" in c["beleg"] for c in cj + cj2))

    # ---- 3. Anbieter-Ableitung -----------------------------------------------------------------------------------------------------------------------------
    for text, soll in [("CJ Dropshipping, Auftrag LX1010 (Ware und Versand)", "CJ Dropshipping"), ("Zoho Mail – Jahresabo, Domain", "Zoho Mail"),
                       ("Hetzner, Server – Oktober", "Hetzner"), ("Shopify-Abo (monatliche Rechnungen)", "Shopify-Abo (monatliche Rechnungen)"),
                       ("Google Ads, Zeitraum 10.10.–06.12.2026 (Suche)", "Google Ads"), ("A–B ohne Leerzeichen", "A–B ohne Leerzeichen"),
                       ("  Rand  ", "Rand"), ("", ""), (None, ""), ("Vorne — Hinten", "Vorne")]:
        ok(f"Anbieter aus «{text}»", anbieter_aus_beschreibung(text), soll)
    for beschr_, anb_, soll in [("Luma AI, Inc., Dream Machine (Abo)", "Luma AI, Inc.", "Dream Machine (Abo)"), ("CJ Dropshipping, Auftrag LX1 (Ware)", "CJ Dropshipping", "Auftrag LX1 (Ware)"),
                                ("Zoho Mail – Jahresabo, Domain", "Zoho Mail", "Jahresabo, Domain"), ("Vorne — Hinten", "Vorne", "Hinten"),
                                ("Shopify-Abo (monatliche Rechnungen)", "Shopify-Abo (monatliche Rechnungen)", "Shopify-Abo (monatliche Rechnungen)"),   # nichts bleibt übrig → unverändert
                                ("Google Ads, Zeitraum", "Google", "Google Ads, Zeitraum"),                              # Anbieter ist nur der halbe Anfang → unverändert
                                ("Anderer Text, Rest", "TESTLIEFERANT AG", "Anderer Text, Rest"), ("Text", "", "Text"), ("Name, ", "Name", "Name, ")]:
        ok(f"Anbieter-Anfang von «{beschr_}» bei Anbieter «{anb_}»", _ohne_anbieter_anfang(beschr_, anb_), soll)

    # ---- 4. Kopf-Datei -------------------------------------------------------------------------------------------------------------------------------------
    kp = os.path.join(tmp, "kopf.json")

    def kopf_schreiben(inhalt):
        with open(kp, "w", encoding="utf-8") as fh:
            json.dump(inhalt, fh)

    kopf_schreiben({"Name": T_NAME, "adresse": "TESTSTRASSE 1\n0000 TESTORT", "ahv": T_AHV, "ort": T_ORT, "ZUSATZFELD": "ZUSATZWERT"})
    with contextlib.redirect_stdout(io.StringIO()) as hinweis:
        kopf = lade_kopf(kp)
    ok("Kopf-Datei gelesen (Schlüssel gross/klein, Zeilenumbruch → Komma)", kopf, {"name": T_NAME, "adresse": T_ADR, "ahv": T_AHV, "ort": T_ORT})
    wahr("Hinweis auf unbekannten Schlüssel nennt den Schlüssel, nie einen Wert", "zusatzfeld" in hinweis.getvalue() and "ZUSATZWERT" not in hinweis.getvalue() and not any(s in hinweis.getvalue() for s in T_ALLE))
    kopf_schreiben({})
    ok("Kopf-Datei ohne Schlüssel", lade_kopf(kp), {})
    for schlecht, name in (([1, 2], "Liste"), ({"name": 5}, "Zahl statt Text")):
        kopf_schreiben(schlecht)
        try:
            lade_kopf(kp)
            f.append(f"Kopf-Datei {name} nicht abgelehnt")
        except SystemExit:
            pass
    try:
        lade_kopf(os.path.join(REPO, "KEINE-KOPF-DATEI-IM-REPO.json"))
        f.append("Kopf-Datei im Repo nicht abgelehnt")
    except SystemExit as e:
        wahr("Ablehnung im Repo nennt das Repo-Verbot", "NICHT ins Repo" in str(e))

    # ---- 5. Prüfung der Ausgabenzeilen ---------------------------------------------------------------------------------------------------------------------
    for schlecht, name in (({"kategorie": "Sonstiges", "beschreibung": "x", "betrag": 1}, "unbekannte Kategorie"), ({"kategorie": "Ware", "beschreibung": "x", "betrag": 1, "waehrung": "EUR"}, "Währung EUR")):
        try:
            _ausgaben_aufbereiten([], [schlecht], dt.date(2026, 12, 8), False)
            f.append(f"Ausgabenzeile mit {name} nicht abgelehnt")
        except ValueError:
            pass
    ok("Kategorie gross/klein und Leerzeichen werden vereinheitlicht", versuche(lambda: _ausgaben_aufbereiten([], [{"kategorie": " software ", "beschreibung": "x", "betrag": 1}], dt.date(2026, 12, 8), False)[0]["kategorie"]), "Software")

    def ausg(**kw):
        return _ausgaben_aufbereiten([], [dict({"kategorie": "Ware", "beschreibung": "x", "betrag": 10, "waehrung": "USD"}, **kw)], dt.date(2026, 12, 8), False)[0]
    ok("betrag_chf (belasteter Frankenbetrag laut Beleg) bei USD übernommen; fehlt er oder ist er leer, gilt der Kurs", (ausg(betrag_chf=8.26)["fest"], ausg()["fest"], ausg(betrag_chf="")["fest"]), (8.26, None, None))
    ok("betrag_chf bei CHF gleich dem Betrag: ohne Wirkung", ausg(waehrung="CHF", betrag_chf=10)["fest"], None)
    for schlecht, name in ((dict(waehrung="CHF", betrag_chf=9), "CHF mit anderem Frankenbetrag"), (dict(betrag=None, betrag_chf=5), "betrag_chf ohne betrag")):
        try:
            ausg(**schlecht)
            f.append(f"Ausgabenzeile mit {name} nicht abgelehnt")
        except ValueError:
            pass

    # ---- 6. Excel ohne Kopf und ohne Vorlagen (alte Aufrufform mit sechs Argumenten) -------------------------------------------------------------------------
    von, bis = dt.date(2026, 6, 10), dt.date(2026, 12, 8)
    stand = "15.11.2026 09:30"                              # absichtlich NICHT heute: «Aufgestellt am» kommt aus dem Stand der Daten
    aus = [  # absichtlich NICHT chronologisch; Kategorien gemischt; ein Tag doppelt; eine Zeile ohne Datum
        {"datum": dt.date(2026, 11, 25), "kategorie": "Werbung", "beschreibung": "TESTWERBER Ads, Zeitraum 10.10.–06.12.2026 (Suchkampagne und Shopping-Kampagnen; bewusst langer Text, damit die Zelle umbrechen muss)", "beleg": "Bericht, Seite 1", "betrag": 28.35, "waehrung": "CHF", "bemerkung": "Test"},
        {"datum": dt.date(2026, 8, 1), "kategorie": "Ware", "anbieter": "TESTLIEFERANT AG", "beschreibung": "TESTLIEFERANT, Auftrag LXTEST1 (Ware und Versand)", "beleg": "Konto, Auszug", "betrag": 12.5, "betrag_chf": 10.30, "waehrung": "USD", "bemerkung": "geliefert"},
        {"datum": dt.date(2026, 7, 15), "kategorie": "Software", "beschreibung": "ATESTTOOL – Abo, Server", "beleg": "Rechnung 1, Seite 1", "betrag": 100.0, "waehrung": "CHF", "bemerkung": ""},
        {"datum": dt.date(2026, 7, 15), "kategorie": "Ware", "beschreibung": "TESTLIEFERANT, Auftrag LXTEST0 (Ware und Versand)", "beleg": "Konto, Auszug", "betrag": 7.25, "waehrung": "USD", "bemerkung": ""},
        {"datum": None, "kategorie": "Übrige", "beschreibung": "Porto ohne Datum", "beleg": "", "betrag": 5.0, "waehrung": "CHF", "bemerkung": ""},
        {"datum": dt.date(2026, 9, 1), "kategorie": "Zahlungsgebühren", "beschreibung": "TESTBANK Gebühr", "beleg": "Auszug", "betrag": 0.45, "waehrung": "CHF", "bemerkung": ""},
        {"datum": dt.date(2026, 10, 3), "kategorie": "Übrige", "beschreibung": "Muster, USD", "beleg": "Beleg 7", "betrag": 10.0, "waehrung": "USD", "bemerkung": ""},
    ]
    p_a = os.path.join(tmp, "a_ohne_kopf.xlsx")
    schreibe_xlsx(p_a, von, bis, stand, z, aus)
    p_b = os.path.join(tmp, "b_mit_kopf.xlsx")
    schreibe_xlsx(p_b, von, bis, stand, z, aus, kopf={"name": T_NAME, "adresse": T_ADR, "ahv": T_AHV, "ort": T_ORT}, vorlagen=True)
    p_c = os.path.join(tmp, "c_langer_kopf.xlsx")
    schreibe_xlsx(p_c, von, bis, stand, z, aus, kopf={"name": T_NAME, "adresse": T_ADR_LANG, "ahv": T_AHV})
    p_d = os.path.join(tmp, "d_leer.xlsx")
    schreibe_xlsx(p_d, von, bis, stand, [], [])
    L_BELEG = "Zahlungsbelege_aus_Postfach/Testrechnung_2026-09-20_Rechnung_TESTNUMMER-0001.pdf, Seite 1"             # überlange Wörter ohne Leerzeichen
    L_BEM = "Bemerkung_ohne_Leerzeichen_aber_sehr_sehr_lang_0123456789"
    p_f = os.path.join(tmp, "f_lange_woerter.xlsx")
    schreibe_xlsx(p_f, von, bis, stand, [], [{"datum": dt.date(2026, 9, 20), "kategorie": "Übrige", "beschreibung": "Beleg mit langem Dateinamen", "beleg": L_BELEG, "betrag": 3.5, "waehrung": "CHF", "bemerkung": L_BEM}])

    # Zahlungsgebühren je Monat: Monatsenden (30./31. Tag, auch 23:59 Schweizer Zeit = 21:59 UTC), negative Einzelgebühr, Eigenbestellung und abgelaufene Bestellung MIT Gebühr,
    # bezahlte Bestellung OHNE Gebühr, angebrochener letzter Monat — alles synthetisch
    gb_orders = [
        bestellung(2001, "2026-06-30T21:59:00Z", "PAID", "15.00", "0", 21, "CH", 1, "0.80"),       # 30.06. 23:59 Schweizer Zeit = letzter Tag im Juni
        bestellung(2002, "2026-06-30T22:00:00Z", "PAID", "12.00", "0", 22, "CH", 1, "0.60"),       # 01.07. 00:00 Schweizer Zeit = erster Tag im Juli
        bestellung(2003, "2026-07-31T10:00:00Z", "PAID", "25.00", "0", 23, "CH", 1, "1.25"),       # 31. Juli
        bestellung(2004, "2026-08-15T10:00:00Z", "PAID", "40.00", "0", 24, "CH", 1, "-0.50"),      # Monat mit nur einer NEGATIVEN Gebühr
        bestellung(2005, "2026-09-10T10:00:00Z", "PAID", "20.00", "0", 9, "CH", 1, "0.90"),        # Eigenbestellung (Kunden-ID 9) mit Gebühr → zählt nirgends
        bestellung(2006, "2026-09-11T10:00:00Z", "EXPIRED", "99.00", "0", 25, "CH", 1, "0.70"),    # abgelaufen mit Gebühr → zählt nirgends
        bestellung(2007, "2026-10-05T10:00:00Z", "PAID", "18.00", "0", 26, "CH", 1),               # bezahlt OHNE Gebühr → keine Monatszeile
        bestellung(2008, "2026-11-30T10:00:00Z", "PAID", "30.00", "0", 27, "CH", 1, "1.00"),       # 30. November
        bestellung(2009, "2026-12-08T10:00:00Z", "PAID", "22.00", "0", 28, "CH", 1, "0.40"),       # letzter Tag des Zeitraums (Dezember angebrochen)
    ]
    gz = einnahmen_zeilen(gb_orders, "gid://shopify/Customer/9")
    p_g = os.path.join(tmp, "g_gebuehren.xlsx")
    schreibe_xlsx(p_g, von, bis, stand, gz, [])
    GB_SOLL = [(dt.date(2026, 6, 30), "Gebühren auf Kundenzahlungen, Juni 2026 (ab 10.06.)", "Shopify-Auszahlungsbericht Juni 2026, auf Verlangen", 0.80, (2026, 6, 30)),
               (dt.date(2026, 7, 31), "Gebühren auf Kundenzahlungen, Juli 2026", "Shopify-Auszahlungsbericht Juli 2026, auf Verlangen", 1.85, (2026, 7, 31)),
               (dt.date(2026, 8, 31), "Gebühren auf Kundenzahlungen, August 2026", "Shopify-Auszahlungsbericht August 2026, auf Verlangen", -0.50, (2026, 8, 31)),
               (dt.date(2026, 11, 30), "Gebühren auf Kundenzahlungen, November 2026", "Shopify-Auszahlungsbericht November 2026, auf Verlangen", 1.00, (2026, 11, 30)),
               (dt.date(2026, 12, 8), "Gebühren auf Kundenzahlungen, Dezember 2026 (bis 08.12.)", "Shopify-Auszahlungsbericht Dezember 2026, auf Verlangen", 0.40, (2026, 12, 31))]
    GB_SUMME = 3.55                                         # 0.80 + 0.60 + 1.25 − 0.50 + 1.00 + 0.40 (von Hand), OHNE die 0.90 der Eigenbestellung

    # Erwartung, unabhängig vom Schreiber gerechnet
    kunden = [x for x in z if x["art"] == "Kunde"]
    e_umsatz = sum(x["total"] for x in kunden)
    e_erst = sum(x["erstattet"] for x in kunden)
    e_geb = round(sum(x["gebuehr"] for x in kunden), 2)
    cat = {k: 0.0 for k in KATEGORIEN}
    for a in aus:
        cat[a["kategorie"]] += (a["betrag_chf"] if a.get("betrag_chf") is not None else r2(a["betrag"] * USD_CHF * (1 + WECHSEL))) if a["waehrung"] == "USD" else a["betrag"]
    cat["Zahlungsgebühren"] += e_geb
    e_aus = sum(cat.values())
    ERW = {"umsatz": e_umsatz, "erstattet": e_erst, "netto": e_umsatz - e_erst, "ausgaben": e_aus, "ergebnis": e_umsatz - e_erst - e_aus, "bestellungen": 4, "kunden": 3, "eigen": 1}
    ok("Erwartung Umsatz/Erstattung/Gebühr (von Hand gezählt)", (e_umsatz, e_erst, e_geb), (130.0, 30.0, 4.1))
    soll_reihenfolge = [("Zahlungsgebühren", "Shopify Payments"), ("Ware", "TESTLIEFERANT"), ("Software", "ATESTTOOL"), ("Zahlungsgebühren", "Shopify Payments"),
                        ("Ware", "TESTLIEFERANT AG"), ("Zahlungsgebühren", "TESTBANK Gebühr"), ("Übrige", "Muster"), ("Werbung", "TESTWERBER Ads"),
                        ("Zahlungsgebühren", "Shopify Payments"), ("Übrige", "Porto ohne Datum")]
    n = len(soll_reihenfolge)

    def alle_texte(wb):
        return [str(c.value) for ws in wb for row in ws.iter_rows() for c in row if c.value is not None]

    def kopf_fuss(wb):
        return [(teil.text or "") for ws in wb for hf in (ws.oddHeader, ws.oddFooter, ws.evenHeader, ws.evenFooter, ws.firstHeader, ws.firstFooter)
                for teil in (hf.left, hf.center, hf.right)]

    def helligkeit(hex6):
        def kanal(i):
            v = int(hex6[i:i + 2], 16) / 255
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        return 0.2126 * kanal(0) + 0.7152 * kanal(2) + 0.0722 * kanal(4)

    def kontrast(vorn, hinten="FFFFFF"):                    # WCAG: Normaltext braucht mindestens 4,5 : 1
        a_, b_ = sorted((helligkeit(vorn), helligkeit(hinten)), reverse=True)
        return (a_ + 0.05) / (b_ + 0.05)

    def schwacher_kontrast(ws):
        out = []
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None:
                    vorn = (c.font.color.rgb[-6:] if c.font.color is not None and isinstance(c.font.color.rgb, str) else "000000")
                    hinten = c.fill.fgColor.rgb[-6:] if c.fill.fill_type == "solid" else "FFFFFF"
                    if kontrast(vorn, hinten) < 4.5:
                        out.append(f"{c.coordinate}: {vorn} auf {hinten} = {kontrast(vorn, hinten):.1f}")
        return out[:3]

    def ohne_filterknopf(ws):                               # 0-basierte Spalten, deren Filterknopf ausgeblendet ist
        return sorted(fc.colId for fc in ws.auto_filter.filterColumn if fc.hiddenButton)

    def gelbe_zeilen(ws):
        return sorted({c.row for row in ws.iter_rows() for c in row if c.fill.fill_type == "solid" and c.fill.fgColor.rgb[-6:] == "FFF4C2"})

    def zu_schmale_woerter(ws):
        schlecht = []
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and not c.value.startswith("=") and c.alignment.wrap_text:
                    frei = (ws.column_dimensions[c.column_letter].width or 8.43) * 7 - 6 - 9 * (c.alignment.indent or 0)
                    for wort in c.value.replace("\n", " ").split(" "):
                        if sum(_CAL.get(ch, 520) for ch in wort) * 10 * 96 / 72 / 1000 * (1.03 if c.font.b else 1) > frei:
                            schlecht.append(f"{c.coordinate}:{wort[:20]}")
        return schlecht[:3]

    def hoehe_reicht(ws):
        """Untergrenze der Zeilenzahl = Gesamtbreite des Texts / Breite der Spalte (ohne Rücksicht auf Wortgrenzen; der echte Umbruch braucht mindestens so viele Zeilen).
        Jede Zeile mit Umbruch-Zellen muss mindestens so hoch sein; ist sie einzeilig, darf keine Zelle mehr als eine Zeile brauchen."""
        verbunden = {c.coordinate for rng in ws.merged_cells.ranges for zeile_ in ws[rng.coord] for c in zeile_}
        schlecht = []
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and not c.value.startswith("=") and c.alignment.wrap_text and c.coordinate not in verbunden and c.row > 4:
                    frei = (ws.column_dimensions[c.column_letter].width or 8.43) * 7 - 6 - 9 * (c.alignment.indent or 0)
                    px = sum(_CAL.get(ch, 520) for ch in c.value) * 10 * 96 / 72 / 1000 * (1.03 if c.font.b else 1)
                    zeilen_min = max(1, -(-int(px) // int(frei)))
                    h = ws.row_dimensions[c.row].height
                    if zeilen_min >= 2 and (h is None or h < 12.8 * zeilen_min):
                        schlecht.append(f"{c.coordinate}: braucht ≥{zeilen_min} Zeilen, Höhe {h}")
        return schlecht[:3]

    # Zuerst: sind die Dateien überhaupt heil (Zip, wohlgeformtes XML)? Sonst scheitert alles Weitere mit einer Ausnahme statt mit einer Meldung
    import xml.dom.minidom
    for pfad_x in (p_a, p_b, p_c, p_d, p_f, p_g):
        with zipfile.ZipFile(pfad_x) as zx:
            kaputt = []
            for teil in zx.namelist():
                try:
                    xml.dom.minidom.parseString(zx.read(teil))
                except Exception as e:
                    kaputt.append(f"{teil}: {type(e).__name__}")
            ok(f"{os.path.basename(pfad_x)}: alle XML-Teile wohlgeformt", kaputt, [])
            ok(f"{os.path.basename(pfad_x)}: Zip in Ordnung", zx.testzip(), None)

    wa_ = load_workbook(p_a)
    ok("Blätter", wa_.sheetnames, ["Zusammenfassung", "Einnahmen", "Ausgaben", "Hinweise"])
    zf, ei, au, hi = wa_["Zusammenfassung"], wa_["Einnahmen"], wa_["Ausgaben"], wa_["Hinweise"]
    ok("Erstes Blatt aktiv", wa_.active.title, "Zusammenfassung")
    # Zusammenfassung
    col_a = [str(c.value) for c in zf["A"] if c.value is not None]
    ok("Titel", zf["A1"].value, S_TITEL)
    ok("Titelschrift 16 fett Calibri", (zf["A1"].font.size, zf["A1"].font.b, zf["A1"].font.name), (16, True, "Calibri"))
    ok("Untertitel", zf["A2"].value, S_UNTER)
    wahr("Zeitraum-Zeile", "Zeitraum: 10.06.2026 bis 08.12.2026" in col_a)
    wahr("Aufgestellt-Zeile", "Aufgestellt am 15.11.2026, Stand der Daten 15.11.2026 09:30" in col_a)
    bloecke = ("EINNAHMEN", "AUSGABEN", "ERGEBNIS", "KENNZAHLEN", "ANNAHMEN", S_ART + ".")
    for band in bloecke:
        wahr(f"Block/Satz «{band[:20]}»", band in col_a)
    for label in [ZL[k] for k in ZL] + S_AUSGABEN:
        wahr(f"Zeile «{label}»", label in col_a)
    wahr("Reihenfolge der Blöcke", all(b in col_a for b in bloecke) and [col_a.index(b) for b in bloecke] == sorted(col_a.index(b) for b in bloecke))
    wahr("keine Unterschriftszeile", not any("nterschrift" in t for t in alle_texte(wa_)))
    wahr("ohne Kopf kein Inhaber/Adresse/AHV im Excel", not any(s in t for t in alle_texte(wa_) for s in ("Inhaber:", "Adresse:", "AHV")))
    wahr("ohne Kopf keine Personendaten in Kopf-/Fusszeilen", not any(s in t for t in kopf_fuss(wa_) for s in T_ALLE))
    wahr("Formeln statt Zahlen (Umsatz, Ausgaben total, Ergebnis)", all(str(zf.cell(_zeile_suchen(zf, ZL[k]), 2).value).startswith("=") for k in ("umsatz", "ausgaben", "ergebnis")))
    kz = zf.cell(_zeile_suchen(zf, ZL["kurs"]), 2)
    ok("Annahme Kurs", (kz.value, kz.number_format), (USD_CHF, "0.00000"))
    for k in ("kurs", "wechsel"):
        fl = zf.cell(_zeile_suchen(zf, ZL[k]), 2).fill
        wahr(f"Annahme {k} hellgrau (nicht gelb)", fl.fill_type == "solid" and fl.fgColor.rgb[-6:] == "F2F2F2")
    ok("Zusammenfassung Hochformat A4, 1 Seite", (zf.page_setup.orientation, zf.page_setup.paperSize, zf.page_setup.fitToWidth, zf.page_setup.fitToHeight, zf.sheet_properties.pageSetUpPr.fitToPage),
       ("portrait", 9, 1, 1, True))
    ok("Zusammenfassung ohne Kopf: Zeitraum steht in Zeile 3", zf["A3"].value, "Zeitraum: 10.06.2026 bis 08.12.2026")
    ok("Block ANNAHMEN: Kopfband trägt rechts «Wert»", zf.cell(_zeile_suchen(zf, "ANNAHMEN"), 2).value, "Wert")
    ok("Beträge der Zusammenfassung: Null als Strich", zf.cell(_zeile_suchen(zf, ZL["umsatz"]), 2).number_format, '#,##0.00;-#,##0.00;"–"')
    ok("Zusammenfassung: nicht zentriert (Kopf-/Fusszeile und Inhalt stehen links bündig)", bool(zf.print_options.horizontalCentered), False)
    r_not, r_art = _zeile_suchen(zf, "Die Annahmen gelten"), _zeile_suchen(zf, S_ART)
    wahr("Schlusssätze (Annahmen-Notiz, Rechnungsart) über beide Spalten verbunden, gleich grau und kursiv",
         all(any(str(rng) == f"A{r_}:B{r_}" for rng in zf.merged_cells.ranges) and zf.cell(r_, 1).font.i and zf.cell(r_, 1).font.color.rgb[-6:] == zf.cell(r_not, 1).font.color.rgb[-6:] != "000000"
             for r_ in (r_not, r_art)))
    wahr("Annahmen-Notiz mit belegtem Frankenbetrag (ein Posten hat betrag_chf)", "soweit der Beleg keinen Frankenbetrag nennt" in str(zf.cell(r_not, 1).value))
    wahr("Zusammenfassung: Kurs-Beschriftung ohne «Näherung»", "Näherung" not in " ".join(alle_texte(wa_)))
    # Einnahmen
    ok("Einnahmen Kopfzeile", [c.value for c in ei[4]], ["Datum", "Art", "Bestellung", "Kunde (anonym)", "Land", "Zahlart", "Status", "Stück", "Total CHF", "Erstattet CHF", "Netto CHF", "Zahlungsgebühr CHF", "Bemerkung"])
    ok("Einnahmen quer, eine Seitenbreite, Titelzeile wiederholt, Autofilter, fixiert",
       (ei.page_setup.orientation, ei.page_setup.fitToWidth, ei.page_setup.fitToHeight, (ei.print_title_rows or "").replace("$", ""), ei.auto_filter.ref, ei.freeze_panes), ("landscape", 1, 0, "4:4", "A4:M10", "A5"))
    ok("Einnahmen: Datum/Geldformat (Null als Strich)/Netto-Formel", (ei["A5"].number_format, ei["I5"].number_format, ei["L5"].number_format, ei["K5"].value, isinstance(ei["A5"].value, dt.datetime)),
       ("DD.MM.YYYY", '#,##0.00;-#,##0.00;"–"', '#,##0.00;-#,##0.00;"–"', "=I5-J5", True))
    ok("Einnahmen: Filterknopf nur bei Datum, Art, Land, Zahlart, Status (nicht über Zahlen und Freitext)", ohne_filterknopf(ei), [2, 3, 7, 8, 9, 10, 11, 12])
    ok("Einnahmen: Status/Zahlart auf Deutsch", (ei["G5"].value, ei["G8"].value, ei["F5"].value, ei["F7"].value), ("bezahlt", "abgelaufen", "Shopify Payments", "Shop Cash, Shopify Payments"))
    eig_zeile = [r for r in range(5, 11) if ei.cell(r, 2).value == "Eigenbestellung"]
    ok("genau eine Eigenbestellung, kursiv, mit Bemerkung", [(ei.cell(r, 1).font.i, ei.cell(r, 13).value) for r in eig_zeile], [(True, "zählt nicht als Einnahme")])
    wahr("Eigenbestellung grau (nicht schwarz) und gut lesbar (Kontrast ≥ 4,5 : 1)", all("000000" != ei.cell(r, 1).font.color.rgb[-6:] and kontrast(ei.cell(r, 1).font.color.rgb[-6:]) >= 4.5 for r in eig_zeile))
    ok("Eigenbestellung: Spalte «Kunde (anonym)» heisst «Inhaber» (ohne «Test»)", ei.cell(eig_zeile[0], 4).value, "Inhaber")
    ok("Einnahmen: alle Zeilen einzeilig (Eigenbestellung, abgelaufene Bestellung): keine feste Höhe nötig", [ei.row_dimensions[r_].height for r_ in range(5, 11)], [None] * 6)
    ok("Einnahmen: abgelaufene Bestellung mit knapper Bemerkung", ei["M8"].value, "unbezahlt, keine Einnahme")
    wahr("Kundenzeilen nicht kursiv", all(not ei.cell(r, 2).font.i for r in range(5, 11) if r not in eig_zeile))
    wahr("Einnahmen: Summe der Spaltenbreiten ≤ 170 Zeichen (sonst schrumpft der Druck unter 8 pt)", sum(ei.column_dimensions[c_].width for c_ in "ABCDEFGHIJKLM") <= 170)
    rs = _zeile_suchen(ei, SUMMENZEILE_E)
    ok("Einnahmen: Summenzeile am Ende (nach einer Platzhalterzeile)", rs, 12)
    for sp in "HIJKL":
        wahr(f"Summenzeile {sp}: SUMIFS nur für Kunde", str(ei[f"{sp}{rs}"].value).startswith("=SUMIFS(") and '"Kunde"' in str(ei[f"{sp}{rs}"].value))
    # Ausgaben
    ok("Ausgaben Kopfzeile", [c.value for c in au[4]], ["Nr.", "Datum", "Kategorie", "Empfänger/Anbieter", "Zahlungsgrund (Beschreibung)", "Beleg (Datei und Seite im Anhang)",
                                                         "Betrag Original", "Währung", "Betrag CHF", "Bemerkung"])
    ok("Ausgaben quer, eine Seitenbreite, Titelzeile wiederholt, Autofilter, fixiert",
       (au.page_setup.orientation, au.page_setup.fitToWidth, au.page_setup.fitToHeight, (au.print_title_rows or "").replace("$", ""), au.auto_filter.ref, au.freeze_panes), ("landscape", 1, 0, "4:4", f"A4:J{4 + n}", "A5"))
    ok("Ausgaben: Nummern 1…n", [au.cell(5 + i, 1).value for i in range(n)], list(range(1, n + 1)))
    ok("Ausgaben: chronologisch, Kategorie, Anbieter", [(au.cell(5 + i, 3).value, au.cell(5 + i, 4).value) for i in range(n)], soll_reihenfolge)
    ok("Ausgaben: Daten aufsteigend, Zahlungsgebühren je Monat (letzter Monat bis «bis»), ohne Datum zuletzt",
       [(au.cell(5 + i, 2).value.date() if au.cell(5 + i, 2).value else None) for i in range(n)],
       [dt.date(2026, 6, 30), dt.date(2026, 7, 15), dt.date(2026, 7, 15), dt.date(2026, 7, 31), dt.date(2026, 8, 1), dt.date(2026, 9, 1), dt.date(2026, 10, 3), dt.date(2026, 11, 25), dt.date(2026, 12, 8), None])
    ok("Ausgaben: Anbieter steht nicht noch einmal am Anfang der Beschreibung", [au.cell(5 + 7, 5).value, au.cell(5 + 2, 5).value],
       ["Zeitraum 10.10.–06.12.2026 (Suchkampagne und Shopping-Kampagnen; bewusst langer Text, damit die Zelle umbrechen muss)", "Abo, Server"])
    ok("Ausgaben: Anbieter ohne Wiederholung nur dort, wo er der Anfang ist (explizit anderer Anbieter bleibt unverändert)", au.cell(5 + 4, 5).value, "TESTLIEFERANT, Auftrag LXTEST1 (Ware und Versand)")
    ok("Ausgaben: Gebührenzeilen je Monat benannt (angebrochener erster und letzter Monat mit Datum), Beleg «auf Verlangen»",
       [(au.cell(5 + i, 5).value, au.cell(5 + i, 6).value) for i in (0, 3, 8)],
       [("Gebühren auf Kundenzahlungen, Juni 2026 (ab 10.06.)", "Shopify-Auszahlungsbericht Juni 2026, auf Verlangen"), ("Gebühren auf Kundenzahlungen, Juli 2026", "Shopify-Auszahlungsbericht Juli 2026, auf Verlangen"),
        ("Gebühren auf Kundenzahlungen, Dezember 2026 (bis 08.12.)", "Shopify-Auszahlungsbericht Dezember 2026, auf Verlangen")])
    ok("Ausgaben: belegter Frankenbetrag steht fest in «Betrag CHF», der USD-Betrag bleibt sichtbar", (au.cell(5 + 4, 7).value, au.cell(5 + 4, 8).value, au.cell(5 + 4, 9).value), (12.5, "USD", 10.3))
    wahr("Ausgaben: Untertitel nennt den belegten Frankenbetrag nur, wenn es solche Zeilen gibt", "ausser wo der Beleg den Frankenbetrag nennt" in str(au["A2"].value)
         and "ausser wo der Beleg" not in str(load_workbook(p_f)["Ausgaben"]["A2"].value))
    ok("Ausgaben: Geldformat (Null als Strich) in Betrag Original und Betrag CHF", (au["G5"].number_format, au["I5"].number_format), ('#,##0.00;-#,##0.00;"–"',) * 2)
    ok("Ausgaben: Filterknopf nur bei Datum, Kategorie, Empfänger/Anbieter", ohne_filterknopf(au), [0, 4, 5, 6, 7, 8, 9])
    wahr("Ausgaben: Summe der Spaltenbreiten ≤ 169 Zeichen (sonst schrumpft der Druck unter 8 pt)", sum(au.column_dimensions[c_].width for c_ in "ABCDEFGHIJ") <= 169)
    wahr("Mehrzeilige Zeilen haben eine feste Höhe (LibreOffice setzt sie sonst zu knapp)",
         (au.row_dimensions[5 + 7].height or 0) >= 40 and all((hi.row_dimensions[r_].height or 0) >= 28 for r_ in range(3, 12)))
    wahr("Einzeilige Zeilen behalten die automatische Höhe", au.row_dimensions[5 + 6].height is None and ei.row_dimensions[5].height is None)
    ok("Ausgaben: USD-Formel auf die Annahmen", au["I6"].value,
       f'=IF(G6="","",IF(H6="USD",ROUND(G6*Zusammenfassung!$B${_zeile_suchen(zf, ZL["kurs"])}*(1+Zusammenfassung!$B${_zeile_suchen(zf, ZL["wechsel"])}),2),G6))')
    ok("Ausgaben: keine gelben Zeilen ohne --vorlagen", gelbe_zeilen(au), [])
    wahr("Ausgaben: keine «von dir zu ergänzen»-Zeilen ohne --vorlagen", not any("zu ergänzen" in t for t in alle_texte(wa_)))
    ra = _zeile_suchen(au, SUMMENZEILE_A)
    ok("Ausgaben: Gesamtsumme-Beschriftung steht am Tabellenrand (Spalte A)", (ra is not None, au.cell(ra, 4).value if ra else None), (True, None))
    if ra is None:
        raise AssertionError("Gesamtsumme-Zeile nicht gefunden (Beschriftung «%s» in Spalte A)" % SUMMENZEILE_A)
    ok("Ausgaben: Summenzeilen je Kategorie (Beschriftung nur, wo sie etwas Neues sagt, nie «Werbung | Werbung»)",
       ([au.cell(ra - 5 + i, 3).value for i in range(5)], [au.cell(ra - 5 + i, 4).value for i in range(5)]),
       (["Ware", "Zahlungsgebühren", "Werbung", "Software", "Übrige"], [S_AUSGABEN[0], None, None, S_AUSGABEN[3], S_AUSGABEN[4]]))
    wahr("Ausgaben: Gesamtsumme = SUM über die fünf Kategorien", au.cell(ra, 9).value == f"=SUM(I{ra - 5}:I{ra - 1})")
    wahr("Ausgaben: Summe je Kategorie per SUMIFS", all(str(au.cell(ra - 5 + i, 9).value).startswith("=SUMIFS(") for i in range(5)))
    # Hinweise
    txt_h = " ".join(str(c.value) for row in hi.iter_rows() for c in row if c.value is not None)
    for stichwort in ("Zufluss-/Abflussprinzip", "auf Verlangen der Kasse nachgereicht", "Eigenbestellungen", "Rückerstattungen", "Zahlungsgebühren", "US-Dollar", "Mehrwertsteuer", "Belege",
                      "Bruttobeträge", "ein Strich (–) steht für null", "Wo «auf Verlangen» steht", "Wo der Beleg den tatsächlich belasteten Frankenbetrag nennt"):
        wahr(f"Hinweise nennt «{stichwort}»", stichwort in txt_h)
    wahr("Hinweise: kein Widerspruch zu Rechnungen mit Mehrwertsteuer (Aufwände brutto, kein «keine Mehrwertsteuerbeträge ausgewiesen»)", "keine Mehrwertsteuerbeträge" not in txt_h and "einschliesslich einer allfälligen Mehrwertsteuer" in txt_h)
    wahr("Nirgends «Test des Inhabers»/«Tests des Inhabers» in der Unterlage", not any("Test des Inhabers" in t or "Tests des Inhabers" in t for t in alle_texte(wa_)))
    wahr("Hinweise ohne Anrede/Betreiber-Hinweise", not any(s in txt_h for s in ("von dir", "Betreiber", "zu ergänzen", "gelb", "Kartenauszug")))
    # Druck/Look für alle Blätter
    for ws in wa_:
        m = ws.page_margins
        ok(f"{ws.title}: Ränder 1,5 cm", [round(x * 2.54, 2) for x in (m.left, m.right, m.top, m.bottom)], [1.5, 1.5, 1.5, 1.5])
        ok(f"{ws.title}: Fusszeile", ws.oddFooter.center.text, S_FUSS)
        ok(f"{ws.title}: Kopfzeile mit Blattname", ws.oddHeader.right.text, "&A")
        ok(f"{ws.title}: Kopf- und Fusszeile 9 pt", (ws.oddHeader.left.size, ws.oddHeader.right.size, ws.oddFooter.center.size), (9, 9, 9))
        wahr(f"{ws.title}: nur Calibri 10/11 (Titel 16)", all(c.font.name == "Calibri" and c.font.size in (10, 11, 16) for row in ws.iter_rows() for c in row if c.value is not None))
        wahr(f"{ws.title}: Druckbereich gesetzt und endet an der letzten beschriebenen Zeile (sonst druckt Excel leere Seiten)",
             bool(ws.print_area) and int(re.search(r"\$(\d+)$", ws.print_area).group(1)) == ws.max_row)
        ok(f"{ws.title}: kein Wort breiter als seine Spalte (sonst bricht es mitten im Wort oder wird abgeschnitten)", zu_schmale_woerter(ws), [])
        ok(f"{ws.title}: Zeilenhöhe reicht für den umbrochenen Text (nichts wird abgeschnitten)", hoehe_reicht(ws), [])
        wahr(f"{ws.title}: Titel 16 fett", ws["A1"].font.size == 16 and ws["A1"].font.b)
    wahr("Dokumenteigenschaften ohne Personendaten", wa_.properties.creator == "LuxeStyle CH" and not any(s in (wa_.properties.title or "") for s in T_ALLE))
    ok("Leeres Excel: vier Blätter", load_workbook(p_d).sheetnames, ["Zusammenfassung", "Einnahmen", "Ausgaben", "Hinweise"])

    # ---- 7. Excel MIT Kopf und MIT Vorlagen -----------------------------------------------------------------------------------------------------------------
    wb_ = load_workbook(p_b)
    for ws in wb_:
        ok(f"mit Vorlagen, {ws.title}: kein Wort breiter als seine Spalte", zu_schmale_woerter(ws), [])
    for ws in list(wb_) + list(load_workbook(p_f)):
        ok(f"{ws.title} (mit Vorlagen bzw. überlange Wörter): Zeilenhöhe reicht für den umbrochenen Text", hoehe_reicht(ws), [])
    zb = wb_["Zusammenfassung"]
    col_b = [str(c.value) for c in zb["A"] if c.value is not None]
    ok("Kopf steht vor dem Zeitraum (Zeilen 3–5)", [zb.cell(r, 1).value for r in (3, 4, 5)], [f"Inhaber: {T_NAME}", f"Adresse: {T_ADR}", f"AHV-Nummer: {T_AHV}"])
    wahr("Aufgestellt-Zeile mit Ort", f"Aufgestellt in {T_ORT} am 15.11.2026, Stand der Daten 15.11.2026 09:30" in col_b)
    for ws in wb_:
        if ws.title != "Zusammenfassung":
            wahr(f"Personendaten nicht auf Blatt {ws.title}", not any(s in t for t in [str(c.value) for row in ws.iter_rows() for c in row if c.value is not None] for s in T_ALLE))
    wahr("Personendaten nicht in Kopf-/Fusszeilen", not any(s in t for t in kopf_fuss(wb_) for s in T_ALLE))
    wahr("Personendaten nicht in den Dokumenteigenschaften", not any(s in str(v) for v in vars(wb_.properties).values() for s in T_ALLE))
    with zipfile.ZipFile(p_b) as zp:
        for teil in zp.namelist():
            if teil.startswith("docProps/") or teil.endswith(".rels") or teil == "xl/workbook.xml":
                wahr(f"Personendaten nicht in {teil}", not any(s.encode() in zp.read(teil) for s in T_ALLE))
        blatt_mit = [t for t in zp.namelist() if t.startswith("xl/worksheets/sheet") and any(s.encode() in zp.read(t) for s in T_ALLE)]
        ok("Personendaten stehen nur im Blatt 1 (Zusammenfassung)", blatt_mit, ["xl/worksheets/sheet1.xml"])
    ok("Vorlagen: gelbe Zeilen = Vorlagen, hinter den echten Zeilen", gelbe_zeilen(wb_["Ausgaben"]), list(range(5 + n, 5 + n + len(VORLAGEN))))
    wahr("Vorlagen: «von dir zu ergänzen» nur in der Bemerkung dieser Zeilen", sum("zu ergänzen" in str(c.value) for row in wb_["Ausgaben"].iter_rows() for c in row if c.value) == len(VORLAGEN))
    wahr("Vorlagen: ohne Nummer", all(wb_["Ausgaben"].cell(r, 1).value is None for r in gelbe_zeilen(wb_["Ausgaben"])))
    ok("Hinweise sind mit Vorlagen dieselben (keine Betreiber-Sätze)", " ".join(str(c.value) for row in wb_["Hinweise"].iter_rows() for c in row if c.value is not None), txt_h)
    for ws in wb_:
        ok(f"{ws.title}: jeder Text hat genug Kontrast zum Hintergrund (≥ 4,5 : 1; auch Vorlagen gelb, graue Zeilen, Kopfbänder)", schwacher_kontrast(ws), [])
    txt_hf = " ".join(str(c.value) for row in load_workbook(p_f)["Hinweise"].iter_rows() for c in row if c.value is not None)
    wahr("Hinweise ohne belegten Frankenbetrag: der Satz dazu fehlt, der Rest steht", "Wo der Beleg den tatsächlich belasteten Frankenbetrag nennt" not in txt_hf and "US-Dollar" in txt_hf)
    wahr("Annahmen-Notiz ohne belegten Frankenbetrag: Umrechnung steht im Blatt «Ausgaben»", "Die Annahmen gelten für Beträge in US-Dollar; die Umrechnung steht im Blatt «Ausgaben»." in alle_texte(load_workbook(p_f)))
    ok("Kopf/Vorlagen ändern keine Summenformel", [zb.cell(_zeile_suchen(zb, ZL[k]), 2).value for k in ("umsatz", "erstattet")], [zf.cell(_zeile_suchen(zf, ZL[k]), 2).value for k in ("umsatz", "erstattet")])
    wc = load_workbook(p_c)["Zusammenfassung"]
    zc = _zeile_suchen(wc, "Adresse:")
    wahr("Sehr lange Adresse: verbunden, umbrochen, Zeile hoch genug", any(str(rng).startswith(f"A{zc}:") for rng in wc.merged_cells.ranges) and wc.cell(zc, 1).alignment.wrap_text
         and (wc.row_dimensions[zc].height or 0) >= 30)

    # ---- 8. LibreOffice rechnet nach: Werte gegen die unabhängige Erwartung ------------------------------------------------------------------------------
    neu, grund = _nachrechnen([p_a, p_b, p_c, p_d, p_g])
    nachgerechnet = neu is not None
    if nachgerechnet:
        for name, pfad in (("ohne Kopf", neu[0]), ("mit Kopf/Vorlagen", neu[1]), ("langer Kopf", neu[2])):
            w = load_workbook(pfad, data_only=True)
            wahr(f"{name}: keine Formelfehler", not _fehlerzellen(w))
            k = _kennzahlen(w)
            for key in ("umsatz", "erstattet", "netto", "ausgaben", "ergebnis", "bestellungen", "kunden", "eigen"):
                wahr(f"{name}: {key} = {ERW[key]:.2f} (ist {k[key]})", _nahe(k[key], ERW[key]))
            for kat, label in AUSGABEN_BLOCK:
                wahr(f"{name}: Kategorie {kat} = {cat[kat]:.2f} (ist {k['kat'][kat]})", _nahe(k["kat"][kat], cat[kat]))
            es = k["einnahmen_summe"] or {}
            for sp, soll in (("H", 5), ("I", e_umsatz), ("J", e_erst), ("K", e_umsatz - e_erst), ("L", e_geb)):
                wahr(f"{name}: Summenzeile Einnahmen {sp} = {soll} (ist {es.get(sp)})", _nahe(es.get(sp), soll))
            wahr(f"{name}: Gesamtsumme Ausgaben = Ausgaben total", _nahe(k["ausgaben_summe"], ERW["ausgaben"]))
            wa2 = w["Ausgaben"]
            ok(f"{name}: Beträge CHF je Zeile (USD umgerechnet, Gebühren aus den Bestellungen)", [wa2.cell(5 + i, 9).value for i in range(n)],
               [1.6, r2(7.25 * USD_CHF * (1 + WECHSEL)), 100.0, 1.0, 10.3, 0.45, r2(10.0 * USD_CHF * (1 + WECHSEL)), 28.35, 1.5, 5.0])
            ok(f"{name}: Betrag Original der Gebührenzeilen", [wa2.cell(5, 7).value, wa2.cell(8, 7).value, wa2.cell(13, 7).value], [1.6, 1.0, 1.5])
        wahr("Vorlagen-Zeilen rechnen leer (kein Betrag CHF)", all(load_workbook(neu[1], data_only=True)["Ausgaben"].cell(r, 9).value in (None, "") for r in range(5 + n, 5 + n + len(VORLAGEN))))
        # Gebühren-Probe: jede Monatszeile = Summe der Kundenzeilen dieses Monats (Monatsende, Zeitzone, negative Gebühr, Eigenbestellung/abgelaufen zählen nicht)
        wg_f = load_workbook(p_g)["Ausgaben"]
        ok("Gebühren-Probe: Zeilen je Monat (Datum, Beschreibung, Beleg); September (nur Eigenbestellung/abgelaufen) und Oktober (ohne Gebühr) haben keine Zeile",
           [((wg_f.cell(5 + i, 2).value.date() if wg_f.cell(5 + i, 2).value else None), wg_f.cell(5 + i, 5).value, wg_f.cell(5 + i, 6).value) for i in range(len(GB_SOLL))], [(d_, b_, q_) for d_, b_, q_, _w, _e in GB_SOLL])
        ok("Gebühren-Probe: keine weitere Ausgabenzeile (nur die fünf Monate)", [wg_f.cell(5 + len(GB_SOLL), c_).value for c_ in range(1, 11)], [None] * 10)
        for i, (_d, _b, _q, _w, (j_, m_, ld_)) in enumerate(GB_SOLL):
            fml = str(wg_f.cell(5 + i, 7).value)
            wahr(f"Gebühren-Probe {m_:02d}/{j_}: Formel von 1. bis {ld_}. des Monats, nur Kundenzeilen",
                 fml.startswith("=SUMIFS(") and '"Kunde"' in fml and f'">="&DATE({j_},{m_},1)' in fml and f'"<="&DATE({j_},{m_},{ld_})' in fml)
        wg_n = load_workbook(neu[4], data_only=True)
        ok("Gebühren-Probe: Monatssummen (LibreOffice)", [wg_n["Ausgaben"].cell(5 + i, 7).value for i in range(len(GB_SOLL))], [w_ for _d, _b, _q, w_, _e in GB_SOLL])
        kg = _kennzahlen(wg_n)
        ok("Gebühren-Probe: Summenzeile Einnahmen (Spalte L), Zusammenfassung und Ausgaben total stimmen überein (3.55)",
           (round(kg["einnahmen_summe"]["L"], 2), round(kg["kat"]["Zahlungsgebühren"], 2), round(kg["ausgaben"], 2), round(kg["ausgaben_summe"], 2)), (GB_SUMME,) * 4)
        wahr("Gebühren-Probe: Formelprobe grün", formelprobe(p_g)[0] is True)
        kd = _kennzahlen(load_workbook(neu[3], data_only=True))
        wahr("Leeres Excel rechnet 0 ohne Fehler", all(kd[k] == 0 for k in ("umsatz", "erstattet", "netto", "ausgaben", "ergebnis", "bestellungen", "kunden", "eigen")))
        # Zwischenwerte im Excel selbst (Excel im geschützten Modus rechnet nicht): gleich den nachgerechneten Werten
        for name, ist_p, soll_p in (("ohne Kopf", p_a, neu[0]), ("mit Kopf/Vorlagen", p_b, neu[1])):
            formeln, eingebettet, gerechnet = load_workbook(ist_p), load_workbook(ist_p, data_only=True), load_workbook(soll_p, data_only=True)
            fehlt = []
            for ws in formeln:
                for row in ws.iter_rows():
                    for c in row:
                        if isinstance(c.value, str) and c.value.startswith("="):
                            a_, b_ = eingebettet[ws.title][c.coordinate].value, gerechnet[ws.title][c.coordinate].value
                            if not ((a_ in (None, "") and b_ in (None, "")) or (isinstance(a_, (int, float)) and isinstance(b_, (int, float)) and abs(a_ - b_) < 1e-9) or a_ == b_):
                                fehlt.append(f"{ws.title}!{c.coordinate} {a_!r} != {b_!r}")
            ok(f"{name}: eingebettete Zwischenwerte = LibreOffice-Werte", fehlt[:3], [])
        wahr("Zwischenwerte vorhanden (Umsatz brutto)", load_workbook(p_a, data_only=True)["Zusammenfassung"].cell(_zeile_suchen(zf, ZL["umsatz"]), 2).value == e_umsatz)

    # ---- 8b. Die Formelprobe selbst: gesunde Datei grün, absichtlich beschädigte Dateien rot
    if nachgerechnet:
        # LibreOffice muss WIRKLICH neu rechnen: in einer Kopie werden die Zwischenwerte der Zusammenfassung auf 7 gesetzt
        p_falsch = os.path.join(tmp, "zwischenwerte_falsch.xlsx")
        with zipfile.ZipFile(p_a) as zin, zipfile.ZipFile(p_falsch, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                daten = zin.read(item.filename)
                if item.filename == "xl/worksheets/sheet1.xml":
                    daten = re.sub(rb"(</f>)<v>[^<]*</v>", rb"\1<v>7</v>", daten)
                zout.writestr(item, daten)
        ok("Testdatei mit falschen Zwischenwerten (Umsatz brutto steht auf 7)", load_workbook(p_falsch, data_only=True)["Zusammenfassung"].cell(_zeile_suchen(zf, ZL["umsatz"]), 2).value, 7)
        neu_falsch, _g = _nachrechnen([p_falsch])
        ok("Nachrechnen überschreibt falsche Zwischenwerte (LibreOffice rechnet wirklich neu)", _kennzahlen(load_workbook(neu_falsch[0], data_only=True))["umsatz"] if neu_falsch else None, e_umsatz)
        ok_, text_ = formelprobe(p_a)
        wahr("Formelprobe: gesunde Datei grün und mit Summen im Text (%s)" % text_, ok_ is True and "Umsatz 130.00," in text_ and "Netto 100.00," in text_ and "Ausgaben 162.64," in text_ and "Kunden 3" in text_)
        pk = os.path.join(tmp, "kaputt.xlsx")
        for name, label, wert in (("Ausgaben total falsch", ZL["ausgaben"], 1.0), ("Netto falsch", ZL["netto"], 5.0), ("Ergebnis falsch", ZL["ergebnis"], 5.0),
                                  ("Formelfehler #DIV/0!", ZL["kurs"], "=1/0")):
            wb_k = load_workbook(p_a)
            wb_k["Zusammenfassung"].cell(_zeile_suchen(wb_k["Zusammenfassung"], label), 2).value = wert
            wb_k.save(pk)
            ok_k, text_k = formelprobe(pk)
            wahr(f"Formelprobe meldet «{name}» (Antwort: {text_k[:60]})", ok_k is False)
        from openpyxl import Workbook
        wb_alt = Workbook()
        wb_alt.active.title = "Übersicht"
        wb_alt.save(pk)
        ok_alt, text_alt = formelprobe(pk)
        wahr("Formelprobe meldet eine alte Fassung ohne Blatt «Zusammenfassung» (kein Absturz)", ok_alt is False and "Zusammenfassung" in text_alt)
        wb_k = load_workbook(p_a)
        wb_k["Einnahmen"].cell(_zeile_suchen(wb_k["Einnahmen"], SUMMENZEILE_E), 9).value = 1.0           # Summenzeile Einnahmen ≠ Zusammenfassung
        wb_k.save(pk)
        wahr("Formelprobe meldet eine falsche Summenzeile Einnahmen", formelprobe(pk)[0] is False)
        wb_k = load_workbook(p_a)
        wb_k["Ausgaben"].cell(_zeile_suchen(wb_k["Ausgaben"], SUMMENZEILE_A), 9).value = 1.0    # Gesamtsumme Ausgaben ≠ Zusammenfassung
        wb_k.save(pk)
        wahr("Formelprobe meldet eine falsche Gesamtsumme Ausgaben", formelprobe(pk)[0] is False)

    # ---- 9. Ganzer Ablauf offline: bauen() und main() mit Testdaten statt Shopify/CJ ----------------------------------------------------------------------
    echt = {n_: globals()[n_] for n_ in ("shopify_orders", "cj_zeilen", "eigene_kunden_id")}
    globals().update(shopify_orders=lambda v, b: orders, cj_zeilen=lambda v, b: list(cj), eigene_kunden_id=lambda: "gid://shopify/Customer/9")
    try:
        ex = os.path.join(tmp, "extern.json")
        with open(ex, "w", encoding="utf-8") as fh:        # altes Format (ohne «anbieter») UND neues Format
            json.dump({"ausgaben": [{"datum": "2026-11-25", "kategorie": "Werbung", "beschreibung": "TESTWERBER Ads, Zeitraum …", "beleg": "Bericht", "betrag": 28.35, "waehrung": "CHF", "bemerkung": ""},
                                    {"datum": "2026-10-01", "kategorie": "Software", "anbieter": "TESTTOOL GmbH", "beschreibung": "Abo", "beleg": "Rechnung 3", "betrag": 12, "waehrung": "USD"}]}, fh)
        p_e = os.path.join(tmp, "e_bauen.xlsx")
        r = bauen(von, bis, p_e, ex, True, kopf={"name": T_NAME}, vorlagen=False)
        ok("bauen(): Rückgabe", (r["bestellungen_kunden"], r["brutto"], r["erstattet"], r["eigen"], r["cj_auftraege"], r["ausgaben_zeilen"]), (4, 130.0, 30.0, 1, 1, 3))
        ae = load_workbook(p_e)["Ausgaben"]
        ok("bauen(): Zeilen nach Datum mit Anbieter (CJ und extern.json neu und alt gemischt)", [(ae.cell(r_, 2).value.date(), ae.cell(r_, 4).value) for r_ in range(5, 11)],
           [(dt.date(2026, 6, 30), "Shopify Payments"), (dt.date(2026, 7, 31), "Shopify Payments"), (dt.date(2026, 8, 1), "CJ Dropshipping"), (dt.date(2026, 10, 1), "TESTTOOL GmbH"),
            (dt.date(2026, 11, 25), "TESTWERBER Ads"), (dt.date(2026, 12, 8), "Shopify Payments")])

        def cli(args):
            alt = sys.argv
            sys.argv = ["ak_bern_aufstellung.py"] + args
            puffer = io.StringIO()
            code = 0
            try:
                with contextlib.redirect_stdout(puffer):
                    main()
            except SystemExit as e:
                code = e.code
            finally:
                sys.argv = alt
            return code, puffer.getvalue()

        pf = os.path.join(tmp, "f_cli.xlsx")
        kopf_schreiben({"name": T_NAME, "adresse": T_ADR, "ahv": T_AHV})
        code, text = cli(["--von", "2026-06-10", "--bis", "2026-12-08", "--ausgabe", pf, "--extern", ex])
        ok("CLI ohne --kopf/--vorlagen: Ende gut", code, 0)
        wf = load_workbook(pf)
        wahr("CLI ohne --kopf/--vorlagen: Excel ohne Kopf, ohne gelbe Zeilen", not any("Inhaber:" in t for t in alle_texte(wf)) and gelbe_zeilen(wf["Ausgaben"]) == [])
        wahr("CLI: Formelprobe meldet ok", (not nachgerechnet) or "Formelprobe ok" in text)
        pg = os.path.join(tmp, "g_cli.xlsx")
        code, text = cli(["--von", "2026-06-10", "--bis", "2026-12-08", "--ausgabe", pg, "--extern", ex, "--kopf", kp, "--vorlagen"])
        ok("CLI mit --kopf/--vorlagen: Ende gut", code, 0)
        wg = load_workbook(pg)
        wahr("CLI mit --kopf/--vorlagen: Kopf auf der Zusammenfassung, gelbe Zeilen da", f"Inhaber: {T_NAME}" in [c.value for c in wg["Zusammenfassung"]["A"]] and len(gelbe_zeilen(wg["Ausgaben"])) == len(VORLAGEN))
        wahr("CLI druckt keinen Wert der Kopf-Datei", not any(s in text for s in T_ALLE))
        code, text = cli(["--ausgabe", os.path.join(tmp, "h.xlsx"), "--kopf", os.path.join(REPO, "KEINE-KOPF-DATEI-IM-REPO.json")])
        wahr("CLI verweigert eine Kopf-Datei im Repo (kein Excel entsteht)", isinstance(code, str) and "NICHT ins Repo" in code and not os.path.exists(os.path.join(tmp, "h.xlsx")))
        # Ausgabe im Repo — direkt und über einen Symlink — wird verweigert. Nur gegen ein SCHEIN-Repo im Temp-Ordner: ein Fehler im Schutz darf nie eine Datei ins echte (öffentliche) Repo schreiben
        schein = os.path.join(tmp, "scheinrepo")
        os.makedirs(os.path.join(schein, "dropship"))
        os.symlink(os.path.join(schein, "dropship"), os.path.join(tmp, "lnk_ordner"))
        os.symlink(os.path.join(schein, "dropship", "Y.xlsx"), os.path.join(tmp, "lnk_datei.xlsx"))
        repo_echt = globals()["REPO"]
        globals()["REPO"] = schein
        try:
            code_r, _t = cli(["--ausgabe", os.path.join(schein, "dropship", "Z.xlsx")])
            code_o, _t = cli(["--ausgabe", os.path.join(tmp, "lnk_ordner", "X.xlsx")])
            code_d, _t = cli(["--ausgabe", os.path.join(tmp, "lnk_datei.xlsx")])
            code_k, _t = cli(["--ausgabe", os.path.join(tmp, "kein_link.xlsx")])
            kopf_im_schein = os.path.join(schein, "kopf.json")
            with open(kopf_im_schein, "w", encoding="utf-8") as fh:
                fh.write("{}")
            os.symlink(kopf_im_schein, os.path.join(tmp, "lnk_kopf.json"))
            code_kopf, _t = cli(["--ausgabe", os.path.join(tmp, "k.xlsx"), "--kopf", os.path.join(tmp, "lnk_kopf.json")])
        finally:
            globals()["REPO"] = repo_echt
        wahr("CLI verweigert die Ausgabe im Repo (direkter Pfad; keine Datei im Repo)", isinstance(code_r, str) and "NICHT ins Repo" in code_r and not os.path.exists(os.path.join(schein, "dropship", "Z.xlsx")))
        wahr("CLI verweigert eine Ausgabe über einen Symlink-Ordner, der ins Repo zeigt (keine Datei im Repo)", isinstance(code_o, str) and "NICHT ins Repo" in code_o and not os.path.exists(os.path.join(schein, "dropship", "X.xlsx")))
        wahr("CLI verweigert eine Ausgabe-Datei, die ein Symlink ins Repo ist", isinstance(code_d, str) and "NICHT ins Repo" in code_d and not os.path.exists(os.path.join(schein, "dropship", "Y.xlsx")))
        ok("CLI schreibt eine Ausgabe ausserhalb des Repos ohne Link wie gewohnt", (code_k, os.path.exists(os.path.join(tmp, "kein_link.xlsx"))), (0, True))
        wahr("CLI verweigert eine Kopf-Datei über einen Symlink ins Repo", isinstance(code_kopf, str) and "NICHT ins Repo" in code_kopf)
    finally:
        globals().update(echt)

    # ---- 9b. Warnungen vor dem Speichern (stderr), nie mit Zelleninhalt ------------------------------------------------------------------------------------
    sauber = _ausgaben_aufbereiten(z, cj + [{"datum": dt.date(2026, 9, 5), "kategorie": "Software", "anbieter": "Zoho Corporation GmbH", "beschreibung": "Zoho Mail Lite, Jahresabo, Domain",
                                              "beleg": "Rechnung 2, Seite 1", "betrag": 11, "waehrung": "CHF"},
                                             {"datum": dt.date(2026, 9, 6), "kategorie": "Software", "anbieter": "Zoho Corporation GmbH", "beschreibung": "Rechnung 3: Zoho Workplace «Mail Lite 5gb», 1 Benutzer",
                                              "beleg": "Rechnung 3, Seite 1", "betrag": 11, "waehrung": "CHF"}], bis, False, von=von)
    def gebuehr_zeile(von_, bis_):
        e_ = einnahmen_zeilen([bestellung(3001, "2026-06-15T10:00:00Z", "PAID", "10.00", "0", 31, "CH", 1, "0.50")], "")
        return _ausgaben_aufbereiten(e_, [], bis_, False, von=von_)[0]["beschreibung"]
    ok("Gebührenzeile: Zeitraum ab dem 1. des Monats → ohne «(ab …)»; Zeitraum innerhalb eines Monats → «(von–bis)»; bis zum Monatsletzten → ohne «(bis …)»",
       (gebuehr_zeile(dt.date(2026, 6, 1), dt.date(2026, 6, 30)), gebuehr_zeile(dt.date(2026, 6, 10), dt.date(2026, 6, 20)), gebuehr_zeile(dt.date(2026, 6, 10), dt.date(2026, 6, 30))),
       ("Gebühren auf Kundenzahlungen, Juni 2026", "Gebühren auf Kundenzahlungen, Juni 2026 (10.06.–20.06.)", "Gebühren auf Kundenzahlungen, Juni 2026 (ab 10.06.)"))
    ok("Hinweise: sauber (CJ-Zeilen, Gebührenzeilen, Produktnamen «Zoho Mail Lite» und «Mail Lite 5gb» in der Beschreibung) → keine Warnung", _hinweise_vor_dem_speichern(sauber), [])
    unsauber = _ausgaben_aufbereiten([], [{"datum": dt.date(2026, 9, 2), "kategorie": "Werbung", "beschreibung": "TESTWERBER Ads, gemessen am 07.12.2026 (UTC)", "beleg": "Rechnungen → Abrechnung",
                                           "betrag": 3, "waehrung": "CHF", "bemerkung": "Mail vom 23.11.; Balance Due 0,00"}], bis, False, von=von)
    wh_ = _hinweise_vor_dem_speichern(unsauber)
    wahr("Hinweise: Arbeitssprache (gemessen, →, UTC, Mail, Balance Due) und fehlende Ware werden genannt, mit Nummer und Feld",
         len(wh_) == 6 and all(any(f"«{w}»" in h for h in wh_) for w in ("gemessen", "→", "UTC", "Mail", "Balance Due")) and "Beschreibung Nr. 1" in " ".join(wh_) and "Beleg Nr. 1" in " ".join(wh_)
         and "Bemerkung Nr. 1" in " ".join(wh_) and "keine Ausgabe der Kategorie «Ware»" in " ".join(wh_))
    wahr("Hinweise nennen nie den Zelleninhalt", not any(w in " ".join(wh_) for w in ("TESTWERBER", "07.12.2026", "23.11.", "0,00")))
    ok("Hinweise: mit einer Ware-Zeile entfällt der Ware-Hinweis (gelbe Vorlagenzeilen zählen nicht)",
       ([h for h in _hinweise_vor_dem_speichern(_ausgaben_aufbereiten([], [{"datum": dt.date(2026, 9, 2), "kategorie": "Ware", "beschreibung": "x", "betrag": 1}], bis, False, von=von)) if "Ware" in h],
        [h for h in _hinweise_vor_dem_speichern(_ausgaben_aufbereiten([], [], bis, True, von=von)) if "Ware" in h] != []), ([], True))
    viele = _hinweise_vor_dem_speichern(_ausgaben_aufbereiten([], [{"datum": dt.date(2026, 9, 2), "kategorie": "Ware", "beschreibung": f"Posten {i_}, UTC", "betrag": 1} for i_ in range(14)], bis, False, von=von))
    ok("Hinweise: höchstens 12 Nummern je Feld, danach «…» (14 Treffer: Nr. 1–12 und …)", viele, ["Hinweis: «UTC» (Arbeitssprache) in Beschreibung Nr. 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 … — für die Kasse in ganzen Sätzen umschreiben."])
    err_ = io.StringIO()
    with contextlib.redirect_stderr(err_):
        p_w = os.path.join(tmp, "w_hinweise.xlsx")
        schreibe_xlsx(p_w, von, bis, stand, [], [{"datum": dt.date(2026, 9, 2), "kategorie": "Werbung", "beschreibung": "TESTWERBER Ads, UTC", "beleg": "x", "betrag": 3, "waehrung": "CHF"}])
    wahr("schreibe_xlsx druckt die Hinweise auf stderr und schreibt das Excel trotzdem", "«UTC»" in err_.getvalue() and "TESTWERBER" not in err_.getvalue() and os.path.exists(p_w))

    # ---- 9c. LibreOffice nicht startbar / ohne nice und timeout: nie ein Absturz ---------------------------------------------------------------------------
    lo_echt, which_echt = globals()["_lo"], shutil.which
    try:
        globals()["_lo"] = lambda: os.path.join(tmp, "gibt-es-nicht", "soffice")
        ok("LibreOffice nicht startbar, mit nice/timeout davor (Endstatus ≠ 0): _libreoffice meldet False", versuche(lambda: _libreoffice("xlsx", [p_d], tmp)), False)
        shutil.which = lambda name, *a, **k: None if name in ("nice", "timeout") else which_echt(name, *a, **k)
        ok("LibreOffice nicht startbar, ohne nice/timeout (Programm nicht startbar → OSError): _libreoffice meldet False statt abzustürzen", versuche(lambda: _libreoffice("xlsx", [p_d], tmp)), False)
        shutil.which = which_echt
        p_h = os.path.join(tmp, "h_ohne_lo.xlsx")
        wahr("schreibe_xlsx bei nicht startbarem LibreOffice: läuft durch, Excel da und lesbar (Zwischenwerte fehlen nur)",
             versuche(lambda: schreibe_xlsx(p_h, von, bis, stand, [], [])) == p_h and os.path.exists(p_h) and load_workbook(p_h).sheetnames[0] == "Zusammenfassung")
    finally:
        globals()["_lo"] = lo_echt
        shutil.which = which_echt
    ohne = _lo_befehl("SO", "/prof", "xlsx", ["a.xlsx"], "/aus", which=lambda n: None)
    mit = _lo_befehl("SO", "/prof", "xlsx", ["a.xlsx"], "/aus", which=lambda n: "/x/" + n)
    ok("LibreOffice-Kommandozeile ohne nice/timeout im PATH beginnt mit LibreOffice selbst", ohne[0], "SO")
    ok("LibreOffice-Kommandozeile mit nice/timeout: beide davor, in dieser Reihenfolge", mit[:6], ["/x/nice", "-n", "15", "/x/timeout", "150", "SO"])
    ok("LibreOffice-Kommandozeile: eigenes Profil, ohne Oberfläche, Ziel und Ausgabeordner", (ohne[1:], mit[6:] == ohne[1:]),
       (["-env:UserInstallation=file:///prof", "--headless", "--norestore", "--convert-to", "xlsx", "--outdir", "/aus", "a.xlsx"], True))
    if _lo():
        try:
            shutil.which = lambda name, *a, **k: None if name in ("nice", "timeout") else which_echt(name, *a, **k)
            ohne_nice = os.path.join(tmp, "ohne_nice")
            os.makedirs(ohne_nice)
            wahr("Ohne nice/timeout im PATH läuft LibreOffice trotzdem (Zeitgrenze über Python)", _libreoffice("xlsx", [p_d], ohne_nice) is True and os.path.exists(os.path.join(ohne_nice, "d_leer.xlsx")))
        finally:
            shutil.which = which_echt

    # ---- 10. Druckprobe: PDF über LibreOffice, Seiten lesen ----------------------------------------------------------------------------------------------
    gedruckt = False
    if _lo() and shutil.which("pdftotext") and shutil.which("pdfinfo"):
        pdfdir = os.path.join(tmp, "pdf")
        os.makedirs(pdfdir)
        _libreoffice("pdf", [p_a, p_b, p_c, p_f], pdfdir)
        roh = subprocess.run(["pdftotext", "-raw", os.path.join(pdfdir, "f_lange_woerter.pdf"), "-"], capture_output=True, text=True).stdout
        flach_roh = re.sub(r"\s+", "", roh)
        wahr("Druck: überlange Wörter (Dateiname, Bemerkung) sind vollständig gedruckt, nichts abgeschnitten", re.sub(r"\s+", "", L_BELEG) in flach_roh and L_BEM in flach_roh)
        for name, pfad in (("ohne Kopf", "a_ohne_kopf"), ("mit Kopf", "b_mit_kopf"), ("langer Kopf", "c_langer_kopf")):
            pdf = os.path.join(pdfdir, pfad + ".pdf")
            if not os.path.exists(pdf):
                f.append(f"Druckprobe {name}: kein PDF")
                continue
            gedruckt = True
            info = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
            seiten_n = int(re.search(r"Pages:\s+(\d+)", info).group(1))
            seiten = [subprocess.run(["pdftotext", "-layout", "-f", str(i), "-l", str(i), pdf, "-"], capture_output=True, text=True).stdout for i in range(1, seiten_n + 1)]
            blatt_je_seite = [next((b for b in ("Zusammenfassung", "Einnahmen", "Ausgaben", "Hinweise") if (s.strip().splitlines() or [""])[0].rstrip().endswith(b)), None) for s in seiten]
            wahr(f"Druck {name}: Zusammenfassung genau eine Seite, dann Einnahmen, Ausgaben, Hinweise (Seiten: {blatt_je_seite})",
                 blatt_je_seite[0] == "Zusammenfassung" and None not in blatt_je_seite and blatt_je_seite == sorted(blatt_je_seite, key=("Zusammenfassung", "Einnahmen", "Ausgaben", "Hinweise").index)
                 and blatt_je_seite.count("Zusammenfassung") == 1 and blatt_je_seite[-1] == "Hinweise")
            wahr(f"Druck {name}: keine leere Seite", all(len(re.sub(r"\s", "", s)) > 60 for s in seiten))
            wahr(f"Druck {name}: nirgends ### (zu schmale Spalte)", all("###" not in s for s in seiten))
            wahr(f"Druck {name}: Fusszeile «LuxeStyle CH · Seite x von y» auf jeder Seite", all(re.search(r"LuxeStyle CH · Seite \d+ von \d+", s) for s in seiten))
            wahr(f"Druck {name}: Titel, ERGEBNIS und Rechnungsart auf Seite 1", S_TITEL in seiten[0] and "ERGEBNIS" in seiten[0] and S_ART in re.sub(r"\s+", " ", seiten[0]))
            wahr(f"Druck {name}: Rechnungsart-Satz und Annahmen-Notiz stehen je in EINER Zeile (kein Einzelwort in der zweiten Zeile)",
                 any(S_ART + "." in re.sub(r"\s+", " ", zl) for zl in seiten[0].splitlines()) and any("Blatt «Ausgaben»" in zl and "Die Annahmen gelten" in zl for zl in seiten[0].splitlines()))
            bb1 = subprocess.run(["pdftotext", "-bbox", "-f", "1", "-l", "1", pdf, "-"], capture_output=True, text=True).stdout
            auf = sorted((float(m_[1]), float(m_[0])) for m_ in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="[\d.]+" yMax="[\d.]+">Aufstellung</word>', bb1))
            wahr(f"Druck {name}: Titel und Kopfzeile auf Seite 1 stehen links bündig (Abstand {abs(auf[0][1] - auf[1][1]) if len(auf) >= 2 else '?'} pt)", len(auf) >= 2 and abs(auf[0][1] - auf[1][1]) < 6)
            w1 = re.findall(r'<word xMin="[\d.]+" yMin="([\d.]+)" xMax="([\d.]+)" yMax="[\d.]+">([^<]*)</word>', bb1)
            kopf_rechts = [float(m_[1]) for m_ in w1 if m_[2] == "Zusammenfassung" and float(m_[0]) < 40]
            inhalt_rechts = max((float(m_[1]) for m_ in w1 if float(m_[0]) > 100), default=0)
            wahr(f"Druck {name}: Inhalt und Kopfzeile auf Seite 1 enden rechts bündig (Abstand {abs(kopf_rechts[0] - inhalt_rechts) if kopf_rechts else '?'} pt)", bool(kopf_rechts) and abs(kopf_rechts[0] - inhalt_rechts) < 10)
            for i_, b_ in enumerate(blatt_je_seite):                     # Schriftgrösse der Querformatseiten: Wortkästen ≈ 1,22 × Schriftgrösse
                if b_ in ("Einnahmen", "Ausgaben"):
                    bb = subprocess.run(["pdftotext", "-bbox", "-f", str(i_ + 1), "-l", str(i_ + 1), pdf, "-"], capture_output=True, text=True).stdout
                    hoehen = sorted(float(m_[1]) - float(m_[0]) for m_ in re.findall(r'<word xMin="[\d.]+" yMin="([\d.]+)" xMax="[\d.]+" yMax="([\d.]+)">', bb))
                    gross = hoehen[len(hoehen) // 2] / 1.22 if hoehen else 0
                    wahr(f"Druck {name}: Seite {i_ + 1} ({b_}) Schrift ≥ 7,9 pt (ist {gross:.2f} pt)", gross >= 7.9)
            einn_seiten = [sx for sx, bx in zip(seiten, blatt_je_seite) if bx == "Einnahmen"]
            zl_1001 = next((zl for sx in einn_seiten for zl in sx.splitlines() if "#1001" in zl), "")
            wahr(f"Druck {name}: Null als Strich (Bestellung #1001: Erstattet –, nicht 0.00)", "–" in zl_1001 and not re.search(r"(?<![\d.])0\.00", zl_1001) and "50.00" in zl_1001)
            wahr(f"Druck {name}: Summenzeilen gedruckt", any("Summe Kundenbestellungen" in s for s in seiten) and any("Gesamtsumme Ausgaben" in s for s in seiten))
            if name == "ohne Kopf":
                wahr("Druck ohne Kopf: keine Testpersonendaten", not any(s in "".join(seiten) for s in T_ALLE))
            else:
                wahr(f"Druck {name}: Personendaten nur auf Seite 1", all(s in seiten[0] for s in (T_NAME, T_AHV)) and not any(s in "".join(seiten[1:]) for s in T_ALLE))
            if name == "langer Kopf":
                flach = re.sub(r"\s+", " ", seiten[0])
                wahr("Druck langer Kopf: die ganze Adresse ist gedruckt (nichts abgeschnitten)", all(f"TESTZUSATZ{i}," in flach for i in range(1, 15)) and "0000 TESTORT" in flach)
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f))
        return 1
    print("SELBSTTEST ok (Anonymisierung, Eigenbestellung, unbezahlt, Zeitzone, CJ-Filter und -Status, Anbieter-Ableitung und -Kürzung, Kopf-Datei, Eingabeprüfung samt betrag_chf, "
          "vier Blätter mit Formeln/Summenzeilen/Sortierung, Zahlungsgebühren je Monat (Monatsenden, negative Gebühr, Eigenbestellung), Kopf nur mit --kopf und nur auf der Zusammenfassung, "
          "Vorlagen nur mit --vorlagen, Druckeinstellungen, Kontrast, Warnungen vor dem Speichern, Repo-Schutz auch über Symlinks, LibreOffice ohne nice/timeout, bauen()/CLI offline"
          + (", LibreOffice-Nachrechnung gegen unabhängige Erwartung und eingebettete Zwischenwerte" if nachgerechnet else ", LibreOffice-Nachrechnung ÜBERSPRUNGEN (LibreOffice fehlt)")
          + (", Druckprobe als PDF)" if gedruckt else ", Druckprobe ÜBERSPRUNGEN (LibreOffice/pdftotext fehlt))"))
    return 0


def main():
    ap = argparse.ArgumentParser(description="Aufstellung der Einnahmen und Ausgaben als Excel (Shopify, CJ, extern.json).")
    ap.add_argument("--von", default="2026-06-10")
    ap.add_argument("--bis", default="2026-12-31")
    ap.add_argument("--ausgabe", default="")
    ap.add_argument("--extern", default="", help="JSON mit weiteren Ausgaben (Format im Kopf des Werkzeugs, optional «anbieter»)")
    ap.add_argument("--ohne-cj", action="store_true")
    ap.add_argument("--kopf", default="", help="JSON-Datei AUSSERHALB des Repos mit name/adresse/ahv/ort für den Briefkopf der Zusammenfassung (optional; Werte werden nie ausgegeben)")
    ap.add_argument("--vorlagen", action="store_true", help="gelbe «von dir zu ergänzen»-Leerzeilen im Blatt Ausgaben einschalten (Standard: aus)")
    ap.add_argument("--selbsttest", action="store_true")
    a = ap.parse_args()
    if a.selbsttest:
        sys.exit(selbsttest())
    if not a.ausgabe:
        ap.error("--ausgabe fehlt")
    if im_repo(a.ausgabe):
        sys.exit("⛔ Die Aufstellung gehört NICHT ins Repo (Geschäftsdaten): Ausgabe nach /tmp oder ins Scratchpad.")
    kopf = lade_kopf(a.kopf) if a.kopf else None
    r = bauen(dt.date.fromisoformat(a.von), dt.date.fromisoformat(a.bis), a.ausgabe, a.extern or None, not a.ohne_cj, kopf=kopf, vorlagen=a.vorlagen)
    print(json.dumps(r, ensure_ascii=False))
    ok, text = formelprobe(a.ausgabe)
    print(text)
    if ok is False:
        sys.exit(1)


if __name__ == "__main__":
    main()
