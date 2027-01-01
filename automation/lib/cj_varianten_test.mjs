// Tests für die reine Varianten-Logik. Gegenproben in beide Richtungen; die Zusammenfassung steht am ENDE.
import { farbeDeutsch, groesseNormal, optionsArt, zerlegeOptionen, baueAuswahl, aufrunden90, preisFuer, hinweisText, einheitNormal, groessenSortieren, kuerzel, suitAlsSet } from './cj_varianten.mjs';
let ok = 0, fehl = 0;
const ist = (name, wert, soll) => {
  const a = JSON.stringify(wert), b = JSON.stringify(soll);
  if (a === b) ok++; else { fehl++; console.log('FEHLER', name, '\n  ist  ', a, '\n  soll ', b); }
};

// --- Farben
ist('Light Green', farbeDeutsch('Light Green'), { text: 'Hellgrün', sicher: true });
ist('Dark Blue', farbeDeutsch('Dark Blue'), { text: 'Dunkelblau', sicher: true });
ist('Sky Blue', farbeDeutsch('Sky Blue'), { text: 'Himmelblau', sicher: true });
ist('Pink → Rosa', farbeDeutsch('Pink'), { text: 'Rosa', sicher: true });
ist('Gegenprobe: schon deutsch bleibt', farbeDeutsch('Hellgrün'), { text: 'Hellgrün', sicher: true });
ist('Gegenprobe: Rosa bleibt', farbeDeutsch('Rosa'), { text: 'Rosa', sicher: true });
ist('Unbekannt bleibt unsicher', farbeDeutsch('Moonlight Fantasy'), { text: 'Moonlight Fantasy', sicher: false });
ist('Leer', farbeDeutsch(''), { text: '', sicher: false });
ist('Light Pink', farbeDeutsch('Light Pink'), { text: 'Hellrosa', sicher: true });

// --- Grössen
ist('140x183cm', groesseNormal('140x183cm'), '140 × 183 cm');
ist('140*244', groesseNormal('140*244'), '140 × 244 cm');
ist('30,5x20', groesseNormal('30,5x20'), '30.5 × 20 cm');
ist('XL bleibt', groesseNormal('xl'), 'XL');
ist('36 To 37 → 36–37', groesseNormal('36 To 37'), '36–37');
ist('36to37 ohne Leerzeichen ebenfalls', groesseNormal('36to37'), '36–37');
ist('Wort statt Zahl bleibt (kein Raten)', groesseNormal('Tomato'), 'Tomato');
ist('7.5 To 8 mit Halbgrösse', groesseNormal('7,5 To 8'), '7.5–8');
ist('Zahl allein bleibt', groesseNormal('38'), '38');
ist('One Size', groesseNormal('One Size'), 'Einheitsgrösse');
ist('Gegenprobe: Freitext bleibt', groesseNormal('Für Hunde bis 10 kg'), 'Für Hunde bis 10 kg');

// --- Optionsart
ist('Name Color', optionsArt('Color', ['X']), 'farbe');
ist('Name Size', optionsArt('Size', ['S', 'M']), 'groesse');
ist('Specifications mit Massen → Grösse', optionsArt('Specifications', ['140x114cm', '140x183cm', '140x244cm']), 'groesse');
ist('Specification mit Farben → Farbe', optionsArt('Specification', ['Pink', 'Black', 'Gray']), 'farbe');
ist('Gegenprobe: gemischt bleibt Ausführung', optionsArt('Style', ['Classic', 'Modern']), 'ausfuehrung');

// --- Zerlegung: Vorhang 3 Farben × 3 Grössen
const vorhang = [
  ['White-140x183cm', 'v1'], ['Light Green-140x183cm', 'v2'], ['Apricot-140x183cm', 'v3'],
  ['Apricot-140x114cm', 'v4'], ['Apricot-140x244cm', 'v5'], ['Light Green-140x114cm', 'v6'],
  ['Light Green-140x244cm', 'v7'], ['White-140x114cm', 'v8'], ['White-140x244cm', 'v9'],
].map(([key, vid]) => ({ key, vid }));
const z1 = zerlegeOptionen('Color-Specifications', vorhang);
ist('Vorhang zerlegt', z1.ok && z1.zeilen.length, 9);
const a1 = baueAuswahl(z1);
ist('Vorhang Optionen', a1.optionen.map(o => `${o.name}:${o.werte.join('/')}`), ['Farbe:Weiss/Hellgrün/Aprikose', 'Abmessung:140 × 114 cm/140 × 183 cm/140 × 244 cm']);
ist('Vorhang: nichts unsicher', a1.unsicher, []);
ist('Vorhang v2 = Hellgrün, 183', a1.varianten.find(v => v.vid === 'v2').werte, { Farbe: 'Hellgrün', Abmessung: '140 × 183 cm' });

