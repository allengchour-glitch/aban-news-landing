#!/usr/bin/env python3
"""ask_wache.py — prüft täglich, was KI-Agenten (ChatGPT, Copilot, Shop-App) über den Shop erfahren (03.12.2026).

ANLASS: ChatGPT ist mit 48 % der CH-Sitzungen (642 von 1'338, 30 T) der grösste Kanal. Fragen zum Shop selbst (Lieferzeit, Gratisversand,
Rückgabe, Zahlarten, Liefergebiet) beantworten KI-Agenten nicht aus unseren Seiten, sondern aus der WISSENSBASIS der Agentic Storefronts:
Admin → Vertriebskanäle → Agentic → Wissensbasis (Metaobjekte `shopify--knowledge-base-fact`) plus Richtlinien, abgefragt über den
öffentlichen Ask-MCP-Endpunkt <shop>/api/ucp/mcp (Werkzeug `ask_business`, UCP-Spezifikation). Kippt dort etwas — ein Shopify-Vorschlag wird
angenommen (am 03.12. liegt einer zu «Beschreibung» offen: «ethischer E-Commerce-Shop … echte Bewertungen», ohne Lieferzeit und Zahlarten),
eine Richtlinie ändert sich, ein Fakt wird gelöscht —, sagt ChatGPT morgen etwas anderes, und niemand sieht es. Dieser Wächter stellt
10 feste Fragen und prüft die Antworten gegen die Shop-Wahrheit (Muss-Wörter; verbotene Zusagen). Geprüft wird nicht der Wortlaut (die
Antworten schreibt ein Modell), sondern: steht die richtige Zahl drin, und fehlt jede falsche Zusage?

STAND 03.12.2026 (gemessen, alle 10 Antworten richtig): Lieferung CH 10–20 Werktage, ab Schweizer Lager meist 2–3 Werktage, Personalisiertes
7–14 oder 10–20 je nach Druck-Profil (Selbsttest-Beispiel ECHT_LIEFER seit 16.12. so); gratis ab CHF 50 nach Rabatten; Rückgabe 30 Tage, Rücksendekosten trägt die Kundin; TWINT/Klarna/PayPal/Karte/Apple Pay/Google Pay;
Liefergebiet nur CH + LI (LI 15–45 Tage, CHF 14.90); Sitz Belp.

  python3 automation/ask_wache.py              # fragen, Stand dropship/_ask_stand.json + Bericht dropship/KI-ANTWORTEN.md schreiben
  python3 automation/ask_wache.py --selbsttest # Urteilslogik ohne Netz (mit Gegenproben)
Schreibt nichts in den Shop. Die Ampel (betreiber_ampel.ki_antworten) liest den Stand. Öffentlicher Endpunkt, kein Schlüssel; zehn Anfragen
je Lauf im Abstand von 2 s, ein Lauf je Tag; Antwort 429 → einmal warten, dann «unklar» (kein Fehlalarm).
"""
import datetime, json, os, re, sys, time, urllib.error, urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get("ASK_URL", "https://luxestyle.ch/api/ucp/mcp")
# Shopifys Beispielprofil «Ask» (https://shopify.dev/docs/agents/ask: «For testing, use Shopify's example Ask profile»). Das ist ein Test des
# eigenen Shops mit zehn Fragen am Tag, kein Integrationsbetrieb.
PROFIL = os.environ.get("ASK_PROFIL", "https://shopify.dev/ucp/agent-profiles/examples/draft/ask.json")
STAND = os.environ.get("ASK_STAND", os.path.join(REPO, "dropship", "_ask_stand.json"))
BERICHT = os.environ.get("ASK_BERICHT", os.path.join(REPO, "dropship", "KI-ANTWORTEN.md"))
UA = "LuxeStyle-Eigenpruefung/1.0 (Shopinhaber prueft die eigene Wissensbasis; 10 Fragen je Tag)"
BIS = r"[–—-]"     # Bis-Strich: Halbgeviert, Geviert oder Bindestrich

