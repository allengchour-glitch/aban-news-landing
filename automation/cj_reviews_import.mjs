#!/usr/bin/env node
/* LuxeStyle — cj_reviews_import.mjs  (ECHTE Käufer-Reviews von CJ → Judge.me)
 *
 * Importiert ECHTE Kundenbewertungen des EXAKT selben Produkts von der CJ-Quelle (CJ `productComments`)
 * nach Judge.me. KEINE erfundenen Reviews — der Inhalt kommt 1:1 von echten CJ-Käufern.
 *
 * Pipeline pro Produkt:
 *   Shopify-Produkt (tag:cj-real) → erste Varianten-SKU (`CJ-<sku>`) → CJ `product/query?variantSku` → pid
 *   → CJ `product/productComments?pid&score>=MIN` → TOR: vorhandene Judge.me-Bewertungen DIESES Produkts lesen
 *   → (optional Gemini-DE-Übersetzung) → Doppel überspringen (lib/review_doppel.mjs) → POST Judge.me /reviews
 *
 * No-op-safe: ohne CJ-/Judge.me-/Shopify-Creds passiert nichts (Exit 0). Idempotent über Ledger.
 * ENV: CJ_EMAIL, CJ_API_KEY · JUDGEME_PRIVATE_TOKEN [, JUDGEME_SHOP_DOMAIN] · SHOPIFY_CLIENT_ID/SECRET (o. ADMIN_TOKEN), SHOPIFY_SHOP
 *      [GEMINI_API_KEY → DE-Übersetzung] · [QUERY="tag:cj-real"] · [ONLY=handle,handle] · [LIMIT=25] · [PER=6]
 *      [MIN_SCORE=1] · [DRY_RUN=1]
 */
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { nachlauf } from './eimer_etikette.mjs';
import { pidSpeicher } from './lib/cj_pid.mjs';
import { laufSperre, torEntscheid, sterne, AEHNLICH } from './lib/review_doppel.mjs';   // 14.10.2026: Tor + Lauf-Sperre

// STOPP-Schalter (12.10.2026, Gegenprobe wf_52c03c1d): Die Importe erschienen als Shop-Bewertungen mit Platzhalter-
// Name «Käufer:in beim Lieferanten» und Platzhalter-Mail; Lieferanten-Kommentare sind keine Kundenbewertungen des Shops.
// Solange die Datei existiert, schreibt dieses Skript NICHTS nach Judge.me. Aufheben = Betreiber-Entscheid.
const STOPP = fileURLToPath(new URL('../dropship/_bewertungen_stopp.txt', import.meta.url));
if (fs.existsSync(STOPP)) {
  console.log('STOPP: dropship/_bewertungen_stopp.txt vorhanden — kein Judge.me-Schreiben (Betreiber-Entscheid offen)');
  process.exit(0);
}

