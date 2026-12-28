export const meta = {
  name: 'titel-text-schreiben',
  description: 'Titel und kurzen Produkttext neu schreiben, wo der Titel-Bild-Abgleich einen Fehler fand (Karten + Bildbögen, 150 Artikel je Schreiber)',
  whenToUse: 'Nach titel-bild-abgleich: Pakete mit automation/titel_text_paket.py bauen, Ergebnis mit automation/titel_text_sammeln.py prüfen und mit texte_von_hand.py schreiben',
  phases: [{ title: 'Schreiben' }],
}
// args: { ordner:'/abs/tt1', pakete:[1,2,…] }  → liest ORDNER/ein_p.jsonl + b_p_n.jpg, schreibt ORDNER/aus_p.jsonl
const O = args.ordner
const SCHEMA = {
  type: 'object',
  properties: {
    paket: { type: 'integer' }, artikel: { type: 'integer' }, geschrieben: { type: 'integer' }, gelassen: { type: 'integer' }, verboten: { type: 'integer' }, bild: { type: 'integer' },
    klassen: { type: 'array', items: { type: 'string' }, description: 'Fehlerklassen, die eine Regel verdienen (ein Satz mit zwei IDs)' },
  },
  required: ['paket', 'artikel', 'geschrieben', 'gelassen', 'verboten', 'bild', 'klassen'],
}
const auftrag = p => `Du schreibst Produkttitel und kurze Produkttexte für den Schweizer Onlineshop LuxeStyle (luxestyle.ch). Die alten Titel und Texte hat eine Maschine aus schlechten englischen Lieferantennamen erzeugt; eine Prüfung hat bei diesen Artikeln einen Fehler im Titel gefunden. Der alte TEXT beruht auf dem falschen Titel und ist oft genauso falsch. Dein Ziel: Wer Titel und die ersten zwei Sätze liest, weiss genau, was ankommt, und findet den Artikel bei Google unter dem Wort, das Leute hier wirklich eintippen.

EINGABE: ${O}/ein_${p}.jsonl, je Zeile ein Artikel: nr, id, titel (heute), vorschlag (neuer Titel aus der Prüfung, nur nach dem Hauptbild gemacht), befund, gruppe, auswahl (Wahlfelder mit Werten), text (alter Text ohne HTML), fakten (Faktenblock aus dem Datenblatt, bleibt auf der Seite stehen), gramm (Gewicht mit Verpackung), tabelle (im alten Text steht eine Tabelle oder ein Bild).
BILDER: ${O}/b_${p}_1.jpg, b_${p}_2.jpg … je 36 Artikel, 3 Artikel nebeneinander, je Artikel 4 Bilder in einem grauen Rahmen (links das Hauptbild mit der gelben nr, dann Bilder anderer Ausführungen). Artikel 1–36 stehen auf Bogen 1, 37–72 auf Bogen 2 und so weiter.
Arbeite Bogen für Bogen: 36 Karten lesen (Zeilenbereich der jsonl), Bogen mit Read ansehen, 36 Ergebnisse schreiben. Ist ein Bild zu klein, um sicher zu sein, schneide den Artikel mit Python/PIL aus und vergrössere ihn (Feld 4 × 160 px breit, 166 px hoch, 8 px Abstand).

AUSGABE: ${O}/aus_${p}.jsonl, je Artikel eine Zeile JSON, Artikel in der Reihenfolge der nr, nach jedem Bogen anhängen:
{"id":"…","titel":"…","kopf":"…","punkte":["…","…","…"],"seo_text":"…"} dazu nur wenn nötig "seo_titel" (Pflicht, wenn der Titel über 55 Zeichen hat; höchstens 55), "wissen":[["Stichwort","Satz"]] (höchstens 2: was die Kundin wissen muss, um nichts Falsches zu bestellen, z. B. was NICHT dabei ist), "hauptbild":2|3|4 (nur wenn Bild 1 nichts taugt: Textbild, Masstabelle, Stoffausschnitt, und ein anderes die Ware klar zeigt).
Statt Text: {"id":"…","lassen":true}, wenn der heutige Titel UND Text stimmen und gutes Deutsch sind; {"id":"…","verboten":"Grund"}, wenn die Ware nicht in den Laden gehört (Messer, Beil, Cutter oder Waffe, auch als Teil eines Sets; Name, Logo oder Muster einer bekannten fremden Marke auf der Ware; bekannte Film-, Spiel- oder Comicfigur; Erotik; Rauch- und Drogenzubehör; Medizinprodukt, Spritze, Heilversprechen auf der Packung; gefährliche Babyware).

REGELN
1. Nur schreiben, was Bilder, Auswahl, Fakten oder Gewicht belegen. Nichts erfinden: kein Material, kein Mass, keine Leistung, keine Funktion, keine Norm, keine Wirkung. Zahlen aus dem alten Titel oder Text nur übernehmen, wenn Bilder, Auswahl oder Fakten ihnen nicht widersprechen. Im Zweifel weglassen.
2. TITEL: 25 bis 60 Zeichen, beginnt mit der Ware beim üblichen deutschen Namen (das Wort, das man bei Google eingibt), dann ein bis zwei Merkmale, die für ALLE Ausführungen gelten. Zeigen die Bilder verschiedene Motive oder Muster, gehört kein einzelnes Motiv in den Titel («in 6 Motiven»). Zielgruppe nennen, wenn sie klar ist (Damen, Herren, Kinder, Hunde, Katzen). Passform behalten («für iPhone 15», «18 mm»). Keine Farbe, keine Lieferantennummer, keine fremde Marke, keine Werbewörter (elegant, stilvoll, edel, hochwertig, perfekt, modern, trendig, praktisch, multifunktional), kein Gedankenstrich, höchstens ein Komma. Der Vorschlag ist meist gut; verbessere ihn, wenn die anderen Bilder oder die Auswahl etwas anderes zeigen. Zwei Artikel im Paket dürfen nicht denselben Titel tragen: nenne das Merkmal, das sie unterscheidet.
3. KOPF: 1 bis 3 kurze Sätze in Du-Form: was es ist, wofür, was man wählt (Farbe, Grösse, Motiv). PUNKTE: 3 bis 5 kurze, sichtbare oder belegte Eigenschaften, keine Wiederholung des Kopfs. Konkrete Wörter statt Lob. Verboten sind: hochwertig, perfekt, ideal, stilvoll, elegant, Hingucker, sorgt für, unverzichtbar, zuverlässig, langlebig, Must-have, «Ob … oder …», Gedankenstriche.
4. Schweizer Rechtschreibung (ss, nie ß), echte Umlaute, Masse mit × und Leerzeichen («45 × 45 cm»), Dezimalpunkt («2.5 cm»), Anführungszeichen « ».
5. Keine Heil- oder Wirkversprechen, keine Altersempfehlung bei Kleinteilen, keine Preise, keine Lieferzeit im Kopf, kein Wort über Lieferant, Datenblatt oder Prüfung.
6. SEO_TEXT: 110 bis 155 Zeichen, beginnt mit der Ware und endet mit «Lieferung 10–20 Werktage, 30 Tage Rückgabe.»
Nichts im Shop ändern, nichts ins Repo, keine Abfragen bei CJ, keine anderen Dateien.

ZUM SCHLUSS: python3 /home/user/aban-news-landing/automation/titel_text_sammeln.py --paket ${O} ${p} — das Skript nennt jede Zeile, die eine Regel bricht (Länge, ß, Floskel, doppelter Titel, fehlender Artikel). Behebe alles, bis es «sauber» sagt. Danach 12 Artikel aus verschiedenen Bögen noch einmal am vergrösserten Bild prüfen: Stimmt jede Aussage? Fehler berichtigen.`
const R = await parallel(args.pakete.map(p => () => agent(auftrag(p), { label: `Paket ${p}`, phase: 'Schreiben', schema: SCHEMA })))
return R.filter(Boolean)
