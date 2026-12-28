export const meta = {
  name: 'uhren-auswahl',
  description: 'Unverständliche Uhrenfarben («Gold Nudeln», «Gürtel», «Weiss X Weiss X G») am Bild benennen, unabhängig gegenlesen, hart prüfen (schreibt nur in den Arbeitsordner)',
  whenToUse: 'Wenn Uhren Auswahlwerte aus falsch übersetztem Lieferantenchinesisch tragen (Nudeln/Noodles/Surface = Zifferblatt, Gürtel/Belt = Armband, Haut = Leder, Nadel = Zeiger, G/Gramm = Schwarz). Vorher Stapel und Bildbogen bauen (dropship/auswahl-etiketten-2812/uhren_bau.py). args: {ordner: "/abs/pfad", nrs: [1,2,3,4], bogen: [13,13,11,11]}. Danach je Stapel ARBEIT=<Ordner> SCHARF=1 python3 automation/auswahl_englisch.py schreiben N.',
  phases: [{ title: 'Benennen' }, { title: 'Gegenlesen' }],
}
const A = (args && typeof args === 'object') ? args : {}
const V = String(A.ordner || ''), nrs = Array.isArray(A.nrs) ? A.nrs : [], B = Array.isArray(A.bogen) ? A.bogen : []
if (!V.startsWith('/') || !nrs.length || B.length !== nrs.length) return { fehler: 'args.ordner (absolut), args.nrs und args.bogen (Anzahl Bildbogen je Stapel) fehlen' }
const P = n => `ARBEIT=${V} python3 /home/user/aban-news-landing/automation/auswahl_englisch.py pruefen ${n}`
const bogen = n => B[nrs.indexOf(n)]
const FORM = n => `Es geht um Armbanduhren in einem Schweizer Onlineshop. Die Auswahlwerte stammen aus schlecht übersetztem Lieferantenchinesisch. Die Kundin soll im Auswahlfeld sofort verstehen, welche Uhr sie bekommt.
EINGABE
- ${V}/e_text_${n}.txt: je Zeile eine Uhr mit nr, Titel, Feldname, allen Werten, den unklaren Werten und dem Textanfang.
- ${V}/e_stapel_${n}.json: dieselben Daten vollständig (nr, id, titel, option, werte, verdacht, lieferant, text).
- Bildbogen ${V}/bogen_${n}_1.jpg bis ${V}/bogen_${n}_${bogen(n)}.jpg: mit dem Read-Werkzeug öffnen. Über jedem Bild steht blau die nr und rot der heutige Wert. Benenne nach dem BILD, nicht nach dem Wort.
WAS DIE WÖRTER BEDEUTEN: Nudeln, Noodles, Nood, Pasta, Mehl, Surface, Oberfläche, Fläche, Gesicht, Vorderseite, Disk, Teller, Platte, Boden = Zifferblatt. Gürtel, Belt, Band, Riemen, Strick, Streifen, Streak = Armband (meist Leder; «Netzgürtel/Mesh» = Milanaise-Armband, «Stahlgürtel/steel belt» = Stahlarmband). Haut = Leder. Schale, Hülle, Shell, Case, Kreis, Gefäss = Gehäuse (ABER «Shell weiss» kann Perlmutt sein: Bild ansehen). Nadel, Strick bei Zeigern = Zeiger. Dornschliesse nach einer Farbe = oft nur «mit Zeigern in …», Bild ansehen. G, Gramm, Gram, Ke = Schwarz. Room Gold, Rose, Rosa bei Metall = Roségold. Jian Jin, Between Gold, «Zwei Gold» = zweifarbig Silber-Gold. «A X B X C» = Armband × Gehäuse × Zifferblatt; «Weiss» bei Metallband und Metallgehäuse = Silber.
SO WIRD BENANNT (kurz, einheitlich innerhalb eines Feldes, höchstens 40 Zeichen, besser unter 32)
- Band und Gehäuse gleich, Zifferblatt anders: «Silber, Zifferblatt Blau». Alles gleich: «Schwarz». Zweifarbig: «Silber-Gold, Zifferblatt Weiss».
- Leder, Silikon, Nylon: «Silber, Lederband Braun» oder, wenn sich mehrere nur im Zifferblatt unterscheiden, «Zifferblatt Weiss, Lederband Braun». Unterscheiden sich zwei nur im Band: «Stahlarmband» / «Lederarmband».
- Unterscheiden sich nur die Zeiger: «Schwarz, blaue Zeiger». Mit Geschenkbox oder als Set: «…, mit Box», «…, 2 Stück».
- Modellcodes und laufende Nummern weg, wenn der Rest eindeutig ist; sonst «Modell 1», «Modell 2».
- Zahlen, die etwas bedeuten (mm, Stückzahl), bleiben. Fällt nur ein Code oder eine laufende Nummer weg, "zahl_ok": true beim Objekt setzen.
- Schon gute Werte dürfen bleiben. Passt ein guter Wert aber nicht zum Bild oder mischt das Feld zwei Schreibarten, gleiche das ganze Feld an (auch nicht als unklar markierte Werte darfst du ändern).
- Hat ein Wert kein eigenes Bild oder ist das Bild ohne Aussage, übersetze sinngemäss mit der Wortliste oben. Nichts erfinden: ohne Anhaltspunkt «Modell N» oder «Farbe N».
- Alle Werte eines Feldes verschieden. ss statt ß, Umlaute, Punkt als Dezimalzeichen, kein Englisch ausser Pink, Set, Mini, Retro und Ähnlichem.
AUSGABE ${V}/e_fertig_${n}.json: JSON-Liste mit EINEM Objekt je nr: {"nr": 1, "aendern": {"alter Wert exakt": "neuer Wert"}, "lassen": ["unklarer Wert, der nach Blick aufs Bild richtig ist"], "eigennamen": ["Milanaise"], "zahl_ok": true, "marke": "nur wenn nötig"}. Jeder Wert aus «unklar» steht am Ende in "aendern" oder in "lassen".
- "marke" NUR setzen, wenn auf Zifferblatt oder Ware der Name oder das Logo einer fremden bekannten Uhren- oder Modemarke zu lesen ist (Rolex, Omega, Patek Philippe, Audemars Piguet, Cartier, Casio, G-Shock, Hublot, Gucci …). Die Namen der chinesischen Hersteller (Curren, Crrju, Poedagar, Binbond, Nektom, Skmei, Olevs, Benyar, Megir …) sind in Ordnung.`
const FAELLE = { type: 'array', items: { type: 'object', properties: { nr: { type: 'integer' }, id: { type: 'string' }, was: { type: 'string' } }, required: ['nr', 'was'] } }
const T = { type: 'object', properties: { uhren: { type: 'integer' }, geaendert: { type: 'integer' }, sauber: { type: 'boolean' }, unsicher: { type: 'array', items: { type: 'string' } }, falscher_titel: FAELLE, marken: FAELLE }, required: ['uhren', 'geaendert', 'sauber', 'unsicher', 'falscher_titel', 'marken'] }
const G = { type: 'object', properties: { geprueft: { type: 'integer' }, sauber: { type: 'boolean' }, korrekturen: { type: 'array', items: { type: 'object', properties: { nr: { type: 'integer' }, original: { type: 'string' }, vorher: { type: 'string' }, nachher: { type: 'string' }, warum: { type: 'string' } }, required: ['nr', 'original', 'vorher', 'nachher'] } }, falscher_titel: FAELLE, marken: FAELLE }, required: ['geprueft', 'sauber', 'korrekturen', 'falscher_titel', 'marken'] }
const out = await pipeline(nrs,
  n => agent(`Du benennst Uhren-Ausführungen neu.
${FORM(n)}
ABLAUF: Öffne ALLE ${bogen(n)} Bildbogen nacheinander und schreibe nach jedem Bogen die Benennungen der darauf abgebildeten nr in eine Teildatei (${V}/teil_${n}_<bogen>.json). Eine Uhr kann über zwei Bogen laufen. Füge am Schluss alles per Python zusammen. Danach ${P(n)} und beheben, bis 0 Beanstandungen.
Ändere das Prüfprogramm und die Stapel nicht, schreibe nichts in den Shop und nichts ins Git.
Gib zurück: Anzahl Uhren, Anzahl geänderter Werte, ob die Prüfung sauber ist, höchstens 15 unsichere Werte, dazu die nr, deren TITEL nicht zur abgebildeten Ware passt (zum Beispiel keine Uhr, oder «Lederarmband», obwohl alle Bilder Stahl zeigen), und Markenfälle.`, { label: `benennen ${n}`, phase: 'Benennen', schema: T, effort: 'medium' }),
  (r, n) => r && agent(`Du bist der unabhängige Gegenleser. Eine andere Person hat Uhren-Ausführungen nach Bild neu benannt. Dein Auftrag: Fehler finden, nicht bestätigen.
${FORM(n)}
ABLAUF: Lies ${V}/e_fertig_${n}.json zusammen mit den Werten aus dem Stapel (je nr: Titel, alter Wert → neuer Wert). Öffne dann ALLE ${bogen(n)} Bildbogen selbst und vergleiche jede Benennung mit ihrem Bild. Achte auf: falsche Farbe von Zifferblatt, Gehäuse oder Band; Silber und Gold verwechselt; Roségold als Gold; Lederband statt Stahl; Zeigerfarbe als Zifferblatt; uneinheitliche Schreibweise im Feld; Werte in "lassen", die unverständlich sind; Werte, die ohne Bild geraten sind.
Korrigiere direkt in ${V}/e_fertig_${n}.json (per Python, gültiges JSON), danach ${P(n)}, bis 0 Beanstandungen. Sonst nichts ändern, nichts im Shop, nichts im Git.
Gib zurück: Anzahl geprüfter Uhren, ob sauber, deine Korrekturen, die nr mit falschem Titel und Markenfälle (jeweils nur, was du selbst auf dem Bild gesehen hast).`, { label: `gegenlesen ${n}`, phase: 'Gegenlesen', schema: G, effort: 'medium' }).then(g => ({ n, benenner: r, gegenleser: g })))
return out.filter(Boolean)
