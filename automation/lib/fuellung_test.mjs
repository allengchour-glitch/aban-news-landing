import { fuellungStand, stoffBaumwolle, nenntDaunen, fuellungRichtig, fuellungTor, kunstfaserStellen, kunstfaserWort, istPpWatte } from './fuellung.mjs';
let gut = 0, alle = 0; const ok = (n, b) => { alle++; if (b) gut++; else console.log('  FALSCH', n); }; const r = (t, b) => fuellungRichtig(t, { baumwolle: b });
ok('白鸭绒 → daune', fuellungStand('轻奢短款90白鸭绒羽绒服女2023冬季') === 'daune');
ok('White Duck Down → daune, auch neben «padded»', fuellungStand('Padded coat Filler: White Duck Down') === 'daune');
ok('羽绒棉服 → watte', fuellungStand('冬季新款羽绒棉服女短款高级感棉袄 Women\'s Short Puffer Down Jacket Coats') === 'watte');
ok('棉服 «cotton jacket» → watte', fuellungStand('Black Hooded Cotton Jacket Casual 黑色连帽棉服') === 'watte');
ok('Down cotton → watte', fuellungStand('Filler: Down cotton Style') === 'watte' && fuellungStand('Filler: Down and cotton') === 'watte');
ok('imitation duck down → nicht Tier', fuellungStand('imitation duck down filling, 仿羽绒') === 'watte');
ok('羽绒服 ohne 棉 → daune', fuellungStand('跨境羽绒服女士短款') === 'daune');
ok('nichts → unklar', fuellungStand('Winter coat polyester') === 'unklar' && fuellungStand(null) === 'unklar');
ok('Stoff Baumwolle', stoffBaumwolle('Main fabric composition: Cotton Style') && stoffBaumwolle('100% cotton') && !stoffBaumwolle('Cotton-padded jacket Main fabric composition: Polyester') && !stoffBaumwolle('Material: cotton padded'));
ok('nennt Daunen', nenntDaunen('Kurze Daunenjacke') && nenntDaunen('Füllung aus Gänsedaunen') && !nenntDaunen('Kunstdaunen') && !nenntDaunen('Rechne nicht: keine Daunen') && !nenntDaunen('Daunenimitat-Füllung'));
ok('Titel Daune', r('Kurze Daunenjacke für Damen – Kaffeebraun') === 'Kurze Winterjacke für Damen – Kaffeebraun' && r('Eleganter Daunenmantel, knielang') === 'Eleganter Wintermantel, knielang');
ok('Titel Winter-Daunenjacke', r('Lange Winter-Daunenjacke für Damen') === 'Lange Winterjacke für Damen' && r('Herren Winter Daunenjacke mit Stehkragen') === 'Herren Winterjacke mit Stehkragen');
ok('Titel Mischwort', r('Damen Daunen-Baumwollweste') === 'Damen Winterweste' && r('Daunen- und Baumwolljacke mit Kapuze') === 'Winterjacke mit Kapuze' && r('Baumwollpolster-Mantel, Farben: Khaki') === 'Wintermantel, Farben: Khaki');
ok('Titel Baumwolle', r('Schwarze Kapuzen-Jacke aus Baumwolle') === 'Schwarze Kapuzen-Jacke mit Wattefüllung' && r('Gefütterter Baumwollmantel mit Kapuze') === 'Gefütterter Wintermantel mit Kapuze');
ok('Baumwolle belegt bleibt, Daune fällt', r('Baumwolljacke mit Daunenfüllung', true) === 'Baumwolljacke mit Wattefüllung' && r('Hemdjacke aus Baumwolle', true) === 'Hemdjacke aus Baumwolle');
ok('Sätze', r('Der Füllstoff besteht aus Daunen und Baumwolle.') === 'Der Füllstoff besteht aus Watte.' && r('Füllung: Daunen- und Baumwollmischung') === 'Füllung: Watte' && r('Die Jacke besteht aus Baumwolle und ist weich.') === 'Die Jacke hat eine Wattefüllung und ist weich.');
ok('Füllung', r('eine dicke Baumwollfüllung und das Baumwollfutter') === 'eine dicke Wattefüllung und das Wattefutter' && r('mit weissen Entendaunen gefüllt') === 'mit Watte gefüllt');
ok('Bindestrich davor', r('Kurze Stehkragen-Daunenjacke für Damen') === 'Kurze Stehkragen-Winterjacke für Damen' && r('Damen-Daunenmantel, mittellang') === 'Damen-Wintermantel, mittellang');
ok('Titel «aus Daunen und Baumwolle»', r('Leichte Steppweste aus Daunen und Baumwolle') === 'Leichte Steppweste mit Wattefüllung');
ok('keine Daunen bleibt', r('Füllung aus Polyester, keine Daunen') === 'Füllung aus Polyester, keine Daunen');
ok('Daunen‑ und Baumwollfüllung', r('Daunen‑ und Baumwollfüllung') === 'Wattefüllung' && r('Down‑Baumwollfüllung') === 'Wattefüllung' && r('mit einer Daunen-Polyester-Mischfüllung') === 'mit einer Wattefüllung');
ok('Fütterung aus', r('Dicke Fütterung aus Daunen und Baumwolle') === 'Dicke Fütterung aus Watte');
ok('kein doppeltes mit', r('Plus-Size Steppjacke mit Kapuze aus Baumwolle') === 'Plus-Size Steppjacke mit Kapuze und Wattefüllung' && r('Kinderwintermantel aus Baumwolle mit Kapuze') === 'Kinderwintermantel mit Wattefüllung und Kapuze' && r('Wattierte Damenjacke mit Daunen-Baumwolle') === 'Wattierte Damenjacke');
ok('englischer Rest «Down‑Cotton»', r('ist mit Down‑Cotton gefüllt') === 'ist mit Watte gefüllt' && r('Down‑Cotton‑Füllung') === 'Wattefüllung' && r('Down Cotton Wattierung') === 'Wattierung');
ok('englischer Rest «Polyester‑Cotton» nur als Füllung', r('Füllmaterial aus Polyester‑Cotton') === 'Füllmaterial aus Polyesterwatte' && r('gefüttert mit PP Cotton') === 'gefüttert mit Polyesterwatte' && r('Stoff: Polyester-Cotton') === 'Stoff: Polyester-Cotton');
ok('leer', r('') === '' && r(null) === null);
ok('Reinigungsmittel für Daunenjacken: Tor greift ohne Watte-Quelle nicht', fuellungTor({ titel: 'Reinigungsmittel für Daunenjacken', html: '', quelle: 'Down jacket cleaner foam' }) === null);
ok('Tor: echte Daune bleibt', fuellungTor({ titel: 'Kurze Daunenjacke', html: '<p>Daunen</p>', quelle: '白鸭绒羽绒服' }) === null);
{ const t = fuellungTor({ titel: 'Steppjacke mit Fleecefutter', html: '<p>Der Füllstoff besteht aus Daunen und Baumwolle.</p>', quelle: 'Cotton-padded coat 棉服 Main fabric composition: Polyester' }); ok('Tor: Text berichtigt, Titel bleibt', t?.titel === 'Steppjacke mit Fleecefutter' && t.html === '<p>Der Füllstoff besteht aus Watte.</p>'); }
ok('Tor: Kissen bleibt für die Hand', fuellungTor({ titel: 'Kissen', html: 'Daunenbaumwolle', quelle: 'down cotton pillow' }) === null);
const k = kunstfaserWort;
ok('PP-Baumwolle: Genus bleibt', k('Füllung aus weicher PP-Baumwolle.') === 'Füllung aus weicher Kunstfaserwatte.' && k('mit PP‑Baumwolle gefüllt') === 'mit Kunstfaserwatte gefüllt' && k('100 % PP Baumwolle') === '100 % Kunstfaserwatte');
ok('PP-Baumwolle: Zusammensetzungen', k('mit PP-Baumwollfüllung') === 'mit Kunstfaserfüllung' && k('PP-Baumwoll-Füllung, PP-Baumwolle-Füllung und PP-Baumwollefüllung') === 'Kunstfaserfüllung, Kunstfaserfüllung und Kunstfaserfüllung' && k('mit passendem PP-Baumwollkern') === 'mit passendem Kunstfaserkern' && k('PP Cotton Füllung') === 'Kunstfaserfüllung');
ok('PP-Baumwolle: Rand', k('PP-Baumwoll- oder Daunenfüllung') === 'Kunstfaser- oder Daunenfüllung' && k('aus PP-Baumwollfasern') === 'aus Kunstfasern' && k('besteht aus PP‑Baumwollfaser.') === 'besteht aus Kunstfaser.' && k('PP-Baumwoll-Kissenfüllung') === 'Kunstfaserfüllung' && k('PP-Baumwollplüschfüllung') === 'Kunstfaserfüllung');
ok('PP-Baumwolle: 7D 3D und Export fallen weg', k('aus 7D 3D PP-Baumwolle') === 'aus Kunstfaserwatte' && k('mit 3D-PP-Baumwolle') === 'mit Kunstfaserwatte' && k('120‑g‑PP‑Baumwollfutterung') === '120‑g‑Kunstfaserfütterung');
ok('PP-Baumwolle: das nächste Wort bleibt stehen', k('PP-Baumwolle, weich') === 'Kunstfaserwatte, weich' && k('PP Cotton gefüllt') === 'Kunstfaserwatte gefüllt' && k('PP-Baumwolle und Plüsch') === 'Kunstfaserwatte und Plüsch');
ok('Nachbarwort nur neben PP-Baumwolle', k('Baumwollfüllung aus PP-Baumwolle') === 'Kunstfaserfüllung aus Kunstfaserwatte' && k('weiche Baumwollfüllung') === 'weiche Baumwollfüllung' && k('weiche Baumwollfüllung', { pp: true }) === 'weiche Kunstfaserfüllung' && k('mit weicher Baumwolle gefüllt', { pp: true }) === 'mit weicher Kunstfaserwatte gefüllt');
ok('echte Baumwolle bleibt', k('Bezug aus Baumwolle, Füllung aus PP-Baumwolle') === 'Bezug aus Baumwolle, Füllung aus Kunstfaserwatte' && k('Bezug aus Baumwolle', { pp: true }) === 'Bezug aus Baumwolle' && k('App Baumwolle') === 'App Baumwolle' && k('Polyester-Baumwolle') === 'Polyester-Baumwolle');
ok('Stellen mit Position', JSON.stringify(kunstfaserStellen('a PP Cotton, b PP-Baumwolle')) === '[[2,"PP Cotton","Kunstfaserwatte"],[15,"PP-Baumwolle","Kunstfaserwatte"]]' && k('') === '' && k(null) === null);
for (const [a, b] of [['Robuste Sohle aus Rindersehnenmaterial.', 'Robuste Sohle aus Gummi.'], ['Sohle aus strapazierfähiger Rindersehne', 'Sohle aus strapazierfähigem Gummi'], ['Sohle aus TPR (Rindersehnen-Imitat)', 'Sohle aus TPR (Gummi)'],
  ['Dank der robusten Rindersehnen-Sohle sind die Schuhe', 'Dank der robusten Gummisohle sind die Schuhe'], ['Beef‑Sehnen‑Sohle', 'Gummisohle'], ['Sportschuhe mit Sehnensohle', 'Sportschuhe mit Gummisohle'], ['Beef Tendons als Sohlenmaterial', 'Gummi als Sohlenmaterial'],
  ['EVA-Sohle mit Rindersehnen-Patch', 'EVA-Sohle mit Gummi-Patch'], ['Material: Rindersehnen für die Sohle', 'Material: Gummi für die Sohle'], ['weiche Sohle aus Sehnenmaterial', 'weiche Sohle aus Gummi']]) ok('Sehne: ' + a, k(a) === b);
