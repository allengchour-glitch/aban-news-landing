// Selbsttest: Regel im Importer = Regel im Wächter (dieselben Fälle in Node und Python), plus Einbau in textPolieren.
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { umlautSicher } from './umlaut_fehlt.mjs';
import { textPolieren } from '../cj_copy_prompt.mjs';
const HIER = path.dirname(fileURLToPath(import.meta.url));
let ok = 0; const f = [];
const gleich = (n, a, b) => { if (a === b) ok++; else f.push(`${n}: ${JSON.stringify(a)} statt ${JSON.stringify(b)}`); };
const F = ['<p>Ideal fur jeden Tag, uber Nacht verfugbar.</p>', '<a href="/blogs/ratgeber/geschenke-fur-frauen">Geschenke fur Frauen</a>', '<li>Kragen aus Faux Fur</li><li>fur collar</li>',
  '<p>Kalte Handwäsche, das fordert deinen Hund. Beim Stossen und Rollen.</p>', '<p>Die Schuhe besitzen eine glanzende Lackoberflache.</p>', '<p>Lackoberflache ohne zweiten Beleg.</p>',
  '<p>Ein Zitat fur dein Habitat, massig Platz, Lesegerate, regelmassig geraten.</p>', '<p>Der Schlussel bleibt allein.</p>', '<p>Der Schlussel passt fur dich.</p>', '<li>Grossen: S, M, L</li><li>Erhältlich in den Grossen S bis XL</li>',
  '<p>Pakete ausliefern wie die Grossen: mit Paketbote. Für die Grossen und Kleinen.</p>', '<p>Das kompaktes Design passt. Das kariertes Muster auch.</p>', '<li>Lange Länge</li>', '<p>Fu\u0308r dich</p>', '<p>Schau auf uber.com und @fur_shop vorbei.</p>',
  '<p>In verschiedenen Grossen erhältlich, Farben und Grossen.</p>', '<p>Das alles Nötige ist dabei. Ein schönes Kleid.</p>'];
const py = JSON.parse(execFileSync('python3', ['-c', 'import sys,json;sys.path.insert(0,sys.argv[1]);import umlaut_fehlt_heilen as u;print(json.dumps([[u.heilen({"titel":n,"text":t,"seo_titel":"","seo_text":""})[0] for t in json.loads(sys.argv[2])] for n in ("Gurtel","Ring")]))', path.join(HIER, '..'), JSON.stringify(F)], { encoding: 'utf8' }));
['Gurtel', 'Ring'].forEach((n, k) => F.forEach((h, i) => { const o = umlautSicher({ title: n, html: h }); gleich(`${n} Text ${i}`, o.html, py[k][i].text); gleich(`${n} Titel ${i}`, o.title, py[k][i].titel); }));
gleich('ohne sicheren Beleg', umlautSicher({ title: 'Ring', html: '<p>Der Schlussel bleibt.</p>' }).html, '<p>Der Schlussel bleibt.</p>');
gleich('sicher', umlautSicher({ title: 'Gurtel fur Damen', html: '' }).title, 'Gürtel für Damen');
gleich('nichts zu tun', umlautSicher({ title: 'Gürtel', html: '<p>Für dich</p>' }).umlaut, undefined);
gleich('null', umlautSicher(null), null);
const lang = '<p>Dieser Gurtel ist fur jeden Tag gemacht und passt zu Jeans, Rock und Kleid, auch wenn du ihn uber einem Mantel trägst.</p><h3>Das zeichnet es aus</h3><ul><li>Verfugbar in drei Farben</li><li>Schnalle aus Metall</li><li>Breite 3 cm</li></ul>';
const e = textPolieren({ title: 'Gurtel fur Damen', html: lang });
gleich('Einbau Titel', e.title, 'Gürtel für Damen'); gleich('Einbau Text', /Gürtel ist für.*über einem.*Verfügbar/s.test(e.html), true);
console.log(`umlaut_fehlt: ${ok} ok, ${f.length} Fehler`); f.forEach(x => console.log('  FAIL', x)); process.exit(f.length ? 1 : 0);
