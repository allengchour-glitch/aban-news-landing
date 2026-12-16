#!/usr/bin/env python3
"""CJ-Nachfrage-Warteschlange: baut fertige englische Mails an support@cjdropshipping.com für Versandprobleme. SENDET NICHTS.

Betreiber 16.12.2026: «automatisierung so das du mich nicht brauchst». Vorher stand in der Bestell-Ampel nur
«⚠️ seit 5 T unversandt → CJ fragen» bzw. «⚠️ Drohne/Akku über equick → CJ-Ticket», und der Betreiber musste das Ticket
selbst schreiben (LX1052, 1056, 1058, 1062, LX1064/LX1066 …). Mails kann nur die Sitzung schicken (Zoho-Konnektor ALS
info@luxestyle.ch; SMTP aus der Sandbox ist gesperrt). Darum trennt dieses Skript:

  * Fälle + fertiger Text  → hier (Aufseher/Keepalive und Zahlungswache rufen es auf)
  * Senden                 → die Sitzung, wenn die Ausgabe «⚠️ CJ-MAIL FÄLLIG» zeigt (Ablauf unten)
  * Doppelsendung          → Ledger dropship/_cj_mail_gesendet.tsv, höchstens 1 Mail je Auftrag und Grund je 5 Tage,
                             höchstens 5 Mails je Tag (Routine-Freigabe: «eine Nachfrage je 5 Tage, Thread vorher lesen»)

Gründe:
  unshipped_5d   bezahlter CJ-Auftrag (UNSHIPPED) seit ≥ 120 h ohne Versand  (= bestell_ampel.unversandt_warnung)
  drohne_equick  Drohne/Akkupack mit equick-Nummer (EQKPT…), noch nicht quittiert (= bestell_ampel.drohne_equick_warnung,
                 Text wie dropship/LX1066-VERSAND-1612.md; Quittung nach Linienwechsel: dropship/_drohne_equick_quittiert.txt)
  drohne_linie_vorab  16.12.2026: Bestellmotor fand für eine Drohne/ein Akkupack KEINE drohnentaugliche Linie und legte den Auftrag
                 nicht an (cj_order_engine + versand_risiko, Vorab-Datei dropship/_cj_drohne_vorab.jsonl). Mail fragt CJ VOR der Anlage
                 nach einer Linie; fällt weg, sobald LX<nr> bei CJ steht (Watch) oder der Eintrag älter als VORAB_TAGE ist.

Keine Personendaten: nur LX-/SD-/Sendungsnummern und Produktart. Kein Geld: einen Aufpreis bestätigt nur der Betreiber.

Ablauf für die Sitzung (steht auch in der Ausgabe):
  1. python3 automation/cj_nachfrage_queue.py --text LX1062 unshipped_5d   → Betreff + Text
  2. Zoho: Thread mit support@cjdropshipping.com zur LX-Nummer suchen und LESEN. Hat CJ schon geantwortet/erledigt:
     python3 automation/cj_nachfrage_queue.py --quittieren LX1062 unshipped_5d beantwortet "<kurzer Grund>"  (kein Versand)
  3. sonst ALS info@luxestyle.ch an support@cjdropshipping.com senden, danach
     python3 automation/cj_nachfrage_queue.py --quittieren LX1062 unshipped_5d zoho "<Zoho-Message-ID>"

Aufrufe: ohne Argument = Ampelzeile + Queue schreiben · --trocken = nur zeigen, nichts schreiben · --selbsttest
"""
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bestell_ampel as BA  # noqa: E402  (gleiche Regeln wie die Ampel, keine Kopie)
import versand_risiko as VR  # noqa: E402  (16.12.2026: Vorab-Fälle des Bestellmotors)

REPO = BA.REPO
GESENDET = os.path.join(REPO, "dropship", "_cj_mail_gesendet.tsv")
QUEUE = os.path.join(REPO, "dropship", "_cj_mail_queue.jsonl")
AN = "support@cjdropshipping.com"
SPERRTAGE = 5
TAGESDECKEL = 5
GRUENDE = ("unshipped_5d", "drohne_equick", "drohne_linie_vorab")
VORAB_TAGE = 14
EQ_STATI = ("CREATED", "IN_CART", "UNPAID", "UNSHIPPED")   # SHIPPED = schon unterwegs → keine Linienwechsel-Bitte mehr


