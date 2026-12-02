#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""geschenkkarte_seite_0312.py — Geschenkkarte wahr und auffindbar machen (02.12.2026, Betreiber «mache alles was du gratis kannst für kunden suchen»;
Plan Workflow wf_6933c6ed-b87 + Skeptiker, Punkt GK-PAKET; Volltext dropship/gratis-kunden-0312/PLAN-skeptiker.json).

BEFUND (GEMESSEN 02.12.2026): Die veröffentlichte Seite /pages/last-minute-geschenkideen-2026 versprach «SOFORT» und «Lieferung meist in 2–3 Werktagen» für Paketware und
bot als Punkt 10 einen «Adventskalender (für Dezember)» an — alle drei Adventskalender-Produkte sind DRAFT (seit 30.11. nicht mehr verkäuflich). Das ist eine unwahre
Zusage (UWG Art. 3 Abs. 1 lit. b) und muss weg, auch ohne Kundengewinn. Die einzige Ware, die SOFORT kommt, ist die digitale Geschenkkarte (Produkt luxestyle-gutschein,
CHF 25/50/100, per E-Mail, verfällt nicht — AGB-Abschnitt «Geschenkkarten»). Eine eigene Erklärseite für sie gab es nicht.
GEPRÜFT ohne Zahlung (Storefront-cartCreate): WELCOME10 und FREUND5 rabattieren die Geschenkkarte NICHT (applicable=false) → der Satz «Mit Code WELCOME10 sparst du 10 %» gilt nur für Artikel.

  python3 automation/geschenkkarte_seite_0312.py              # Trockenlauf (Anker zählen, nichts schreiben)
  SCHARF=1 python3 automation/geschenkkarte_seite_0312.py     # alte Texte nach dropship/geschenkkarte-0312/, Seite anlegen + veröffentlichen, 5 Ersetzungen, zurücklesen
  SCHARF=1 python3 automation/geschenkkarte_seite_0312.py --zurueck   # Seite unveröffentlicht, die zwei Bestandsseiten aus der Sicherung
  python3 automation/geschenkkarte_seite_0312.py --pruefen    # eine Zeile «GESCHENKKARTE: …» (nur lesen)
  python3 automation/geschenkkarte_seite_0312.py --selbsttest

FAIL-CLOSED: ein alter Text muss genau einmal vorkommen (oder der neue steht schon); sonst wird nichts geschrieben.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
ORDNER = os.path.join(REPO, "dropship", "geschenkkarte-0312")

HANDLE = "geschenkkarte-schweiz"
TITEL = "Geschenkkarte & Geschenkgutschein Schweiz – sofort per E-Mail"
SEO_TITEL = "Geschenkkarte Schweiz – sofort per E-Mail | LuxeStyle"
SEO_TEXT = "Digitale Geschenkkarte (Geschenkgutschein) über CHF 25, 50 oder 100: sofort oder am Wunschdatum per E-Mail, ohne Versandkosten, verfällt nicht."
KARTE = "/products/luxestyle-gutschein"

