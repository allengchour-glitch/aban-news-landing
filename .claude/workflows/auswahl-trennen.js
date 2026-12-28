export const meta = {
  name: 'auswahl-trennen',
  description: 'Gemischte Auswahllisten (Farbe und Grösse in einem Feld) lesen und in getrennte Felder zerlegen, je Paket ein Schreiber und ein Prüfer',
  whenToUse: 'Wenn dropship/auswahl-trennen/manuell.md Fälle nennt, die automation/auswahl_trennen.py nicht sicher zerlegen kann',
  phases: [{ title: 'Zerlegen' }, { title: 'Prüfen' }],
}
// args: { ordner: '/abs/ordner mit ein_1.json …', pakete: [1,2,3,4], bilder: '/abs/var_bilder.py' (freiwillig) }
const O = args.ordner
const REGELN = `
Laden: LuxeStyle Schweiz, Kundinnen lesen Deutsch (Schweizer Rechtschreibung: ss statt ß, «Grösse», «Weiss», «Pink», Masse mit × und Leerzeichen: «30 × 50 cm»).
Es geht um Artikel, die nur EIN Auswahlfeld haben, dessen Einträge aber mehrere Angaben tragen («Schwarz, 34, 6 cm Absatz»). Die Kundin soll statt einer langen Liste zwei oder drei kurze Felder sehen.

Eingabe je Artikel: id, titel, feld (heutiger Feldname), werte (alle heutigen Einträge, genau so im Laden), grund (warum das Programm unsicher war).

Ausgabe je Artikel, genau eine von zwei Formen:
 A) {"id": "...", "felder": ["Farbe", "Grösse"], "zu": {"<alter Eintrag wörtlich>": ["Schwarz", "34"], ...}}   zwei oder drei Felder, für JEDEN alten Eintrag eine Zeile mit gleich vielen Teilen
 B) {"id": "...", "lassen": "kurzer Grund"}

Regeln:
1. Nichts erfinden, nichts weglassen, was die Kundin wissen muss. Nur zerlegen, Schreibweise vereinheitlichen, englische oder unsinnige Reste richtig übersetzen (Bezug: der Titel und die Nachbareinträge).
2. Jede Kombination darf nur einmal vorkommen (Gross-/Kleinschreibung zählt nicht). Gleiche Farbe in zwei Schreibweisen → ein Name, ausser es gäbe dann doppelte Kombinationen; dann verschieden lassen.
3. Feldnamen nur aus: Farbe, Motiv, Muster, Ausführung, Set, Grösse, Länge, Durchmesser, Menge, Inhalt, Modell, Material, Futter, Füllung, Absatzhöhe, Dicke, Stärke, Form, Verschluss, Aufhängung, Seite, Licht, Speicher, Sehstärke, Duft, Kette, Band, Hautton, Für. Kein Feldname doppelt.
4. Ein Feld, das bei allen Einträgen denselben Wert hätte, nur behalten, wenn es eine nützliche Angabe ist (Grösse, Menge, Material), sonst weglassen (Lieferantennummer, «USB», «1 Stück»). Es müssen aber mindestens zwei Felder bleiben ODER das eine Feld deutlich besser lesbar werden (dann ein Feld in "felder").
5. Fehlt einem Eintrag eine Angabe, die die anderen haben, und lässt sie sich nicht sicher aus der Reihe ablesen → B. Nur wenn die Angabe sachlich «ohne» bedeutet (z. B. ein Einzelteil neben Sets), darf ein ehrlicher Wert stehen («Einzelstück»).
6. Kommt jedes Muster nur in EINER Grösse vor (kein Raster), bringt das Trennen nichts → B. Lückenhafte Raster sind in Ordnung, wenn die Mehrzahl der Farben mindestens zwei Grössen hat.
7. Schreibfehler des Lieferanten nur berichtigen, wenn die Reihe es beweist («36M» neben «0–3 Monate» und «6–9 Monate» = 3–6 Monate; «135 cm» Innenlänge zwischen 13 und 14 = 13.5 cm). Sonst B.
8. Kinderkleider: «0–3 Monate», «2 Jahre», «Neugeboren». Schuhe: «36», «36–37», mit Innenlänge «24 (innen 15 cm)». Kleider: S, M, L, XL, 2XL. «Einheitsgrösse» für one size. «single/einzeln/einlagig» bei Schuhen = Ungefüttert; «plus velvet» = Gefüttert.
9. Namen ohne Aussage («1Style», «Style3», «Kombination1», Lieferantennummern): «Motiv 1», «Motiv 3», «Set 1» … Handymodelle ganz ausschreiben, wenn der Titel es hergibt («Samsung A32 4G», «iPhone 15 Pro»). US-Kleidergrössen bleiben «US 6», Ringgrössen «US 7». Sofabezüge: «1-Sitzer», «2-Sitzer».
10. Bilder nur ansehen, wenn ein Name sonst unverständlich bleibt; höchstens zehn Aufrufe je Paket.
`
const SCHEMA = { type: 'object', properties: { artikel: { type: 'number' }, zerlegt: { type: 'number' }, gelassen: { type: 'number' }, befunde: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, text: { type: 'string' } }, required: ['id', 'text'] } } }, required: ['artikel', 'zerlegt', 'gelassen', 'befunde'] }
const BILD = args.bilder ? `Ist ein Eintrag unklar, sieh dir die Bilder an: python3 ${args.bilder} ${O}/bild_N.jpg 260 5 10 <id> [<id> ..], danach die Datei mit Read öffnen (nur lesen, wenige Aufrufe).` : ''
const PROBE = p => `Prüfe am Ende mit einem kleinen Python-Skript: jede id aus ein_${p}.json genau einmal in aus_${p}.json; bei Form A sind die Schlüssel von "zu" genau die "werte" des Artikels, alle Zeilen gleich lang wie "felder", keine doppelte Kombination, kein leerer Teil, kein «ß».`