def _ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def faelle(nodes, watch, jetzt, quittiert=(), sd_von=None):
    """Shopify-Bestellungen + Watch-Datei → [{lx, nr, grund, h, tracking, sd, ware}]. Erstattete/Fortura-Bestellungen zählen nicht."""
    sd_von = sd_von or (lambda nr: (BA.ledger_eintrag(nr) or {}).get("sd", ""))
    aus = []
    for o in nodes or []:
        try:
            nr = o["name"].lstrip("#")
            if o.get("refunds"):
                continue
            h = (jetzt - _ts(o["createdAt"])).total_seconds() / 3600
            lis = o["lineItems"]["nodes"]
            skus = [(li.get("sku") or "") for li in lis]
            if skus and all(x.startswith("fortura-") for x in skus):
                continue
            lx = [k for k in watch if k.startswith(f"LX{nr}")]
            texte = [f"{li.get('title') or ''} {li.get('variantTitle') or ''}" for li in lis]
            drohne = any(BA.DROHNE_AKKU.search(t) for t in texte)
            for k in lx:
                e = watch[k] or {}
                st, tr = e.get("status"), str(e.get("tracking") or "")
                basis = {"lx": k, "nr": nr, "h": round(h, 1), "tracking": tr, "sd": sd_von(nr) or ""}
                if BA.unversandt_warnung([st], h):
                    aus.append(dict(basis, grund="unshipped_5d", ware=""))
                if drohne and tr.upper().startswith("EQK") and st in EQ_STATI and k not in quittiert:
                    ware = next((t.strip() for t in texte if BA.DROHNE_AKKU.search(t)), "")[:60]
                    aus.append(dict(basis, grund="drohne_equick", ware=ware))
        except Exception:  # noqa: BLE001  — ein kaputter Eintrag darf die anderen nicht verdecken
            continue
    return aus


def faelle_vorab(eintraege, watch, jetzt, tage=VORAB_TAGE):
    """Vorab-Einträge des Bestellmotors → Fälle «drohne_linie_vorab». Weg, sobald LX bei CJ steht oder der Eintrag zu alt ist."""
    aus = []
    for e in eintraege or []:
        try:
            lx = str(e["lx"])
            if any(k.startswith(lx) for k in watch or {}):
                continue
            h = (jetzt - _ts(e["erstellt"])).total_seconds() / 3600
            if h > tage * 24:
                continue
            aus.append({"lx": lx, "nr": lx[2:], "h": round(h, 1), "tracking": "", "sd": "", "ware": (e.get("ware") or "")[:60],
                        "angebot": list(e.get("angebot") or [])[:12], "grund": "drohne_linie_vorab"})
        except Exception:  # noqa: BLE001
            continue
    return aus


def gesendet_lesen(pfad=GESENDET):
    """TSV: datum_iso  lx  grund  weg  notiz (# = Kommentar)."""
    rows = []
    try:
        for z in open(pfad, encoding="utf-8"):
            if not z.strip() or z.startswith("#"):
                continue
            t = z.rstrip("\n").split("\t")
            if len(t) >= 3:
                rows.append({"datum": t[0], "lx": t[1], "grund": t[2], "weg": t[3] if len(t) > 3 else "",
                             "notiz": t[4] if len(t) > 4 else ""})
    except OSError:
        pass
    return rows


def faellig(fs, rows, jetzt, sperrtage=SPERRTAGE, deckel=TAGESDECKEL):
    """→ (fällig, gesperrt). Gesperrt = (lx, grund) in den letzten sperrtage Tagen schon gesendet/quittiert, oder Tagesdeckel voll."""
    heute = jetzt.date().isoformat()
    heute_n = sum(1 for r in rows if r["datum"][:10] == heute and r["weg"] == "zoho")
    due, sperr = [], []
    for f in fs:
        letzte = [r for r in rows if r["lx"] == f["lx"] and r["grund"] == f["grund"]]
        juengst = max((_ts(r["datum"]) for r in letzte), default=None)
        if juengst and (jetzt - juengst).total_seconds() < sperrtage * 86400:
            sperr.append(dict(f, letzte=juengst.isoformat()[:16], weg=[r["weg"] for r in letzte][-1]))
        elif heute_n + len(due) >= deckel:
            sperr.append(dict(f, letzte="Tagesdeckel"))
        else:
            due.append(f)
    return due, sperr


