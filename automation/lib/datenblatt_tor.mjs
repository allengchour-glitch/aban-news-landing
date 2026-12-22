// 📄 Datenblatt-Tor für die CJ-Importer (22.12.2026, dropship/datenblatt-2212/).
// Anlass: Produkte standen im Verkauf, deren Gefahr nur im englischen CJ-Datenblatt stand — GPS-Tracker, der die Umgebung mithört, Grundplatte, die aus
// dem Winkelschleifer eine Säge macht, Gerät zur Herstellung von Desinfektionsmittel, Zahnstreifen mit 6 % Peroxid. Titel und Text verschwiegen es.
// medizin_zweck.mjs, heikel_zweck.mjs und tierschutz_geraet.mjs lesen den DEUTSCHEN Text; dieses Tor liest NAME UND BESCHREIBUNG von CJ, bevor Text-KI und
// Anlegen laufen. Treffer = überspringen, im Import-Ledger quittieren, eine Zeile in dropship/_datenblatt_tor.tsv. Die eine Regeldatei ist
// automation/data/datenblatt_regel.json (deutsch + englisch); den Bestand prüft automation/datenblatt_wache.py über dieselbe Funktion (--stdin), es gibt keine zweite Fassung.
// Selbsttest: /opt/node22/bin/node automation/lib/datenblatt_tor_test.mjs [--mutation]
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join, resolve } from 'node:path';

const HIER = dirname(fileURLToPath(import.meta.url));
export const REGEL = JSON.parse(fs.readFileSync(join(HIER, '..', 'data', 'datenblatt_regel.json'), 'utf8'));
export const MELDUNG = process.env.DATENBLATT_LEDGER || join(HIER, '..', '..', 'dropship', '_datenblatt_tor.tsv');

const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', ndash: '-', mdash: '-', auml: 'ä', ouml: 'ö', uuml: 'ü', szlig: 'ß' };
const entity = (s) => s.replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (m, e) => {
  if (e[0] !== '#') return ENT[e.toLowerCase()] ?? ' ';
  const n = /^#x/i.test(e) ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
  return n > 0 && n < 0x110000 ? String.fromCodePoint(n) : ' ';
});
/** HTML/Klartext → kleingeschriebener Klartext (Entities auch doppelt kodiert, Striche und Apostrophe vereinheitlicht). */
export function klar(t) {
  const ohne = (s) => s.replace(/<[^>]+>/g, ' ');
  return ohne(entity(ohne(entity(String(t || ''))))).replace(/[‐‑‒–−]/g, '-').replace(/[’‘]/g, "'").replace(/[\s\u00a0]+/g, ' ').trim().toLowerCase();
}

const bau = (l) => (l || []).map(x => new RegExp(x, 'g'));
export function baue(regeln = REGEL.regeln) {
  return regeln.map(r => ({ n: r.n, grund: r.grund, nurName: r.wo === 'name', alle: r.alle.map(bau), nicht: bau(r.nicht), nichtName: bau(r.nicht_name), streichen: bau(r.streichen) }));
}
const STD = baue();
const trifft = (rx, t) => { rx.lastIndex = 0; return rx.exec(t); };

/** name = CJ-Name(n), text = CJ-Beschreibung → null (durch) oder {regel, grund, stelle}. Eine Regel trifft, wenn aus JEDER Gruppe in «alle» ein Muster passt. */
export function datenblattTor({ name = '', text = '' } = {}, k = STD) {
  const n = klar(name), voll = n + ' | ' + klar(text);
  for (const r of k) {
    if (r.nichtName.some(x => trifft(x, n))) continue;   // was das Produkt IST (Hülle, Detektor, Haustier) — nur im Namen, sonst schweigt die Regel wegen eines Nebensatzes
    let t = r.nurName ? n : voll;
    for (const x of r.streichen) t = t.replace(x, ' ~ ');   // harmlose Wendung («peroxide-free», «0.1 %») streichen, der Rest wird weiter geprüft
    if (r.nicht.some(x => trifft(x, t))) continue;
    const m = r.alle.map(g => { for (const x of g) { const y = trifft(x, t); if (y) return y; } return null; });
    if (m.every(Boolean)) {
      const stelle = m.map(y => t.slice(Math.max(0, y.index - 50), y.index + y[0].length + 60).trim());
      return { regel: r.n, grund: r.grund, stelle: [...new Set(stelle)].slice(0, 2).join(' … ') };
    }
  }
  return null;
}

/** Eine Zeile je Übersprung: Zeit, Importer, pid, Regel, CJ-Name, Textstelle. Fehler stören den Import nie. */
export function melden(importer, pid, treffer, name, datei = MELDUNG) {
  try {
    const s = (x, l) => String(x || '').replace(/\s+/g, ' ').trim().slice(0, l);
    fs.appendFileSync(datei, [new Date().toISOString(), s(importer, 30), s(pid, 60), s(treffer?.regel, 40), s(name, 120), s(treffer?.stelle, 300)].join('\t') + '\n');
    return true;
  } catch { return false; }
}

// Leser für datenblatt_wache.py: JSONL {id,name,text} auf stdin → JSONL {id,regel,grund,stelle} je Treffer, zuletzt {"geprueft":n}.
if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url) && process.argv.includes('--stdin')) {
  const { createInterface } = await import('node:readline');
  let n = 0;
  for await (const z of createInterface({ input: process.stdin, crlfDelay: Infinity })) {
    if (!z.trim()) continue;
    const r = JSON.parse(z), h = datenblattTor(r); n++;
    if (h) process.stdout.write(JSON.stringify({ id: r.id, ...h }) + '\n');
  }
  process.stdout.write(JSON.stringify({ geprueft: n }) + '\n');
}
