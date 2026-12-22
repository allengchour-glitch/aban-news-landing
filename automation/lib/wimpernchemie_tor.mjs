// 👁️ Wimpernchemie-Tor (22.12.2026, dropship/importtore-2212/BERICHT.md). Wimpernfarbe und Wimpern-Dauerwelle/-Lifting mit Chemie sind nach Anhang III der
// Verordnung (EG) 1223/2009 (Nr. 12 f, 2a d, 8b …; Schweiz: LGV Art. 54 Abs. 2) nur für gewerbliche Verwendung; der Shop verkauft an Privatpersonen → nicht anlegen.
// Regel data/wimpernchemie_regel.json, Kanarien data/wimpernchemie_kanarien.json. Kein Treffer: Mascara, falsche Wimpern, Zange, Bürsten, Kleber, Serum, Pads ohne
// Chemie, reine Augenbrauenfarbe (Haarmittel), Haarfarbe. Bestand: automation/wimpernchemie_wache.py ruft dieselbe Funktion über --stdin (keine zweite Fassung).
//   node automation/lib/wimpernchemie_tor.mjs --selbsttest | --mutation | --stdin (JSONL {id,titel,text,name?,cjText?} → JSONL {id,grund})
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
import { klartext } from '../erotik_regel.mjs';

const lies = (n) => JSON.parse(fs.readFileSync(new URL('../../data/' + n, import.meta.url), 'utf8'));
export const REGEL = lies('wimpernchemie_regel.json');   // fehlt die Datei, startet der Importer nicht (fail-closed)

/** '' = kein Treffer, sonst «klasse:wort». Titel und CJ-Name werden getrennt geprüft: «Falsche Wimpern» im deutschen Titel hebt «Eyelash Perming Kit» nicht auf. */
export function wimpernTor({ titel = '', text = '', cjName = '', cjText = '', gid = '' } = {}, regel = REGEL) {
  const nr = String(gid || '').split('/').pop();
  if (nr && regel.einzel.some((e) => e.gid === nr)) return 'einzel:' + nr;
  const subjekt = new RegExp(regel.subjekt), c = regel.chemie;
  const namen = [titel, ...String(cjName || '').split(' | ')].map(klartext).filter((n) => subjekt.test(n));
  for (const n of namen) for (const [klasse, k] of Object.entries(regel.klassen)) {
    const m = new RegExp(k.muster).exec(n);
    if (m && !(k.nicht && new RegExp(k.nicht).test(n))) return klasse + ':' + m[0];
  }
  if (!namen.some((n) => !(c.nicht && new RegExp(c.nicht).test(n)))) return '';
  for (const t of [text, cjText].map(klartext)) for (const m of t.matchAll(new RegExp(c.muster, 'g'))) {
    if (!(c.verneint && new RegExp(c.verneint).test(t.slice(Math.max(0, m.index - 60), m.index)))) return 'chemie:' + m[0];
  }
  return '';
}

const KAN = lies('wimpernchemie_kanarien.json').kanarien;
export const kanarienFehler = (regel = REGEL) => KAN.filter((k) => Boolean(wimpernTor({ titel: k.t, text: k.x, cjName: k.n, cjText: k.c }, regel)) !== k.soll);