// --- Schal: Konstante «Excluding Power Bank» wird ein Hinweis, KEINE Auswahl
const farben = ['Pink', 'Black', 'Gray', 'Brown'];
const schal = farben.map((f, i) => ({ key: `Excluding Power Bank-${f}`, vid: 's' + i }));
const a2 = baueAuswahl(zerlegeOptionen('Specification-Color', schal));
ist('Schal: nur Farbe als Option', a2.optionen.map(o => o.name), ['Farbe']);
ist('Schal: Hinweis Powerbank', a2.hinweise, [{ name: 'Specification', wert: 'Excluding Power Bank' }]);
ist('Schal: Farben deutsch', a2.optionen[0].werte, ['Rosa', 'Schwarz', 'Grau', 'Braun']);

// --- Bindestrich im Wert («Rose-Red» als Farbe)
const bs = [{ key: 'Rose-Red-XL', vid: 'a' }, { key: 'Black-XL', vid: 'b' }, { key: 'Rose-Red-M', vid: 'c' }, { key: 'Black-M', vid: 'd' }];
const z3 = zerlegeOptionen('Color-Size', bs);
ist('Bindestrich im Wert', z3.ok && z3.zeilen.map(z => z.werte.join('|')), ['Rose-Red|XL', 'Black|XL', 'Rose-Red|M', 'Black|M']);

// --- Gegenproben: nicht raten
ist('Gegenprobe: mehr Teile als Optionen, kein Anker', zerlegeOptionen('Color-Size', [{ key: 'A-B-C', vid: 'x' }]).ok, false);
ist('Gegenprobe: doppelte Kombination', zerlegeOptionen('Color', [{ key: 'Red', vid: '1' }, { key: 'red', vid: '2' }]).ok, false);
ist('Gegenprobe: 4 Optionen', zerlegeOptionen('A-B-C-D', [{ key: 'a-b-c-d', vid: '1' }]).ok, false);
ist('Gegenprobe: Schlüssel fehlt', zerlegeOptionen('Color', [{ key: '', vid: '1' }]).ok, false);
ist('Gegenprobe: alles konstant', baueAuswahl(zerlegeOptionen('Color', [{ key: 'Red', vid: '1' }])).ok, false);
ist('Gegenprobe: keine Namen', zerlegeOptionen('', [{ key: 'x', vid: '1' }]).ok, false);
// Übersetzung darf keine zwei Werte gleich machen (Pink→Rosa und Rosa)
ist('Gegenprobe: Pink und Rosa kollidieren', baueAuswahl(zerlegeOptionen('Color', [{ key: 'Pink', vid: '1' }, { key: 'Rosa', vid: '2' }])).ok, false);

// --- Preise
ist('aufrunden90 15.16', aufrunden90(15.16), 15.9);
ist('aufrunden90 14.90 bleibt', aufrunden90(14.9), 14.9);
ist('aufrunden90 14.95 → 15.90', aufrunden90(14.95), 15.9);
ist('Preis: gleiche EK → gleicher Preis', preisFuer({ basisPreis: 14.9, basisKostenChf: 10.82, ekBasisUsd: 2.94, ekUsd: 2.94 }).preis, 14.9);
ist('Preis: billigere Variante nie billiger', preisFuer({ basisPreis: 14.9, basisKostenChf: 10.82, ekBasisUsd: 2.94, ekUsd: 2.27 }).preis, 14.9);
ist('Preis: viel teurere Variante teurer', preisFuer({ basisPreis: 14.9, basisKostenChf: 10.82, ekBasisUsd: 2.94, ekUsd: 9.0 }).preis > 14.9, true);
ist('Preis: kleiner Aufschlag unter 5 Rappen bleibt gleich', preisFuer({ basisPreis: 14.9, basisKostenChf: 10.82, ekBasisUsd: 2.94, ekUsd: 2.99 }).preis, 14.9);
ist('Gegenprobe: unbekannte Kosten → Einheitspreis', preisFuer({ basisPreis: 14.9, basisKostenChf: null, ekBasisUsd: 2.94, ekUsd: 9 }).einheitspreis, true);
ist('Gegenprobe: kein Preis', preisFuer({ basisPreis: 0, basisKostenChf: 5, ekBasisUsd: 1, ekUsd: 1 }).ok, false);
ist('Marge der teureren Variante bleibt', (() => { const p = preisFuer({ basisPreis: 14.9, basisKostenChf: 10.82, ekBasisUsd: 2.94, ekUsd: 9.0 }); return p.preis - p.kostenChf >= 14.9 - 10.82 - 0.01; })(), true);

