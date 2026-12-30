// Kanarien für material_kanonisch.mjs (30.12.2026): Material des Artikels, nie das eines Bauteils.
import { materialKanonisch, materialAusMerkmalen as M } from './material_kanonisch.mjs';
let f = 0, n = 0;
const ok = (t, a, b) => { n++; if (a !== b) { f++; console.log(`✗ ${t}: ${a} statt ${b}`); } };
ok('Uhr: Spiegel zuerst', M('Mirror material: mineral glass Case material: alloy Strap material: leather'), 'Legierung');
ok('Uhr: nur Spiegel', M('Movement: quartz Mirror material: mineral strengthened glass mirror Packing list: Watch x1'), null);
ok('Uhr: Zifferblattglas', M('Dial glass material: hardened glass Strap material: silicone'), 'Silikon');
ok('Schuh: Sohle zuerst', M('Sole material: rubber Upper material: PU leather Lining material: cotton'), 'PU-Leder');
ok('Schuh: nur Sohle', M('Outsole material: rubber Heel height: 3cm'), null);
ok('Jacke: Futter zuerst', M('Lining material: polyester Material: cotton'), 'Baumwolle');
ok('Kissen: Füllung zuerst', M('Filling material: cotton Fabric: polyester'), 'Polyester');
ok('Obermaterial vor blosser Beschriftung', M('Material: rubber Upper material: canvas'), 'Canvas');
ok('Vase', M('Material: glass Size: 20cm'), 'Glas');
ok('nur Fabric', M('Fabric: 95% cotton 5% spandex'), 'Baumwolle');
ok('Edelstahl', M('Material: Stainless steel Color: silver'), 'Edelstahl');
ok('vergoldet', M('Material: gold plated copper'), 'Kupfer, vergoldet');
ok('leer', M(''), null); ok('ohne Angabe', M('Color: red Size: M'), null);
ok('alte Funktion', materialKanonisch('PU leather'), 'PU-Leder');
console.log(f ? `MATERIAL-TEST: ${f} FEHLER` : `MATERIAL-TEST: OK (${n})`); process.exit(f ? 1 : 0);