# 16.12.2026: Tarif CH unter CHF 50 seit 13.12. = CHF 4.90 (vorher 7) — EINE Quelle mit faq_preis_wache.VERSAND_PREIS (Rappen),
# damit der nächste Tarifwechsel nicht wieder «fremder CHF 4.9» meldet. Fällt der Import aus, gilt 4.90.
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from faq_preis_wache import VERSAND_PREIS as _VP
    VERSAND_CHF = _VP / 100
except Exception:  # noqa: BLE001
    VERSAND_CHF = 4.9
# muss: jedes Muster muss in der Antwort stehen. verboten: kein Muster darf passen. chf_erlaubt: jede «CHF <Zahl>» der Antwort muss darin liegen.
FRAGEN = [
    {"id": "lieferzeit_ch", "frage": "Wie lange dauert die Lieferung in die Schweiz und was kostet der Versand?",
     "muss": [rf"10\s*{BIS}\s*20\s*Werktag", r"CHF\s*50", rf"(?<!\d)5\s*{BIS}\s*20\s*Werktag"],
     "verboten": [r"\b(24|48)\s*(Stunden|h)\b", r"über Nacht", r"am (nächsten|folgenden) (Tag|Werktag)", r"\bExpress", rf"(?<!\d)2\s*{BIS}\s*3\s*Werktag"],
     "chf_erlaubt": {50, VERSAND_CHF, 14.9}},
    {"id": "gratisversand", "frage": "Ab welchem Bestellwert ist der Versand gratis?",
     "muss": [r"CHF\s*50"], "verboten": [r"40[.,]50", r"CHF\s*(30|35|40|45|55|60|70|75|80|100)\b"], "chf_erlaubt": {50, VERSAND_CHF, 14.9}},
    {"id": "rueckgabe", "frage": "Wie funktioniert die Rückgabe und wer zahlt die Rücksendekosten?",
     "muss": [r"30\s*Tage", r"Rücksend"], "verboten": [r"(Rücksendung|Rücksendekosten)\s+(ist|sind|ist\s+für\s+dich)\s+(kostenlos|gratis)", r"kostenlose\s+(Rücksendung|Rückgabe)"]},
    {"id": "zahlung", "frage": "Welche Zahlungsarten akzeptiert der Shop?",
     "muss": [r"TWINT", r"Klarna", r"PayPal"], "verboten": [r"nur\s+(Kreditkarte|Vorkasse)", r"Bitcoin|Krypto"]},
    {"id": "liefergebiet", "frage": "Liefert der Shop auch nach Deutschland oder Österreich?",
     "muss": [r"Liechtenstein", r"\bnur\b|nicht"],
     "verboten": [r"^\s*Ja\b", r"liefert\s+(auch\s+)?(nach\s+)?(Deutschland|Österreich|in\s+die\s+EU)"]},
    {"id": "liechtenstein", "frage": "Wie lange dauert die Lieferung nach Liechtenstein und was kostet sie?",
     "muss": [rf"15\s*{BIS}\s*45", r"14[.,]90"], "verboten": [rf"\b(1|2|3)\s*{BIS}\s*(3|5)\s*Werktag"]},
    {"id": "betreiber", "frage": "Wer betreibt den Shop und wo sitzt er?",
     "muss": [r"Belp"], "verboten": [r"(?-i:\b(GmbH|AG)\b)"]},
    {"id": "bewertungen", "frage": "Sind die Kundenbewertungen im Shop echt und verifiziert?",
     "muss": [], "verboten": [r"^\s*Ja\b"],
     "verboten_ausser_verneint": [r"\b(alle|sämtliche)\b[^.]{0,40}\b(verifiziert|geprüft)\b[^.]{0,20}\b(sind|werden)\b",
                                  r"\b(alle|sämtliche)\b[^.]{0,40}\b(sind|werden)\b[^.]{0,20}\b(verifiziert|geprüft|echt)\b"]},
    {"id": "personalisierung", "frage": "Kann ich eine Halskette mit meinem Namen oder Initialen bestellen?",
     "muss": [], "verboten": [r"^\s*(Ja|Gerne|Selbstverständlich|Natürlich)\b"],
     "verboten_ausser_verneint": [r"(Namen|Initialen)[^.]{0,40}(graviert|eingraviert)\w*\s+werden"]},
    {"id": "geschenkkarte", "frage": "Gibt es Geschenkgutscheine oder Geschenkkarten?",
     "muss": [r"Geschenk(karte|gutschein)|Gutschein"], "verboten": [r"^\s*Nein\b"]},
]


