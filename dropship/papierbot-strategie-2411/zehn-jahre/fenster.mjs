// Spielt EIN Zeitfenster (8 Tage 1-Minuten-Kerzen aus holen.mjs) durch die Arena des Papierbots (tools/trading/aban-paper/app) und gibt die Summe aus.
// Aufruf: node fenster.mjs <datenordner> <JJJJ-MM> [profil] [spreadBps]   (nur Rechnen, kein Netz, nur Papier)
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const P = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../tools/trading/aban-paper/app');
const { createArena, armArena, tickArenaBars, tickArenaQuote, arenaSummary } = await import(P + '/daytrading_forward.js');
const [dir, ym, profile = 'scalping-aggressiv-v1', sp = '2'] = process.argv.slice(2), spreadBps = +sp;
const ALL = ['BTCUSDT','ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT','DOGEUSDT','ADAUSDT','AVAXUSDT','LINKUSDT','DOTUSDT','LTCUSDT','BCHUSDT','TRXUSDT'];
const WAHL = (process.env.SYMS || 'BTCUSDT,ETHUSDT,BNBUSDT,XRPUSDT,ADAUSDT,LTCUSDT').split(',');
const syms = ALL.filter(s => WAHL.includes(s)).filter(s => fs.existsSync(`${dir}/${s}-${ym}.json`)); if (!syms.length) { console.log(JSON.stringify({ ym, leer: true })); process.exit(0); }
const data = Object.fromEntries(syms.map(s => [s, JSON.parse(fs.readFileSync(`${dir}/${s}-${ym}.json`))]));
const ref = syms[0], from = 60 + (+process.env.START || 0), N = Math.min(...syms.map(s => data[s].length), from + (+process.env.MINUTEN || 1e9));
const quote = (price, t, s) => { const h = price * s / 20000; return { bid: price - h, ask: price + h, time: t, bookRequestedAt: t, last: price }; };
const t0 = data[ref][from - 1][6] + 5000; let arena = createArena(t0, syms);
const mk = (i, t) => Object.fromEntries(syms.map(s => [s, { rows: data[s].slice(Math.max(0, i - 60), i), quote: quote(+data[s][i - 1][4], t, spreadBps) }]));
arena = armArena(arena, mk(from, t0), t0);
let errs = 0;
for (let i = from; i < N; i++) {
  for (const s of syms) { const c = data[s][i], o = +c[1], h = +c[2], l = +c[3], cl = +c[4], open = c[0];
    if (arena.books.some(b => b.symbol === s && b.account.position)) { const pth = cl >= o ? [o, l, h, cl] : [o, h, l, cl]; pth.forEach((p, k) => { const t = open + 5000 + k * 18000; try { arena = tickArenaQuote(arena, s, quote(p, t, spreadBps), t); } catch { errs++; } }); } }
  const now = data[ref][i][6] + 5000;
  for (const s of syms) { try { arena = tickArenaBars(arena, s, data[s].slice(Math.max(0, i - 59), i + 1), quote(+data[s][i][4], now, spreadBps), now, profile, 8); } catch { errs++; } }
}
const q = Object.fromEntries(syms.map(s => [s, quote(+data[s][N - 1][4], data[ref][N - 1][6] + 5000, spreadBps)]));
const sm = arenaSummary(arena, q, data[ref][N - 1][6] + 5000, true);
const m = sm.summary;
console.log(JSON.stringify({ ym, start: +process.env.START || 0, profile, spreadBps, maerkte: syms.length, minuten: N - from, errs, net: m.net, closedNet: m.closedNet, fees: m.bookedFees, trades: m.closedTrades, wins: m.wins, offen: m.openPositions }));
