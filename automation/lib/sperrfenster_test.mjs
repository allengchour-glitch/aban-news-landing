#!/usr/bin/env node
// Selbsttest für lib/sperrfenster.mjs (kein Netz, schreibt nichts). Aufruf: node automation/lib/sperrfenster_test.mjs → Exit 0/1.
import fs from 'node:fs';
import { fensterLaden, imFenster, ausDemFenster, besteStunde } from './sperrfenster.mjs';

const TZ = 'Europe/Zurich';
let n = 0; const fehler = [];
const ok = (b, m) => { n++; if (!b) fehler.push(m); };
const z = (iso) => new Date(iso);                       // Winterzeit: Zürich = UTC+1
const hm = d => new Intl.DateTimeFormat('de-CH', { timeZone: TZ, hour: '2-digit', minute: '2-digit', hour12: false }).format(d);
const stumm = f => { const l = console.log; console.log = () => {}; try { return f(); } finally { console.log = l; } };

const yt = fensterLaden('youtube');
ok(JSON.stringify(yt) === '[[300,545]]', `echte Regeln: YouTube 05:00–09:05, habe ${JSON.stringify(yt)}`);
ok(fensterLaden('tiktok').length === 0 && fensterLaden('instagram').length === 0, 'TikTok und Instagram/Facebook haben kein Fenster');
ok(JSON.stringify(stumm(() => fensterLaden('youtube', '/gibt/es/nicht.json'))) === '[[300,545]]', 'Regeln unlesbar → Notfall-Regel YouTube, nie «kein Fenster»');
ok(stumm(() => fensterLaden('tiktok', '/gibt/es/nicht.json')).length === 0, 'Regeln unlesbar: TikTok bleibt ohne Fenster');
// Kanten [von, bis)
ok(imFenster(z('2026-12-22T04:00:00Z'), yt, TZ) && imFenster(z('2026-12-22T08:04:00Z'), yt, TZ), '05:00 und 09:04 sind im Fenster');
ok(!imFenster(z('2026-12-22T08:05:00Z'), yt, TZ) && !imFenster(z('2026-12-22T03:59:00Z'), yt, TZ), '09:05 und 04:59 sind frei');
const nacht = [[22 * 60, 120]];
ok(imFenster(z('2026-12-22T22:30:00Z'), nacht, TZ) && imFenster(z('2026-12-22T00:59:00Z'), nacht, TZ) && !imFenster(z('2026-12-22T01:00:00Z'), nacht, TZ) && !imFenster(z('2026-12-22T11:00:00Z'), nacht, TZ),
   'Fenster über Mitternacht 22:00–02:00');
ok(hm(ausDemFenster(z('2026-12-22T06:13:00Z'), yt, TZ)) === '09:05' && ausDemFenster(z('2026-12-22T10:00:00Z'), yt, TZ).getTime() === z('2026-12-22T10:00:00Z').getTime(),
   'ausDemFenster: 07:13 → 09:05, 11:00 bleibt');
// besteStunde: Dienstag 22.12.2026, 06:10 Zürich; Stunde 07 hat den höchsten Wert
const jetzt = z('2026-12-22T05:10:00Z').getTime();
const wert = { '2-6': 80, '2-7': 99, '2-8': 70, '2-9': 10, '2-10': 50, '2-11': 20, '2-12': 30 };
const mit = besteStunde({ jetzt, fensterH: 6, wert, fenster: yt, tz: TZ });
ok(hm(mit.t) === '10:05' && mit.quelle === 'bestzeit' && !imFenster(mit.t, yt, TZ), `mit Fenster: beste freie Stunde 10:05, habe ${hm(mit.t)} (${mit.quelle})`);
const ohne = besteStunde({ jetzt, fensterH: 6, wert, fenster: [], tz: TZ });
ok(hm(ohne.t) === '07:05', `Gegenprobe ohne Fenster: 07:05 (altes Verhalten), habe ${hm(ohne.t)}`);
const k0 = besteStunde({ jetzt, fensterH: 6, wert: { '2-6': 99, '2-9': 5 }, fenster: yt, tz: TZ });
ok(hm(k0.t) === '09:05', `«jetzt» (06:10, höchster Wert) liegt im Fenster → 09:05, habe ${hm(k0.t)}`);
const leer = besteStunde({ jetzt, fensterH: 6, wert: {}, fenster: yt, tz: TZ });
ok(hm(leer.t) === '09:05' && leer.quelle === 'fensterende', `keine Werte, jetzt im Fenster → Fensterende 09:05, habe ${hm(leer.t)} (${leer.quelle})`);
const leerOhne = besteStunde({ jetzt, fensterH: 6, wert: {}, fenster: [], tz: TZ });
ok(leerOhne.t.getTime() === jetzt && leerOhne.quelle === 'sofort', 'keine Werte, kein Fenster → jetzt (altes Verhalten)');
const eng = besteStunde({ jetzt: z('2026-12-22T04:30:00Z').getTime(), fensterH: 2, wert, fenster: yt, tz: TZ });
ok(hm(eng.t) === '09:05' && eng.quelle === 'fensterende', `alle Kandidaten im Fenster (05:30 + 2 h) → 09:05, habe ${hm(eng.t)} (${eng.quelle})`);
const nachm = besteStunde({ jetzt: z('2026-12-22T13:10:00Z').getTime(), fensterH: 6, wert: { '2-16': 60, '2-14': 40 }, fenster: yt, tz: TZ });
ok(hm(nachm.t) === '16:05', `ausserhalb des Fensters unverändert: 16:05, habe ${hm(nachm.t)}`);
for (let i = 0; i < 24 * 4; i++) {   // kein Startzeitpunkt des Tages ergibt eine YouTube-Zeit im Fenster
  const b = besteStunde({ jetzt: z('2026-12-22T00:00:00Z').getTime() + i * 900000, fensterH: 6, wert, fenster: yt, tz: TZ });
  if (imFenster(b.t, yt, TZ)) { ok(false, `Start ${i * 15} min: Zeit im Fenster ${hm(b.t)}`); break; }
}
ok(true, 'Tagesdurchlauf');
// Verdrahtung: der Poster nimmt die Wahl aus dieser Bibliothek, mit dem Fenster seines Netzes
const poster = fs.readFileSync(new URL('../metricool_tiktok_post.mjs', import.meta.url), 'utf8');
ok(/import \{[^}]*besteStunde[^}]*fensterLaden[^}]*\} from '\.\/lib\/sperrfenster\.mjs'|import \{[^}]*fensterLaden[^}]*besteStunde[^}]*\} from '\.\/lib\/sperrfenster\.mjs'/.test(poster)
   && /besteStunde\(\{[^}]*fenster: fensterLaden\(NETZ\)/.test(poster), 'metricool_tiktok_post.mjs: besteZeit() ruft besteStunde mit fensterLaden(NETZ)');
ok(!/best = \{ t: k === 0/.test(poster), 'metricool_tiktok_post.mjs: keine eigene Stundenwahl am Fenster vorbei');

console.log(fehler.length ? `FEHLER (${fehler.length} von ${n}):\n  ` + fehler.join('\n  ') : `OK sperrfenster (${n} Prüfungen)`);
process.exit(fehler.length ? 1 : 0);