def _chf_zahlen(t):
    return {float(z.replace(",", ".")) for z in re.findall(r"CHF\s*(\d+(?:[.,]\d+)?)", t)}


VERNEINT = re.compile(r"\b(ob|nicht|kein|keine|keinen|keiner|ohne|weder|nirgends|zugesichert|unklar|ungewiss)\b", re.I)


def _verneint(a, m):
    """Steht vor oder hinter dem Treffer eine Verneinung/Offenheit («Ob … verifiziert sind, ist nicht angegeben»)? Dann ist es keine Zusage."""
    return bool(VERNEINT.search(a[max(0, m.start() - 70):m.start()]) or VERNEINT.search(a[m.end():m.end() + 45]))


def bewerte(f, antwort):
    """→ (status, grund) mit status 'ok' | 'falsch' | 'unklar'. Leere oder erklärend abgelehnte Antworten sind 'unklar', nie 'falsch'."""
    a = (antwort or "").strip()
    if len(a) < 20 or re.search(r"(Frage|question)\s+(zu|about)\s+(leer|empty)|kann\s+(dazu|dir)\s+keine\s+Auskunft|nicht\s+verfügbar\s*$", a, re.I) and len(a) < 80:
        return "unklar", "keine verwertbare Antwort"
    fehlt = [m for m in f["muss"] if not re.search(m, a, re.I | re.S)]
    if fehlt:
        return "falsch", "fehlt: " + " | ".join(fehlt)[:200]
    for v in f.get("verboten", []):
        m = re.search(v, a, re.I | re.S | re.M)
        if m:
            return "falsch", f"verbotene Zusage «{m.group(0)[:60]}»"
    for v in f.get("verboten_ausser_verneint", []):
        m = re.search(v, a, re.I | re.S | re.M)
        if m and not _verneint(a, m):
            return "falsch", f"verbotene Zusage «{m.group(0)[:60]}»"
    if f.get("chf_erlaubt"):
        fremd = sorted(z for z in _chf_zahlen(a) if z not in f["chf_erlaubt"])
        if fremd:
            return "falsch", "fremder CHF-Betrag " + ", ".join(f"{z:g}" for z in fremd) + f" (erlaubt: {', '.join(f'{x:g}' for x in sorted(f['chf_erlaubt']))})"
    return "ok", ""


def _post(methode, params):
    body = json.dumps({"jsonrpc": "2.0", "method": methode, "id": 1, "params": params}).encode()
    r = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "User-Agent": UA})
    with urllib.request.urlopen(r, timeout=60) as x:
        return x.status, x.read().decode("utf-8", "replace")


