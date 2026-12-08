#!/usr/bin/env node
/* pin_doppel_zaehlen.mjs — Messgerät «dieselbe Ware in mehr als einem Eintrag» (Pin ↔ Reel/Short), 08.12.2026
 *
 * ANLASS (Verbesserung C2-pin-reserviert): «weisser-kapuzen-shearling-mantel-631600» wurde am 03.12. gepinnt und am 04.12. als Bild-Reel/YouTube-Short
 * gepostet (Hausregel 10: nie dasselbe Produkt zweimal, auch nicht plattformübergreifend). Dieses Gerät zählt solche Fälle aus den DREI Ledgern, die
 * jeder Poster ohnehin führt — unabhängig vom Poster-Code (eigene Zuordnung Zeile → Handle), damit ein Fehler im Poster hier nicht mitläuft:
 *   · dropship/_pinterest_pins.txt   Zeit \t Handle \t …                       → ein Eintrag je Zeile im Fenster
 *   · automation/reels_seed.csv      Zeilen mit Status ready, pending, posting… oder posted… (Zeit = posted_at, sonst scheduled_date) → ein Eintrag je Zeile und Handle
 *   · dropship/_posted_media.txt     «bildreel_<handle>.mp4» OHNE Queue-Zeile (Zeit unbekannt) → ein Eintrag, zählt nur neben einem Eintrag im Fenster
 * Handle einer Reel-Zeile = Zeilen-ID «bildreel-<handle>» und/oder Link «…/products/<handle>» der Caption.
 * Doppel = ein Produkt mit mehr als einem Eintrag im Fenster (Standard 7 Tage bis jetzt). --nach ISO: nur Fälle, deren JÜNGSTER datierter Eintrag
 * nach diesem Zeitpunkt liegt (so zählt der Wächter nur, was NACH der Reparatur passiert; der Einzelfall vom 03./04.12. bleibt bis 10.12. im Fenster).
 *
 *   node automation/pin_doppel_zaehlen.mjs                          Zahl + Liste, Exit 0
 *   node automation/pin_doppel_zaehlen.mjs --pruefen [--nach ISO]   «⚠️ PIN-DOPPEL: …» + Exit 1 bei n > 0, sonst «PIN-DOPPEL: 0 …» (Register: Art «wache»)
 *   Optionen: --tage N (7) · --bis ISO (jetzt) · --wurzel VERZEICHNIS (Standard: Repo = Elternordner von automation/)
 * Test + Mutationsprobe: automation/pin_reserviert_test.mjs. Gestartet wird es von tools/taegliche_pruefungen.py (Register, Aufseher täglich).
 * Fail-closed: ist eine der Ledger-Dateien nicht lesbar, endet --pruefen mit Exit 2 und ⚠️ (nie «0» aus Unwissen).
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseCsv } from './lib/queue_csv.mjs';

const WARN = '⚠️';
const zeitMs = s => {
  s = String(s ?? '').trim(); if (!s) return null;
  const t = Date.parse(/^\d{4}-\d{2}-\d{2}$/.test(s) ? s + 'T00:00:00Z' : (/(?:Z|[+-]\d\d:?\d\d)$/.test(s) ? s : s + 'Z'));
  return Number.isFinite(t) ? t : null;
};

/** Rein: Text der drei Ledger → { n, doppel:[{handle, eintraege:[{art, t, info}]}], pins, reels, medien }. */
export function doppelZaehlen({ pinsText = '', csvText = '', mediaText = '', bis = new Date(), tage = 7, nach = null }) {
  const bisMs = bis.getTime(), vonMs = bisMs - tage * 864e5;
  const imFenster = t => t !== null && t >= vonMs && t <= bisMs;
  const eintraege = new Map();
  const add = (h, x) => { if (!eintraege.has(h)) eintraege.set(h, []); eintraege.get(h).push(x); };
  let pins = 0, reels = 0, medien = 0;
  for (const z of pinsText.split('\n')) {
    const w = z.split('\t'), t = zeitMs(w[0]);
    if (w[1] && w[1].trim() && imFenster(t)) { add(w[1].trim().toLowerCase(), { art: 'pin', t, info: 'pin' }); pins++; }
  }
  const rows = parseCsv(csvText), kopf = rows[0] || [];
  const [iId, iSt, iCap, iPost, iDat] = ['id', 'status', 'caption', 'posted_at', 'scheduled_date'].map(k => kopf.indexOf(k));
  const reelHandles = new Set();   // jeder Handle mit belegter Reel-Zeile, zu jeder Zeit (für «Medium ohne Queue-Zeile»)
  for (const r of rows.slice(1)) {
    const st = String(r[iSt] ?? '').trim().toLowerCase();
    if (!/^(?:ready|pending|posting|posted)/.test(st)) continue;
    const id = String(r[iId] ?? '').trim().toLowerCase();
    const hs = new Set([...String(r[iCap] ?? '').toLowerCase().matchAll(/\/products\/([a-z0-9-]+)/g)].map(m => m[1]));
    if (id.startsWith('bildreel-')) hs.add(id.slice('bildreel-'.length));
    const t = zeitMs(r[iPost]) ?? zeitMs(r[iDat]);
    for (const h of hs) {
      reelHandles.add(h);
      if (imFenster(t)) { add(h, { art: 'reel', t, info: `${id.slice(0, 60)} ${st}` }); reels++; }
    }
  }
  const waisen = new Set();
  for (const z of mediaText.split('\n')) {
    const m = /^bildreel_(.+)\.mp4$/.exec(z.trim().toLowerCase());
    if (m && !reelHandles.has(m[1])) waisen.add(m[1]);
  }
  for (const h of waisen) if (eintraege.has(h)) { add(h, { art: 'medium', t: null, info: `bildreel_${h}.mp4 ohne Queue-Zeile` }); medien++; }
  const nachMs = nach ? zeitMs(nach) : null;
  const doppel = [...eintraege].filter(([, xs]) => xs.length > 1)
    .filter(([, xs]) => nachMs === null || Math.max(...xs.map(x => x.t ?? -Infinity)) > nachMs)
    .map(([handle, xs]) => ({ handle, eintraege: xs }));
  return { n: doppel.length, doppel, pins, reels, medien };
}

