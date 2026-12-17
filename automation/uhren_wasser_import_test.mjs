// uhren_wasser_import_test.mjs — Importer-Regel «keine Wasseraussage bei Uhren im Freitext» (16.12.2026, #114).
// Gleiche Titel-Erwartungen wie der Selbsttest von uhren_wasser_beleg.py (EINE Regeldatei data/uhren_wasser_regel.json).
//   /opt/node22/bin/node automation/uhren_wasser_import_test.mjs
import fs from 'node:fs';
import { wasserSicher, wasserTitel, wasserAnspruch, textPolieren, copyPrompt } from './cj_copy_prompt.mjs';
const R = JSON.parse(fs.readFileSync(new URL('./data/uhren_wasser_regel.json', import.meta.url), 'utf8'));
let f = 0; const ok = (b, w) => { if (!b) { f++; console.log('  FEHLER:', w); } };
for (const s of R.kanarien_kein_anspruch) ok(!wasserAnspruch(s), `kein Anspruch: ${s}`);
for (const s of R.kanarien_anspruch) ok(wasserAnspruch(s), `Anspruch: ${s}`);
for (const [a, b] of [['Wasserdichte Quarzuhr für Erwachsene', 'Quarzuhr für Erwachsene'], ['Herren Sport-Quarzuhr, wasserdicht', 'Herren Sport-Quarzuhr'],
  ['Retro-Sportuhr für Herren, wasserdicht, leuchtend', 'Retro-Sportuhr für Herren, leuchtend'], ['Quarz-Uhr mit Lederarmband, 30 m wasserdicht', 'Quarz-Uhr mit Lederarmband'],
  ['Business-Quarzuhr mit 30-m-Wasserschutz', 'Business-Quarzuhr'], ['Herren-Sportuhr wasserdicht & leuchtend', 'Herren-Sportuhr leuchtend'],
  ['Herrenuhr, Automatik, wasserdicht, Kalender', 'Herrenuhr, Automatik, Kalender'], ['Wasserdichte Quarz-Uhr 30 m', 'Quarz-Uhr'],
  ['Uhr für Männer und Frauen – Wasserfest 30 m', 'Uhr für Männer und Frauen'], ['Herren Quarzuhr, 30M wasserdicht, leuchtend', 'Herren Quarzuhr, leuchtend'],
  ['Tourbillon "Water Ghost" Automatikuhr für Herren', 'Tourbillon "Water Ghost" Automatikuhr für Herren'], ['Solar Taucheruhr aus Edelstahl', 'Solar Taucheruhr aus Edelstahl'],
  ['Sportuhr mit Chronograph und wasserdichtem Edelstahlarmband', 'Sportuhr mit Chronograph und Edelstahlarmband'], ['Wasserdichte Quarz-Uhr 30 m, 54 mm, Metallgehäuse', 'Quarz-Uhr, 54 mm, Metallgehäuse']])
  ok(wasserTitel(a) === b, `Titel «${a}» → «${wasserTitel(a)}» (soll «${b}»)`);
