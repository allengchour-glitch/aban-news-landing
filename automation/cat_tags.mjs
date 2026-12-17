// Gemeinsamer Kategorie-Tag-Mapper (2026-07-10) — löst «sauber sortieren»: mappt Produkt-Text
// (DE-Titel + EN-Name + Suchbegriff) auf die Tags, die die Smart-Collections wirklich matchen.
// Wortgrenzen beachten (GEHIRN 9b: kurze Wörter wie hut/ring/fan verankert, sonst Schutz/Reinigung/Elefant-Falle).
// Nur EXISTIERENDE Collection-Tags verwenden (siehe /tmp/colls.json Taxonomie).
// ⚠️ ZWEI KOMPOSITUM-FALLEN, die 20 Spielzeugfahrzeuge falsch einsortiert haben (11.08.2026):
//   «Anhänger»  → Schmuck-Anhänger UND Traktor-Anhänger. 11 BRUDER-/John-Deere-/Fendt-Modelle
//                 landeten so in der Halsketten-Kollektion.
//   «Cat»       → Katze UND Caterpillar. 9 Bagger und Kettendozer galten als Haustierbedarf.
// Beides sind keine Regex-Fehler im engeren Sinn — die Wörter sind wirklich mehrdeutig. Nur
// der Zusammenhang entscheidet, und der steht im Titel. Trifft eines dieser Muster, wird das
// betroffene Schlagwort übersprungen (Regel 9b: deutsche Wortformen mitdenken).
// 29.09.2026: 11 weitere Modelle standen trotz Wache in der Halsketten-Kollektion — «Joskin Wannenkippanhänger»,
// «Land Rover Defender, Einachsanhänger», «RAM 2500 … mit Anhänger», «Massey Ferguson …». Marken und Anhänger-Komposita
// fehlten. Ausserdem: «Schlüsselanhänger» und «Anhänger für Hunde» sind kein Halsschmuck.
import { readFileSync as _lies } from 'node:fs';

// ── HEIL-SCHMUCK (13.10.2026) ─────────────────────────────────────────────────────────────────
// Schmuck, der seiner ART nach als Therapie-Artikel verkauft wird (Magnettherapie, Lymph, Abnehm, Terahertz, Germanium,
// negative Ionen …) bekommt beim Import «nicht-bewerben» + «heilschmuck» → Social-Poster überspringen ihn sofort,
// google_sperrtags_durchsetzen nimmt ihn täglich aus Google und allen Werbekanälen; der Laden bleibt. Material (Kupfer,
// Titan, Magnetverschluss) ist KEIN Grund. Regel + Kanarien EINMAL in data/heilschmuck_regel.json (Bestand-Zwilling:
// google_sperrliste.ist_heilschmuck). Hier läuft der Text inkl. englischem Lieferantennamen («Magnetic Therapy Bracelet»).
const _HS = JSON.parse(_lies(new URL('../data/heilschmuck_regel.json', import.meta.url), 'utf8'));
const HEILSCHMUCK_SCHMUCK = new RegExp(_HS.schmuck), HEILSCHMUCK_HEIL = new RegExp(_HS.heil), HEILSCHMUCK_NICHT = new RegExp(_HS.nicht);
export function istHeilschmuck(text) {
  const s = normTitel(text);
  return HEILSCHMUCK_SCHMUCK.test(s) && HEILSCHMUCK_HEIL.test(s) && !HEILSCHMUCK_NICHT.test(s);
}

// ── DESINFEKTION / STERILISATION (05.12.2026, Task #85) ───────────────────────────────────────
// UV-C-/Ozon-/Sterilisationsgeräte = Biozid-/Gesundheitsaussage + Sicherheitsware: raus aus Google UND den Werbekanälen, der Laden bleibt
// kaufbar (Betreiber-Linie «kaufbar lassen»). Bisher taggte NUR der Durchsetzer (google_sperrtags_durchsetzen, alle paar Stunden, Schranke
// oft 45 min voll) — neue Ware stand bis dahin in allen sechs Kanälen. Jetzt wird sie mit dem Tag geboren (+ «heilversprechen-risiko», das
// kennt das Google-Schaufenster auf main), und cj_sku_import veröffentlicht sie nur in Onlineshop + Shop. Regel + Kanarien EINMAL in
// data/desinfektion_regel.json (Bestand-Zwilling: google_sperrliste.ist_desinfektion). Hier läuft der Text inkl. englischem Lieferanten-
// namen («UVC Sterilizer», «Ozone Generator»); rohe Schreibung, KEINE normTitel (die Regel enthält Umlaute).
const _DF = JSON.parse(_lies(new URL('../data/desinfektion_regel.json', import.meta.url), 'utf8'));
const DESINFEKTION_JA = new RegExp(_DF.muster, 'i'), DESINFEKTION_NICHT = new RegExp(_DF.nicht, 'i');
export const DESINFEKTION_TAGS = ['google-kanal-desinfektion', 'heilversprechen-risiko'];
export function istDesinfektion(text) {
  const s = String(text || '');
  return DESINFEKTION_JA.test(s) && !DESINFEKTION_NICHT.test(s);
}

