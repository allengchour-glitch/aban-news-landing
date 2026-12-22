// Kanarien aus echten Shop-/CJ-Fällen (22.12.2026) + Mutationsprobe je Bedingung. node automation/lib/lieferumfang_tor_test.mjs [--mutation]
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const M = await import(process.env.LIEFERUMFANG_MODUL ? pathToFileURL(process.env.LIEFERUMFANG_MODUL).href : './lieferumfang_tor.mjs');
process.env.LIEFERUMFANG_LEDGER = process.env.LIEFERUMFANG_LEDGER || '/dev/null';
let fehler = 0, n = 0;
const gleich = (name, ist, soll) => { n++; if (JSON.stringify(ist) !== JSON.stringify(soll)) { fehler++; console.log(`✗ ${name}: ${JSON.stringify(ist)} statt ${JSON.stringify(soll)}`); } };
const teile = (titel, html) => M.zusagen(titel, html).map((x) => x.teil);

// Erkennung (Shop-Text)
gleich('Lichtwecker: Netzteil versprochen', teile('Sonnenaufgangs-Wecker', '<p>Im Lieferumfang enthalten sind der Wecker, ein USB‑Netzteil und eine Bedienungsanleitung.</p>'), ['netzteil']);
gleich('Nudelpresse: Liste', teile('Elektrische Nudelpresse mit Akku', '<ul><li>Lieferumfang: Nudelpresse, 6 Formen, Schaber, Netzteil</li></ul>'), ['netzteil']);
gleich('Smartwatch: mitgelieferte Ladestation', teile('Smartwatch', '<p>Sie lässt sich an die mitgelieferte Ladestation anschliessen.</p>'), ['ladegeraet']);
gleich('mit Fernbedienung', teile('Ventilator', '<p>Der Ventilator mit Fernbedienung läuft leise.</p>'), ['fernbedienung']);
gleich('Batterien beiliegend', teile('Kopflupe', '<li>Drei passende AAA-Batterien enthalten</li>'), ['batterie']);
gleich('Überschrift Lieferumfang + li', teile('Lampe', '<h3>Lieferumfang</h3><ul><li>Fernbedienung</li></ul>'), ['fernbedienung']);
gleich('Powerbank inklusive', teile('Velotasche', '<li>Inklusive Powerbank</li>'), ['powerbank']);
for (const [name, titel, html] of [
  ['Verneinung', 'Figur', '<li>Batterien nicht im Lieferumfang enthalten</li>'],
  ['benötigt', 'Bausatz', '<p>Benötigt 2 AAA-Batterien, im Set ist der Bausatz.</p>'],
  ['Ladegerät als Ware', 'Kabelloses 18W Spiegel-Ladegerät mit Magnet', '<p>Im Lieferumfang ist das Ladegerät enthalten.</p>'],
  ['Fernbedienung als Ware', 'Kabellose Seilwinden-Fernbedienung', '<p>Im Lieferumfang ist eine Fernbedienung enthalten.</p>'],
  ['Frage', 'Organizer', '<p>Ist ein Kabel oder Netzteil enthalten?</p>'],
  ['Adapterkabel ist kein Adapter', 'Heizschal', '<p>Der Schal wird mit einem Adapterkabel geliefert.</p>'],
  ['Montage-Adapter', 'Uhrenarmband', '<p>Inklusive Adapter für eine einfache Montage</p>'],
  ['Batteriefach', 'Lampe', '<p>Im Lieferumfang ist eine Lampe mit Batteriefach.</p>'],
  ['Stromversorgung', 'Helmlicht', '<p>Die Leiste wird mit 2 AA-Batterien betrieben.</p>'],
  ['betrieben, anderes geliefert', 'Lampe', '<p>Sie wird mit Batterien betrieben und mit Kabel geliefert.</p>'],
  ['Stromversorgung 2', 'Lampe', '<p>Sie wird mit einem Netzteil betrieben.</p>'],
  ['eingebauter Akku', 'Entsafter', '<p>Die Versorgung erfolgt per USB mit integriertem Akku.</p>'],
]) gleich(name, teile(titel, html), []);