ist('Gegenprobe: Rotary ist keine Farbe', farbeDeutsch('Rotary Phone').sicher, false);
ist('Gegenprobe: Grünkohl ist keine Farbe', farbeDeutsch('Grünkohl').sicher, false);
ist('Dunkelblau bleibt', farbeDeutsch('Dunkelblau'), { text: 'Dunkelblau', sicher: true });

// --- «Style N» → «Modell N» (Uhren-Fall), und es bleibt eindeutig
const uhr = baueAuswahl(zerlegeOptionen('Style', [{ key: 'Style 1', vid: 'u1' }, { key: 'Style2', vid: 'u2' }, { key: 'Style10', vid: 'u3' }]));
ist('Style → Modell', uhr.optionen[0].werte, ['Modell 1', 'Modell 2', 'Modell 10']);
ist('Style: nichts unsicher', uhr.unsicher, []);
ist('Gegenprobe: «Stylish» bleibt unsicher', baueAuswahl(zerlegeOptionen('Style', [{ key: 'Stylish', vid: '1' }, { key: 'Plain', vid: '2' }])).unsicher.length, 2);

// Konfektionsgrössen bleiben «Grösse» (Gegenprobe zu «Abmessung»), sonst fehlte der Kleider-Hinweis bei Kleidern
const kl = baueAuswahl(zerlegeOptionen('Color-Size', [{ key: 'Red-S', vid: '1' }, { key: 'Red-M', vid: '2' }, { key: 'Blue-S', vid: '3' }, { key: 'Blue-M', vid: '4' }]));
ist('Kleid: Grösse bleibt Grösse', kl.optionen.map(o => o.name), ['Farbe', 'Grösse']);
ist('Kein Optionsname löst den Kleider-Hinweis des Themes bei Massen aus', a1.optionen.every(o => !/gr[öo]sse|size/i.test(o.name)), true);

// --- Optionsnamen, Hinweise, KI-Übersetzung (extra)
const tasse = baueAuswahl(zerlegeOptionen('Style-Capacity', [{ key: '1 Style-420ml', vid: '1' }, { key: '2 Style-420ml', vid: '2' }, { key: '1 Style-350ml', vid: '3' }, { key: '2 Style-350ml', vid: '4' }]));
ist('Tasse: Namen Modell × Inhalt', tasse.optionen.map(o => o.name), ['Modell', 'Inhalt']);
ist('Tasse: Werte', tasse.optionen.map(o => o.werte), [['Modell 1', 'Modell 2'], ['350 ml', '420 ml']]);
ist('Tasse: nichts unsicher', tasse.unsicher, []);
ist('Hinweis Inhalt', hinweisText({ name: 'Capacity', wert: '400ml' }), 'Inhalt: 400 ml.');
ist('Hinweis Powerbank', hinweisText({ name: 'Specification', wert: 'Excluding Power Bank' }), 'Ohne Powerbank (nicht im Lieferumfang).');
ist('Gegenprobe: unbekannte Konstante → null', hinweisText({ name: 'Mode', wert: 'Fancy' }), null);
ist('Gegenprobe: Zahl ohne Einheit → null', hinweisText({ name: 'Capacity', wert: 'big' }), null);
ist('einheitNormal 5V', einheitNormal('5v'), '5 V');
const oel = zerlegeOptionen('Color', [{ key: 'Oil Painting Blue', vid: '1' }, { key: 'Cherry Blossom Red', vid: '2' }]);
ist('ohne Übersetzung: unsicher', baueAuswahl(oel).unsicher.length, 2);
const oel2 = baueAuswahl(oel, { wert: { 'Oil Painting Blue': 'Ölgemälde Blau', 'Cherry Blossom Red': 'Kirschblüte Rot' } });
ist('mit Übersetzung: Werte + nichts unsicher', [oel2.optionen[0].werte, oel2.unsicher], [['Ölgemälde Blau', 'Kirschblüte Rot'], []]);
ist('Gegenprobe: gleiche Übersetzung zweier Werte wird abgelehnt', baueAuswahl(oel, { wert: { 'Oil Painting Blue': 'Blau', 'Cherry Blossom Red': 'Blau' } }).ok, false);
ist('Länge heisst Länge', baueAuswahl(zerlegeOptionen('Length', [{ key: '1m', vid: '1' }, { key: '2m', vid: '2' }])).optionen[0].name, 'Länge');

