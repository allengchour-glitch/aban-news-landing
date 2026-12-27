// Verhaltenstest Bildfrage (22.12.2026): die drei echten CJ-Importer LAUFEN mit dem echten lib/bild_frage.mjs gegen die Attrappe aus erotik_tor_test/ (kein Netz, eigener Arbeitsordner).
// Fünf Waren: Titel widerspricht dem Foto (zweiter Text passt) · bleibt falsch (nicht anlegen) · fremde Marke · getarnte Kamera · Modell unsicher (Tag). Danach dasselbe mit leerem Kontingent.
//   /opt/node22/bin/node automation/bild_frage_importer_test.mjs   (~10 s)
import fs from 'node:fs';
import { spawn } from 'node:child_process';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HIER = path.dirname(fileURLToPath(import.meta.url)), T = path.join(HIER, 'erotik_tor_test');
const W = (pid, productNameEn, categoryName) => ({ pid, productNameEn, categoryName, sellPrice: '8.90', description: 'Material: Polyester. Package includes 1 piece.' });
const F = (ware, auch, mehr = {}) => ({ ware, auch, gruppe: 'keine', laenge: '', aermel: '', muster: '', kapuze: '', rueschen: '', merkmale: ['klar zu sehen'], titel: '', passt_name: 'ja', teile: 1, marke: '', marke_ort: '', tarnung: 'nein', personen: 'nein', sicher: 'hoch', ...mehr });
const SZ = { seite: 1, einzel: [], liste: [W('B-NEU', 'Temperament Garment Solid Color', 'Lady Dresses'), W('B-FALSCH', 'Bedside Balcony Cover Soft', 'Cushion Covers'), W('B-MARKE', 'Matte Pencil Suit Four Pieces', 'Lipstick'),
  W('B-KAMERA', 'Metal Meeting Pen Gold Grey', 'Office Supplies'), W('B-UNSICHER', 'Creative Wooden Ornament Home', 'Figurines')],
titel: { 'Temperament Garment Solid Color': 'Sommerrock mit hohem Bund und Schlitz', 'Bedside Balcony Cover Soft': 'Weicher Kissenbezug für den Sessel', 'Matte Pencil Suit Four Pieces': 'Mattes Lippenstift-Set für jeden Tag', 'Metal Meeting Pen Gold Grey': 'Metallstift für Sitzungen', 'Creative Wooden Ornament Home': 'Holzfigur mit Tiermotiv' },
titel2: { 'Temperament Garment Solid Color': 'Kurzes Kleid mit hohem Bund' },
bild: { 'Temperament Garment Solid Color': F('Kleid', ['Minikleid'], { gruppe: 'Kleid', laenge: 'mini', aermel: 'ohne' }), 'Bedside Balcony Cover Soft': F('Sitzauflage', ['Fellauflage']), 'Matte Pencil Suit Four Pieces': F('Lipliner', ['Lippenkonturstift'], { marke: 'Too Faced', marke_ort: 'ware' }),
  'Metal Meeting Pen Gold Grey': F('Kugelschreiber', ['Stift'], { tarnung: 'kamera' }), 'Creative Wooden Ornament Home': F('Holzfigur', ['Dekofigur'], { sicher: 'mittel' }) } };