for (const t of ['Kaustange aus Rindersehnen für Hunde', 'Zeigt Muskeln, Sehnen und Nervenbahnen', 'Schuhe, nach denen sich Füsse sehnen', 'Schuhe aus Rindersehnenleder']) ok('Sehne bleibt: ' + t, k(t) === t);
// 31.12.2026: wörtlich übersetzte Modewörter
for (const [a, b] of [['Midi-Kleid mit Lotusblatt-Saum', 'Midi-Kleid mit Rüschensaum'], ['der Lotusblattsaum verleiht', 'der Rüschensaum verleiht'], ['kurze Lotusblattärmel, langen Lotusärmeln', 'kurze Rüschenärmel, langen Rüschenärmeln'],
  ['Romper mit Lotusblätter‑Kragen', 'Romper mit Rüschenkragen'], ['die beliebte Lotusblatt-Rüschenverzierung', 'die beliebte Rüschenverzierung'], ['Kleid mit Laternenärmeln', 'Kleid mit Ballonärmeln'], ['süssen Puppenkragen', 'süssen Bubikragen'],
  ['aus Gold-Samt ist', 'aus Samt ist'], ['weiche Gold-Samt-Obermaterial', 'weiche Samt-Obermaterial'], ['aus weichem Goldvelours, bietet', 'aus weichem Samt, bietet'], ['Retro-Fischschwanz-Kleid', 'Retro-Meerjungfrau-Kleid'],
  ['Durchsichtiger Fischschwanzrock', 'Durchsichtiger Meerjungfrau-Rock'], ['Maxirock mit Fischschwanz-Saum', 'Maxirock mit Glockensaum'], ['Der Rock ist im Fischschwanz‑Stil gehalten', 'Der Rock ist im Meerjungfrau-Stil gehalten'],
  ['mit einer Ein-Wort-Schnalle geschlossen', 'mit einer Riemenschnalle geschlossen'], ['des Ein-Wort-Schnallenverschlusses', 'des Schnallenverschlusses'], ['mit einem ein‑Wort‑Buckle geschlossen', 'mit einem Riemen mit Schnalle geschlossen'],
  ['Kreuz-, Y-förmigen, Ein-Wort-, Pflaumenblüten-', 'Kreuz-, Y-förmigen, Schlitz-, Pflaumenblüten-'], ['Ein Wort- und Kreuzschlitz-Set', 'Schlitz- und Kreuzschlitz-Set'], ['Schnitt mit Sieben-Punkt-Ärmeln', 'Schnitt mit Dreiviertelärmeln'],
  ['einer neun‑Punkt‑Hose', 'einer 7/8-Hose'], ['(Neun-Punkte-Länge)', '(7/8-Länge)'], ['Hose in Neuntellänge', 'Hose in 7/8-Länge'], ['Die Fünf-Punkt-Hosenlänge macht', 'Die Knielänge macht'], ['Hoodie mit Fünfpunkt-Ärmeln', 'Hoodie mit halblangen Ärmeln'],
  ['Muster: Cartoon, Sternenhimmel, XINGX', 'Muster: Cartoon, Sternenhimmel, Sterne'], ['mit Schmetterlingen und Sternen (XINGX) bringt', 'mit Schmetterlingen und Sternen bringt'],
  ['Braun, Lederrosa und Grün', 'Braun, Altrosa und Grün'], ['Rot, Lederrot, Blau', 'Rot, Altrosa, Blau'], ['in Hautrot und Grau', 'in Altrosa und Grau'], ['Grau, Lila Kaschmir, Rot', 'Grau, Taupe, Rot'],
  ['Geldbörse aus Leder rosa', 'Geldbörse aus Leder rosa'], ['Rotes Leder, Rosa', 'Rotes Leder, Rosa'], ['Lederrote Tasche mit Lederrosette', 'Lederrote Tasche mit Lederrosette'],
  ['Schwarz, Lotuswurzelrosa, Hellblau', 'Schwarz, Altrosa, Hellblau'], ['Grau, Lotuswurzel oder Himmelblau', 'Grau, Altrosa oder Himmelblau'], ['Khaki, Lotuswurzel-Beige', 'Khaki, Rosabeige'], ['wie Braun, Fleischrosa, Schwarz', 'wie Braun, Nude-Rosa, Schwarz'],
  ['Gelb, Fleischfarben, Beige', 'Gelb, Nude, Beige']]) ok('Modewort: ' + a, k(a) === b || console.log('    ist:', k(a)));
for (const t of ['Teetablett aus Keramik in Lotusblatt-Form', 'Kissenhülle mit Lotusblatt-Muster', 'Makeup Pinsel-Set im Fischschwanz-Design', 'Halskette mit Fischschwanz', 'Die Fischschwanzbewegung sorgt', 'Fünf-Punkt-Stern-Stickerei', 'Siebenpunkt-Marienkäfer',
  'Kann ich ein Wort wählen?', 'Aufschnitt für Lotuswurzel und Rettich', 'Puppenkleid mit Spitze', 'Goldkette auf Samt', 'Lotusrosa', 'Fleischwolf', 'Bekleidung mit Fischschwanz-Form', 'Laterne mit Griff']) ok('Modewort bleibt: ' + t, k(t) === t || console.log('    ist:', k(t)));
ok('Lieferant nennt PP cotton', istPpWatte('Filling: PP Cotton') && istPpWatte('填充物PP棉') && !istPpWatte('100% cotton') && !istPpWatte(null));
console.log(gut, 'von', alle, gut === alle ? 'FUELLUNG-OK' : 'FEHLER'); process.exit(gut === alle ? 0 : 1);