const FAHRZEUG = /traktor|bagger|lkw|kipper|dozer|lader|schlepper|maehdrescher|bruder|john deere|fendt|claas|case ih|new holland|caterpillar|bworld|roadmax|beregnung|frontlader|teleskoplader|massey|joskin|land rover|defender|\bram \d|\bjeep\b|(?:wannenkipp|bordwand|fass|pferde|einachs|tank|holztransport|hakenlift|tieflade|vieh|ballen|abroll|mulden|rucke)anhanger|(?:transport|kipp)-?anhanger|fliegl|krampe/;

// ── BELEUCHTUNG (23.09.2026, Audit-Befund 2) ─────────────────────────────────────────────────
// Die alte Regel `/\blampe\b|leuchte|beleuchtung|projektor|nachtlicht|led.?strip|lichterkette/`
// war in BEIDE Richtungen falsch (gemessen: Kollektion sub-beleuchtung 31 aktiv, 6 fachfremd,
// 163 aktive Produkte mit Tag `lampe` fehlten):
//   zu eng:  `\blampe\b` findet «Tischlampe», «Wandlampe», «Nachttischlampe» NICHT — im Kompositum
//            steht vor «lampe» kein Wortanfang (Regel 16d, dieselbe Falle wie «Damenuhr»).
//   zu weit: nacktes `leuchte` traf «LEUCHTEndes Hai-T-Shirt», «leuchtende LED-Mütze», das Gamepad
//            «mit Leuchteffekten» und die BRUDER-«Rundumleuchte» (Spielzeug); nacktes `projektor`
//            trifft Video-Beamer, nacktes `beleuchtung` den «Schminkspiegel mit LED-Beleuchtung».
// Neu: (1) positiv nur Lampen-Komposita (…lampe), benannte Leuchten-Komposita, Lichterketten,
//      Nachtlichter, Leuchtmittel und Sternenhimmel-/Stimmungsprojektoren;
//      (2) entschieden wird am KOPF des Titels (Text vor « mit »/« with »): «Ladegerät mit
//      Tischlampe» ist ein Ladegerät, «Tischlampe mit Wireless-Charger» eine Lampe;
//      (3) Ausschluss für Lampen, die keine Wohn-/Gartenbeleuchtung sind (Taschen-, Stirn-,
//      Velo-, Nagel-, Mücken-, Wärme-, Pflanzenlampe, Spielzeug, Diffuser, Auto, Foto).
// Kanarienvögel: `node automation/cat_tags.mjs --test` (muss «OK» melden).
export const BELEUCHTUNG_JA = new RegExp([
  'lampen?\\b', '\\blamps?\\b', 'lampenschirm',
  '\\bleuchte\\b',
  '(?:wand|decken|tisch|steh|pendel|hange|garten|solar|nachttisch|schreibtisch|lese|aussen|wege|boden|spiegel|bett|nacht|kristall|sensor|akku|klemm|schrank|design|einbau|stimmungs|garagen|scharnier|strassen|unterbau)-?leuchten?\\b',
  // Beleuchtung nur als Kompositum mit Ort/Art — nacktes «Beleuchtung» steht an Spiegeln, Headsets, Puzzles
  '(?:wand|decken|garten|aussen|innen|weihnachts|streifen|schrank|unterbau|stimmungs|ambiente|solar|terrassen|balkon)-?beleuchtung',
  'kronleuchter', 'nachtlicht', 'lichterkette', 'led[\\s-]?kette', 'led.?strip', 'led[\\s-]?streifen', 'led[\\s-]?band\\b',
  'led[\\s-]?leisten?\\b', 'lichtleiste', 'stimmungslicht', 'neonlicht', 'neon-?schild', 'leuchtschild',
  'led[\\s-]?kerzen?\\b', 'led[\\s-]?laterne', '(?:solar|garten)-?fackel', 'gluhbirne', 'leuchtmittel', 'led[\\s-]?rohre',
  'einbaustrahler', 'deckenstrahler', 'led[\\s-]?strahler',
  'projektionsl(?:ampe|icht)', 'planetarium',
  '(?:sternen|sternenhimmel|galaxy|galaxie|sunset|sonnenuntergang|ocean|nordlicht|aurora)[\\s-]*(?:licht-?)?projektor',
  'projektor.{0,40}(?:sternenhimmel|nachtlicht|stimmungslicht)',
  'night.?light', 'string.?lights?', 'fairy.?lights?', 'star.?projector', 'galaxy.?projector',
].join('|'));
export const BELEUCHTUNG_NEIN = new RegExp([
  'taschenlampe', 'stirnlampe', 'kopflampe', 'helmlampe', 'fahrrad', '\\bvelo(?!urs)', '\\bbike\\b',
  'mountainbike', 'nachtfahr', '\\brad\\b', 'nagel(?:lampe|trockner|lack|design|studio|gel|pflege)',
  'fur nagel', '\\bnail', 'lichthartung', 'gel-?lack', 'mucken', 'moskito', 'mosquito', 'insekt',
  'warmelampe', 'warme-?lampe', 'heizlampe', 'hitzelampe', '\\bheat\\b', 'infrarot', 'rotlicht',
  'phototherap', 'desinfektion', 'sterilis', '\\buv\\b', 'pflanzenlampe', 'pflanzenlicht', '\\bgrow\\b',
  'anzucht', 'wunderlampe', 'aladd?in', 'bausatz', 'bausteine', 'lernspielzeug', 'spielzeug',
  '\\btoys?\\b', 't-?shirt', 'mutze', 'gamepad', 'controller', 'rundumleuchte', 'blaulicht',
  'diffuser', 'luftbefeuchter', 'befeuchtung', 'humidifier', '\\baroma', 'duftlampe', 'ollampe',
  'kerosin', 'petroleum', 'brillenlampe', 'rollleine', 'powerbank', 'smartwatch', 'kamera',
  '\\bradio\\b', 'laderegler', 'kostum', 'angeln', '\\bangel\\b', 'fischer\\b', 'flashlight',
  'head.?lamp', 'headlight', 'torch', 'curing', '\\bauto\\b', '\\bkfz\\b', '\\bcar\\b', 'foto',
  'video', 'ringlicht', 'selfie', 'braunungs', 'aquarium', 'terrarium', 'bundle', '\\bbox\\b',
  'pullover', 'hoodie', 'sweatshirt', 'jacke', 'kleid\\b', 'socken', 'schuhe?\\b', 'sneaker',
  'haarreif', 'haarband', 'stirnband', 'halsband', 'ohrring', 'handschuh',
  // Nachtrag nach dem ersten Trockenlauf über 51'000 aktive Titel (23.09.): Nagel-, Velo-, Stirn-,
  // Reptilien- und Bastelware, die ein Lampen-Wort trägt
  '\\bnagel\\b', 'nageldesign', 'trockn', '\\bmtb\\b', 'kopfmontiert', '\\bzoom\\b', 'basking', 'reptil',
  'schildkrot', 'turtle', 'dimmer fur', 'diamond painting', '\\bdiy\\b', '\\brc\\b', 'deko-?set', 'partydeko',
  'camping', '\\bjagd', 'selbstverteidigung', 'taktisch',
].join('|'));