// Dünnes Raster → eine zusammengefasste Auswahl; vollständige Raster bleiben getrennt
const duenn = baueAuswahl(zerlegeOptionen('Style-Capacity', [{ key: '1 Style-420ml', vid: '1' }, { key: '2 Style-420ml', vid: '2' }, { key: '3 Style-350ml', vid: '3' }, { key: '4 Style-350ml', vid: '4' }, { key: '5 Style-240ml', vid: '5' }, { key: '6 Style-240ml', vid: '6' }]));
ist('dünnes Raster: eine Option', duenn.optionen.map(o => o.name), ['Ausführung']);
ist('dünnes Raster: Werte', duenn.optionen[0].werte, ['Modell 1 · 420 ml', 'Modell 2 · 420 ml', 'Modell 3 · 350 ml', 'Modell 4 · 350 ml', 'Modell 5 · 240 ml', 'Modell 6 · 240 ml']);
ist('dünnes Raster: Variante trägt den Wert', duenn.varianten[2].werte, { Ausführung: 'Modell 3 · 350 ml' });
const fast = ['Red', 'Blue', 'Green'].flatMap(f => ['S', 'M', 'L', 'XL'].map(g => ({ key: `${f}-${g}`, vid: f + g }))).slice(0, 11);   // 11 von 12
ist('Gegenprobe: fast vollständiges Raster bleibt getrennt', baueAuswahl(zerlegeOptionen('Color-Size', fast)).optionen.map(o => o.name), ['Farbe', 'Grösse']);

// ── 26.10.2026: «Gold black» galt als «bereits deutsch» (Regex prüfte nur den Anfang) · Codes unter «Color» sind Modelle ──
ist('Gold black → ganz übersetzt', farbeDeutsch('Gold black'), { text: 'Gold / Schwarz', sicher: true });
ist('Gold white → ganz übersetzt', farbeDeutsch('Gold white').text, 'Gold / Weiss');
ist('Silver blue weiterhin richtig', farbeDeutsch('Silver blue').text, 'Silber / Blau');
ist('Gegenprobe: deutsch bleibt deutsch (Bindestrich)', farbeDeutsch('Silber-Schwarz'), { text: 'Silber-Schwarz', sicher: true });
ist('Gegenprobe: Hellgrün bleibt', farbeDeutsch('Hellgrün').text, 'Hellgrün');
ist('Gegenprobe: «Beige-Camel» bleibt unverändert', farbeDeutsch('Beige-Camel'), { text: 'Beige-Camel', sicher: true });
ist('Rose Red Black → Rosenrot / Schwarz', farbeDeutsch('Rose Red Black').text, 'Rosenrot / Schwarz');
ist('Colorful Rose Red', farbeDeutsch('Colorful Rose Red').text, 'Bunt / Rosenrot');
ist('Deep Green + Black', farbeDeutsch('Deep Green Black').text, 'Tiefgrün / Schwarz');
ist('Gegenprobe: unbekanntes Wort bleibt unsicher', farbeDeutsch('Gold noodles').sicher, false);
ist('Gegenprobe: «Goldfisch» ist keine Farbe', farbeDeutsch('Goldfisch').sicher, false);
const codes = baueAuswahl(zerlegeOptionen('Color', ['A', 'B', 'C', 'Black'].map((k, i) => ({ key: k, vid: String(i) }))));
ist('Codes: Option heisst Modell', codes.optionen.map(o => o.name), ['Modell']);
ist('Codes: Werte', codes.optionen[0].werte, ['Modell A', 'Modell B', 'Modell C', 'Schwarz']);
ist('Gegenprobe: echte Farben bleiben Farbe', baueAuswahl(zerlegeOptionen('Color', ['Red', 'Blue', 'Black'].map((k, i) => ({ key: k, vid: String(i) })))).optionen[0].name, 'Farbe');
ist('Gegenprobe: ein einzelner Code unter Farben ist keine Modell-Option', baueAuswahl(zerlegeOptionen('Color', ['Red', 'Blue', 'Black', 'A'].map((k, i) => ({ key: k, vid: String(i) })))).optionen[0].name, 'Farbe');

