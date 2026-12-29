#!/usr/bin/env python3
"""Bestell-Ampel: EINE Zeile für die Keepalive-Ausgabe.

Betreiber 03.09.2026: «die bestellungen von kunden müssen sofort erledigt werden und alles
reibungslos». Bis dahin stand ein Fehlschlag des Bestell-Automaten nur in dessen Log — bei #1016
hat es niemand gesehen, bis von Hand nachgeschaut wurde. Diese Zeile steht ab jetzt in JEDER
stündlichen Keepalive-Meldung: bezahlte, unerfüllte Bestellungen mit Alter und dem Stand des
CJ-Auftrags (LX<nr>) aus dropship/_cj_order_watch_state.json.

Meldet nur. Liest Shopify (1 Abfrage) und die lokale Watch-Datei; für eine UNBEZAHLTE CJ-Bestellung zusätzlich den CJ-Bestand der
Menge (seit 03.12.2026, nur lesen, 1 + n CJ-Abfragen, nichts wird blockiert). Bei Fehler: eine Zeile
«BESTELLUNGEN: unklar (…)» — ein Ausfall darf nie wie «alles erledigt» aussehen.
"""
import json, os, sys, time, urllib.request, datetime as dt

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = "au3j0y-hq.myshopify.com"

CJ_STATUS = {"CREATED": "angelegt, UNBEZAHLT", "IN_CART": "im CJ-Warenkorb, UNBEZAHLT", "UNPAID": "UNBEZAHLT",
             "UNSHIPPED": "bezahlt, wartet auf Versand", "SHIPPED": "versandt", "DELIVERED": "zugestellt",
             "TRASH": "verworfen", "CANCELLED": "storniert"}
ZAHLLISTE = "https://cjdropshipping.com/mine/dropshipping/orderList?orderType=5"   # wartende Zahlungen (ZAHLUNG-LINKS-MERKEN.md)
LEDGER = os.path.join(REPO, "dropship/_cj_orders_done.txt")
RUNNER_LOG = "/tmp/cj_fulfill_runner.log"          # Bestell-Dauerlauf (cj_fulfill_runner.sh, alle 5 Minuten)


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cj_sku    # 06.12.2026 (Rang 5): EINE Quelle für «wer bestellt diese Ware?» — dieselbe Antwort wie im Bestellmotor
ZUORDNUNG = os.path.join(REPO, "dropship", "_cj_varianten_zuordnung.tsv")   # belegte Ersatz-Zuordnungen (Kristall-Set #1020), dieselbe Datei wie cj_order_engine.zuordnung_vid


def _zuordnung(sku, pfad=None):
    """Wahr, wenn für diese Nicht-CJ-SKU eine belegte Zuordnung zu einer CJ-Variante besteht (Datei fehlt → falsch, nie ein Fehler)."""
    try:
        for z in open(pfad or ZUORDNUNG, encoding="utf-8"):
            f = z.rstrip("\n").split("\t")
            if len(f) >= 2 and not z.startswith("#") and f[0].strip().upper() == (sku or "").strip().upper():
                return True
    except OSError:
        pass
    return False


def frist_h(familien):
    """Stunden, nach denen eine bezahlte Bestellung ohne CJ-Auftrag warnt: CJ-Ware UND Ware ohne Bestellweg 0,75 (der Automat legt nach ~15 min an bzw. meldet nach 45 min),
    nur versorgte Fremdware (Fortura/Printful/Prodigi, `cj_sku.familie` = 'eigen') bleibt bei 2 h. Vor dem 06.12.2026 zählte nur «SKU beginnt mit CJ» für 45 min."""
    return 2 if all(f == "eigen" for f in familien) else 0.75


def endstatus_warnung(stati, unerfuellt):
    """CJ-Auftrag tot oder abgeschlossen, die Shopify-Bestellung aber noch offen → Warnzusatz MIT Handlungsanweisung, sonst ''.
    TRASH/CANCELLED: der Auftrag wird nie versandt (immer). CLOSED: CJ hat ihn nach der Zustellung abgeschlossen — steht die Shopify-Bestellung noch UNERFÜLLT da, fehlt die Versandmeldung an die Kundin
    (cj_fulfill_engine erfüllt nur SHIPPED/DELIVERED); teilerfüllte Bestellungen bleiben still (der CJ-Teil ist dort längst erfüllt)."""
    if "TRASH" in stati:
        return " ⚠️ CJ-Auftrag verworfen (TRASH) → neu anlegen oder erstatten"
    if "CANCELLED" in stati:
        return " ⚠️ CJ-Auftrag storniert → neu anlegen oder erstatten"
    if unerfuellt and "CLOSED" in stati:
        return " ⚠️ CJ-Auftrag CLOSED, Shopify noch unerfüllt → Tracking prüfen und von Hand erfüllen"
    return ""


def warnung(h, stati, unerfuellt, familien):
    """⚠️-Zusatz einer Bestell-Zeile (ohne die Sonderfälle Fortura/Unversandt/Handbestellung): Endstatus des CJ-Auftrags, sonst «kein CJ-Auftrag nach der Frist»."""
    end = endstatus_warnung(stati, unerfuellt)
    if end:
        return end
    return " ⚠️" if (not stati and h > frist_h(familien)) else ""


def engine_grund(nr, pfad=RUNNER_LOG):
    """04.12.2026 (#1053): WARUM hat eine bezahlte Bestellung noch keinen CJ-Auftrag? Die letzte Zeile des Bestell-Automaten zu dieser Nummer
    («#1053: CJ-Punkte knapp (16900500) — nächster Lauf», «⏳ erst 9 min alt …», «⚠️ Variante nicht gefunden …») aus dem Ende des Runner-Logs.
    Vorher stand dort nur «KEIN CJ-Auftrag» — wer die Zeile las, musste das Log suchen; #1053 wartete so 20 Minuten unbemerkt auf leere CJ-Punkte.
    Nur Zeilen der Form «  #<nr>: …» zählen (nicht «  #<nr> (LX…): Status …»); «schon angelegt» ist kein Grund. Fehlt das Log → '' (wirft nie)."""
    import re
    try:
        with open(pfad, "rb") as f:
            f.seek(0, 2); n = f.tell(); f.seek(max(0, n - 60000))
            text = f.read().decode("utf-8", "replace")
    except Exception:
        return ""
    treffer = re.findall(r"^\s+#" + re.escape(str(nr)) + r":\s*(.+?)\s*$", text, re.M)
    if not treffer or "schon angelegt" in treffer[-1]:
        return ""
    return treffer[-1].replace("⚠️ ", "").strip()[:90]


def ledger_eintrag(nr, pfad=LEDGER):
    """Bestell-Ledger des Automaten (cj_order_engine): «#1025\tSD…\tLX1025\t$73.29» → {'sd','lx','betrag'}; sonst None.
    «(bereits-bei-cj)» ohne SD-Nummer zählt nicht als frischer Auftrag (Zustand kommt dann aus dem Abgleich)."""
    try:
        for z in open(pfad, encoding="utf-8"):
            t = z.rstrip("\n").split("\t")
            if t and t[0].strip() == f"#{nr}" and len(t) >= 3 and t[1].startswith("SD"):
                return {"sd": t[1], "lx": t[2], "betrag": t[3].strip() if len(t) > 3 else ""}
    except OSError:
        pass
    return None


# 13.10.2026 (Betreiber «check mal 1023»): eine BEZAHLTE Bestellung, die CJ nicht versendet, sah keiner unserer Wächter —
# versand_stillstand.py prüft nur Sendungen, die in Shopify schon ERFÜLLT sind (mit Nummer), die Ampel zeigte «bezahlt, wartet
# auf Versand» ohne Frist. GEMESSEN: bezahlt → Übergabe an den Carrier 1–5 T (LX1012/LX1015 je 3 T, Journal 02.10.); ab 5 T
# (= IRIS_H in versand_stillstand.py) ist es ein Fall für CJ (Agentin/Ticket).
UNVERSANDT_H = float(os.environ.get("UNVERSANDT_H", "120"))


