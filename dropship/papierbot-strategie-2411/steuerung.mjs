// Private Handyansicht der fünf V3-Papiermodelle. Keine Netzwerkzugriffe.
import fs from 'node:fs';
import { randomUUID } from 'node:crypto';
import { dirname } from 'node:path';

export const NAMEN = Object.freeze({ 'btc-trend': 'Bitcoin-Trend', korb: 'Korb', donchian: 'Ausbruch',
  momentum: 'Momentum', rueckkehr: 'Rückkehr' });
export const BOTS = Object.freeze(Object.keys(NAMEN));
const ALIAS = { btc: 'btc-trend', bitcoin: 'btc-trend', trend: 'btc-trend',
  ausbruch: 'donchian', rückkehr: 'rueckkehr', mittel: 'rueckkehr' };
export const FRIST_MS = 300_000;
export function botName(s) {
  const k = String(s || '').toLowerCase().replace(/^\//, '').trim();
  return BOTS.includes(k) ? k : Object.hasOwn(ALIAS, k) ? ALIAS[k] : null;
}

export function lies(datei, fallsFehlt) {
  try {
    return JSON.parse(fs.readFileSync(datei, 'utf8'));
  } catch (e) {
    if (e.code === 'ENOENT') return fallsFehlt;
    throw e;
  }
}

// Umbenennen im selben Ordner. Bei Fehlern bleibt die alte Datei bestehen.
export function schreibe(datei, daten) {
  const tmp = datei + '.' + randomUUID() + '.tmp';
  const fd = fs.openSync(tmp, 'wx', 0o600);
  try {
    try {
      fs.writeFileSync(fd, JSON.stringify(daten, null, 1) + '\n');
      fs.fsyncSync(fd);
    } finally { fs.closeSync(fd); }
    fs.renameSync(tmp, datei);
    const ordner = fs.openSync(dirname(datei), 'r');
    try { fs.fsyncSync(ordner); } finally { fs.closeSync(ordner); }
  } finally { fs.rmSync(tmp, { force: true }); }
}

function zustand(datei) {
  const st = lies(datei, { pausiert: [] });
  if (!Array.isArray(st?.pausiert) || !st.pausiert.every(k => BOTS.includes(k))
      || (st.reset !== undefined && (!BOTS.includes(st.reset?.bot) || !Number.isSafeInteger(st.reset.bis)))) {
    throw new Error('Ungültiger Steuerungsstand');
  }
  return st;
}

const fmt = (x, d = 2) => x.toLocaleString('de-CH', { minimumFractionDigits: d, maximumFractionDigits: d });
const ledger = (dir, k) => dir + '/ledger-' + k + '.json';

export function sichereLedger(dir, k, jetzt) {
  if (!BOTS.includes(k)) throw new Error('Ungültiges Modell');
  zustand(dir + '/steuerung.json');
  const f = ledger(dir, k);
  const backup = f + '.alt-' + new Date(jetzt).toISOString().replace(/[:.]/g, '-');
  if (!fs.existsSync(f)) return NAMEN[k] + ' · Kein Ledger vorhanden. Kein Reset nötig.';
  if (fs.existsSync(backup)) return 'Sicherung existiert bereits. Reset abgebrochen.';
  fs.renameSync(f, backup);
  return NAMEN[k] + ' zurückgesetzt. Ledger gesichert.\nBeim nächsten aktiven Lauf mit 1’000 Papier-USDT.';
}

function zeile(k, dir, pausiert, jetzt) {
  const titel = NAMEN[k] + (pausiert ? ' [PAUSE]' : '');
  const unklar = titel + ' · Daten unklar';
  let l;
  try { l = lies(ledger(dir, k)); } catch { return unklar; }
  if (l === undefined) return titel + ' · noch kein Ledger';
  if (!l || l.paperOnly === false || !Number.isFinite(l.start) || l.start <= 0 ||
      !Array.isArray(l.history) || !Number.isFinite(l.cash)) return unklar;
  const h = l.history.at(-1);
  const tag = h?.date;
  if (typeof tag !== 'string' || !/^\d{4}-\d\d-\d\d$/.test(tag) || !Number.isFinite(Date.parse(tag)) ||
      new Date(tag).toISOString().slice(0, 10) !== tag || !Number.isFinite(h.equity) ||
      h.equity < 0 || Date.parse(tag) + 86400000 > jetzt) return unklar;
  const rendite = (h.equity / l.start - 1) * 100;
  if (!Number.isFinite(rendite)) return unklar;
  const coins = [];
  if (k === 'btc-trend' || l.btc !== undefined) {
    if (!Number.isFinite(l.btc) || l.btc < 0) return unklar;
    if (l.btc > 0) coins.push('BTC');
  }
  if (k !== 'btc-trend' || l.hold !== undefined) {
    if (!l.hold || typeof l.hold !== 'object' || Array.isArray(l.hold)) return unklar;
    for (const [s, menge] of Object.entries(l.hold)) {
      if (!/^[A-Z0-9]{1,20}USDT$/.test(s) || !Number.isFinite(menge) || menge < 0) return unklar;
      if (menge > 0) coins.push(s.slice(0, -4));
    }
  }
  const position = coins.length ? coins.join(', ') : 'Cash';
  const trades = Number.isSafeInteger(l.trades) && l.trades >= 0 ? l.trades : '–';
  const gebuehren = Number.isFinite(l.fees) && l.fees >= 0 ? fmt(l.fees) : '–';
  const alt = jetzt >= Date.parse(tag) + 2 * 86400000 + 300000 ? ' · älter' : '';
  return [titel + ' · ' + tag + alt,
    fmt(h.equity) + ' (' + (rendite >= 0 ? '+' : '') + fmt(rendite, 1) + ' %) · ' + position,
    trades + ' Trades · Gebühren ' + gebuehren].join('\n');
}

const HILFE = [
  'Papier-Bots · Befehle', '/bstatus  Alle Modelle', '/bstatus korb  Einzelansicht',
  '/bpause korb  Pausieren', '/bweiter korb  Wieder aufnehmen',
  '/breset korb  Neustart anfragen', '/bja  Bestätigen', '/bnein  Abbrechen',
  '', BOTS.join(' · '), 'Pause und Weiter auch mit alle.',
  'Die Vorsilbe b ist optional. Nur Papiergeld.'
].join('\n');

export function befehl(text) {
  const [wort, arg, rest] = String(text || '').trim().toLowerCase().split(/\s+/);
  const m = /^\/(?:b?(status|pause|weiter|reset|ja|nein|hilfe|help)|start)(?:@([a-z0-9_]+))?$/.exec(wort);
  if (!m || rest || (arg && !['status', 'pause', 'weiter', 'reset'].includes(m[1]))) return null;
  return { cmd: m[1] || 'status', arg, ziel: m[2] };
}

export function antwort(text, dir, jetzt = Date.now(), telegram = null) {
  const b = befehl(text);
  if (!b || ['hilfe', 'help'].includes(b.cmd)) return HILFE;
  const { cmd, arg } = b;
  const sf = dir + '/steuerung.json';
  let st;
  try { st = zustand(sf); } catch {
    return 'Steuerung unlesbar. Pausen unbestätigt. Keine Änderung.';
  }
  const k = botName(arg);
  if (cmd === 'status') {
    if (arg && arg !== 'alle' && !k) return 'Unbekannter Bot. /bhilfe zeigt die Namen.';
    const auswahl = k ? [k] : BOTS;
    return ['Papier-Bots · Papier-USDT\nJe Modell seit Start · Kurstag UTC',
      ...auswahl.map(x => zeile(x, dir, st.pausiert.includes(x), jetzt))].join('\n\n');
  }
  if (cmd === 'pause' || cmd === 'weiter') {
    if (!arg) return 'Welcher Bot? Zum Beispiel /b' + cmd + ' korb';
    const ziel = arg === 'alle' ? BOTS : [k];
    if (!ziel[0]) return 'Unbekannter Bot. /bhilfe zeigt die Namen.';
    const set = new Set(st.pausiert);
    for (const x of ziel) cmd === 'pause' ? set.add(x) : set.delete(x);
    schreibe(sf, { ...st, pausiert: [...set] });
    return (cmd === 'pause' ? 'Pausiert · ' : 'Wieder aktiv · ') + ziel.map(x => NAMEN[x]).join(', ')
      + (cmd === 'pause' ? '\nOffene Papierpositionen bleiben bestehen.' : '\nAb dem nächsten Tageslauf.');
  }
  if (cmd === 'reset') {
    if (!k) return 'Welcher Bot? Zum Beispiel /breset korb';
    const bis = (telegram?.zeit ?? jetzt) + FRIST_MS;
    schreibe(sf, { ...st, reset: { bot: k, bis, anfrage: telegram?.id } });
    return NAMEN[k] + ' mit 1’000 Papier-USDT neu starten?\nEin vorhandenes Ledger wird gesichert.\n'
      + 'Bitte innert 5 Minuten nach der Anfrage /bja oder /bnein senden.';
  }
  if (cmd === 'nein') {
    if (st.reset) schreibe(sf, { ...st, reset: undefined });
    return 'Abgebrochen.';
  }
  const r = st.reset;
  if (!r || r.bis <= jetzt || r.bis > jetzt + FRIST_MS ||
      (telegram && (telegram.quittung !== r.anfrage || !Number.isSafeInteger(r.anfrage) ||
        telegram.id <= r.anfrage || telegram.zeit < r.bis - FRIST_MS))) {
    if (r) schreibe(sf, { ...st, reset: undefined });
    return 'Keine offene Rückfrage oder Frist abgelaufen. Bitte erneut /breset mit Botnamen senden.';
  }
  schreibe(sf, { ...st, reset: undefined });
  return sichereLedger(dir, r.bot, jetzt);
}
