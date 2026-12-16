// cj_specs_backfill.mjs — Faktenblock «Produktdetails» fuer BESTANDS-Produkte aus CJ-Daten nachtragen (02.09.2026).
//
// Der Importer schreibt den Block seit 02.09. (cj_specs.mjs). Der Bestand (49'000) bekommt ihn NICHT
// flaechig — je Produkt kostet der CJ-Nachschlag 10–20 Punkte, das waeren Tage Budget. Nachgetragen
// wird nur, wo Menschen ankommen: die Handles in dropship/_cj_specs_prio.txt (Such-/Landeseiten aus
// ShopifyQL). Regeln: LIVE lesen, nur wenn noch KEINE Liste im Text steht, Block vor dem Ratgeber-/
// Trust-Kasten bzw. am Ende einfuegen, Antwort lesen, erst dann quittieren. DRY=1 zeigt nur.
// SKU-Formen (Lehren 20.–25.08., cj_kosten_backfill): CJ-<zahlen>/CJ-<UUID> → product/query?pid=;
// CJ-CJXX…/CJXX… (Varianten-SKU) → product/variant/query?productSku= liefert pid → product/query?pid=.
// CJ-Budget leer (16900500) → Lauf endet OHNE Quittung; «unklar» wird nie quittiert.
import fs from 'node:fs';
import { spawnSync } from 'node:child_process';
import { produktdetails, specZeilen, blockZeilen, upgradeErlaubt, zusammenfuehren, blockHtml } from './cj_specs.mjs';
import { takt as cjTakt } from './cj_takt.mjs';
import { gesperrt as werbetestGesperrt, HINWEIS as WERBETEST_HINWEIS } from './lib/werbetest_sperre.mjs';
import { reihenfolge, vornOffen } from './lib/specs_reihenfolge.mjs';
import { frNachziehen } from './lib/specs_fr.mjs';

const SHOP = 'au3j0y-hq.myshopify.com';
const TOK = (fs.existsSync('/tmp/cj_shop_token.txt') ? fs.readFileSync('/tmp/cj_shop_token.txt', 'utf8') : '').trim();
// 16.12.2026 (Elektronik-Specs): CJ_KONTO=2 liest das Zusatzkonto (/tmp/cj_konten_token.json['2'], 50k Punkte/Tag, product/query 1000/Tag) und taktet selbst
// (≥ 1,2 s je Aufruf) statt über cj_takt, das dem Hauptkonto gehört. CJ_CACHE=<ordner> legt jede CJ-Antwort je SKU ab und liest sie wieder (DRY-Lauf
// und Schreiblauf kosten so nur EINEN Aufruf je Produkt). LISTE=<datei> = Handles aus einer Datei (erste Spalte), sonst wie HANDLES.
// BERICHT=<datei.jsonl> = je geschriebenem Produkt eine Zeile {handle, vorher, nachher, fr}; SICHERUNG=<datei.jsonl> = descriptionHtml + FR-Text VOR dem Schreiben.
const KONTO2 = process.env.CJ_KONTO === '2';
const CJT = (() => { try { return KONTO2 ? JSON.parse(fs.readFileSync('/tmp/cj_konten_token.json', 'utf8'))['2'].accessToken : JSON.parse(fs.readFileSync('/tmp/cj_token.json', 'utf8')).accessToken; } catch { return ''; } })();
const CJ_CACHE = process.env.CJ_CACHE || '';
const BERICHT = process.env.BERICHT || '';
const SICHERUNG = process.env.SICHERUNG || '';
const FR_AN = process.env.FR !== '0';
let letzterCj = 0;
const PRIO = 'dropship/_cj_specs_prio.txt';
const LEDGER = 'dropship/_cj_specs_done.txt';
// 07.12.2026 (Auftrag uhren_datenblatt_tempo_entscheid): Handles in dropship/_cj_specs_vorn.txt (Erzeuger automation/uhren_specs_vorn.py: Uhren ohne Block, zuerst die mit Bestellung/Besuchen)
// kommen VOR der Prio-Liste dran — gleiche Slots (SPECS_ANTEIL_S unverändert), gleiche Punkte. VORN=0 schaltet es ab (alte Reihenfolge).
const VORN = 'dropship/_cj_specs_vorn.txt';
const VORN_AN = process.env.VORN !== '0';
// 16.12.2026 (Verkaufsklasse 16.12.b): dropship/_cj_specs_besucht.txt (Erzeuger automation/besucht_specs_vorn.py, täglich) = Produkt-Landeseiten der letzten 30 T ohne
// Block, nach Sitzungen — kommen VOR der Uhren-Vorrang-Liste (Rang 1 der Woche stand dort auf Zeile 1'708). BESUCHT=0 schaltet es ab.
const BESUCHT = 'dropship/_cj_specs_besucht.txt';
const BESUCHT_AN = process.env.BESUCHT !== '0';
const DRY = process.env.DRY === '1';
const LIMIT = parseInt(process.env.LIMIT || process.env.CAP || '40', 10);
// 05.12.2026 (Betreiber «cj details in unseren shop auch gleich oder besser»): HANDLES=a,b,c arbeitet genau diese Produkte ab (am Ledger und an der Prio-Liste
// vorbei, ohne «hat-liste»-Quittung); UPGRADE=1 ersetzt einen vorhandenen, von uns geschriebenen Block (class ls-produktdetails) durch den neuen, wenn dabei
// nichts verloren geht (cj_specs.upgradeErlaubt). Fremde Listen («<h4>Details</h4>», gmc-details, ls-feed-details) bleiben immer unangetastet.
const HANDLES = (process.env.LISTE && fs.existsSync(process.env.LISTE)
  ? fs.readFileSync(process.env.LISTE, 'utf8').split('\n').filter(l => l && !l.startsWith('#')).map(l => l.split('\t')[0].trim())
  : (process.env.HANDLES || '').split(',')).map(x => x.trim()).filter(Boolean);