def unversandt_warnung(stati, h):
    """stati = CJ-Status der LX-Aufträge einer Bestellung, h = Stunden seit Bestellung → Warnzusatz oder ''."""
    if h >= UNVERSANDT_H and any(x == "UNSHIPPED" for x in stati):
        return f" ⚠️ seit {h / 24:.0f} T unversandt → CJ fragen (Ticket/Agentin)"
    return ""


# 16.12.2026 (LX1061 → LX1066): CJ vergibt für «CJPacket Sensitive», «CJPacket EQ Sensitive» und «Ordinary VIP» nach CH dieselbe Sendung
# beim Spediteur equick (Nummer «EQKPT…», trackingProvider equick_Standard; GEMESSEN 16.12. an LX1056–LX1066, nur «YT»-Linien gehen an
# Yunexpress). LX1061 (M22-Drohne, EQ Sensitive) kam am 14.12. in Shanghai als verbotener Artikel zurück («Returned to Original depot»),
# CJ wollte danach «CJPacket Sensitive Z» mit Aufpreis. Eine Drohne/ein Akkupack mit EQKPT-Nummer ist deshalb ein Rücklauf-Risiko, auch wenn
# freightCalculate die Linie anbietet. Nur Hinweis, nichts wird blockiert; quittiert wird je LX in dropship/_drohne_equick_quittiert.txt
# (eine LX-Nummer je Zeile, z. B. nach bestätigtem Linienwechsel im CJ-Ticket).
import re as _re
from versand_risiko import DROHNE_AKKU, ist_text as drohne_text   # 16.12.2026: EINE Regel mit dem Bestellmotor (cj_order_engine wählt für diese Klasse keine equick-Linie)
EQ_QUITTUNG = os.path.join(REPO, "dropship", "_drohne_equick_quittiert.txt")


def drohne_equick_warnung(texte, eintraege, quittiert=()):
    """texte = Titel/Variantentitel der Positionen; eintraege = {lx: watch-Eintrag}. → Warnzusatz oder ''."""
    if not any(drohne_text(t) for t in texte):   # Zubehör ohne Akku (Drohnen-Tasche) zählt nicht
        return ""
    lx = [k for k, e in eintraege.items() if str(e.get("tracking") or "").upper().startswith("EQK")
          and e.get("status") in ("CREATED", "IN_CART", "UNPAID", "UNSHIPPED", "SHIPPED") and k not in quittiert]
    return f" ⚠️ Drohne/Akku über equick ({', '.join(lx)}): Rücklauf-Risiko → CJ-Ticket: Linie wechseln (vgl. LX1061)" if lx else ""


CJ_MAIL_LEDGER = os.path.join(REPO, "dropship", "_cj_mail_gesendet.tsv")


def cj_mail_stand(warn, lx, pfad=None, jetzt=None, tage=5):
    """16.12.2026 (Betreiber «automatisierung so das du mich nicht brauchst»): cj_nachfrage_queue.py baut die CJ-Mail, die Sitzung sendet
    und quittiert in dropship/_cj_mail_gesendet.tsv. Steht dort ein Eintrag der letzten `tage` Tage, sagt die Ampel «CJ gefragt am …»
    statt «→ CJ fragen» — sonst bleibt der Text unverändert. Wirft nie."""
    if not warn or not lx:
        return warn
    try:
        jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
        neu = {}
        for z in open(pfad or CJ_MAIL_LEDGER, encoding="utf-8"):
            t = z.rstrip("\n").split("\t")
            if z.startswith("#") or len(t) < 3 or t[1] not in lx:
                continue
            d = dt.datetime.fromisoformat(t[0].replace("Z", "+00:00"))
            if (jetzt - d).total_seconds() < tage * 86400:
                neu[t[2]] = max(neu.get(t[2], d), d)
        if "unshipped_5d" in neu:
            warn = warn.replace("→ CJ fragen (Ticket/Agentin)", f"→ CJ gefragt {neu['unshipped_5d']:%d.%m.}, Antwort abwarten")
        if "drohne_equick" in neu:
            warn = warn.replace("→ CJ-Ticket: Linie wechseln", f"→ CJ-Ticket {neu['drohne_equick']:%d.%m.} gesendet, Linienwechsel abwarten")
    except (OSError, ValueError):
        pass
    return warn


def _eq_quittiert(pfad=None):
    try:
        return {z.strip().split()[0] for z in open(pfad or EQ_QUITTUNG, encoding="utf-8") if z.strip() and not z.startswith("#")}
    except OSError:
        return set()


# 03.12.2026 (Routine «Bestand-vor-Zahlung», Spähtrupp kasse/signale): Wartet ein CJ-Auftrag auf Zahlung, soll der Betreiber VOR dem Bezahlen sehen,
# ob CJ die Menge überhaupt hat — sonst zahlt er für Ware, die CJ nicht liefern kann (Lehre #1006/#1009: «aktiv» ≠ lagernd). NUR LESEN:
# 1 Detail-Abfrage (shopping/order/getOrderDetail → productList[{vid, quantity}]) + 1 Bestands-Abfrage je Position
# (product/stock/queryByVid → data = LISTE von Lagerzeilen {vid, areaEn, countryCode, storageNum, totalInventoryNum, cjInventoryNum,
# factoryInventoryNum}, GEMESSEN 03.12. ~00:37 UTC an CJYD233603802BY: China Warehouse CN, total 6161 = Fabrik 6161, CJ-Lager 0).
# Nichts wird blockiert, cj_order_engine bleibt unberührt; ein Fehler hier darf die Ampelzeile nie stören. Dateiname beginnt mit «bestell»
# → cj_takt.IMMER_FREI (kein Vorrang-Warten); der gemeinsame Takt (1,8 s) gilt trotzdem.
CJ_BASIS = "https://developers.cjdropshipping.com/api2.0/v1/"


