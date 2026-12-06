#!/usr/bin/env node
// Titelbild neu (Betreiber 06.12.2026): schreibt die Dateien aus neu/ ins LIVE-Theme (MAIN) — mit Sicherung, Drift-Prüfung,
// Rücklesen und selbsttätigem Rückweg. Vorgabe ist der TROCKENLAUF.
//   node dropship/titelbild-neu-0612/apply.mjs               Trockenlauf: zeigt je Datei neu / ändern / gleich
//   LIVE=1 node dropship/titelbild-neu-0612/apply.mjs        schreibt (Reihenfolge: locales → snippets → assets → sections → templates → layout)
//   ZURUECK=1 [LIVE=1] node …/apply.mjs                      Rückweg (ohne LIVE nur Trockenlauf): spielt NUR die Dateien aus vor/ zurück, die neu/ verändert hat, und löscht Dateien, die es vorher nicht gab.
//                                                            Weicht eine Live-Datei von neu/ UND vor/ ab (fremde Änderung seit dem Einspielen) → Abbruch Exit 5 (RUECKWEG_ERZWINGEN=1 überschreibt bewusst).
//   node dropship/titelbild-neu-0612/apply.mjs --selbsttest  prüft die reinen Teile (Reihenfolge, Drift, JSON, Rückweg-Plan)
// Regeln: vor/ enthält den Live-Stand VOR der Änderung (SHA256-vor.txt); weicht eine Live-Datei davon ab, bricht der Lauf ab (Exit 5),
// damit nie eine fremde Änderung überschrieben wird. Neue Dateien (nur in neu/) werden beim Rückweg gelöscht.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { fileURLToPath } from 'node:url';

const hier = path.dirname(fileURLToPath(import.meta.url));
export const REIHENFOLGE = ['locales/', 'snippets/', 'assets/', 'sections/', 'templates/', 'layout/', 'config/'];
export const sha = (s) => crypto.createHash('sha256').update(s).digest('hex');
export function rang(datei) { const i = REIHENFOLGE.findIndex(p => datei.startsWith(p)); return i < 0 ? 99 : i; }
export function sortiere(dateien) { return [...dateien].sort((a, b) => rang(a) - rang(b) || a.localeCompare(b)); }
export function pruefeJson(datei, text) {
  if (!datei.endsWith('.json')) return null;
  const i = text.indexOf('{'); if (i < 0) return datei + ': kein JSON-Objekt';
  try { JSON.parse(text.slice(i)); return null; } catch (e) { return datei + ': ' + String(e.message).slice(0, 120); }
}
/** Shopify prüft das Schema einer Section erst beim SPEICHERN (06.12.: «setting with id="lxh_freisteller" label is too long (max 70 characters)» — der erste LIVE-Lauf scheiterte erst am Server,
 *  der Rückweg stellte alles selbsttätig her). Darum vorher selbst prüfen: Etiketten der Einstellungen (Section und Blöcke) höchstens 70 Zeichen; «t:»-Schlüssel zählen nicht. */
export function pruefeSchema(datei, text) {
  if (!/^(sections|blocks)\/.+\.liquid$/.test(datei)) return null;
  const m = text.match(/\{%-?\s*schema\s*-?%\}([\s\S]*?)\{%-?\s*endschema\s*-?%\}/); if (!m) return null;
  let s; try { s = JSON.parse(m[1]); } catch (e) { return datei + ': Schema ist kein gültiges JSON (' + String(e.message).slice(0, 80) + ')'; }
  const listen = [s.settings, ...(Array.isArray(s.blocks) ? s.blocks.map(b => b && b.settings) : [])].filter(Array.isArray);
  const zu = [];
  for (const l of listen) for (const e of l) if (e && typeof e.label === 'string' && !e.label.startsWith('t:') && e.label.length > 70) zu.push(`${e.id || e.type || '?'} (${e.label.length})`);
  return zu.length ? `${datei}: Etikett über 70 Zeichen: ${zu.join(', ')}` : null;
}
export const erlaubt = (datei) =>REIHENFOLGE.some(p => datei.startsWith(p)) && !datei.includes('..') && !datei.startsWith('/');
/** Plan je Datei: live = aktueller Live-Text oder null, vor = gesicherter Text oder null, neu = Ziel-Text. */
export function planen(liste) {
  return liste.map(({ datei, live, vor, neu }) => {
    if (!erlaubt(datei)) return { datei, aktion: 'ABGELEHNT', grund: 'Pfad nicht erlaubt' };
    if (vor != null && live != null && sha(live) !== sha(vor) && sha(live) !== sha(neu)) return { datei, aktion: 'DRIFT', grund: 'Live-Datei weicht von der Sicherung ab' };
    if (vor == null && live != null && sha(live) !== sha(neu)) return { datei, aktion: 'DRIFT', grund: 'Datei gibt es live schon, aber nicht in der Sicherung' };
    if (live != null && sha(live) === sha(neu)) return { datei, aktion: 'gleich' };
    return { datei, aktion: live == null ? 'neu' : 'aendern' };
  });
}
export function rueckwegPlan(vorDateien, neuDateien) {
  const vor = new Set(vorDateien);
  return { zurueckspielen: sortiere(vorDateien), loeschen: sortiere(neuDateien.filter(d => !vor.has(d))).reverse() };
}
/** Rückweg je Datei. Fehler vom 06.12.: der erste Rückweg spielte ALLE gesicherten Dateien zurück, auch fünf, die das Einspielen nie angefasst hat (theme.liquid, meta-tags, luxe-edit.*) —
 *  eine fremde Änderung daran wäre still überschrieben worden. live = Live-Text oder null; vor = gesicherter Text oder null (Datei gab es vorher nicht);
 *  neu = Text aus neu/ oder null (die Änderung berührt die Datei gar nicht). */
