/* musik_wahl.mjs — Auswahlregel v3 für die eigene Musik der Reels (18.10.2026, Betreiber «immer das gleiche ist nervend»).
 * Gegenstück in Python: automation/bild_reel_auswahl.py → musik_waehle(). Beide müssen dasselbe ergeben (Selbsttest, Parität).
 * Regeln: (1) kein Stück zweimal hintereinander (die letzten 2 raus) · (2) Stück = am längsten nicht benutzt, zeitbasiert (Stunden, bei
 * 14 Tagen gedeckelt; Gleichstand → weniger Nutzungen in 30 Tagen → pid) · (3) Fenster = das am längsten nicht benutzte Fenster des
 * Stücks; zwei Starts näher als 9 s gelten als dasselbe Fenster · (4) Fenster aus automation/music/_fenster.json (≥ 9 s Abstand),
 * Rückfall _einstiege.json. Herleitung und Messungen: dropship/MUSIK-V3-2026-10-18.md.
 * 21.12.2026 (Suno «Licht auf Gold», 16,4 s): (5) kein Reel mit stillem Schluss — reichtFilter() lässt nur Fenster zu, ab denen das
 * Stück noch `bedarf` Sekunden reicht (Länge aus _einstiege.json: «nutzbar» = hörbares Ende, sonst «dauer»); ein Stück ohne solches
 * Fenster fällt aus dem Pool. Gegenstück: bild_reel_auswahl.reicht_filter; zweite Schicht an der Senke: reel/musik_reicht.py.
 * Test über beide Sprachen und die Senke: automation/musik_reicht_test.py. */
import fs from 'node:fs';
export const FENSTER_ABSTAND = 9, RUHE_STUNDEN = 14 * 24, NIE = 1e6;
export const num = p => { let h = 0; for (const c of String(p)) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; };

/** pool: [datei] · verlauf: [{t, datei, start}] nach Zeit sortiert · fenster: {datei: [start]} → {datei, start} */
export function waehle(pool, pid, verlauf, fenster, jetztMs) {
  if (!pool.length) return { datei: null, start: 0 };
  const letzte2 = verlauf.slice(-2).map(v => v.datei);
  let kand = pool.length >= 3 ? pool.filter(m => !letzte2.includes(m)) : [...pool];
  if (!kand.length) kand = [...pool];
  const std = z => z.length ? Math.min((jetztMs - z[z.length - 1]) / 3.6e6, RUHE_STUNDEN) : NIE;
  const n30 = m => verlauf.filter(v => v.datei === m && jetztMs - v.t <= 30 * 864e5).length;
  const s = Object.fromEntries(kand.map(m => [m, Math.min(std(verlauf.filter(v => v.datei === m).map(v => v.t)), RUHE_STUNDEN)]));
  const beste = Math.max(...Object.values(s));
  const frei = kand.filter(m => s[m] >= beste - 1e-9).sort((a, b) => (n30(a) - n30(b)) || (a < b ? -1 : a > b ? 1 : 0));
  const wahl = frei[num(pid) % frei.length];
  const ws = (fenster[wahl] && fenster[wahl].length) ? fenster[wahl] : [0];
  const fz = Object.fromEntries(ws.map(w => [w, Math.min(std(verlauf.filter(v => v.datei === wahl && Math.abs(v.start - w) < FENSTER_ABSTAND).map(v => v.t)), RUHE_STUNDEN)]));
  const bf = Math.max(...Object.values(fz));
  const ff = ws.filter(w => fz[w] >= bf - 1e-9);
  return { datei: wahl, start: ff[Math.floor(num(pid) / 7) % ff.length] };
}

export function verlaufLesenZeit(pfad = 'social/_musik_verlauf.txt') {
  try {
    return fs.readFileSync(pfad, 'utf8').trim().split('\n').map(z => z.split('\t')).filter(f => f.length >= 5)
      .map(f => ({ t: Date.parse(f[0]) || 0, datei: f[1], start: parseFloat(f[2]) || 0 })).sort((a, b) => a.t - b.t);
  } catch { return []; }
}

export function fensterLesen(dir = 'automation/music/') {
  const lies = (f, d) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return d; } };
  return lies(dir + '_fenster.json', null)
    || Object.fromEntries(Object.entries(lies(dir + '_einstiege.json', {})).map(([k, v]) => [k, (v && v.einstiege) || [0]]));
}

/** Länge je Stück in Sekunden aus _einstiege.json: «nutzbar» (hörbares Ende, tools/musik_aufnehmen.py), sonst «dauer». */
export function dauernLesen(dir = 'automation/music/') {
  try {
    return Object.fromEntries(Object.entries(JSON.parse(fs.readFileSync(dir + '_einstiege.json', 'utf8')))
      .map(([k, v]) => [k, Number((v && (v.nutzbar ?? v.dauer)) || 0)]));
  } catch { return {}; }
}

/** Nur Fenster, ab denen das Stück noch `bedarf` Sekunden reicht; Stücke ohne solches Fenster oder mit unbekannter Länge fallen aus
 *  dem Pool (lieber ein Stück weniger als ein Reel mit stillem Schluss). bedarf ≤ 0 = nichts filtern. Ohne Fenster-Eintrag gilt Start 0.
 *  → { pool, fenster } */
export function reichtFilter(pool, fenster, dauern, bedarf) {
  if (!(bedarf > 0)) return { pool: [...pool], fenster };
  const p2 = [], f2 = { ...fenster };
  for (const m of pool) {
    const d = dauern[m] || 0;
    const ws = ((fenster[m] && fenster[m].length) ? fenster[m] : [0]).filter(w => d > 0 && d - w >= bedarf - 1e-9);
    if (ws.length) { p2.push(m); f2[m] = ws; }
  }
  return { pool: p2, fenster: f2 };
}