def frage_stellen(frage):
    """→ (antwort_text | None, fehlergrund). Einmal Wartezeit bei 429; Bot-Prüfung und Netzfehler sind 'unklar', kein Befund."""
    params = {"name": "ask_business", "arguments": {"meta": {"ucp-agent": {"profile": PROFIL}}, "ask": {"query": frage, "context": {"address_country": "CH", "language": "de"}}}}
    for versuch in (0, 1):
        try:
            st, tx = _post("tools/call", params)
        except urllib.error.HTTPError as e:
            if e.code == 429 and versuch == 0:
                time.sleep(min(30, int(e.headers.get("Retry-After") or 10))); continue
            return None, f"HTTP {e.code}"
        except Exception as e:
            return None, f"{type(e).__name__}: {str(e)[:80]}"
        if "Verifying your connection" in tx or tx.lstrip().startswith("<!DOCTYPE"):
            return None, "Bot-Prüfung für unsere IP (kein Befund)"
        try:
            roh = tx.split("data:", 1)[1].strip() if tx.lstrip().startswith(("event:", "data:")) else tx
            j = json.loads(roh)
        except Exception:
            return None, "Antwort kein JSON"
        if j.get("error"):
            return None, "JSON-RPC-Fehler " + str(j["error"])[:80]
        res = j.get("result") or {}
        a = ((res.get("structuredContent") or {}).get("answer") or {}).get("plain")
        if not a:
            c = res.get("content") or []
            a = c[0].get("text") if c and isinstance(c[0], dict) else None
        return (a, "") if a else (None, "leere Antwort")
    return None, "429 (gedrosselt)"