export function rueckwegPlanen(liste) {
  return liste.map(({ datei, live, vor, neu }) => {
    if (!erlaubt(datei)) return { datei, aktion: 'ABGELEHNT', grund: 'Pfad nicht erlaubt' };
    if (neu == null || (vor != null && sha(vor) === sha(neu))) return { datei, aktion: 'unberuehrt' };
    if (live == null && vor == null) return { datei, aktion: 'gleich' };
    if (live != null && vor != null && sha(live) === sha(vor)) return { datei, aktion: 'gleich' };
    if (live != null && sha(live) !== sha(neu)) return { datei, aktion: 'DRIFT', grund: 'Live-Datei weicht von der Änderung ab (fremde Änderung seit dem Einspielen)' };
    return { datei, aktion: vor == null ? 'loeschen' : 'zurueckspielen' };
  });
}

function lesenBaum(ordner) {
  const aus = {}; if (!fs.existsSync(ordner)) return aus;
  const geh = (rel) => { for (const e of fs.readdirSync(path.join(ordner, rel), { withFileTypes: true })) { const r = rel ? rel + '/' + e.name : e.name; if (e.isDirectory()) geh(r); else aus[r] = fs.readFileSync(path.join(ordner, r), 'utf8'); } };
  geh(''); return aus;
}