def text(f):
    """→ (betreff, body). Englisch, höflich, nur Auftrags-/Sendungsnummern."""
    ref = f"{f['sd']} / {f['lx']}" if f.get("sd") else f["lx"]
    tr = f" (tracking {f['tracking']})" if f.get("tracking") else ""
    if f["grund"] == "drohne_linie_vorab":
        ware = f" ({f['ware']})" if f.get("ware") else ""
        angebot = "; ".join(f.get("angebot") or []) or "-"
        betreff = f"Which line accepts this drone to Switzerland? – before we place order {f['lx']}"
        body = (f"Hello CJ team,\n\n"
                f"We want to place order {f['lx']}{ware} to Switzerland. The item is a drone / contains lithium batteries.\n\n"
                f"The freight calculator offers us only these lines: {angebot}.\n"
                f"CJPacket Sensitive and CJPacket EQ Sensitive go to Switzerland via equick, which rejected our drone order "
                f"SD2612091920100643700 (LX1061) as a prohibited item; it was returned to the Shanghai depot on 14.12. "
                f"In ticket T202612160913055881 you suggested \"CJPacket Sensitive Z\".\n\n"
                f"Please tell us which line accepts this item to Switzerland (e.g. CJPacket Sensitive Z or YunExpress Sensitive) "
                f"and the shipping price, so we can place the order on that line. We have not placed the order yet.\n\n"
                f"Thank you!\nLuxeStyle CH")
    elif f["grund"] == "unshipped_5d":
        tage = int(f["h"] // 24)
        betreff = f"Order {ref} paid over {tage} days ago, still not shipped – please check"
        body = (f"Hello CJ team,\n\n"
                f"Our order {ref}{tr} to Switzerland was paid more than {tage} days ago and is still shown as unshipped.\n\n"
                f"Could you please check the status and tell us the expected dispatch date? If an item is out of stock "
                f"or cannot be shipped to Switzerland on this line, please let us know right away so we can inform our customer.\n\n"
                f"Thank you!\nLuxeStyle CH")
    else:
        ware = f" – {f['ware']}" if f.get("ware") else ""
        betreff = f"Please change shipping line before dispatch – drone/battery ({ref})"
        body = (f"Hello CJ team,\n\n"
                f"Please do NOT ship order {ref}{ware} to Switzerland via equick / CJPacket (EQ) Sensitive{tr}.\n\n"
                f"Our previous drone order SD2612091920100643700 (LX1061, CJPacket EQ Sensitive, EQKPT8613733586YQ) was rejected "
                f"by the carrier and returned to the Shanghai depot on 14.12. as a prohibited item. In ticket T202612160913055881 "
                f"you then moved it to \"CJPacket Sensitive Z\".\n\n"
                f"Please switch this order to a line that accepts drones / lithium batteries to Switzerland (e.g. CJPacket "
                f"Sensitive Z or YunExpress Sensitive) and confirm the new line and tracking number before dispatch. If there is "
                f"a price difference, please tell us the amount first; we will reply before you charge anything.\n\n"
                f"Thank you!\nLuxeStyle CH")
    return betreff, body


def zeile(due, sperr):
    if not due:
        z = "CJ-MAIL: nichts fällig"
        if sperr:
            z += " · gefragt/gesperrt: " + ", ".join(f"{s['lx']} {s['grund']} ({s.get('letzte', '')})" for s in sperr[:6])
        return z
    art = {"drohne_equick": "Drohne/Akku über equick", "drohne_linie_vorab": "Drohne: keine sichere Linie, nicht angelegt"}
    teile = ", ".join(f"{f['lx']} ({'unversandt ' + str(int(f['h'] // 24)) + ' T' if f['grund'] == 'unshipped_5d' else art[f['grund']]})"
                      for f in due)
    return (f"⚠️ CJ-MAIL FÄLLIG: {teile} → senden an {AN} (Sitzung, Zoho ALS info@, Thread vorher lesen). "
            f"Text: python3 automation/cj_nachfrage_queue.py --text <LX> <grund>; danach --quittieren <LX> <grund> zoho <Message-ID>")


def quittieren(lx, grund, weg, notiz, pfad=GESENDET, jetzt=None):
    if grund not in GRUENDE or weg not in ("zoho", "beantwortet", "portal"):
        raise SystemExit(f"grund ∈ {GRUENDE}, weg ∈ zoho/beantwortet/portal")
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    neu = not os.path.exists(pfad)
    with open(pfad, "a", encoding="utf-8") as fh:
        if neu:
            fh.write("# datum_utc\tlx\tgrund\tweg (zoho|beantwortet|portal)\tnotiz — geschrieben von cj_nachfrage_queue.py --quittieren\n")
        fh.write(f"{jetzt.strftime('%Y-%m-%dT%H:%MZ')}\t{lx}\t{grund}\t{weg}\t{notiz.replace(chr(9), ' ')[:120]}\n")


def lauf(trocken=False, holen=None, watch=None, jetzt=None):
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    nodes, grund = (holen or BA._orders_holen)()
    if nodes is None:
        return f"CJ-MAIL: unklar ({grund})", []
    watch = BA._watch_lesen() if watch is None else watch
    fs = faelle(nodes, watch, jetzt, BA._eq_quittiert()) + faelle_vorab(VR.vorab_lesen(), watch, jetzt)
    due, sperr = faellig(fs, gesendet_lesen(), jetzt)
    if not trocken:
        tmp = QUEUE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            for f in due:
                b, t = text(f)
                fh.write(json.dumps(dict(f, an=AN, betreff=b, text=t, erstellt=jetzt.isoformat()[:16]), ensure_ascii=False) + "\n")
        os.replace(tmp, QUEUE)
    return zeile(due, sperr), due


def selbsttest():
    import tempfile
    fehler = []

    def ok(name, bed):
        print(f"  {'OK  ' if bed else 'FEHL'} {name}")
        if not bed:
            fehler.append(name)

    jetzt = dt.datetime(2026, 12, 16, 23, 0, tzinfo=dt.timezone.utc)

    def o(nr, h, titel, refunds=None, sku="CJ-X"):
        return {"name": f"#{nr}", "createdAt": (jetzt - dt.timedelta(hours=h)).isoformat(), "refunds": refunds or [],
                "lineItems": {"nodes": [{"title": titel, "variantTitle": "", "sku": sku}]}}
    nodes = [o(1062, 121, "Kopfhörer Bluetooth"), o(1065, 12, "Haarclip Set"), o(1064, 13, "M22 Drohne mit 3 Akkus"),
             o(1066, 2, "F8 Drohne 8K Gimbal"), o(1063, 50, "Drohne Mini"), o(1058, 200, "Lampe"),
             o(1070, 130, "Uhr", refunds=[{"id": 1}]), o(1059, 190, "Tasche", sku="fortura-123")]
    watch = {"LX1062": {"status": "UNSHIPPED", "tracking": "EQKPT8613756083YQ"},
             "LX1065": {"status": "UNSHIPPED", "tracking": "EQKPT8613815615YQ"},
             "LX1064": {"status": "UNSHIPPED", "tracking": "EQKPT8613814988YQ"},
             "LX1066": {"status": "UNSHIPPED", "tracking": "EQKPT8613821026YQ"},
             "LX1063": {"status": "UNSHIPPED", "tracking": "YT2634900701478860"},
             "LX1058": {"status": "SHIPPED", "tracking": "EQKPT8613727880YQ"},
             "LX1070": {"status": "UNSHIPPED", "tracking": "EQKPT1"}}
    sd = {"1066": "SD2612162000260652000"}.get
    fs = faelle(nodes, watch, jetzt, quittiert=set(), sd_von=sd)
    paare = {(f["lx"], f["grund"]) for f in fs}
    ok("LX1062 unversandt 5 T fällig", ("LX1062", "unshipped_5d") in paare)
    ok("LX1065 (12 h, kein Drohne) nicht fällig", not any(f["lx"] == "LX1065" for f in fs))
    ok("LX1064 Drohne equick fällig", ("LX1064", "drohne_equick") in paare)
    ok("LX1066 Drohne equick fällig, mit SD", any(f["lx"] == "LX1066" and f["sd"].startswith("SD26") for f in fs))
    ok("LX1063 Drohne über YT nicht fällig", not any(f["lx"] == "LX1063" for f in fs))
    ok("LX1058 SHIPPED nicht fällig", not any(f["lx"] == "LX1058" for f in fs))
    ok("erstattet zählt nicht", not any(f["lx"] == "LX1070" for f in fs))
    ok("genau 3 Fälle", len(fs) == 3)
    fq = faelle(nodes, watch, jetzt, quittiert={"LX1064"}, sd_von=sd)
    ok("quittierte Drohne LX1064 fällt raus", not any(f["lx"] == "LX1064" for f in fq))
    ok("Lipo-Laser ist keine Drohne", not faelle([o(1080, 3, "Lipo-Laser Gürtel")], {"LX1080": {"status": "UNSHIPPED", "tracking": "EQKPT9"}}, jetzt))

    # Ledger-Sperre und Deckel
    rows = [{"datum": "2026-12-16T22:10Z", "lx": "LX1066", "grund": "drohne_equick", "weg": "portal", "notiz": ""},
            {"datum": "2026-12-16T22:10Z", "lx": "LX1064", "grund": "drohne_equick", "weg": "portal", "notiz": ""}]
    due, sperr = faellig(fs, rows, jetzt)
    ok("nach Portal-Ticket nur LX1062 fällig", [f["lx"] for f in due] == ["LX1062"] and len(sperr) == 2)
    due2, _ = faellig(fs, rows, jetzt + dt.timedelta(days=5, minutes=1))
    ok("nach 5 Tagen wieder fällig", len(due2) == 3)
    rows2 = rows + [{"datum": "2026-12-16T22:30Z", "lx": "LX1062", "grund": "unshipped_5d", "weg": "zoho", "notiz": ""}]
    due3, _ = faellig(fs, rows2, jetzt)
    ok("zweiter Lauf innerhalb 5 T → 0", due3 == [])
    viele = [dict(fs[0], lx=f"LX9{i}") for i in range(8)]
    due4, sp4 = faellig(viele, [], jetzt)
    ok("Tagesdeckel 5", len(due4) == 5 and sum(1 for s in sp4 if s["letzte"] == "Tagesdeckel") == 3)

    # Text
    b, t = text(next(f for f in fs if f["lx"] == "LX1062"))
    ok("Text unversandt nennt LX + Tracking + 5 days", "LX1062" in b and "EQKPT8613756083YQ" in t and "5 days" in t)
    b, t = text(next(f for f in fs if f["lx"] == "LX1066"))
    ok("Text Drohne nennt SD, LX1061, kein Zahlungsversprechen", "SD2612162000260652000" in b and "LX1061" in t and "tell us the amount first" in t)
    ok("keine @ ausser Absender-frei (keine Personendaten)", "@" not in t)
    ok("Zeile mit fälliger Mail beginnt mit ⚠️ CJ-MAIL FÄLLIG", zeile(due, sperr).startswith("⚠️ CJ-MAIL FÄLLIG: LX1062"))
    ok("Zeile ohne fällige Mail", zeile([], sperr).startswith("CJ-MAIL: nichts fällig"))

    # quittieren schreibt Ledger, Lauf liest es
    d = tempfile.mkdtemp()
    p = os.path.join(d, "g.tsv")
    quittieren("LX1062", "unshipped_5d", "zoho", "msg-1", pfad=p, jetzt=jetzt)
    r = gesendet_lesen(p)
    ok("quittieren → Ledger-Zeile", len(r) == 1 and r[0]["lx"] == "LX1062" and r[0]["weg"] == "zoho")
    try:
        quittieren("LX1062", "falsch", "zoho", "", pfad=p)
        ok("falscher Grund wird abgelehnt", False)
    except SystemExit:
        ok("falscher Grund wird abgelehnt", True)

    # Mutation: Sperrtage 0 → zweiter Lauf wäre wieder fällig (Test muss das sehen)
    due_m, _ = faellig(fs, rows2, jetzt, sperrtage=0)
    ok("Mutation Sperrtage=0 wird erkannt", len(due_m) == 3)

    # Ampel-Text in bestell_ampel nach dem Senden
    w = " ⚠️ seit 5 T unversandt → CJ fragen (Ticket/Agentin)"
    ok("Ampel: nach Quittung «CJ gefragt 16.12.»", "CJ gefragt 16.12." in BA.cj_mail_stand(w, ["LX1062"], pfad=p, jetzt=jetzt))
    ok("Ampel: anderer Auftrag unverändert", BA.cj_mail_stand(w, ["LX1065"], pfad=p, jetzt=jetzt) == w)
    ok("Ampel: nach 5 T wieder «CJ fragen»", BA.cj_mail_stand(w, ["LX1062"], pfad=p, jetzt=jetzt + dt.timedelta(days=6)) == w)

    # lauf() trocken mit eingespeisten Daten
    z, due5 = lauf(trocken=True, holen=lambda: (nodes, ""), watch=watch, jetzt=jetzt)
    ok("lauf trocken liefert Zeile", z.startswith(("⚠️ CJ-MAIL", "CJ-MAIL")))
    z, _ = lauf(trocken=True, holen=lambda: (None, "kein Token"), watch=watch, jetzt=jetzt)
    ok("Ausfall → unklar, nie «nichts fällig»", z == "CJ-MAIL: unklar (kein Token)")
    # 16.12.2026: Vorab-Fall «drohne_linie_vorab» (Bestellmotor fand keine drohnentaugliche Linie)
    pv = os.path.join(d, "vorab.jsonl")
    VR.vorab_merken("LX1080", "M22 Drohne", VR.NUR_ORD_EQ, pfad=pv, jetzt=jetzt - dt.timedelta(hours=1))
    VR.vorab_merken("LX1071", "F8 Drohne", VR.F8[:2], pfad=pv, jetzt=jetzt - dt.timedelta(days=15))
    VR.vorab_merken("LX1066", "F8 Drohne", VR.F8[:2], pfad=pv, jetzt=jetzt - dt.timedelta(hours=2))
    fv = faelle_vorab(VR.vorab_lesen(pv), watch, jetzt)
    ok("Vorab: frischer Fall fällig, alter (15 T) und schon angelegter (LX1066 im Watch) nicht", [f["lx"] for f in fv] == ["LX1080"])
    b, t = text(fv[0])
    ok("Vorab-Text: LX, Angebot, LX1061, «not placed», keine @", "LX1080" in b and "CJPacket EQ Ordinary" in t and "LX1061" in t
       and "not placed the order yet" in t and "@" not in t)
    dv, _ = faellig(fv, [{"datum": "2026-12-16T22:40Z", "lx": "LX1080", "grund": "drohne_linie_vorab", "weg": "zoho", "notiz": ""}], jetzt)
    ok("Vorab: nach Quittung 5 T gesperrt (Ledger wie dort)", dv == [])
    ok("Vorab: Zeile nennt «keine sichere Linie»", "keine sichere Linie" in zeile(fv, []))
    quittieren("LX1080", "drohne_linie_vorab", "zoho", "msg-2", pfad=p, jetzt=jetzt)
    ok("Vorab: quittieren nimmt den neuen Grund an", gesendet_lesen(p)[-1]["grund"] == "drohne_linie_vorab")
    print("SELBSTTEST", "OK" if not fehler else f"FEHLER ({len(fehler)}: {fehler})")
    return 1 if fehler else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--text" in argv:
        i = argv.index("--text")
        lx, grund = argv[i + 1], argv[i + 2]
        for z in open(QUEUE, encoding="utf-8") if os.path.exists(QUEUE) else []:
            f = json.loads(z)
            if f["lx"] == lx and f["grund"] == grund:
                print(f"An: {f['an']}\nBetreff: {f['betreff']}\n\n{f['text']}")
                return 0
        print(f"nicht in der Queue: {lx} {grund} (erst ohne Argument laufen lassen)")
        return 1
    if "--quittieren" in argv:
        i = argv.index("--quittieren")
        a = argv[i + 1:i + 5] + [""] * 4
        quittieren(a[0], a[1], a[2], a[3])
        print(f"quittiert: {a[0]} {a[1]} {a[2]}")
        return 0
    z, _ = lauf(trocken="--trocken" in argv)
    print(z)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        print(f"CJ-MAIL: unklar ({type(e).__name__}: {str(e)[:60]})")
        sys.exit(0)
