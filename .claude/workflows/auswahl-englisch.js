export const meta = {
  name: 'auswahl-englisch',
  description: 'Englische Reste in Auswahlwerten ins Deutsche bringen, unabhängig gegenlesen, hart prüfen (schreibt nur in den Arbeitsordner)',
  whenToUse: 'Wenn `python3 automation/auswahl_englisch.py` mehr als ein paar Dutzend Artikel meldet. Vorher Stapel bauen: ARBEIT=<Ordner> python3 automation/auswahl_englisch.py stapel 440. args: {ordner: "/abs/pfad", nrs: [1,2,3]} — höchstens 4 Stapel je Lauf. Danach je Stapel «schreiben N».',
  phases: [{ title: 'Übersetzen' }, { title: 'Gegenlesen' }],
}
const A = (args && typeof args === 'object') ? args : {}
const V = String(A.ordner || ''), nrs = Array.isArray(A.nrs) ? A.nrs : []
if (!V.startsWith('/') || !nrs.length) return { fehler: 'args.ordner (absolut) und args.nrs (Liste) fehlen' }
const R = '/home/user/aban-news-landing/dropship/auswahl-etiketten-2812/REGELN.md'
const P = n => `ARBEIT=${V} python3 /home/user/aban-news-landing/automation/auswahl_englisch.py pruefen ${n}`
const FORM = n => `Eingabe ${V}/e_text_${n}.txt, eine Zeile je Auswahlfeld: «nr | Titel | Name des Feldes | daneben: andere Werte des Feldes als Beispiel | ÄNDERN: Werte mit englischen Resten, getrennt durch " ; "». (Dieselben Daten vollständig: ${V}/e_stapel_${n}.json.)
Ausgabe ${V}/e_fertig_${n}.json, JSON-Liste mit EINEM Objekt je nr: {"nr": 1, "aendern": {"alter Wert exakt": "neuer Wert"}, "lassen": ["Wert, der richtig ist"], "eigennamen": ["Emma"], "zahl_ok": true, "marke": "nur wenn nötig"}.
Regeln zusätzlich zu ${R} (dort gelten 2 bis 11 sinngemäss):
- Jeder Wert unter ÄNDERN steht am Ende entweder in "aendern" oder in "lassen". "lassen" nur für echte Eigennamen, Orte, Modellbezeichnungen und Wörter, die eine Schweizer Kundin so kennt (Pink, Set, Mini, Retro …).
- Schreibe so, wie die Nachbarwerte geschrieben sind (Trennzeichen, Reihenfolge, Gross/Klein). Höchstens 40 Zeichen, alle Werte des Feldes verschieden, ss statt ß, Umlaute.
- Verstehe die Ware aus dem Titel: «Meters white» ist Cremeweiss, «Bule» ist Blau, «Offwhite» Cremeweiss, «Ash» Aschgrau, «Lotus root»/«Bean» Altrosa, «Powder» als Farbe Rosa; bei Pinyin («Hongjin», «Yun») ohne erkennbaren Sinn nimm «Motiv 1», «Motiv 2» … statt zu raten.
- Zahlen und Masse bleiben. Fällt nur eine laufende Nummer oder ein Lieferantencode weg, setze "zahl_ok": true bei diesem Objekt.
- "marke" setzen, wenn der Wert die Ware als Kopie einer geschützten Marke ausweist (Hermes-Halstuch, Chanel-Duft, Barbie-Figur, Ferrari auf Kleidung). NICHT setzen, wenn die Marke nur sagt, wofür das Zubehör passt (Schlüsselhülle für Audi, Armband für Redmi).`
const G = { type: 'object', properties: { geprueft: { type: 'integer' }, sauber: { type: 'boolean' }, korrekturen: { type: 'array', items: { type: 'object', properties: { nr: { type: 'integer' }, original: { type: 'string' }, vorher: { type: 'string' }, nachher: { type: 'string' } }, required: ['nr', 'original', 'vorher', 'nachher'] } }, marken: { type: 'array', items: { type: 'object', properties: { nr: { type: 'integer' }, marke: { type: 'string' } }, required: ['nr', 'marke'] } }, falsche_ware: { type: 'array', items: { type: 'string' } } }, required: ['geprueft', 'sauber', 'korrekturen', 'marken'] }
const T = { type: 'object', properties: { felder: { type: 'integer' }, sauber: { type: 'boolean' }, unsicher: { type: 'array', items: { type: 'string' } }, falsche_ware: { type: 'array', items: { type: 'string' } } }, required: ['felder', 'sauber', 'unsicher'] }
const out = await pipeline(nrs,
  n => agent(`Du bringst englische Reste in den Auswahlfeldern eines Schweizer Onlineshops ins Deutsche. Lies zuerst ${R} ganz.
${FORM(n)}
Übersetze JEDE Zeile selbst mit Blick auf den Artikel, kein Übersetzungsprogramm und keine Wort-für-Wort-Ersetzung per Skript. Arbeite in Teilen von etwa 110 Zeilen (${V}/e_teil_${n}_1.json …) und füge sie am Schluss mit einem kurzen Python-Befehl zusammen.
Danach: ${P(n)} — beheben, bis 0 Beanstandungen. Ändere das Prüfprogramm, die Regeln und die Stapel nicht; nichts im Shop, nichts im Git.
Gib zurück: Anzahl Felder, ob die Prüfung sauber ist, höchstens 15 unsichere Werte, und falls dir auffällt, dass die Werte offensichtlich zu einer anderen Ware gehören als der Titel, die nr mit Grund.`, { label: `übersetzen ${n}`, phase: 'Übersetzen', schema: T, effort: 'medium' }),
  (r, n) => r && agent(`Du bist die unabhängige Gegenleserin. Eine andere Person hat englische Reste in Auswahlwerten ins Deutsche gebracht. Dein Auftrag: Fehler finden, nicht bestätigen.
Lies ${R}.
${FORM(n)}
Lass dir je nr Titel, Feldname, Nachbarwerte, Original und neuen Wert nebeneinander ausgeben und lies alles. Achte auf: falscher Farbton, wörtlich übersetzte Farbnamen, Werte, die am Artikel vorbeigehen, verlorene Masse oder Mengen, vertauschte Bedeutung, geschraubte oder unverständliche Wörter, Werte in "lassen", die sehr wohl englisch sind, fehlende Marken.
Korrigiere direkt in ${V}/e_fertig_${n}.json (per Python, gültiges JSON) und lass danach ${P(n)} laufen, bis 0 Beanstandungen. Ändere sonst nichts, nichts im Shop, nichts im Git.
Gib zurück: Anzahl geprüfter Felder, ob sauber, deine Korrekturen, Markenfälle und nr, bei denen die Werte zu einer anderen Ware gehören als der Titel.`, { label: `gegenlesen ${n}`, phase: 'Gegenlesen', schema: G, effort: 'medium' }).then(g => ({ n, uebersetzer: r, gegenleser: g })))
return out.filter(Boolean)