function selbsttest() {
  let ok = 0; const fehler = []; const t = (n, b) => { if (b) ok++; else fehler.push(n); };
  t('Reihenfolge: locales vor snippets vor sections vor templates vor layout', JSON.stringify(sortiere(['layout/theme.liquid', 'templates/index.json', 'sections/a.liquid', 'snippets/b.liquid', 'locales/de.json'])) === JSON.stringify(['locales/de.json', 'snippets/b.liquid', 'sections/a.liquid', 'templates/index.json', 'layout/theme.liquid']));
  t('Pfad mit .. wird abgelehnt', planen([{ datei: 'sections/../x', live: null, vor: null, neu: 'a' }])[0].aktion === 'ABGELEHNT');
  t('Pfad ausserhalb der erlaubten Ordner wird abgelehnt', planen([{ datei: 'secrets/x', live: null, vor: null, neu: 'a' }])[0].aktion === 'ABGELEHNT');
  t('neue Datei → neu', planen([{ datei: 'snippets/x.liquid', live: null, vor: null, neu: 'a' }])[0].aktion === 'neu');
  t('geänderte Datei → aendern', planen([{ datei: 'sections/x.liquid', live: 'a', vor: 'a', neu: 'b' }])[0].aktion === 'aendern');
  t('unveränderte Datei → gleich', planen([{ datei: 'sections/x.liquid', live: 'b', vor: 'a', neu: 'b' }])[0].aktion === 'gleich');
  t('GEGENPROBE: fremde Änderung live (weder Sicherung noch Ziel) → DRIFT', planen([{ datei: 'sections/x.liquid', live: 'FREMD', vor: 'a', neu: 'b' }])[0].aktion === 'DRIFT');
  t('GEGENPROBE: Datei live vorhanden, aber ohne Sicherung → DRIFT', planen([{ datei: 'snippets/x.liquid', live: 'x', vor: null, neu: 'b' }])[0].aktion === 'DRIFT');
  t('JSON mit Kommentarkopf ist gültig', pruefeJson('templates/index.json', '/* x */\n{"a":1}') === null);
  t('GEGENPROBE: kaputtes JSON wird gemeldet', pruefeJson('templates/index.json', '/* x */\n{"a":') !== null);
  t('Liquid-Datei wird nicht als JSON geprüft', pruefeJson('sections/x.liquid', '{% if %}') === null);
  const r = rueckwegPlan(['sections/a.liquid', 'locales/de.json'], ['sections/a.liquid', 'snippets/neu.liquid', 'locales/de.json']);
  t('Rückweg: zurückspielen in Reihenfolge', JSON.stringify(r.zurueckspielen) === JSON.stringify(['locales/de.json', 'sections/a.liquid']));
  t('Rückweg: nur Neues wird gelöscht', JSON.stringify(r.loeschen) === JSON.stringify(['snippets/neu.liquid']));
  const sch = (settings, datei = 'sections/x.liquid', blocks) => pruefeSchema(datei, '{% schema %}' + JSON.stringify({ name: 'x', settings, ...(blocks ? { blocks } : {}) }) + '{% endschema %}');
  t('Schema: kurzes Etikett → ok', sch([{ id: 'a', type: 'text', label: 'kurz' }]) === null);
  t('Schema: Etikett mit genau 70 Zeichen → ok (Grenze)', sch([{ id: 'a', type: 'text', label: 'x'.repeat(70) }]) === null);
  t('Schema: GEGENPROBE Etikett mit 71 Zeichen → gemeldet (der Fehler vom 06.12.)', /lxh_zu_lang \(71\)/.test(sch([{ id: 'lxh_zu_lang', type: 'text', label: 'x'.repeat(71) }]) || ''));
  t('Schema: GEGENPROBE zu langes Etikett in einem Block → gemeldet', sch([], 'sections/x.liquid', [{ type: 'b', settings: [{ id: 'c', type: 'text', label: 'y'.repeat(71) }] }]) !== null);
  t('Schema: langer «t:»-Schlüssel zählt nicht', sch([{ id: 'a', type: 'text', label: 't:' + 'k'.repeat(90) }]) === null);
  t('Schema: kaputtes JSON im Schema → gemeldet', pruefeSchema('sections/x.liquid', '{% schema %}{"name":{% endschema %}') !== null);
  t('Schema: Datei ohne Schema / Nicht-Section wird nicht geprüft', pruefeSchema('sections/x.liquid', '<p>x</p>') === null && sch([{ id: 'a', label: 'x'.repeat(99) }], 'snippets/x.liquid') === null);
  const rw = (o) => rueckwegPlanen([{ datei: 'sections/x.liquid', ...o }])[0].aktion;
  t('Rückweg je Datei: von neu/ geänderte Datei, live = neu → zurückspielen', rw({ live: 'b', vor: 'a', neu: 'b' }) === 'zurueckspielen');
  t('Rückweg je Datei: GEGENPROBE gesicherte, aber nie veränderte Datei (vor = neu) → unberührt', rw({ live: 'FREMD', vor: 'a', neu: 'a' }) === 'unberuehrt');
  t('Rückweg je Datei: GEGENPROBE Datei nur in vor/ (neu/ berührt sie nicht) → unberührt', rw({ live: 'FREMD', vor: 'a', neu: null }) === 'unberuehrt');
  t('Rückweg je Datei: live schon = vor → gleich', rw({ live: 'a', vor: 'a', neu: 'b' }) === 'gleich');
  t('Rückweg je Datei: GEGENPROBE fremde Änderung (weder vor noch neu) → DRIFT', rw({ live: 'FREMD', vor: 'a', neu: 'b' }) === 'DRIFT');
  t('Rückweg je Datei: neue Datei (vor fehlt), live = neu → löschen', rw({ live: 'b', vor: null, neu: 'b' }) === 'loeschen');
  t('Rückweg je Datei: neue Datei schon weg → gleich', rw({ live: null, vor: null, neu: 'b' }) === 'gleich');
  t('Rückweg je Datei: GEGENPROBE neue Datei live verändert → DRIFT, nicht löschen', rw({ live: 'FREMD', vor: null, neu: 'b' }) === 'DRIFT');
  t('Rückweg je Datei: live fehlt, Sicherung da → zurückspielen', rw({ live: null, vor: 'a', neu: 'b' }) === 'zurueckspielen');
  t('Rückweg je Datei: Pfad ausserhalb → abgelehnt', rueckwegPlanen([{ datei: 'secrets/x', live: null, vor: 'a', neu: 'b' }])[0].aktion === 'ABGELEHNT');
  t('sha unterscheidet 1 Zeichen', sha('a') !== sha('b'));
  console.log(`${ok} Prüfungen bestanden, ${fehler.length} gescheitert`); for (const f of fehler) console.log('  ✗ ' + f);
  return fehler.length === 0;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  if (process.argv.includes('--selbsttest')) process.exit(selbsttest() ? 0 : 1);
  const live = process.env.LIVE === '1', zurueck = process.env.ZURUECK === '1';
  const SHOP = (process.env.SHOPIFY_SHOP || '').trim(), CID = (process.env.SHOPIFY_CLIENT_ID || '').trim(), CSEC = (process.env.SHOPIFY_CLIENT_SECRET || '').trim();
  if (!SHOP || !CID || !CSEC) { console.error('kein Shopify-Zugang in der Umgebung'); process.exit(4); }
  const tr = await (await fetch(`https://${SHOP}/admin/oauth/access_token`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ client_id: CID, client_secret: CSEC, grant_type: 'client_credentials' }) })).json();
  if (!tr.access_token) { console.error('kein Token'); process.exit(4); }
  const gql = async (q, v) => { const j = await (await fetch(`https://${SHOP}/admin/api/2026-01/graphql.json`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': tr.access_token }, body: JSON.stringify({ query: q, variables: v }) })).json(); if (j.errors) throw new Error(JSON.stringify(j.errors).slice(0, 300)); return j.data; };
  const main = (await gql(`{themes(first:5,roles:[MAIN]){nodes{id name}}}`)).themes.nodes[0];
  const ERWARTET = 'gid://shopify/OnlineStoreTheme/214565814663';
  console.log('MAIN', main.id, main.name);
  if (main.id !== ERWARTET && process.env.ANDERES_THEME !== '1') { console.error(`Live-Theme ist nicht ${ERWARTET} — Sicherung passt nicht dazu (ANDERES_THEME=1 setzt das ausser Kraft)`); process.exit(5); }
  const lesen = async (dateien) => {
    const aus = {};
    for (let i = 0; i < dateien.length; i += 20) {
      const teil = dateien.slice(i, i + 20);
      const n = (await gql(`query($id:ID!,$f:[String!]!){theme(id:$id){files(filenames:$f,first:50){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}}}}`, { id: main.id, f: teil })).theme.files.nodes;
      for (const x of n) aus[x.filename] = x.body?.content ?? '';
    }
    return aus;
  };
  const schreiben = async (dateien /* {name: text} */, reihenfolge) => {
    for (const grp of reihenfolge) {
      const f = grp.map(d => ({ filename: d, body: { type: 'TEXT', value: dateien[d] } }));
      const r = (await gql(`mutation($id:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$f){upsertedThemeFiles{filename} userErrors{filename message}}}`, { id: main.id, f })).themeFilesUpsert;
      if (r.userErrors.length) throw new Error('userErrors ' + JSON.stringify(r.userErrors).slice(0, 400));
    }
  };
  const gruppen = (namen) => { const g = []; for (const n of sortiere(namen)) { const k = REIHENFOLGE[rang(n)]; if (!g.length || g[g.length - 1].k !== k) g.push({ k, d: [] }); g[g.length - 1].d.push(n); } return g.map(x => x.d); };

  const vor = lesenBaum(path.join(hier, 'vor')), neu = lesenBaum(path.join(hier, 'neu'));
  if (zurueck) {
    const alle = [...new Set([...Object.keys(vor), ...Object.keys(neu)])];
    const lv = await lesen(alle);
    const rplan = rueckwegPlanen(alle.map(d => ({ datei: d, live: (d in lv) ? lv[d] : null, vor: (d in vor) ? vor[d] : null, neu: (d in neu) ? neu[d] : null })));
    for (const p of rplan) console.log(p.aktion.padEnd(13), p.datei, p.grund || '');
    const erzwingen = process.env.RUECKWEG_ERZWINGEN === '1';
    if (rplan.some(p => p.aktion === 'ABGELEHNT' || (p.aktion === 'DRIFT' && !erzwingen))) { console.error('ABBRUCH: fremde Änderung oder unerlaubter Pfad (RUECKWEG_ERZWINGEN=1 überschreibt sie bewusst)'); process.exit(5); }
    const spielen = sortiere(rplan.filter(p => p.aktion === 'zurueckspielen' || (p.aktion === 'DRIFT' && vor[p.datei] != null)).map(p => p.datei));
    const loeschen = sortiere(rplan.filter(p => p.aktion === 'loeschen' || (p.aktion === 'DRIFT' && vor[p.datei] == null)).map(p => p.datei)).reverse();
    console.log('RÜCKWEG: zurückspielen', spielen.join(', ') || '–', '| löschen', loeschen.join(', ') || '–');
    if (!live) { console.log('Trockenlauf — nichts geschrieben'); process.exit(0); }
    if (!spielen.length && !loeschen.length) { console.log('Rückweg: nichts zu tun'); process.exit(0); }
    await schreiben(vor, gruppen(spielen));
    for (const d of loeschen) { const r = (await gql(`mutation($id:ID!,$f:[String!]!){themeFilesDelete(themeId:$id,files:$f){deletedThemeFiles{filename} userErrors{filename message}}}`, { id: main.id, f: [d] })).themeFilesDelete; if (r.userErrors.length) console.error('Löschen', d, JSON.stringify(r.userErrors)); }
    const nach = await lesen([...spielen, ...loeschen]);
    const ab = [...spielen.filter(d => nach[d] !== vor[d]), ...loeschen.filter(d => d in nach)];
    if (ab.length) { console.error('RÜCKLESEN ABWEICHEND:', ab.join(', ')); process.exit(3); }
    console.log('Rückweg fertig, Rücklesen GLEICH'); process.exit(0);
  }
  const namen = Object.keys(neu);
  if (!namen.length) { console.error('neu/ ist leer'); process.exit(2); }
  const fj = namen.map(d => pruefeJson(d, neu[d])).filter(Boolean);
  if (fj.length) { console.error('JSON ungültig:', fj.join(' | ')); process.exit(2); }
  const fs2 = namen.map(d => pruefeSchema(d, neu[d])).filter(Boolean);
  if (fs2.length) { console.error('Schema ungültig:', fs2.join(' | ')); process.exit(2); }
  const lv = await lesen(namen.filter(d => true));
  const vorhanden = {}; // Dateien, die es live NICHT gibt, liefert die API gar nicht → null
  const plan = planen(namen.map(d => ({ datei: d, live: (d in lv) ? lv[d] : null, vor: (d in vor) ? vor[d] : null, neu: neu[d] })));
  for (const p of plan) console.log(p.aktion.padEnd(9), p.datei, p.grund || '', `(${neu[p.datei].length} Zeichen)`);
  if (plan.some(p => p.aktion === 'DRIFT' || p.aktion === 'ABGELEHNT')) { console.error('ABBRUCH: Drift oder unerlaubter Pfad'); process.exit(5); }
  if (!live) { console.log('Trockenlauf — nichts geschrieben'); process.exit(0); }
  const zu = plan.filter(p => p.aktion !== 'gleich').map(p => p.datei);
  if (!zu.length) { console.log('alles schon im Soll'); process.exit(0); }
  try {
    await schreiben(neu, gruppen(zu));
    const nach = await lesen(zu);
    const ab = zu.filter(d => nach[d] !== neu[d]);
    if (ab.length) throw new Error('Rücklesen abweichend: ' + ab.join(', '));
    console.log('geschrieben und zurückgelesen (GLEICH):', zu.join(', '));
  } catch (e) {
    console.error('FEHLER beim Schreiben:', String(e.message).slice(0, 300), '→ stelle den Stand aus vor/ wieder her');
    const rp = rueckwegPlan(Object.keys(vor), Object.keys(neu));
    try { await schreiben(vor, gruppen(rp.zurueckspielen.filter(d => zu.includes(d)))); for (const d of rp.loeschen) if (zu.includes(d)) await gql(`mutation($id:ID!,$f:[String!]!){themeFilesDelete(themeId:$id,files:$f){userErrors{message}}}`, { id: main.id, f: [d] }); console.error('Rückweg ausgeführt'); } catch (e2) { console.error('RÜCKWEG FEHLGESCHLAGEN:', String(e2.message).slice(0, 200)); process.exit(7); }
    process.exit(3);
  }
}