const o = wasserSicher({ title: 'Wasserdichte Quarzuhr für Herren', html: '<p>Für den Alltag zeigt diese Quarzuhr die Zeit klar an. Die wasserdichte Uhr leuchtet im Dunkeln. Sie ist bis 30 m wasserdicht und eignet sich zum Schwimmen. Das Gehäuse ist aus Edelstahl, 42 mm.</p><h4>Glas und Wasserschutz</h4><p>Mineralglas.</p><h3>Das zeichnet es aus</h3><ul><li>Quarzwerk</li><li>Wasserdicht für den Alltag</li><li>Leuchtzeiger</li></ul>' });
ok(o.title === 'Quarzuhr für Herren', 'Titel ' + o.title);
ok(!wasserAnspruch(o.html), 'Freitext ohne Aussage: ' + o.html);
ok(o.html.includes('Die Uhr leuchtet im Dunkeln.') && o.html.includes('<li>Leuchtzeiger</li>') && o.html.includes('<h4>Glas</h4>'), 'Rest bleibt: ' + o.html);
const fl = wasserSicher({ title: 'Wasserflasche aus Edelstahl', html: '<p>Wasserdicht verschliessbar, 750 ml.</p>' });
ok(fl.html.includes('Wasserdicht'), 'keine Uhr → unverändert');
const li = wasserSicher({ title: 'Herrenuhr Quarz', html: '<p>Sie ist wasserdicht und verfügt über Leuchtzeiger aus Metall, dazu ein Gehäuse aus Edelstahl mit 42 mm Durchmesser.</p><ul><li>Wasserdicht und leuchtende Zeigeranzeige</li><li>Quarzwerk, wasserdicht</li></ul>' });
ok(li.html.includes('<p>Sie verfügt über Leuchtzeiger') && li.html.includes('<li>Leuchtende Zeigeranzeige</li>') && li.html.includes('<li>Quarzwerk</li>'), 'Satz-/Stichpunkt-Chirurgie wie Python: ' + li.html);
const tp = textPolieren({ title: 'Wasserfeste Damenuhr mit Lederarmband', html: '<p>Für den Alltag im Büro zeigt diese Quarzuhr die Zeit klar an und ist dabei angenehm leicht am Handgelenk zu tragen. Sie ist wasserfest. Das Armband ist aus PU-Leder und 20 mm breit, die Schliesse aus Edelstahl.</p><ul><li>Quarzwerk</li><li>Wasserfest</li><li>Leuchtzeiger</li></ul>' });
ok(tp.title === 'Damenuhr mit Lederarmband' && !wasserAnspruch(tp.html), 'textPolieren hängt wasserSicher ein');
ok(copyPrompt({ nameEn: 'x', feats: 'y', kat: 'z' }).includes('Bei Uhren KEINE Aussagen zum Wasserschutz'), 'Prompt-Regel');
// Prüfer 16.12.: zerbrochene Sätze/Stichpunkte fallen ganz (Funde aus dem ersten SCHARF-Lauf des Bestands)
const kp = wasserSicher({ title: 'Herren Quarzuhr', html: '<p>Diese Quarzuhr zeigt die Zeit klar an und ist leicht am Handgelenk zu tragen. Die Uhr ist wasserdicht und somit der ideale Begleiter für jeden Tag. Die Uhr ist bis 30 m wasserdicht und verfügt über eine Leuchtfunktion. Das Gehäuse ist aus Edelstahl gefertigt.</p><ul><li>Wasserdichtes Design</li><li>Robustes, wasserdichtes Design</li><li>Wasserdichtes Design für den Alltag</li><li>Leuchtzeiger</li></ul>' });
ok(!/Die Uhr somit|ist bis 30 m verfügt|<li>Design<\/li>|Robustes, Design/.test(kp.html) && kp.html.includes('<li>Design für den Alltag</li>') && kp.html.includes('Das Gehäuse ist aus Edelstahl'), 'Zerbrochenes fällt: ' + kp.html);
ok(wasserAnspruch('Die Uhr kann dauerhaft im Wasser getragen werden.') && !wasserAnspruch('Nicht unter Wasser tragen.'), 'im/unter Wasser');
// 17.12.2026 Zubehör: ein Uhrenarmband ist keine Uhr — «wasserdicht» beschreibt dort das Band (Fall «Sportliches Taucher-Uhrenarmband aus Silikon»)
const zb = wasserSicher({ title: 'Wasserdichtes Uhrenarmband aus Silikon', html: '<p>Das Band ist wasserdicht und weich.</p>' });
ok(zb.title === 'Wasserdichtes Uhrenarmband aus Silikon' && zb.html.includes('wasserdicht'), 'Uhrenarmband bleibt unberührt');
ok(wasserSicher({ title: 'Wasserdichte Quarzuhr mit Milanaise-Armband für Damen', html: '' }).title === 'Quarzuhr mit Milanaise-Armband für Damen', 'Uhr mit Armband bleibt Uhr');
// 17.12.2026 Verdrahtung: jeder CJ-Importer schickt den KI-Text durch textPolieren, und textPolieren ruft wasserSicher (Modultest ≠ Verdrahtungstest).
const quelle = (d) => fs.readFileSync(new URL(d, import.meta.url), 'utf8');
const tpKoerper = quelle('./cj_copy_prompt.mjs').split('export function textPolieren')[1] || '';
ok(/\n\s*o = wasserSicher\(o\);/.test(tpKoerper.split('\n}')[0]), 'textPolieren ruft wasserSicher(o) (nicht auskommentiert)');
for (const imp of ['./cj_sku_import.mjs', './cj_trending_import.mjs', './cj_category_fill.mjs']) {
  const q = quelle(imp).split('\n').filter(z => !/^\s*\/\//.test(z)).join('\n');
  ok(/import\s*\{[^}]*\btextPolieren\b[^}]*\}\s*from\s*'\.\/cj_copy_prompt\.mjs'/.test(q) && /textPolieren\(/.test(q.replace(/import\s*\{[^}]*\}\s*from[^\n]*/g, '')), `${imp} ruft textPolieren`);
}
console.log(`uhren_wasser_import_test: ${f ? f + ' FEHLER' : 'OK'}`);
process.exit(f ? 1 : 0);