/** Normalisiert wie catTags (klein, Umlaute ohne Punkte: ä→a, ü→u). */
// Masken, die keine Hautpflege sind (Schutz, Sport, Kälte, Verkleidung). Läuft auf normTitel (ohne Umlaute).
export const MASKE_NICHT_HAUT = /atemschutz|staub|\bffp[123]\b|\bkn95\b|\bn95\b|aktivkohle|schutzfilter|schutzmaske|vollgesichtsmaske|gasmaske|trainingsmaske|sauerstoffbarriere|hohentraining|sportmaske|airsoft|paintball|stahlgitter|skimaske|sturmhaube|balaclava|fahrrad|\bvelo(?!urs)|radfahren|ohrenschlaufe|ohrhaken|baumwollmaske|kostum|cosplay|halloween|horror|zombie|totenkopf|\bskull\b|clown|\blatex maske|tiermaske|steampunk|fasnacht|karneval|maskerade|venezian|dia de los|glitzernde gesichtsmaske|gesichtsschutz(?! ?(?:creme|lotion|fluid|spray|stick|gel))|gesichtsschild|visier|mundschutz|diamant.?mask|strass.?mask|\blatex\b|latexmask|grusel|party.?mask|\bvr\b|\bquest [23]\b/;
// 16.12.2026 erweitert (Ski-Gesichtsschutz/Balaclava, Strass-/Diamant-Partymaske, Gesichtsschild, Latex-Kopfmaske, VR-Polster); Bericht dropship/HAUTPFLEGE-MASKEN-1612.md
export function istMaskeNichtHaut(text) { return MASKE_NICHT_HAUT.test(normTitel(text)); }
export function normTitel(text) {
  return ' ' + (text || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '') + ' ';
}

// Produkttypen, die eine «Lampe» sicher als Nicht-Beleuchtung ausweisen («Schnelltrocknende
// LED-Lampe» = Nageldesign). Bewusst eng: «Basteln & DIY» steht auch an echten LED-Streifen.
export const BELEUCHTUNG_TYP_NEIN = /nagel|partydeko|kostum|spielzeug|camping|\bauto/;

/** true = Wohn-/Gartenbeleuchtung. Entscheidet am Titel-Kopf (vor « mit »), Ausschluss am ganzen Text.
 *  `typ` (productType, optional) zählt nur über BELEUCHTUNG_TYP_NEIN. */
export function istBeleuchtung(text, typ = '') {
  const s = normTitel(text);
  const kopf = s.split(/\s(?:mit|with)\s/)[0];
  return BELEUCHTUNG_JA.test(kopf) && !BELEUCHTUNG_NEIN.test(s) && !BELEUCHTUNG_TYP_NEIN.test(normTitel(typ));
}

// ── PARFUM (23.09.2026, Audit-Befund 13) ────────────────────────────────────────────────────
// Nacktes `duft` machte aus «Boden-Reinigungstücher mit Frischeduft» und «Nagellack mit
// Aprikosenduft» Parfum (Kollektion parfum-duefte, Regel TAG=parfum). Jetzt nur echte
// Duft-Bezeichnungen; Raum-, Auto- und Kerzendüfte bleiben draussen.
export const PARFUM_JA = /parfum|eau de (?:parfum|toilette|cologne)|\bcologne\b|\bedt\b|\bedp\b|body.?mist|\bperfume\b|(?:herren|damen|unisex)duft|duftwasser/;
export const PARFUM_NEIN = /\bauto\b|\bcar\b|lufterfrischer|diffuser|duftstab|kerze|raumduft|reinig|nagel|waschmittel|weichspul|parfumflasche|parfum-?flasche|zerstaub|atomizer|probenflasche|\bleer|geschenkset|uhr\b|portemonnaie|brieftasche|duftol|atherisch|aetherisch/;