def _cj_lesen(pfad):
    """GET gegen die CJ-API (nur lesen, gemeinsamer Takt) → dict oder None bei jedem Fehler."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from cj_takt import takt
        takt()
        tok = open("/tmp/_cjtok").read().strip()
        r = urllib.request.Request(CJ_BASIS + pfad, headers={"CJ-Access-Token": tok})
        d = json.load(urllib.request.urlopen(r, timeout=30))
        return d if isinstance(d, dict) else None
    except Exception:  # noqa: BLE001
        return None


def bestand_pruefen(zeilen, lagerzeilen):
    """Reine Rechnung. zeilen = [(vid, menge)]; lagerzeilen(vid) → Liste der Lagerzeilen von product/stock/queryByVid (oder None).
    → (stand, mangel): stand «ok» | «knapp» | «unklar»; mangel = [(vid, menge, vorhanden)].
    Vorhanden = die GRÖSSTE totalInventoryNum über alle Lager (konservativ: nur wenn KEIN Lager die Menge hat, wird gewarnt — ein falscher
    Alarm wegen unbekannter Lager-Zuordnung wäre schlimmer als ein stiller Hinweis). Keine Daten = «unklar», nie «ok»."""
    mangel, unklar = [], False
    for vid, menge in zeilen:
        rows = lagerzeilen(vid)
        zahlen = []
        for r in rows if isinstance(rows, list) else []:
            try:
                zahlen.append(int(float(r.get("totalInventoryNum"))))
            except (TypeError, ValueError, AttributeError):
                pass
        if not zahlen:
            unklar = True
            continue
        if max(zahlen) < menge:
            mangel.append((vid, menge, max(zahlen)))
    if mangel:
        return "knapp", mangel
    return ("unklar" if unklar else "ok"), []


def bestand_hinweis(nr, lesen=None, ledger=None):
    """Für eine UNBEZAHLTE CJ-Bestellung: → (Zusatztext für die Ampelzeile, Warnzusatz). Nur lesen, nie blockieren, wirft nie."""
    try:
        le = ledger_eintrag(nr, ledger or LEDGER)
        if not le:
            return " · CJ-Bestand: nicht prüfbar (keine CJ-Auftragsnummer im Ledger)", ""
        lesen = lesen or _cj_lesen
        det = ((lesen("shopping/order/getOrderDetail?orderId=" + le["sd"]) or {}).get("data")) or {}
        zeilen = [(str(p.get("vid")), int(p.get("quantity") or 1)) for p in (det.get("productList") or []) if p.get("vid")]
        if not zeilen:
            return " · CJ-Bestand: unklar (CJ-Auftrag nicht lesbar)", ""

        def lager(vid):
            d = lesen("product/stock/queryByVid?vid=" + vid) or {}
            return d.get("data") if d.get("result") is not False else None
        stand, mangel = bestand_pruefen(zeilen, lager)
        if stand == "knapp":
            t = ", ".join(f"vid …{v[-6:]}: {da} < Menge {m}" for v, m, da in mangel)
            return f" · ⚠️ CJ-Bestand zu klein ({t}) → vor Zahlung bei CJ klären", " ⚠️"
        if stand == "unklar":
            return " · CJ-Bestand: unklar (keine Lagerzahl von CJ)", ""
        return f" · CJ-Bestand ✓ ({len(zeilen)} Pos.)", ""
    except Exception:  # noqa: BLE001
        return " · CJ-Bestand: unklar", ""


FORTURA_LEDGER = os.path.join(REPO, "dropship/_fortura_bestellungen.tsv")
FORTURA_MAIL_FRIST_H = 72      # Werktage-Stunden, bis eine per Mail/von Hand bestellte Fortura-Bestellung ohne Lieferschein auffällt


def fortura_stand(nr, h, pfad=FORTURA_LEDGER, jetzt=None):
    """Reine Fortura-Bestellung → (Stand, Warnzusatz). 13.10.2026 (Trockenlauf Fortura-Kette): nur «bestellt» (Stufe 1, Quittung)
    galt als in Ordnung — der Normalzustand von Stufe 2, «xml-hochgeladen», stand damit IMMER mit ⚠️ da. Jetzt: hochgeladen ist in
    Ordnung bis 24 h (seit 20.10.; dieselbe Frist wie fortura_bestell_engine: «bei Fortura nachfragen»), «bereit»/«versandt»/unbekannt bleiben ⚠️."""
    fst, info = "unbekannt", ""
    try:
        for z in open(pfad, encoding="utf-8"):
            t = z.rstrip("\n").split("\t")
            if len(t) > 3 and t[0] == nr: fst, info = t[3], (t[4] if len(t) > 4 else "")
    except Exception:
        pass
    # 20.10.2026 (Härtung 6): die 24-h-Frist zählt Werktage-Stunden (Fortura arbeitet Mo–Fr) — wie fortura_bestell_engine. Ohne fortura_xml: echte Stunden.
    try:
        import datetime as _dt
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from fortura_xml import werktag_stunden
        _jetzt = jetzt or _dt.datetime.now(_dt.timezone.utc)
        h_frist = werktag_stunden(_jetzt - _dt.timedelta(hours=h), _jetzt)
    except Exception:
        h_frist = h
    ok = (fst == "bestellt" and h_frist <= FORTURA_MAIL_FRIST_H) or (fst == "xml-hochgeladen" and h_frist <= 24)   # 20.10.2026: 48 → 24 h (#1027: Fortura stornierte nach 20,7 h per Mail)
    if fst == "bestellt" and not ok:      # 29.12.2026 (#1059): «bestellt» galt für immer als in Ordnung; 21 Tage fiel niemandem auf, dass der Lieferschein seit dem 10.12. bei Fortura lag
        return "Fortura: bestellt, kein Lieferschein gelesen → python3 automation/fortura_xml.py --liste", " ⚠️"
    # 20.10.2026 (Härtung 2): «xml-unterwegs» = Absturz zwischen Senden und Quittung — der Betreiber muss bei Fortura nachfragen (`--erneut`/`--bestellt`)
    if fst == "xml-unterwegs":
        return f"Fortura: UPLOAD-UNKLAR · {info[:80]}", " ⚠️"
    # 13.10.2026 Nachtrag (Prüfer N2): «abweichend» (Lieferschein mit Ersatzartikel/fremder Nummer) und «teilgeliefert» zeigen,
    # WAS fehlt bzw. fremd ist — sonst steht nur ein Wort da und die Kundin wartet auf das bestellte Teil.
    if fst in ("abweichend", "teilgeliefert"):
        d = info[info.find(" · fehlt"):] if " · fehlt" in info else info[info.find(" · fremd"):] if " · fremd" in info else ""
        return f"Fortura: {fst.upper()}{d[:140]}", " ⚠️"
    # 20.10.2026 (#1027): «nicht-lagernd» = Fortura-Lager (nicht Bazar) hat die Ware JETZT nicht; es wurde kein XML gesendet. Die Kundin
    # wartet — ⚠️ mit Grund (Artikel/Lager/Menge) statt nur dem Wort, bis die Bestellung erstattet/geschlossen ist.
    if fst == "nicht-lagernd":
        return f"Fortura: NICHT-LAGERND · {info[:140]}", " ⚠️"
    return f"Fortura: {fst}", "" if ok else " ⚠️"


def printful_stand(nr, skus, pfad=None):
    """Zeile des Printful-Wächters zu einer reinen Printful-Bestellung (SKU «<sync>_<variante>»); '' = kein Eintrag oder andere Ware dabei. Wirft nie."""
    import re
    try:
        if not skus or not all(re.fullmatch(r"\d+_\d+", x) for x in skus):
            return ""
        s = json.load(open(pfad or os.path.join(REPO, "dropship/_printful_stand.json"))).get(str(nr))
        sys.path.insert(0, os.path.join(REPO, "automation"))
        from printful_entwurf_wache import zeile
        return zeile(s) if s else ""
    except Exception:
        return ""


def automatik_an():
    """True, wenn die CJ-Autozahlung eingeschaltet ist (nur lokale Dateien); im Zweifel False = Zahl-Link zeigen."""
    try:
        import cj_autozahlung
        return bool(cj_autozahlung.schalter()[0])
    except Exception:  # noqa: BLE001
        return False


def zahlversuch_grund(lx):
    """Nicht leer = laut Zahl-Ledger gab es schon einen Zahlversuch → keinen Zahl-Link zeigen."""
    try:
        import cj_autozahlung
        return cj_autozahlung.offener_versuch(lx)
    except Exception:  # noqa: BLE001
        return ""


UNBEZAHLT_STATI = ("CREATED", "IN_CART", "UNPAID")


def braucht_auffrischung(watch, alter_s, grenze_s=600):
    """True, wenn ein LX-Auftrag in der Watch-Datei noch UNBEZAHLT steht und die Datei älter als grenze_s ist.
    04.12.2026: LX1054 wurde 21:16 UTC bezahlt, die Watch-Datei (Takt 2 h, dazu Container-Neustarts) sagte um 00:19 UTC noch «CREATED» —
    die Ampel zeigte drei Stunden «UNBEZAHLT», obwohl die Zahlungswache «nichts offen» meldete. Von Hand eingetragene Bestellungen (#10xx) zählen nicht."""
    offen = any(isinstance(v, dict) and str(v.get("status")) in UNBEZAHLT_STATI
                for k, v in (watch or {}).items() if str(k).startswith("LX"))
    return bool(offen and alter_s is not None and alter_s > grenze_s)


def fehlt_lx(nodes, watch, jetzt=None, min_alter_s=900):
    """11.12.2026 (#1062): Der Automat legte LX1062 um 10:54 UTC an, die Watch-Datei kannte ihn aber erst Stunden später — die Ampel zeigte
    «KEIN CJ-Auftrag ⚠️», obwohl der Auftrag bezahlt war (Fehlalarm; das Auffrischen lief nur bei UNBEZAHLT-Einträgen). True, wenn eine offene,
    nicht reine Fortura-Bestellung älter als min_alter_s noch keinen LX-/#-Eintrag in der Watch-Datei hat: dann wird sie einmal frisch gelesen."""
    now = jetzt or dt.datetime.now(dt.timezone.utc)
    for o in nodes or []:
        try:
            nr = o["name"].lstrip("#")
            skus = [(li.get("sku") or "") for li in o["lineItems"]["nodes"]]
            if not skus or all(x.startswith("fortura-") for x in skus) or o.get("refunds"):
                continue
            alter = (now - dt.datetime.fromisoformat(o["createdAt"].replace("Z", "+00:00"))).total_seconds()
            if alter > min_alter_s and not any(k.startswith((f"LX{nr}", f"#{nr}")) for k in (watch or {})):
                return True
        except Exception:
            continue
    return False


def _watch_lesen(erzwingen=False):
    """Watch-Datei lesen; steht ein Auftrag noch auf UNBEZAHLT und ist die Datei älter als 10 Minuten, den Watcher kurz laufen lassen
    (1 CJ-Listenabruf, 0 Punkte; höchstens alle 10 Minuten, Merker /tmp/bestell_ampel_watch.stamp). Fehler ändern nichts: es bleibt der alte Stand."""
    pfad = os.path.join(REPO, "dropship/_cj_order_watch_state.json")
    try:
        watch = json.load(open(pfad))
    except Exception:
        watch = {}
    try:
        alter = time.time() - os.path.getmtime(pfad)
    except OSError:
        alter = None
    if erzwingen or braucht_auffrischung(watch, alter):
        stamp = "/tmp/bestell_ampel_watch.stamp"
        try:
            stamp_alter = time.time() - os.path.getmtime(stamp)
        except OSError:
            stamp_alter = 1e9
        if stamp_alter > 600:
            try:
                open(stamp, "w").close()
            except OSError:
                pass
            try:
                import subprocess
                subprocess.run([sys.executable, os.path.join(REPO, "automation/cj_order_watch.py")], cwd=REPO, timeout=45, capture_output=True)
                watch = json.load(open(pfad))
            except Exception:
                pass
    return watch


def selbsttest():
    import tempfile
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as f:
        f.write("#1023\t(bereits-bei-cj)\tLX1023\n#1025\tSD2610121602510642100\tLX1025\t$73.29\n")
    _j = dt.datetime(2026, 12, 11, 12, 0, tzinfo=dt.timezone.utc)
    def _n(nr, min_alt, sku="CJ-X", refunds=None):
        return {"name": "#" + str(nr), "createdAt": (_j - dt.timedelta(minutes=min_alt)).isoformat(), "lineItems": {"nodes": [{"sku": sku}]}, "refunds": refunds or []}
    lx_faelle = [
        (fehlt_lx([_n(1062, 60)], {}, jetzt=_j), True),                                   # CJ-Ware, 1 h alt, nicht im Watch -> auffrischen
        (fehlt_lx([_n(1062, 60)], {"LX1062": {"status": "UNSHIPPED"}}, jetzt=_j), False),  # bekannt
        (fehlt_lx([_n(1062, 5)], {}, jetzt=_j), False),                                    # zu jung, der Automat braucht ~15 min
        (fehlt_lx([_n(1059, 90, "fortura-1")], {}, jetzt=_j), False),                      # reine Fortura: nie ein CJ-Auftrag
        (fehlt_lx([_n(1058, 90, refunds=[{"x": 1}])], {}, jetzt=_j), False),               # erstattet/teilerstattet: eigener Pfad
        (fehlt_lx([_n(1020, 90)], {"#1020": {"status": "MANUELL"}}, jetzt=_j), False),     # von Hand eingetragen
    ]
    for i, (ist, soll) in enumerate(lx_faelle):
        if ist != soll:
            print(f"SELBSTTEST fehlt_lx Fall {i}: {ist} statt {soll}"); return 1
    faelle = [(ledger_eintrag("1025", f.name), {"sd": "SD2610121602510642100", "lx": "LX1025", "betrag": "$73.29"}),
              (ledger_eintrag("1023", f.name), None),      # schon bei CJ, kein frischer Auftrag
              (ledger_eintrag("1026", f.name), None),      # nicht im Ledger
              (ledger_eintrag("102", f.name), None)]       # kein Präfix-Treffer (#102 ≠ #1025)
    os.unlink(f.name)
    faelle += [(unversandt_warnung(["UNSHIPPED"], 55), ""),                        # #1023 am 13.10.: 2 T, normal
               (unversandt_warnung(["UNSHIPPED"], 121), " ⚠️ seit 5 T unversandt → CJ fragen (Ticket/Agentin)"),
               (unversandt_warnung(["SHIPPED"], 300), ""),                          # unterwegs = versand_stillstand
               (unversandt_warnung([], 300), "")]
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".tsv") as f:
        f.write("nr\tzeit\tpositionen\tstatus\tfortura_auftrag\n1030\tx\t93583×1\txml-hochgeladen\tORDERS_LX1030.xml\n"
                "1031\tx\t93583×1\tbereit\t\n1032\tx\t93583×1\tbestellt\t\n")
    import datetime as _d
    mi = _d.datetime(2026, 10, 21, 12, 0, tzinfo=_d.timezone.utc)       # Mittwoch: Frist = echte Stunden (keine Wochenendlücke im Fenster)
    so = _d.datetime(2026, 10, 25, 12, 0, tzinfo=_d.timezone.utc)       # Sonntag: 40 h zurück = Freitag 20:00 → nur 4 Werktage-Stunden
    faelle += [(fortura_stand("1030", 5, f.name, jetzt=mi), ("Fortura: xml-hochgeladen", "")),
               (fortura_stand("1030", 60, f.name, jetzt=mi), ("Fortura: xml-hochgeladen", " ⚠️")),
               (fortura_stand("1030", 40, f.name, jetzt=so), ("Fortura: xml-hochgeladen", "")),      # Freitag-Abend-Bestellung warnt nicht am Wochenende
               (fortura_stand("1031", 1, f.name), ("Fortura: bereit", " ⚠️")),
               (fortura_stand("1032", 90, f.name, jetzt=mi), ("Fortura: bestellt", "")),              # 60 Werktage-Stunden
               (fortura_stand("1032", 21 * 24, f.name, jetzt=mi), ("Fortura: bestellt, kein Lieferschein gelesen → python3 automation/fortura_xml.py --liste", " ⚠️")),   # 29.12.: #1059
               (fortura_stand("1099", 1, f.name), ("Fortura: unbekannt", " ⚠️"))]
    os.unlink(f.name)
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".tsv") as f:     # 13.10.2026 Nachtrag N2
        f.write("nr\tzeit\tpositionen\tstatus\tfortura_auftrag\n"
                "1040\tx\t93583×1, 90654-2×1\tabweichend\tORDERS_LX1040.xml · Lieferschein LS1 · DPD 1 · fehlt 90654-2 0/1"
                " · fremd 99999×1 nicht bestellt\n"
                "1041\tx\t93583×2\tteilgeliefert\tORDERS_LX1041.xml · fehlt 93583 1/2\n"
                "1042\tx\t93583×1\terfuellt\tORDERS_LX1042.xml\n"
                "1043\tx\t77777×1\tnicht-lagernd\t77777 Fortura-Lager 0 < 1\n")
    faelle += [(fortura_stand("1040", 30, f.name),
                ("Fortura: ABWEICHEND · fehlt 90654-2 0/1 · fremd 99999×1 nicht bestellt", " ⚠️")),
               (fortura_stand("1041", 30, f.name), ("Fortura: TEILGELIEFERT · fehlt 93583 1/2", " ⚠️")),
               (fortura_stand("1042", 30, f.name), ("Fortura: erfuellt", " ⚠️")),   # erfüllt + trotzdem offen = Shopify hinkt → ⚠️
               (fortura_stand("1043", 2, f.name), ("Fortura: NICHT-LAGERND · 77777 Fortura-Lager 0 < 1", " ⚠️"))]   # 20.10.: #1027-Klasse
    os.unlink(f.name)
    # 03.12.2026: Bestand-vor-Zahlung (nur lesen) — Rechnung und Ampelzusatz mit eingespeister «CJ» und Ledger-Datei
    def _lager(daten):
        return lambda vid: daten.get(vid)
    z1 = [("1", 2)]
    faelle += [(bestand_pruefen(z1, _lager({"1": [{"totalInventoryNum": 6161}]})), ("ok", [])),
               (bestand_pruefen(z1, _lager({"1": [{"totalInventoryNum": 1}]})), ("knapp", [("1", 2, 1)])),
               (bestand_pruefen(z1, _lager({"1": [{"totalInventoryNum": 0, "countryCode": "CN"}, {"totalInventoryNum": 5, "countryCode": "DE"}]})), ("ok", [])),
               (bestand_pruefen(z1, _lager({})), ("unklar", [])),                                  # keine Antwort ≠ ok
               (bestand_pruefen(z1, _lager({"1": []})), ("unklar", [])),                           # leere Liste ≠ ok
               (bestand_pruefen(z1, _lager({"1": [{"totalInventoryNum": "x"}]})), ("unklar", [])),  # unlesbare Zahl ≠ ok
               (bestand_pruefen([("1", 1), ("2", 3)], _lager({"1": [{"totalInventoryNum": 9}], "2": [{"totalInventoryNum": 2}]})), ("knapp", [("2", 3, 2)]))]
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as f:
        f.write("#1099\tSD999\tLX1099\t$10.00\n#1098\t(bereits-bei-cj)\tLX1098\n")
        led = f.name

    def _cj(arm):
        def lesen(pfad):
            if pfad.startswith("shopping/order/getOrderDetail"):
                return {"data": {"productList": [{"vid": "2608110542471612700", "quantity": 2}]}}
            if pfad.startswith("product/stock/queryByVid"):
                return None if arm is None else {"result": True, "data": [{"totalInventoryNum": arm}]}
        return lesen
    faelle += [(bestand_hinweis("1099", _cj(50), led), (" · CJ-Bestand ✓ (1 Pos.)", "")),
               (bestand_hinweis("1099", _cj(1), led), (" · ⚠️ CJ-Bestand zu klein (vid …612700: 1 < Menge 2) → vor Zahlung bei CJ klären", " ⚠️")),
               (bestand_hinweis("1099", _cj(None), led), (" · CJ-Bestand: unklar (keine Lagerzahl von CJ)", "")),
               (bestand_hinweis("1099", lambda p: None, led), (" · CJ-Bestand: unklar (CJ-Auftrag nicht lesbar)", "")),
               (bestand_hinweis("1098", _cj(50), led), (" · CJ-Bestand: nicht prüfbar (keine CJ-Auftragsnummer im Ledger)", "")),
               (bestand_hinweis("1097", _cj(50), led), (" · CJ-Bestand: nicht prüfbar (keine CJ-Auftragsnummer im Ledger)", ""))]
    os.unlink(led)
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".log") as f:        # 04.12.2026 (#1053): Grund aus dem Runner-Log
        f.write("=== 16:12 Bestellungen anlegen\nCJ kennt bereits 65 Bestellnummern\noffene bezahlte Bestellungen: 3 | schon angelegt: 23 | DRY=False\n"
                "  #1053: ⏳ erst 9 min alt — Cloud wartet 10 min\n  #1052: schon angelegt (SD2611302314570655300)\n"
                "=== 16:17 Bestellungen anlegen\n  #1053: ⚠️ CJNS220155703CX: variantSku «CJNS220155703CX» bei CJ nicht gefunden\n"
                "=== 16:23 Bestellungen anlegen\n  #1053: CJ-Punkte knapp (16900500) — nächster Lauf\n  #1054: ⏳ erst 2 min alt — Cloud wartet 10 min\n"
                "=== 16:23 bezahlen/fulfillen\n  #1053 (LX1053): Status CREATED — wartet auf Versand\n")
    faelle += [(engine_grund("1053", f.name), "CJ-Punkte knapp (16900500) — nächster Lauf"),     # letzte Engine-Zeile gewinnt, nicht die Status-Zeile
               (engine_grund("1054", f.name), "⏳ erst 2 min alt — Cloud wartet 10 min"),
               (engine_grund("1052", f.name), ""),                                                  # «schon angelegt» ist kein Grund
               (engine_grund("105", f.name), ""),                                                   # kein Präfix-Treffer
               (engine_grund("1099", f.name), ""),
               (engine_grund("1053", "/tmp/gibt_es_nicht.log"), "")]                                # fehlendes Log wirft nie
    os.unlink(f.name)
    faelle += [(braucht_auffrischung({"LX1054": {"status": "CREATED"}}, 700), True),            # unbezahlt + Stand alt → Watcher nachziehen
               (braucht_auffrischung({"LX1054": {"status": "CREATED"}}, 100), False),           # frisch genug
               (braucht_auffrischung({"LX1054": {"status": "UNSHIPPED"}}, 9999), False),        # schon bezahlt
               (braucht_auffrischung({"LX1054": {"status": "IN_CART"}}, 9999), True),
               (braucht_auffrischung({"#1024": {"status": "CREATED"}}, 9999), False),           # von Hand eingetragen zählt nicht
               (braucht_auffrischung({}, 9999), False),
               (braucht_auffrischung({"LX1054": {"status": "CREATED"}}, None), False)]          # Datei fehlt → nichts erzwingen
    # 06.12.2026 (Rang 5): Frist je Warenfamilie, Endstatus mit Handlungsanweisung, Zuordnungsdatei
    TRASH_T, CANC_T, CLOS_T = (" ⚠️ CJ-Auftrag verworfen (TRASH) → neu anlegen oder erstatten", " ⚠️ CJ-Auftrag storniert → neu anlegen oder erstatten",
                               " ⚠️ CJ-Auftrag CLOSED, Shopify noch unerfüllt → Tracking prüfen und von Hand erfüllen")
    faelle += [(frist_h(["cj"]), 0.75), (frist_h(["ohne"]), 0.75), (frist_h(["cj", "eigen"]), 0.75), (frist_h(["eigen", "ohne"]), 0.75),
               (frist_h(["eigen"]), 2), (frist_h(["eigen", "eigen"]), 2), (frist_h([]), 2),
               (endstatus_warnung(["TRASH"], True), TRASH_T), (endstatus_warnung(["TRASH"], False), TRASH_T), (endstatus_warnung(["CANCELLED"], False), CANC_T),
               (endstatus_warnung(["UNSHIPPED", "TRASH"], True), TRASH_T),                       # verworfener Zweitauftrag neben einem lebenden: wie bisher ⚠️
               (endstatus_warnung(["CLOSED"], True), CLOS_T), (endstatus_warnung(["SHIPPED", "CLOSED"], True), CLOS_T),
               (endstatus_warnung(["CLOSED"], False), ""),                                         # teilerfüllt: der CJ-Teil ist längst erfüllt (LX1022/1023/1025/1026-Klasse)
               (endstatus_warnung(["DELIVERED", "CLOSED"], False), ""), (endstatus_warnung(["UNSHIPPED"], True), ""),
               (endstatus_warnung(["SHIPPED"], True), ""), (endstatus_warnung([], True), ""),
               (warnung(1.0, [], True, ["ohne"]), " ⚠️"), (warnung(0.5, [], True, ["ohne"]), ""),     # 45 min: Ware ohne Bestellweg
               (warnung(1.0, [], True, ["eigen"]), ""), (warnung(2.5, [], True, ["eigen"]), " ⚠️"),    # versorgte Fremdware: 2 h
               (warnung(1.0, [], True, ["cj"]), " ⚠️"), (warnung(0.5, [], True, ["cj"]), ""),
               (warnung(1.0, ["UNSHIPPED"], True, ["cj"]), ""),                                      # es gibt einen CJ-Auftrag → keine «kein Auftrag»-Warnung
               (warnung(1.0, ["TRASH"], True, ["cj"]), TRASH_T), (warnung(1.0, ["CLOSED"], True, ["cj"]), CLOS_T), (warnung(1.0, ["CLOSED"], False, ["cj"]), "")]
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".tsv") as f:
        f.write("# Zuordnung\n# LX-ALT\tCJVIDALT\tauskommentiert\nLX-23-KRISTALL-SET-3-TEILIG\tCJVID123\tKristall-Set\n")
    faelle += [(_zuordnung("LX-23-KRISTALL-SET-3-TEILIG", f.name), True), (_zuordnung("lx-23-kristall-set-3-teilig", f.name), True),
               (_zuordnung("SET-AURA-3", f.name), False), (_zuordnung("# Zuordnung", f.name), False), (_zuordnung("# LX-ALT", f.name), False), (_zuordnung("", f.name), False),
               (_zuordnung("LX-23-KRISTALL-SET-3-TEILIG", "/tmp/gibt_es_nicht.tsv"), False)]
    os.unlink(f.name)
    # Verdrahtung (06.12.2026, Rang 5): _bestellungen() mit gespielter Shopify-Antwort — die reinen Funktionen oben beweisen nicht, dass die Zeile sie auch richtig füttert
    import io, contextlib
    jetzt = _d.datetime(2026, 12, 6, 16, 0, tzinfo=_d.timezone.utc)

    def _o(nr, h, skus, status="UNFULFILLED"):
        return {"name": f"#{nr}", "createdAt": (jetzt - _d.timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ"), "displayFulfillmentStatus": status,
                "totalPriceSet": {"shopMoney": {"amount": "30.00"}}, "refunds": [], "lineItems": {"nodes": [{"title": "T", "sku": x} for x in skus]}}

    CJS = "CJYD225829901AZ"
    orders = [_o(90001, 1, ["SET-AURA-3"]), _o(90002, 1, ["5599797_4012"]), _o(90003, 3, ["5599797_4012"]), _o(90004, 1, [CJS]), _o(90005, 2, [CJS]),
              _o(90006, 2, [CJS], "PARTIALLY_FULFILLED"), _o(90007, 2, [CJS]), _o(90008, 1, [CJS]), _o(90009, 1, [CJS, "SET-AURA-3"]), _o(90010, 0.5, ["SET-AURA-3"]),
              _o(90011, 1, ["fortura-1234", "SET-AURA-3"]), _o(90012, 2, [CJS], "PARTIALLY_FULFILLED")]
    wa = {"LX90005": {"status": "CLOSED"}, "LX90006": {"status": "CLOSED"}, "LX90007": {"status": "TRASH"}, "LX90008": {"status": "UNSHIPPED"}, "LX90012": {"status": "CANCELLED"}}
    puffer = io.StringIO()
    with contextlib.redirect_stdout(puffer):
        _bestellungen(holen=lambda: (orders, ""), watch=wa, jetzt=jetzt)
    ausgabe = puffer.getvalue().strip()
    z = {t.split(" ", 1)[0]: t for t in ausgabe.split(" · ", 1)[1].split(" | ")}
    faelle += [(ausgabe.startswith("BESTELLUNGEN: 12 offen · "), True),
               ("kein Bestellweg für SET-AURA-3" in z["#90001"] and "⚠️" in z["#90001"], True),                 # Ware ohne Bestellweg: nach 1 h ⚠️ mit Namen
               ("KEIN CJ-Auftrag" in z["#90002"] and "⚠️" not in z["#90002"], True),                            # Printful nach 1 h: noch ruhig (2-h-Frist)
               ("⚠️" in z["#90003"], True), ("kein Bestellweg" not in z["#90003"], True),                       # … nach 3 h ⚠️, aber nie «kein Bestellweg» (Printful hat einen)
               ("KEIN CJ-Auftrag" in z["#90004"] and "⚠️" in z["#90004"] and "kein Bestellweg" not in z["#90004"], True),   # CJ-Ware: 45 min
               ("CLOSED, Shopify noch unerfüllt" in z["#90005"], True),                                         # CJ CLOSED + Shopify UNFULFILLED = Versandmeldung fehlt
               ("⚠️" not in z["#90006"], True),                                                                  # CLOSED + teilerfüllt = still
               ("verworfen (TRASH)" in z["#90007"], True), ("⚠️" not in z["#90008"], True),                     # TRASH warnt, ein lebender UNSHIPPED nicht
               ("⚠️" in z["#90009"] and "kein Bestellweg für" not in z["#90009"], True),                         # Mischkorb mit CJ: Motor meldet «gemischt», Ampel hängt kein «kein Bestellweg» an
               ("⚠️" not in z["#90010"], True),                                                                  # 30 min: noch in der Frist
               ("kein Bestellweg für SET-AURA-3" in z["#90011"] and "fortura" not in z["#90011"].split("kein Bestellweg für")[1], True),   # nur das SET wird genannt
               ("storniert" in z["#90012"], True)]                                                              # CANCELLED warnt auch bei teilerfüllt
    # Abfrage: die Felder, auf die sich die Verdrahtung stützt (sonst gälte jede Bestellung als «teilerfüllt» bzw. würde nur 3 Positionen sehen)
    gesehen = []

    class _Antwort(io.BytesIO):
        pass

    def _offen_fake(req, timeout=0):
        gesehen.append(json.loads(req.data)["query"])
        return _Antwort(json.dumps({"data": {"orders": {"nodes": [{"name": "#90001"}]}}}).encode())
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as tf:
        tf.write("TESTTOKEN\n")
    nd, gr = _orders_holen(tf.name, _offen_fake)
    os.unlink(tf.name)
    faelle += [(nd, [{"name": "#90001"}]), (gr, ""), (len(gesehen), 1),
               ("displayFulfillmentStatus" in gesehen[0] and "lineItems(first:20)" in gesehen[0] and "fulfillment_status:partial" in gesehen[0], True)]
    alt_sleep, time.sleep = time.sleep, (lambda x: None)
    try:
        def _kaputt(req, timeout=0):
            raise OSError("Testausfall")
        nd2, gr2 = _orders_holen(tf.name, _kaputt)          # Token-Datei ist weg → kein Token, kein Netz
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as tf2:
            tf2.write("TESTTOKEN\n")
        nd3, gr3 = _orders_holen(tf2.name, _kaputt)
        os.unlink(tf2.name)
    finally:
        time.sleep = alt_sleep
    faelle += [(nd2, None), (gr2.startswith("kein Shop-Token"), True), (nd3, None), (gr3, "Shopify: Testausfall")]
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".json") as tfp:
        json.dump({"5": {"urteil": "gut", "status": "pending", "text": "", "betrag": "", "fehler": ""}, "6": {"urteil": "tauschen", "status": "draft", "text": "", "betrag": "", "fehler": ""}}, tfp)
    faelle += [("bezahlt" in printful_stand("5", ["1_2"], tfp.name), True), ("⚠️" in printful_stand("6", ["1_2"], tfp.name), True),
               (printful_stand("5", ["1_2", "CJYD1"], tfp.name), ""), (printful_stand("7", ["1_2"], tfp.name), ""), (printful_stand("5", ["1_2"], "/gibt/es/nicht"), "")]
    os.unlink(tfp.name)
    # belegte Zuordnung wirkt in der Zeile: eine Fremd-SKU MIT Zuordnung ist CJ-Ware (kein «kein Bestellweg»), nach 45 min ⚠️ als «KEIN CJ-Auftrag»
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".tsv") as tf3:
        tf3.write("LX-TEST-MAPPED\tCJVID9\tTest\n")
    global ZUORDNUNG
    alt_z, ZUORDNUNG = ZUORDNUNG, tf3.name
    try:
        zbuf = io.StringIO()
        with contextlib.redirect_stdout(zbuf):
            _bestellungen(holen=lambda: ([_o(90013, 1, ["LX-TEST-MAPPED"])], ""), watch={}, jetzt=jetzt)
    finally:
        ZUORDNUNG = alt_z
        os.unlink(tf3.name)
    faelle += [("KEIN CJ-Auftrag" in zbuf.getvalue() and "kein Bestellweg" not in zbuf.getvalue() and "⚠️" in zbuf.getvalue(), True)]
    nodes_aus = io.StringIO()
    with contextlib.redirect_stdout(nodes_aus):
        _bestellungen(holen=lambda: (None, "Shopify: Testausfall"), watch={}, jetzt=jetzt)
    faelle += [(nodes_aus.getvalue().strip(), "BESTELLUNGEN: unklar (Shopify: Testausfall)")]                  # ein Ausfall sieht nie aus wie «0 offen»
    leer_aus = io.StringIO()
    with contextlib.redirect_stdout(leer_aus):
        _bestellungen(holen=lambda: ([], ""), watch={}, jetzt=jetzt)
    faelle += [(leer_aus.getvalue().strip(), "BESTELLUNGEN: 0 offen")]
    # 16.12.2026: Drohne/Akku über equick (LX1061 kam aus Shanghai zurück)
    _eq = {"tracking": "EQKPT8613821026YQ", "status": "UNSHIPPED"}
    faelle += [(drohne_equick_warnung(["8K Drohne für Profi-Aufnahmen F8 · 8K · Gimbal"], {"LX1066": _eq}).startswith(" ⚠️ Drohne/Akku über equick (LX1066)"), True),
               (drohne_equick_warnung(["M22 Drohne mit 6K-Kamera"], {"LX1061": {"tracking": "EQKPT1", "status": "SHIPPED"}}) != "", True),
               (drohne_equick_warnung(["Powerbank 20000 mAh"], {"LX1": _eq}) != "", True),
               (drohne_equick_warnung(["8K Drohne"], {"LX1066": {"tracking": "YT2634900701478860", "status": "UNSHIPPED"}}), ""),   # Yunexpress
               (drohne_equick_warnung(["8K Drohne"], {"LX1066": {"tracking": "EQKPT1", "status": "DELIVERED"}}), ""),               # angekommen
               (drohne_equick_warnung(["Kinder-Telefonuhr mit vielen Sprachen"], {"LX1062": _eq}), ""),                             # Uhr ≠ Drohne
               (drohne_equick_warnung(["LED Wasserwellen Projektionsleuchte"], {"LX1065": _eq}), ""),
               (drohne_equick_warnung(["Lipo-Laser Bauchgurt Lipolyse"], {"LX1": _eq}), ""),                                      # Prüfer 16.12.: Beauty ≠ LiPo
               (drohne_equick_warnung(["Lipobalm Pflege"], {"LX1": _eq}), ""),
               (drohne_equick_warnung(["LiPo Akku 3S 2200mAh"], {"LX1": _eq}) != "", True),
               (drohne_equick_warnung(["8K Drohne"], {"LX1066": _eq}, {"LX1066"}), ""),                                           # quittiert
               (drohne_equick_warnung(["8K Drohne"], {}), "")]                                                                   # noch kein Auftrag
    ebuf = io.StringIO()
    with contextlib.redirect_stdout(ebuf):
        _o66 = _o(90066, 3, [CJS]); _o66["lineItems"]["nodes"][0].update({"title": "8K Drohne", "variantTitle": "F8"})
        _bestellungen(holen=lambda: ([_o66], ""), watch={"LX90066": _eq}, jetzt=jetzt)
    faelle += [("Drohne/Akku über equick (LX90066)" in ebuf.getvalue(), True)]
    ok = all(a == b for a, b in faelle)
    for i, (a, b) in enumerate(faelle):
        print(f"  {'OK  ' if a == b else 'FEHL'} Fall {i + 1}: {a}")
    print("SELBSTTEST", "OK" if ok else "FEHLER")
    return 0 if ok else 1