const HIER = new URL('.', import.meta.url);
export const IMPORTER = ['cj_category_fill', 'cj_sku_import', 'cj_trending_import'];
function selbsttest() {
  const fehler = kanarienFehler().map((k) => `Kanarie «${k.t}» / «${k.n || ''}» erwartet ${k.soll} (${k.q})`);
  if (wimpernTor({ titel: 'x', gid: 'gid://shopify/Product/15523179954561' }) !== 'einzel:15523179954561' || wimpernTor({ titel: 'x', gid: '1' })) fehler.push('Einzelurteil über die gid');
  if (wimpernTor() || wimpernTor({ titel: null, text: null, cjName: null, cjText: null })) fehler.push('leere Eingabe');
  for (const imp of IMPORTER) {   // Verdrahtung: Listen-Tor (Name) und Anlege-Tor (alle vier Felder), beide mit continue; das Verhalten prüft wimpernchemie_tor_test.mjs
    const q = fs.readFileSync(new URL(`../${imp}.mjs`, HIER), 'utf8');
    if (!/wimpernTor\(\{\s*cjName:\s*(?:nm|cand\.productNameEn)[^\n]*continue;/.test(q)) fehler.push(`Verdrahtung ${imp}: Listen-Tor`);
    if (!/wimpernTor\(\{\s*titel:\s*title,\s*text:\s*g\.html[^\n]*cjName:[^\n]*cjText:[^\n]*\n[^\n]*skip\(wimpernchemie\)[^\n]*appendFileSync\(LEDGER[^\n]*continue;/.test(q)) fehler.push(`Verdrahtung ${imp}: Anlege-Tor`);
  }
  for (const f of fehler) console.log('  FEHLER', f);
  console.log(`WIMPERNCHEMIE-TOR: Kanarien ${KAN.length - kanarienFehler().length}/${KAN.length}, ${fehler.length ? fehler.length + ' Fehler' : 'grün'}`);
  return fehler.length;
}

// Alternativen der obersten Ebene (ohne die in Klammern)
function alternativen(p) {
  const out = []; let tiefe = 0, cur = '', kl = false;
  for (let i = 0; i < p.length; i++) {
    const ch = p[i];
    if (ch === '\\') { cur += ch + p[++i]; continue; }
    if (ch === '[') kl = true; else if (ch === ']') kl = false; else if (!kl && ch === '(') tiefe++; else if (!kl && ch === ')') tiefe--;
    if (ch === '|' && !tiefe && !kl) { out.push(cur); cur = ''; } else cur += ch;
  }
  return [...out, cur];
}
function mutation() {
  const kopie = () => JSON.parse(JSON.stringify(REGEL)), mut = [];
  const m = (name, fn) => { const r = kopie(); fn(r); mut.push([name, r]); };
  m('Subjekt ohne linke Wortgrenze bei «lash»', (r) => { r.subjekt = 'wimper|lash'; });
  m('Verneinung aus', (r) => { r.chemie.verneint = ''; });
  m('Chemie-Weg aus', (r) => { r.chemie.muster = '(?!)'; });
  m('Chemie: nicht aus', (r) => { r.chemie.nicht = ''; });
  for (const a of alternativen(REGEL.chemie.muster)) m(`Chemie «${a}» aus`, (r) => { r.chemie.muster = alternativen(REGEL.chemie.muster).filter((x) => x !== a).join('|'); });
  for (const [n, k] of Object.entries(REGEL.klassen)) {
    m(`Klasse ${n} aus`, (r) => { delete r.klassen[n]; });
    m(`Klasse ${n}: nicht aus`, (r) => { r.klassen[n].nicht = ''; });
    for (const a of alternativen(k.muster)) m(`${n} «${a}» aus`, (r) => { r.klassen[n].muster = alternativen(k.muster).filter((x) => x !== a).join('|'); });
  }
  const ueber = mut.filter(([, r]) => !kanarienFehler(r).length).map(([n]) => n);
  for (const u of ueber) console.log('  ÜBERLEBT', u);
  console.log(`WIMPERNCHEMIE-MUTATION: ${mut.length - ueber.length}/${mut.length} erkannt`);
  return ueber.length;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  if (process.argv.includes('--selbsttest')) process.exit(selbsttest() ? 1 : 0);
  if (process.argv.includes('--mutation')) process.exit(kanarienFehler().length || mutation() ? 1 : 0);
  if (process.argv.includes('--stdin')) {
    let n = 0, out = '';
    for (const z of fs.readFileSync(0, 'utf8').split('\n')) {
      if (!z.trim()) continue;
      const r = JSON.parse(z), grund = wimpernTor({ titel: r.titel, text: r.text, cjName: r.name, cjText: r.cjText, gid: r.id }); n++;
      if (grund) out += JSON.stringify({ id: r.id, grund }) + '\n';
    }
    process.stdout.write(out + JSON.stringify({ geprueft: n }) + '\n');
  }
}
