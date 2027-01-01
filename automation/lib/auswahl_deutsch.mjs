/**
 * Auswahlnamen verständlich machen: wörtlich übersetzte Lieferantenwörter → übliches Deutsch.
 *
 * Anlass (27.12.2026, GEMESSEN): 610 Artikel trugen Farbnamen wie «Lotuswurzel-Beige» (Zartrosa), «Haqing» (Petrol), «Lochblau» (Pfauenblau) oder
 * «Waffengrau», 628 Uhren Auswahlen wie «Silberhülle blaue Oberfläche» oder «Gold Weiss Nudeln» (das chinesische Wort für Zifferblatt heisst auch
 * Nudel). «Vollgold» und «Goldgehäuse» klingen zudem nach echtem Gold. Die Farben sind an den Fotos geprüft.
 *
 * Reine Rechnung, kein Netz: automation/lib/auswahl_deutsch_test.mjs. Geändert wird nur, was ganz verstanden ist; sonst bleibt der alte Name.
 */
const GANZ_ROH = {
  'Zartrosa': 'Lotuswurzel-Beige|Lotuswurzel Farbe|Lotuswurzel',
  'Altrosa': 'Lotuswurzel Rosa|Lotus Root Pink|Bohnenpaste|Gesüsste Bohnenpaste',
  'Zartlila': 'Lotuswurzel Lila|Lotuswurzel-Lila',
  'Petrol': 'Haqing',
  'Petrol, 1 Paar': 'Haqing-1Pair',
  'Petrol, 3 Paar': 'Haqing-3Pair',
  'Petrol, 6 Paar': 'Haqing-6Pair',
  'Marineblau': 'Marineblaublau|Abzeichenblau',
  'Regenbogen-Metallic': 'Zauberfarbe',
  'Naturweiss': 'Optic Leinen',
  'Kirschblütenrosa': 'Kirschblütenpuder',
  'Pfauenblau': 'Lochblau',
  'Samt, Pfauenblau': 'Samt Lochblau',
  'Jeansblau': 'Smalt',
  'Altrosa-Lila': 'Bohnenpaste Lila',
  'Grau meliert': 'Blumengrau',
  'Hellgrau meliert': 'Helles Blumengrau',
  'Apfelgrün': 'Fruchtgrün',
  'Schwarzgrün': 'Schwärzlichgrün',
  'Anthrazit': 'Hellschwarz',
  'Tiefschwarz': 'Dunkelschwarz',
  'Rosa-Weiss': 'Puderweiss',
  'Warmweisses Licht': 'Warmlicht',
  'Kaltweisses Licht': 'Weisslicht',
  'Neutralweisses Licht': 'Neutrallicht',
  'Drei Lichtfarben': 'Dreifarbenlicht|Dreifarbiges Licht',
  'Drei Lichtfarben, dimmbar': 'Dreifarbiges Dimmen',
  'Metallic-Grau': 'Gunmetal|Gunmetal Grau|Gunmetal-Grau|Waffengrau',
  'Metallic-Schwarz': 'Gunmetal Schwarz',
  'Ganz goldfarben': 'Vollgold|Voll Gold',
  'Ganz schwarz': 'Voll Schwarz|Rein Schwarz|Reines Schwarz',
  'Ganz weiss': 'Reines Weiss',
  'Mit Batterie': 'Batteriemodelle',
  'Mehrfarbig': 'Farbabstimmung',
  'Dunkelbraun': 'Tiefkaffee|Tiefes Kaffee',
  'Dunkle Holzmaserung': 'Tiefe Holzmaserung|Tiefes Holzmaserung',
  'Helle Holzmaserung': 'Flache Holzmaserung',
  'Tarnmuster Grün': 'Grüne Ruinen|Ruinen Grün',
  'Hautfarben': 'Skin',
  'Weinrot': 'Jujube|Jujube Rot',
  'Neongrün': 'Fluoreszierendes Grün',
  'Neongelb': 'Fluoreszierendes Gelb',
  'Neonpink': 'Fluoreszierendes Pink',
  'Neonrot': 'Fluoreszierendes Rot',
  'Neonorange': 'Fluoreszierendes Orange',
  'Standard': 'Konventionell',
  'Pink, Standard': 'Pink Conventional|Conventional-Pink',
  'Aprikose, Standard': 'Conventional Apricot',
  'Box für Anhänger': 'Pendant Box|Pendant box',
  'Mit Anhänger': 'Pendant Included',
  'Ohne Anhänger': 'No Pendant',
  'Gelbbraun': 'Gelblich Braun',
  'Wüsten-Tarnmuster': 'Sansha|Sansha Tarnung|Sansha Tarnmuster|Sansha-Camouflage|Sansha-Tarnung|Sansha Farbe',
  'Hanffarben': 'Hemp|Hanf',
  'Mit Tasten': 'Knopfstil',
  'Mit Fernbedienung': 'Fernbedienungstyp',
  'Weiss': 'Hellweiss',
  'Dunkles Spacegrau': 'Tiefes Weltraumgrau',
  'Dunkles Violettblau': 'Tiefes Purpurblau',
  'Dunkles Tintenblau': 'Tiefes Tintenblau',
  'Dunkles Waldgrün': 'Tiefes Waldgrün',
  'Schlangenmuster, schwarz': 'Python Muster Schwarz|Schwarz Python Muster|Schwarz-Python-Muster',
  'Tarnmuster, schlammfarben': 'Schlamm-Python-Muster',
  'Tarnmuster, schwarz': 'Schwarz Python|Python Schwarz',
};
const GANZ = new Map(Object.entries(GANZ_ROH).flatMap(([neu, alt]) => alt.split('|').map((a) => [a.toLowerCase(), neu])));
const kg = (lb) => { const k = Number(String(lb).replace(',', '.')) * 0.4536; return `${k < 5 ? k.toFixed(1).replace('.', ',') : Math.round(k)} kg`; };
const rest = (r) => { const t = String(r || '').replace(/^[\s,]+|[\s,]+$/g, ''); return t ? `, ${t}` : ''; };
const WEISS = { warm: 'warmweiss', weiss: 'kaltweiss' };
/** Teilstücke, Reihenfolge zählt. */
const TEILE = [
  [/\bGunmetal[ -]Grau\b/gi, 'Gunmetal'], [/^Gunmetal Rahmen/i, 'Rahmen Metallic-Grau'], [/^Gunmetal-(Schwarz|Weiss|Rot|Blau|Eisblau|Tiefblau)$/i, 'Metallic-Grau mit $1'], [/^Gunmetal-Farbe$/i, 'Metallic-Grau'], [/\b(?:Gunmetal|Waffengrau|Gewehrgrau|Gewehrfarbe)\b/gi, 'Metallic-Grau'], [/\bGewehrschwarz\b/gi, 'Metallic-Schwarz'],
  [/^Vollgold und (.+)$/i, 'Ganz goldfarben und $1'], [/^Vollgold (.+)$/i, 'Ganz goldfarben, $1'], [/^(.+?)[ ,·]+Vollgold$/i, '$1, ganz goldfarben'], [/^(.+?),? Vollgold (.+)$/i, '$1, ganz goldfarben, $2'],
  [/\bmit Goldgehäuse(.*)$/i, (m, r) => `mit goldfarbenem Gehäuse${rest(r)}`], [/^Goldgehäuse und (.+)$/i, 'Goldfarbenes Gehäuse und $1'], [/^Goldgehäuse(.*)$/i, (m, r) => `Goldfarbenes Gehäuse${rest(r)}`], [/^(.+?),? Goldgehäuse(.*)$/i, (m, a, r) => `${a}, goldfarbenes Gehäuse${rest(r)}`],
  [/\bEinzelliner\b/g, 'ohne Winterfutter'], [/^Kühles Weisslicht$/, 'Kaltweiss'], [/^Helles Weisslicht$/, 'Helles Weiss'], [/^Monochrom(?:es)? (Warm|Weiss)licht$/i, (m, a) => `Nur ${WEISS[a.toLowerCase()]}`], [/(Warm|Weiss)licht Immer Hell/i, (m, a) => `${WEISS[a.toLowerCase()]}, Dauerlicht`], [/^LED-(Warm|Weiss)licht$/i, (m, a) => `LED ${WEISS[a.toLowerCase()]}`],
  [/\bWarmlicht\b/g, 'warmweiss'], [/\bWeisslicht\b/g, 'kaltweiss'], [/\bNeutrallicht\b/g, 'neutralweiss'], [/\bDreifarbenlicht\b/g, 'drei Lichtfarben'], [/\b(\d+(?:[.,]\d)?) ?W (warmweiss|kaltweiss|neutralweiss|drei Lichtfarben)/gi, '$1 W, $2'],
  [/^(.+?)-Inner length ?(\d+)(?: ?cm)?$/i, '$1, Innenlänge $2 cm'], [/^Inner length ?(\d+)(?: ?cm)?$/i, 'Innenlänge $1 cm'], [/\bInner Circumference (\d+) ?CM ?(\d+)$/i, 'Grösse $2, Innenumfang $1 cm'],
  [/(\d{1,3}(?:[.,]\d+)?) ?(?:bis|to|-|–) ?(\d{1,3}(?:[.,]\d+)?) ?(?:Pfund|pounds?|lbs?)(?!\p{L})/giu, (m, a, b) => `${kg(a).replace(' kg', '')} bis ${kg(b)}`],
  [/(?<![\d.,A-WYZa-wyz])(\d{1,3}(?:[.,]\d+)?) ?(?:Pfund|pounds?|lbs?)(?!\p{L})/giu, (m, n) => kg(n)],
];
/* Uhren: «Silber Riemen Weiss Oberfläche» → «Silberfarbenes Armband, weisses Zifferblatt» */
const FARBE = new Map();
for (const [neu, alt] of Object.entries({ schwarz: 'schwarz', weiss: 'weiss', blau: 'blau', grün: 'grün|gruen', braun: 'braun', grau: 'grau', rot: 'rot', gelb: 'gelb', orange: 'orange', silberfarben: 'silber|silbern', goldfarben: 'gold|golden', roséfarben: 'rosé|rose|rosen', roségoldfarben: 'roségold|roségolden|rotgold', kaffeebraun: 'kaffee', khakifarben: 'khaki', bunt: 'bunt', hellbraun: 'hellbraun', dunkelbraun: 'dunkelbraun', dunkelblau: 'dunkelblau', champagnerfarben: 'champagner', rosafarben: 'rosa', lilafarben: 'lila', pinkfarben: 'pink', cremeweiss: 'offwhite', beigefarben: 'beige', goldbraun: 'goldbraun', hellblau: 'hellblau', himmelblau: 'himmelblau' })) for (const a of alt.split('|')) for (const e of ['', 'e', 'es', 'er', 'em', 'en']) FARBE.set(a + e, neu);
const TEIL = new Map();
for (const [neu, alt] of Object.entries({ Zifferblatt: 'oberfläche oberflaeche nudeln gesicht fläche blatt vorderseite zifferblattfläche platte disc surface zifferblatt teig', Gehäuse: 'schale hülle shell case gehäuse gefäss', Armband: 'gürtel guertel riemen gurt band belt armband', Stahlarmband: 'stahlband stahlgürtel stahlarmband stahl', Lederarmband: 'ledergürtel lederarmband haut leder lederband', 'Mesh-Armband': 'netzgürtel mesh meshband netzband netzarmband', Silikonarmband: 'silikonarmband silikonband silikon', Nylonarmband: 'nylon nylonarmband', Gliederarmband: 'gliederarmband', Zeiger: 'nadel nadeln zeiger', Stundenmarken: 'nagel nägel indizes' })) for (const a of alt.split(' ')) TEIL.set(a, neu);
const VOR = new Map(Object.entries({ natur: 'Naturholz', nussbaum: 'Nussbaum', sandelholz: 'Sandelholz', zebrano: 'Zebraholz', herren: 'Herren', damen: 'Damen' }));
const ZUSAMMEN = /^(schwarz|weiss|blau|grün|braun|grau|rot|silber|gold|rosé|roségold|natur|voll)(hülle|schale|gehäuse|stahl|nadel|nagel|nägel|band|armband|oberfläche|fläche|gold|schwarz|weiss|blau|leder)$/;
const beugen = (f, teil) => (/^(?:Zeiger|Stundenmarken)$/.test(teil) ? `${f}${f.endsWith('e') ? '' : 'e'}` : `${f}${f.endsWith('e') ? 's' : 'es'}`);
function woerter(v) {
  const aus = [];
  for (let t of v.replace(/Mesh[- ]Gürtel/gi, 'Meshband').match(/\p{L}+|\d+/gu) || []) {
    t = t.toLowerCase();
    if (/^(?:mit|und|plus|stil|farben?)$/.test(t)) continue;
    if (t === 'vollgold') { aus.push('ganz', 'gold'); continue; }
    if (t === 'voll' || t === 'komplett') { aus.push('ganz'); continue; }
    if (t === 'weissstahl') { aus.push('silber', 'stahl'); continue; }
    const m = ZUSAMMEN.exec(t);
    if (m && !TEIL.has(t) && !FARBE.has(t)) aus.push(m[1], m[2]); else aus.push(t);
  }
  return aus;
}
/** Ein Stück ohne Komma: Farbe(n) + Teil …, oder Teil + Farbe. false = nicht verstanden. */
function stueck(v, aus, zusatz) {
  const w = woerter(v); let farben = [];
  if (w.length === 2 && TEIL.has(w[0]) && FARBE.has(w[1])) { aus.push(`${beugen(FARBE.get(w[1]), TEIL.get(w[0]))} ${TEIL.get(w[0])}`); return true; }
  for (let i = 0; i < w.length; i++) {
    const t = w[i];
    if (t === 'ganz') { if (farben.length || !FARBE.has(w[i + 1])) return false; aus.push(`ganz ${FARBE.get(w[++i])}`); }
    else if (VOR.has(t)) { if (farben.length) return false; aus.push(VOR.get(t)); }
    else if (FARBE.has(t)) { if (farben.at(-1) !== FARBE.get(t)) farben.push(FARBE.get(t)); }
    else if (TEIL.has(t)) {
      if (!farben.length) return false;
      // «Rosé Schwarz Stahlband»: zwei Farben meinen Gehäuse und Zifferblatt, das Stahlband hat keine eigene
      if (TEIL.get(t) === 'Stahlarmband' && farben.length === 2) { aus.push(...farben, 'mit Stahlarmband'); farben = []; continue; }
      let f = farben.pop(); if (t === 'stahl' && f === 'weiss') f = 'silberfarben';
      aus.push(...farben, `${beugen(f, TEIL.get(t))} ${TEIL.get(t)}`); farben = [];
    } else if (/^(?:[a-z]|\d{1,2})$/.test(t) && i === w.length - 1 && i > 0) zusatz.push(t.toUpperCase());
    else return false;
  }
  aus.push(...farben); return true;
}
function uhrTeile(v) {
  if (/mit riemen|\b(?:box|set|stk)\b|\d{3}/i.test(v)) return null;
  const aus = [], zusatz = [];
  for (const x of v.split(',')) if (x.trim() && !stueck(x, aus, zusatz)) return null;
  const teile = aus.filter((x) => x.includes(' ') && !x.startsWith('ganz ')).map((x) => x.split(' ').pop());
  if (!teile.length || new Set(teile).size !== teile.length || teile.filter((x) => /rmband/.test(x)).length > 1) return null;
  const s = aus.join(', '); return s[0].toUpperCase() + s.slice(1) + (zusatz.length ? ` (${zusatz[0]})` : '');
}
/* Englische Reste (27.12.2026, GEMESSEN: 2 000 Werte in 900 Artikeln): «Light Grau», «Sky Blau», «2pcs», «Upgrade», «66black». Nur eindeutige Fälle. */
const EN_FARBE = { black: 'Schwarz', white: 'Weiss', red: 'Rot', blue: 'Blau', green: 'Grün', grey: 'Grau', gray: 'Grau', brown: 'Braun', yellow: 'Gelb', pink: 'Rosa', purple: 'Lila', orange: 'Orange', beige: 'Beige' };
const EN_WORT = {
  'christmas tree': 'Weihnachtsbaum', 'christmas elk': 'Weihnachtselch', 'christmas deer': 'Weihnachtshirsch', 'christmas house': 'Weihnachtshaus', snowman: 'Schneemann', reindeer: 'Rentier', elk: 'Elch', pumpkin: 'Kürbis', butterfly: 'Schmetterling', peacock: 'Pfau', bird: 'Vogel', 'flying bird': 'Fliegender Vogel',
  moon: 'Mond', ocean: 'Ozean', strawberry: 'Erdbeere', watermelon: 'Wassermelone', lemon: 'Zitrone', ginger: 'Ingwer', cherry: 'Kirsche', 'cherry blossoms': 'Kirschblüten', 'cherry blossom': 'Kirschblüte', 'peach blossom': 'Pfirsichblüte', flower: 'Blume',
  coat: 'Mantel', skirt: 'Rock', dress: 'Kleid', pants: 'Hose', jacket: 'Jacke', 'snake pattern': 'Schlangenmuster', 'dragon pattern': 'Drachenmuster', 'geometric pattern': 'Geometrisches Muster', 'checkered pattern': 'Karomuster', 'vacuum packaging': 'Vakuumverpackt', 'multiple colors': 'Bunt', 'wooden frame': 'Holzrahmen',
  'second generation': '2. Generation', 'mid length': 'Mittellang', 'middle length': 'Mittellang', 'butterfly clasp': 'Faltschliesse', 'off shoulder': 'Schulterfrei', 'one shoulder': 'Einschultrig', 'nine points': '7/8-Länge', 'full moon': 'Vollmond', 'crescent moon': 'Mondsichel', golden: 'Gold', apricot: 'Aprikose', 'warm licht': 'Warmweiss', remote: 'Fernbedienung', 'touch und remote': 'Touch und Fernbedienung',
};
const EN_ZAHL = { one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, twelve: 12 };
const F = '(Grau|Blau|Grün|Lila|Rosa|Pink|Braun|Gelb|Beige|Khaki|Violett|Rot|Orange)';
const klein = (f) => (f === 'Pink' ? 'rosa' : f.toLowerCase());
const ZAHLW = Object.keys(EN_ZAHL).join('|');
const ENGLISCH = [
  [new RegExp(`\\bLight ${F}\\b`, 'g'), (m, f) => `Hell${klein(f)}`], [new RegExp(`\\b(?:Dark|Deep) ${F}\\b`, 'g'), (m, f) => `Dunkel${klein(f)}`],
  [/\bSky (?:Blau|blue)\b/gi, 'Himmelblau'], [/\bArmy[ -]?(?:Grün|Green)(?=\d|\b)/gi, 'Olivgrün'], [/\bLake Blau\b/g, 'Seeblau'], [/\b(Heart |Lace |lace )?Cherry (?:Pink|Rosa)\b/g, (m, a) => (a ? m : 'Kirschrosa')], [/\bPeach (?:Pink|Rosa)\b/g, 'Pfirsichrosa'], [/\bBean (?:Pink|Rosa)\b/g, 'Altrosa'],
  [/\bWine ?red\b/gi, 'Weinrot'], [/\bMustard Gelb\b/g, 'Senfgelb'], [/\bLemon Grün\b/g, 'Zitronengrün'], [/\bFlame Rot\b/g, 'Feuerrot'], [/\bCool Schwarz\b/g, 'Schwarz'], [/\bTurquoise(?: green)?\b/gi, 'Türkis'], [/\bHelles Apricot\b/g, 'Hellaprikose'], [/\bApricot\b/g, 'Aprikose'], [/\bGolden(?= Stahlband)/g, 'Gold'],
  [/^(\d{1,2}(?:PC|PCS)?) ?(\d{3}) 1 pair eyelashes$/i, (m, n, x) => `Modell ${x}, ${parseInt(n, 10)} Stück`], [/^(\d{3}) 1 pair eyelashes$/i, 'Modell $1, 1 Paar'], [/^(\d{1,2}) ?piece suit$/i, '$1-teiliges Set'], [/[ -]?OPP(?: packaging|-Beutelverpackung)?$/i, ', im Beutel'],
  [/[- ]?\bNot Fleece Lined\b/gi, ', ohne Fleece'], [/[- ]?\bFleece Lined$/gi, ', mit Fleece'], [/[- ]Warm section\b/gi, ', gefüttert,'], [/[- ]Size ?(\d{1,2})(?:Plus)?(?![\d.])/g, ', Grösse $1'], [/-(\d{1,2}(?:\.5)?) ?Size$/g, ', Grösse $1'], [/, Grösse (\d{1,2})-(\p{L}{3,})$/u, ', Grösse $1, $2'],
  [/\bPaket (one|two|three|four|five|six|seven|eight|nine|ten)\b/gi, (m, z) => `Paket ${EN_ZAHL[z.toLowerCase()]}`],
  [new RegExp(`\\b(${ZAHLW}) (Stück|Farben|Lagen|Räder|Runden|Quadrate|Schmetterlinge|Gitter)\\b`, 'gi'), (m, z, w) => `${EN_ZAHL[z.toLowerCase()]} ${w}`],
  [/(?<![\p{L}\d.])(\d{1,4}) ?(?:pcs|pc|pieces?)(?![\p{L}\d])/giu, '$1 Stück'], [/(?<![\p{L}\d.])(\d{1,3}) ?pairs?(?![\p{L}\d])/giu, '$1 Paar'], [/(?<![\p{L}\d.])(\d{1,3}) ?colou?rs(?![\p{L}\d])/giu, '$1 Farben'], [/(?<![\p{L}\d.])(\d{1,2}) ?layers?(?![\p{L}\d])/giu, '$1 Lagen'],
  [/-(\d{2,3}(?:[.,]\d+)?) ?cm ?[x×] ?(\d{2,3}(?:[.,]\d+)?) ?cm\b/gi, ', $1 × $2 cm'], [/^(\p{L}[\p{L} ]*)-(\d{2}(?:\/\d{2})?)-(?=\d{1,3} (?:Stück|Paar)$)/u, '$1, $2, '], [/-(\d{1,3} (?:Stück|Paar))$/g, ', $1'], [/\b(\d{1,2}) Stück Set$/i, '$1er-Set'],
  [/-(\d{2})(?:to|bis)(\d{2})$/g, ', $1–$2'], [/(?<!\d)(\d{1,2})or(\d{1,2})or(\d{2}(?:\.5)?) cm$/, '$1–$2 Monate, $3 cm'], [/(?<!\d)(\d{2})or(\d{2})(?!\d)/g, '$1/$2'], [/(?<!\d)(\d{2})to(\d{2})(?!\d)/g, '$1–$2'], [/-?Inner ?length ?(\d+(?:[.,]\d+)?) ?cm/gi, ', Innenlänge $1 cm'], [/\bNine Points\b/g, '7/8-Länge'],
  [/^Upgrade(?:-Version)?$/, 'Neue Version'], [/^(\p{L}+)es Upgrade$/u, '$1, neue Version'], [/^Upgrade zu (?!\d)(.+)$/, '$1, neue Version'], [/^(?:Upgrade|Upgraded|Upgrade-Version)[, ·]+(?!\d|Lieferung|Angel\b)(.+)$/, '$1, neue Version'], [/^(.+?)[, ]+(?:Upgrade-Version|Qualitäts-Upgrade|Upgrade)$/, '$1, neue Version'],
  [/^(.+), Regular$/, '$1, normal'],
];
/** Englische Reste eines Auswahlnamens; nicht verstanden = unverändert. */
export function englischWert(v) {
  const a = String(v), k = a.trim().toLowerCase();
  if (EN_WORT[k]) return EN_WORT[k];
  if (EN_ZAHL[k]) return String(EN_ZAHL[k]);
  let m = /^(\d{1,6})(black|white|red|blue|green|gr[ae]y|brown|yellow|pink|purple)$/i.exec(k); if (m) return `${EN_FARBE[m[2]]} ${m[1]}`;
  m = /^(black|white|red|blue|green|gr[ae]y|brown|yellow|purple) ?(\d{0,3})$/i.exec(k); if (m) return `${EN_FARBE[m[1]]}${m[2] ? ` ${m[2]}` : ''}`;
  m = /^(.+?) ?(\d{1,3})$/.exec(k); if (m && EN_WORT[m[1]] && !/\d/.test(EN_WORT[m[1]])) return `${EN_WORT[m[1]]} ${m[2]}`;
  let n = a; for (const [r, z] of ENGLISCH) n = n.replace(r, z);
  n = n.replace(/(Olivgrün)(?=\d)/, '$1 ').replace(/\s{2,}/g, ' ').replace(/ ,/g, ',').replace(/,(?:\s*,)+/g, ',').replace(/^[\s,]+|[\s,]+$/g, '');
  return n && n !== a ? n[0].toUpperCase() + n.slice(1) : a;
}
const EU_NORM = /[ ,/-]*(?:\(?Europäische[rn]? Standard\)?|European Standard|EU-Standard)\s*$/i;
/** Der Punkt trennt wie ein Komma; «Stahlband · Gold» (ein Teil, eine Farbe) gehört zusammen. */
export const uhrWert = (v) => (v.includes('·') ? uhrTeile(v.replace(/·/g, ',')) || (woerter(v).length === 2 ? uhrTeile(v.replace(/·/g, ' ')) : null) : uhrTeile(v));
/** Ein Auswahlname neu, oder derselbe. */
export function auswahlWert(v, { uhr = false } = {}) {
  const a = String(v), g = GANZ.get(a.toLowerCase());
  if (g) return g;
  if (uhr) { const u = uhrWert(a); if (u) return u; }
  let n = a; for (const [r, z] of TEILE) n = n.replace(r, z);
  n = n.replace(/\s{2,}/g, ' ').replace(/^[\s,]+|[\s,]+$/g, '');
  return englischWert(n && n !== a ? n[0].toUpperCase() + n.slice(1) : a);
}
/* Kissen: «Kissenbezug» gegen «Kissen» in derselben Auswahl heisst «nur Bezug» gegen «mit Füllung» (27.12.2026, GEMESSEN: 211 Auswahlen, bei 160 steht der Bezug vorn). */
const NUR_BEZUG = /[\s,·-]*\b(?:(?:nur |einzelner |separater? |einzel)?(?:zier|lenden)?kissenbezug|nur bezug|ohne kern|einzelner bezug)$/i;
const MIT_FUELLUNG = /[\s,·-]*\b(?:kissen(?: mit füllung)?|mit (?:kissen)?kern|mit (?:kissen)?füllung|mit kissen|innenkissen|und kissen(?:kern|füllung)?)$/i;
const istKissen = (p) => /kissen/i.test(p.title || '') && !/auto|nacken|reise|stuhl|sitz|kopfkissen|schwanger|still|yoga|heiz|haustier|hund|katze/i.test(p.title || '');
function kissenWert(v) {
  const bezug = NUR_BEZUG.test(v), voll = !bezug && MIT_FUELLUNG.test(v) && !/bezug/i.test(v);
  if (!bezug && !voll) return null;
  const r = v.replace(bezug ? NUR_BEZUG : MIT_FUELLUNG, '').replace(/-(?=\d{2} ?[x×] ?\d{2})/g, ', ').replace(/(\d{2,3}) ?[x×] ?(\d{2,3})(?: ?(cm))?/gi, (m, x, y, c) => `${x} × ${y}${c ? ' cm' : ''}`).replace(/(Quadratisch|Rechteckig|Rund)es$/, '$1').trim(), e = bezug ? 'nur Bezug' : 'mit Füllung';
  return r ? `${r}, ${e}` : e[0].toUpperCase() + e.slice(1);
}
/** Wörter, die je nach Ware etwas anderes heissen: «Milan» ist bei Schuhen Beige-Blau (米蓝), bei Uhren das Milanaise-Band; «Zone4» sind Heizzonen. */
function jeWare(v, p) {
  if (/^Milan$/i.test(v)) return /Shoes/.test(p.category?.fullName || '') ? 'Beige-Blau' : istUhr(p) ? 'Milanaise-Band' : v;
  const kat = p.category?.fullName || '';
  if (/^Ginger$/i.test(v) && /^(?:Apparel|Luggage)/.test(kat)) return 'Ingwergelb';
  if (/^(?:Moon|Ocean|Ginger|Lemon|Cherry)$/i.test(v) && /Shoes/.test(kat)) return v;
  if (/^(?:one|two|three|four)$/i.test(v) && /Slipcovers/.test(kat)) return `${EN_ZAHL[v.toLowerCase()]}-Sitzer`;
  if (EU_NORM.test(v) && !/^Apparel|Shoes|Clothing/.test(p.category?.fullName || '')) { const r = v.replace(EU_NORM, ''); return r ? `${auswahlWert(r)}, EU-Stecker` : 'EU-Stecker'; }
  const z = /heiz|wärme/i.test(p.title || '') && /^(.*?)[ ,]*Zone ?(\d{1,2})$/.exec(v);
  return z ? `${z[1] ? `${z[1]}, ` : ''}${z[2]} Heizzonen` : null;
}
export const istUhr = (p) => /Jewelry > Watches$/.test(p.category?.fullName || '');
/** Änderungen für alle Auswahlen eines Artikels: [{option, alt, neu}]. Gibt es den neuen Namen schon, bleibt der alte (Shopify lehnt doppelte ab). */
export function auswahlDeutsch(p) {
  const uhr = istUhr(p), aus = [];
  for (const o of p.options || []) {
    const jetzt = [...(o.values || [])];
    const kissen = istKissen(p) && jetzt.some((v) => NUR_BEZUG.test(v)) && jetzt.some((v) => !NUR_BEZUG.test(v) && MIT_FUELLUNG.test(v));
    jetzt.forEach((v, i) => {
      const n = (kissen && kissenWert(v)) || (jeWare(v, p) ?? auswahlWert(v, { uhr }));
      if (n === v || jetzt.some((x, k) => k !== i && x.toLowerCase() === n.toLowerCase())) return;
      jetzt[i] = n; aus.push({ option: o.name, alt: v, neu: n });
    });
  }
  return aus;
}