const UPGRADE = process.env.UPGRADE === '1';
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function sgql(q, v) {
  for (let i = 0; i < 8; i++) {
    let j;
    try {
      const r = await fetch(`https://${SHOP}/admin/api/2026-01/graphql.json`, { method: 'POST',
        headers: { 'X-Shopify-Access-Token': TOK, 'Content-Type': 'application/json' }, body: JSON.stringify({ query: q, variables: v || {} }) });
      j = await r.json();
    } catch { await sleep(2000 * (i + 1)); continue; }
    if ((j.errors || []).some(e => /Throttled/i.test(e.message))) {
      const ts = j.extensions?.cost?.throttleStatus || {}; const need = Math.max(1, ((ts.requestedQueryCost || 100) - (ts.currentlyAvailable || 0)) / (ts.restoreRate || 100));
      await sleep(Math.min(30000, need * 1000 + 500)); continue;
    }
    if (j.errors) { console.log('  GQL-Fehler', JSON.stringify(j.errors).slice(0, 200)); return {}; }
    return j;
  }
  return {};
}
async function cj(pfad) {
  for (let v = 0; v < 8; v++) {
    let t;
    if (KONTO2) { const w = letzterCj + 1200 - Date.now(); if (w > 0) await sleep(w); letzterCj = Date.now(); }
    else await cjTakt();   // prozessuebergreifend 1 Anfrage/s (cj_takt)
    try { const r = await fetch('https://developers.cjdropshipping.com/api2.0/v1/' + pfad, { headers: { 'CJ-Access-Token': CJT }, signal: AbortSignal.timeout(45000) }); t = await r.text(); }
    catch { await sleep(Math.min(20000, 1500 * (v + 1))); continue; }
    let j; try { j = JSON.parse(t); } catch { await sleep(Math.min(20000, 1500 * (v + 1))); continue; }
    if (String(j.code) === '1600200' || /Too Many Requests/i.test(String(j.message || ''))) { await sleep(1500 + v * 700); continue; }
    return j;
  }
  return { result: false, gedrosselt: true };
}
function budgetLeer(j) { return String(j?.code) === '16900500' || /Insufficient API points/i.test(String(j?.message || '')); }

