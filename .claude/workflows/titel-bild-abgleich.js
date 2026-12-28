export const meta = {
  name: 'titel-bild-abgleich',
  description: 'Produkttitel gegen das Hauptbild halten (Bögen zu 144 Artikeln) und falsche, unverständliche oder verbotene Artikel melden',
  whenToUse: 'Wenn viele Titel auf einmal gegen die Bilder geprüft werden sollen. Bögen vorher mit automation/titel_bild_boegen.py bauen, danach --auswerten, dann texte_paket_bauen.py + texte-berichtigen.js',
  phases: [{ title: 'Sichten' }],
}
// args: { ordner:'/abs/tb', buendel:[[1,2,..],[..]] }  → liest ORDNER/s_<Bogen>.jpg + .txt, schreibt ORDNER/s_fund_<Bündel>.jsonl
const O = args.ordner
const GRUPPEN = 'Damenmode · Herrenmode · Baby & Kinder · Damenschuhe · Herrenschuhe · Kinderschuhe · Sportschuhe · Taschen · Schmuck · Uhren · Accessoires · Haustierbedarf · Küche & Bar · Wohnen & Deko · Haushalt & Wohnen · Heimtextilien · Beleuchtung · Aufbewahrung & Organizer · Garten & Pflanzen · Elektronik · Gadget · Gaming-Zubehör · Auto-Zubehör · Büro & Home Office · Werkzeug & Heimwerken · Basteln & DIY · Sport & Outdoor · Spielzeug & Spiele · Kostüme & Verkleidung · Partydeko & Ballone · Make-up · Hautpflege · Beauty-Tools · Nageldesign · Wellness & Aromatherapie · Musikinstrumente'
const SCHEMA = {
  type: 'object',
  properties: {
    boegen: { type: 'integer' }, artikel: { type: 'integer' }, falsch: { type: 'integer' }, merkmal: { type: 'integer' }, wort: { type: 'integer' }, verboten: { type: 'integer' }, bild: { type: 'integer' },
    klassen: { type: 'array', items: { type: 'string' }, description: 'Fehler, die sich wiederholen und nach einer Regel aussehen (ein Satz je Klasse, mit zwei Beispielen: Bogen/Nummer)' },
  },
  required: ['boegen', 'artikel', 'falsch', 'merkmal', 'wort', 'verboten', 'bild', 'klassen'],
}
const auftrag = (b, k) => `Du prüfst Produkttitel des Schweizer Onlineshops LuxeStyle gegen das Hauptbild. Die Titel hat eine Maschine aus schlechten englischen Lieferantennamen übersetzt; in zwei Stichproben waren 8 bis 17 von 100 falsch oder unverständlich. Du liest nur und schreibst EINE Datei; nichts im Shop, nichts ins Repo, keine Abfragen im Netz.

DEINE BÖGEN: ${b.join(', ')}
Zu Bogen B gehören ${O}/s_B.jpg (12 Spalten, gelbe Nummer oben links in jedem Feld) und ${O}/s_B.txt (Nummer, Tab, Titel, Tab, Warengruppe). Beispiel: ${O}/s_${b[0]}.jpg.
So gehst du vor, Bogen für Bogen: erst die Liste lesen, dann das Bild mit Read öffnen, dann ALLE Nummern der Reihe nach durchgehen (nicht springen, nicht überfliegen) und bei jeder fragen: Würde eine Kundin, die nur diesen Titel liest, genau diese Ware erwarten?

MELDEN (je Artikel höchstens eine Zeile, die schwerste Art):
- "verboten": im Bild ist ein Messer, Beil, Dolch, eine Waffe oder ein Werkzeug mit offener Klinge (auch als Teil eines Sets, auch Cutter); Name, Logo oder Muster einer bekannten fremden Marke AUF der Ware (Nike, Apple-Logo, Louis Vuitton, Burberry-Karo, Automarke …); bekannte Figur (Disney, Marvel, Pokémon, Hello Kitty, Labubu …); Erotikware oder nackte Haut; Raucher- oder Drogenzubehör; Arznei, Spritzen, Heilversprechen als Text im Bild; offensichtlich gefährliche Babyware (lose Teile, Schnüre am Hals, Bettware mit Kapuze).
- "falsch": der Titel nennt eine andere Ware als das Bild zeigt. Echte Fälle: «Cardigan mit Henry-Kragen» = kurzärmliges Hemd; «Laufschuhe mit Schleife» = Babyschuhe; «Sofa-Kissen» = Sofabezüge; «Zuggeschirr» = Halsband mit Leine; «Retinol-Nachtcreme» = Niacinamid-Creme; «Pullover-Kleid» = Satinkleid; «Taillenkette mit Gürtel» = Kettentop; Set-Teil, das fehlt.
- "merkmal": die Ware stimmt, aber ein genanntes Merkmal widerspricht dem Bild klar (Muster, Länge, Ärmel, Kragen, Verschluss, Tier, Form, Zielgruppe Kind/Erwachsene, Stückzahl, «mit Kette» ohne Kette). Farben NICHT melden: es gibt meist mehrere zur Auswahl. Material nur, wenn es offensichtlich nicht sein kann.
- "wort": die Ware ist gemeint, aber kein Mensch in der Schweiz nennt sie so: erfundene oder falsch übersetzte Wörter («Wandlese» für Wandleuchte, «Prinzessin Wind Kissen», «hohle Herrenuhr» für Skelettuhr, «Wursthunde» für Dackel, «Bauchbetonendes Top»), Lieferantenjargon («Patchwork Crew-Top», «Uhr für Studenten», «Hong Kong Style», «GRS»), englische Reste, doppelte Wörter, grobe Grammatikfehler («4-lagiger Badetuch», «Einfach Lederkordelarmband»). Bloss trockene Titel NICHT melden.
- "bild": Titel wohl richtig, aber das Hauptbild taugt nicht (nur Innenfutter oder Stoffausschnitt, Masstabelle, Textbild, leer, Ware nicht erkennbar).
- "gruppe": nur die Warengruppe in Spalte 3 ist klar falsch (Kissen unter «Damenmode»). Bei Grenzfällen nichts melden. Ist zusätzlich der Titel falsch, nimm die andere Art und gib das Feld "gruppe" mit an.
Nicht melden: alles, was stimmt; Geschmacksfragen; fehlende Angaben. Bei "falsch" und "merkmal" nur melden, wenn du dir am Bild sicher bist, sonst "sicher":"mittel".

AUSGABE: ${O}/s_fund_${k + 1}.jsonl, je Meldung eine Zeile {"b":Bogen,"k":Nummer,"art":"verboten|falsch|merkmal|wort|bild|gruppe","ware":"was das Bild zeigt, deutsches Nomen","neu":"neuer Titel","grund":"kurz, was nicht stimmt","sicher":"hoch|mittel","gruppe":"richtige Warengruppe, nur wenn die heutige klar falsch ist"}. Hat ein Bogen gar keine Meldung, schreibe {"b":Bogen,"k":1,"art":"ok"}.
"neu" (Pflicht bei falsch, merkmal, wort): 25 bis 60 Zeichen, natürliches Deutsch, Schweizer Schreibweise ohne ß, die Ware beim üblichen Namen und ein bis zwei Merkmale, die man SIEHT. Stimmende Angaben des alten Titels (Masse, Stückzahl, Leistung, Passform «für iPhone») übernimmst du, nichts dazuerfinden, keine Werbewörter (elegant, stilvoll, hochwertig, perfekt, edel), keine fremden Marken, keine einzelne Farbe, höchstens ein Komma. Gleiche Ware heisst in allen deinen Bögen gleich.
Gültige Warengruppen: ${GRUPPEN}.
Hänge die Zeilen nach jedem Bogen an die Datei an (nicht erst am Schluss). Zum Schluss mit Python prüfen: jede Zeile gültiges JSON, Nummer im Bogen vorhanden, "neu" 25 bis 65 Zeichen, kein ß, keine Nummer doppelt je Bogen, jeder deiner Bögen kommt mindestens einmal vor. Danach 15 deiner Meldungen aus verschiedenen Bögen am Bild nachsehen (Feld mit Python/PIL ausschneiden und vergrössern: Spalte = (Nummer-1) % 12, Zeile = (Nummer-1) // 12, Kante 166) und Falsches streichen.`
const R = await parallel(args.buendel.map((b, k) => () => agent(auftrag(b, k), { label: `Bögen ${b[0]}–${b[b.length - 1]}`, phase: 'Sichten', schema: SCHEMA }).then(r => ({ buendel: k + 1, boegen_ids: b, ...r }))))
return R.filter(Boolean)