BODY = (
    "<p><strong>Es eilt?</strong> Die digitale LuxeStyle Geschenkkarte (Geschenkgutschein) kommt per E-Mail – sofort nach dem Kauf oder an einem Datum deiner Wahl. "
    "Ohne Paket, ohne Versandkosten.</p>"
    f"<p><a href='{KARTE}'><strong>Geschenkkarte wählen: CHF 25, CHF 50 oder CHF 100</strong></a></p>"
    "<h2>So funktioniert die Geschenkkarte</h2>"
    "<ol><li>Betrag wählen: CHF 25, CHF 50 oder CHF 100.</li>"
    "<li>E-Mail-Adresse der beschenkten Person eintragen (oder deine eigene). Auf Wunsch mit persönlicher Nachricht und Wunschdatum.</li>"
    "<li>Bezahlen mit den Zahlarten, die in der Kasse angeboten werden.</li>"
    "<li>Der Gutscheincode kommt per E-Mail. Man gibt ihn beim Bezahlen auf luxestyle.ch ein.</li></ol>"
    "<h2>Gut zu wissen</h2>"
    "<ul><li>Zustellung per E-Mail, sofort oder am gewählten Datum – kein Paketversand, keine Versandkosten.</li>"
    "<li>Einlösbar auf luxestyle.ch für alle Artikel, auch in mehreren Einkäufen. Ein Restbetrag bleibt auf der Karte.</li>"
    "<li>Geschenkkarten verfallen nicht.</li>"
    "<li>Keine Barauszahlung oder Rückerstattung des Guthabens, ausser das Gesetz schreibt sie vor (<a href='/policies/terms-of-service'>AGB</a>, Abschnitt «Geschenkkarten»).</li>"
    "<li>Rabatt-Codes gelten für Artikel, nicht für Geschenkkarten.</li>"
    "<li>Die Artikel, die man mit der Karte kauft, haben ihre eigene Lieferzeit: Direktversand 10 bis 20 Werktage, Ware ab Schweizer Lager meist schneller. "
    "Das Lieferdatum steht beim Artikel und in der Kasse.</li></ul>"
    "<h2>Häufige Fragen zur Geschenkkarte</h2>"
    "<h3>Kommt die Geschenkkarte noch vor Weihnachten an?</h3>"
    "<p>Die Karte selbst ja: Sie kommt per E-Mail, sofort nach dem Kauf oder an dem Datum, das du wählst. Bestellte Ware dagegen braucht im Direktversand 10 bis 20 Werktage "
    "und kommt für Weihnachten nicht mehr sicher an. Darum ist die Karte die Lösung, wenn es knapp wird.</p>"
    "<h3>Wie verschenke ich die Geschenkkarte?</h3>"
    "<p>Trage beim Kauf die E-Mail-Adresse der beschenkten Person ein, ergänze auf Wunsch eine Nachricht und ein Wunschdatum. Die E-Mail mit dem Code geht dann an sie.</p>"
    "<h3>Wie löse ich den Gutscheincode ein?</h3>"
    "<p>Gib den Code beim Bezahlen auf luxestyle.ch ein. Das Guthaben gilt für mehrere Einkäufe, ein Restbetrag bleibt auf der Karte.</p>"
    "<h3>Gibt es die Karte auch aus Papier?</h3>"
    "<p>Nein. Die Karte ist digital und wird per E-Mail zugestellt, es gibt keinen Paketversand.</p>"
    "<h3>Was, wenn ich den Code verliere?</h3>"
    "<p>Melde dich bei info@luxestyle.ch. Wir sperren den Code und stellen bei Nachweis einen neuen aus (<a href='/policies/terms-of-service'>AGB</a>).</p>"
    "<h2>Mehr Ideen</h2>"
    "<ul><li><a href='/pages/last-minute-geschenkideen-2026'>10 Last-Minute-Geschenkideen 2026</a></li>"
    "<li><a href='/collections/%F0%9F%8E%81-geschenke-bis-chf-30'>Geschenkideen bis CHF 30</a></li>"
    "<li><a href='/collections/blitzversand-schweiz'>Ware ab Schweizer Lager</a></li></ul>"
)