// ⚖️ 27.12.2026 Rechts- und Namens-Tor (lib/neuware_tore.mjs): zwei verbotene Waren (nicht anlegen, quittieren), ein englischer Name (zweiter Text), einer, der englisch bleibt (Marke name-pruefen), eine normale Ware
const RECHT = { seite: 1, einzel: [], liste: [W('R-LASER', 'Rechargeable Beam Zeiger Outdoor', 'Office Supplies'), W('R-HELM', 'City Riding Gear Safety', 'Cycling'), W('R-SILK', 'Square Neckwear Flower Pattern', 'Scarves'), W('R-SAMT', 'Soft Home Seat Pad Square', 'Cushion Covers'), W('R-OK', 'Creative Wooden Ornament Bird', 'Figurines')],
titel: { 'Rechargeable Beam Zeiger Outdoor': 'Laserpointer mit USB-Ladefunktion', 'City Riding Gear Safety': 'Velohelm für Erwachsene mit Visier', 'Square Neckwear Flower Pattern': 'Silk-Schal mit Blumenmuster', 'Soft Home Seat Pad Square': 'Velvet-Kissenbezug mit Quasten', 'Creative Wooden Ornament Bird': 'Holzfigur mit Vogel und Ast' },
titel2: { 'Square Neckwear Flower Pattern': 'Schal mit Blumenmuster' },
bild: { 'Rechargeable Beam Zeiger Outdoor': F('Laserpointer', ['Lichtzeiger']), 'City Riding Gear Safety': F('Velohelm', ['Fahrradhelm']), 'Square Neckwear Flower Pattern': F('Schal', ['Halstuch']), 'Soft Home Seat Pad Square': F('Kissenbezug', ['Kissenhülle']), 'Creative Wooden Ornament Bird': F('Holzfigur', ['Dekofigur']) } };
let fehler = 0;
function lauf(datei, env, sz) {
  const dir = fs.mkdtempSync(path.join(tmpdir(), 'bildimp-')); fs.mkdirSync(path.join(dir, 'dropship', '_cj_pages'), { recursive: true });
  const P = (n) => path.join(dir, n), lies = (n) => (fs.existsSync(P(n)) ? fs.readFileSync(P(n), 'utf8') : '');
  fs.writeFileSync(P('sz.json'), JSON.stringify(sz));
  return new Promise((res) => {
    const k = spawn(process.execPath, ['--import', path.join(T, 'register.mjs'), path.join(HIER, datei)], { cwd: dir, env: { PATH: process.env.PATH || '', HOME: dir, CJ_TOKEN: 'attrappe', SHOPIFY_CLIENT_ID: 'attrappe', SHOPIFY_CLIENT_SECRET: 'attrappe',
      GEMINI_API_KEY_TEXT: 'attrappe', PRUEF_BILDFRAGE: 'echt', BILD_FRAGE_ZUSTAND: P('zustand.json'), BILD_FRAGE_LEDGER: P('bild.tsv'), BILD_FRAGE_AUS_DATEI: P('aus.txt'), TEXT_KI_GEMINI_SPERRE: P('sperre.json'), BILD_FRAGE_OHNE_MAX: '1',
      PRUEF_SZENARIO: P('sz.json'), PRUEF_LOG: P('log.jsonl'), CJSLEEP: '0', GSLEEP: '0', ...env } });
    let aus = ''; k.stdout.on('data', d => { aus += d; }); k.stderr.on('data', d => { aus += d; });
    const uhr = setTimeout(() => k.kill('SIGKILL'), 90000);
    k.on('close', (code) => { clearTimeout(uhr); const r = { code, aus, log: lies('log.jsonl').split('\n').filter(Boolean).map(z => JSON.parse(z)), tsv: lies('bild.tsv'), ledger: lies('dropship/cj_niche_done.txt').split('\n').filter(Boolean) }; fs.rmSync(dir, { recursive: true, force: true }); res(r); });
  });
}
const IMP = [['cj_category_fill', { GRP: 'pruef', GROUPS_FILE: path.join(T, 'gruppen.json'), CAP: '10', MAXPAGE: '1' }], ['cj_trending_import', { CAP: '10', PAGES: '1', PSTART: '1' }], ['cj_sku_import', { ITEMS: SZ.liste.map(p => 'pid:' + p.pid).join(',') }]];
const angelegt = (r) => r.log.filter(x => x.name === 'productSet');
const melde = (name, v, r) => { fehler += v.length; console.log(`${name}: ${v.length ? v.join(' · ') + ' || ' + r.aus.trim().split('\n').slice(-3).join(' | ').slice(0, 300) : 'ok'}`); };
await Promise.all(IMP.map(async ([n, env]) => {
  const r = await lauf(n + '.mjs', env, SZ), v = [], a = angelegt(r), such = (t) => a.find(x => x.titel === t);
  if (a.length !== 2) v.push(`${a.length} statt 2 angelegt (${a.map(x => x.titel)})`);
  if (!such('Kurzes Kleid mit hohem Bund')?.tags?.includes('bild-geprueft')) v.push('zweiter Text nicht übernommen oder Tag bild-geprueft fehlt: ' + JSON.stringify(a.map(x => [x.titel, x.tags?.filter(y => /^bild/.test(y))])));
  if (!a.some(x => /^Holzfigur/.test(x.titel) && x.tags?.includes('bild-pruefen'))) v.push('unsicher: Tag bild-pruefen fehlt');
  for (const pid of ['B-FALSCH', 'B-MARKE', 'B-KAMERA']) { if (!r.ledger.includes('cj:' + pid)) v.push(pid + ' nicht quittiert'); if (!new RegExp(`\\t${n}\\t${pid}\\t(titel|sperre)\\t`).test(r.tsv)) v.push(pid + ' nicht gemeldet'); }
  if (r.log.some(x => x.art === 'text' && !x.foto)) v.push('Textprompt ohne Fotofakten');
  if (r.log.some(x => x.art === 'text' && /Matte|Metal/.test(x.en))) v.push('gesperrte Ware hat Text gekostet');
  melde(n, v, r);
  const l = await lauf(n + '.mjs', env, { ...SZ, bildStatus: 429 }), w = [], b = angelegt(l);
  if (b.length !== 1 || !b[0].tags?.includes('bild-ungeprueft')) w.push(`${b.length} angelegt, erwartet 1 mit bild-ungeprueft`);
  if (l.ledger.some(x => /B-(FALSCH|MARKE|KAMERA|UNSICHER)/.test(x))) w.push('vertagte Ware quittiert');
  if (l.log.filter(x => x.art === 'cj-detail').length > 1) w.push('CJ-Punkte ausgegeben, obwohl kein Bildurteil möglich war');
  if (l.log.filter(x => x.art === 'bildfrage').length > 3) w.push('leeres Kontingent weiter befragt');
  if (n !== 'cj_trending_import' && ![3, 4].includes(l.code)) w.push('Exit ' + l.code + ' statt Pause');
  melde(n + ' (Kontingent leer)', w, l);
  const q = await lauf(n + '.mjs', { ...env, ...(env.ITEMS ? { ITEMS: RECHT.liste.map(p => 'pid:' + p.pid).join(',') } : {}) }, RECHT), y = [], c = angelegt(q), da = (t) => c.find(z => z.titel === t);
  if (c.length !== 3) y.push(`${c.length} statt 3 angelegt (${c.map(z => z.titel)})`);
  for (const pid of ['R-LASER', 'R-HELM']) { if (!q.ledger.includes('cj:' + pid)) y.push(pid + ' nicht quittiert'); if (!q.aus.includes('skip(recht-tor) pid=' + pid)) y.push(pid + ' ohne Protokollzeile'); }
  if (!da('Schal mit Blumenmuster') || da('Schal mit Blumenmuster').tags.includes('name-pruefen')) y.push('englischer Name nicht durch den zweiten Text ersetzt');
  if (!da('Velvet-Kissenbezug mit Quasten')?.tags?.includes('name-pruefen')) y.push('bleibt englisch: Marke name-pruefen fehlt');
  if (!da('Holzfigur mit Vogel und Ast') || da('Holzfigur mit Vogel und Ast').tags.includes('name-pruefen')) y.push('normale Ware betroffen');
  melde(n + ' (Rechts- und Namens-Tor)', y, q);
  const o = await lauf(n + '.mjs', { ...env, BILD_FRAGE: '0' }, SZ), x = [];
  if (o.log.some(y => y.art === 'bildfrage') || angelegt(o).length !== 5) x.push('Schalter BILD_FRAGE=0 wirkt nicht: ' + angelegt(o).length);
  melde(n + ' (ausgeschaltet)', x, o);
}));
console.log(fehler ? `BILDFRAGE-IMPORTER: ${fehler} Fehler` : 'BILDFRAGE-IMPORTER: 12/12 ok'); process.exit(fehler ? 1 : 0);