// Urteil gegen CJ
const U = (k, q, nm = '') => M.urteil(k, nm, q);
gleich('Lichtwecker: nur Kabel', U('netzteil', 'Packing list: 1 x wake up light, 1 x USB cable, 1 x manual'), 'widerspruch');
gleich('Nudelpresse Power line', U('netzteil', 'Packing list: Pasta maker x1pc+Mold headx6pc+Power linex1pc'), 'widerspruch');
gleich('Hy300 adapterx1pc', U('netzteil', 'Packing list: Remotex1pc+adapterx1pc+User manualx1pc'), 'belegt');
gleich('Nagellackschüttler: zweite Liste', U('netzteil', 'Configuration: one host + one power adapter + three straps Package Content: machine*1'), 'belegt');
gleich('späte zweite Liste', U('netzteil', 'Package Content: machine*1 ' + 'x '.repeat(200) + 'Configuration: one host + one power adapter'), 'belegt');
gleich('Uhrenarmband adapters', U('netzteil', 'Packing list: 1 x Watch Band with adapters'), 'belegt');
gleich('Smartwatch nur Ladekabel', U('ladegeraet', 'Packing list: Watch *1, charging cable *1, instruction manual *1'), 'widerspruch');
gleich('Ladekabel ist kein Netzteil', U('netzteil', 'Packing list: Watch *1, charger cable *1'), 'widerspruch');
gleich('Kettensäge charger', U('ladegeraet', 'Packing list: 1 battery, 1 charger'), 'belegt');
gleich('battery not included', U('batterie', 'Packing list: 1 x toy. Battery not included'), 'widerspruch');
gleich('ohne Liste nie Widerspruch', U('netzteil', 'A nice lamp for your home.'), 'unklar');
gleich('Akku fehlt in Liste = unklar', U('akku', 'Packing list: 1 x fan'), 'unklar');
gleich('Akku fest eingebaut', U('akku', 'Battery capacity 2000mAh. Packing list: 1 x fan'), 'belegt');
gleich('Funkfernbedienung im Namen', U('fernbedienung', 'Packing list: 1 x lamp', 'Remote Control Lamp'), 'belegt');
gleich('Steckervarianten = unklar', U('netzteil', 'Specifications: European regulations. Packing list: Projector X1'), 'unklar');
gleich('Ladeausgang angegeben = unklar', U('ladegeraet', 'Output voltage: DC12V 1A. Packing list: 1 x handle set'), 'unklar');
gleich('Liste vorhanden, Teil nur im Text = unklar', U('netzteil', 'Use any 5V adapter. Packing list: 1 x lamp'), 'unklar');