ERSETZUNGEN = {
    "last-minute-geschenkideen-2026": (
        ("<p><em>Lesezeit: 4 Min · Du brauchst SOFORT ein Geschenk?</em></p>",
         "<p><em>Lesezeit: 4 Min · Du brauchst SOFORT ein Geschenk? Sofort geht nur die <a href='/products/luxestyle-gutschein'>digitale Geschenkkarte</a> "
         "(kommt per E-Mail, <a href='/pages/geschenkkarte-schweiz'>so funktioniert’s</a>). Pakete brauchen Zeit: Direktversand 10 bis 20 Werktage, Ware ab Schweizer Lager "
         "meist schneller – das Lieferdatum steht beim Artikel und in der Kasse.</em></p>"),
        ('<p>Lieferung meist in 2–3 Werktagen – die schnellste Möglichkeit, wenn es eilt. <a href="/collections/blitzversand-schweiz">Zum Schweizer Lager</a></p>',
         '<p>Das Lieferdatum steht beim Artikel und in der Kasse – unter den Paketartikeln die schnellste Möglichkeit, aber nicht für jeden Artikel und nicht garantiert '
         'vor dem 24. Dezember. <a href="/collections/blitzversand-schweiz">Zum Schweizer Lager</a></p>'),
        ('<p>Tasse, Shirt oder Kissen mit eigenem Motiv – <a href="/pages/selbst-gestalten">im Gestalten-Editor</a> in wenigen Minuten gemacht.</p>',
         '<p>Tasse, Shirt oder Kissen mit eigenem Motiv – <a href="/pages/selbst-gestalten">im Gestalten-Editor</a> in wenigen Minuten gestaltet. '
         'Herstellung und Lieferung brauchen Zeit: Das Lieferdatum steht in der Kasse.</p>'),
        ("<h2>10. 🎄 Adventskalender (für Dezember)</h2><p>24 Beauty-Überraschungen.</p>",
         "<h2>10. Geschenkkarte – kommt sofort</h2><p>Digitale Geschenkkarte über CHF 25, 50 oder 100, per E-Mail – sofort oder am Wunschdatum, ohne Versandkosten. "
         "<a href='/products/luxestyle-gutschein'>Zur Geschenkkarte</a> · <a href='/pages/geschenkkarte-schweiz'>So funktioniert’s</a></p>"),
        ("<p>Mit Code <code>WELCOME10</code> sparst du 10% – auch bei Last-Minute-Geschenken!</p>",
         "<p>Mit Code <code>WELCOME10</code> sparst du 10% auf Artikel (nicht auf Geschenkkarten) – auch bei Last-Minute-Geschenken!</p>"),
    ),
    "weihnachtsgeschenke-last-minute": (
        ('<li>🎁 <a href="/products/luxestyle-gutschein">Geschenkkarte</a> – kommt sofort per E-Mail</li>',
         '<li>🎁 <a href="/products/luxestyle-gutschein">Geschenkkarte</a> – kommt sofort per E-Mail (<a href="/pages/geschenkkarte-schweiz">so funktioniert’s</a>)</li>'),
    ),
}

Q_SEITE = ('query($q:String!){pages(first:1,query:$q){nodes{id handle title isPublished body '
           'm1:metafield(namespace:"global",key:"title_tag"){value} m2:metafield(namespace:"global",key:"description_tag"){value}}}}')
M_NEU = ('mutation($p:PageCreateInput!){pageCreate(page:$p){page{id handle isPublished} userErrors{field code message}}}')
M_UPD = ('mutation($id:ID!,$p:PageUpdateInput!){pageUpdate(id:$id,page:$p){page{id isPublished} userErrors{field code message}}}')


def norm(t):
    """Vergleichsform: Shopify setzt beim Speichern Anführungszeichen in Attributen auf «"» und Zeilenumbrüche zwischen Tags — der Sinn bleibt."""
    import re
    return re.sub(r">\s+<", "><", re.sub(r"\s+", " ", t.replace("'", '"'))).strip()


def ersetzen(body, paare, zurueck=False):
    """(neuer Text, Status): «neu», «schon», «anker» — je Paar muss der alte Text genau 1× vorkommen (oder der neue steht schon, in Vergleichsform)."""
    t, st = body, []
    for alt, neu in paare:
        a, n = (neu, alt) if zurueck else (alt, neu)
        if norm(n) in norm(t) and norm(a) not in norm(t):
            st.append("schon")
        elif t.count(a) == 1:
            t = t.replace(a, n, 1)
            st.append("neu")
        else:
            st.append("anker")
    return t, ("anker" if "anker" in st else ("schon" if all(x == "schon" for x in st) else "neu"))


def seite(gql, handle):
    r = gql(Q_SEITE, {"q": f"handle:{handle}"})["pages"]["nodes"]
    return r[0] if r else None