// → [feld, wert] aus automation/cj_sku.py (abfrage), oder null (keine CJ-Referenz / Python nicht erreichbar → wie bisher «unbekannte Form»).
function cjAbfrageGemeinsam(sku) {
  try {
    const r = spawnSync('python3', ['-c', 'import sys,json; sys.path.insert(0,"automation"); import cj_sku; print(json.dumps(cj_sku.abfrage(sys.argv[1])))', String(sku)], { encoding: 'utf8', timeout: 10000 });
    const j = JSON.parse((r.stdout || 'null').trim() || 'null');
    return Array.isArray(j) && j.length === 2 && ['pid', 'variantSku', 'productSku'].includes(j[0]) ? j : null;
  } catch { return null; }
}
async function cjProdukt(sku) {
  const datei = CJ_CACHE ? `${CJ_CACHE}/${String(sku).replace(/[^A-Za-z0-9._-]/g, '_')}.json` : '';
  if (datei && fs.existsSync(datei)) { try { return JSON.parse(fs.readFileSync(datei, 'utf8')); } catch {} }
  const j = await cjProduktRoh(sku);
  if (datei && j && j.result && j.data) { fs.mkdirSync(CJ_CACHE, { recursive: true }); fs.writeFileSync(datei, JSON.stringify(j)); }
  return j;
}
async function cjProduktRoh(sku) {
  const s = String(sku || '').trim();
  // Konto 2: eine Abfrage je Produkt über die gemeinsame Regel (product/query?variantSku=… liefert das Produkt direkt).
  if (KONTO2) { const q = cjAbfrageGemeinsam(s); if (q) return await cj(`product/query?${q[0]}=${encodeURIComponent(q[1])}`); }
  const mPid = s.match(/^CJ-(\d{10,}|[0-9A-F-]{36})$/i);
  if (mPid) return await cj(`product/query?pid=${mPid[1]}`);
  const mVar = s.match(/^(?:CJ-)?(CJ[A-Z]{2}[0-9A-Z]{6,})$/i);
  if (!mVar) {
    // 05.12.2026: SKU-Formen mit Optionsanhang («CJZBNSSY01993-Black», «CJYDQXHB00011-BROWN-39», ~3'500 Produkte) kannte nur die Python-Regel
    // cj_sku.abfrage (EINE Quelle, 20.10.2026) — dieser Nachtrag gab bei ihnen auf («keine-cj-sku»). Erst wenn die alten Regeln nichts treffen,
    // fragt er die gemeinsame Quelle; was die alten Regeln trafen, läuft unverändert weiter.
    const q = cjAbfrageGemeinsam(s);
    if (!q) return { result: false, unbekannteForm: true };
    return await cj(`product/query?${q[0]}=${encodeURIComponent(q[1])}`);
  }
  let j = await cj(`product/variant/query?productSku=${mVar[1]}`);
  if (budgetLeer(j)) return j;
  // Varianten-Anhaenge: «…01AZ» (zwei Ziffern + zwei Buchstaben, 22.08.) und «…0001» (vier Ziffern hinter
  // dem 7-stelligen Produktstamm, 25.08./02.09.) — beide auf den Produktstamm kuerzen.
  if (!j.result) { const stamm = mVar[1].match(/^(.*[0-9])\d{2}[A-Z]{2}$/i) || mVar[1].match(/^(CJ[A-Z]{2}\d{7})\d{4}$/i); if (stamm) { await sleep(1100); j = await cj(`product/variant/query?productSku=${stamm[1]}`); } }
  if (budgetLeer(j) || !j.result) return j;
  const pid = (Array.isArray(j.data) ? j.data[0] : j.data)?.pid;
  if (!pid) return { result: false };
  await sleep(1100);
  return await cj(`product/query?pid=${pid}`);
}

async function sichern(p) {
  if (!SICHERUNG || DRY) return;
  const t = await sgql(`query($id:ID!){ translatableResource(resourceId:$id){ translations(locale:"fr"){ key value } } }`, { id: p.id });
  const fr = (t.data?.translatableResource?.translations || []).find(x => x.key === 'body_html')?.value || null;
  fs.appendFileSync(SICHERUNG, JSON.stringify({ zeit: new Date().toISOString(), id: p.id, handle: p.handle, descriptionHtml: p.descriptionHtml, fr_body_html: fr }) + '\n');
}
// FR nachziehen (nur wenn die Seite eine FR-Übersetzung des Texts hat): neue Zeilen übersetzt in den FR-Block bzw. ganzer FR-Block; Digest des NEUEN DE-Texts.
async function frSchreiben(pid, alleZeilen, neueZeilen) {
  if (!FR_AN || DRY) return 'aus';
  const t = await sgql(`query($id:ID!){ translatableResource(resourceId:$id){ translatableContent{ key digest } translations(locale:"fr"){ key value } } }`, { id: pid });
  const r = t.data?.translatableResource; if (!r) return 'unklar';
  const fr = (r.translations || []).find(x => x.key === 'body_html'); if (!fr) return 'kein-fr';
  const dig = (r.translatableContent || []).find(x => x.key === 'body_html')?.digest; if (!dig) return 'kein-digest';
  const n = frNachziehen(fr.value, alleZeilen, neueZeilen); if (!n) return 'fr-unverändert';
  const m = await sgql(`mutation($id:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$id, translations:$t){ userErrors{ message } } }`,
    { id: pid, t: [{ locale: 'fr', key: 'body_html', value: n.html, translatableContentDigest: dig }] });
  if (m.data?.translationsRegister?.userErrors?.length || !m.data) return 'fr-fehler';
  const z = await sgql(`query($id:ID!){ translatableResource(resourceId:$id){ translations(locale:"fr"){ key value outdated } } }`, { id: pid });
  const b = (z.data?.translatableResource?.translations || []).find(x => x.key === 'body_html');
  return b && b.value === n.html && !b.outdated ? `fr+${n.neu}` : 'fr-nicht-bestätigt';
}
function bericht(h, vorher, nachher, fr) { if (BERICHT && !DRY) fs.appendFileSync(BERICHT, JSON.stringify({ handle: h, vorher, nachher, fr, zeit: new Date().toISOString() }) + '\n'); }