// ── SAISON (02.10.2026, 12-Tage-Plan Tag 2) ────────────────────────────────────────────────
// Startseiten-Reihe «Halloween» (Kollektion `halloween`, Regel Tag = halloween) bekam seit dem Grind-Neustart keine
// CJ-Neuware: nur Fortura/BigBuy setzten das Tag. Bewusst NUR auf dem TITEL (+ EN-Lieferantenname), nicht auf dem
// Suchbegriff — «halloween decoration» liefert auch neutrale Lampen und Kissen. Bestand: automation/saison_tags_nachtragen.py
// (gleiche Regel, Tageswächter).
export function saisonTags(titel, nameEn = '') {
  const s = normTitel(titel + ' ' + nameEn);
  const t = /halloween/.test(s) ? ['halloween'] : [];
  // 12.10.2026: Spiegel von saison_tags_nachtragen.py (Advent) — 12 Kalender standen ausserhalb der Kollektion.
  // Halloween-/Eid-Countdowns und Beauty-Kalender nie (die Kollektionsregel schliesst «Beauty» aus).
  if (/advent-?s?kalender|weihnachtskalender|weihnachts-?countdown|schlittenkalender|advent calendar|christmas countdown/.test(s)
      && !/halloween|\beid\b|ramadan|beauty/.test(s)) t.push('adventskalender');
  return t;
}