def selbsttest():
    f = []
    for h, paare in ERSETZUNGEN.items():
        body = "<p>x</p>" + "".join(a for a, _ in paare) + "<p>y</p>"
        n1, st = ersetzen(body, paare)
        if st != "neu" or any(a in n1 for a, _ in paare):
            f.append(f"{h}: {st}")
        if ersetzen(n1, paare)[1] != "schon":
            f.append(f"{h}: nicht idempotent")
        n1s = n1.replace("'", '"').replace("<p>", "\n<p>")          # so speichert Shopify (Anführungszeichen, Umbrüche)
        if ersetzen(n1s, paare)[1] != "schon":
            f.append(f"{h}: nicht idempotent nach Shopify-Normalisierung")
        if ersetzen(n1, paare, zurueck=True)[0] != body:
            f.append(f"{h}: Rückweg ergibt nicht den Ausgangstext")
        if ersetzen(body + paare[0][0], paare)[1] != "anker":
            f.append(f"{h}: doppelter Anker nicht erkannt")
    verboten = ("2–3 Werktage", "Adventskalender", "Klarna", "TWINT", "200 Zeichen")
    for w in verboten:
        if w in BODY:
            f.append(f"Seitentext enthält «{w}» (unbelegt/falsch)")
    if len(SEO_TITEL) > 60 or len(SEO_TEXT) > 160:
        f.append("SEO-Längen")
    if f:
        print("SELBSTTEST FEHLER:", *f, sep="\n  ")
        return 1
    print("Selbsttest OK")
    return 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    zurueck = "--zurueck" in sys.argv
    neu_seite = seite(gql, HANDLE)
    bestand = {h: seite(gql, h) for h in ERSETZUNGEN}
    fehlt = [h for h, p in bestand.items() if p is None]
    if fehlt:
        print(f"GESCHENKKARTE: Bestandsseite(n) fehlen: {fehlt}")
        return 2
    if "--pruefen" in sys.argv:
        schlecht = [h for h, p in bestand.items() if "2–3 Werktage" in p["body"] or "Adventskalender" in p["body"]]
        print("GESCHENKKARTE: " + ("✓ Erklärseite live, keine «2–3 Werktage»/Adventskalender-Zusage auf den Last-Minute-Seiten" if neu_seite and neu_seite["isPublished"] and not schlecht
                                   else f"⚠️ Erklärseite {'fehlt' if not neu_seite else ('unveröffentlicht' if not neu_seite['isPublished'] else 'ok')}; Zusagen noch da: {schlecht}"))
        return 0
    plan = {h: ersetzen(p["body"], ERSETZUNGEN[h], zurueck) for h, p in bestand.items()}
    for h, (_, st) in plan.items():
        print(f"  {h}: {st}")
    print(f"  {HANDLE}: {'steht schon (veröffentlicht ' + str(neu_seite['isPublished']) + ')' if neu_seite else 'neu'}")
    if any(st == "anker" for _, st in plan.values()):
        print("GESCHENKKARTE: nichts geschrieben — ein Text kommt nicht genau einmal vor")
        return 2
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt" + (" (zurück)" if zurueck else ""))
        return 0
    os.makedirs(ORDNER, exist_ok=True)
    print(f"START {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} geschenkkarte_seite_0312", flush=True)
    if zurueck:
        if neu_seite and neu_seite["isPublished"]:
            gql(M_UPD, {"id": neu_seite["id"], "p": {"isPublished": False}})
            print("  Erklärseite unveröffentlicht")
    else:
        for h, p in bestand.items():
            pf = os.path.join(ORDNER, f"vorher-{h}.html")
            if not os.path.exists(pf):
                open(pf, "w", encoding="utf-8").write(p["body"])
        if not neu_seite:
            r = gql(M_NEU, {"p": {"title": TITEL, "handle": HANDLE, "body": BODY, "isPublished": True,
                                  "metafields": [{"namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": SEO_TITEL},
                                                 {"namespace": "global", "key": "description_tag", "type": "single_line_text_field", "value": SEO_TEXT}]}})["pageCreate"]
            if r["userErrors"]:
                print("GESCHENKKARTE: userErrors", r["userErrors"])
                return 3
            print("  Erklärseite angelegt", r["page"]["id"])
    for h, (neu, st) in plan.items():
        if st == "schon":
            continue
        r = gql(M_UPD, {"id": bestand[h]["id"], "p": {"body": neu}})["pageUpdate"]
        if r["userErrors"]:
            print(f"GESCHENKKARTE: {h}: userErrors", r["userErrors"])
            return 3
        print(f"  {h}: geschrieben")
    ok = True
    for h, paare in ERSETZUNGEN.items():
        b = norm(seite(gql, h)["body"])
        ok &= all((norm(a) not in b) if not zurueck else (norm(a) in b) for a, _ in paare) and all((norm(n) in b) if not zurueck else True for _, n in paare)
    n2 = seite(gql, HANDLE)
    ok &= bool(n2) and (n2["isPublished"] != zurueck) and (zurueck or norm(n2["body"]) == norm(BODY))
    print(f"GESCHENKKARTE: {'✓ geschrieben und zurückgelesen' if ok else '✗ Rücklesen weicht ab — Sicherung dropship/geschenkkarte-0312/'}")
    print(f"FERTIG rc={0 if ok else 3} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