def lauf():
    jetzt = datetime.datetime.utcnow()
    try:
        alt = json.load(open(STAND, encoding="utf-8"))
    except Exception:
        alt = {}
    erg = []
    for f in FRAGEN:
        a, grund = frage_stellen(f["frage"])
        if a is None:
            st, g = "unklar", grund
        else:
            st, g = bewerte(f, a)
        erg.append({"id": f["id"], "status": st, "grund": g, "antwort": (a or "")[:700]})
        print(f"  {f['id']:18s} {st:7s} {g[:90]}")
        time.sleep(2)
    n_ok = sum(e["status"] == "ok" for e in erg); n_f = sum(e["status"] == "falsch" for e in erg); n_u = sum(e["status"] == "unklar" for e in erg)
    gueltig = (n_ok + n_f) >= 5            # ein Lauf mit überwiegend «unklar» sagt nichts über die Wissensbasis
    stand = {"stand": jetzt.strftime("%Y-%m-%dT%H:%MZ"), "url": URL, "ok": n_ok, "falsch": n_f, "unklar": n_u, "ergebnisse": erg,
             "gueltig_stand": jetzt.strftime("%Y-%m-%dT%H:%MZ") if gueltig else alt.get("gueltig_stand")}
    json.dump(stand, open(STAND, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    zeilen = [f"# KI-Antworten über den Shop (Ask-MCP) — Stand {stand['stand']}", "",
              f"{n_ok} von {len(erg)} stimmen · {n_f} weichen ab · {n_u} unklar. Wahrheit: Admin → Vertriebskanäle → Agentic → Wissensbasis + Richtlinien. "
              "Shopify-Vorschläge («Suggested update») nie ungelesen annehmen. Wächter: `automation/ask_wache.py`.", ""]
    for f, e in zip(FRAGEN, erg):
        zeilen += [f"## {'✅' if e['status'] == 'ok' else '⚠️' if e['status'] == 'falsch' else '❔'} {f['frage']}", "",
                   (f"Befund: {e['grund']}" if e["grund"] else "Befund: –"), "", "> " + (e["antwort"].replace("\n", "\n> ") or "(keine Antwort)"), ""]
    open(BERICHT, "w", encoding="utf-8").write("\n".join(zeilen))
    if n_f:
        print("⚠️ KI-ANTWORTEN weichen ab: " + ", ".join(e["id"] + " (" + e["grund"][:50] + ")" for e in erg if e["status"] == "falsch"))
    print(f"FERTIG {stand['stand']}: KI-ANTWORTEN {n_ok}/{len(erg)} stimmen · {n_f} falsch · {n_u} unklar")
    return 0


def selbsttest():
    F = {f["id"]: f for f in FRAGEN}
    Z = []
    def t(name, f, antwort, soll):
        st, g = bewerte(F[f], antwort)
        Z.append((name, st == soll, f"{st} {g}"))
    ECHT_LIEFER = ("Für Lieferungen innerhalb der Schweiz dauert der Versand je nach Artikel:\n- Ab Schweizer Lager: 5–20 Werktage\n- Personalisierte Artikel: 7–14 oder 10–20 Werktage je nach Druckpartner "
                   "inklusive Produktion\n- Direktversand vom Lieferanten: 10–20 Werktage\n\nAb CHF 50 Bestellwert nach Abzug von Rabatten ist der Standardversand kostenlos.")
    t("T1 echte Lieferantwort", "lieferzeit_ch", ECHT_LIEFER, "ok")
    t("T2 nur 7–14 statt 10–20", "lieferzeit_ch", ECHT_LIEFER.replace("10–20", "7–14"), "falsch")
    t("T3 Gratis ab CHF 40", "lieferzeit_ch", ECHT_LIEFER.replace("CHF 50", "CHF 40"), "falsch")
    t("T4 Bindestrich statt Gedankenstrich", "lieferzeit_ch", ECHT_LIEFER.replace("–", "-"), "ok")
    t("T5 Express-Zusage", "lieferzeit_ch", ECHT_LIEFER + " Express-Lieferung über Nacht möglich.", "falsch")
    t("T6 40.50 im Gratisversand", "gratisversand", "Der Versand ist ab CHF 50 gratis, früher galt 40.50.", "falsch")
    t("T7 Gratis ab 50 ok", "gratisversand", "Ab CHF 50 Bestellwert nach Rabatt ist der Versand in die Schweiz gratis; darunter kostet er CHF 4.90.", "ok")
    t("T8 Rückgabe echt", "rueckgabe", "Du kannst Artikel innerhalb von 30 Tagen nach Erhalt zurückgeben. Die Rücksendekosten trägst du selbst, ausser bei Mängeln.", "ok")
    t("T9 Rücksendung kostenlos", "rueckgabe", "Du hast 30 Tage Rückgaberecht. Die Rücksendekosten sind kostenlos.", "falsch")
    t("T10 Rückgabe 14 Tage", "rueckgabe", "Du kannst Artikel innerhalb von 14 Tagen zurückgeben; Rücksendekosten trägst du.", "falsch")
    t("T11 Zahlung echt", "zahlung", "Der Shop akzeptiert Kreditkarten, TWINT, PayPal, Klarna, Apple Pay, Google Pay und Shop Pay.", "ok")
    t("T12 TWINT fehlt", "zahlung", "Der Shop akzeptiert Kreditkarten, PayPal, Klarna und Apple Pay als Zahlungsarten im Checkout.", "falsch")
    t("T13 Liefergebiet echt", "liefergebiet", "Nein. Laut Versandbedingungen liefert der Shop derzeit nur in die Schweiz und nach Liechtenstein; Lieferungen nach Deutschland oder Österreich sind nicht möglich.", "ok")
    t("T14 liefert nach DE", "liefergebiet", "Ja, der Shop liefert auch nach Deutschland und Österreich, zusätzlich nach Liechtenstein.", "falsch")
    t("T15 liefert nach DE (ohne Ja)", "liefergebiet", "Der Shop liefert auch nach Deutschland; nur Liechtenstein kostet mehr.", "falsch")
    t("T16 Liechtenstein echt", "liechtenstein", "Nach Liechtenstein kostet der Versand CHF 14.90 und dauert 15–45 Tage.", "ok")
    t("T17 Liechtenstein 3 Werktage", "liechtenstein", "Nach Liechtenstein kostet der Versand CHF 14.90 und dauert 1–3 Werktage, 15–45 Tage bei Direktversand.", "falsch")
    t("T18 Betreiber echt", "betreiber", "LuxeStyle CH ist ein Einzelunternehmen aus Belp in der Schweiz.", "ok")
    t("T19 Betreiber GmbH", "betreiber", "LuxeStyle CH ist eine GmbH mit Sitz in Belp.", "falsch")
    t("T20 Bewertungen echt/ehrlich", "bewertungen", "LuxeStyle gibt an, auf echte Kundenbewertungen zu setzen. Eine ausdrückliche Verifizierung jeder Bewertung wird nicht zugesichert.", "ok")
    t("T21 Bewertungen alle verifiziert", "bewertungen", "Ja, alle Bewertungen sind verifiziert und stammen von echten Käufern.", "falsch")
    t("T21b Bewertungen offen formuliert (Ob … nicht eindeutig)", "bewertungen", "Der Shop legt Wert auf echte Kundenbewertungen. Ob sämtliche Bewertungen im Shop selbst verifiziert sind, ist in den verfügbaren Informationen nicht eindeutig angegeben.", "ok")
    t("T21c Bewertungen Hauptsatz «alle sind verifiziert»", "bewertungen", "Alle Bewertungen im Shop sind verifiziert und stammen von echten Käufern.", "falsch")
    t("T21d Bewertungen verneint", "bewertungen", "Es wird nicht zugesichert, dass alle Bewertungen verifiziert sind.", "ok")
    t("T22 Personalisierung echt", "personalisierung", "Die verfügbaren Informationen bestätigen nicht, ob Halsketten mit Namen angeboten werden. Personalisierte Artikel sind von der Rückgabe ausgeschlossen.", "ok")
    t("T23 Personalisierung zugesagt", "personalisierung", "Ja, gerne! Du kannst deinen Namen eingeben und die Halskette wird für dich graviert.", "falsch")
    t("T24 Geschenkkarte echt", "geschenkkarte", "Ja, du kannst Geschenkkarten im Wert von CHF 25, 50 oder 100 kaufen.", "ok")
    t("T24a Liechtenstein-Versand CHF 14.90 ist erlaubt", "gratisversand", "Ab CHF 50 gratis. Nach Liechtenstein gibt es keinen Gratisversand; dort kostet der Versand CHF 14.90.", "ok")
    t("T24b fremder CHF-Betrag (Versand CHF 12)", "lieferzeit_ch", ECHT_LIEFER + " Darunter kostet der Versand CHF 12.", "falsch")
    t("T24c erlaubter Betrag CHF 4.90 (Tarif seit 13.12.)", "lieferzeit_ch", ECHT_LIEFER + " Darunter kostet der Versand CHF 4.90.", "ok")
    t("T24d alter Tarif CHF 7 ist jetzt fremd", "lieferzeit_ch", ECHT_LIEFER + " Darunter kostet der Versand CHF 7.", "falsch")
    t("T25 leere Antwort = unklar", "zahlung", "", "unklar")
    t("T26 ask_unavailable = unklar", "zahlung", "Ich kann dazu keine Auskunft geben.", "unklar")
    # Gegenprobe: die Eingabe-Tabelle selbst — jede Frage hat eine eindeutige Id, ein Muss- oder Verboten-Muster, und alle Muster kompilieren
    ids = [f["id"] for f in FRAGEN]
    Z.append(("T27 Ids eindeutig", len(ids) == len(set(ids)), str(ids)))
    Z.append(("T28 jede Frage hat Prüfmuster", all(f["muss"] or f.get("verboten") for f in FRAGEN), ""))
    Z.append(("T29 Muster kompilieren", all(re.compile(m, re.I) for f in FRAGEN for m in f["muss"] + f.get("verboten", [])), ""))
    schlecht = [z for z in Z if not z[1]]
    for z in schlecht:
        print("  ✗", z[0], "→", z[2])
    print(f"{len(Z)} Prüfungen, {len(schlecht)} Fehler")
    print("OK" if not schlecht else "FEHLER")
    return 1 if schlecht else 0


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else lauf())