const CJ_EMAIL = (process.env.CJ_EMAIL || '').trim();
const CJ_API_KEY = (process.env.CJ_API_KEY || '').trim();
const JM_TOKEN = (process.env.JUDGEME_PRIVATE_TOKEN || '').trim();
const JM_DOMAIN = (process.env.JUDGEME_SHOP_DOMAIN || 'au3j0y-hq.myshopify.com').trim();
const GKEY = (process.env.GEMINI_API_KEY || '').trim();
const ADMIN_TOKEN = (process.env.SHOPIFY_ADMIN_TOKEN || '').trim();
const CID = (process.env.SHOPIFY_CLIENT_ID || '').trim();
const CSEC = (process.env.SHOPIFY_CLIENT_SECRET || '').trim();
let SHOP = (process.env.SHOPIFY_SHOP || '').replace(/^https?:\/\//, '').replace(/\/.*$/, '').trim();
if (!/myshopify\.com$/.test(SHOP)) SHOP = 'au3j0y-hq.myshopify.com';

const QUERY = process.env.QUERY || 'tag:cj-real';
const ONLY = (process.env.ONLY || '').split(',').map(s => s.trim()).filter(Boolean);
const LIMIT = Math.max(1, parseInt(process.env.LIMIT || '25', 10) || 25);
const CJ_SLEEP = Math.max(200, parseInt(process.env.CJ_SLEEP || '1100', 10) || 1100);
const PER = Math.max(1, parseInt(process.env.PER || '6', 10) || 6);
// ⚠️ 23.08.2026 — VORGABE VON 4 AUF 1 GESENKT. Der Filter «nur ≥4★» hat aus echten
// Kommentaren eine ROSINENAUSWAHL gemacht: 199 bewertete Produkte, davon 127 mit
// glatten 5,0 und exakt EINES unter 4 Sternen. Ein solches Bild entsteht nicht durch
// zufriedene Kundschaft, sondern durch die Vorauswahl — und die «Über uns»-Seite
// behauptete daneben «alle Reviews sind echte Kunden». Echt waren sie; vollständig
// nicht. Nach Schweizer UWG (Art. 3) ist das selektive Zeigen nur guter Bewertungen
// eine irrefuehrende Angabe, auch wenn jede einzelne stimmt.
// Kommentare unter 1 Stern gibt es nicht; 1 heisst also: ALLE nehmen.
const MIN_SCORE = Math.max(1, Math.min(5, parseInt(process.env.MIN_SCORE || '1', 10) || 1));
const DRY = process.env.DRY_RUN === '1';
// 24.09.2026 NACHHOLEN=1: Der Tagesstarter lief mit MIN_SCORE=4 und quittierte ganze Produkte — die schlechteren Kommentare
// kamen nie nach (10'976 Bewertungen, nur 38 unter 4★). Dieser Modus holt fuer die Produkte aus
// dropship/_bewertungen_nachholen.txt (bewertungen_nachholen_liste.py: Bewertungen vorhanden, KEINE unter 4★) genau die
// CJ-Kommentare mit hoechstens MAX_SCORE (Vorgabe 3) Sternen. Eigenes Ledger, der Haupt-Ledger bleibt unberuehrt.
const NACHHOLEN = process.env.NACHHOLEN === '1';
const MAX_SCORE = Math.max(1, Math.min(5, parseInt(process.env.MAX_SCORE || (NACHHOLEN ? '3' : '5'), 10) || 5));

const CJ_BASE = 'https://developers.cjdropshipping.com/api2.0/v1';
const SHOP_API = '2026-01';
const JM_API = 'https://judge.me/api/v1/reviews';
const TOKEN_FILE = '/tmp/cj_token.json';
const LEDGER = process.env.NACHHOLEN === '1' ? 'dropship/cj_reviews_nachgeholt.txt' : 'dropship/cj_reviews_done.txt';
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

// ── Guards (No-op statt Fehler) ──
if (!CJ_EMAIL || !CJ_API_KEY) { console.log('Keine CJ-Creds (CJ_EMAIL/CJ_API_KEY) → No-op.'); process.exit(0); }
if (!JM_TOKEN) { console.log('Kein JUDGEME_PRIVATE_TOKEN → No-op.'); process.exit(0); }
if (!ADMIN_TOKEN && !(CID && CSEC)) { console.log('Keine Shopify-Creds → No-op.'); process.exit(0); }

// ── Lauf-Sperre (14.10.2026) ──
// GEMESSEN 14.10. (judgeme_doppel_wache.py): 296 doppelt gepostete Bewertungen auf 67 Produkten, auf den 59 aktiven davon
// 277 von 591 Kopien (47 %). Eine Ursache: zwei Instanzen lasen dasselbe Ledger, wählten dieselben Produkte und posteten
// dieselben Kommentare — das Tor unten sieht die Bewertung der anderen Instanz nicht, solange beide gleichzeitig lesen.
// Darum EIN Lauf zur Zeit (beide Modi, NACHHOLEN überlappt mit MIN_SCORE=1). Verwaiste Sperre (Besitzer tot oder PID nach
// dem Container-Neustart neu vergeben) wird entfernt. DRY schreibt nichts nach Judge.me → braucht keine Sperre.
const SPERRE = '/tmp/cj_reviews_import.lock';
if (!DRY) {
  const sp = laufSperre(SPERRE, { skript: 'cj_reviews_import.mjs' });
  if (!sp.ok) { console.log(`PAUSE: ${sp.grund}${sp.pid ? ` (PID ${sp.pid})` : ''} — dieser Lauf schreibt nichts nach Judge.me.`); process.exit(0); }
  process.on('exit', sp.freigeben);
  // Ohne Handler endet node bei SIGTERM/SIGHUP ohne «exit»-Ereignis → die Sperre bliebe liegen (die nächste Instanz räumte
  // sie zwar als verwaist ab, aber erst nach der Prozessprüfung).
  for (const [sig, nr] of [['SIGINT', 2], ['SIGTERM', 15], ['SIGHUP', 1]]) process.on(sig, () => process.exit(128 + nr));
}

// ── Shopify ──
// ⚠️ Eine Drosselung ist kein Katalog-Ende (28.08.2026). Ohne Wiederholung reichte EINE
// «Throttled»-Antwort beim Durchblättern: `data` fehlt, die Auswahlschleife bricht ab, und der
// Lauf meldete «0 Produkte zu prüfen. Nichts zu tun.» — obwohl 45'000 Produkte offen sind.
// Genau so blieb der Bewertungs-Import wochenlang stehen. Shopify füllt mit 100 Punkten/s auf;
// gewartet wird die Differenz, statt aufzugeben. Dieselbe Lehre wie beim Kosten-Backfill.
async function sgql(tok, q, v) {
  for (let versuch = 0; versuch < 8; versuch++) {
    let j;
    try {
      const r = await fetch(`https://${SHOP}/admin/api/${SHOP_API}/graphql.json`, { method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': tok }, body: JSON.stringify({ query: q, variables: v }) });
      j = await r.json();
    } catch { await sleep(2000); continue; }
    const gedrosselt = (j?.errors || []).some(e => e?.extensions?.code === 'THROTTLED');
    if (!gedrosselt) { await nachlauf(j); return j; }   // 22.09.: Eimer-Boden (eimer_etikette.mjs)
    const kosten = j?.extensions?.cost || {};
    const ts = kosten.throttleStatus || {};
    const fehlt = (kosten.requestedQueryCost || 100) - (ts.currentlyAvailable || 0);
    await sleep(Math.min(20000, Math.max(2000, (fehlt / (ts.restoreRate || 100)) * 1000 + 1000)));
  }
  return {};
}
async function sWorks(t) { try { const r = await sgql(t, '{shop{name}}'); return !!r?.data?.shop?.name; } catch { return false; } }
async function sCC() { const r = await fetch(`https://${SHOP}/admin/oauth/access_token`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ client_id: CID, client_secret: CSEC, grant_type: 'client_credentials' }) }); const j = await r.json().catch(() => ({})); return j.access_token || null; }
async function sToken() { if (ADMIN_TOKEN && await sWorks(ADMIN_TOKEN)) return ADMIN_TOKEN; if (CID && CSEC) { const t = await sCC(); if (t && await sWorks(t)) return t; } return null; }

