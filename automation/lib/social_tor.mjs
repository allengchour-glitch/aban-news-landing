// social_tor.mjs — Social-Tor (22.12.2026): Ware, die KEIN Poster planen darf (Heilversprechen, Mikrostrom-Wirkversprechen, Klingen/Rasierer,
// Kostueme). Regel-Daten: automation/data/social_tor.json (Zwilling: automation/social_tor.py). Eingehaengt in lib/social_pause.mjs — damit gilt es
// fuer alle Poster, die socialPause() rufen. Fail-closed: ist die Datei kaputt, wirft das Modul beim Laden (kein stilles «alles erlaubt»).
//   node automation/lib/social_tor.mjs --selbsttest   (Kanarien + Mutanten)
import fs from 'node:fs';
import { istHandklinge } from '../klingenregel.mjs';

export const REGEL = JSON.parse(fs.readFileSync(new URL('../data/social_tor.json', import.meta.url), 'utf8'));

function bauen(r) {
  const k = l => l.map(x => ({ grund: x.grund, re: new RegExp(x.muster, 'iu'), aus: x.ausser ? new RegExp(x.ausser, 'iu') : null }));
  return { tags: new Set(r.tags), text: k(r.text), titel: k(r.titel) };
}
const STANDARD = bauen(REGEL);

// Titel-Kandidaten: Namen in «», die ersten zwei Zeilen der Caption, Titel, Handle/ID als Woerter, Produkt-Slugs.
export function kandidaten(row = {}) {
  const cap = String(row.caption || row.text || '').replace(/⏎/g, '\n');
  const aus = [...cap.matchAll(/«([^»]{3,160})»/g)].map(m => m[1]);
  aus.push(...cap.split('\n').map(z => z.trim()).filter(z => z && !z.startsWith('#')).slice(0, 2));
  aus.push(row.titel, row.title);
  const slugs = [row.handle, row.id, row.slug, ...String(row.produkte || '').split(/\s+/), ...[...cap.matchAll(/\/products\/([a-z0-9][a-z0-9-]*)/g)].map(m => m[1])];
  for (const s of slugs) if (s) aus.push(String(s).replace(/^(?:bildreel|cjreel|story|ki|kimi|img|clip|post|auto)-/, '').replace(/[-_]+/g, ' '));
  return aus.filter(Boolean).map(String);
}

export function socialTor(row = {}, regel = STANDARD) {
  const tags = (Array.isArray(row.tags) ? row.tags : String(row.tags || '').split(/[,\s]+/)).map(t => String(t).toLowerCase());
  const tg = tags.find(t => regel.tags.has(t) || /-nicht-bewerben$/.test(t));
  if (tg) return 'tag:' + tg;
  const kand = kandidaten(row);
  const alles = [String(row.caption || row.text || ''), ...kand].join('\n');
  for (const x of regel.text) if (x.re.test(alles) && !(x.aus && x.aus.test(alles))) return x.grund;
  for (const k of kand) {
    for (const x of regel.titel) if (x.re.test(k) && !(x.aus && x.aus.test(k))) return x.grund;
    if (istHandklinge(k)) return 'klinge';
  }
  return '';
}

export function selbsttest(regel = REGEL) {
  const b = bauen(regel), fehler = [];
  for (const [t, c] of regel.kanarien_ja) if (!socialTor({ titel: t, caption: c }, b)) fehler.push('nicht gesperrt: ' + (t || c.split('\n')[0]));
  for (const [t, c] of regel.kanarien_nein) { const g = socialTor({ titel: t, caption: c }, b); if (g) fehler.push(`faelschlich gesperrt (${g}): ${t || c.split('\n')[0]}`); }
  if (!socialTor({ titel: 'Harmlos', tags: ['Kostuem'] }, b)) fehler.push('Tag kostuem nicht gesperrt');
  if (!socialTor({ titel: 'Harmlos', tags: 'x, messer-nicht-bewerben' }, b)) fehler.push('Tag messer-nicht-bewerben nicht gesperrt');
  return fehler;
}

if (process.argv[1] && new URL(import.meta.url).pathname === process.argv[1] && process.argv.includes('--selbsttest')) {
  const f = selbsttest();
  // Mutanten: jede Regel muss durch mindestens eine Kanarie gedeckt sein — faellt sie weg/wird sie breit, wird der Test rot.
  let tot = 0, lebt = 0; const m = [];
  const kopie = () => JSON.parse(JSON.stringify(REGEL));
  for (const art of ['text', 'titel']) REGEL[art].forEach((r, i) => { const a = kopie(); a[art].splice(i, 1); m.push([`${art}.${r.grund} entfernt`, a]);
    const b = kopie(); b[art][i].muster = '.'; m.push([`${art}.${r.grund} alles`, b]); if (r.ausser) { const c = kopie(); c[art][i].ausser = ''; m.push([`${art}.${r.grund} ohne Ausnahme`, c]); } });
  { const a = kopie(); a.tags = []; m.push(['tags entfernt', a]); }
  for (const [name, a] of m) { if (selbsttest(a).length) tot++; else { lebt++; f.push('Mutant ueberlebt: ' + name); } }
  for (const x of f) console.log('✗ ' + x);
  console.log(`SOCIAL-TOR ${f.length ? 'ROT' : 'OK'} · ${REGEL.kanarien_ja.length} gesperrt · ${REGEL.kanarien_nein.length} frei · Mutanten ${tot}/${tot + lebt} rot`);
  process.exit(f.length ? 1 : 0);
}
