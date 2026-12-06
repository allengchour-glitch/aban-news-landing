#!/usr/bin/env python3
"""Erzeugt ki-helfer.html (Angebotsseite KI-Helfer) mit FAQ und passendem JSON-LD aus einer Quelle.
Aufruf: python3 automation/ki_helfer_seite.py   (schreibt ki-helfer.html neu)"""
import html
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FAQ = [
    ("Ausprobieren und Abo", [
        ("Wie funktioniert die Gratis-Testphase?", "Du wählst ein Paket und gibst ein Zahlungsmittel an. Die ersten 14 Tage kosten nichts. Kündigst du vor Ablauf im Kundenportal, wird nichts belastet. Sonst beginnt das Monatsabo automatisch."),
        ("Kann ich ohne Anmeldung testen?", "Ja. Oben auf dieser Seite kannst du alle vier Werkzeuge mit einer Beispielfirma ausprobieren, dreimal pro Tag, ohne Konto."),
        ("Wie kündige ich?", "Im Arbeitsplatz unter «Konto» auf «Abo verwalten». Dort kündigst du mit zwei Klicks auf das Ende der laufenden Periode. Kein Brief, keine Mail nötig."),
        ("Gibt es eine Mindestlaufzeit?", "Nein. Das Abo läuft monatlich und ist jederzeit auf das Ende des bezahlten Monats kündbar."),
        ("Kann ich das Paket wechseln?", "Ja, jederzeit im Kundenportal. Beim Wechsel wird anteilig abgerechnet."),
        ("Was passiert, wenn ich das Kontingent aufbrauche?", "Dann erscheint ein Hinweis. Das Kontingent setzt sich am Monatsersten zurück. Mit Pro hast du sechsmal mehr Entwürfe."),
    ]),
    ("Bezahlen und Rechnungen", [
        ("Wie bezahle ich?", "Über Stripe mit Kreditkarte, Debitkarte und weiteren Zahlarten, die Stripe für die Schweiz anbietet. Deine Kartendaten sehen wir nie."),
        ("Bekomme ich eine Rechnung?", "Ja. Stripe schickt dir nach jeder Zahlung automatisch eine Quittung per Mail. Alle Rechnungen findest du zusätzlich im Kundenportal zum Herunterladen."),
        ("Sind die Preise inklusive MWST?", "Die angegebenen Preise sind Endpreise in Schweizer Franken."),
        ("Wie ändere ich Zahlungsmittel oder Rechnungsadresse?", "Im Kundenportal unter «Abo verwalten». Das geht jederzeit selbst."),
    ]),
    ("Arbeiten mit dem Helfer", [
        ("Was kann der KI-Helfer?", "Er schreibt Entwürfe für Offerten aus Kundenanfragen, Antworten auf E-Mails, Antworten auf Online-Bewertungen und Social-Media-Beiträge. Immer im Stil und mit den Angaben deiner Firma."),
        ("Woher kennt er meine Preise und meinen Stil?", "Du füllst einmal dein Firmenprofil aus: Leistungen und Preise, Öffnungszeiten, Regeln, Ton und Grussformel. Daran hält sich jeder Entwurf."),
        ("Sendet der Helfer selbst Mails?", "Nein. Er erstellt nur Entwürfe. Du kopierst, prüfst und sendest selbst. So behältst du die volle Kontrolle."),
        ("Erfindet die KI Preise oder Termine?", "Sie ist angewiesen, nichts zu erfinden. Fehlt eine Angabe im Profil, setzt sie einen markierten Platzhalter wie [Preis prüfen]. Prüfe jeden Entwurf vor dem Versand, wie bei einer neuen Mitarbeiterin."),
        ("In welchen Sprachen schreibt er?", "Deutsch (Schweizer Schreibweise mit ss), Französisch, Italienisch und Englisch. Die Sprache stellst du im Profil ein."),
        ("Für welche Branchen eignet er sich?", "Für alle kleinen Firmen mit wiederkehrenden Anfragen: Handwerk, Coiffeur und Kosmetik, Praxen, Gastronomie, Treuhand, Reinigung, Garagen, Fitness und viele mehr."),
        ("Brauche ich technisches Wissen?", "Nein. Text einfügen, Werkzeug wählen, Entwurf kopieren. Es läuft im Browser auf Handy und Computer, ohne Installation."),
        ("Wo sehe ich frühere Entwürfe?", "Im Bereich «Verlauf». Standardmässig bleibt er nur in deinem Browser. Schaltest du «Verlauf auf allen meinen Geräten verfügbar machen» ein, speichern wir deine letzten 30 Entwürfe samt dem eingefügten Text auf unserem Server (Cloudflare). Beim Ausschalten, bei «Verlauf leeren» und bei «Alle Daten löschen» wird er dort sofort gelöscht."),
    ]),
    ("Zugang und Daten", [
        ("Wie melde ich mich an?", "Nach der Zahlung bekommst du einen persönlichen Zugangsschlüssel und einen Link zu deinem Arbeitsplatz. Speichere ihn als Lesezeichen. Ein Passwort brauchst du nicht."),
        ("Ich habe meinen Zugang verloren. Was tun?", "Auf «Zugang wiederherstellen» gibst du deine E-Mail und die Rechnungsnummer aus der Stripe-Quittung ein. Du erhältst sofort einen neuen Schlüssel, der alte wird ungültig. In der Testphase gibt es unter Umständen noch keine Quittung, bewahre den Schlüssel darum gut auf."),
        ("Wo werden meine Daten gespeichert?", "Dein Firmenprofil und der Zählerstand liegen verschlüsselt übertragen bei Cloudflare. Die Texte, die du eingibst, gehen zur Bearbeitung an einen KI-Anbieter. Wir speichern sie nicht, ausser du schaltest den Verlauf auf allen Geräten ein (siehe oben). Details stehen in der Datenschutz-Erklärung."),
        ("Darf ich Kundendaten eingeben?", "Gib nur ein, was für den Entwurf nötig ist. Lass Ausweisnummern, Gesundheitsdaten und Bankdaten weg. Du bist für die Texte verantwortlich, die du eingibst."),
        ("Wie lösche ich meine Daten?", "Im Arbeitsplatz unter «Konto» auf «Alle Daten löschen». Profil und Zugang werden sofort gelöscht. Das Abo kündigst du separat im Kundenportal."),
        ("Wer steht hinter dem Angebot?", "abannews.com, ein Schweizer Angebot für KI im Alltag. Fragen beantwortet diese Seite. Alles andere erledigst du selbst im Arbeitsplatz oder im Kundenportal."),
    ]),
]