export function catTags(text) {
  const s = ' ' + (text || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '') + ' ';
  const istFahrzeug = FAHRZEUG.test(s);
  const out = new Set();
  const R = [
    // Schmuck
    [/ohrring|ohrhanger|creol|creyol|ohrstecker|earring/,        ['ohrringe', 'schmuck', 'damen']],
    // ⌚ 17.12.2026 (dropship/UHREN-ARMBAND-1712.md): «Quarzuhr mit Holzarmband» bekam kategorie-armband (Uhr als Armband-Schmuck), «Uhrenarmband» ebenso,
    // und KEIN uhr-Tag («\buhr\b» verpasst Quarzuhr/Automatikuhr). Armband-Schmuck nur ohne Uhr-Wort; Uhr-Komposita ja, Sand-/Spiel-/Eieruhr nein.
    [/^(?!.*(?:uhr|watch))(?:.*(?:armband(?!uhr)|armreif|bracelet|\banklet\b|fusskett))/,      ['kategorie-armband', 'schmuck']],
    // Rest 17.12.: Wand-/Tisch-/Küchenuhr und Wecker sind Raumuhren, kein Schmuck (uhr → Kollektion herrenuhren-schmuck) — wie raumuhr in data/uhren_titel_regel.json.
    [/armbanduhr|damenuhr|herrenuhr|kinderuhr|unisex.?uhr|\buhr\b|\b(?!sand|spiel|eier|wand|tisch|schreibtisch|kuchen|stand|kuckucks|kamin|bahnhofs)[a-z]{3,}uhr\b|\bwatch\b|smartwatch/, ['uhr', 'schmuck']],
    [istFahrzeug ? /halskette|necklace|collier|choker/ : /halskette|\bkette\b|necklace|(?<!schlussel)anhanger(?! fur (?:hunde|haustiere|katzen))|collier|choker|\btassel\b/, ['kategorie-halskette', 'schmuck']],
    [/\bring\b|siegelring|damenring|herrenring|verlobungsring|ehering/, ['schmuck', 'damen']],
    [/perlen|pearl/,                                             ['schmuck', 'perlen']],
    // Eyewear
    [/sonnenbrill|sunglass/,                                     ['sonnenbrille']],
    // Schuhe
    [/sandal|espadril|flip.?flop|zehentrenner/,                 ['sandalen', 'schuhe', 'damen']],
    [/(?<!hand|ti)schuh|sneaker|stiefel|\bboots\b|loafer|laufschuh|wanderschuh|turnschuh/, ['schuhe']],
    // Taschen & Lederwaren
    [/\btote\b|handtasche|umhangetasche|crossbody|shopper|clutch|schultertasche|\btasche\b|rucksack|backpack/, ['damen-taschen']],
    [/geldborse|\bwallet\b|portemonnaie|kartenetui/,            ['Wallet']],
    // Gurtel: nicht hier, sondern unten (istGuertel) — «Wollmantel mit Gürtel» ist ein Mantel (05.10.2026).
    [/\bcap\b|\bmutze\b|\bhut\b|beanie/,                        ['Hut']],
    // Beauty & Wellness
    [/gesichtsreiniger|reinigungsburste|\bserum\b|hautpflege|gesichtscreme|anti.?aging|cleanser|\btoner\b|gesichtsmaske/, ['beauty', 'hautpflege']],
    [/massage|massager|gua.?sha|jade.?roll|akupress|augen.?massag/, ['beauty', 'wellness']],
    [/wimper|lippenstift|nagel|makeup|make.?up|lidschatten|foundation/, ['beauty']],
    // Parfum + Beleuchtung: nicht mehr hier, sondern unten nach der Schleife (PARFUM_JA/-NEIN,
    // istBeleuchtung) — beide brauchen einen Ausschluss bzw. den Titel-Kopf.
    // Home / Küche / Deko
    [/diffuser|\baroma\b|duftkerze/,                            ['home', 'deko', 'wellness']],
    [/\bkuche\b|kitchen|kuchengerat|gemuseschneider|zwiebelschneider|\bschaler\b|obstschneider/, ['home', 'küche']],
    [/\bdeko\b|\bvase\b|\bkerze\b|bilderrahmen|wandbild/,       ['home', 'deko']],
    [/trinkflasche|water.?bottle|thermobecher|thermosflasche/, ['home']],
    [/\bbesen\b|schaber|wischer|\bmop\b|reinigungstuch|putztuch|fussel/, ['home']],
    // Fitness / Outdoor
    [/\byoga\b|widerstandsband|resistance.?band|\bhantel\b|fitness/, ['fitness']],
    [/camping|\bzelt\b|wandern/,                                ['outdoor', 'camping']],
    [/sonnenschirm|gartenmoebel|liegestuhl|hangematte|\bgrill\b|\bgarten\b|\bbalkon\b|blumentopf|blumenkasten|ubertopf|pflanzentopf|pflanzkubel|\bpflanze\b(?!nmuster)|pflanzen(?!muster)|rankgitter|blumenampel|hangepflanz|bewasserung|giesskanne|giess|vogelhaus|vogelfutter|vogeltrank|windspiel|windlicht|solarleuchte|solarlampe|solar.?licht|gartenzwerg|gartendeko|krautergarten|krauterbeet|krautertopf|blumenkasten/, ['outdoor', 'garten']],
    [/luftmatratze|schwimmreif|pool\b|planschbecken|strandtuch/, ['strand', 'sommer']],
    [/haarmaske|shampoo|haaroel|haarspulung|conditioner|haarkur/, ['beauty']],
    // Sommer / Ventilator
    [/ventilator|\blufter\b|halsventilator|stehventilator/,     ['gadget', 'sommer']],
    // Auto / Handy / Gadget
    [/\bauto\b|\bkfz\b|autozubehor/,                            ['auto']],
    [/\bhandy\b|\bphone\b|telefon|airpod|kopfhorer|earbud|ladegerat|ladekabel|smartwatch/, ['gadget']],
    // Haustier / Baby
    [istFahrzeug ? /\bhund\b|\bkatze\b|haustier/ : /\bhund\b|\bkatze\b|haustier|\bdog\b|\bcat\b|\bpet\b/,     ['haustier']],
    [/\bbaby\b|kleinkind|sabbertuch|schnuller/,                 ['baby', 'kinder']],
    // Herren-Grooming
    [/bartschneider|haarschneider|rasierer|bartpflege|trimmer/, ['herren']],
    // Geschlecht (breit, für „Für Ihn/Für Sie")
    [/\bherren\b|\bmanner\b|\bmens\b|\bmann\b/,                 ['herren']],
    // 04.10.2026: eigene Kollektionen (Semrush CH: «diamond painting» 8'100/Mt, «malen nach zahlen» 5'400/Mt) — Tag = Kollektionsregel.
    [/malen nach zahlen|paint(?:ing)? by numbers?/,              ['malen-nach-zahlen']],
    [/diamond.?painting|diamant.?malerei|diamantmalerei/,       ['diamond-painting']],
    [/\bdamen\b|\bfrauen\b|\bwomen\b|\bwomens\b/,               ['damen']],
  ];
  for (const [re, tags] of R) if (re.test(s)) tags.forEach(t => out.add(t));
  // 15.12.2026: «gesichtsmaske» traf auch Staub-/Atemschutz-, Sport-, Velo-/Ski- und Kostümmasken → 30 standen in
  // hautpflege-tools/-skincare (Bericht dropship/HAUTPFLEGE-MASKEN-1512.md). Solche Masken sind keine Hautpflege.
  if (out.has('hautpflege') && istMaskeNichtHaut(s)) { out.delete('hautpflege'); if (![...R].some(([re, t]) => !t.includes('hautpflege') && t.includes('beauty') && re.test(s))) out.delete('beauty'); }
  if (PARFUM_JA.test(s) && !PARFUM_NEIN.test(s)) { out.add('beauty'); out.add('parfum'); }
  if (istBeleuchtung(text)) out.add('beleuchtung');
  if (istGuertel(s)) out.add('Gurtel');
  if (istHeilschmuck(text)) { out.add('nicht-bewerben'); out.add('heilschmuck'); }   // 13.10.2026, data/heilschmuck_regel.json
  if (istDesinfektion(text)) DESINFEKTION_TAGS.forEach(t => out.add(t));            // 05.12.2026, data/desinfektion_regel.json
  return [...out];
}

