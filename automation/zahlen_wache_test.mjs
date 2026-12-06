// zahlen_wache_test.mjs — Selbsttest für automation/lib/zahlen_wache.mjs (06.12.2026).
//   node automation/zahlen_wache_test.mjs                 Fälle gegen das echte Modul (Exit 0 = ok, 1 = Fehler)
//   node automation/zahlen_wache_test.mjs --mutationen    jede Schutzbedingung einzeln ausbauen (Kopie in /tmp): der Test MUSS dann rot werden
//   ZAHLEN_MOD=<Pfad>                                      prüft eine andere Fassung des Moduls (so läuft die Mutationsprobe)
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const LIB = path.join(HIER, 'lib', 'zahlen_wache.mjs');

if (process.argv.includes('--mutationen')) {
  const text = fs.readFileSync(LIB, 'utf8');
  const MUT = [
    ['Zehnerpotenzen ausgebaut (kg→g, cm→mm)', 'const FAKTOREN = [1, 10, 100, 1000, 0.1, 0.01, 0.001];', 'const FAKTOREN = [1];'],
    ['Dezimalkomma nicht gleichgesetzt', ".replace(',', '.')", ''],
    ['Tags nicht entfernt', ".replace(/<[^>]+>/g, ' ')", ''],
    ['die 1 zählt als Faktum', 'if (gleich(z.wert, 1)) continue;', ''],
    ['keine Doppelmeldung-Sperre', 'if (gesehen.has(z.roh)) continue;', ''],
    ['Titel wird nicht geprüft', "klartext(o.title) + ' ' + klartext(o.html)", 'klartext(o.html)'],
    ['leere Quelle prüft trotzdem', "|| !String(quelle || '').trim()", ''],
    ['Rundungstoleranz weg', 'Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a), Math.abs(b));', 'a === b;'],
    ['Marke PRODUKTDATEN wird nicht gesucht', "p.lastIndexOf('PRODUKTDATEN')", 'p.indexOf("Features (EN)")'],
  ];
  let erkannt = 0;
  for (const [name, von, nach] of MUT) {
    const treffer = text.split(von).length - 1;
    if (treffer !== 1) { console.log(`MUTATION UNGÜLTIG «${name}»: Anker kommt ${treffer}× vor`); continue; }
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'zw_mut_'));
    const pfad = path.join(dir, 'zahlen_wache.mjs');
    fs.writeFileSync(pfad, text.replace(von, nach));
    const r = spawnSync(process.execPath, [fileURLToPath(import.meta.url)], { env: { ...process.env, ZAHLEN_MOD: pfad }, encoding: 'utf8' });
    const rot = r.status === 1;
    if (rot) erkannt++; else console.log(`MUTATION NICHT ERKANNT: ${name}`);
    fs.rmSync(dir, { recursive: true, force: true });
  }
  console.log(`Mutationsprobe: ${erkannt}/${MUT.length} erkannt`);
  process.exit(erkannt === MUT.length ? 0 : 1);
}