// ── CJ ──
async function cjToken() {
  try { if (fs.existsSync(TOKEN_FILE)) { const t = JSON.parse(fs.readFileSync(TOKEN_FILE, 'utf8')); if (t.exp > Date.now() + 60000) return t.accessToken; } } catch {}
  // Feldname des Schluessels: CJ nimmt 'password' (andere Session, 07.09. auf main verifiziert);
  // 'apiKey' bleibt als Rueckfall. Dieser Zweig laeuft nur, wenn /tmp/cj_token.json fehlt/abgelaufen ist —
  // getAccessToken ist auf 1x/300 s gedeckelt und macht die Token der Runner ungueltig, also nie zum Testen rufen.
  let j = {};
  for (const feld of ['password', 'apiKey']) {
    const r = await fetch(`${CJ_BASE}/authentication/getAccessToken`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email: CJ_EMAIL, [feld]: CJ_API_KEY }) });
    j = await r.json().catch(() => ({}));
    if (j.result && j?.data?.accessToken) break;
  }
  if (!j.result || !j?.data?.accessToken) {
    console.log('⚠️  CJ-Auth fehlgeschlagen → No-op. Meldung: ' + (j.message || JSON.stringify(j).slice(0, 160)));
    console.log('    → CJ_API_KEY im CJ-Dashboard (My CJ → Authorization → API) neu generieren & GitHub-Secret aktualisieren.');
    return null;
  }
  try { fs.writeFileSync(TOKEN_FILE, JSON.stringify({ accessToken: j.data.accessToken, exp: Date.now() + 14 * 864e5 })); } catch {}
  return j.data.accessToken;
}
// ── pid-Zwischenspeicher ──────────────────────────────────────────────────────────────
// Ein SKU→pid-Nachschlag kostet 10 CJ-Punkte, der Kommentar-Abruf danach nichts. Ohne
// Zwischenspeicher zahlt jeder Lauf denselben Nachschlag erneut — bei ~110'000 Punkten
// Tagesverbrauch ist das der Grund, warum der Import nie über eine Handvoll Produkte kam.
// Einmal aufgelöste pids gelten dauerhaft; sie ändern sich beim Lieferanten nicht.
let punkteLeer = false;
const PID_CACHE = 'dropship/_cj_pid_cache.json';
let pidCache = {};
// 27.12.2026: dazu die BELEGTEN Nummern aus cj_pid_aufloesen.py (Endung + dieselbe Entstehungsminute wie eine bekannte Variante) — gratis statt 10 Punkte.
// Bewusst OHNE die nur abgeleiteten (~99 %): eine falsche Nummer hiesse fremde Bewertungen am Produkt.
pidCache = pidSpeicher();
function pidMerken(sku, pid) {
  if (!sku || !pid || pidCache[sku] === pid) return;
  pidCache[sku] = pid;
  try { fs.writeFileSync(PID_CACHE, JSON.stringify(pidCache, null, 0)); } catch {}
}