function einfuegen(html, block) {
  for (const marker of ['<div style="border-left:3px solid #d9e7d9', '<div style="background:#f7faf7', '<!--gdetails-->', '<p>👉 Passt dazu']) {
    const i = html.indexOf(marker); if (i >= 0) return html.slice(0, i) + block + '\n' + html.slice(i);
  }
  return html + '\n' + block;
}

async function main() {
  if (!TOK || !CJT) { console.log('PAUSE (Token fehlt)'); return; }
  if (!fs.existsSync(PRIO)) { console.log('FERTIG: keine Prioritätsliste'); return; }
  const done = new Set(fs.existsSync(LEDGER) ? fs.readFileSync(LEDGER, 'utf8').split('\n').map(l => l.split('\t')[0]).filter(Boolean) : []);
  const besuchtText = BESUCHT_AN && fs.existsSync(BESUCHT) ? fs.readFileSync(BESUCHT, 'utf8') : '';
  const vornText = (besuchtText ? besuchtText + '\n' : '') + (VORN_AN && fs.existsSync(VORN) ? fs.readFileSync(VORN, 'utf8') : '');
  const offen = reihenfolge({ vornText, prioText: fs.readFileSync(PRIO, 'utf8'), done });
  if (vornText && !HANDLES.length) console.log(`Reihenfolge: ${vornOffen(vornText, done)} Handles aus ${VORN} zuerst, danach die Prio-Liste (${offen.length} offen gesamt)`);
  // 13.10.2026 Werbetest A: beworbene Produkte bis Testende nicht schreiben (dropship/_werbetest_sperre.txt). KEINE Quittung —
  // sie bleiben in der Prio-Liste und kommen nach dem Ende der Sperre von selbst dran (Silberarmband stand auf Pos. 499).
  const handles = (HANDLES.length ? HANDLES : offen).filter(h => { if (!werbetestGesperrt(h)) return true; console.log(`  ${WERBETEST_HINWEIS} ${h}`); return false; });
  let n = 0, gesetzt = 0, leer = 0;
  for (const h of handles) {
    if (n >= LIMIT) break;
    const q = await sgql(`query($h:String!){ productByIdentifier(identifier:{handle:$h}){ id handle title status descriptionHtml variants(first:1){nodes{sku}} } }`, { h });
    const p = q.data?.productByIdentifier;
    if (!p) { console.log('  ? nicht gefunden', h); continue; }
    if (werbetestGesperrt(p.id)) { console.log(`  ${WERBETEST_HINWEIS} ${h}`); continue; }   // Handle geändert, ID gesperrt
    if (p.status !== 'ACTIVE') { if (!DRY) fs.appendFileSync(LEDGER, `${h}\tnicht-aktiv\n`); continue; }
    // Eine Liste, die NUR Versand-/Lieferzeilen traegt (alte ls-feed-details), ist fuer die Tabelle leer —
    // das Theme blendet Versandzeilen aus. Sie wird ersetzt; echte Listen bleiben unangetastet.
    const alt = (p.descriptionHtml || '').match(/<div class="(?:ls-produktdetails|ls-feed-details|gmc-details)">[\s\S]*?<\/div>/);
    const altKeys = alt ? [...alt[0].matchAll(/<strong>([^<]*?):?<\/strong>/g)].map(m => m[1].trim().replace(/:$/, '')) : [];
    const nurVersand = alt && altKeys.length > 0 && altKeys.every(k => /^(Versand|Lieferzeit|Lieferung)$/i.test(k));
    const hatListe = (alt && !nurVersand) || /<h4>Details<\/h4>/.test(p.descriptionHtml || '');
    const upgrade = !!(hatListe && UPGRADE && alt && !nurVersand && /^<div class="ls-produktdetails">/.test(alt[0]) && !/<h4>Details<\/h4>/.test(p.descriptionHtml || ''));
    if (hatListe && !upgrade) { if (HANDLES.length) console.log('  hat-liste (fremd oder ohne UPGRADE=1):', h); else if (!DRY) fs.appendFileSync(LEDGER, `${h}\that-liste\n`); continue; }
    const sku = p.variants.nodes[0]?.sku; n++;
    let j = await cjProdukt(sku); await sleep(1100);
    // ⚠️ 04.09.2026: 16900500 kommt AUCH bei leerem Eimer, nicht nur am Tagesende (Lehre
    // 03.09.). Gemessen: dieser Lauf brach nach EINEM Produkt ab, waehrend CJ 655 Punkte
    // meldete. Der Eimer fuellt mit ~2,75 Punkten/s nach — also warten und nachfassen;
    // erst fuenf erfolglose Wartezyklen sind das Tagesende.
    for (let w = 0; w < 5 && budgetLeer(j); w++) {
      console.log(`  Eimer leer — warte 40 s (${w + 1}/5)`);
      await sleep(40000);
      j = await cjProdukt(sku); await sleep(1100);
    }
    if (budgetLeer(j)) { console.log('CJ-Tagesbudget erschöpft — Pause'); break; }
    // 05.12.2026: CJ 1602002 «removed from shelves» ist das Urteil der Auslistungs-Wächter (automation/cj_ausgelistet_sichtbar.py): DRAFT + Tags (tagsAdd, nie tags: ersetzen).
    // Der Nachtrag fragt CJ ohnehin je Produkt; ohne diese Regel meldete er «unklar» OHNE Quittung und stolperte bei jedem Lauf über dieselben Produkte am Kopf der Schlange
    // (die ersten zwei offenen Einträge der Prio-Liste waren beide bei CJ weg und im Shop aktiv — die Wächter prüfen rollierend nur ~5'300 von 55'662 in 30 Tagen).
    if (String(j?.code) === '1602002') {
      const heuteU = new Date().toISOString().slice(0, 10);
      console.log(`  ⛔ bei CJ ausgelistet (1602002): ${h}${DRY ? ' [DRY: nichts geschrieben]' : ' → DRAFT + cj-entfernt'}`);
      if (!DRY) {
        const a = await sgql(`mutation($i:ProductInput!){ productUpdate(input:$i){ product{ status } userErrors{ message } } }`, { i: { id: p.id, status: 'DRAFT' } });
        const b2 = await sgql(`mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id,tags:$t){ userErrors{ message } } }`, { id: p.id, t: ['cj-entfernt', `cj-entfernt-${heuteU}`] });
        if (a.data?.productUpdate?.product?.status === 'DRAFT' && !a.data.productUpdate.userErrors?.length && !b2.data?.tagsAdd?.userErrors?.length) fs.appendFileSync(LEDGER, `${h}\tcj-entfernt\n`);
        else console.log('  ⛔ Entwurf/Tags nicht bestätigt — keine Quittung', h, JSON.stringify([a.data?.productUpdate?.userErrors, b2.data?.tagsAdd?.userErrors]));
      }
      continue;
    }
    if (j?.unbekannteForm) { console.log('  keine CJ-SKU', h, sku); if (!DRY) fs.appendFileSync(LEDGER, `${h}\tkeine-cj-sku\n`); continue; }
    if (!j || !j.result || !j.data) { console.log('  unklar', h, String(j?.message || '').slice(0, 60)); continue; }   // keine Quittung
    const block = produktdetails(j.data, p.title);
    if (!block) { leer++; console.log('  keine belegten Fakten', h); if (!DRY && !upgrade) fs.appendFileSync(LEDGER, `${h}\tkeine-fakten\n`); continue; }
    const zeilen = (block.match(/<li>/g) || []).length;
    if (upgrade) {
      const alte = blockZeilen(alt[0]), neue = zusammenfuehren(blockZeilen(alt[0]), specZeilen(j.data, p.title));
      const u = upgradeErlaubt(alte, neue);
      if (!u.ok) { console.log(`  ⏭ ${h}: ${u.grund}`); continue; }   // keine Quittung: ein spaeterer Lauf darf es erneut versuchen
      if (DRY) { console.log(`  [DRY] UPGRADE ${h}: ${alte.length} → ${neue.length} Zeilen: ${neue.map(r => r.join(': ')).join(' · ').slice(0, 220)}`); gesetzt++; continue; }
      const qU = await sgql(`query($id:ID!){ product(id:$id){ descriptionHtml } }`, { id: p.id });
      const liveU = qU.data?.product?.descriptionHtml; if (!liveU) continue;
      const mLive = liveU.match(/<div class="ls-produktdetails">[\s\S]*?<\/div>/);
      if (!mLive) { console.log('  ⏭ Block live nicht mehr da', h); continue; }
      const u2 = upgradeErlaubt(blockZeilen(mLive[0]), neue);   // zwischen Lesen und Schreiben kann ein anderer Schreiber den Block geaendert haben
      if (u2.ok && JSON.stringify(blockZeilen(mLive[0])) !== JSON.stringify(alte)) { console.log('  ⏭ Block live inzwischen anders — nicht angefasst', h); continue; }
      if (!u2.ok) { console.log(`  ⏭ ${h} (live): ${u2.grund}`); continue; }
      await sichern({ ...p, descriptionHtml: liveU });
      const mU = await sgql(`mutation($i:ProductInput!){ productUpdate(input:$i){ product{ descriptionHtml } userErrors{ message } } }`, { i: { id: p.id, descriptionHtml: liveU.replace(mLive[0], () => blockHtml(neue)) } });
      const puU = mU.data?.productUpdate;
      if (!puU || puU.userErrors?.length || !(puU.product?.descriptionHtml || '').includes(`${neue[0][0]}:</strong>`)) { console.log('  ⛔ Upgrade nicht geschrieben', h, JSON.stringify(puU?.userErrors || '')); continue; }
      const nv = v => String(v).toLowerCase().replace(/\s+/g, '');
      const frU = await frSchreiben(p.id, neue, neue.filter(([k, v]) => !alte.some(([ak, av]) => ak === k && nv(av) === nv(v))));
      fs.appendFileSync(LEDGER, `${h}\tupgrade-${alte.length}-${neue.length}\n`); gesetzt++; bericht(h, alte.length, neue.length, frU); console.log(`  ✔ UPGRADE ${h} (${alte.length} → ${neue.length} Zeilen) ${frU}`);
      continue;
    }
    if (DRY) { console.log(`  [DRY] ${h} → ${zeilen} Zeilen: ${block.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 160)}`); gesetzt++; continue; }
    // LIVE erneut lesen (paralleler Schreiber), dann sofort schreiben
    const q2 = await sgql(`query($id:ID!){ product(id:$id){ descriptionHtml } }`, { id: p.id });
    let live = q2.data?.product?.descriptionHtml; if (!live) continue;
    const altLive = live.match(/<div class="(?:ls-produktdetails|ls-feed-details|gmc-details)">[\s\S]*?<\/div>/);
    if (altLive) { const ks = [...altLive[0].matchAll(/<strong>([^<]*?):?<\/strong>/g)].map(m => m[1].trim().replace(/:$/, '')); if (ks.length && ks.every(k => /^(Versand|Lieferzeit|Lieferung)$/i.test(k))) live = live.replace(altLive[0], ''); else continue; }
    await sichern({ ...p, descriptionHtml: live });
    const neu = einfuegen(live, block);
    const m = await sgql(`mutation($i:ProductInput!){ productUpdate(input:$i){ product{ descriptionHtml } userErrors{ message } } }`, { i: { id: p.id, descriptionHtml: neu } });
    const pu = m.data?.productUpdate;
    if (!pu || pu.userErrors?.length || !/class="ls-produktdetails"/.test(pu.product?.descriptionHtml || '')) { console.log('  ⛔ nicht geschrieben', h, JSON.stringify(pu?.userErrors || '')); continue; }
    const zl = specZeilen(j.data, p.title); const frN = await frSchreiben(p.id, zl, zl);
    fs.appendFileSync(LEDGER, `${h}\tgesetzt-${zeilen}\n`); gesetzt++; bericht(h, 0, zeilen, frN); console.log(`  ✔ ${h} (${zeilen} Zeilen) ${frN}`);
  }
  console.log(`${DRY ? '[DRY] ' : ''}geprüft ${n} · gesetzt ${gesetzt} · ohne Fakten ${leer}`);
  if (!handles.length) console.log('FERTIG: Prioritätsliste abgearbeitet');
}
main().catch(e => { console.error(e); process.exit(1); });