const lesenOderNull = p => { try { return fs.readFileSync(p, 'utf8'); } catch { return null; } };

export function lauf(argv, wurzelStandard) {
  const arg = (k, std) => { const i = argv.indexOf(k); return i >= 0 && argv[i + 1] ? argv[i + 1] : std; };
  const wurzel = path.resolve(arg('--wurzel', wurzelStandard));
  const tage = Number(arg('--tage', '7')), bis = arg('--bis', '') ? new Date(arg('--bis', '')) : new Date(), nach = arg('--nach', null);
  const pruefen = argv.includes('--pruefen');
  if (!(tage > 0) || Number.isNaN(bis.getTime()) || (nach && zeitMs(nach) === null)) { console.error('Ungültige Option (--tage/--bis/--nach).'); return 2; }
  const T = { pinsText: lesenOderNull(path.join(wurzel, 'dropship/_pinterest_pins.txt')), csvText: lesenOderNull(path.join(wurzel, 'automation/reels_seed.csv')),
    mediaText: lesenOderNull(path.join(wurzel, 'dropship/_posted_media.txt')) };
  const NAMEN = { pinsText: 'dropship/_pinterest_pins.txt', csvText: 'automation/reels_seed.csv', mediaText: 'dropship/_posted_media.txt' };
  const fehlt = Object.entries(T).filter(([, v]) => v === null).map(([k]) => NAMEN[k]);
  if (!fehlt.length && parseCsv(T.csvText).length < 2) fehlt.push(`${NAMEN.csvText} (leer)`);
  if (fehlt.length) {
    console.log(`${WARN} PIN-DOPPEL: Ledger nicht lesbar (${fehlt.join(', ')}) — keine Zahl, kein «0» aus Unwissen.`);
    return 2;
  }
  const e = doppelZaehlen({ ...T, bis, tage, nach });
  const kopf = `PIN-DOPPEL: ${e.n} Produkt(e) mit mehr als einem Eintrag (${tage} T bis ${bis.toISOString().slice(0, 16)}Z${nach ? `, nur nach ${nach}` : ''}; Pins ${e.pins}, Reel-Zeilen ${e.reels}, Medien ohne Queue-Zeile ${e.medien})`;
  console.log((pruefen && e.n ? WARN + ' ' : '') + kopf);
  for (const d of e.doppel) console.log(`  ${d.handle}: ` + d.eintraege.map(x => `${x.art} ${x.t === null ? '(Zeit unbekannt)' : new Date(x.t).toISOString().slice(0, 16) + 'Z'} ${x.info}`).join(' · '));
  return pruefen && e.n ? 1 : 0;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  process.exit(lauf(process.argv.slice(2), path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')));
}