import { takt as cjTakt, taktGratis, frei as cjFrei } from './cj_takt.mjs';   // EIN Takt fuer alle CJ-Verbraucher (21.09.); Kommentare kosten 0 Punkte → Gratis-Eingang (27.12.)
async function cjGet(tok, path, params) {
  const qs = new URLSearchParams(params).toString();
  let j = {};
  // ⚠️ CJs QPS-Drosselung (1600200) ist GÜLTIGES JSON und kein Fehlschlag — mit vier
  // laufenden Grind-Runnern verliert dieser Import das 1-Anfrage/Sekunde-Rennen fast immer.
  // Ohne Warten galt jede gedrosselte Antwort als «keine pid» (Geschwister der
  // Fulfill-Engine-Lehre vom 22.08.). Aussitzen, nicht aufgeben.
  for (let v = 0; v < 8; v++) {
    await (/productComments/.test(path) ? taktGratis() : cjTakt());   // prozessuebergreifend 1 Anfrage/s
    const r = await fetch(`${CJ_BASE}${path}?${qs}`, { headers: { 'CJ-Access-Token': tok } });
    j = await r.json().catch(() => ({}));
    await cjFrei();
    if (j?.code !== 1600200 && !/Too Many Requests/i.test(j?.message || '')) break;
    await new Promise(res => setTimeout(res, 1500 + v * 500));
  }
  // ⚠️ FRÜHER: process.exit(0) bei 16900500 — der ganze Lauf endete. Das war zu grob
  // (28.08.2026): Gemessen meldet `product/query` «Insufficient API points, Remaining: 0»,
  // während `productComments` im SELBEN Moment Code 200 mit Kommentaren liefert. Der
  // Kommentar-Abruf kostet also nichts; nur der pid-Nachschlag kostet 10 Punkte. Ein Abbruch
  // riss damit die kostenlose Arbeit mit in den Abgrund.
  if (j?.code === 16900500) {
    if (!punkteLeer) console.log('CJ-Punkte für pid-Nachschläge aufgebraucht — es geht nur noch mit zwischengespeicherten pids weiter.');
    punkteLeer = true;
  }
  return j;
}

