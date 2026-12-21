/** Test für das Silber-Tor der CJ-Importer (automation/lib/silber_tor.mjs) und seine Verdrahtung (21.12.2026, dropship/SILBER-STAU-2112.md).
 *  Lauf: /opt/node22/bin/node automation/lib/silber_tor_test.mjs   (Exit 0 = alles grün)
 *  Mutationsprobe: dropship/silber-bazg-1711-2112/mutationsprobe_tor.py (arbeitet auf einer Kopie unter /tmp). */
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { silberSperre, SILBER_GRUND } from './silber_tor.mjs';

const WURZEL = process.env.TOR_WURZEL || join(dirname(fileURLToPath(import.meta.url)), '..', '..');
let n = 0, fehler = 0;
const pruef = (name, ok) => { n++; if (!ok) { fehler++; console.log('FAIL ' + name); } };
const gesperrt = (name, eingabe) => { const r = silberSperre(eingabe); pruef(name + ' → gesperrt', !!r && r.grund === SILBER_GRUND && typeof r.beleg === 'string' && r.beleg.length > 0); };
const durch = (name, eingabe) => pruef(name + ' → durch', silberSperre(eingabe) === null);

// ---- Kanarien (Auftrag 21.12.): echter Satz gesperrt, Einheit und Verneinung durch
gesperrt('Titel «Ring aus 925 Sterlingsilber»', { title: 'Ring aus 925 Sterlingsilber' });
durch('Titel «925 mm Kabel»', { title: '925 mm Kabel' });
durch('Beschreibung «nicht aus 925er Silber»', { title: 'Ring aus Edelstahl', html: '<p>Dieser Ring ist nicht aus 925er Silber, sondern aus Edelstahl.</p>' });
durch('leere Eingabe', {});
durch('Edelstahl silberfarben', { title: 'Edelstahl-Ring silberfarben', html: '<p>Farbe Silber, Material Edelstahl.</p>', quelleName: 'Stainless Steel Ring Silver Color', varianten: ['Silver', 'Gold'] });
pruef('Grund heisst «silber-feingehalt»', SILBER_GRUND === 'silber-feingehalt');

// ---- jede Quelle allein genügt (deutsch: Titel, Beschreibung; CJ: Name, Text, Varianten)
gesperrt('nur deutscher Titel', { title: 'S925 Herzring verstellbar' });
gesperrt('nur deutsche Beschreibung (Faktenblock)', { title: 'Verstellbarer Herzring', html: '<table><tr><td>Material</td><td>Sterlingsilber</td></tr></table>' });
gesperrt('nur CJ-Name', { title: 'Verstellbarer Herzring', html: '<p>Schöner Ring.</p>', quelleName: 'S925 Sterling Silver Heart Ring' });
gesperrt('nur CJ-Beschreibung', { title: 'Verstellbarer Herzring', html: '<p>Schöner Ring.</p>', quelleName: 'Heart Ring', quelleText: 'Material: 925 silver\nStyle: Women' });
gesperrt('nur CJ-Variantenname', { title: 'Verstellbarer Herzring', quelleName: 'Heart Ring', varianten: ['Gold', '925 Silver'] });
durch('CJ-Variante «Silver» ohne Zahl', { title: 'Verstellbarer Herzring', quelleName: 'Heart Ring', varianten: ['Silver', 'Gold'] });
durch('Varianten mit Leerwerten', { title: 'Verstellbarer Herzring', varianten: ['', null, undefined] });
pruef('CJ-Treffer kenntlich («CJ …»)', /^CJ /.test(silberSperre({ title: 'Ring', quelleName: 'S925 Ring' })?.beleg || ''));
pruef('deutscher Treffer ohne «CJ»-Präfix', !/^CJ /.test(silberSperre({ title: 'S925 Ring' })?.beleg || 'CJ'));

// ---- Verdrahtung: jeder Importer, der Ware AKTIV anlegt, fragt das Tor VOR dem Anlegen, überspringt mit Ledger und `continue`
const IMPORTER = [
  ['automation/cj_category_fill.mjs', /const html=`\$\{g\.html\}/, /descriptionHtml:html/],
  ['automation/cj_trending_import.mjs', /const html=`\$\{g\.html\}/, /descriptionHtml:html/],
  ['automation/cj_sku_import.mjs', /gefahrgutSperre\(title/, /descriptionHtml:/],
];
for (const [datei, nachMuster, anlegenMuster] of IMPORTER) {
  const src = readFileSync(join(WURZEL, datei), 'utf8');
  pruef(`${datei}: importiert silberSperre aus ./lib/silber_tor.mjs`, /import\s*\{\s*silberSperre\s*\}\s*from\s*'\.\/lib\/silber_tor\.mjs'/.test(src));
  const aufruf = src.search(/silberSperre\(\{/);
  const nach = src.search(nachMuster), anlegen = src.search(anlegenMuster);
  pruef(`${datei}: Tor-Aufruf vorhanden`, aufruf >= 0);
  pruef(`${datei}: Tor nach dem Text (${nachMuster})`, aufruf > nach && nach >= 0);
  pruef(`${datei}: Tor vor dem Anlegen`, aufruf >= 0 && anlegen > aufruf);
  const block = aufruf >= 0 ? src.slice(aufruf, src.indexOf('} }', aufruf) + 3) : '';
  pruef(`${datei}: Aufruf übergibt title`, /silberSperre\(\{\s*title\b/.test(block));
  pruef(`${datei}: Aufruf übergibt html`, /\bhtml\b/.test(block.split('quelleName')[0] || ''));
  pruef(`${datei}: Aufruf übergibt CJ-Name`, /quelleName\s*:/.test(block));
  pruef(`${datei}: Aufruf übergibt CJ-Beschreibung`, /quelleText\s*:[^\n]*description/.test(block));
  pruef(`${datei}: Aufruf übergibt Varianten`, /varianten\s*:[^\n]*variants/.test(block));
  pruef(`${datei}: Treffer → if(sv)`, /if\s*\(\s*sv\s*\)/.test(block));
  pruef(`${datei}: Treffer → Ledger`, /appendFileSync\(\s*LEDGER/.test(block));
  pruef(`${datei}: Treffer → continue`, /continue;/.test(block));
  pruef(`${datei}: Protokoll nennt «silber-feingehalt»`, /skip\(silber-feingehalt\)/.test(block));
}
// ---- Zufluss-Quelle: CJ-Kategorie «925 Silver» nicht mehr in der Gruppe cjschmuck
for (const datei of ['automation/cj_category_fill.mjs', 'automation/cj_trending_import.mjs']) {
  const src = readFileSync(join(WURZEL, datei), 'utf8');
  const zeile = src.split('\n').find((z) => /^\s*cjschmuck:\{cats:/.test(z)) || '';
  pruef(`${datei}: cjschmuck gefunden`, zeile.length > 0);
  pruef(`${datei}: cjschmuck ohne «925 Silver»`, zeile.length > 0 && !/552F095A-904C-40E4-A43B-0CD1CE15D29F|'925 Silver'/.test(zeile));
  pruef(`${datei}: cjschmuck behält Rings/Bracelets`, /'Rings'/.test(zeile) && /'Bracelets'/.test(zeile));
}

console.log(`${n} Prüfungen, ${fehler} Fehler`);
process.exit(fehler ? 1 : 0);
