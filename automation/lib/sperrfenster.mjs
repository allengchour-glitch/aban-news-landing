// sperrfenster.mjs — Sperrfenster der Netze für Poster, die OHNE PUBLISH_AT selbst eine Zeit wählen (21.12.2026, Prüfer Metricool, zweite Runde).
//
// Regel (automation/data/vorlauf_regeln.json «sperrfenster», Zürcher Ortszeit [von, bis), auch über Mitternacht): YouTube wird 05:00–09:05 nicht
// geplant — das Upload-Kontingent des Metricool-Projekts ist vor der Neufüllung oft erschöpft (3 von 8 Shorts der Stunde 07 scheiterten). Der Vorlauf
// (social_vorlauf.py) hält das Fenster selbst ein; läuft seine Drossel ab, plante der Autopilot (social_autopilot.sh → metricool_tiktok_post.mjs ohne
// PUBLISH_AT) die beste Stunde der nächsten 6 h, ohne das Fenster zu kennen. besteStunde() ist dieselbe Wahl wie bisher, nur ohne Zeiten im Fenster;
// bleibt keine Stunde mit Wert, gilt «jetzt + Vorlauf», im Fenster verschoben auf dessen Ende.
import fs from 'node:fs';

const REGELN = new URL('../data/vorlauf_regeln.json', import.meta.url);
const NETZE = { tiktok: ['tiktok'], youtube: ['youtube'], instagram: ['instagram', 'facebook'] };   // NETZ des Posters → Netze, die er bedient
const NOTFALL = { youtube: [['05:00', '09:05']] };   // Regeln unlesbar → die bekannte Regel gilt trotzdem (nie «kein Fenster» aus einem Lesefehler)
const min = hhmm => parseInt(hhmm.slice(0, 2), 10) * 60 + parseInt(hhmm.slice(3), 10);

export function fensterLaden(netz, pfad = REGELN) {
  let sf;
  try { sf = JSON.parse(fs.readFileSync(pfad, 'utf8')).sperrfenster; if (!sf || typeof sf !== 'object') throw new Error('kein sperrfenster'); }
  catch (e) { console.log(`   Sperrfenster nicht lesbar (${String(e.message || e).slice(0, 60)}) → Notfall-Regel`); sf = NOTFALL; }
  const out = [];
  for (const n of NETZE[netz] || [netz]) for (const f of Array.isArray(sf[n]) ? sf[n] : []) out.push([min(f[0]), min(f[1])]);
  return out;
}

export function lokalMin(d, tz) {
  const f = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: tz, hour: '2-digit', minute: '2-digit', hour12: false }).formatToParts(d).map(p => [p.type, p.value]));
  return (parseInt(f.hour, 10) % 24) * 60 + parseInt(f.minute, 10);
}

export function imFenster(d, fenster, tz) {
  const m = lokalMin(d, tz);
  return fenster.some(([a, b]) => (a <= b ? (a <= m && m < b) : (m >= a || m < b)));
}

export function ausDemFenster(d, fenster, tz) {   // erste Minute ab d ausserhalb jedes Fensters (höchstens 24 h weiter)
  let t = new Date(d);
  for (let i = 0; i < 1440 && imFenster(t, fenster, tz); i++) t = new Date(t.getTime() + 60000);
  return t;
}

// jetzt = frühester Sendezeitpunkt (ms), wert = {"wochentag-stunde": Wert} aus Metricool (1 = Mo … 7 = So). → { t, v, wd, hh, quelle }
export function besteStunde({ jetzt, fensterH, wert, fenster = [], tz }) {
  let best = null;
  for (let k = 0; k <= fensterH; k++) {
    const t = new Date(jetzt + k * 3600000);
    const f = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: tz, weekday: 'short', hour: '2-digit', hour12: false }).formatToParts(t).map(p => [p.type, p.value]));
    const wd = { Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6, Sun: 7 }[f.weekday], hh = parseInt(f.hour, 10) % 24;
    const ziel = k === 0 ? t : new Date(Math.floor(t.getTime() / 3600000) * 3600000 + 5 * 60000);
    if (imFenster(ziel, fenster, tz)) continue;   // nie eine Zeit im Sperrfenster wählen
    const v = (wert || {})[`${wd}-${hh}`] ?? -1;
    if (!best || v > best.v) best = { t: ziel, v, wd, hh };
  }
  if (best && best.v > 0) return { ...best, t: best.t < new Date(jetzt) ? new Date(jetzt) : best.t, quelle: 'bestzeit' };
  const t = ausDemFenster(new Date(jetzt), fenster, tz);
  return { t, v: -1, quelle: t.getTime() > jetzt ? 'fensterende' : 'sofort' };
}
