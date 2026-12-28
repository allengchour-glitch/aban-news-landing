export const meta = {
  name: 'massnahmen-umsetzen',
  description: 'Gemeldete Einzelfehler (Bilder, Farbnamen, Einordnung) am Bild prüfen und in Aufträge für die Shop-Werkzeuge umsetzen',
  phases: [{ title: 'Umsetzen', detail: 'je Paket ein Bearbeiter' }],
}
// args: {ordner, pakete:[1,2,..], bilder: Pfad zum Kontaktbogen-Skript}
const { ordner, pakete, bilder } = args
const ERGEBNIS = {
  type: 'object',
  properties: {
    artikel: { type: 'integer' }, auftraege: { type: 'integer' }, bilder_weg: { type: 'integer' }, umbenannt: { type: 'integer' }, bild_zugeordnet: { type: 'integer' },
    verworfen: { type: 'array', items: { type: 'string' }, description: 'Meldungen, die sich am Bild oder an den Daten nicht bestätigt haben: ID und Grund in einem Satz' },
    entscheid: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, art: { type: 'string' }, text: { type: 'string' } }, required: ['id', 'art', 'text'] }, description: 'Nur was die Sitzung selbst entscheiden muss: Verkaufsstopp (Recht, Sicherheit, fremde Marke auf der Ware), auffälliger Preis' },
  },
  required: ['artikel', 'auftraege', 'entscheid'],
}
const auftrag = n => `Du setzt gemeldete Fehler an Artikeln des Schweizer Onlineshops LuxeStyle in Aufträge für die Shop-Werkzeuge um. Du schreibst NICHTS in den Shop (nie SCHARF=1 setzen), nichts ins Repo und änderst keine Werkzeuge: Du erzeugst nur Dateien in ${ordner}, die Sitzung vollstreckt sie danach.

EINGABE: ${ordner}/ein_${n}.json (Liste von Artikeln mit heutigem Stand und den Meldungen zweier Prüfer; Doppeltes kommt vor). ${ordner}/tags.txt = Tags, die es im Shop gibt.
BILDER ANSEHEN: python3 ${bilder} AUS.jpg 260 8 ID macht einen Kontaktbogen aller Bilder eines Artikels, beschriftet mit Position und Bildnummer; mehrere IDs auf einmal gehen auch (grössere Kante = lesbarer). Lege Bögen nach ${ordner}/b_${n}_*.jpg und sieh sie mit Read an. Sieh JEDEN Artikel an, bei dem du Bilder entfernst, zuordnest oder Farben umbenennst; Bildnummern nie raten, Meldungen nennen oft nur die Position von heute früh und die kann sich verschoben haben.
LIVE LESEN (nur wenn nötig): in Python sys.path.insert(0,'/home/user/aban-news-landing/automation'); from kaufwille_zeile import gql — nur query, keine mutation.

AUSGABE, je Zeile ein JSON-Objekt (leere Dateien weglassen):
1. ${ordner}/aus_${n}.jsonl — Format von automation/massnahmen.py (Kopf der Datei lesen): umbenennen, bild_zu, tags_weg, tags_dazu, typ, google. Höchstens EINE Zeile je Artikel, immer mit "grund" (ein kurzer Satz).
2. ${ordner}/loeschen_${n}.jsonl — Format von automation/handentscheide.py: {"id","grund","bilder_weg":[Nummern],"erstes":Nummer} oder {"id","grund","weg":[Ausführungen]}. Läuft NACH Datei 1: Ein Bild, das heute an einer Ausführung hängt, darf nur weg, wenn du die Ausführung in Datei 1 mit bild_zu auf ein anderes Bild legst.
3. ${ordner}/text_${n}.jsonl — {"id","ersetzen":[["genauer Textteil im heutigen HTML","neuer Textteil"]]} (automation/texte_von_hand.py): nur wenn der Produkttext einen Wert wörtlich nennt, den du umbenennst, oder einen Hinweis trägt, der dadurch überflüssig wird. Der alte Teil muss im HTML genau einmal vorkommen.
4. ${ordner}/cj_${n}.jsonl — {"id","frage","rang"}: Fragen, die nur das Lieferanten-Datenblatt beantwortet. rang 1 = man könnte falsch bestellen oder es ist unsicher (Stecker, Stückzahl, Bezug oder Füllung, vertauschte Grössen), 2 = Grössentabelle, Lieferumfang, Material, 3 = Rest.
5. ${ordner}/preis_${n}.jsonl — {"id","ausfuehrung","text"}: Preise, die nicht zur Ware passen (teurer als die grössere, Einzelstück so teuer wie 30 Stück, vertauscht).

REGELN
- Prüfe jede Meldung am Bild oder an den Daten, bevor du sie umsetzt. Was nicht stimmt oder schon erledigt ist, verwirfst du.
- Bilder entfernen: Heil- und Wirkversprechen, fremde Marken- oder Shopnamen im Bild, Ware oder Farben, die man hier nicht wählen kann, falsche Masse, defekte Bilder, Bildschirmfotos, Schrift, die etwas anderes verspricht, chinesischer Text, exakte Doppel (es bleibt das Bild, das an einer Ausführung hängt). Ein englischer Werbesatz allein ist kein Grund, wenn das Bild sonst nützt. Es müssen mindestens drei gute Bilder bleiben, sonst nur das Schlimmste entfernen. Eine richtige Masstabelle bleibt.
- Hauptbild ("erstes"): zeigt wählbare Ware, sauber, ohne Schrift. Nur ändern, wenn das heutige falsch ist.
- bild_zu: Wenn keine oder nicht alle Ausführungen ein Bild haben und die Galerie die Farbe oder das Motiv eindeutig zeigt, zuordnen. Es geht um das, was die Kundin beim Antippen sieht: lieber kein Bild als ein falsches. Bei gleicher Farbe in mehreren Grössen genügt der Farbwert als Schlüssel.
- umbenennen: Farbe so nennen, wie das Bild sie zeigt («Himmelblau», das weiss mit beige ist, heisst «Weiss / Beige»). Muster 1 bis 8 nach Motiv oder Farbe. Feld heisst nach dem, was man wählt (Farbe, Grösse, Länge, Menge, Ausführung, Motiv). Deutsch, kurz (höchstens 40 Zeichen), Schweizer Schreibweise ohne ß, Dezimalpunkt, Leerzeichen vor Einheiten, erster Buchstabe gross. Kein Lieferantencode. Grössen und Masse nur ändern, wenn sie belegt falsch sind.
- typ und tags: nur klare Fehler. Neue Tags nur aus tags.txt. Artikel mit Kleinteilen oder Altersangabe ab 3 Jahren gehören nicht zu Baby-Tags. google.gender «unisex» nur, wenn die Ware wirklich beides ist; google.material nur mit Beleg, sonst "" (löscht das falsche Feld).
- Hersteller-Eigennamen ohne erkennbaren Nachbau sind kein Problem und kein Entscheid.
- Fragen und Texte auf Deutsch, einfache Sätze.

ZUM SCHLUSS selbst prüfen (alles Probeläufe, schreiben nichts): python3 /home/user/aban-news-landing/automation/massnahmen.py ${ordner}/aus_${n}.jsonl — kein «↷», sonst Zeile berichtigen. FAELLE=${ordner}/loeschen_${n}.jsonl python3 /home/user/aban-news-landing/automation/handentscheide.py — «halt» nur bei Bildern, die Datei 1 erst noch umhängt. python3 /home/user/aban-news-landing/automation/texte_von_hand.py ${ordner}/text_${n}.jsonl — kein «↷». Gib dann die verlangte Übersicht zurück.`
const R = await parallel(pakete.map(n => () => agent(auftrag(n), { label: `Paket ${n}`, phase: 'Umsetzen', schema: ERGEBNIS }).then(r => ({ paket: n, ...r }))))
return R.filter(Boolean)
