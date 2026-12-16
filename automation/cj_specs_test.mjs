// cj_specs_test.mjs — Testfälle für das Uhren-Datenblatt und den Lieferumfang in cj_specs.mjs (05.12.2026).
// Anlass: Betreiber «cj details in unseren shop auch gleich oder besser». Je Schutzbedingung ein Fall, in dem NUR sie entscheidet
// (Mutationsprobe: `node automation/cj_specs_mutation.mjs` baut je Bedingung eine Kopie ohne sie und verlangt, dass dieser Test dann rot wird).
// Die Beschreibungen sind echte CJ-Texte (gekürzt), gelesen am 05.12.2026 über product/query.
//   node automation/cj_specs_test.mjs          → Quelle ./cj_specs.mjs
//   SPECS=/pfad/zur/kopie.mjs node automation/cj_specs_test.mjs
const M = await import(process.env.SPECS ? 'file://' + process.env.SPECS : './cj_specs.mjs');
const { specZeilen, uhrZeilen, lieferumfang, wasserTiefe, istUhr, normMass, datenblattPaare, produktdetails, extractSpecs, blockZeilen, upgradeErlaubt, zusammenfuehren, blockHtml, quarzBatterie } = M;
let fehler = 0; const ok = (c, m) => { if (!c) { fehler++; console.log('  ✗', m); } else console.log('  ✓', m); };
const J = r => r.map(x => (x ? x.join(': ') : String(x))).join(' · ');
const hat = (rows, k) => rows.find(([a]) => a === k)?.[1];
const CAT_UHR = "Jewelry & Watches > Mens Watches > Quartz Watches";

// --- Fixture A: Quarzuhr, vollständiges Datenblatt (multifunktionaler-chronograph-sport-quarzuhr-026688, gekürzt)
const A = { categoryName: CAT_UHR, productNameEn: "Multifunctional Chronograph Luminous Calendar Men's Watch Sport Quartz", materialNameEn: '["Metal"]', productWeight: '102.00', productProEn: '["BATTERY"]',
  description: '<p><b>Product Information:<br></b>  Display type number<br>style: Casual<br>Waterproof: Yes<br>Waterproof performance: 30M<br>Movement type: Quartz<br>Thickness: 13mm<br>Dial diameter: 53mm<br>Crown type: spiral crown<br>Mirror. Mineral wear-resistant crystal<br>Buckle style: pin buckle<br>Buckle material: stainless steel<br>Strap material: genuine leather<br>Dial shape: round<br>Case material: alloy<br>Color: black with black side<br><br><b>  packing list:<br></b>Quartz watch *1</p><p><img src="https://x/y.jpg"></p>' };
