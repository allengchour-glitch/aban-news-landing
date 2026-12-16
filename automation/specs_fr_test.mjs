// specs_fr_test.mjs — Testfälle für automation/lib/specs_fr.mjs (16.12.2026, Elektronik-Specs FR).
//   node automation/specs_fr_test.mjs
import { frZeile, frNachziehen } from './lib/specs_fr.mjs';
let f = 0; const ok = (c, m) => { if (!c) { f++; console.log('  ✗', m); } else console.log('  ✓', m); };
ok(JSON.stringify(frZeile(['Flugzeit', '18–22 Min. (Herstellerangabe)'])) === JSON.stringify(['Temps de vol', '18–22 min (selon le fabricant)']), 'Flugzeit → Temps de vol');
ok(JSON.stringify(frZeile(['Reichweite', '1000 m (ohne Hindernisse, Herstellerangabe)'])) === JSON.stringify(['Portée', '1000 m (sans obstacles, selon le fabricant)']), 'Reichweite → Portée');
ok(JSON.stringify(frZeile(['Material', 'ABS-Kunststoff'])) === JSON.stringify(['Matière', 'Plastique ABS']), 'längste Wendung zuerst (ABS-Kunststoff)');
ok(JSON.stringify(frZeile(['Lieferumfang', '1 × Drohne, 2 × Anleitung'])) === JSON.stringify(['Contenu de la livraison', "1 × drone, 2 × mode d'emploi"]), 'Lieferumfang je Gegenstand');
ok(frZeile(['Material', 'Leder']) === null && frZeile(['Lieferumfang', '1 × Socke']) === null && frZeile(['Unbekannt', '5 W']) === null, 'unbekanntes Wort/Gegenstand/Schlüssel → null (kein Deutsch auf FR)');
const FR = '<p>Texte</p><div class="ls-produktdetails">\n<!--ls-feed-details--><h4>Détails du produit</h4>\n<ul>\n<li>\n<strong>Matière :</strong> Plastique</li>\n</ul>\n</div>\n<div style="background:#f7faf7">x</div>';
const n = frNachziehen(FR, [['Material', 'Kunststoff'], ['Native Auflösung', '320 × 240'], ['Material2', 'x']], [['Native Auflösung', '320 × 240'], ['Leder', 'Leder']]);
ok(n && n.neu === 1 && n.html.includes('<li><strong>Résolution native :</strong> 320 × 240</li></ul>') && n.html.includes('<strong>Matière :</strong> Plastique'), 'vorhandener FR-Block: nur übersetzbare NEUE Zeilen vor </ul> angehängt');
ok(frNachziehen(FR, [], [['Material', 'Kunststoff']]) === null, 'Zeile schon im FR-Block → nichts zu tun');
const FR2 = '<div class="ls-produktdetails">\n<h4>Détails du produit</h4>\n<ul>\n<li>\n<strong>Matériau :</strong> plastique, métal</li>\n<li>\n<strong>Dimensions :</strong> 28cm</li>\n</ul>\n</div>';
ok(frNachziehen(FR2, [], [['Material', 'Kunststoff, Metall'], ['Masse', '28cm']]) === null, 'FR-Block mit «Matériau» = «Matière» → keine Doppelzeile (Regenschirm 16.12.)');
const ohne = '<p>Texte</p><div style="background:#f7faf7">x</div>';
const n2 = frNachziehen(ohne, [['Gewicht', 'ca. 60 g'], ['Bluetooth', '4.2']], [['Bluetooth', '4.2']]);
ok(n2 && n2.html.indexOf('Détails du produit') < n2.html.indexOf('background:#f7faf7') && n2.neu === 2, 'kein FR-Block: ganzer Block vor dem Vertrauenskasten');
ok(frNachziehen(ohne, [['Gewicht', 'ca. 60 g'], ['Material', 'Leder']], []) === null, 'kein FR-Block und eine Zeile unübersetzbar → kein Block (nie halb)');
ok(frNachziehen('', [['Gewicht', 'ca. 60 g']], []) === null, 'kein FR-Text → nichts');
console.log(f ? `\n${f} FEHLER` : '\nalle Faelle bestanden'); process.exit(f ? 1 : 0);
