// familie_abstand.mjs — Abwechslung je Kanal (22.12.2026): hoechstens 1 Video derselben Produktfamilie pro Tag (Zuerich) und Kanal,
// hoechstens 2 in je 3 aufeinanderfolgenden Tagen. Anlass: 8 von 21 TikTok-Slots 29.12.–04.01. waren Diamond Painting.
// Geplant wird von social_vorlauf.py ueber metricool_tiktok_post.mjs (PUBLISH_AT) — der Poster fragt hier den Vorlauf-Plan
// (dropship/_vorlauf_plan.json, Slots desselben Formats) VOR der Wahl. Familien = post_guard.warenFamilie + Bastel/Schuh-Gruppen.
//   node automation/lib/familie_abstand.mjs --selbsttest
import fs from 'node:fs';
import { warenFamilie } from '../post_guard.mjs';

export const EXTRA = [
  ['diamond-painting', /diamond[\s-]*(painting|art|dot)|diamant[\s-]*(puzzle|kunst|malerei|mal\b|painting|bild)|diy[\s-]diamant/i],
  ['hausschuhe', /slipper|hausschuh|pantoffel/i],
];
export const FORMAT_VON_NETZ = { tiktok: 'tiktok', youtube: 'youtube', instagram: 'reel_igfb', facebook: 'reel_igfb' };

export function familie(text = '') {
  const t = String(text).replace(/[-_]+/g, ' ');
  for (const [n, re] of EXTRA) if (re.test(t)) return n;
  return warenFamilie(t);
}

export const tagZ = t => new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Zurich', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date(t));
const nr = tag => Math.round(Date.parse(tag + 'T12:00:00Z') / 864e5);

// belegt = [{tag:'JJJJ-MM-TT', familie}] desselben Kanals. '' = erlaubt, sonst Grund.
export function zuViel(fam, tag, belegt) {
  if (!fam) return '';
  const d = nr(tag), tage = belegt.filter(b => b.familie === fam).map(b => nr(b.tag));
  if (tage.includes(d)) return `${fam}: schon ein Video am ${tag}`;
  for (const start of [d - 2, d - 1, d]) if (tage.filter(x => x >= start && x <= start + 2).length + 1 > 2) return `${fam}: mehr als 2 in 3 Tagen um ${tag}`;
  return '';
}

export function planBelegung(netz, ausserTermin = '', pfad = new URL('../../dropship/_vorlauf_plan.json', import.meta.url)) {
  const fmt = FORMAT_VON_NETZ[netz] || netz;
  let p; try { p = JSON.parse(fs.readFileSync(pfad, 'utf8')); } catch { return []; }
  return Object.values(p.slots || {}).filter(s => s.format === fmt && ['geplant', 'reserviert'].includes(s.status) && s.termin_utc !== ausserTermin)
    .map(s => ({ tag: tagZ(s.termin_utc), familie: familie([s.handle, ...(s.handles || [])].filter(h => h && !/^(pid|name|slug):/.test(h)).join(' ')) }))
    .filter(x => x.familie);
}

export function familieSperre(text, netz, terminUtc, belegt = planBelegung(netz, terminUtc)) {
  return zuViel(familie(text), tagZ(terminUtc), belegt);
}

if (process.argv[1] && new URL(import.meta.url).pathname === process.argv[1] && process.argv.includes('--selbsttest')) {
  const f = [], pr = (n, ist, soll) => { if (ist !== soll) f.push(`${n}: ist ${ist}, soll ${soll}`); };
  for (const h of ['diy-diamantpuzzle-coaster-mit-halterung-467265', 'diamond-art-coaster-set-mit-halterung-712962', 'diy-diamantmalerei-untersetzer-set-116801',
    'diy-diamant-mal-untertasse-479425', 'diy-diamantkunst-kuchenmatte-932930', 'diy-diamond-painting-grusskarten-set-158721', 'diy-unterlage-mit-diamantmalerei-muster-765441',
    'diy-diamant-malerei-karte-geburtstag-389185']) pr('Familie ' + h, familie(h), 'diamond-painting');
  pr('Diamant-Ring ist keine Bastelware', familie('diamant ring 925 silber') === 'diamond-painting', false);
  pr('Katzenbürste ohne Familie', familie('selbstreinigende katzenburste'), '');
  const b = l => l.map(([tag]) => ({ tag, familie: 'diamond-painting' }));
  pr('gleicher Tag', !!zuViel('diamond-painting', '2026-12-29', b([['2026-12-29']])), true);
  pr('1 Nachbar erlaubt', zuViel('diamond-painting', '2026-12-30', b([['2026-12-29']])), '');
  pr('3. in 3 Tagen gesperrt', !!zuViel('diamond-painting', '2026-12-31', b([['2026-12-29'], ['2026-12-30']])), true);
  pr('3. in 3 Tagen gesperrt (dazwischen)', !!zuViel('diamond-painting', '2026-12-30', b([['2026-12-29'], ['2026-12-31']])), true);
  pr('nach 3 Tagen frei', zuViel('diamond-painting', '2027-01-02', b([['2026-12-29'], ['2026-12-30']])), '');
  pr('andere Familie zählt nicht', zuViel('diffuser', '2026-12-29', b([['2026-12-29']])), '');
  pr('Zürcher Tag (23:30 UTC)', tagZ('2026-12-29T23:30:00Z'), '2026-12-30');
  // Mutanten: Regel ohne Tages- oder Fensterprüfung muss diese Fälle verfehlen
  const src = fs.readFileSync(new URL(import.meta.url), 'utf8');
  pr('Regel enthält Tagesprüfung', /tage\.includes\(d\)\) return/.test(src), true);
  for (const x of f) console.log('✗ ' + x);
  console.log(`FAMILIE-ABSTAND ${f.length ? 'ROT' : 'OK'}`);
  process.exit(f.length ? 1 : 0);
}