/** Pool wie bisher bilden (Aufrufer: STIMMUNG[th] || ALLE_EIGENEN, sonst MUSIC), dann waehle(). bedarf = Sekunden, die das Reel braucht
 *  (Reel-Motor: 12 = Ziel von schnitt.py); 0 = ohne Längenprüfung (altes Verhalten). */
export function musikWahlV3(pool, pid, { verlaufPfad = 'social/_musik_verlauf.txt', dir = 'automation/music/', jetztMs = Date.now(), bedarf = 0 } = {}) {
  const r = reichtFilter(pool, fensterLesen(dir), dauernLesen(dir), bedarf);
  return waehle(r.pool, pid, verlaufLesenZeit(verlaufPfad), r.fenster, jetztMs);
}

export function selbsttest() {
  const T = 1_790_000_000_000, h = n => T - n * 3.6e6, fehler = [];
  const t = (n, soll, ist) => { if (JSON.stringify(soll) !== JSON.stringify(ist)) fehler.push(`${n}: erwartet ${JSON.stringify(soll)}, gemessen ${JSON.stringify(ist)}`); };
  const fenster = { 'a.wav': [10, 30], 'b.wav': [5], 'c.wav': [0, 20, 40] };
  // Die letzten 2 Stücke (b, a) fallen raus → c
  let v = [{ t: h(5), datei: 'c.wav', start: 0 }, { t: h(3), datei: 'b.wav', start: 5 }, { t: h(1), datei: 'a.wav', start: 10 }];
  t('letzte 2 raus', 'c.wav', waehle(['a.wav', 'b.wav', 'c.wav'], 'x', v, fenster, T).datei);
  // Fenster: c lief bei 0 (vor 5 h) → ein anderes Fenster als 0
  t('Fenster-LRU', true, waehle(['a.wav', 'b.wav', 'c.wav'], 'x', v, fenster, T).start !== 0);
  // nie benutztes Stück schlägt benutztes
  v = [{ t: h(50), datei: 'a.wav', start: 10 }, { t: h(40), datei: 'b.wav', start: 5 }];
  t('nie benutzt', 'c.wav', waehle(['a.wav', 'b.wav', 'c.wav'], 'x', v, fenster, T).datei);
  // kleiner Pool (< 3): Rückfall auf alle
  t('kleiner Pool', true, ['a.wav', 'b.wav'].includes(waehle(['a.wav', 'b.wav'], 'x', v, fenster, T).datei));
  t('leerer Pool', null, waehle([], 'x', v, fenster, T).datei);
  // num wie Python/JS-Referenz
  t('num', 96354, num('abc'));
  // 21.12.2026 reichtFilter: 16,4-s-Stück (Fenster 0 und 8), Reel 12 s → nur Fenster 0; Reel 20 s → Stück raus; unbekannte Länge → raus
  const D = { 'k.wav': 16.4, 'a.wav': 60, 'b.wav': 60 }, FK = { 'k.wav': [0, 8], 'a.wav': [10, 50], 'b.wav': [5] };
  t('reicht 12 s: kurzes Stück behält nur Fenster 0', [0], reichtFilter(['k.wav', 'a.wav'], FK, D, 12).fenster['k.wav']);
  t('reicht 12 s: Fenster 50 von 60 s fällt weg', [10], reichtFilter(['k.wav', 'a.wav'], FK, D, 12).fenster['a.wav']);
  t('reicht 20 s: kurzes Stück fällt aus dem Pool', ['a.wav', 'b.wav'], reichtFilter(['k.wav', 'a.wav', 'b.wav'], FK, D, 20).pool);
  t('reicht: unbekannte Länge fällt raus', ['a.wav'], reichtFilter(['x.wav', 'a.wav'], FK, D, 12).pool);
  t('reicht: ohne Fenster-Eintrag gilt Start 0', [0], reichtFilter(['a.wav'], {}, D, 12).fenster['a.wav']);
  t('reicht: bedarf 0 lässt alles', ['k.wav', 'x.wav'], reichtFilter(['k.wav', 'x.wav'], FK, D, 0).pool);
  t('reicht: genau passend (60 − 48 = 12) bleibt', [48], reichtFilter(['a.wav'], { 'a.wav': [48, 48.1] }, D, 12).fenster['a.wav']);
  { // 300 Ziehungen, Reel 20 s: das 16,4-s-Stück kommt nie; Reel 12 s: es kommt, immer mit Start 0
    const zieh = bedarf => { const vv = [], aus = []; const r = reichtFilter(['k.wav', 'a.wav', 'b.wav'], FK, D, bedarf);
      for (let i = 0; i < 300; i++) { const w = waehle(r.pool, 'p' + i, vv, r.fenster, T + i * 3.6e6); vv.push({ t: T + i * 3.6e6, datei: w.datei, start: w.start }); aus.push(w); } return aus; };
    t('300 Ziehungen bei 20 s: kurzes Stück nie', 0, zieh(20).filter(w => w.datei === 'k.wav').length);
    const z12 = zieh(12).filter(w => w.datei === 'k.wav');
    t('300 Ziehungen bei 12 s: kurzes Stück kommt, nur ab Start 0', true, z12.length > 50 && z12.every(w => w.start === 0));
  }
  console.log('SELBSTTEST musik_wahl:', fehler.length ? 'FEHLER ' + fehler.join('; ') : 'OK (15 Fälle)');
  return fehler.length ? 1 : 0;
}
if (import.meta.url === `file://${process.argv[1]}` && process.argv.includes('--selbsttest')) process.exit(selbsttest());
