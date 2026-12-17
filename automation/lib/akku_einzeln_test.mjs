// Test + Mutationsprobe für lib/akku_einzeln.mjs (07.12.2026). Läuft IM Prozess (dynamischer Import von Kopien in einem Wegwerf-Ordner) —
// startet keinen Kindprozess, kann sich also nicht selbst aufrufen (Zwischenfall 07.12.: eine Mutante rief ihr eigenes Programm). Aufruf: node automation/lib/akku_einzeln_test.mjs
// 1. Der unveränderte Quelltext, an einen ANDEREN Pfad kopiert, muss alle Fälle bestehen (Gegenprobe gegen feste Pfade).
// 2. Fälle: FAELLE im Modul (Kern) + akku_einzeln_faelle.json (Einzelbedingungen, 4 Spähtrupps, 3 Prüfer; die Erwartung stand VOR dem Lauf der Regel fest). Wo wir bewusst
//    anders entschieden haben als die Beschriftung, steht der Entscheid in GRENZ (eingefroren, mit Grund).
// 3. Jede Schutzbedingung wird einzeln ausgebaut; mindestens ein Fall muss dann kippen (Mutationsprobe).
// 4. Robustheit: ungültige Eingaben, sehr lange Namen (Laufzeit), kein Kindprozess im Quelltext.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const QUELLE = path.join(HIER, 'akku_einzeln.mjs');
const src = fs.readFileSync(QUELLE, 'utf8');
const orig = await import(pathToFileURL(QUELLE).href);
const GROSS = JSON.parse(fs.readFileSync(path.join(HIER, 'akku_einzeln_faelle.json'), 'utf8'));
// Bewusst anders entschieden als die Beschriftung (zu mehrdeutig oder Hausregel): Name → gesperrt?
const GRENZ = new Map([
  ['LIR2032 Rechargeable Lithium Coin Cell 3.6V', true],                                      // wiederaufladbare Lithium-Knopfzelle = UN3480
  ['Mini Button Cell Li-ion Battery 3.7V 80mAh For Earbuds', true],                             // dito: Li-ion-Knopfzelle
  ['CR123A 3V Lithium Photo Battery 2 Pack For Camera Alarm', true],                           // CR123A ist absichtlich ein Zellcode (24.11.)
  ['Battery', true],                                                                           // nackter Name: nie freigeben
  ['Lipo Laser Slim Belt Battery', true],                                                      // Gerät oder Akku-Gürtel? unklar → gesperrt
  ['RC Helicopter 3.7V 150mAh Lipo Battery USB Charging Mini', true],                          // Spielzeug oder Flugakku? unklar → gesperrt
  ['Lithium Battery Charger Kit', false],                                                      // «Battery Charger Kit» = nur ein Ladegerät (Zellen müssten dabeistehen)
  ['Battery Module 14.8V 4S Li-ion', false],                                                   // Modul ohne Ah/Zellcode: Schutz-/Balancer-Modul möglich → frei
  ['Li-ion Battery Case Pack 3S 12V 18650', false],                                            // «Case Pack» = Halter mit Zellen? mehrdeutig → frei
  ['Heating Pad Rechargeable Battery 7.4V 4000mAh Pack Hand Warmer', false],                   // Heizkissen (Gerät) in einer Akku-Kategorie
  ['Electric Hand Warmer Rechargeable 2000mAh Double-Sided Heating Pocket Warmer USB Reusable Winter Handwarmer Gift for Men Women', true],   // in «Batteries» einsortiert: Kategorie schlägt Name (viele Handwärmer sind zugleich Powerbanks)
  ['Heated Gloves Winter Warm Electric Heating Gloves 3.7V 2200mAh Rechargeable Lithium Battery Touchscreen Skiing Cycling Waterproof', true],   // dito
  ['LP-E8|', false],                                                                              // nackter Kameraakku-Code OHNE Kategorie: kein Signal im Namen → frei (mit Kategorie «Batteries» gesperrt)
  ['CR123A', true],                                                                              // wie 24.11. entschieden: CR123A (1,5 g Lithium, RCR123A wiederaufladbar) ist ein Zellcode → gesperrt
  ['CR123A 3V Lithium Battery for Camera Flashlight Alarm 4 Pcs', true],                        // dito
  ['CR123A 3V Lithium Battery 1500mAh Non-rechargeable Primary Cell CR17345 for Arlo Camera Flashlight Door Window Sensor Smoke Detector Photo Camera Wholesale 2pcs 4pcs', true],   // dito (1,5 g Lithium)
  ['Aspirateur à main sans fil batterie rechargeable 120W', true],                              // fremdsprachiger Gerätetext mit Batteriewort als Kopf: gesperrt (kostet nur einen seltenen Artikel)
]);
const gz = (n, c, s) => (GRENZ.has(n + '|' + c) ? GRENZ.get(n + '|' + c) : GRENZ.has(n) ? GRENZ.get(n) : s);   // Schlüssel «Name|Kategorie» gilt nur für diese Kategorie, «Name» für alle
const ALLE = [...orig.FAELLE.map(([n, c, s]) => [n, c, s, 'Kern']), ...GROSS.map(([n, c, s, q]) => [n, c, gz(n, c, s), q])];

