/**
 * Rechtssperre: Artikel, die in der Schweiz verboten sind oder ohne Nachweis nicht verkauft werden dürfen.
 *
 * Anlass (27.12.2026): Beim Durchsehen der Taschen fiel ein Laserpointer auf. Die Suche über den ganzen Katalog fand
 * 72 aktive Artikel, die nicht in den Verkauf gehören: Radarwarner, Laserpointer, Handy-Signalverstärker, Funkgeräte mit
 * 8 bis 10 Watt, IPL- und Laser-Haarentferner, farbige Kontaktlinsen, Motorradhelme ohne ECE-Angabe, Kakerlaken-Köder …
 * Die alte Import-Prüfung kannte nur Silber, Sperr-Tags und die Sprache.
 *
 * Quellen (gelesen 27.12.2026):
 *  - Laserpointer: BAG, bag.admin.ch/de/laserpointer («Nur Klasse 1 ist in der Schweiz erlaubt», auch Anbieten verboten; V-NISSG)
 *  - IPL-Haarentferner, farbige Kontaktlinsen, Geräte gegen Fettgewebe: Swissmedic, Merkblatt «Produkte ohne medizinische
 *    Zweckbestimmung» (MepV Anhang 1, Konformität nach MDR und Schweizer Bevollmächtigter nötig)
 *  - Störsender: BAKOM, bakom.admin.ch/de/stoersender-jammer (auch Anbieten und Besitz verboten, Art. 32b FMG)
 *  - Radarwarner: Art. 98a SVG (Einführen, Anpreisen, Verkaufen strafbar)
 *  - Schlagringe, Imitationswaffen: Waffengesetz (SR 514.54) Art. 4 und 5; Kupieren: Tierschutzverordnung (SR 455.1)
 *  - Helme, Klettergurte, Schwimmwesten: persönliche Schutzausrüstung, Konformität und Prüfnorm nötig (PSAV, SR 930.115)
 * Die übrigen Gruppen sind Vorsicht: ohne Nachweis (ECE, EN 14604, Biozid-Zulassung, Inhaltsstoffe) kommt nichts in den Verkauf.
 *
 * Geprüft wird vor allem der TITEL. Die Beschreibung zählt nur bei den eindeutigen Wörtern, sonst träfe es Zubehör
 * («passt auch für Funkgeräte»). Zubehör (Rucksack für Motorradhelme, Behälter für Kontaktlinsen) ist ausgenommen.
 */