// Importer: streichen, nie den Import verwerfen
const S = (html, q, titel = 'Testware', nm = '') => M.lieferumfangSicher({ title: titel, html }, nm, q);
let o = S('<p>Licht am Morgen. Im Lieferumfang enthalten sind der Wecker, ein USB-Netzteil und eine Bedienungsanleitung.</p>', 'Packing list: clock, USB cable, manual');
gleich('Aufzählung: nur das Teil fällt', o.html, '<p>Licht am Morgen. Im Lieferumfang enthalten sind der Wecker und eine Bedienungsanleitung.</p>');
o = S('<ul><li>Lieferumfang: Nudelpresse, 6 Formen, Schaber, Netzteil</li></ul>', 'Packing list: Pasta maker x1pc+Power linex1pc');
gleich('Liste: Glied fällt', o.html, '<ul><li>Lieferumfang: Nudelpresse, 6 Formen, Schaber</li></ul>');
o = S('<p>Warm und weich.</p><ul><li>Inklusive Powerbank</li></ul>', 'Packing list: 1 x jacket', 'Heizjacke');
gleich('Stichpunkt und leere Liste weg', o.html, '<p>Warm und weich.</p>');
o = S('<p>Spielzeug. Inklusive Batterien.</p>', 'Packing list: 1 x toy. Battery not included.');
gleich('ausdrücklich nicht dabei → ehrlicher Satz', o.html, '<p>Spielzeug.</p><p>Batterien sind nicht dabei.</p>');
gleich('belegt bleibt', S('<p>Lieferumfang: Projektor, Netzteil.</p>', 'Packing list: Projector x1pc+adapterx1pc').html, '<p>Lieferumfang: Projektor, Netzteil.</p>');
gleich('Stichpunkt «Mit Netzteil»', teile('Lampe', '<li>Mit Netzteil</li>'), ['netzteil']);
gleich('wird mit … geliefert', teile('Drohne', '<p>Sie wird mit drei Akkus geliefert.</p>'), ['akku']);
gleich('wird mit A, B und C geliefert', teile('Bürste', '<p>Jede Version wird mit zwei Batterien, zwei Ersatzköpfen und einem Schraubenzieher geliefert.</p>'), ['batterie']);
gleich('Abkürzung ist kein Satzende', S('<p>Gut. Inklusive Akku für ca. 20 Minuten Fahrzeit. Rot.</p>', '').html, '<p>Gut. Rot.</p>');
gleich('Entität ist kein Satzende', S('<p>Gut. Stecker &amp; Netzteil inklusive.</p>', '').html, '<p>Gut.</p>');
gleich('Fettschrift: nur der Satz fällt', S('<p>Die <strong>Lampe</strong> leuchtet warm. Inklusive Netzteil.</p>', '').html, '<p>Die <strong>Lampe</strong> leuchtet warm.</p>');
gleich('Fettschrift über Satzgrenze: Block fällt', S('<p><b>Schön. Inklusive</b> Netzteil.</p><p>Rot.</p>', '').html, '<p>Rot.</p>');
gleich('ein Glied übrig → Einzahl', S('<p>Im Lieferumfang sind ein Netzteil und eine Anleitung enthalten.</p>', '').html, '<p>Im Lieferumfang ist eine Anleitung enthalten.</p>');
gleich('ohne CJ-Text fail-closed', S('<p>Schön. Inklusive Fernbedienung.</p>', '').html, '<p>Schön.</p>');
gleich('Titel-Zusatz weg', S('<p>x</p>', 'Packing list: 1 x fan. Remote control not included.', 'Standventilator mit Fernbedienung').title, 'Standventilator');

{ const led = path.join(fs.mkdtempSync('/tmp/lieferumfang-led-'), 'l.tsv'), alt = process.env.LIEFERUMFANG_LEDGER; process.env.LIEFERUMFANG_LEDGER = led;
  S('<p>Inklusive Netzteil.</p><p>Lieferumfang: Lampe, Fernbedienung.</p>', 'Packing list: lamp x1pc + remote x1pc');
  gleich('Protokoll: gestrichen + belegt', fs.readFileSync(led, 'utf8').trim().split('\n').map((z) => z.split('\t')[1] + ':' + z.split('\t')[3]), ['gestrichen:Inklusive Netzteil.', 'belegt:Lieferumfang: Lampe, Fernbedienung.']);
  fs.writeFileSync(led, ''); const g = S('<p>Im Lieferumfang sind die Lampe, ein Netzteil und eine Fernbedienung enthalten.</p>', 'Packing list: lamp x1pc + remote x1pc').html;
  gleich('Protokoll kennt den gekürzten Satz', fs.readFileSync(led, 'utf8').split('\n').filter((z) => z.includes('\tbelegt\t')).map((z) => z.split('\t')[3]), [M.klar(g)]);
  process.env.LIEFERUMFANG_LEDGER = alt; fs.rmSync(path.dirname(led), { recursive: true, force: true }); }

// Verdrahtung: alle drei Importer gehen durch fallenSicher mit CJ-Text
const P = await import(pathToFileURL(path.join(HIER, '..', 'cj_copy_prompt.mjs')).href);
const f = P.fallenSicher({ title: 'Wecker', html: '<p>Gut. Inklusive Netzteil.</p>' }, 'Wake up light', 'Packing list: light, USB cable');
if (!process.env.LIEFERUMFANG_MODUL) {
  gleich('fallenSicher streicht', f.html, '<p>Gut.</p>');
  for (const d of ['cj_category_fill', 'cj_sku_import', 'cj_trending_import']) gleich(`${d} ruft fallenSicher mit feats`, /fallenSicher\([^;]*,\s*feats\)/.test(fs.readFileSync(path.join(HIER, '..', d + '.mjs'), 'utf8')), true);
  gleich('Prompt trägt Packliste hinter dem 700er-Schnitt', P.copyPrompt({ nameEn: 'x', feats: 'a'.repeat(900) + ' Packing list: 1 x lamp, USB cable', kat: '' }).includes('Packing list (EN): 1 x lamp, USB cable'), true);
}