const MUTANTEN = [
  ["NORM: Akzente (Batería)", ".normalize('NFD')", ""],
  ["NORM: Unterstrich = Leerzeichen", "\\u007f_]+", "\\u007f]+"],
  ["NORM: Zahl direkt am Batteriewort", ".replace(/(batter\\w*?)(?=\\d)/gi, '$1 ')", ""],
  ["NORM: Bindestriche ohne Leerzeichen", "return /\\s/.test(x) ? x : CODE1.test(x) ? x : x.replace(/[-]+/g, ' ').trim();", "return x;"],
  ["Einheiten zusammenziehen (3.7 V)", "replace(/(\\d)\\s+(v|mah|ah|wh|kwh|mwh)\\b/gi, '$1$2')", "replace(/(\\d)\\s+(vX|mahX|ahX|whX|kwhX|mwhX)\\b/gi, '$1$2')"],
  ["Knopfzelle CR/BR/DL", "\\b(?:cr|br|dl)[\\s-]?\\d{4}\\b", "\\b(?:zz)[\\s-]?\\d{4}\\b"],
  ["Knopfzelle LR/SR/AG", "\\b(?:lr|sr|ag)[\\s-]?\\d{2,4}[a-z]{0,2}\\b", "\\b(?:zz)[\\s-]?\\d{2,4}[a-z]{0,2}\\b"],
  ["Knopfzelle button/coin", "\\b(?:button|coin)\\s+(?:cells?|batter(?:y|ies))\\b", "\\b(?:buttonX|coinX)\\s+(?:cells?|batter(?:y|ies))\\b"],
  ["LIR/ML/VL bleibt gesperrt", "\\b(?:lir|ml|vl)[\\s-]?\\d{3,4}\\b|(?<!\\bnon[\\s-]?)", "\\b(?:zzz)[\\s-]?\\d{3,4}\\b|(?<!\\bnon[\\s-]?)"],
  ["Knopfzelle wiederaufladbar bleibt gesperrt", "|(?<!\\bnon[\\s-]?)(?<!\\bnot\\s)\\brechargeable\\b|\\bli-?ion\\b|\\bpolymer\\b|", "|(?<!\\bnon[\\s-]?)(?<!\\bnot\\s)\\brechargeableX\\b|\\bli-?ionX\\b|\\bpolymerX\\b|"],
  ["Knopfzelle 3,6/3,7 V bleibt gesperrt", "\\b3\\.[67]\\d?\\s*v\\b/i;   // wiederaufladbar", "\\b3\\.[67]X\\d?\\s*v\\b/i;   // wiederaufladbar"],
  ["Watch Battery (Knopf)", "const KNOPF_UHR = /\\bwatch\\s+batter", "const KNOPF_UHR = /\\bwatchX\\s+batter"],
  ["Uhrenakku: Polymer/rechargeable", "const UHR_AKKU = /polymer|(?<!\\bnon[\\s-]?)(?<!\\bnot\\s)rechargeable|", "const UHR_AKKU = /polymerX|(?<!\\bnon[\\s-]?)(?<!\\bnot\\s)rechargeableX|"],
  ["Uhrenakku: Smart Watch", "|\\bsmart\\s*(?:watch|band)|", "|\\bsmartX\\s*(?:watch|band)|"],
  ["Uhrenakku: 3,5–4,9 V", "\\b[34]\\.[5-9]\\d?\\s*v\\b|\\b\\d{3,}", "\\b[34]X\\.[5-9]\\d?\\s*v\\b|\\b\\d{3,}"],
  ["Uhrenakku: mAh", "\\b\\d{3,}\\s*mah\\b/i;   // «Smart Watch Battery", "\\b\\d{3,}\\s*mahX\\b/i;   // «Smart Watch Battery"],
  ["MIT: with", "const MIT = /\\b(?:with|w\\/|includ\\w*)\\b", "const MIT = /\\b(?:withX|w\\/|includ\\w*)\\b"],
  ["MIT: included", "const MIT = /\\b(?:with|w\\/|includ\\w*)\\b", "const MIT = /\\b(?:with|w\\/|includX\\w*)\\b"],
  ["MIT: not included ist kein Gerät", "(?<!not\\s(?:includ\\w*))", ""],
  ["MIT: «with 2 Batteries» ist kein Gerät", "(?!\\s*(?:\\d+|one|two|three|four|five|six|pair)\\s*(?:x|pcs?|pieces?|packs?)?\\s+(?:[a-z0-9-]+\\s+){0,3}batter)(?<!not", "(?<!not"],
  ["MIT: built-in", "|\\b(?:built[\\s-]?in|powered|operated)\\b(?:[^,.;]|(?<=\\d)\\.(?=\\d)){0,30}", "|\\b(?:builtX[\\s-]?in|poweredX|operatedX)\\b(?:[^,.;]|(?<=\\d)\\.(?=\\d)){0,30}"],
  ["MIT: Battery Management (with)", "checker))|\\b(?:built[\\s-]?in|powered", "checkerX))|\\b(?:built[\\s-]?in|powered"],
  ["MIT: Battery Management (built-in)", "checker))|\\bbatter(?:y|ies)[\\s-]+(?:powered", "checkerX))|\\bbatter(?:y|ies)[\\s-]+(?:powered"],
  ["MIT: battery powered", "|\\bbatter(?:y|ies)[\\s-]+(?:powered|operated|driven)\\b/i;", "|\\bbatter(?:y|ies)[\\s-]+(?:poweredX|operatedX|drivenX)\\b/i;"],
  ["MIT_TEXT: compatible with", "(?:compatible|suitable|compatibility)\\s+with", "(?:compatibleX|suitableX|compatibilityX)\\s+with"],
  ["Ohne Akku (without/no)", "const OHNE_AKKU = /\\b(?:without|excluding|excludes|no)", "const OHNE_AKKU = /\\b(?:withoutX|excludingX|excludesX|noX)"],
  ["Ohne Akku: Box/Case ist kein Verzicht", "(?:box|case|holder|cover|charger|management|protection))|\\bbatter(?:y|ies)\\s+(?:is", "(?:boxX|caseX|holderX|coverX|chargerX|managementX|protectionX))|\\bbatter(?:y|ies)\\s+(?:is"],
  ["Akku nicht enthalten", "(?:not\\s+included|excluded)\\b/i;", "(?:not\\s+includedX|excludedX)\\b/i;"],
  ["Attrappe", "const KEIN_AKKU = /\\b(?:dummy|fake)\\s+batter", "const KEIN_AKKU = /\\b(?:dummyX|fakeX)\\s+batter"],
  ["BMS-Platine", "|\\bbms\\b(?=.*\\b\\d+s\\b)", "|\\bbmsX\\b(?=.*\\b\\d+s\\b)"],
  ["LiPo-Spezifikation (Nxx C)", "/\\b[1-9]s\\b/i.test(nm) && /\\b\\d+\\s*mah\\b/i.test(nm)", "/\\b[1-9]sX\\b/i.test(nm) && /\\b\\d+\\s*mah\\b/i.test(nm)"],
  ["KIT A: Zellen vor Charger", "^(?=.*(?:\\d+\\s*(?:mah|ah)\\b", "^(?=.*(?:\\d+\\s*(?:mahX|ahX)\\b"],
  ["KIT B: Charger With Zellcode", "\\bcharger\\b[^,;]{0,25}\\bwith\\s+(?:\\d+", "\\bchargerX\\b[^,;]{0,25}\\bwith\\s+(?:\\d+"],
  ["KIT E: Battery … Charger Set", "\\bcharger\\s+(?:set|kit|combo|bundle)\\b/i,   // E", "\\bcharger\\s+(?:setX|kitX|comboX|bundleX)\\b/i,   // E"],
  ["KIT E: «Battery Charger Set» ist nur ein Ladegerät", "\\bbatter(?:y|ies)\\b(?!\\s+charger)[^]*?\\bcharger\\s+(?:set", "\\bbatter(?:y|ies)\\b[^]*?\\bcharger\\s+(?:set"],
  ["KIT F: 2 Stück Akku und Ladegerät/Hub", "(?:charger|hub|dock)\\b/i,   // F", "(?:chargerX|hubX|dockX)\\b/i,   // F"],
  ["KIT G: Charger And Battery", "/\\bcharger\\s*(?:and|&|\\+)\\s*batter", "/\\bchargerX\\s*(?:and|&|\\+)\\s*batter"],
  ["KIT D1: Set … Batterien und Ladegerät", "/\\b(?:set|kit|combo|bundle|starter)\\b[^;]{0,40}\\bbatter", "/\\b(?:setX|kitX|comboX|bundleX|starterX)\\b[^;]{0,40}\\bbatter"],
  ["KIT D2: Battery Starter Kit mit Ladegerät", "/\\bbatter(?:y|ies)\\b[^;]{0,24}\\b(?:set|kit|combo|bundle|starter)\\b", "/\\bbatter(?:y|ies)\\b[^;]{0,24}\\b(?:setX|kitX|comboX|bundleX|starterX)\\b"],
  ["KIT D: nur bei Ladegerät-/Batterie-Kopf", "if (kopfOk && KIT_SET.some", "if (true && KIT_SET.some"],
  ["KIT C: Ladegerät mit N Zellen", "const INKL = String.raw`(?:\\b(?:with|includes?|including|plus)\\b|\\+)", "const INKL = String.raw`(?:\\b(?:withX|includesX|includingX|plusX)\\b|\\+X)"],
  ["KIT C: «(2 Batteries Included)»", "|\\(\\s*${ZAHLWORT}", "|\\(X\\s*${ZAHLWORT}"],
  ["KIT C: Zahlwörter", "const ZAHLWORT = String.raw`(?:\\d+|one|two|three|four|five|six|pair)`", "const ZAHLWORT = String.raw`(?:\\d+)`"],
  ["KIT: Ladegerät mit einer Batterie", "const KIT_EINZEL = /\\bcharger\\b[^;]{0,12}\\bwith\\s+", "const KIT_EINZEL = /\\bchargerX\\b[^;]{0,12}\\bwith\\s+"],
  ["KIT: Nicht-Lithium-Sets sind keine", "  if (nichtLi) return false;\n  const kopfOk", "  const kopfOk"],
  ["KIT: Kopf ist Ladegerät/Batterie", "const kopfOk = (LADE_KOPF.has(z.h) || BATT_KOPF.test(z.h)) && kitDavorOk(z);", "const kopfOk = true;"],
  ["KIT: kein Gerät davor (Ladegerät-Kopf)", "if (LADE_KOPF.has(z.h) && kitDavorOk(z) && /\\b(?:charger", "if (LADE_KOPF.has(z.h) && true && /\\b(?:charger"],
  ["KIT: nur bei Ladegerät-Kopf (C/Einzel)", "if (LADE_KOPF.has(z.h) && kitDavorOk(z)", "if (true && kitDavorOk(z)"],
  ["Trenner Komma (nicht in Dezimalzahlen)", ",(?!\\d)\\s*|\\s[-–—]", ",\\s*|\\s[-–—]"],
  ["Trenner Klammer/Pipe/Doppelpunkt/&/+", "/\\s*[;(|:&+\\[\\]{}]\\s*|", "/\\s*[;|]\\s*|"],
  ["Trenner Gedankenstrich", "|\\s[-–—]\\s|\\s\\/\\s|\\)\\s*/;", "|\\sXX\\s|\\s\\/\\s|\\)\\s*/;"],
  ["Trenner for", "const WORT = /\\s+(?:for|with", "const WORT = /\\s+(?:forX|with"],
  ["Trenner with", "const WORT = /\\s+(?:for|with|w\\/", "const WORT = /\\s+(?:for|withX|w\\/"],
  ["Trenner supports", "fits?|supports?|supporting|replaces", "fits?|supportsX|supportingX|replaces"],
  ["Trenner without", "|replaces|without|excluding|para", "|replaces|withoutX|excluding|para"],
  ["Trenner spanisch/italienisch", "|para|con|per|für|fur|mit)\\s+/i;", "|paraX|conX|perX|fürX|furX|mitX)\\s+/i;"],
  ["SPEC verlangt eine Ziffer", "/^(?=.*\\d)[a-z0-9.,/*+×-]{1,24}$/i", "/^(?=.*\\d)[a-z0-9.,/*+×-]{1,2}$/i"],
  ["Tail: rechargeable-Schreibweisen", "|| /^(?:non-?)?rechar\\w{3,}$/.test(t);", "|| false;"],
  ["BATT: Tippfehler-Endungen", "(?:y|ies|is|ie|ien|ia|ias|ys)|batteri|bateri|batt|", "(?:y|ies)|batt|"],
  ["BATT: Komposita (Li-Ion-Akku, Ersatzakku)", "|\\w{2,}akkus?|[\\w-]+-(?:akkus?|batterie|batterien|battery|batteries|accu|cells?))$/;", ")$/;"],
  ["Anfang «Replacement For …»", "nm = nm.replace(/^(?:compatible|suitable|applicable|replacement|replace|spare|original|genuine|oem)\\s+(?:with|for)\\s+/i, '');", ""],
  ["Vorspann überspringen", "while (i < teile.length - 1 && istVorspann(teile[i], teile[i + 1])) i++;", ""],
  ["Vorspann: Zubehör-/Besitzer-Wort im Vorspann (Tool, Cart, Controller)", "if (t.length > 4) return false;", "if (t.length > 4 || t.some((w) => BATT_KOPF.test(w) || ZUBEHOER.has(w))) return false;"],
  ["Vorspann «Compatible <Marke> …» ohne with/for", "nm = nm.replace(/^(?:compatible|suitable|applicable)\\s+(?=\\S)/i, '');", ""],
  ["Akku vorn: «Built-in» davor ist ein Gerät", "if (z.alle.slice(0, bi).some((t) => /^built-?in$/.test(t))) return false;", ""],
  ["S2: Gerätetext (≥ 4 Fremdwörter)", ".length >= 4 && !vorBatt.some((t) => ERSATZ.has(t))) return true;", ".length >= 5000 && !vorBatt.some((t) => ERSATZ.has(t))) return true;"],
  ["S2: langer Gerätetext, aber nicht bei Ersatz-Wort", "&& !vorBatt.some((t) => ERSATZ.has(t))) return true;", ") return true;"],
  ["Block vor Batteriewort: Modellnummern sind durchlässig", "|| istSpec(davor[a - 1]) || ERSATZ.has(davor[a - 1])", "|| ERSATZ.has(davor[a - 1])"],
  ["Block vor Batteriewort: Ersatz-Wort ist durchlässig", "|| istSpec(davor[a - 1]) || ERSATZ.has(davor[a - 1])", "|| istSpec(davor[a - 1])"],
  ["NORM: Zahl direkt vor dem Batteriewort (26650Battery)", ".replace(/(\\d(?:mah|ah|wh|kwh|v)?)(?=(?:batter|akku|accu|cell|power\\s?bank|rechargeable|lithium|li-?ion|lipo|coin|button|charger|holder|case|box|adapter|adaptor|tester|cable|dock|bag|cover|strap)[a-z]*)/gi, '$1 ')", ""],
  ["NORM: Spannung direkt vor Kapazität (3.7V5000mAh)", ".replace(/(\\d)(v)(?=\\d)/gi, '$1$2 ')", ""],
  ["NORM: Kapazität direkt vor Zahl (5000mAh3.7V)", ".replace(/(\\d\\s*(?:mah|ah|wh|kwh))(?=\\d)/gi, '$1 ')", ""],
  ["NORM: «Protected PCB» ist Zellmerkmal", ".replace(/\\bprotected\\s+(?:pcb|pcm|bms)\\b/gi, 'protected')", ""],
  ["Nicht-Lithium: wartungsfreie Blei-Batterie", "maintenance[\\s-]?free|mantenimiento|plomo|", ""],
  ["Stromquelle: gleichrangige Teile («A & Power Bank»)", "const segAlle = teile.slice(i).map(", "const segAlle = teile.slice(i, i + 1).map("],
  ["Stromquelle: verneinte Teile («Power Bank Not Included») zählen nicht", ".filter((t, k) => k === 0 || !/\\b(?:not|no|without|excluding|excluded|excludes)\\b/i.test(t))", ""],
  ["Kategorie-Weg: Name nur aus Codes/Angaben", " || z.alle.every(istQual) ? 'kategorie' : null;", " ? 'kategorie' : null;"],
  ["NORM: Kameraakku-Typ (EN-EL15) bleibt ein Code", "CODE1.test(x) ? x : ", ""],
  ["Kategorie: bis zu zwei Wörter vor «Batteries» (Mobile Phone Batteries)", "(?:[\\w&-]+\\s+){0,2}(?:batteries|battery packs?|power banks?)", "(?:[\\w&-]+\\s+)?(?:batteries|battery packs?|power banks?)"],
  ["NORM: Kameraakku-Typ mit längerem Suffix (EB-BG950ABE)", "/^[a-z]{1,4}-[a-z]{0,4}\\d+[a-z0-9]{0,6}$/i", "/^[a-z]{1,3}-[a-z]{0,3}\\d+[a-z]{0,2}$/i"],
  ["Stromquelle: Jump-Starter auch ohne mAh", "const STARTHILFE = /\\bjump[\\s-]?start(?:ers?|ing)?\\b|", "const STARTHILFE = /\\bjump[\\s-]?start(?:ers?|ing)?\\b(?=.*\\d\\s*mah\\b)|"],
  ["Stromquelle: Energiespeicher mit Ah", "/\\benergy\\s+storage\\b.*\\d\\s*(?:ah|wh|kwh)\\b|", "/\\benergy\\s+storage\\b.*\\d\\s*(?:wh|kwh)\\b|"],
  ["Stromquelle-Zubehör: Klemmen/Kabel-Wörter", "new Set(['clamp', 'clamps', 'jumper', 'jumpers', 'leads', 'cable', 'cables',", "new Set(['cable', 'cables',"],
  ["Mobile Power Supply: Zubehör-Kopf ohne Leistung ist frei", "(MOBILE_POWER.test(nm) && !(ACC_QUELLE.has(h) && !/\\b\\d{3,}\\s*(?:w|wh|kwh|mah|ah)\\b/i.test(nm)))", "MOBILE_POWER.test(nm)"],
  ["Mobile Power Supply: Leistung im Namen macht es zur Stromquelle", "&& !/\\b\\d{3,}\\s*(?:w|wh|kwh|mah|ah)\\b/i.test(nm)))", "))"],
  ["Vorspann: Preis/Angebot-Wörter", "const PROMO = new Set(['price', 'prices', 'deal', 'deals', 'clearance', 'stock', 'direct', 'coupon', 'arrival', 'arrivals', 'launch', 'promo', 'hot',", "const PROMO = new Set(['hot',"],
  ["Nicht-Lithium: Typcodes 6F22/LR6/R03", "|6f22|6lr61|lr6|lr03|lr14|lr20|r6p|r03|r14|r20|", "|"],
  ["MIT: Dezimalpunkt in der Lücke (with 3.7V … Battery)", "(?<!not\\s(?:includ\\w*))(?:[^,.;]|(?<=\\d)\\.(?=\\d)){0,30}", "(?<!not\\s(?:includ\\w*))[^,.;]{0,30}"],
  ["MIT: Dezimalpunkt in der Lücke (built-in 3.7V … Battery)", "\\b(?:built[\\s-]?in|powered|operated)\\b(?:[^,.;]|(?<=\\d)\\.(?=\\d)){0,30}", "\\b(?:built[\\s-]?in|powered|operated)\\b[^,.;]{0,30}"],
  ["Name nur aus Chemie/Typcode (ML1220, LIR2450)", "  if (!h && (LI.test(nm) || /\\b(?:ml|vl)[\\s-]?\\d{3,4}\\b/i.test(nm))) return 'leer';", ""],
  ["NORM: Zahl direkt vor «Powerbank»", "|power\\s?bank|rechargeable|", "|powerXbank|rechargeable|"],
  ["NORM: Zahl direkt vor Zubehör-Wort (18650Charger)", "|charger|holder|case|box|adapter|adaptor|tester|cable|dock|bag|cover|strap)", "|chargerX|holderX|caseX|boxX|adapterX|adaptorX|testerX|cableX|dockX|bagX|coverX|strapX)"],
  ["NORM: Zahl direkt vor Chemie-Wort (2032Rechargeable)", "|rechargeable|lithium|li-?ion|lipo|coin|button|", "|rechargeableX|lithiumX|li-?ionX|lipoX|coinX|buttonX|"],
  ["NORM: Spannung direkt vor Zellcode (3.6VLIR2032)", ".replace(/(\\dv)(?=(?:lir|ml|vl|cr|br)\\d)/gi, '$1 ')", ""],
  ["Knopfzelle: «Non-rechargeable» ist nicht wiederaufladbar", "|(?<!\\bnon[\\s-]?)(?<!\\bnot\\s)\\brechargeable\\b|\\bli-?ion\\b", "|\\brechargeable\\b|\\bli-?ion\\b"],
  ["Uhrenakku: «Non-rechargeable» ist nicht wiederaufladbar", "/polymer|(?<!\\bnon[\\s-]?)(?<!\\bnot\\s)rechargeable|", "/polymer|rechargeable|"],
  ["Stromquelle: Kapazität hinter with/for zählt", "const qm = QUELLE.map((r) => r.exec(segK)).find(Boolean);", "const qm = QUELLE.map((r) => r.exec(z.seg)).find(Boolean);"],
  ["Vorspann: nur Marke/Werbung/Menge", "if (!t.every((w) => istSpec(w) || istTail(w) || PROMO.has(w) || IMMER_AKKU.has(w) || ERSATZ.has(w))) return false;", ""],
  ["Vorspann: dahinter steckt der Akku", "return u.some((w) => BATT_KOPF.test(w)) || ZELLCODE.test(b) || KAPAZITAET.test(b);", "return true;"],
  ["Kern: Stecker-Angaben (T Plug, JST Connector)", "if (STECKER.has(l) && kern.length > 1 &&", "if (false && STECKER.has(l) && kern.length > 1 &&"],
  ["Kern: Einheitswörter hinten (Block, Brick)", "|| istRausch(l) || EINHEIT.has(l)) { kern.pop(); continue; }", "|| istRausch(l)) { kern.pop(); continue; }"],
  ["Kern: Rauschwörter hinten (Blue, Wholesale)", "if (istSpec(l) || istTail(l) || istRausch(l) || EINHEIT.has(l))", "if (istSpec(l) || istTail(l) || EINHEIT.has(l))"],
  ["S1: «Solar Cell» ist keine Zelle", "if (/^cells?$/.test(z.alle[bi]) && !(LI.test(z.seg)", "if (false && /^cells?$/.test(z.alle[bi]) && !(LI.test(z.seg)"],
  ["S1: kein Gerät vor dem Batteriewort", "if (!davorOk(z, bi)) return false;", ""],
  ["S1: Zubehör direkt hinter dem Batteriewort", "if (danach.length && (istZub(danach[0]) || ACC_ERST.has(danach[0])) && !(EINHEIT_ZUB.has(danach[0]) && ahWh)) return false;", "if (danach.length && ACC_ERST.has(danach[0]) && !(EINHEIT_ZUB.has(danach[0]) && ahWh)) return false;"],
  ["S1: Storage/Back/Door hinter dem Batteriewort", "(istZub(danach[0]) || ACC_ERST.has(danach[0]))", "(istZub(danach[0]))"],
  ["S1: Zubehör am Namensende (… Watch Strap)", "if (danach.length && ACC_ENDE.has(danach[danach.length - 1]) && !ahWh) return false;", ""],
  ["S1: nur Rauschen dahinter → Akku", "if (!rest.length) return true;", "if (false) return true;"],
  ["S1: Ersatz-Wort davor", "return davor.some((t) => ERSATZ.has(t)) || z.ersatzVorn ||", "return z.ersatzVorn ||"],
  ["S1: «Replacement For …» davor", "|| z.ersatzVorn || KAPAZITAET", "|| KAPAZITAET"],
  ["S1: Kapazität dahinter/davor", "KAPAZITAET.test(rein ? nm : nach.join(' '));", "false;"],
  ["S1: Kapazität davor zählt bei reinem Qualifier-Präfix", "KAPAZITAET.test(rein ? nm : nach.join(' '))", "KAPAZITAET.test(nach.join(' '))"],
  ["S1: Stecker-Paare dahinter", "const nach = nach0.filter((t, i) => !(STECKER.has(t) && i > 0", "const nach = nach0.filter((t, i) => !(false && STECKER.has(t) && i > 0"],
  ["S2: Mehrzahl ist Akku", "if (/^(?:batteries|batterie|batterien|cells|akkus|accus)$/.test(h) ||", "if (false ||"],
  ["S2: Ah/Wh ist Akku", "/^(?:batteries|batterie|batterien|cells|akkus|accus)$/.test(h) || /\\b\\d+(?:[.,]\\d+)?\\s*(?:ah|wh|kwh)\\b/i.test(nm) ||", "/^(?:batteries|batterie|batterien|cells|akkus|accus)$/.test(h) || false ||"],
  ["S2: LiPo-Spezifikation ist Akku", "|| LIPO_SPEC(nm) || ZELLCODE.test(z.alle.slice(0, 3).join(' '))", "|| ZELLCODE.test(z.alle.slice(0, 3).join(' '))"],
  ["S2: Zellcode ganz vorn ist Akku", "|| ZELLCODE.test(z.alle.slice(0, 3).join(' '))) return false;", ") return false;"],
  ["S2: ab 10 V hinter dem Batteriewort", "/^(?:1\\d|[2-9]\\d|1\\d\\d)(?:[.,]\\d+)?v$/", "/^(?:1\\d|[2-9]\\d|1\\d\\d)(?:[.,]\\d+)?vX$/"],
  ["S2: Ersatz-Wort im Beschreibungsblock", "if (ERSATZ.has(kernWorte[i])) return false; ", ""],
  ["S2: kurzer Name (Länge)", "const kurz = kernWorte.length <= 5 &&", "const kurz = kernWorte.length <= 0 &&"],
  ["S2: kurzer Name (keine Angabe dazwischen)", "&& !kernWorte.some(istSpec) && !ZIELGRUPPE.test(z.rest);", "&& !ZIELGRUPPE.test(z.rest);"],
  ["S2: kurzer Name (Zielgruppe)", "&& !kernWorte.some(istSpec) && !ZIELGRUPPE.test(z.rest);", "&& !kernWorte.some(istSpec);"],
  ["S2: Kleingeräte-Akku (Camera/Headlamp …)", "&& !(kurz && KLEIN_AKKU.has(kernWorte[i]));", ";"],
  ["S2: Besitzer-Wort davor (Fahrzeug, Marke)", "return beschr && i >= 0 && !IMMER_AKKU.has(kernWorte[i])", "return beschr && i >= 0"],
  ["S2: Batteriewort davor", "&& !BATT_KOPF.test(kernWorte[i]) && !(kurz", "&& !(kurz"],
  ["Akku-Hülle (Case/Cover + mAh)", "if (HUELLE.test(z.seg) &&", "if (false && HUELLE.test(z.seg) &&"],
  ["Akku-Hülle: mindestens 1000 mAh", "/\\b(?:[1-9]\\d{3,}|\\d{2,}\\.\\d+k?)\\s*mah\\b/i.test(nm)", "/\\b\\d{2,}\\s*mah\\b/i.test(nm)"],
  ["Akku-Hülle: Box/Shell/Waterproof ist ein Koffer", "&& !/\\b(?:box|shell|waterproof|hard)\\b/i.test(z.seg)) return 'klasse';", ") return 'klasse';"],
  ["Akku-Gürtel", "if (/\\bbatter(?:y|ies)\\s+belt\\b/i.test(z.seg)", "if (/\\bbatter(?:y|ies)X\\s+belt\\b/i.test(z.seg)"],
  ["Gürtel: Nickelband ist Zubehör", "&& !kern.some((w) => istZub(w) && w !== 'belt')) return 'klasse';", ") return 'klasse';"],
  ["Quelle: Powerbank", "const QUELLE = [/\\bpower[- ]?banks?\\b/i, /\\bpowerbanks?\\b/i,", "const QUELLE = [/\\bpowerX[- ]?banks?\\b/i, /\\bpowerbanksX?\\b/i,"],
  ["Quelle: Powerstation", "/\\bpower[- ]?stations?\\b/i, /\\bmobile", "/\\bpowerX[- ]?stations?\\b/i, /\\bmobile"],
  ["Quelle: Mobile Power", "/\\bmobile\\s+power\\b/i, /\\bpower\\s+(?:pack", "/\\bmobileX\\s+power\\b/i, /\\bpower\\s+(?:pack"],
  ["Quelle: Power Pack/Source/Supply", "/\\bpower\\s+(?:pack|source|supply)\\b", "/\\bpowerX\\s+(?:pack|source|supply)\\b"],
  ["Quelle: Charging/Energy Bank", "/\\b(?:charging|energy|backup)\\s+bank\\b/i,", "/\\b(?:chargingX|energyX|backupX)\\s+bank\\b/i,"],
  ["Quelle: Solar Generator", "/\\bsolar\\s+generator\\b/i,", "/\\bsolarX\\s+generator\\b/i,"],
  ["Quelle: Jump Starter", "const STARTHILFE = /\\bjump[\\s-]?start(?:ers?|ing)?\\b|", "const STARTHILFE = /\\bjumpX[\\s-]?start(?:ers?|ing)?\\b|"],
  // v4 17.12.2026: Starthilfe und VR-Kopfband
  ["Starthilfe: Starter Booster", "|\\bstarter\\s+booster\\b|", "|\\bstarterX\\s+booster\\b|"],
  ["Starthilfe: Emergency Start Power", "|\\bemergency\\s+start(?:ing|er)?\\s+power\\b|", "|\\bemergencyX\\s+start(?:ing|er)?\\s+power\\b|"],
  ["Starthilfe: Power Starter", "|\\bpower\\s+starter\\b/i;", "|\\bpowerX\\s+starter\\b/i;"],
  ["Starthilfe: Netz-Ladegerät mit Startfunktion ist frei", " && !(STARTHILFE.test(qm[0]) && NETZ.test(nm) && !KAPAZITAET.test(nm))) {", ") {"],
  ["Starthilfe hinter «with»", "  if (START_MIT.test(nm) && !NETZ.test(nm) && !ACC_QUELLE.has(h)) return 'starthilfe';", ""],
  ["Starthilfe hinter «with»: Kabel/Klemmen sind Zubehör", "(?!\\w*\\s+(?:clamps?|cables?|leads?|wires?|cords?)\\b)/i;   // «… Air Pump", "/i;   // «… Air Pump"],
  ["Starthilfe hinter «with»: Netzgerät", "if (START_MIT.test(nm) && !NETZ.test(nm) && ", "if (START_MIT.test(nm) && "],
  ["Starthilfe: Netzstecker-Muster", "const NETZ = /\\b(?:eu|us|uk|au|ac)[\\s-]*plug\\b|", "const NETZ = /\\b(?:euX|usX|ukX|auX|acX)[\\s-]*plug\\b|"],
  ["Starthilfe: Netz AC 220V", "|\\bmains\\b|\\bac\\s*(?:100|110|120|220|230|240)\\s*v?\\b|", "|\\bmains\\b|"],
  ["Beschreibung: Startstrom", "  if (beschr && (START_STROM.test(beschr) ||", "  if (beschr && (false ||"],
  ["Beschreibung: «jump starter» + Kapazität", "|| (START_TEXT.test(beschr) && /\\b\\d+", "|| (false && /\\b\\d+"],
  ["Beschreibung: «jump starter» nur mit Kapazität", "(START_TEXT.test(beschr) && /\\b\\d+(?:[.,]\\d+)?\\s*(?:mah|ah|wh)\\b/i.test(beschr))", "(START_TEXT.test(beschr))"],
  ["Beschreibung: «not a jump starter» ist verneint", "const START_TEXT = /(?<!\\b(?:not|no|without|cannot|never|non)[\\s-](?:[a-z]+\\s){0,3})", "const START_TEXT = /"],
  ["Beschreibung: Startstrom ab 300 A", "(?:[3-9]\\d\\d|[1-9]\\d{3})\\s*a\\b/i;", "\\d+\\s*a\\b/i;"],
  ["Beschreibung: Netzgerät", "&& !NETZ.test(nm + ' ' + beschr) && !KABEL_NAME", "&& !KABEL_NAME"],
  ["Beschreibung: Kabel/Klemmen im Namen", "&& !KABEL_NAME.test(nm)) return 'starthilfe';", ") return 'starthilfe';"],
  ["Beschreibung: HTML entfernen", ".replace(/<[^>]{0,400}>/g, ' ')", ""],
  ["VR-Kopfband", "  if (KOPFBAND.test(nm) && VR_KONTEXT.test(nm)", "  if (false && KOPFBAND.test(nm) && VR_KONTEXT.test(nm)"],
  ["VR-Kopfband: Elite/Halo Strap", "|\\b(?:elite|halo|comfort)\\s+straps?\\b/i;", "/i;"],
  ["VR-Kopfband: VR-Kontext nötig", "KOPFBAND.test(nm) && VR_KONTEXT.test(nm) && VR_AKKU", "KOPFBAND.test(nm) && VR_AKKU"],
  ["VR-Kopfband: Head Wear als Kontext", "|headsets?|head[\\s-]*wear)\\b/i;", "|headsets?)\\b/i;"],
  ["VR-Kopfband: Akku-Signal nötig", "VR_KONTEXT.test(nm) && VR_AKKU.test(nm) && !VR_GERAET", "VR_KONTEXT.test(nm) && !VR_GERAET"],
  ["VR-Kopfband: Battery Life", "|\\bbatter(?:y|ies)\\s+(?:life|pack)\\b|\\bpower\\s*banks?", "|\\bbatter(?:y|ies)\\s+(?:pack)\\b|\\bpower\\s*banks?"],
  ["VR-Kopfband: with Battery", "|\\b(?:built[\\s-]?in|with|integrated)\\s+(?:[a-z0-9-]+\\s+){0,2}batter(?:y|ies)\\b/i;\nconst VR_GERAET", "/i;\nconst VR_GERAET"],
  ["VR-Kopfband: Gerät (Stirnlampe/Kopfhörer) ist frei", "&& !VR_GERAET.test(nm) &&", "&&"],
  ["VR-Kopfband: Halter/Polster ohne Kapazität ist frei", " && !(VR_ZUB.test(nm) && !KAPAZITAET.test(nm))) return 'vr-akku';", ") return 'vr-akku';"],
  ["Quelle: USV", "/\\bups\\b.*\\d\\s*mah\\b/i,", "/\\bupsX\\b.*\\d\\s*mah\\b/i,"],
  ["Quelle: Charging Treasure", "/\\bcharging\\s+treasure\\b/i,", "/\\bchargingX\\s+treasure\\b/i,"],
  ["Quelle: Portable Charger mit Kapazität", "/\\bportable\\s+(?:power|charger)\\b", "/\\bportableX\\s+(?:power|charger)\\b"],
  ["Quelle: Energy Storage kWh", "/\\benergy\\s+storage\\b.*\\d\\s*(?:ah|wh|kwh)\\b", "/\\benergyX\\s+storage\\b.*\\d\\s*(?:ah|wh|kwh)\\b"],
  ["Quelle: Steckdosenleiste/Spielzeug", "const NICHT_QUELLE = /\\b(?:desktop|hydro|science|experiment|educational|surge|strip|extension|turbine|toy)\\b", "const NICHT_QUELLE = /\\b(?:desktopX|hydroX|scienceX|experimentX|educationalX|surgeX|stripX|extensionX|turbineX|toyX)\\b"],
  ["Quelle: Zubehör-Kopf ohne Kapazität", "const zubehoer = (ACC_QUELLE.has(h) ||", "const zubehoer = (false ||"],
  ["Quelle: Zubehör hinter dem Begriff", "|| (nach.length && ACC_QUELLE.has(nach[0]))) && !KAPAZITAET.test(nm);", ") && !KAPAZITAET.test(nm);"],
  ["Quelle: Kapazität schlägt Zubehörwort", "ACC_QUELLE.has(nach[0]))) && !KAPAZITAET.test(nm);", "ACC_QUELLE.has(nach[0])));"],
  ["Quelle: Mobile Power Supply ist Powerbank", "if (!zubehoer || (MOBILE_POWER.test(nm) && !(ACC_QUELLE.has(h) && !/\\b\\d{3,}\\s*(?:w|wh|kwh|mah|ah)\\b/i.test(nm)))) return 'klasse';", "if (!zubehoer) return 'klasse';"],
  ["Kategorie «Batteries» erkennen", "(?:batteries|battery packs?|power banks?)\\s*$/i;", "(?:batterie|battery packs?|power banks?)\\s*$/i;"],
  ["Kategorie «Battery Packs/Power Banks»", "(?:batteries|battery packs?|power banks?)\\s*$/i;", "(?:batteries)\\s*$/i;"],
  ["Kategorie mit Präfix (Camera Batteries)", "\\s*(?:[\\w&-]+\\s+){0,2}(?:batteries", "\\s*(?:batteries"],
  ["Name fehlt + Kategorie Batteries", "if (!nm) return KAT_BATT.test(cat) ? 'kategorie' : null;", "if (!nm) return null;"],
  ["Kategorie-Weg: Nicht-Lithium", "  if (KAT_BATT.test(cat)) {\n    if (nichtLi) return null;", "  if (KAT_BATT.test(cat)) {\n    if (false) return null;"],
  ["Kategorie-Weg: Akku vorn", "if (akkuVorn(z, nm)) return 'kategorie';", ""],
  ["Kategorie-Weg: Zubehör", "    if (!batt && zubIrgendwo) return null;", ""],
  ["Kategorie-Weg: Batteriewort/Chemie/Kapazität nötig", "return z.alle.some((t) => BATT_KOPF.test(t)) || LI.test(nm) || KAPAZITAET.test(nm) || z.alle.some((t) => IMMER_AKKU.has(t) || ERSATZ.has(t)) || z.alle.every(istQual) ? 'kategorie' : null;", "return 'kategorie';"],
  ["Nicht-Lithium nur ohne Lithium-Wort", "const nichtLi = NICHT_LI.test(nm) && !LI.test(nm);", "const nichtLi = NICHT_LI.test(nm);"],
  ["Nicht-Lithium: Alkaline/Zink/Carbon", "alkaline|alkalin|zinc|carbon(?!\\s*fib)", "alkalineX|alkalinX|zincX|carbonX(?!\\s*fib)"],
  ["Nicht-Lithium: Carbon Fiber ist kein Zink", "carbon(?!\\s*fib)", "carbon"],
  ["Nicht-Lithium: NiMH/NiCd/Nickel", "|ni-?mh|ni-?cd|nickel(?!\\s*plated)|", "|ni-?mhX|ni-?cdX|nickelX(?!\\s*plated)|"],
  ["Nicht-Lithium: Nickel Plated", "nickel(?!\\s*plated)", "nickel"],
  ["Nicht-Lithium: Blei/AGM", "lead[\\s-]?acid|agm|silver\\s+oxide|", "lead[\\s-]?acidX|agmX|silver\\s+oxideX|"],
  ["Nicht-Lithium: AA/AAA", "|aaa?a?)\\b|\\bno\\.?", "|aaaX?a?X)\\b|\\bno\\.?"],
  ["Nicht-Lithium: No 5/7", "\\bno\\.?\\s*[57]\\b|(?<![\\d.])9\\s?v\\b/i;", "\\bnoX\\.?\\s*[57]\\b|(?<![\\d.])9\\s?v\\b/i;"],
  ["Nicht-Lithium: 9 V (nicht 11.9 V)", "(?<![\\d.])9\\s?v\\b/i;", "9\\s?v\\b/i;"],
  ["Name: Kopf = Batterie, kein Gerät davor", "&& !geraetBeschreibung(kern, nm, z)) return 'kopf';", ") return 'kopf';"],
  ["Name: Zelle nur mit Lithium/Kapazität", "(!/^cells?$/.test(h) || LI.test(z.seg) || KAPAZITAET.test(z.seg) || z.alle.some((t) => /^batter/.test(t)))", "(true)"],
  ["Leerer Kopf mit Kapazität", "if (!h && KAPAZITAET.test(nm)) return 'leer';", ""],
  ["Ersatz-Teil ohne Wort Battery", "if (z.ersatzVorn && KAPAZITAET.test(nm) && !zubIrgendwo) return 'ersatz';", ""],
  ["LiPo-Pack ohne Batteriewort", "if (!batt && !zub && LIPO_SPEC(nm)) return 'lipo';", ""],
  ["Nackte Markenzelle (LG HG2 18650 3000mAh)", "return 'zelle';", "return null;"],
  ["NORM: Zero-Width-Zeichen", "\\u200b-\\u200d", "\\u200c-\\u200d"],
  ["S1: Modul/Box MIT Ah/Wh bleibt Akku", "&& !(EINHEIT_ZUB.has(danach[0]) && ahWh)) return false;\n  if (danach.length && ACC_ENDE", ") return false;\n  if (danach.length && ACC_ENDE"],
  ["S1: Marken/Besitzer/Einheiten dahinter sind Rauschen", "!IMMER_AKKU.has(t) && !EINHEIT.has(t) && !EINHEIT_ZUB.has(t));\n  if (!rest.length) return true;", "!EINHEIT.has(t) && !EINHEIT_ZUB.has(t));\n  if (!rest.length) return true;"],
  ["Kategorie-Weg: Gerät mit Akku", "    if (MIT_TEXT(nm)) return null;\n    if (!batt && zubIrgendwo) return null;", "    if (!batt && zubIrgendwo) return null;"],
  ["Name: Akku vorn sperrt", "  if (nichtLi) return null;\n  if (akkuVorn(z, nm)) return 'kopf';", "  if (nichtLi) return null;"],
  ["Name: Gerät mit Akku", "  if (MIT_TEXT(nm)) return null;\n  if (batt &&", "  if (batt &&"],
];