// ── GÜRTEL (05.10.2026, Prüferbefund Kollektion `guertel`, Regel TAG=Gürtel) ────────────────────────────
// Die alte Regel `/\bgurtel\b|\bbelt\b/` lief über Titel + EN-Name und traf jedes «… mit Gürtel»: 17 von 44
// aktiven Produkten der Kollektion waren Mäntel, Kleider, Rock, Jumpsuit, Bluse, Baskenmütze, Stiefel, Strandtasche,
// Brillenetui, Akku-Gürtel und Kostüm-Teile. Entschieden wird jetzt am KOPF (Text vor « mit »/« und »/« with »/« and »),
// wie bei der Beleuchtung; dazu ein Ausschluss für Gürtel-Komposita, die keine Gürtel sind.
const GUERTEL_NEIN = /etui|tasche|\bbag\b|akku|stiefel|\bboots?\b|lederhose|weihnachtsmann|pirat|mutze|kostum|costume/;
export function istGuertel(s) {
  const n = ' ' + (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '') + ' ';
  const kopf = n.split(/\s(?:mit|und|with|and)\s/)[0];
  return /\bgurtel\b|\bbelt\b/.test(kopf) && !GUERTEL_NEIN.test(kopf);
}

// ── Kanarienvögel (23.09.2026): `node automation/cat_tags.mjs --test` ────────────────────────
// Jede Änderung an BELEUCHTUNG_*/PARFUM_* zuerst hier gegenprüfen (Regel 9b). Beide Richtungen:
// was hinein MUSS und was draussen bleiben MUSS — echte Titel aus dem Shop.
const KANARIEN_BELEUCHTUNG = {
  ja: ['LED-Tischlampe', 'Wandlampe', 'Nordische Nachttischlampe aus massivem Holz mit Ambientebeleuchtung',
       'Stille Deckenlampe mit Holzfurnier für Esszimmer und Schlafzimmer', 'Memphis Glas-Hängelampe',
       'Minimalistische Nachttisch-Pendelleuchte', 'Silberfarbene Metall Tischleuchte',
       'Sternenhimmel-Projektor «Galaxy» · LED-Nachtlicht', 'LED Solar-Lichterkette XL – 8 Leuchtmodi',
       'Phantom Tischlampe mit Wireless Charger', 'Solar-Gartenleuchte «Lumio» · Aluminium, automatisch ☀️',
       'UFO Kristall-Salzlampe', 'Monitor-Lichtleiste mit Bewegungssensor', 'Minimal-Kronleuchter',
       'Galaxy Aurora LED-Projektor 360° · Sternenhimmel & Nordlicht', 'Kerzenwärmer-Lampe «Fiore»', 'LED Röhre Philips 30 W',
       'Wanduhr-Lampe', 'Deckenventilator-Lampe «Light Luxury»', 'Solar-Gartenlichterkette',
       'Deformierbare LED-Garagenleuchte, 60W', 'Solar Wandbeleuchtung', 'LED-Scharnierleuchte für Schränke'],
  nein: ['Leuchtendes Hai-T-Shirt für Kinder', 'BRUDER Zubehör Rundumleuchte', 'NS21 RGB-Gamepad mit Leuchteffekten',
         'Wintermütze für Kinder leuchtende LED Weihnachten', 'Mini USB-Taschenlampe – Edelstahl',
         'UV/LED Nagellampe für Gel-Nägel', 'USB-LED-Stirnlampe mit 4 Modi', 'Wärmelampe für Nutz- und Haustiere',
         'Kabellose Qi-Ladestation mit Tischlampe', 'Aroma Diffuser Holzoptik 400ml – Ultraschall Luftbefeuchter mit 7 LED-Farben',
         'Premium Home Wellness Bundle · Diffuser + 6 ätherische Öle + Salzlampe', 'Mini Beamer Projektor 4K Heimkino',
         'Schminkspiegel mit LED-Beleuchtung', 'Aladins Wunderlampe', 'Smart-Anzuchtset mit LED-Pflanzenlampe',
         'Eulen-Tischlampe Bausatz für Kinder', 'USB Sternenhimmel Projektionslampe fürs Auto',
         'Tragbare elektrische Mückenlampe', 'Wasserdichte LED-Fahrradlampe mit Griffmontage', 'Velo-Stirnlampe mit 600 Lumen',
         'Fairy Light Luxury Crystal Wear Nägel', 'LED Nagel Lampe für Gel Nägel', 'Turtle-Basking-Lampe', 'Wasserdichte MTB-Lampe',
         'Kopfmontierte LED-Lampe mit Aufladefunktion', 'Dimmer für zweifarbige LED Lichtleisten', 'RC Pterosaurus Nachtlicht',
         'DIY Diamond Painting Nachtlicht «Jahreszeitenbaum»', 'Deko-Set Glitzer-Kronleuchter · 17-teilig',
         'Creative Gaming-Headset mit Beleuchtung', 'Herren Quarzuhr, wasserdicht, leuchtend', 'Hundehalsband leuchtend',
         'Mini HD LED Heimkino-Projektor', 'Leuchtende Kinderschuhe mit Klettverschluss', '3D Acryl Notiztafel mit LED-Beleuchtung'],
};
const KANARIEN_GUERTEL = {
  ja: ['Vintage Wildleder-Gürtel mit Dornschliesse', 'Stylischer Jeans-Gürtel für Damen', 'Vielseitiger Damen-Gürtel aus Rindsleder',
       'Elastischer Herren-Gürtel mit Automatikschliesse', 'Punk-Gürtel mit Nieten und Pailletten', 'Schmaler Echtleder-Gürtel für Damen',
       'Gedoppelter Vollnarbenleder-Gürtel mit Kreuzmuster', 'Damen Heavy-Duty Spitzen-Gürtel mit Rüschen', 'Vintage Vollnarbenleder-Gürtel',
       'Funktionaler Utility-Gürtel für Herren'],
  nein: ['Damen Wollmantel mit Gürtel und Stehkragen', 'Midilanger Wollmantel mit Gürtel', 'Damen Midi-Rock mit Print und Gürtel',
         'Elegantes V-Neck Kleid mit Gürtel', 'Eleganter Workwear-Jumpsuit mit Gürtel', 'Langarmbluse mit Gürtel und 3D-Effekt',
         'Baskenmütze im Leo-Look mit Nieten und Gürtel', 'Gürtel-Brillenetui aus Mikrofaser', 'Tragbarer Akku-Gürtel mit USB-Display',
         'Lederhose kurz mit Gürtel', 'Gürtel für Weihnachtsmann oder Pirat', 'Maxi-Kleid «Aria» · Langarm, tailliert mit Gürtel',
         'Wasserdichte Crossbody-Gürteltasche für Herren', 'Halbhohe Stiefel mit Schnallenriemen Mid-calf boots belt buckle',
         'Sommer-Strand-Tasche Summer beach bag belt'],
};
const KANARIEN_PARFUM = {
  ja: ['Blumig-fruchtiges Eau de Parfum (50ml)', 'Amber Wood Eau de Cologne für Herren', 'Desert Rose Parfüm Spray für Damen',
       'Holzduft-Parfum', 'Langanhaltender Parfum Balsam für Damen', 'Parfüm-Öl Middle East Dubai'],
  nein: ['Boden-Reinigungstücher mit Frischeduft (12 Stk.)', 'Abziehbarer Nagellack mit Aprikosenduft (10ml)',
         'Auto-Duft-Clip «Woody» · edler Holz-Lufterfrischer', 'Reed-Diffuser «Aroma» – Duftstäbchen ohne Flamme',
         'Rosen-Duftkerzen «Rosé» · Deko-Kerzen Set', 'Luxus Auto Parfüm Spray', 'Geschenkset: Quarzuhr, Portemonnaie & Parfum'],
};
if (process.argv[1] && process.argv[1].endsWith('cat_tags.mjs') && process.argv.includes('--test')) {
  let fehler = 0;
  const pruefe = (name, liste, soll, fn) => liste.forEach(t => {
    if (fn(t) !== soll) { fehler++; console.log(`FALSCH ${name} soll=${soll}: ${t}`); }
  });
  pruefe('beleuchtung', KANARIEN_BELEUCHTUNG.ja, true, istBeleuchtung);
  pruefe('beleuchtung', KANARIEN_BELEUCHTUNG.nein, false, istBeleuchtung);
  const hatParfum = t => catTags(t).includes('parfum');
  pruefe('parfum', KANARIEN_PARFUM.ja, true, hatParfum);
  pruefe('parfum', KANARIEN_PARFUM.nein, false, hatParfum);
  const hatGuertel = t => catTags(t).includes('Gurtel');
  pruefe('guertel', KANARIEN_GUERTEL.ja, true, hatGuertel);
  pruefe('guertel', KANARIEN_GUERTEL.nein, false, hatGuertel);
  // ⌚ 17.12.2026 Uhr ≠ Armband-Schmuck (Komposita): Uhren und Uhrenarmbänder nie kategorie-armband; Uhr-Komposita bekommen uhr.
  const hatArmband = t => catTags(t).includes('kategorie-armband'), hatUhr = t => catTags(t).includes('uhr');
  pruefe('armband', ['Edelstahl-Armband für Damen', 'Herren-Gliederarmband aus Titanstahl', 'Perlen-Armreif', 'Smart Bracelet Set'], true, hatArmband);
  pruefe('armband', ['Quarzuhr mit Holzarmband', 'Silikon-Uhrenarmband', 'Armbanduhr für Herren', 'Herrenuhr mit Edelstahlarmband, rund',
    'Armband für Apple Watch mit Strass'], false, hatArmband);
  pruefe('uhr', ['Quarzuhr mit Holzarmband', 'Mechanische Herren-Automatikuhr', 'Armbanduhr für Herren', 'Holz-Quartz-Uhr', 'Smartwatch S16'], true, hatUhr);
  pruefe('uhr', ['Sanduhr aus Holz', 'Spieluhr mit Ballerina', 'Eieruhr aus Edelstahl', 'Silikon-Uhrenarmband', 'Edelstahl-Armband für Damen'], false, hatUhr);
  // Rest 17.12.: Raumuhren ohne uhr/schmuck, «Tischuhr» ist kein Schuh; Sportuhr mit Wecker bleibt Uhr
  pruefe('uhr', ['Runde Wanduhr aus Holz', 'Retro Tischuhr – verschiedene Stile', 'Digitaler Wecker mit LED-Anzeige', 'Magnetische Küchenuhr ohne Bohren',
    'Minimalistische Schreibtischuhr für Kinder'], false, hatUhr);
  pruefe('uhr', ['Digitale Herren-Sportuhr mit Wecker und Stoppuhr'], true, hatUhr);
  pruefe('schuh', ['Retro Tischuhr – verschiedene Stile', 'Tischuhren-Set'], false, t => catTags(t).includes('schuhe'));
  pruefe('schuh', ['Laufschuhe für Herren', 'Damen-Schuhe aus Leder'], true, t => catTags(t).includes('schuhe'));
  // Heil-Schmuck: dieselben Kanarien wie google_sperrliste.heilschmuck_kanarien() (py=js)
  for (const [t, soll] of _HS.kanarien) if (istHeilschmuck(t) !== soll) { fehler++; console.log(`FALSCH heilschmuck soll=${soll}: ${t}`); }
  // Desinfektion: dieselben Kanarien wie google_sperrliste.desinfektion_kanarien() (py=js) + die Tags kommen wirklich aus catTags
  for (const [t, soll] of _DF.kanarien) if (istDesinfektion(t) !== soll) { fehler++; console.log(`FALSCH desinfektion soll=${soll}: ${t}`); }
  const dfJa = catTags('UV-Desinfektionslampe E27 UV Disinfection Lamp'), dfNein = catTags('Sprossen-Keimglas aus Glas mit Ständer');
  if (!DESINFEKTION_TAGS.every(t => dfJa.includes(t)) || DESINFEKTION_TAGS.some(t => dfNein.includes(t))) { fehler++; console.log('FALSCH desinfektion: Tags aus catTags', dfJa, dfNein); }
  // 15.12.2026 Masken: Schutz-/Sport-/Kostümmasken nicht in Hautpflege, echte Pflegemasken bleiben drin.
  const hatHaut = t => catTags(t).includes('hautpflege');
  pruefe('maske', ['Kollagen Gesichtsmaske für strahlende Haut', 'LED-Gesichtsmaske mit 7 Lichtfarben', 'Sauerstoff-Gesichtsmaske Bubble',
    'Gesichtsmaske mit Photonen-Lichttherapie', 'Aloe Vera Gesichtsmaske Tuchmaske'], true, hatHaut);
  pruefe('maske', ['Staubdichte Gesichtsmaske Schwarz', 'Gesichtsmaske mit Schutzfilter', 'Gesichtsmaske Totenkopf Clown',
    'Gesichtsmaske Dìa de los', 'Steampunk Gesichtsmaske', 'Glitzernde Gesichtsmaske', 'Fleece-Gesichtsmaske für Radfahren',
    'Wärme-Fahrrad-Gesichtsschutzmaske'], false, hatHaut);
  // 16.12.2026: Regel direkt prüfen (catTags vergibt 'hautpflege' nur bei «gesichtsmaske» u. ä. — sonst wären die Nein-Fälle trivial).
  for (const t of ['Hyaluron Tuchmaske', 'LED Gesichtsmaske', 'Seidene Schlafmaske doppelseitig', 'Kollagen Augenmaske', 'Gesichtsschutzcreme SPF 50',
    'Gesichtsschutz Creme LSF 30', 'Wiederaufladbare LED-Gesichtsmaske', 'Nasenmaske gegen Mitesser', 'Jade-Gesichtsmaske mit Massage-Effekt',
    'Pore Clear Black Mud Film Clean Maske', 'Totes Meer Schlamm Masken 4er-Pack', 'Silikon-Gesichtsmaske mit LED-Licht',
    'Velours Augenmaske zum Schlafen'])
    if (istMaskeNichtHaut(t)) { fehler++; console.log(`FALSCH maske (Pflege wäre raus): ${t}`); }
  for (const t of ['FFP2 Atemschutzmaske', 'Halloween Gruselmaske', 'Kinder Ski-Gesichtsschutz-Set', 'Farbiges Diamant-Mask', 'Strass-Maske für die Party',
    'Transparentes Gesichtsschild', 'Gesichtsvisier mit Stirnband', 'Latex Kopfmaske lila', 'VR Gesichtspolster Ersatzmaske für Quest 3', 'Mundschutz Baumwolle',
    'Karneval Augenmaske venezianisch', 'Partymaske Gold', 'Latexmaske Pferdekopf', 'Velo-Gesichtsmaske Winter'])
    if (!istMaskeNichtHaut(t)) { fehler++; console.log(`FALSCH maske (Schutz/Kostüm bliebe drin): ${t}`); }
  if (catTags('Staubdichte Gesichtsmaske Schwarz').includes('beauty')) { fehler++; console.log('FALSCH maske: beauty bleibt bei Staubmaske'); }
  // Nebenwirkungsprobe: die übrigen Regeln bleiben unverändert (Stichprobe)
  const ring = catTags('Silberner Damenring mit Zirkonia');
  if (!ring.includes('schmuck')) { fehler++; console.log('FALSCH Nebenwirkung: Ring ohne schmuck', ring); }
  console.log(fehler ? `${fehler} FEHLER` : 'OK — alle Kanarienvögel richtig');
  process.exit(fehler ? 1 : 0);
}