// ---- 26.12.2026: «Suit» ist bei CJ meist ein Set
ist('Suit wird Set', [['Red Suit', 'Roter Anzug'], ['Suit A', 'Anzug A'], ['Suit2', 'Anzug2'], ['White Suit 8mm', 'Weisser Anzug, 8 mm'], ['Red Plaid Suit', 'Roter Karo Anzug'], ['Green collar suit', 'Grüner Halsbandanzug'], ['Seven Piece Suit', 'Siebenteiliger Anzug'], ['Suit-USB', 'Anzug-USB']].map(([a, b]) => suitAlsSet(a, b)), ['Rotes Set', 'Set A', 'Set 2', 'Weisses Set, 8 mm', 'Rotes Karo-Set', 'Grünes Halsband-Set', 'Siebenteiliges Set', 'Set-USB']);
ist('Echte Anzüge bleiben', [suitAlsSet('Bathing Suit', 'Badeanzug'), suitAlsSet('Sports Suit', 'Trainingsanzug'), suitAlsSet('Black Suit', 'Schwarzer Anzug', "Men's Suits Slim Fit Blazer"), suitAlsSet('Swimsuit', 'Badeanzug'), suitAlsSet('Red', 'Rot')], ['Badeanzug', 'Trainingsanzug', 'Schwarzer Anzug', 'Badeanzug', 'Rot']);
// ---- 26.12.2026: Kürzel nie an die KI (sie machte daraus Farben)
ist('Kürzel erkannt', ['A', 'AB', 'TN01', 'C029 B', '01A', 'color3', 'Style 12', 'G19', 'YBNG02001'].map(kuerzel), ['Modell A', 'Modell AB', 'Modell TN01', 'Modell C029 B', 'Modell 01A', 'Modell 3', 'Modell 12', 'Modell G19', 'Modell YBNG02001']);
ist('kein Kürzel', ['EU', 'US', 'XL', 'Red', 'Set A1', 'Navy Blue', '2XL', 'USB', '40x50cm', 'Round Neck'].map(kuerzel), [null, null, null, null, null, null, null, null, null, null]);
const kessel = baueAuswahl(zerlegeOptionen('style', ['A', 'B', 'C'].map((k, i) => ({ key: k, vid: String(i) }))));
ist('Stil A, B, C: Modell A, B, C, nichts für die KI', [kessel.optionen[0].name, kessel.optionen[0].werte, kessel.unsicher.length], ['Modell', ['Modell A', 'Modell B', 'Modell C'], 0]);
const lack = baueAuswahl(zerlegeOptionen('Color', ['TN01', 'TN02', 'Red'].map((k, i) => ({ key: k, vid: String(i) }))), { wert: { TN01: 'Schwarz', TN02: 'Weiss' } });
ist('Farbcode: auch eine KI-Antwort wird nicht übernommen', [lack.optionen[0].werte, lack.unsicher.length], [['Modell TN01', 'Modell TN02', 'Rot'], 0]);
// ---- 26.12.2026: Grössen der Reihe nach, von Hand geprüfte Namen
ist('Grössen sortiert', groessenSortieren(['XXL', 'XL', 'XS', 'M', 'S', 'L']), ['XS', 'S', 'M', 'L', 'XL', 'XXL']);
ist('Schuhe sortiert', groessenSortieren(['32', '39', '30', '31']), ['30', '31', '32', '39']);
ist('Inhalt sortiert, Liter nach Millilitern', groessenSortieren(['500 ml', '1 Liter', '350 ml']), ['350 ml', '500 ml', '1 Liter']);
ist('gemischte Liste bleibt', groessenSortieren(['Herren S', 'Herren M', 'Kind 2T', 'Baby 3M']), ['Herren S', 'Herren M', 'Kind 2T', 'Baby 3M']);
ist('Halbgrössen', groessenSortieren(['US 7.5 (56 mm)', 'US 7 (54 mm)', 'US 10 (62 mm)']), ['US 7 (54 mm)', 'US 7.5 (56 mm)', 'US 10 (62 mm)']);
const handZer = () => zerlegeOptionen('Color-size', [{ key: 'yellow-S', vid: '1' }, { key: 'Yellow-XL', vid: '2' }, { key: 'Rosy Dawn-S', vid: '3' }]);
ist('ohne Hand: gleiche Farbe gross und klein geschrieben = nicht baubar', baueAuswahl(handZer()).ok, false);
const handAuswahl = baueAuswahl(handZer(), { hand: { werte: { yellow: 'Gelb', Yellow: 'Gelb', 'Rosy Dawn': 'Zartrosa' }, namen: { Color: 'Ton' } } });
ist('Hand: zusammengelegt, benannt, nichts unsicher', [handAuswahl.optionen.map(o => [o.name, o.werte]), handAuswahl.unsicher.length], [[['Ton', ['Gelb', 'Zartrosa']], ['Grösse', ['S', 'XL']]], 0]);
ist('Hand: jede Variante behält ihre CJ-Nummer', handAuswahl.varianten.map(v => v.vid + v.werte.Ton + v.werte['Grösse']), ['1GelbS', '2GelbXL', '3ZartrosaS']);
ist('Hand: zwei gleiche Kombinationen werden abgelehnt', baueAuswahl(zerlegeOptionen('Color-size', [{ key: 'yellow-S', vid: '1' }, { key: 'Amber-S', vid: '2' }, { key: 'Red-S', vid: '3' }, { key: 'Red-M', vid: '4' }]), { hand: { werte: { yellow: 'Gelb', Amber: 'Gelb' } } }).grund, 'Handübersetzung macht zwei Kombinationen gleich');