def faq_html():
    out = []
    for gruppe, fragen in FAQ:
        out.append(f'<p class="kh-faq-gruppe">{html.escape(gruppe)}</p>')
        for q, a in fragen:
            out.append(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>")
    return "\n        ".join(out)


def faq_jsonld():
    return json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "de-CH",
                       "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                                      for _, fr in FAQ for q, a in fr]}, ensure_ascii=False)


PRODUKT = json.dumps({"@context": "https://schema.org", "@type": "Product", "name": "KI-Helfer für Kleinfirmen",
                      "description": "Entwürfe für Offerten, E-Mail-Antworten, Bewertungsantworten und Social-Media-Beiträge im Stil deiner Firma.",
                      "brand": {"@type": "Brand", "name": "aban news"},
                      "offers": [{"@type": "Offer", "name": "Starter", "price": "29.00", "priceCurrency": "CHF", "url": "https://abannews.com/ki-helfer.html#preise"},
                                 {"@type": "Offer", "name": "Pro", "price": "79.00", "priceCurrency": "CHF", "url": "https://abannews.com/ki-helfer.html#preise"}]},
                     ensure_ascii=False)

SEITE = """<!DOCTYPE html>
<html lang="de-CH">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>KI-Helfer für Kleinfirmen: Offerten und Antworten in Sekunden | aban news</title>
  <meta name="description" content="Der KI-Helfer schreibt Offerten, E-Mail-Antworten, Antworten auf Bewertungen und Social-Media-Beiträge im Stil deiner Firma. 14 Tage gratis, monatlich kündbar, ab CHF 29.">
  <meta name="theme-color" content="#4f46e5">
  <meta name="robots" content="index,follow">
  <link rel="canonical" href="https://abannews.com/ki-helfer.html">
  <meta property="og:title" content="KI-Helfer für Kleinfirmen">
  <meta property="og:description" content="Offerten, Antworten und Beiträge in Sekunden. 14 Tage gratis.">
  <meta property="og:image" content="https://abannews.com/og-image.png">
  <meta property="og:url" content="https://abannews.com/ki-helfer.html">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="de_CH">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/css/ki-helfer.css">
  <script type="application/ld+json">__FAQ__</script>
  <script type="application/ld+json">__PRODUKT__</script>
</head>
<body class="kh" data-seite="angebot">
  <header class="kh-top"><div class="kh-wrap">
    <a class="kh-logo" href="/ki-helfer.html"><b>K</b>KI-Helfer</a>
    <nav class="kh-nav" aria-label="Seitennavigation">
      <a class="kh-weg" href="#demo">Demo</a><a class="kh-weg" href="#preise">Preise</a><a class="kh-weg" href="#faq">FAQ</a>
      <a class="kh-btn klein sek" href="/ki-helfer-app.html">Anmelden</a>
    </nav>
  </div></header>
  <main>
    <section class="kh-hero"><div class="kh-wrap">
      <h1>Offerten und Antworten <span>in Sekunden</span>, im Stil deiner Firma.</h1>
      <p class="kh-lead">Der KI-Helfer für Schweizer Kleinfirmen schreibt Entwürfe für Offerten, E-Mails, Bewertungsantworten und Social-Media-Beiträge. Du prüfst, kopierst, fertig.</p>
      <div class="kh-cta"><a class="kh-btn" href="#preise">14 Tage gratis testen</a><a class="kh-btn sek" href="#demo">Sofort ausprobieren</a></div>
      <ul class="kh-punkte"><li>Ohne Installation</li><li>Monatlich kündbar</li><li>Schweizer Schreibweise</li><li>Du sendest selbst, nichts geht ungeprüft raus</li></ul>
    </div></section>

    <section class="kh-sek" id="demo"><div class="kh-wrap">
      <h2>Probier es jetzt aus</h2>
      <p class="kh-unter">Mit unserer Beispielfirma «Malerei Muster GmbH». Dreimal pro Tag gratis, ohne Konto.</p>
      <div class="kh-karte">
        <div class="kh-tabs" role="tablist" aria-label="Werkzeug wählen">
          <button type="button" class="kh-tab" role="tab" data-aufgabe="offerte">Anfrage → Offerte</button>
          <button type="button" class="kh-tab" role="tab" data-aufgabe="mail">E-Mail-Antwort</button>
          <button type="button" class="kh-tab" role="tab" data-aufgabe="bewertung">Bewertung beantworten</button>
          <button type="button" class="kh-tab" role="tab" data-aufgabe="social">Social Media</button>
        </div>
        <label for="demo-text"><span class="kh-feldname">Kundenanfrage einfügen</span></label>
        <textarea id="demo-text" maxlength="1500" placeholder="Text hier einfügen oder ein Beispiel wählen"></textarea>
        <div class="kh-beispiele"></div>
        <div class="kh-zeile"><button type="button" class="kh-btn kh-los">Entwurf schreiben</button><button type="button" class="kh-btn sek klein kh-kopieren" hidden>Kopieren</button></div>
        <p class="kh-meld" role="status"></p>
        <div class="kh-ausgabe leer" aria-live="polite">Hier erscheint dein Entwurf.</div>
      </div>
    </div></section>

    <section class="kh-sek"><div class="kh-wrap">
      <h2>Vier Werkzeuge für den Büroalltag</h2>
      <p class="kh-unter">Jedes kennt deine Leistungen, Preise, Öffnungszeiten und deinen Ton.</p>
      <div class="kh-raster">
        <div class="kh-karte"><span class="kh-ico">📄</span><h3>Anfrage → Offerte</h3><p>Aus einer Kundenanfrage wird eine saubere Offerte mit deinen Preisen. Fehlende Angaben werden markiert, nicht erfunden.</p></div>
        <div class="kh-karte"><span class="kh-ico">✉️</span><h3>E-Mail-Antworten</h3><p>Freundliche, kurze Antworten auf Fragen zu Öffnungszeiten, Ablauf und Leistungen.</p></div>
        <div class="kh-karte"><span class="kh-ico">⭐</span><h3>Bewertungen beantworten</h3><p>Passende Antworten auf Google-Bewertungen, auch auf Kritik, sachlich und lösungsorientiert.</p></div>
        <div class="kh-karte"><span class="kh-ico">📣</span><h3>Social-Media-Beiträge</h3><p>Drei Vorschläge pro Thema für Instagram, Facebook oder LinkedIn, ohne erfundene Aktionen.</p></div>
      </div>
    </div></section>

    <section class="kh-sek"><div class="kh-wrap">
      <h2>In drei Schritten startklar</h2>
      <div class="kh-schritte">
        <div class="kh-karte"><h3>Paket wählen</h3><p>14 Tage gratis, Zahlung sicher über Stripe. Du bekommst sofort deinen Zugang.</p></div>
        <div class="kh-karte"><h3>Firmenprofil ausfüllen</h3><p>Leistungen, Preise, Öffnungszeiten, Ton. Einmal, in etwa fünf Minuten.</p></div>
        <div class="kh-karte"><h3>Text einfügen, Entwurf kopieren</h3><p>Auf dem Handy oder am Computer. Abo, Rechnungen und Daten verwaltest du selbst.</p></div>
      </div>
    </div></section>

    <section class="kh-sek" id="preise"><div class="kh-wrap">
      <h2>Einfache Preise</h2>
      <p class="kh-unter">14 Tage gratis, danach monatlich. Jederzeit kündbar auf Ende Monat.</p>
      <div class="kh-preise">
        <div class="kh-karte kh-preis"><h3>Starter</h3><div class="kh-betrag">CHF 29 <small>/ Monat</small></div><p>Für den Einstieg.</p>
          <ul class="kh-liste"><li>Anfrage → Offerte</li><li>E-Mail-Antworten</li><li>100 Entwürfe pro Monat</li><li class="nein">Bewertungen</li><li class="nein">Social Media</li></ul>
          <a class="kh-btn sek" data-plan="starter" data-text="Starter 14 Tage gratis" aria-disabled="true">Lädt …</a></div>
        <div class="kh-karte kh-preis top"><span class="kh-band">Beliebt</span><h3>Pro</h3><div class="kh-betrag">CHF 79 <small>/ Monat</small></div><p>Für Betriebe mit vielen Anfragen.</p>
          <ul class="kh-liste"><li>Alle vier Werkzeuge</li><li>600 Entwürfe pro Monat</li><li>Bewertungen beantworten</li><li>Social-Media-Beiträge</li><li>Paketwechsel jederzeit</li></ul>
          <a class="kh-btn sek" data-plan="pro" data-text="Pro 14 Tage gratis" aria-disabled="true">Lädt …</a></div>
      </div>
      <p class="kh-hinweis">Schon Kunde? <a href="/ki-helfer-app.html">Zum Arbeitsplatz</a> · <a href="/ki-helfer-zugang.html">Zugang wiederherstellen</a></p>
    </div></section>

    <section class="kh-sek" id="faq"><div class="kh-wrap">
      <h2>Häufige Fragen</h2>
      <p class="kh-unter">Alles, was du wissen musst. Abo, Rechnungen und Daten erledigst du selbst, ohne Mail.</p>
      <div class="kh-faq">
        __FAQHTML__
      </div>
    </div></section>

    <section class="kh-sek" id="bedingungen"><div class="kh-wrap kh-prose">
      <h2>Bedingungen in Kürze</h2>
      <ul>
        <li>Abo mit monatlicher Zahlung, 14 Tage Testphase, kündbar auf das Ende der bezahlten Periode, keine Rückerstattung angebrochener Monate.</li>
        <li>Der Helfer erstellt Entwürfe. Du prüfst sie vor dem Versand und bist für Inhalt und Versand verantwortlich.</li>
        <li>Faire Nutzung im Rahmen des Monatskontingents. Missbrauch (Spam, unzulässige Inhalte) führt zur Sperre.</li>
        <li>Es gelten die <a href="/agb.html">AGB</a> und die <a href="/ki-helfer-datenschutz.html">Datenschutz-Erklärung zum KI-Helfer</a>.</li>
      </ul>
    </div></section>
  </main>
  <footer class="kh-fuss"><div class="kh-wrap">
    <span>KI-Helfer für Kleinfirmen · ein Angebot von abannews.com</span>
    <span><a href="/ki-helfer-app.html">Arbeitsplatz</a> · <a href="/ki-helfer-zugang.html">Zugang wiederherstellen</a> · <a href="/ki-helfer-datenschutz.html">Datenschutz</a> · <a href="/">abannews.com</a></span>
  </div></footer>
  <script src="/js/ki-helfer.js" defer></script>
</body>
</html>
"""

if __name__ == "__main__":
    out = (SEITE.replace("__FAQ__", faq_jsonld()).replace("__PRODUKT__", PRODUKT).replace("__FAQHTML__", faq_html()))
    (REPO / "ki-helfer.html").write_text(out, encoding="utf-8")
    print("ki-helfer.html geschrieben,", sum(len(f) for _, f in FAQ), "Fragen")