function pruefe(mod) {
  const bad = [];
  for (const [nm, cat, soll] of ALLE) if (mod.akkuEinzeln(nm, cat) !== soll) bad.push(nm.slice(0, 50));
  for (const [nm, cat, be, soll] of orig.FAELLE_BESCHR) if (mod.akkuEinzeln(nm, cat, be) !== soll) bad.push('[B] ' + nm.slice(0, 46));   // v4: Fälle mit CJ-Beschreibung (Liste aus dem Original, nie aus der Mutante)
  return bad;
}

let fehler = 0;
// 0. statisch: kein Kindprozess im Quelltext der Regel
if (/child_process|^\s*import\s|\bimport\s*\(|\brequire\s*\(|process\.binding|\bWorker\b|(?<![.\w])(?:spawn\w*|exec\w*Sync|execFile|fork)\s*\(/m.test(src)) { fehler++; console.log('✗ Quelltext der Regel startet einen Kindprozess'); } else console.log('✓ Quelltext ohne Kindprozess');
// 4. Robustheit
{
  let ok = true;
  for (const v of [undefined, null, 0, 123, {}, [], '', ' ', '\t\n']) {
    try { const a = orig.akkuGrund(v), b = orig.akkuGrund(v, 'Consumer Electronics > Accessories & Parts > Batteries'); if (a !== null || b !== 'kategorie') { ok = false; console.log('✗ ungültige Eingabe', JSON.stringify(v), a, b); } }
    catch (e) { ok = false; console.log('✗ Ausnahme bei ungültiger Eingabe', JSON.stringify(v), e.message); }
  }
  const lang = ['battery '.repeat(2000), 'a'.repeat(50000), '18650 '.repeat(3000) + 'charger', 'with '.repeat(5000), 'Lithium Battery With '.repeat(500), '1 x '.repeat(5000) + 'battery charger', ' '.repeat(100000) + 'x', '3,7V '.repeat(8000),
    'set '.repeat(4000) + 'battery ' + 'and '.repeat(4000) + 'charger', 'Power Bank '.repeat(3000), '| '.repeat(20000) + 'battery', '(' .repeat(20000), 'battery,'.repeat(5000)];
  for (const b of lang) { const t0 = Date.now(); orig.akkuGrund(b, 'Batteries'); orig.akkuGrund(b, ''); const ms = Date.now() - t0; if (ms > 400) { ok = false; console.log(`✗ Laufzeit ${ms} ms bei ${b.length} Zeichen (Backtracking?)`); } }
  for (const v of [undefined, null, 0, 123, {}, [], ' ']) {   // v4: ungültige Beschreibung ändert nichts
    try { if (orig.akkuGrund('Drone Battery', '', v) !== 'kopf' || orig.akkuGrund('Car Tire Inflator Pump', '', v) !== null) { ok = false; console.log('✗ ungültige Beschreibung', JSON.stringify(v)); } }
    catch (e) { ok = false; console.log('✗ Ausnahme bei ungültiger Beschreibung', JSON.stringify(v), e.message); }
  }
  for (const b of ['starting current '.repeat(20000), '<'.repeat(100000), 'peak current: 9'.repeat(10000) + '00A', '<p>'.repeat(30000)]) { const t0 = Date.now(); orig.akkuGrund('Car Tool Kit', '', b); const ms = Date.now() - t0; if (ms > 400) { ok = false; console.log(`✗ Laufzeit ${ms} ms bei Beschreibung ${b.length} Zeichen`); } }
  if (ok) console.log('✓ Robustheit: ungültige Eingaben und lange Namen'); else fehler++;
}

const td = fs.mkdtempSync(path.join(os.tmpdir(), 'akku_mut_'));
try {
  // 1. unveränderte Kopie an anderem Pfad
  const p0 = path.join(td, 'kontrolle', 'akku_einzeln.mjs');
  fs.mkdirSync(path.dirname(p0), { recursive: true });
  fs.writeFileSync(p0, src);
  const m0 = await import(pathToFileURL(p0).href + '?k=0');
  const b0 = pruefe(m0);
  if (b0.length) { fehler++; console.log(`✗ Kopie an anderem Pfad besteht ${b0.length} Fälle nicht:`, b0.slice(0, 12).join(' | ')); } else console.log(`✓ Kopie an anderem Pfad: ${ALLE.length} Fälle (${orig.FAELLE.length} Kern + ${GROSS.length} Spähtrupp/Prüfer/Einzelbedingung) + ${orig.FAELLE_BESCHR.length} mit Beschreibung`);
  // 3. Mutanten
  let erkannt = 0;
  for (const [i, [name, alt, neu]] of MUTANTEN.entries()) {
    const n = src.split(alt).length - 1;
    if (n !== 1) { fehler++; console.log(`✗ Mutant «${name}»: Muster kommt ${n}× vor (muss genau 1× im Quelltext stehen)`); continue; }
    const p = path.join(td, 'm' + i, 'akku_einzeln.mjs');
    fs.mkdirSync(path.dirname(p), { recursive: true });
    fs.writeFileSync(p, src.replace(alt, () => neu));
    let kippt = false;
    try { const m = await import(pathToFileURL(p).href + '?m=' + i); kippt = pruefe(m).length > 0; } catch { kippt = true; }
    if (kippt) erkannt++; else { fehler++; console.log(`✗ Mutant «${name}» blieb unentdeckt (alle ${ALLE.length} Fälle grün)`); }
  }
  console.log(`${erkannt}/${MUTANTEN.length} Mutanten erkannt`);
} finally {
  fs.rmSync(td, { recursive: true, force: true });
}
console.log(fehler ? `${fehler} FEHLER` : 'OK');
process.exit(fehler ? 1 : 0);