// --- Schnitt von Hand: Werte mit eigenem Bindestrich (01.01.2027, Uhrenarmband «Black -38-40MM», Halskrause «Brown-20-23cm»)
const uhrband = [{ key: 'Black -38-40MM', vid: '1' }, { key: 'Black -42-44MM', vid: '2' }, { key: 'Rose gold-38-40MM', vid: '3' }, { key: 'Rose gold-42-44MM', vid: '4' }];
const handSchnitt = '^(.+?)\\s*-(\\d+-\\d+.*)$';
ist('Gegenprobe: ohne Schnitt nicht zerlegbar', zerlegeOptionen('Color-style', uhrband).ok, false);
ist('Schnitt: Farbe und Spanne getrennt', zerlegeOptionen('Color-style', uhrband, { schnitt: handSchnitt }).zeilen.map(z => z.werte.join('|')), ['Black|38-40MM', 'Black|42-44MM', 'Rose gold|38-40MM', 'Rose gold|42-44MM']);
ist('Schnitt: eine Variante passt nicht → abgelehnt', zerlegeOptionen('Color-style', [...uhrband, { key: 'Silver', vid: '5' }], { schnitt: handSchnitt }).ok, false);
ist('Schnitt: falsche Zahl von Gruppen → abgelehnt', zerlegeOptionen('Color-style', uhrband, { schnitt: '^(.+)$' }).ok, false);
ist('Schnitt: doppelte Kombination → abgelehnt', zerlegeOptionen('Color-style', [...uhrband, { key: 'Black-38-40mm', vid: '6' }], { schnitt: handSchnitt }).ok, false);
ist('Schnitt: Leerzeichen am Rand fallen weg', zerlegeOptionen('Color-style', uhrband, { schnitt: '^([^-]+)-(.*)$' }).zeilen[0].werte, ['Black', '38-40MM']);
ist('Schnitt: leerer Teil → abgelehnt', zerlegeOptionen('Color-style', [{ key: ' -38-40MM', vid: '1' }, { key: 'Black-42-44MM', vid: '2' }], { schnitt: '^(.*?)\\s*-(\\d+-\\d+.*)$' }).ok, false);

// --- Zwei Schreibweisen desselben Werts sind keine Auswahl (01.01.2027, Sitzkissen «48×48cm» und «48x48cm»)
const sitz = [{ key: 'Brown-48×48cm', vid: '1' }, { key: 'Green-48x48cm', vid: '2' }];
const sitzHand = { namen: { Color: 'Farbe' }, werte: { Brown: 'Braun', Green: 'Grün', '48×48cm': '48 × 48 cm', '48x48cm': '48 × 48 cm' } };
ist('Hand: gleich benannte Werte werden ein Hinweis', [baueAuswahl(zerlegeOptionen('Color-Size', sitz), { hand: sitzHand })].map(a => [a.optionen.map(o => o.name), a.hinweise.map(h => h.name)])[0], [['Farbe'], ['Size']]);
ist('Gegenprobe: verschieden benannte Werte bleiben eine Auswahl', baueAuswahl(zerlegeOptionen('Color-Size', sitz), { hand: { ...sitzHand, werte: { ...sitzHand.werte, '48x48cm': '50 × 50 cm' } } }).optionen.length, 2);

console.log(`${ok} ok, ${fehl} Fehler`);
process.exit(fehl ? 1 : 0);