const m = await import(pathToFileURL(process.env.ZAHLEN_MOD || LIB).href);
let n = 0, fehler = 0;
function pruefe(name, ist, soll) {
  n++;
  if (JSON.stringify(ist) !== JSON.stringify(soll)) { fehler++; console.log(`FEHLER ${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); }
}
const T = (title, html) => ({ title, html });

// echte Fälle aus dem Kimi-Bake-off vom 06.12.2026 (CJ-Features, gekürzt)
const FERN = '16-in-1 Remote Control 300-390MHz Chamberlain Liftmaster Compatible With Remote Control\nProduct information: Brand Copy Universal Remote Control Can copy over 90% of foreign garage door brand remote controls. Working voltage: DC3V Working current: ≤ 12mA Working frequency: 310MHZ, 315MHZ, 390MHZ Transmission power: ≥ 10mW Launch distance: 100 meters (open) Working temperature: -20 ℃~70 ℃ Storage temperature: -10 ℃~50 ℃ Humidity: below 85% Packing list: Remote control *1pc';
const PINSEL = 'Set Telescopic Pole Seamless Corner Paint Brush\nBrush material: sponge + flocking Size: 22.5*10*31CM (mm) Full length: 92 (mm) Handle material: pp Bristle length: 5 (mm) Brush thickness: 0.1cm Net weight: 0.6KG Specification: 5-piece paint brush set';

pruefe('Fernbedienung: erfundene CR2032', m.erfundeneZahlen(T('Universal-Fernbedienung 300–390 MHz', '<p>Sie wird mit einer CR2032-Knopfzelle (DC 3 V) betrieben und erreicht 100 Meter bei 85 % Luftfeuchtigkeit.</p>'), FERN), ['2032']);
pruefe('Fernbedienung ohne Erfindung', m.erfundeneZahlen(T('Universal-Fernbedienung 300–390 MHz', '<p>Drei Frequenzen (310, 315 und 390 MHz), Reichweite 100 Meter, −20 °C bis 70 °C, mindestens 10 mW, maximal 12 mA, DC 3 V.</p>'), FERN), []);
pruefe('Code in der Quelle belegt die Zahl', m.erfundeneZahlen(T('Fernbedienung', '<p>Betrieb mit CR2032.</p>'), FERN + ' Battery: CR2032'), []);
pruefe('Pinsel: 0,6 kg = 600 g (×1000) und 0,1 cm', m.erfundeneZahlen(T('Malerpinsel-Set · 5-teilig', '<p>Das Set wiegt 600 g, die Borsten sind 5 mm lang, 0,1 cm dick, 22,5 × 10 × 31 cm gross.</p>'), PINSEL), []);
pruefe('Pinsel: 22,5 cm = 225 mm (×10)', m.erfundeneZahlen(T('Pinsel', '<p>Länge 225 mm.</p>'), PINSEL), []);
pruefe('Pinsel: erfundene Garantie', m.erfundeneZahlen(T('Pinsel', '<p>Mit 24 Monaten Garantie.</p>'), PINSEL), ['24']);
pruefe('Rundung: 2,3 × 100 ist in JS 229.99999999999997', m.erfundeneZahlen(T('Pinsel', '<p>230 mm</p>'), 'Länge 2.3 dm'), []);
pruefe('die 1 ist kein Faktum', m.erfundeneZahlen(T('Pinsel', '<p>1 Stück im Set, 1 x Griff.</p>'), 'Brush set'), []);
pruefe('Tag-Attribute zählen nicht', m.erfundeneZahlen(T('Pinsel', '<p style="width:55px" class="a77">Text</p><h3>Das zeichnet es aus</h3>'), 'Brush 5cm'), []);
pruefe('Titelzahl: «· 7 Stück» erfunden', m.erfundeneZahlen(T('Pinsel · 7 Stück', '<p>Text mit 5 cm.</p>'), 'Brush 5cm'), ['7']);
pruefe('Titelzahl «· 5 Stück» aus «5-piece»', m.erfundeneZahlen(T('Pinsel · 5 Stück', '<p>Text.</p>'), PINSEL), []);
pruefe('keine Doppelmeldung', m.erfundeneZahlen(T('Pinsel', '<p>2032 und nochmal 2032.</p>'), 'Brush'), ['2032']);
pruefe('mehrere erfundene Zahlen, Reihenfolge', m.erfundeneZahlen(T('Pinsel', '<p>IP67, 12 V, 3 Jahre.</p>'), 'Brush 5cm'), ['67', '12', '3']);
pruefe('leere Quelle: Prüfung aus', m.erfundeneZahlen(T('Pinsel', '<p>24 Monate.</p>'), ''), []);
pruefe('Quelle nur Leerzeichen: Prüfung aus', m.erfundeneZahlen(T('Pinsel', '<p>24 Monate.</p>'), '  \n '), []);
pruefe('kein Ergebnisobjekt', m.erfundeneZahlen(null, 'Brush 5cm'), []);
pruefe('Dezimalpunkt in der Ausgabe, Komma in der Quelle', m.erfundeneZahlen(T('x', '<p>0.5 kg</p>'), 'Gewicht 0,5 kg'), []);
pruefe('Zahlen werden gelesen', m.zahlenIn('22.5*10*31CM, 0,6KG').map(z => z.wert), [22.5, 10, 31, 0.6]);
const PROMPT = 'Regeln …\nPRODUKTDATEN (nur daraus schreibst du):\nKategorie: Pinsel\nName (EN): Brush 5cm\nFeatures (EN): Weight 0.6KG\nAntworte jetzt mit dem JSON für dieses Produkt.';
pruefe('Quelle aus dem Prompt', m.quelleAusPrompt(PROMPT), 'Kategorie: Pinsel\nName (EN): Brush 5cm\nFeatures (EN): Weight 0.6KG');
pruefe('Quelle: Zahl aus den Regeln VOR der Marke zählt nicht', m.erfundeneZahlen(T('x', '<p>70 Wörter</p>'), m.quelleAusPrompt('Schreibe 70–120 Wörter.\n' + PROMPT)), ['70']);
pruefe('ohne Marke keine Quelle', m.quelleAusPrompt('Schreibe 70–120 Wörter.'), '');
pruefe('Hinweistext nennt die Zahlen', /2032, 12/.test(m.zahlenHinweis(['2032', '12'])), true);

console.log(fehler ? `❌ ${fehler} von ${n} Prüfungen fehlgeschlagen` : `✅ zahlen_wache: ${n}/${n} Prüfungen ok`);
process.exit(fehler ? 1 : 0);