// ── Gemini DE-Übersetzung (optional, Batch je Produkt) ──
async function translateDE(texts) {
  if (!GKEY || !texts.length) return texts;
  const prompt = `Übersetze diese Produktbewertungen in natürliches, flüssiges Deutsch (Du-Form, kurz, authentisch). `
    + `Gib AUSSCHLIESSLICH ein JSON-Array von Strings in exakt gleicher Reihenfolge zurück, nichts anderes.\n`
    + JSON.stringify(texts);
  try {
    const url = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=${encodeURIComponent(GKEY)}`;
    const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ contents: [{ parts: [{ text: prompt }] }], generationConfig: { temperature: 0.3 } }) });
    const j = await r.json().catch(() => ({}));
    let t = (j?.candidates?.[0]?.content?.parts || []).map(p => p.text || '').join('');
    t = t.replace(/^```(json)?/i, '').replace(/```$/, '').trim();
    const arr = JSON.parse(t);
    // 24.09.2026: Schweizer Schreibweise — Gemini schreibt «Größe»; im ganzen Shop gilt ss (Hausregel, 0 ß).
    if (Array.isArray(arr) && arr.length === texts.length) return arr.map((s, i) => ((s && String(s).trim()) || texts[i]).replace(/ß/g, 'ss'));
  } catch (e) { console.error('  Übersetzung fehlgeschlagen, nutze Original:', e.message); }
  return texts;
}

// ── Judge.me POST ──
async function jmPost(pid, r) {
  const body = { shop_domain: JM_DOMAIN, platform: 'shopify', id: pid,
    // 24.09.2026: Ersatzname war «Verifizierter Käufer» — falsch: diese Person hat NICHT bei uns gekauft, und Judge.me
    // zeigt keinen Herkunftshinweis. Die Startseite strich «verifizierte Bewertungen» schon am 15.09. aus demselben Grund.
    name: r.name || 'Käufer:in beim Lieferanten',
    // ⚠️ 04.09.2026: Hier stand `cj-import+<zufall>@luxestyle.ch` — eine ERFUNDENE Adresse
    // je Bewertung. Judge.me spiegelt seine Rezensenten nach Klaviyo, und Klaviyo rechnet
    // nach PROFILEN ab: gemessen tragen 1'482 von 1'724 Bewertungen (86 %) so eine Adresse,
    // also 1'482 Karteileichen auf unserer eigenen Domain. Ein Versand dorthin prallt gegen
    // den eigenen Mailserver und beschaedigt die Absenderreputation; mehrere stehen in
    // Klaviyo bereits auf USER_SUPPRESSED.
    // EINE technische Adresse statt tausend: Die Bewertungen sind echte CJ-Kundenstimmen,
    // die Adresse war in beiden Faellen ein Platzhalter — ein einziger ist nicht weniger
    // ehrlich als tausend zufaellige, kostet aber ein Profil statt tausend.
    email: r.email || 'cj-import@luxestyle.ch',
    rating: Math.max(1, Math.min(5, Number(r.rating) || 5)), title: r.title || '', body: r.body || '', api_token: JM_TOKEN };
  if (r.created_at) body.created_at = r.created_at;
  if (Array.isArray(r.picture_urls) && r.picture_urls.length) body.picture_urls = r.picture_urls.slice(0, 3);
  const res = await fetch(JM_API, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  return { ok: res.ok, status: res.status, text: (await res.text()).slice(0, 160) };
}

// ── Judge.me LESEN für das Tor (14.10.2026) ──
// Bisher fragte das Skript nur sein Ledger, nie Judge.me — ein verlorenes Ledger (Snapshot-Rewind) oder eine zweite Instanz
// postete dieselben Kommentare neu übersetzt noch einmal (296 Doppel auf 67 Produkten, gemessen 14.10.). Jetzt: vor dem
// Posten ALLE vorhandenen Bewertungen DIESES Produkts lesen (auch ausgeblendete). GEMESSEN 14.10. (nur GET): /products/-1
// kennt auch Produkte ohne Bewertung (neuestes Produkt 16638642618759 → product.id, 0 Bewertungen); eine unbekannte ID gibt
// 404. /reviews?product_id liefert genau die Bewertungen des Produkts inkl. curated=spam (Hunde-Winterjacke: 30 = 24 + 6
// ausgeblendet, wie im Voll-Dump). Jede Unsicherheit (Netz, 404, fremde Bewertung in der Antwort, > 100 Seiten) heisst
// «nicht lesbar» → für dieses Produkt NICHTS posten und NICHT quittieren (der nächste Lauf versucht es erneut).
// Der Token steht in der URL — nie die URL ausgeben.
const JM_BASE = 'https://judge.me/api/v1';
async function jmGet(path, params) {
  const qs = new URLSearchParams({ ...params, shop_domain: JM_DOMAIN, api_token: JM_TOKEN }).toString();
  let status = 0;
  for (let v = 0; v < 4; v++) {
    try {
      const r = await fetch(`${JM_BASE}${path}?${qs}`, { headers: { 'User-Agent': 'luxestyle-reviews-tor/1.0' }, signal: AbortSignal.timeout(60000) });
      status = r.status;
      if (r.ok) return { status, json: await r.json() };
      if ([401, 403, 404].includes(r.status)) return { status, json: null };   // Antwort, kein Aussetzer — Wiederholen hilft nicht
    } catch { status = 0; }
    await sleep(3000 * (v + 1));                                                 // 429/5xx/Netz: warten, erneut
  }
  return { status, json: null };
}
async function jmVorhandene(shopifyId) {
  const p = await jmGet('/products/-1', { external_id: shopifyId });
  const prod = p.json?.product;
  if (!prod?.id) return { ok: false, grund: p.status === 404 ? 'Judge.me kennt das Produkt nicht' : `Produkt nicht lesbar (HTTP ${p.status || 'Netz'})` };
  if (String(prod.external_id) !== String(shopifyId)) return { ok: false, grund: `Judge.me lieferte fremdes Produkt ${prod.external_id}` };
  const liste = [];
  for (let page = 1; page <= 100; page++) {                    // die API klemmt page bei 100 (judgeme_doppel_wache.py)
    const r = await jmGet('/reviews', { product_id: prod.id, per_page: 100, page });
    const rs = r.json?.reviews;
    if (!Array.isArray(rs)) return { ok: false, grund: `Bewertungen nicht lesbar (Seite ${page}, HTTP ${r.status || 'Netz'})` };
    if (rs.some(x => String(x.product_external_id) !== String(shopifyId))) return { ok: false, grund: 'Antwort enthält Bewertungen anderer Produkte (Filter unwirksam)' };
    liste.push(...rs);
    if (rs.length < 100) return { ok: true, liste };
  }
  return { ok: false, grund: 'über 10\'000 Bewertungen — nicht vollständig lesbar' };
}

const numId = (gid) => String(gid).split('/').pop();
// NACHHOLEN quittiert zusätzlich den Handle («h:…»): bewertungen_nachholen.sh führt seine Liste nach Handles und fand
// die Zahlen-IDs nie — jedes Paket nach dem ersten meldete «Nichts zu tun» (24.09.). Eine «h:»-Zeile ist nie eine Zahl-ID.
let _quittiert = 0;
const quittiere = (pidNum, handle) => { fs.appendFileSync(LEDGER, pidNum + '\n' + (NACHHOLEN && handle ? `h:${handle}\n` : '')); _quittiert++; };
const done = new Set(fs.existsSync(LEDGER) ? fs.readFileSync(LEDGER, 'utf8').split('\n').map(s => s.trim()).filter(Boolean) : []);

(async () => {
  const stok = await sToken();
  if (!stok) { console.log('Shopify-Auth fehlgeschlagen → No-op.'); process.exit(0); }

  // Produkte holen
  const q = ONLY.length ? ONLY.map(h => `handle:${h}`).join(' OR ') : QUERY;
  // Pagination (Shopify first-Cap = 250; LIMIT>250 via Cursor)
  let prods = [];
  let after = null;
  while (prods.length < LIMIT) {
    const pr = await sgql(stok, `query($q:String!,$n:Int!,$a:String){ products(first:$n, query:$q, after:$a){ pageInfo{hasNextPage endCursor} edges{ node{ id title handle variants(first:1){ edges{ node{ sku } } } } } } }`, { q, n: Math.min(250, LIMIT), a: after });
    const conn = pr?.data?.products;
    // Stumm ≠ fertig: ohne diese Unterscheidung sah ein Ausfall wie ein leerer Katalog aus.
    if (!conn) { console.log('Shopify antwortet nicht — Auswahl unvollständig, PAUSE.'); break; }
    prods.push(...conn.edges.map(e => e.node).filter(p => !done.has(numId(p.id))));
    if (!conn.pageInfo.hasNextPage) break;
    after = conn.pageInfo.endCursor;
  }
  prods = prods.slice(0, LIMIT);
  console.log(`${prods.length} Produkt(e) zu prüfen (QUERY="${q.length > 300 ? q.slice(0, 300) + ` … (${ONLY.length} Handles)` : q}", LIMIT=${LIMIT})${DRY ? ' [DRY]' : ''}`);
  // 08.10.2026: Schlusszeile immer «FERTIG …» bzw. «PAUSE …» — der Aufseher holt einen am Container-Neustart gestorbenen
  // Lauf nur nach (still_gestorben), wenn ein beendeter Lauf erkennbar ist. Vorher «Fertig:»/«Nichts zu tun.».
  if (!prods.length) { console.log('FERTIG: nichts zu tun.'); process.exit(0); }

  const ctok = await cjToken();
  if (!ctok) process.exit(0);
  console.log('CJ-Token ok.');

  const DEBUG = process.env.DEBUG === '1';
  // CJ-pid robust auflösen: mehrere Strategien (manche SKUs sind Varianten-, andere Produkt-SKUs).
  async function resolvePid(sku) {
    if (pidCache[sku]) return { pid: pidCache[sku], via: 'cache' };
    // 08.10.2026: Eine rohe pid IST die pid — der Bestätigungs-Abruf `product/query?pid=` kostete 10 CJ-Punkte je Produkt
    // und scheiterte, sobald der Punktetopf leer war (gemessen ab ~04:26 UTC bis Mitternacht) → «später erneut», jeden Tag.
    // GEMESSEN 08.10.: 1'931 von 2'695 aktiven Neuimporten (seit 01.10.) tragen `CJ-<pid>`; geprüft waren 107. Der
    // Kommentar-Abruf selbst kostet nichts (28.08.). Eine falsche pid liefert schlicht 0 Kommentare — nie fremde, denn die
    // SKU hat unser Importer aus genau dieser pid gebaut (anders als die Stichwortsuche, siehe unten).
    if (/^\d{15,}$/.test(sku) || /^[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}$/.test(sku))
      return { pid: sku, via: 'sku=pid' };
    // Ohne Punkte ist ein Nachschlag zwecklos — dann lieber sauber überspringen, statt das
    // Produkt fälschlich als «keine pid» ins Ledger zu schreiben und nie wieder anzusehen.
    if (punkteLeer) return null;
    const strategies = [];
    // Vier-Formen-Lehre (20.08.): Eine rohe Ziffernfolge oder UUID IST die pid — sie gehoert
    // an `pid=`, nicht an `productSku=` (dort antwortet CJ «not found», und der Lauf hielt
    // genau die Produkte fuer unaufloesbar, deren pid er laengst in der Hand hatte).
    if (/^\d{15,}$/.test(sku) || /^[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-/.test(sku))
      strategies.push(['query/pid', '/product/query', { pid: sku }]);
    strategies.push(
      ['query/productSku', '/product/query', { productSku: sku }],   // die gespeicherten SKUs sind meist Produkt-SKUs
      ['query/variantSku', '/product/query', { variantSku: sku }],
      ['list/productSku', '/product/list', { productSku: sku, pageSize: 5 }]);
    void 0; const _kommentarHinweis = [
      // ⛔ KEINE Stichwortsuche mehr (28.08.2026). `/product/list?keyWords=<SKU>` durchsucht
      // den KATALOGTEXT — findet es die SKU dort nicht, liefert es trotzdem den bestplatzierten
      // Treffer. Gemessen: für drei völlig verschiedene Produkte (Holzpuzzle, Magnet-Bausteine,
      // Schmuckbox) kam DIESELBE pid 2608281223371621100 zurück. Folgenlos blieb es nur, weil
      // dieses Produkt 0 Kommentare hat — hätte es welche, wären FREMDE Bewertungen unter
      // unsere Ware gelaufen. Eine falsche pid ist viel schlimmer als keine.
    ];
    for (const [label, path, params] of strategies) {
      const r = await cjGet(ctok, path, params);
      await sleep(CJ_SLEEP);
      const d = r?.data;
      const listed = d?.list || d?.content || (Array.isArray(d) ? d : null);
      const pid = d?.pid || d?.productId || (Array.isArray(listed) ? (listed[0]?.pid || listed[0]?.productId) : null);
      if (DEBUG) console.log(`    [DEBUG] ${label}(${sku}) → ${r?.result === false ? 'result:false ' + (r?.message || '') : (pid || 'kein pid')}`);
      if (pid) { pidMerken(sku, pid); return { pid, via: label }; }
    }
    return null;
  }

  let totalReviews = 0, prodWith = 0, fails = 0, quittiert = 0, ohnePunkte = 0, torDoppel = 0, jmUnlesbar = 0;
  for (const p of prods) {
    const pidNum = numId(p.id);
    const rawSku = p.variants?.edges?.[0]?.node?.sku || '';
    const cjSku = rawSku.replace(/^CJ-/i, '').trim();
    if (!cjSku) { console.log(`· ${p.handle}: keine SKU → skip`); if (!DRY) { try { quittiere(pidNum, p.handle); } catch {} } continue; }
    try {
      const resolved = await resolvePid(cjSku);
      const cjpid = resolved?.pid;
      if (!cjpid) {
        // ⚠️ Nur quittieren, wenn CJ das Produkt WIRKLICH nicht kennt. Fehlten bloss die
        // Punkte, wäre die Ledger-Zeile eine Lüge und das Produkt für immer übersprungen —
        // dieselbe Falle wie beim Kosten-Backfill am 20.08. («falsch quittierte Zeilen»).
        if (punkteLeer) { ohnePunkte++; console.log(`· ${p.handle}: pid unbekannt und keine Punkte → später erneut`); continue; }
        console.log(`· ${p.handle}: keine CJ-pid für ${cjSku} → skip`);
        if (!DRY) { try { quittiere(pidNum, p.handle); } catch {} }
        continue;
      }
      if (DEBUG) console.log(`    [DEBUG] ${p.handle}: pid ${cjpid} via ${resolved.via}`);
      const cr = await cjGet(ctok, '/product/productComments', { pid: cjpid, pageNum: 1, pageSize: 30 });
      await sleep(CJ_SLEEP);
      const list = cr?.data?.list || cr?.data?.comments || cr?.data?.content || cr?.data?.commentList || (Array.isArray(cr?.data) ? cr.data : []);
      if (DEBUG) console.log(`    [DEBUG] comments(${cjpid}): result=${cr?.result} dataKeys=${cr?.data && typeof cr.data === 'object' ? Object.keys(cr.data).join(',') : typeof cr?.data} listLen=${Array.isArray(list) ? list.length : 'n/a'}${cr?.message ? ' msg=' + cr.message : ''}`);
      // 24.09.2026: CJ liefert denselben Kommentar teils doppelt («Sieht schlechter aus als auf den Bildern» 2×) → einmal.
      const _schon = new Set();
      const picked = (list || [])
        .filter(c => { const k = (c.comment || '').trim().toLowerCase().replace(/\s+/g, ' '); if (_schon.has(k)) return false; _schon.add(k); return true; })
        .filter(c => Number(c.score) >= MIN_SCORE && Number(c.score) <= MAX_SCORE && (c.comment || '').trim().length >= 8)
        .slice(0, PER);
      if (!picked.length) { console.log(`· ${p.handle}: 0 echte ${MIN_SCORE}–${MAX_SCORE}★-Kommentare bei CJ → skip`); if (!DRY) { try { quittiere(pidNum, p.handle); } catch {} } continue; }

      // TOR (14.10.2026): erst lesen, was Judge.me für DIESES Produkt schon hat. Nicht lesbar → nichts posten, nicht
      // quittieren (vor der Übersetzung, damit kein Gemini-Aufruf verpufft). Nie blind posten.
      const jm = await jmVorhandene(pidNum);
      if (!jm.ok) { jmUnlesbar++; console.log(`· ${p.handle}: ${jm.grund} → nichts gepostet, später erneut`); continue; }

      const bodiesDE = await translateDE(picked.map(c => c.comment.trim()));
      // Gleiche Sterne + ähnlicher Text (Original ODER Übersetzung, Trigramm-Dice ≥ AEHNLICH) zu irgendeiner vorhandenen
      // Bewertung → Kopie, nicht posten. Eichung (268/273 Kopien, 4,4 % Fehlalarm) im Kopf von lib/review_doppel.mjs.
      const tor = torEntscheid(picked.map((c, i) => ({ i, rating: sterne(c.score), texte: [c.comment.trim(), bodiesDE[i]] })), jm.liste);
      for (const d of tor.doppel) {
        torDoppel++;
        console.log(`  = ${p.handle} ★${d.neu.rating} schon bei Judge.me (#${d.vorlage.id}, Ähnlichkeit ${d.vorlage.sim.toFixed(2)} ≥ ${AEHNLICH})`
          + ` → nicht gepostet: «${String(bodiesDE[d.neu.i] || '').slice(0, 50)}» ↔ «${d.vorlage.text.slice(0, 50)}»`);
      }
      const frei = new Set(tor.posten.map(x => x.i));
      let sent = 0;
      for (let i = 0; i < picked.length; i++) {
        if (!frei.has(i)) continue;
        const c = picked[i];
        const rev = {
          name: (c.commentUser || '').trim() || 'Käufer:in beim Lieferanten',
          rating: Number(c.score) || 5,
          body: bodiesDE[i] || c.comment.trim(),
          created_at: (c.commentDate || '').slice(0, 10) || undefined,
          picture_urls: (Array.isArray(c.commentUrls) ? c.commentUrls : []).filter(u => /^https?:\/\//.test(u)),
        };
        if (DRY) { console.log(`  [DRY] ${p.handle} ★${rev.rating} ${rev.body.slice(0, 50)}`); sent++; continue; }
        const out = await jmPost(pidNum, rev);
        if (out.ok) { sent++; } else { fails++; console.error(`  ✗ ${p.handle} HTTP ${out.status}: ${out.text}`); }
        await sleep(700);
      }
      // «✓» auch, wenn das Tor ALLES übersprungen hat: das Produkt ist erledigt (bewertungen_nachholen.sh zählt «^✓» als Fortschritt).
      if (sent || tor.doppel.length) {
        if (sent) prodWith++;
        totalReviews += sent;
        console.log(`✓ ${p.handle}: ${sent} echte Reviews (CJ-pid ${cjpid})${tor.doppel.length ? ` · ${tor.doppel.length} schon bei Judge.me (Tor)` : ''}`);
      }
      if (!DRY) { try { quittiere(pidNum, p.handle); } catch {} }
    } catch (e) { fails++; console.error(`✗ ${p.handle}: ${e.message}`); }
  }
  quittiert = _quittiert;
  // WEITER = volle Charge mit echtem Fortschritt → der Aufseher startet nach einer Stunde die nächste (fixer_keepalive.sh).
  // Ohne Fortschritt (nur «keine Punkte») kein WEITER, sonst drehte sich der Lauf stündlich um dieselben Produkte.
  const weiter = !DRY && prods.length >= LIMIT && quittiert >= 50;
  console.log(`\nFERTIG: ${totalReviews} echte Reviews auf ${prodWith} Produkt(e) · quittiert ${quittiert}/${prods.length}`
    + `${ohnePunkte ? ` · ${ohnePunkte} ohne Punkte offen` : ''}`
    + `${torDoppel ? ` · ${torDoppel} Doppel vom Tor übersprungen` : ''}${jmUnlesbar ? ` · ${jmUnlesbar} Judge.me nicht lesbar (offen)` : ''}`
    + `${DRY ? ' [DRY]' : ''}${fails ? `, ${fails} Fehler` : ''}${weiter ? ' · WEITER' : ''}.`);
  process.exit(0);
})();