if (process.argv.includes('--mutation')) {
  const quelle = fs.readFileSync(path.join(HIER, 'lieferumfang_tor.mjs'), 'utf8');
  const MUT = [
    ['Verneinung', 'if (NEIN.test(t) || ', 'if ('], ['Frage', ' || /\\?\\s*$/.test(t)) return false;', ') return false;'],
    ['Ware selbst', '!istWare(titel, k)) out.push', 'true) out.push'], ['Montage-Adapter', 'montage|befestig', 'xxxx|befestig'],
    ['Kompositum', "const G = '(?![A-Za-zÄÖÜäöüß-])';", "const G = '';"], ['alle Listen', 'while ((m = alle.exec(q)))', 'if ((m = alle.exec(q)))'],
    ['x-Trennung', ".replace(/([a-z])[x×*](\\d)/gi, '$1 x $2').replace(/\\s+/g, ' ');", ".replace(/\\s+/g, ' ');"], ['Ladekabel', '(?!\\s*(?:cable|cord|line))|transformer', '|transformer'],
    ['ohne/not included', 'if (OHNE[k].test(q)) return', 'if (false) return'], ['Akku unklar', " || k === 'akku') return 'unklar';", ") return 'unklar';"],
    ['Stecker', "return 'unklar';   // Steckervarianten", "return 'widerspruch';   // Steckervarianten"], ['Importer fail-closed', "urteil(k, name, quelle) !== 'belegt');", "urteil(k, name, quelle) === 'widerspruch');"],
    ['ehrlicher Satz', ".join('');\n    o.html", ".join('').slice(0, 0);\n    o.html"], ['Titel', 'if (t.length >= 8 && t !== o.title)', 'if (false)'], ['Ladeausgang', "/output voltage/i.test(q)) return 'unklar';", "/output voltage/i.test(q)) return 'widerspruch';"],
    ['Stromversorgung', '(?!betrieben|versorgt|gespeist)', ''], ['Stromversorgung/2', '|ladegeraet|powerbank)$/.test(k)', '|x)$/.test("")'], ['Abkürzung', '(?:ca|inkl', '(?:qq|inkl'], ['Entität', '(?<!&#?\\w{1,8};)', ''],
    ['Fettschrift', 'roh.length > 1', 'false'], ['Tags geschlossen', 'roh.every(ganz)', 'true'], ['Einzahl', "'ist $1')", "'sind $1')"],
    ['Protokoll fertiger Text', 'zusagen(o.title, o.html).filter', 'zusagen(o.title, "").filter'], ['Protokoll nur belegt', "=== 'belegt').map(x => x.satz)", "!== 'belegt').map(x => x.satz)"],
    ['Protokoll', "  melden(o.title, raus, zus", "  if (0) melden(o.title, raus, zus"],
  ];
  const tmp = fs.mkdtempSync('/tmp/lieferumfang-mut-');
  for (const [name, a, b] of MUT) {
    if (!quelle.includes(a)) { console.log(`✗ Mutation ${name}: Ankerstelle fehlt`); fehler++; continue; }
    const datei = path.join(tmp, 'm.mjs'); fs.writeFileSync(datei, quelle.replace(a, () => b));
    const r = spawnSync(process.execPath, [fileURLToPath(import.meta.url)], { env: { ...process.env, LIEFERUMFANG_MODUL: datei }, encoding: 'utf8' });
    if (r.status === 0) { console.log(`✗ Mutation ${name} überlebt`); fehler++; }
  }
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(`Mutationsprobe: ${MUT.length} Mutanten`);
}
console.log(fehler ? `Lieferumfang-Tor: ${fehler} Fehler` : `Lieferumfang-Tor: ${n}/${n} ok`);
process.exit(fehler ? 1 : 0);