const ZUBEHOER = '(?:rucks[aä]ck\\p{L}*|tasche\\p{L}*|beutel|h[üu]lle\\p{L}*|etui\\p{L}*|halter\\p{L}*|halterung\\p{L}*|wandhalter\\p{L}*|st[äa]nder|headset\\p{L}*|kopfh[öo]rer\\p{L}*|schloss|aufkleber|akku\\p{L}*|batterie\\p{L}*|ladeger[äa]t\\p{L}*|antenne\\p{L}*|clip\\p{L}*|beh[äa]lter|dose\\p{L}*|box|case|pinzette\\p{L}*|sauger|reiniger|reinigungs\\p{L}*|lichtleiste|visier|landeplatz|propeller\\p{L}*|ersatz\\p{L}*|filter\\p{L}*|kabel\\p{L}*|poster|puzzle|kost[üu]m\\p{L}*|figur\\p{L}*|anh[äa]nger)';
const R = (s, f = 'iu') => new RegExp(s, f);
/** [Kennung, Grund, Muster im Titel, Ausnahme im Titel, Muster auch in der Beschreibung] */
export const REGELN = [
  ['radarwarner', 'Radarwarner sind verboten (Art. 98a SVG)', R('(?:radar|blitzer)[ -]?(?:warn|melder|detektor)|radar detector'), null, R('radar[ -]?warner|blitzer[ -]?warner')],
  ['stoersender', 'Störsender sind verboten (Art. 32b FMG)', R('st[öo]e?rsender|(?<!\\p{L})jammer(?!\\p{L})|gps[ -]?blocker'), null, R('st[öo]e?rsender')],
  ['laserpointer', 'Laserpointer über Klasse 1 sind verboten (V-NISSG)', R('laser[ -]?(?:pointer|stift|zeiger|spielzeug)|katzen[ -]?laser|laser[ -]?pen(?!\\p{L})'), R('nivellier|entfernungsmess|distanz'), null],
  ['repeater', 'Handy-Signalverstärker dürfen nur Netzbetreiber einsetzen (BAKOM)', R('(?:handy|mobilfunk|gsm|lte|[45]g)[ -]?(?:signal)?[ -]?(?:verst[äa]rker|repeater|booster)'), null, R('gsm[ -]?repeater|mobilfunk[ -]?repeater')],
  ['funkgeraet', 'Funkgerät ohne Nachweis der erlaubten Frequenzen (BAKOM)', R('walkie|funkger[äa]e?t|handfunk|(?<!\\p{L})sprechfunk(?!tion)|cb[ -]?funk|baofeng|two[ -]?way radio'), R(ZUBEHOER), null],
  ['ipl', 'IPL- und Laser-Haarentferner brauchen einen Konformitätsnachweis (MepV Anhang 1)', R('(?<!\\p{L})ipl(?!\\p{L})|laser.{0,30}(?:haarentfern|epilier)|(?:haarentfern|epilier).{0,40}(?:laser|lichtimpuls|impulslicht|eispunkt|ice point|puls(?:ierend|licht))'), null, R('(?<!\\p{L})(?<!(?:nach|vor|für) (?:der |einer )?)ipl(?!\\p{L})')],
  // Gasgeräteverordnung: Kocher, Brenner und Heizer für Gas brauchen eine Baumusterprüfung und Papiere (Klasse am 28.12.2026 geräumt).
  ['gasgeraet', 'Gaskocher, Gasbrenner oder Gasheizer ohne Baumusterprüfung (Gasgeräteverordnung)', R('(?<!f[üu]r (?:den |einen |die )?)(?<!\\p{L})gas[ -]?(?:kocher|brenner|herd|kochfeld|heizer|heizung|heizstrahler|ofen|grill|laterne|lampe)|(?:camping|outdoor|propan|butan)[ -]?(?:kocher|brenner|heizer|ofen).{0,24}gas|gasbetrieben'), R('schutz|folie|abdeck|reinig|reduzier|windschutz|ring|topf|feuerzeug|ersatz|matte|z[üu]nder|z[üu]ndkerze|regler[ -]?knopf|spielzeug|puppe|modell'), null],
  // Chemikalienrecht: Duftöle, Kleber und Harze brauchen deutsche Gefahrenhinweise, Datenblatt und Meldung (Klasse am 31.12.2026 geräumt).
  ['chemikalie', 'Duftöl, Kleber, Harz oder Löser ohne deutsche Gefahrenhinweise und Datenblatt (Chemikalienrecht)', R('(?<!mit )[äa]therische[sn]? [öo]l|duft[öo]l|aroma(?:therapie)?[ -]?[öo]l|sekunden[ -]?kleber|(?:zwei|2)[ -]?komponenten[ -]?kleb|(?<!f[üu]r )(?<!mit )(?<!aus )(?<!und )epoxid[ -]?harz|(?<!f[üu]r )(?<!aus )uv[ -]?harz|(?<!\\p{L})lackstift|(?<!\\p{L})kaltreiniger'), R('form|diffus|vernebler|befeuchter|duftlampe|brenner|pigment|farbe|polier|lampe|kette|armband|halter|st[äa]nder|box|flasche|untersetzer|figur|deko|ohne harz|r[üu]hr|tisch|set zum giessen|seife|kerze'), null],
  ['kontaktlinsen', 'Kontaktlinsen brauchen einen Konformitätsnachweis (MepV Anhang 1)', R('kontaktlinse'), R(ZUBEHOER), null],
  ['fett', 'Geräte gegen Fettgewebe brauchen einen Konformitätsnachweis (MepV Anhang 1)', R('kavitation|kryolipo|lipolyse|fett[ -]?weg|fettabsaug'), null, null],
  ['nadelgeraet', 'Nadelgerät für die Haut: Hygiene und Konformität nicht belegt', R('micro[ -]?needling.{0,20}(?:ger[äa]e?t|pen|stift)|derma[ -]?pen|hyaluron[ -]?pen|plasma[ -]?pen'), null, null],
  ['motorradhelm', 'Motorradhelm ohne ECE-Nachweis', R('(?:motorrad|roller|integral|jet)[ -]?helm'), R(ZUBEHOER), null],
  ['rauchmelder', 'Rauch- oder CO-Melder ohne Prüfnachweis (EN 14604/EN 50291)', R('rauch[ -]?(?:warn)?[ -]?melder|(?<!\\p{L})co[ -]?(?:warn)?melder|kohlenmonoxid.{0,12}melder'), null, null],
  ['biozid', 'Schädlings- und Insektenmittel brauchen eine Zulassung (Biozidprodukteverordnung)', R('(?:kakerlaken|schaben|ameisen|ratten|m[äa]use|wespen|insekten|m[üu]cken|zecken|floh)[ -]?(?:k[öo]der|gift|gel|spray|pulver)|insektizid|pestizid(?![ -]?entfern)|(?:m[üu]cken|insekten|zecken|floh)[ -]?(?:abwehr|schutz)[ -]?(?:armband|halsband|spray|[öo]l)(?!\\p{L}{3})'), R('ultraschall|angel|kunstk[öo]der'), null],
  ['ozon', 'Ozon-Gerät: gesundheitsschädlich in Wohnräumen, kein Nachweis', R('ozon[ -]?(?:generator|erzeuger|desinfektion|luftreiniger gegen)|ozon.{0,16}sterilis'), R('k[üu]hlschrank|obst|gem[üu]se|deodorizer|box'), null],
  // BAG-Faktenblatt «UV-C-Entkeimungsgeräte für den Hausgebrauch»: Privatpersonen sollen keine Geräte benutzen, aus denen UV-C austritt. Geschlossene Boxen und Taschen bleiben.
  ['uvc', 'Offenes UV-C-Gerät (Stab, Stift, Lampe): gefährlich für Augen und Haut', R('(?:uv[ -]?c?|ultraviolett\\p{L}*)[ -]?(?:desinfektions?|sterilisations?|entkeimungs|keimt[öo]tungs)[ -]?(?:lampe|leuchte|birne|r[öo]hre|stab|st[äa]bchen|stift|stick|licht)|(?:desinfektions|sterilisations|entkeimungs)[ -]?(?:mini[ -]?)?(?:stift|stab|st[äa]bchen|stick)|uv[ -]?c?[ -]?sterilisator.{0,14}(?:tragbar|stab|handger[äa]t)'), R('box|tasche|beutel|rucksack|zahnb[üu]rst|koffer|schrank|becher|aquarium|teich|(?<!\\p{L})n[äa]gel|harz'), null],
  ['heilmittel', 'Heilversprechen im Titel (Heilmittelgesetz)', R('h[äa]morrho|krampfader|(?<!\\p{L})warze|nagelpilz|fusspilz|psoriasis|schuppenflechte|arthrose|arthritis|(?<!\\p{L})gicht|rheuma|augentropf|ohrentropf|nasenspray|(?<!\\p{L})(?:heil|gelenk|schmerz)\\p{L}*[ -]?salbe'), R('modell|kost[üu]m'), null],
  ['tattoofarbe', 'Tätowierfarbe ohne Nachweis der Inhaltsstoffe', R('(?:tattoo|t[äa]towier|permanent[ -]?make[ -]?up)[ -]?(?:farbe|tinte|pigment)'), R('tempor[äa]r|abwaschbar|aufkleb'), null],
  ['hundehalsband', 'Strom-, Stachel- und Anti-Bell-Halsbänder dürfen nicht benutzt werden (Art. 76 TSchV)', R('(?:elektro|strom|stachel|schock|teletakt|erziehungs|w[üu]rge|spr[üu]h)[ -]?hals(?:band|b[äa]nder)|anti[ -]?bell|bell[ -]?stopp|gegen (?:miauen und )?bellen|gegen miauen|vibrations?[ -]?hals(?:band|b[äa]nder)|bell[ -]?(?:entst|kontroll|unterbrech)|hunde[ -]?trainer(?!\\p{L})|hundez[üu]e?ndung|(?:drahtlos|unsichtbar|elektronisch|funk)\\p{L}*[ -](?:hunde[ -]?)?zaun(?!\\p{L})'), null, R('stromimpuls.{0,40}hund|hund.{0,60}stromimpuls|stachelhalsband|hund.{0,250}schock[ -]?modus|hund.{0,250}(?:elektronik[ -]?zaun|elektronische zaun|zauneinrichtung)')],
  ['zahnbleiche', 'Zahnaufheller: Gehalt an Wasserstoffperoxid nicht belegt (Kosmetikverordnung)', R('zahn[ -]?(?:aufhell|bleich)|zahnweiss(?!e)|bleaching'), null, null],
  ['drohne', 'Drohne: Klassenangabe nach BAZL nicht geklärt', R('(?:^|[^\\p{L}])(?:\\p{L}+[ -])?(?:mini|falt|kamera|spielzeug|gps)?[ -]?(?:drohne|quadrocopter|quadcopter)(?:$|[^\\p{L}])'), R(ZUBEHOER), null],
  ['schlagring', 'Schlagring, Schlagstock, Wurf- oder Springmesser: verbotene Waffen (Art. 4 und 5 WG)', R('schlagring|brass[ -]?knuckle|kubotan|schlagstock|teleskop[ -]?stock(?=.{0,20}(?:abwehr|verteidig))|elektroschock(?:er|ger[äa]t)|(?<!\\p{L})taser|stun[ -]?gun|springmesser|butterfly[ -]?messer|balisong|wurf(?:stern|messer)|shuriken|nunchaku|w[üu]rgeholz|selbstverteidigungs?[ -]?(?:schl[üu]ssel|set|ring|anh[äa]nger)'), R('kost[üu]m|bworld|bruder|polizist|sticker|poster|training'), R('schlagring|elektroschocker|springmesser|butterfly[ -]?messer')],
  ['imitationswaffe', 'Imitations- und Soft-Air-Waffen gelten als Waffen (Art. 4 Abs. 1 Bst. g WG)', R('(?:soft[ -]?air|airsoft|imitations|replika|schreckschuss|co2)[ -]?(?:waffe|pistole|gewehr|revolver)|(?:pistole|gewehr|revolver).{0,20}(?:replika|soft[ -]?air)'), R('maske|brille|kost[üu]m|wasser'), null],
  ['kupierzange', 'Kupieren und Enthornen von Tieren ist verboten (TSchG/TSchV)', R('kupier|schwanz[ -]?(?:schneid|zange)|enthorn|kastrations|kastrier'), null, null],
  ['inhalator', 'Inhalationsgeräte sind Medizinprodukte (MepV)', R('inhalator|inhalier[ -]?ger[äa]t|(?:medizinische[rs]?|hand)[ -]?vernebler'), R('puppe|spiel'), R('(?:medikament|arznei).{0,40}(?:vernebel|zerst[äa]ub|inhal)')],
  ['gasumfuellen', 'Umfüllen von Flüssiggas: gefährlich, für Laien nicht zulässig', R('(?:propan|butan|gas(?:flaschen?|kartuschen?)?)[ -]?(?:umf[üu]ll|nachf[üu]ll|refill)|umf[üu]ll.{0,24}(?:propan|butan|gas)'), R('feuerzeug'), null],
  ['lachgas', 'Zubehör für Lachgas-Kapseln', R('lachgas|sahnekapsel|cream[ -]?(?:charger|cracker|opener)|whip[ -]?cracker|(?<!\\p{L})n2o(?!\\p{L})'), null, null],
  ['funkangriff', 'Gerät zum Senden, Mitschneiden oder Kopieren fremder Funksignale (FMG, StGB 143bis)', R('hack[ -]?rf|porta[ -]?pack|flipper[ -]?zero|deauth|rfid[ -]?(?:kopier|cloner)|keyless.{0,16}repeater'), null, null],
  ['bleichcreme', 'Bleichende Hautcreme: Wirkstoff nicht belegt (Kosmetikverordnung)', R('haut[ -]?(?:bleich|aufhell)|bleich[ -]?creme|(?:bleaching|whitening|lightening)[ -]?(?:cream|creme|seife|soap|serum)'), R('zahn|zahnpasta'), null],
  ['tierpraeparat', 'Teile geschützter Tiere brauchen Bewilligungen (Artenschutz, CITES)', R('(?:krokodil|python|schlangen|warans?)leder|tierpr[äa]parat|(?:echte[rs]?|tierische?)[ -](?:sch[äa]del|skelett)|schildpatt'), R('optik|look|imitat|muster|pr[äa]gung'), null],
  ['fremdstecker', 'Stecker passt nicht in Schweizer Steckdosen', R('(?<!\\p{L})us[ -]?(?:stecker|plug)(?!\\p{L})'), R('adapter|reise|auf eu|zu eu'), null],
  ['helm', 'Schutzhelm ohne Nachweis der Prüfnorm (PSA-Verordnung; EN 1078, EN 1077, EN 1384, EN 12492, ECE)', R('(?<!wil)helme?n?(?!\\p{L})|helmet(?!\\p{L})'), R('helm[ -]?(?:rucks|tasche|halter|wandhalt|beutel|h[üu]lle|fach|lampe|licht|kamera|headset|st[äa]nder|aufkleber|polster|schloss|brille|visier|zusatz|aufbewahrung|mikrofon|bluetooth|[üu]berzug|bezug)|(?:f[üu]rs?|zum|am|unterm) (?:\\p{L}+[ -]){0,2}\\p{L}*helme?n?(?!\\p{L})|(?<!\\p{L})en ?\\d{3,5}|(?<!\\p{L})ece(?!\\p{L})|kost[üu]m|wikinger|r[öo]mer|r[öo]misch|gallier|ritter|gladiator|pilot|astronaut|bauarbeiter|feuerwehr|polizei|swat|s\\.w\\.a\\.t|tropen|soldat|discokugel|attrappe|airsoft|bruder|bauset|klemmbaustein|pl[üu]sch|schl[üu]ssel|sticker|spielhelm|football|gesichtsmaske'), null],
  // Zusatz- und Ersatzlampen brauchen ein Prüfzeichen (VTS Art. 73 und 109 ff.), Leuchten nicht abdecken oder einfärben.
  ['strassenverkehr', 'Autolampe, Leuchtaufkleber oder Lichtfolie ohne Zulassung für die Strasse (VTS)', R('tagfahrlicht|nebel(?:scheinwerfer|leuchte)|(?:auto|motorrad|offroad)[ -]?scheinwerfer|xenon[ -]?(?:lampe|birne|brenner)|led.{0,24}(?<![\\p{L}\\d])(?:h1|h3|h4|h7|h8|h9|h11|d[1-4]s)(?!\\d)|(?:leucht|led)[ -]?(?:sticker|aufkleber).{0,16}auto|leuchtende[rnsm]? auto[ -]?(?:fenster)?[ -]?aufkleber|(?:t[öo]nungs|farb)[ -]?folie.{0,24}(?:blinker|r[üu]cklicht|scheinwerfer|tagfahr)|unterboden[ -]?(?:beleuchtung|licht)'), R('velo|fahrrad|bike|scooter|modell|spielzeug|ferngesteuert|(?<!\\p{L})rc(?!\\p{L})|reparatur|politur|reinig|zierring|zierblende|schalter|halterung f[üu]r'), null],
  ['absturz', 'Kletter- und Abseilgerät ohne Prüfnorm (PSA gegen Absturz)', R('klettergurt|kletterseil|abseil|auffanggurt|steigklemme|seilbremse|selbstsichernder karabiner'), R('(?<!\\p{L})en ?\\d{3,5}|spielzeug|figur|zwerg|deko|trainings?ger[äa]t|hund'), null],
  ['rettungsweste', 'Rettungs- und Schwimmweste ohne Prüfnorm (EN ISO 12402)', R('(?:schwimm|rettungs|auftriebs)weste'), R('iso ?12402|hund|haustier|katze|(?<!\\p{L})tiere?(?!\\p{L})'), null],
  ['kindersitz', 'Auto- und Velokindersitz ohne Zulassung (ECE R129, EN 14344)', R('kindersitz|kinderautositz|sitzerh[öo]hung|babyschale'), R('r129|en ?14344|bezug|auflage|kissen|unterlage|sitzschutz|organizer|tisch|nackenst|puppe|spiegel|tasche|sonnenschutz|spielzeug'), null],
  ['autogurt', 'Sicherheitsgurt fürs Auto ohne Zulassung (ECE R16)', R('sicherheitsgurt|3-?punkt-?gurt|dreipunktgurt|gurtverl[äa]ngerung|schwangerschaftsgurt'), R('r16|hund|haustier|katze|(?<!\\p{L})tiere?(?!\\p{L})|polster|abdeckung|essstuhl|hochstuhl|kinderwagen|bezug|schoner|schnalle'), null],
  ['drohnenabwurf', 'Abwerfen von Gegenständen aus Drohnen ist in der offenen Kategorie verboten (BAZL)', R('abwurf.{0,20}drohne|drohne.{0,30}abwurf|payload[ -]?(?:release|drop)'), null, null],
  ['spielesammlung', 'Konsole mit vorinstallierten Spielen (Urheberrecht)', R('(?:konsole|handheld|gamepad|game[ -]?stick).{0,60}\\d{2,6}\\p{P}?\\d{0,3} ?(?:\\+ ?)?(?:spiele|games)|\\d{3,6} ?(?:\\+ ?)?(?:spiele|games).{0,40}(?:konsole|handheld|stick)'), null, null],
  ['warmwasserhahn', 'Elektrischer Wasserhahn oder Durchlauferhitzer: elektrische Sicherheit und Anschlusswert nicht belegt (NEV)', R('durchlauferhitz|warmwasserhahn|(?:elektrisch|beheizt)\\p{L}*[ -](?:[\\p{L}-]+ ){0,3}\\p{L}*wasserhahn|heiz[ -]?wasserhahn|(?:instant|electric)[ -].{0,14}(?:faucet|water heater)|tauchsieder'), R('munddusche|batterie|aufsatz|sensor|pumpe'), null],
  ['sonnenschutzmittel', 'Sonnenschutzmittel: Schutzfaktor und UV-Filter nicht belegt (Kosmetikverordnung)', R('sonnen(?:schutz)?[ -]?(?:creme|milch|lotion|[öo]l|gel|stick|fluid)(?!\\p{L})|gesichtssonnenschutz|sunscreen|(?<!\\p{L})(?:lsf|spf) ?\\d{2}'), R('spender|tasche|halter|shirt|jacke|(?<!sc)hut(?!z)|kappe|[äa]rmel|handschuh'), null],
  ['tritium', 'Leuchtmittel mit Tritium ist radioaktiv und bewilligungspflichtig (StSV)', R('(?<!\\p{L})(?:tritium|radium)(?!\\p{L})'), null, R('(?<!\\p{L})tritium(?!\\p{L})')],
  ['autoladestation', 'Ladestation fürs Elektroauto: Zulassung und Stecker nicht belegt (NEV)', R('wallbox|(?<!\\p{L})(?:ev|e-?auto|elektroauto)[ -]?(?:lade(?:box|station|ger[äa]t)|charger)'), R('halter|tasche|schutzh[üu]lle|spielzeug'), null],
  ['babynest', 'Nestchen, Lagerungskissen und schräge Liegen für Babys: Erstickungsgefahr im Schlaf', R('nestchen|baby[ -]?nest(?!\\p{L})|baby.{0,24}(?:lagerungskissen|schlafpositionier|keilkissen|anti[ -]?roll)|(?:lagerungskissen|schlafpositionier|keilkissen).{0,20}baby'), R('puppe|vogel|oster|deko'), null],
  ['uhrenkopie', 'Fremder Modellname, falsches «Swiss made» oder falsches Chronometer-Zertifikat auf der Uhr (MSchG)', R('(?<!\\p{L})(?:seamaster|speedmaster|superocean|navitimer|submariner|yacht-?master|datejust|cosmograph|royal oak|aquanaut|oyster perpetual|superlative chronometer|master chronometer|eco-?drive|richard mille)(?!\\p{L})'), R('armband|passend f[üu]r|glas f[üu]r|f[üu]r (?:rolex|omega|citizen)'), R('(?<!\\p{L})(?:seamaster|speedmaster|superlative chronometer|oyster perpetual|datejust)(?!\\p{L})')],
];
const klar = v => String(v ?? '').normalize('NFC').replace(/<[^>]+>/g, ' ').replace(/[\u2010-\u2012\u00ad]/g, '-').replace(/\s+/g, ' ').trim();
/** Treffer zu Titel und Beschreibung: [{kennung, grund}] (leer = keine Sperre) */
export function rechtSperre({ title = '', description = '' } = {}) {
  const t = klar(title), d = klar(description), aus = [];
  for (const [kennung, grund, imTitel, ausnahme, imText] of REGELN) {
    if (ausnahme && ausnahme.test(t)) continue;
    if (imTitel.test(t) || (imText && imText.test(d))) aus.push({ kennung, grund });
  }
  return aus;
}