const erg = await pipeline(
  args.pakete,
  p => agent(`Lies ${O}/ein_${p}.json (Liste von Artikeln) vollständig und zerlege jeden Artikel nach den Regeln.
${REGELN}
Schreibe das Ergebnis als JSON-Liste nach ${O}/aus_${p}.json. Bei regelmässigen Reihen schreibe ein kleines Python-Skript (in ${O}/), das die Zeilen erzeugt, statt tausend Zeilen von Hand; lies das Ergebnis aber Artikel für Artikel durch.
${BILD}
${PROBE(p)}
Nur lesen und diese Dateien schreiben: nichts im Laden ändern, nichts committen, keine CJ-Abfragen.
Unter "befunde" nennst du nur, was über die Auswahl hinaus klar falsch ist (Titel nennt eine andere Ware, fremde Marke auf der Ware, verbotene Ware), sonst leer.`, { label: `zerlegen:${p}`, phase: 'Zerlegen', schema: SCHEMA }),
  (r, p) => agent(`Prüfe die Arbeit eines anderen: Eingabe ${O}/ein_${p}.json, Ergebnis ${O}/aus_${p}.json. Versuche JEDEN Artikel zu widerlegen: Stimmt jede Zeile mit dem alten Eintrag überein (richtige Farbe, Grösse, Einheit, Menge)? Ist etwas erfunden, verloren, falsch übersetzt, unnatürliches Deutsch, falscher Feldname, zwei Schreibweisen derselben Sache? Wäre die Auswahl für die Kundin klarer als vorher? Wurde zu Unrecht «lassen» gewählt, obwohl die Reihe eindeutig ist?
${REGELN}
Berichtige Fehler direkt in aus_${p}.json (Zweifel → Form B mit Grund).
${BILD}
${PROBE(p)}
Nichts im Laden ändern, nichts committen. Unter "befunde" nennst du jede Berichtigung, die du gemacht hast, mit id und einem kurzen Satz, dazu bestätigte Befunde über falsche Titel, Marken oder verbotene Ware.`, { label: `prüfen:${p}`, phase: 'Prüfen', schema: SCHEMA }).then(v => ({ paket: p, schreiber: r, pruefer: v })),
)
return erg.filter(Boolean)