def _orders_holen(token_pfad="/tmp/cj_shop_token.txt", oeffnen=None):
    """(nodes, grund): bezahlte, offene, unerfüllte/teilerfüllte Bestellungen aus Shopify. nodes=None → grund nennt den Ausfall (Text für «BESTELLUNGEN: unklar (…)»).
    token_pfad/oeffnen sind für den Selbsttest einspeisbar (Vorgabe: echtes Token, urllib)."""
    oeffnen = oeffnen or urllib.request.urlopen
    try:
        tok = open(token_pfad).read().strip()
    except Exception as e:
        return None, f"kein Shop-Token: {e}"
    # 13.10.2026 Nachtrag: teilerfüllt (Fortura-Teil versandt, CJ-Teil oder Ersatzfall offen) darf nicht aus der Ampel fallen.
    # GEMESSEN: «(… OR …)» wirkt (unfulfilled 12 + shipped 11 = 23); ob «unfulfilled» partial schon einschliesst, war nicht
    # messbar (0 teilerfüllte Bestellungen) → ausdrücklich dazu.
    q = ('{orders(first:20,query:"financial_status:paid AND (fulfillment_status:unfulfilled OR fulfillment_status:partial) AND status:open",'
         'sortKey:CREATED_AT,reverse:true){nodes{name createdAt displayFulfillmentStatus '
         'totalPriceSet{shopMoney{amount}} '
         'refunds(first:3){id totalRefundedSet{shopMoney{amount}} transactions(first:5){nodes{kind status amountSet{shopMoney{amount}}}}} '
         'lineItems(first:20){nodes{title variantTitle sku}}}}}')
    req = urllib.request.Request(f"https://{SHOP}/admin/api/2026-01/graphql.json",
        data=json.dumps({"query": q}).encode(),
        headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    # ⚠️ Shopifys Drosselung ist KEIN Ausfall. Am 03.09. meldete die Ampel «unklar
    # (Shopify: 'data')», weil vier CJ-Runner und vier Hintergrundlaeufe den Punkte-Eimer
    # leer hielten — einzeln aufgerufen antwortete dieselbe Abfrage sofort. Eine Warnzeile,
    # die bei jedem knappen Eimer «unklar» sagt, wird nach dem dritten Mal nicht mehr
    # gelesen; genau dann steht der echte Ausfall darin. Also warten statt aufgeben.
    nodes, fehler = None, ""
    for versuch in range(6):
        try:
            d = json.load(oeffnen(req, timeout=30))
        except Exception as e:
            fehler = str(e)[:80]; time.sleep(2 + 2 * versuch); continue
        if d.get("data"):
            nodes = d["data"]["orders"]["nodes"]; break
        errs = d.get("errors") or []
        fehler = (errs[0].get("message") if errs else "keine Daten")
        ts = (d.get("extensions") or {}).get("cost", {}).get("throttleStatus") or {}
        if ts:
            fehlt = 20 - ts.get("currentlyAvailable", 0)
            time.sleep(max(2, fehlt / max(ts.get("restoreRate", 50), 1) + 1))
        else:
            time.sleep(2 + 2 * versuch)
    if nodes is None:
        return None, f"Shopify: {fehler}"
    return nodes, ""


def _bestellungen(holen=None, watch=None, jetzt=None):
    """Eine Zeile «BESTELLUNGEN: …». holen/watch/jetzt sind für den Selbsttest einspeisbar (Vorgabe: Shopify, Watch-Datei, Uhr)."""
    nodes, grund = (holen or _orders_holen)()
    if nodes is None:
        print(f"BESTELLUNGEN: unklar ({grund})"); return
    eingespeist = watch is not None
    watch = _watch_lesen() if watch is None else watch
    if not eingespeist and fehlt_lx(nodes, watch):
        watch = _watch_lesen(erzwingen=True)   # 11.12.: Auftrag existiert bei CJ, die Watch-Datei hinkt hinterher
    if not nodes:
        print("BESTELLUNGEN: 0 offen"); return
    now = jetzt or dt.datetime.now(dt.timezone.utc)
    teile = []
    for o in nodes:
        nr = o["name"].lstrip("#")
        alter = now - dt.datetime.fromisoformat(o["createdAt"].replace("Z", "+00:00"))
        h = alter.total_seconds() / 3600
        alt = f"{h:.0f}h" if h < 48 else f"{h/24:.0f}d"
        # Eine erstattete Bestellung ist erledigt, auch wenn Shopify sie bis zum Settlement
        # noch als "paid" fuehrt — sonst steht das ⚠️ weiter, nachdem der Fall geloest ist.
        # ⚠️ 30.09.2026 (#1019): «irgendeine Rückerstattung» ≠ erstattet — CHF 16.11 von 23.11 (Versand fehlte) stand als
        # «erstattet». Gezählt werden die Rückerstattungs-Buchungen (auch PENDING: Shopify Payments bucht nach), nicht die Existenz.
        summe = float(o["totalPriceSet"]["shopMoney"]["amount"])
        from erstattung import zurueck as _zurueck
        zurueck = _zurueck(o)
        erstattet = bool(o.get("refunds")) and zurueck >= summe - 0.005
        teil = bool(o.get("refunds")) and not erstattet
        lx = [k for k in watch if k.startswith((f"LX{nr}", f"#{nr}"))]  # «#1020» = von Hand in der CJ-Konsole (30.09.)
        if erstattet:
            st, warn = "erstattet", ""
        elif teil:
            st, warn = f"TEILERSTATTET CHF {zurueck:.2f}/{summe:.2f}", " ⚠️"
        else:
            # 02.10.2026: «LX1021:UNSHIPPED» wurde als «unbezahlt» gelesen (auch von mir) — bei CJ heisst UNSHIPPED
            # «bezahlt, noch nicht versandt». Status deutsch ausschreiben, Tracking dazu.
            # 05.10.2026: reine Fortura-Bestellung (Schweizer Lager) hat nie einen CJ-Auftrag — Stand aus dem Fortura-Ledger.
            skus = [(li.get("sku") or "") for li in o["lineItems"]["nodes"]]
            if skus and all(x.startswith("fortura-") for x in skus):
                st, warn = fortura_stand(nr, h)
                teile.append(f"#{nr} {alt} CHF {float(o['totalPriceSet']['shopMoney']['amount']):.2f} → {st}{warn}")
                continue
            # 23.12.2026 (#1070): reine Printful-Bestellung hat nie einen CJ-Auftrag — Stand aus printful_entwurf_wache.py
            pst = printful_stand(nr, skus)
            if pst:
                teile.append(f"#{nr} {alt} CHF {float(o['totalPriceSet']['shopMoney']['amount']):.2f} → {pst}")
                continue
            # 13.10.2026 Nachtrag: Mischkorb (CJ + Fortura) zeigte nur den CJ-Stand; der Fortura-Teil (z. B. «abweichend») fehlte.
            f_zusatz = ""
            if any(x.startswith("fortura-") for x in skus):
                fst, fwarn = fortura_stand(nr, h)
                f_zusatz = f" · {fst}{'' if fst == 'Fortura: erfuellt' else fwarn}"   # Fortura-Teil erledigt, CJ-Teil offen = normal
            st = ", ".join(f"{k}: {CJ_STATUS.get(watch[k].get('status'), watch[k].get('status', '?'))}"
                           + (f" ({watch[k]['tracking']})" if watch[k].get("tracking") else "") for k in lx) \
                if lx else "KEIN CJ-Auftrag"
            if any(watch[k].get("status") in ("CREATED", "IN_CART", "UNPAID") for k in lx):
                # 22.12.2026: innert 90 min bezahlt cj_autozahlung.py selbst (wenn an); danach oder ohne Automatik führt die Zeile zum Bezahlen (Dauerauftrag 11.10.)
                vg = next((g for g in (zahlversuch_grund(str(k).strip().lstrip("#").upper()) for k in lx) if g), "")
                st += f" → ⛔ NICHT bezahlen: {vg}" if vg else " → wird automatisch bezahlt" if h < 1.5 and automatik_an() else f" → 💳 zahlen: {ZAHLLISTE}"
            # 04.12.2026 (#1053): CJ-Ware ohne CJ-Auftrag warnt nach 45 Minuten statt 2 Stunden (der Automat legt sonst nach ~15 Minuten an,
            # auch der Bestell-Vorrang bei leeren CJ-Punkten braucht nur ~5); andere Ware (Printful, Fortura, von Hand) bleibt bei 2 Stunden.
            # 06.12.2026 (Rang 5): auch Ware OHNE Bestellweg warnt nach 45 min (vorher 2 h), und CJ-Endstatus (verworfen/storniert/CLOSED bei offener Shopify-Bestellung) sagt, was zu tun ist — siehe warnung().
            fam = [cj_sku.familie(x, _zuordnung) for x in skus]
            warn = warnung(h, [watch[k].get("status") for k in lx], o.get("displayFulfillmentStatus") == "UNFULFILLED", fam)
            ohne_skus = sorted({(x or "").strip() or "ohne SKU" for x, f in zip(skus, fam) if f == "ohne"})
            ali = [x for x in ohne_skus if cj_sku.aliexpress_form(x)]   # 29.12.2026: Ware aus der App DSers bestellt kein Automat — sagen, wo es geht, auch im Mischkorb
            rest = [x for x in ohne_skus if x not in ali]
            if not lx and rest and "cj" not in fam:
                st += f", kein Bestellweg für {', '.join(rest)[:80]}"
            if ali:
                st += f", {len(ali)}× AliExpress-Ware: nur von Hand in der App DSers bestellbar (Shopify → Apps → DSers → Bestellungen)"
                warn = warn or (" ⚠️" if h > 0.75 else "")
            warn = warn or unversandt_warnung([watch[k].get("status") for k in lx], h)
            texte = [f"{li.get('title') or ''} {li.get('variantTitle') or ''}" for li in o["lineItems"]["nodes"]]
            eqw = drohne_equick_warnung(texte, {k: watch[k] for k in lx}, _eq_quittiert())
            if eqw:
                warn = (warn + eqw) if warn else eqw
            warn = cj_mail_stand(warn, lx)   # 16.12.: schon bei CJ nachgefragt? → kein «CJ fragen» mehr für den Betreiber
            # 19.10.2026 (Betreiber «1024 check? mail? wo ist es»): von Hand bestellte Ware (Mister DTF, A-Post ohne Sendungsnummer)
            # hat keinen Abgleich — ohne diese Frist stand #1024 acht Tage ohne ⚠️ da. Zusage 3–5 Arbeitstage + A-Post ≈ 8 Tage.
            if not warn and h > 240 and any(str(watch[k].get("status", "")).startswith("MANUELL") for k in lx):
                if any(str(watch[k].get("status", "")).startswith("MANUELL") and watch[k].get("tracking") for k in lx):
                    warn = f" ⚠️ seit {h / 24:.0f} T offen, Sendungsnummer vorhanden → in Shopify als versandt buchen"   # 19.10. (AMP-3)
                else:
                    warn = f" ⚠️ seit {h / 24:.0f} T ohne Versandnachweis → beim Anbieter nachfragen (Kundin informieren)"
            # 12.10.2026 (#1025): Der Bestell-Automat legt den CJ-Auftrag sofort an und schreibt ihn ins Ledger; der
            # Abgleich (cj_order_watch, Zustand oben) lief nur alle 2 h. Die Ampel zeigte «KEIN CJ-Auftrag», obwohl
            # LX1025 seit Minuten auf ZAHLUNG wartete — genau die Zeile, die der Betreiber zum Bezahlen braucht.
            le = None
            if not lx:
                le = ledger_eintrag(nr)
                if le:
                    st = (f"{le['lx']} angelegt ({le['sd']}{', ' + le['betrag'] if le['betrag'] else ''}), CJ-Abgleich folgt — "
                          f"falls unbezahlt: 💳 {ZAHLLISTE}")
                    warn = " ⚠️" if h > 6 else ""
                else:
                    grund = engine_grund(nr)          # 04.12.2026 (#1053): Warum wartet sie? Letzte Zeile des Bestell-Automaten
                    if grund:
                        st += f" (Engine: {grund})"
            # 03.12.2026: wartet der CJ-Auftrag auf Zahlung, vorher den CJ-Bestand der Menge ansehen (nur lesen, blockiert nichts)
            if any(watch[k].get("status") in ("CREATED", "IN_CART", "UNPAID") for k in lx) or le:
                b_text, b_warn = bestand_hinweis(nr)
                st += b_text
                warn = warn or b_warn
            st += f_zusatz
        teile.append(f"#{nr} {alt} CHF {float(o['totalPriceSet']['shopMoney']['amount']):.2f} → {st}{warn}")
    print(f"BESTELLUNGEN: {len(nodes)} offen · " + " | ".join(teile))


def _freunde():
    """02.12.2026 (Betreiber «5 fr geschenk code …»): eine Zeile «FREUNDE: …» (nur lesen; ⚠️, wenn ein Dankeschön fällig ist). Fehler hier dürfen die Bestell-Ampel nie stören."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import freunde_trustpilot_0312 as F
        gql, th = F.netz()
        print(F.zeile(gql, th))
    except (Exception, SystemExit) as e:  # noqa: BLE001
        print(f"FREUNDE: unklar ({type(e).__name__})")


def main():
    _bestellungen()
    _freunde()


if __name__ == "__main__":
    sys.exit(selbsttest()) if "--selbsttest" in sys.argv else main()
