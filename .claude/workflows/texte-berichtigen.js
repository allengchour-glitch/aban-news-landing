export const meta = {
  name: 'texte-berichtigen',
  description: 'Falsche Produkttitel und Texte anhand der Bilder und Datenblatt-Angaben berichtigen, je Paket ein Schreiber und ein Prüfer',
  whenToUse: 'Wenn eine Prüfung (Auswahl, Bilder, Lieferantendaten) falsche Titel oder Texte gefunden hat; Eingabe mit bau.py',
  phases: [{ title: 'Schreiben' }, { title: 'Prüfen' }],
}
// args: { ordner, pakete:[1,2,3,4], bilder:'/abs/alle_bilder.py' }
const O = args.ordner
const REGELN = `
Laden: LuxeStyle Schweiz (luxestyle.ch), Versand ab Lieferantenlager. Kundinnen lesen Deutsch. Ziel: Wer den Titel und die ersten zwei Sätze liest, weiss genau, was ankommt.

EINGABE je Artikel: id, titel, art, kopf_html (der Textteil, den du ersetzen darfst), fakten_html (Faktenblock, bleibt stehen), seo_titel, seo_text, auswahl (heutige Wahlfelder), varianten ([Name, Preis, Gewicht in g]), bilder, befunde (was eine Prüfung heute gefunden hat; die Befunde sind Hinweise, keine Beweise).

AUSGABE: Datei aus_N.jsonl, eine Zeile JSON je Artikel, der eine Änderung braucht:
{"id":"…","titel":"…"?, "kopf":"…"?, "punkte":["…"]?, "wissen":[["Stichwort","Satz"]]?, "seo_titel":"…"?, "seo_text":"…"?, "ersetzen":[["alter Text wörtlich aus dem HTML","neuer Text"]]?, "tabelle_weg":true?}
 · "kopf" = 1 bis 3 Sätze ohne <p>, ersetzt zusammen mit "punkte" und "wissen" den ganzen kopf_html. Lass "kopf" weg, wenn nur ein einzelner Satz falsch ist; dann genügt "ersetzen" (alter Text muss Zeichen für Zeichen im HTML stehen, auch schmale Leerzeichen).
 · "ersetzen" wirkt auf den GANZEN Text, auch auf den Faktenblock (falsche Zeile im Faktenblock: ganze <li>-Zeile ersetzen oder durch "" streichen).
 · Steht im alten Kopf eine Tabelle oder ein Bild, das bleiben soll: nur "ersetzen" benutzen. "tabelle_weg":true nur, wenn die Tabelle falsch oder nutzlos ist.
 · Artikel, bei denen Titel und Text stimmen: keine Zeile.

REGELN FÜR DEN TEXT
1. Nur schreiben, was Bilder, Auswahl, Gewicht oder Faktenblock zeigen. Nichts erfinden (kein Material, keine Norm, keine Wirkung, keine Zahl ohne Beleg). Im Zweifel weglassen.
2. Titel: nennt die Ware beim üblichen deutschen Namen, höchstens 70 Zeichen, keine Lieferantennummer, keine Werbewörter, keine fremde Marke ausser als Passform («für Tesla Model Y», «für iPhone»). Eigenschaften, die nur einzelne Ausführungen haben, gehören nicht in den Titel («8K», «mit Ösen»), ausser als Auswahl («mit Ösen, Stangendurchzug oder Schlaufen»).
3. Du-Form, kurze Sätze, Schweizer Rechtschreibung (ss statt ß), Masse mit × und Leerzeichen («45 × 45 cm»), Dezimalpunkt («2.5 cm»). Keine Floskeln: hochwertig, perfekt, stilvoll, Hingucker, sorgt für, ideal, Must-have, Nachhaltigkeitsversprechen.
4. "punkte": 3 bis 5 kurze, belegte Eigenschaften. "wissen": was die Kundin vor dem Kauf wissen muss, um nichts Falsches zu bestellen (Lieferumfang, was NICHT dabei ist, Passform, Mass, Alter, Sicherheit). Höchstens 4.
5. Keine Heil- oder Wirkversprechen (Schmerz, Fettabbau, Bleaching, Akne, «korrigiert»). Keine Altersempfehlung für Babys bei Kleinteilen. Steht auf der Ware oder Packung ein Mindestalter oder ein Sicherheitshinweis, gehört er in "wissen".
6. "seo_titel" höchstens 55 Zeichen (ohne «| LuxeStyle»), "seo_text" 110 bis 155 Zeichen, endet mit «Lieferung 10–20 Werktage, 30 Tage Rückgabe.»
7. Kein Wort über Lieferant, Import, CJ oder Prüfung. Keine Versand- oder Preisaussagen im Kopf.
8. Sieh dir zu jedem Artikel die Bilder an, bevor du schreibst: python3 ${args.bilder} ${O}/b_<name>.jpg 300 4 <id> [<id> …] (2 bis 4 Artikel je Aufruf), danach die Datei mit Read öffnen. Das Bild schlägt den Befund, der Befund schlägt den alten Text.

MASSNAHMEN, die über Text hinausgehen, gibst du unter "massnahmen" zurück (nicht selbst ausführen): fremde Marke oder Logo auf der Ware, gefährliche oder hier verbotene Ware, Ausführung mit falscher Ware, falsches oder fremdes Bild (mit Bildnummer), falscher Preis, offene Frage an das Datenblatt.
Nur lesen und Dateien in ${O}/ schreiben. Nichts im Laden ändern, nichts committen, keine Abfragen bei CJ.`
const SCHEMA = { type: 'object', properties: { artikel: { type: 'number' }, geaendert: { type: 'number' }, ohne: { type: 'array', items: { type: 'string' } }, massnahmen: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, art: { type: 'string' }, text: { type: 'string' } }, required: ['id', 'art', 'text'] } } }, required: ['artikel', 'geaendert', 'ohne', 'massnahmen'] }
const PROBE = p => `Am Ende: cd /home/user/aban-news-landing && python3 automation/texte_von_hand.py ${O}/aus_${p}.jsonl (Probelauf, schreibt nichts). Jede Zeile muss durchgehen; «0× gefunden» oder «Tabelle oder Bild im alten Kopf» beheben. Danach mit einem kleinen Python-Skript prüfen: kein «ß», seo_titel ≤ 55, seo_text 110–155 Zeichen, titel ≤ 70, keine Floskel aus Regel 3.`
const erg = await pipeline(
  args.pakete,
  p => agent(`Lies ${O}/ein_${p}.json (Liste von Artikeln) vollständig. Berichtige Titel und Text jedes Artikels, bei dem sie nicht stimmen.
${REGELN}
Schreibe ${O}/aus_${p}.jsonl. ${PROBE(p)}
Unter "ohne" nennst du die ids, bei denen nichts zu ändern war.`, { label: `schreiben:${p}`, phase: 'Schreiben', schema: SCHEMA }),
  (r, p) => agent(`Prüfe die Arbeit eines anderen: Eingabe ${O}/ein_${p}.json, Ergebnis ${O}/aus_${p}.jsonl. Sieh dir zu JEDEM Artikel selbst die Bilder an und versuche jede Aussage zu widerlegen: Ist es wirklich diese Ware? Steht eine Eigenschaft da, die weder Bild noch Auswahl noch Faktenblock zeigt? Fehlt etwas, das die Kundin vor dem Kauf wissen muss (Lieferumfang, Mass, Passform, Alter, Sicherheit)? Widerspricht der neue Kopf dem Faktenblock oder der Auswahl? Klingt es wie ein Mensch, der die Ware kennt? Hat der Schreiber einen Artikel übergangen, dessen Titel oder Text falsch ist?
${REGELN}
Berichtige Fehler direkt in ${O}/aus_${p}.jsonl (Zeilen ändern, ergänzen, streichen). ${PROBE(p)}
Unter "massnahmen" gibst du die bestätigten Massnahmen des Schreibers und deine eigenen zurück. Massnahmen des Schreibers: ${JSON.stringify(r && r.massnahmen || [])}`, { label: `prüfen:${p}`, phase: 'Prüfen', schema: SCHEMA }).then(v => ({ paket: p, schreiber: r, pruefer: v })),
)
return erg.filter(Boolean)