console.log('Uhren-Datenblatt (Fixture A, echter CJ-Text):');
const a = specZeilen(A, 'Multifunktionale Chronograph-Quarzuhr für Herren');
ok(hat(a, 'Gehäusedurchmesser') === '53 mm', 'Durchmesser «53mm» → «53 mm»: ' + hat(a, 'Gehäusedurchmesser'));
ok(hat(a, 'Dicke') === '13 mm', 'bei Uhren auch die allgemeine «Dicke»-Zeile mit Leerzeichen («13mm» → «13 mm»), damit die Tabelle einheitlich liest: ' + hat(a, 'Dicke'));
ok(hat(a, 'Gehäusematerial') === 'Metall-Legierung' && hat(a, 'Armbandmaterial') === 'Leder' && hat(a, 'Schliessenmaterial') === 'Edelstahl', 'Gehäuse/Armband/Schliesse übersetzt: ' + J(a));
ok(hat(a, 'Uhrwerk') === 'Quarz' && hat(a, 'Zifferblattform') === 'rund', 'Uhrwerk und Zifferblattform');
ok(/^30 m \(nur spritzwassergeschützt/.test(hat(a, 'Wasserdichtigkeit') || ''), '30M → «30 m (nur spritzwassergeschützt, …)»: ' + hat(a, 'Wasserdichtigkeit'));
ok(!a.some(([k]) => k === 'Wasserdicht'), '«Wasserdicht: ja» fällt, wenn die Tiefe da ist (sie widerspräche «nur Spritzwasser»)');
ok(!a.some(([k]) => k === 'Material'), 'allgemeine «Material»-Zeile fällt neben dem Gehäusematerial');
ok(hat(a, 'Lieferumfang') === '1 × Quarzuhr', 'Packliste «Quartz watch *1» (Wert steht in der Folgezeile): ' + hat(a, 'Lieferumfang'));
ok(!a.some(([k]) => k === 'Anzeige' || k === 'Uhrglas'), '«Display type number» (kein Doppelpunkt) und «Mirror. …» (Punkt) ergeben keine Zeile — nichts geraten');
ok(a.findIndex(([k]) => k === 'Gehäusedurchmesser') < a.findIndex(([k]) => k === 'Gewicht') && a[a.length - 1][0] === 'Lieferumfang', 'Reihenfolge: Durchmesser vor Gewicht, Lieferumfang zuletzt');
ok(produktdetails(A, 'x').includes('<li><strong>Gehäusedurchmesser:</strong> 53 mm</li>'), 'produktdetails() schreibt die Zeile im Theme-Format <li><strong>K:</strong> V</li>');
// 16.12.2026 (Landeseiten 17–32): analoge Quarzuhr → «Batterie», nicht «Batterie/Akku» (verspricht sonst ein Ladekabel)
ok(hat(a, 'Stromversorgung') === 'Batterie', 'analoge Quarzuhr mit BATTERY-Merkmal → «Stromversorgung: Batterie»: ' + hat(a, 'Stromversorgung'));
const aMech = specZeilen({ ...A, productNameEn: "Men's Simple Dial Watch", description: A.description.replace('Movement type: Quartz', 'Movement type: Automatic').replace('Quartz watch *1', 'Watch *1') }, 'Herrenuhr mit Zifferblatt');
ok(hat(aMech, 'Uhrwerk') === 'Automatik' && !aMech.some(([k]) => k === 'Stromversorgung'), 'Uhrwerk Automatik → keine Stromzeile: ' + J(aMech));
const aSmart = specZeilen({ ...A, description: A.description.replace('Display type number', 'Display type: digital') }, 'Quarzuhr');
ok(hat(aSmart, 'Stromversorgung') !== 'Batterie', 'Anzeige digital → Stromzeile bleibt unverändert: ' + hat(aSmart, 'Stromversorgung'));
ok(quarzBatterie('Quarzuhr USB rechargeable', 'Quarz') === false && quarzBatterie('Herrenuhr Quarz', 'Quarz') === true && quarzBatterie('Uhr', null) === false, 'quarzBatterie: USB/Akku-Hinweis nein, Quarz ja, unbekanntes Werk nein');

// --- Fixture B: elektronische Uhr (leuchtende-doppel-display-armbanduhr-f2b837, gekürzt)
const B = { categoryName: 'Consumer Electronics / Smart Electronics / Smart Watches', productNameEn: 'Double display luminous electronic watch', materialNameEn: '["Metal"]', productWeight: '100.00', productProEn: '["BATTERY"]',
  description: '<p>Special functions: luminous, alarm, calendar<br>Display type: pointer + number<br>Applicable people: general<br>Waterproof: Yes<br>Waterproof performance: 30M<br>Movement type: electronic<br>Thickness: 14mm<br>Dial diameter: 47mm<br>Mirror material: mineral strengthened glass mirror</p>' };
const b = specZeilen(B, 'Leuchtende Doppel-Display-Armbanduhr');
console.log('Fixture B:');
ok(hat(b, 'Uhrglas') === 'Mineralglas (gehärtet)', 'Uhrglas «mineral strengthened glass mirror» → «Mineralglas (gehärtet)»');
ok(hat(b, 'Uhrwerk') === 'Elektronisch', '«electronic» → «Elektronisch»');
ok(!b.some(([k]) => k === 'Anzeige'), '«pointer + number» ist mehrdeutig → keine Anzeige-Zeile (fail-closed)');
ok(hat(b, 'Für') === 'Unisex', '«Applicable people: general» → «Für: Unisex» (nur bei Uhren)');
ok(hat(b, 'Material') === 'Metall', 'ohne Gehäusematerial bleibt die allgemeine «Material»-Zeile');

// --- Gate: nur Uhren
console.log('Gate «nur Uhren»:');
const C = { categoryName: 'Phones & Accessories > Mobile Phone Accessories > Phone Cases', productNameEn: 'Phone case', materialNameEn: '["Silicone"]',
  description: '<p>Case material: silicone<br>Strap width: 20mm<br>Applicable people: general<br>Dial diameter: 46mm<br>Packing list: Phone case*1</p>' };
const c = specZeilen(C, 'Handyhülle');
ok(!c.some(([k]) => /Gehäuse|Armband|Für|Uhr/.test(k)), 'Handyhülle bekommt keine Uhren-Zeilen («Case material», «Strap width», «Applicable people»): ' + J(c));
const D = { categoryName: 'Jewelry & Watches > Fashion Jewelry > Bracelets & Bangles', productNameEn: 'Cable Bracelet', materialNameEn: '["Metal"]',
  description: '<p>Strap width: 20mm<br>Case material: alloy<br>packaging list:<br>1* Bracelet / 1* Necklace</p>' };
ok(istUhr(D) === false, 'Kopfkategorie «Jewelry & Watches» allein macht noch keine Uhr');
const d = specZeilen(D, 'Armband');
ok(!d.some(([k]) => /Gehäuse|Armband/.test(k)) && hat(d, 'Lieferumfang') === '1 × Armband, 1 × Halskette', 'Armband: keine Uhren-Zeilen, aber Lieferumfang gilt für alle Produkte: ' + J(d));
ok(istUhr({ categoryName: '', productNameEn: "Men's Quartz Watch" }) === true, 'ohne Kategorie entscheidet der Produktname («Watch»)');
ok(istUhr({ categoryName: 'Home', productNameEn: 'Watch Winder Box' }) === false, 'eine Kategorie, die nur aus dem Kopf besteht, ist trotzdem eine Kategorie: der Produktname darf sie nicht überstimmen');
ok(istUhr({ categoryName: 'Home, Garden & Furniture > Home Storage > Watch Boxes', productNameEn: 'Watch Winder Box' }) === true && istUhr({ categoryName: 'Home > Storage', productNameEn: 'Watch Winder Box' }) === false,
  'mit Kategorie entscheidet die Kategorie, nicht der Produktname (Uhrenbeweger in «Home Storage» ist keine Uhr)');

// --- Fail-closed: unbekannte Werte lassen die Zeile weg
console.log('Fail-closed:');
const uh = (desc, titel = '') => uhrZeilen(desc, titel, []);
ok(uh('Mirror material: hardlex special glass').length === 0, 'unbekanntes Uhrglas → keine Zeile');
ok(uh('Movement type: Miyota 2035').length === 0, 'unbekanntes Uhrwerk → keine Zeile');
ok(uh('Dial shape: irregular').length === 0, 'unbekannte Zifferblattform → keine Zeile');
ok(uh('Strap material: moon dust').length === 0, 'unbekanntes Armbandmaterial → keine Zeile');
ok(uh('Buckle material: Pin buckle').length === 0, '«Buckle material: Pin buckle» (Datenfehler bei CJ) → keine Zeile');
ok(lieferumfang('Packing list: Smart watch * 1, magnetic charging stand * 1, operation manual * 1') === null, 'ein unbekanntes Wort in der Packliste → KEINE Zeile (nie die halbe Packliste)');
ok(lieferumfang('Packing list: Floor Mat x 1pc') === null, 'unbekannter Gegenstand → keine Zeile');
ok(J([lieferumfang('Packing list: Watch *1pc')]) === 'Lieferumfang: 1 × Uhr', '«Watch *1pc»');
ok(J([lieferumfang('package contents: 1X Quartz watch')]) === 'Lieferumfang: 1 × Quarzuhr', '«1X Quartz watch» (Zahl vorn)');
ok(lieferumfang('Packing list: Watch + Gift box * 1') === null, '«Watch + Gift box * 1» (Zahl nur beim zweiten Teil) → keine Zeile, nie eine erfundene Zahl');
ok(lieferumfang('Packing list: Watch x 0') === null, 'Menge 0 → keine Zeile');

// --- Plausibilität der Masse
console.log('Masse:');
ok(uh('Dial diameter: 460mm').length === 0, 'Tippfehler «460mm» (ausserhalb 15–70 mm) → keine Zeile');
ok(uh('Dial diameter: 46').length === 0, 'ohne Einheit weiss niemand, ob mm oder cm gemeint ist → keine Zeile');
ok(hat(uh('Dial diameter: 4.6cm'), 'Gehäusedurchmesser') === '4.6 cm', '«4.6cm» → «4.6 cm» (Einheit bleibt, Spanne wird in mm geprüft)');
ok(hat(uh('Strap width: 22 millimeters'), 'Armbandbreite') === '22 mm', '«22 millimeters» → «22 mm»');
ok(hat(uh('Strap length: 140-230mm'), 'Armbandlänge') === '140-230 mm', 'Spanne «140-230mm»');
ok(uh('Strap width: 70mm').length === 0, 'Armbandbreite 70 mm (ausserhalb 8–35) → keine Zeile');
const CJ_TEXT_DICKE = 'Dial diameter: 49.5 millimeters\nWidth of alloy strap (near the dial): 22 millimeters\nDial thickness: 9 millimeters';   // wörtlich aus herrenuhr-executive-business-quarz (CJ, 05.12.2026)
ok(uh(CJ_TEXT_DICKE).map(([k, v]) => `${k}=${v}`).join('|') === 'Gehäusedurchmesser=49.5 mm|Dicke=9 mm|Armbandbreite=22 mm', 'echter CJ-Text: Durchmesser, Dicke, Armbandbreite in dieser Reihenfolge: ' + JSON.stringify(uh(CJ_TEXT_DICKE)));
ok(uh('Dial thickness: 90 millimeters').length === 0, 'Dicke 90 mm (ausserhalb 3–30, Tippfehler für 9.0) → keine Zeile');
ok(uh('Dial thickness: 2 millimeters').length === 0, 'Dicke 2 mm (unter 3) → keine Zeile');
ok(uh('Dial thickness: 9').length === 0, 'Dicke ohne Einheit → keine Zeile');
ok(uh('Thickness: 90 millimeters').length === 0, 'ein nacktes «Thickness» ist kein Uhren-Schlüssel der Uhren-Tabelle (das allgemeine Wörterbuch entscheidet darüber)');
ok(uh('Width of alloy strap (near the dial): 220 millimeters').length === 0, 'Armbandbreite «near the dial» 220 mm (ausserhalb 8–35) → keine Zeile');
ok(normMass('15.5MM / 10mm × 20cm') === '15.5 mm / 10 mm × 20 cm', 'normMass: Leerzeichen vor der Einheit, Einheit klein');

// --- Wasserdichtigkeit
console.log('Wasserdichtigkeit:');
ok(/^30 m \(nur spritzwassergeschützt/.test(wasserTiefe('30M')) && /^30 m \(nur spritz/.test(wasserTiefe('3 ATM')) && /^30 m \(nur spritz/.test(wasserTiefe('30 meters')), '30M = 3 ATM = 30 meters');
ok(wasserTiefe('50M') === '50 m (Herstellerangabe)', 'über 30 m nur die Herstellerangabe, keine Deutung');
ok(wasserTiefe('0M') === null && wasserTiefe('999M') === null && wasserTiefe('waterproof') === null && wasserTiefe('') === null, 'Unsinn → null');
const w = specZeilen({ ...A, description: '<p>Waterproof: Yes<br>Dial diameter: 40mm</p>' }, 'Uhr');
ok(hat(w, 'Wasserdicht') === 'spritzwassergeschützt im Alltag (kein Prüfwert angegeben)', '«Waterproof: Yes» ohne Tiefe → ehrliche Formulierung statt «ja» (16.12., #114): ' + hat(w, 'Wasserdicht'));
ok(upgradeErlaubt([['Wasserdicht', 'ja']], [['Wasserdicht', 'spritzwassergeschützt im Alltag (kein Prüfwert angegeben)'], ['Uhrwerk', 'Quarz']]).ok, 'Upgrade: alter Block «Wasserdicht: ja» darf der ehrlichen Formulierung weichen');
const w2 = specZeilen({ ...A, description: '<p>Water resistance: Not waterproof<br>Dial diameter: 40mm</p>' }, 'Uhr');
ok(hat(w2, 'Wasserdicht') === 'nein', '«Water resistance: Not waterproof» → «Wasserdicht: nein»');

// --- Material gegen den Titel
console.log('Material gegen Titel:');
const E = { categoryName: CAT_UHR, productNameEn: 'Watch', materialNameEn: '["Metal"]', description: '<p>Strap material: silicone<br>Case material: alloy</p>' };
ok(hat(specZeilen(E, 'Quarzuhr mit Silikonarmband'), 'Armbandmaterial') === 'Silikon', 'Titel nennt Silikon und die Zeile auch → bleibt');
ok(!specZeilen(E, 'Uhr mit Edelstahlarmband').some(([k]) => /material$/.test(k) && k !== 'Material'), 'Titel «Edelstahlarmband» widerspricht «Silikon» → Uhren-Materialzeilen fallen (der Titel darf nicht widersprochen werden)');
ok(hat(specZeilen({ ...E, description: '<p>Strap material: steel</p>' }, 'Uhr mit Edelstahlarmband'), 'Armbandmaterial') === 'Stahl', '«steel» + Titel «Edelstahl» ist kein Widerspruch');
ok(hat(specZeilen({ ...E, description: '<p>Case material: alloy</p>' }, 'Uhr'), 'Material') === undefined, 'Gehäusematerial ersetzt die allgemeine Zeile');
const onlyStrap = specZeilen({ ...E, description: '<p>Strap material: Wood</p>' }, 'Uhr');
ok(hat(onlyStrap, 'Material') === 'Metall' && hat(onlyStrap, 'Armbandmaterial') === 'Holz', 'nur das Armband allein ersetzt die allgemeine «Material»-Zeile NICHT');

// --- Regression: nichts anderes ändert sich
console.log('Regression (Nicht-Uhren bleiben wie vorher):');
const N = { categoryName: 'Home Improvement > Tools > Hand Tools', productNameEn: 'Tool', materialNameEn: '["Metal"]', productWeight: '300', description: '<p>Thickness: 10mm<br>Size: 20*30cm</p>' };
const n = specZeilen(N, 'Werkzeug');
ok(hat(n, 'Dicke') === '10mm' && hat(n, 'Masse') === '20 × 30cm', 'Nicht-Uhr: Werte unverändert («10mm» ohne Leerzeichen, wie bisher): ' + J(n));
ok(JSON.stringify(extractSpecs('Size: 20*30cm<br>Weight: 218g')) === JSON.stringify([['Masse', '20 × 30cm'], ['Gewicht', '218g']]), 'extractSpecs unverändert');
ok(datenblattPaare('<p>Ab: 1<br>Packing list:<br>Watch*1</p>').length === 2, 'datenblattPaare: Folgezeile als Wert');

// --- Upgrade eines vorhandenen Blocks
console.log('Upgrade (vorhandener Block → neuer Block):');
const gespeichert = '<div class="ls-produktdetails">\n<h4>Produktdetails</h4>\n<ul>\n<li>\n<strong>Material:</strong> Metall, Holz</li>\n<li>\n<strong>Gewicht:</strong> ca. 55 g</li>\n<li>\n<strong>Dicke:</strong> 14mm</li>\n<li>\n<strong>Wasserdicht:</strong> ja</li>\n</ul>\n</div>';
const alt = blockZeilen(gespeichert);
ok(JSON.stringify(alt) === JSON.stringify([['Material', 'Metall, Holz'], ['Gewicht', 'ca. 55 g'], ['Dicke', '14mm'], ['Wasserdicht', 'ja']]), 'blockZeilen liest den von Shopify mit Zeilenumbrüchen gespeicherten Block: ' + JSON.stringify(alt));
const neuOk = [['Gehäusedurchmesser', '50 mm'], ['Dicke', '14 mm'], ['Gehäusematerial', 'Holz'], ['Wasserdichtigkeit', '30 m (nur spritzwassergeschützt, nicht zum Schwimmen)'], ['Gewicht', 'ca. 55 g']];
ok(upgradeErlaubt(alt, neuOk).ok === true, 'Upgrade erlaubt: «14mm» = «14 mm», «Material» und «Wasserdicht: ja» sind absichtlich verdrängt');
ok(upgradeErlaubt(alt, [['Gehäusedurchmesser', '50 mm'], ['Dicke', '14 mm'], ['Gewicht', 'ca. 55 g'], ['Wasserdichtigkeit', '30 m']]).ok === false, 'ohne Gehäusematerial darf «Material» NICHT verschwinden');
ok(upgradeErlaubt(alt, [['Material', 'Metall, Holz'], ['Gewicht', 'ca. 55 g'], ['Dicke', '14 mm'], ['Gehäusematerial', 'Holz']]).ok === false, '«Wasserdicht: ja» darf nur durch eine Tiefe verdrängt werden');
ok(upgradeErlaubt(alt, [['Material', 'Metall, Holz'], ['Gewicht', 'ca. 56 g'], ['Dicke', '14 mm'], ['Wasserdicht', 'ja'], ['Gehäusedurchmesser', '50 mm']]).ok === false, 'ein geänderter Wert (Gewicht 55 → 56 g) bricht den Upgrade ab');
ok(upgradeErlaubt(alt, [['Material', 'Metall, Holz'], ['Gewicht', 'ca. 55 g'], ['Dicke', '14 mm'], ['Wasserdicht', 'ja']]).ok === false, 'nichts Neues → kein Schreiben');
ok(upgradeErlaubt([['Wasserdicht', 'nein']], [['Wasserdichtigkeit', '30 m'], ['Gehäusedurchmesser', '40 mm']]).ok === false, '«Wasserdicht: nein» wird nie durch eine Tiefe ersetzt (Widerspruch bliebe verborgen)');
ok(upgradeErlaubt([['Gewicht', 'ca. 55 g']], [['Gewicht', 'ca. 55 g'], ['Lieferumfang', '1 × Uhr']]).ok === true, 'reine Ergänzung ist erlaubt');

// --- Zusammenführen (alte Zeilen eines früheren Schreibers bleiben)
console.log('Zusammenführen:');
const alt2 = [['Material', 'Metall'], ['Farbe', 'Schwarz, Silber'], ['Versand', 'Direktversand'], ['Wasserdicht', 'ja'], ['Gewicht', 'ca. 100 g']];
const neu2 = [['Gehäusedurchmesser', '46 mm'], ['Gehäusematerial', 'Metall-Legierung'], ['Wasserdichtigkeit', '30 m'], ['Gewicht', 'ca. 100 g']];
const mz = zusammenfuehren(alt2, neu2);
ok(JSON.stringify(mz.map(r => r[0])) === JSON.stringify(['Gehäusedurchmesser', 'Gehäusematerial', 'Wasserdichtigkeit', 'Gewicht', 'Farbe', 'Versand']), 'neue Zeilen zuerst; «Farbe» und «Versand» (älterer Schreiber) bleiben; «Material» und «Wasserdicht: ja» sind verdrängt: ' + mz.map(r => r[0]).join(','));
ok(upgradeErlaubt(alt2, mz).ok === true, 'das Zusammengeführte besteht den Upgrade-Test');
ok(zusammenfuehren([['Wasserdicht', 'nein']], [['Wasserdichtigkeit', '30 m']]).some(([k]) => k === 'Wasserdicht'), '«Wasserdicht: nein» wird nie verdrängt');
ok(zusammenfuehren([['Gewicht', 'ca. 55 g']], [['Gewicht', 'ca. 56 g']]).filter(([k]) => k === 'Gewicht').length === 1, 'gleicher Schlüssel: nur eine Zeile, der neue Wert gilt');
ok(blockHtml([['A', 'x<y']]) === '<div class="ls-produktdetails"><!--ls-feed-details--><h4>Produktdetails</h4><ul><li><strong>A:</strong> x&lt;y</li></ul></div>' && blockHtml([]) === '', 'blockHtml: Theme-Format, «<» maskiert, leer bleibt leer');
const wX = specZeilen({ ...A, description: '<p>Waterproof: No<br>Waterproof performance: 30M<br>Dial diameter: 40mm</p>' }, 'Uhr');
ok(hat(wX, 'Wasserdicht') === 'nein' && !wX.some(([k]) => k === 'Wasserdichtigkeit'), 'Widerspruch in CJ («Waterproof: No» + «30M»): keine positive Wasseraussage in unserer Tabelle: ' + J(wX));

console.log(fehler ? `\n${fehler} FEHLER` : '\nalle Faelle bestanden'); process.exit(fehler ? 1 : 0);
