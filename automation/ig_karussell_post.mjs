#!/usr/bin/env node
/* ig_karussell_post.mjs — postet GENAU EIN Slide-Set (4:5, aus tiktok_karussell.py FORMAT=ig) als
 * Instagram-Karussell und danach als Facebook-Album. Betreiber 23.09.2026: «insta karusell brauchen».
 *
 * Quelle: social/ig_karussell.csv (slug,modus,slides,ordner,produkte,caption,status), Bilder liegen im Repo
 * unter social/instagram/<slug>/NN.jpg und werden von raw.githubusercontent geholt (oeffentliches Repo;
 * derselbe Weg wie die Reels seit 22.09.). Ein Set, das noch nicht gepusht ist, antwortet 404 → der Poster
 * pusht es selbst (unter der Repo-Sperre) und prueft erneut.
 *
 * WACHEN (GEHIRN 10, alle Schichten):
 *  · postLock() — EIN Lock fuer alle Poster (/tmp/ig_post.lock) inkl. Betreiber-Stopp.
 *  · Produkt-Sperre: produktGepostet(caption, slug) — dieselbe Ware nie zweimal (Bild-, Reel-, Karussell-Poster).
 *    Top-Sets (mehrere Produkte) laufen, wenn mindestens die Haelfte der Ware noch nie beworben wurde.
 *  · Live-Abgleich: die letzten 25 IG-Posts nach Caption-Signatur (Plattform-Wahrheit schlaegt Ledger).
 *  · Produkt muss ACTIVE und im Onlineshop sein (productByHandle; Slug == Handle ist Vertragsbasis).
 *  · Jede Bildadresse wird vor dem Post geprueft (200); nach dem Post wird jedes Bild im gemeinsamen Ledger
 *    gemerkt (mark) und jede Ware einzeln (produktMerken) — sonst kaeme sie spaeter als Einzelpost wieder.
 *  · Erst claimen (posting), dann posten; IG zuerst, FB nur nach IG-Erfolg; Status posted-ig-fb / posted-ig.
 *
 * ENV: IG_USER_ID (/tmp/meta_ig_id) · META_ACCESS_TOKEN (/tmp/meta_page_token) · FB_PAGE_ID · DRY=1 · NUR_SLUG=<slug>
 */
import { mitFolgen, fbText as fbTextLib } from './lib/fb_text.mjs';   // 07.10.: FB ohne https-Link (Reichweite)
import { publishAt } from './lib/publish_at.mjs';
import fs from 'node:fs';
import { createHash } from 'node:crypto';
import { socialPause, pauseSchluessel } from './lib/social_pause.mjs';   // 13.10.: Anlass-Social-Sperre (Halloween-CJ 15.10.–01.11.)
const _socialPause = pauseSchluessel();
const FORMATE = (() => { try { return JSON.parse(fs.readFileSync(new URL('./data/kanal_formate.json', import.meta.url), 'utf8')); } catch { return {}; } })();
import { execFileSync } from 'node:child_process';
import { lock as postLock, seen as postSeen, mark as postMark, produktGepostet, produktMerken, fbSeitenIdentitaet, familieKuerzlich, familieMerken, warenFamilie, juryPruefen, modelSperre } from './post_guard.mjs';
import { schreiben as queueSchreiben, schnappschuss as queueSchnappschuss, lesen as queueLesen } from './lib/queue_csv.mjs';

const V = 'v21.0';
const IG_ID = process.env.IG_USER_ID || (fs.existsSync('/tmp/meta_ig_id') ? fs.readFileSync('/tmp/meta_ig_id', 'utf8').trim() : '');
const FB_ID = process.env.FB_PAGE_ID || '1049840534888592';
const TOK = process.env.META_ACCESS_TOKEN || (fs.existsSync('/tmp/meta_page_token') ? fs.readFileSync('/tmp/meta_page_token', 'utf8').trim() : '');
const DRY = process.env.DRY === '1';
const CSV = 'social/ig_karussell.csv';
const BRANCH = 'claude/luxestyle-status-tztnn1';
const RAW_BASIS = 'https://raw.githubusercontent.com/allengchour-glitch/aban-news-landing/';
const RAW = `${RAW_BASIS}${BRANCH}/`;
const SHOP = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';
const STOK = (process.env.SHOPIFY_ADMIN_TOKEN || (fs.existsSync('/tmp/cj_shop_token.txt') ? fs.readFileSync('/tmp/cj_shop_token.txt', 'utf8') : '')).trim();
const schlaf = ms => new Promise(r => setTimeout(r, ms));
// 27.09.2026 (Betreiber: «meta brauch nicht habe ja metricool»): Meta-Datenzugang endet 05.10. und wird nicht erneuert.
// Ohne Meta-Token (oder WEG=metricool) plant dieser Poster das Karussell ueber Metricool (IG: mehrere Bilder = Karussell,
// FB: Mehrfachfoto-Beitrag mit Produktlink). Getestet 27.09. mit Entwurf + Loeschen.
const MC_TOKEN = process.env.METRICOOL_USER_TOKEN || (() => { try { return (/METRICOOL_USER_TOKEN=([^\s'"]+)/.exec(fs.readFileSync('/tmp/metricool.env', 'utf8')) || [])[1] || ''; } catch { return ''; } })();
const MC_Q = `userId=${process.env.METRICOOL_USER_ID || '4801419'}&blogId=${process.env.METRICOOL_BLOG_ID || '6227837'}`;
const VIA_MC = !!MC_TOKEN && (process.env.WEG === 'metricool' || !TOK);
// 23.11.2026: Das Shopify-CDN wählt das Bildformat nach dem Accept-Header (Vary: Accept). Dieselbe .jpg-Adresse kommt als WebP, wenn der
// Abrufer WebP akzeptiert (gemessen). IG/Threads verlangen JPEG («The media could not be fetched», Metricool 22./23.11.). format=pjpg erzwingt
// JPEG unabhängig vom Accept-Header; format=jpg tut das NICHT (gemessen: Accept image/webp + format=jpg → image/webp).
function jpgFest(u){ if(!/^https:\/\/cdn\.shopify\.com\//i.test(u||'')) return u; try { const x = new URL(u); x.searchParams.set('format','pjpg'); return x.toString(); } catch { return u; } }
async function mcNorm(url) {
  url = jpgFest(url);
  const n = await fetch(`https://app.metricool.com/api/actions/normalize/image/url?url=${encodeURIComponent(url)}&${MC_Q}`, { headers: { 'X-Mc-Auth': MC_TOKEN } });
  const nt = await n.text();
  let norm = ''; try { const j = JSON.parse(nt); norm = j.data?.url || j.url || (typeof j.data === 'string' ? j.data : '') || (typeof j === 'string' ? j : ''); } catch { norm = nt.trim().replace(/^"|"$/g, ''); }
  if (!n.ok || !norm) throw new Error(`Metricool normalize ${n.status}: ${nt.slice(0, 120)}`);
  return norm;
}
async function mcPlan(media, text, netz) {
  const body = { publicationDate: { dateTime: publishAt(4 * 60e3).toISOString().slice(0, 19), timezone: 'UTC' }, text,
                 providers: [{ network: netz }], media, autoPublish: true, draft: false, shortener: false };
  if (netz === 'instagram') body.instagramData = { autoPublish: true, type: 'POST' };
  if (netz === 'facebook') body.facebookData = { type: 'POST' };
  const r = await fetch(`https://app.metricool.com/api/v2/scheduler/posts?${MC_Q}`, { method: 'POST', headers: { 'X-Mc-Auth': MC_TOKEN, 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const rt = await r.text();
  if (!r.ok) throw new Error(`Metricool plan ${netz} ${r.status}: ${rt.slice(0, 200)}`);
  try { const j = JSON.parse(rt); return String(j.data?.id || j.id || '?'); } catch { return '?'; }
}

// 23.09.2026 (Audit-Befund 18): Facebook hat keine Bio, ein Link im FB-Text ist direkt klickbar. Das FB-Album bekommt
// die Produktseite (onlineStoreUrl, Top-Sets: Startseite) mit UTM; Instagram behaelt seine Caption. Gleiche Funktion
// wie in social-autopost-meta.mjs und meta_reel_post.mjs.
const FB_UTM = 'utm_source=facebook&utm_medium=social&utm_campaign=autopilot';
function fbLink(shopUrl, inhalt) {
  const basis = /^https:\/\/(www\.)?luxestyle\.ch\//i.test(shopUrl || '') ? shopUrl : 'https://luxestyle.ch/';
  return `${basis}${basis.includes('?') ? '&' : '?'}${FB_UTM}${inhalt ? `&utm_content=${inhalt}` : ''}`;
}
function fbText(caption, shopUrl, inhalt) {
  const link = fbLink(shopUrl, inhalt);
  const BIO = /\s*[–—·|-]?\s*\(?\s*link\s+in\s+(?:der\s+)?bio\b(?:\s*\))?/gi;   // Leerzeichen danach bleiben (sonst klebt ein #Hashtag an der URL)
  const DOM = /(?<![@#\w.\/-])(?:https?:\/\/)?(?:www\.)?luxestyle\.ch(?:\/[^\s)]*)?/i;
  const zeilen = String(caption || '').split('\n');
  let i = zeilen.findIndex(z => /link\s+in\s+(?:der\s+)?bio/i.test(z));
  if (i < 0) i = zeilen.findIndex(z => DOM.test(z) && !/^\s*#/.test(z));
  if (i < 0) {                                  // keine Shop-Zeile: Link vor die Hashtags setzen
    const h = zeilen.findIndex(z => /^\s*#\S/.test(z));
    if (h < 0) zeilen.push(`👉 ${link}`); else zeilen.splice(h, 0, `👉 ${link}`, '');
    return zeilen.join('\n');
  }
  const z = zeilen[i].replace(BIO, '');
  zeilen[i] = (DOM.test(z) ? z.replace(DOM, link) : z.trim() ? `${z.trimEnd()} 👉 ${link}` : `👉 ${link}`).trimEnd();
  return zeilen.join('\n');
}

if (!fs.existsSync(CSV)) { console.log('Keine Queue (social/ig_karussell.csv) → No-op.'); process.exit(0); }

// ---------------------------------------------------------------- CSV (mehrzeilige Captions in Anfuehrungszeichen)
function parseCsv(text) {
  const rows = []; let row = [], cur = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += c; }
    else if (c === '"') q = true;
    else if (c === ',') { row.push(cur); cur = ''; }
    else if (c === '\n') { row.push(cur); rows.push(row); row = []; cur = ''; }
    else if (c !== '\r') cur += c;
  }
  if (cur.length || row.length) { row.push(cur); rows.push(row); }
  return rows.filter(r => r.length > 1 || (r.length === 1 && r[0] !== ''));
}
const rows = queueLesen(CSV);   // 14.10.2026: geprüft gelesen — nie eine halb geschriebene Datei als Basis (Stummel-Zeilen)
const idx = Object.fromEntries(rows[0].map((h, i) => [h.trim(), i]));
const get = (r, k) => (r[idx[k]] || '').trim();
const setzen = (r, k, v) => { r[idx[k]] = v; };
if (idx.posted_at === undefined) { rows[0].push('posted_at', 'post_url'); idx.posted_at = rows[0].length - 2; idx.post_url = rows[0].length - 1; }
// 14.10.2026: NIE die ganze Datei aus der Start-Kopie zurückschreiben — zwischen Lesen und Schreiben liegen Minuten
// (Jury, Bild-Push, Upload), in denen tiktok_karussell.py Sets anhängt/ersetzt und metricool_ledger_pruefen.mjs post_url
// nachträgt (Klasse «8 fertige Reels verloren»). queue_csv setzt nur die EIGENEN Änderungen in den frischen Stand
// (gemeinsame Sperre + 3-Wege, atomar). Schlüssel = Spalte 0 (slug).
let _queueBasis = queueSchnappschuss(rows);
const writeLedger = () => { queueSchreiben(CSV, _queueBasis, rows); _queueBasis = queueSchnappschuss(rows); };
// 14.10.2026: Anspruch nur unter der Poster-Sperre UND auf dem frischen Stand — ein zweiter Lauf, der vor der Sperre gewartet
// hat, trägt eine Kopie von vor Minuten im Speicher und hielte einen inzwischen geposteten Kandidaten noch für «ready».
const nochBereit = (r, bilder) => {
  const frisch = queueLesen(CSV), si = frisch[0].map(h => h.trim()).indexOf('status');
  const z = frisch.slice(1).find(x => x[0] === r[0]);
  if (!z || (z[si] || '').trim() !== 'ready') return `Status jetzt «${z ? (z[si] || '').trim() : 'Zeile weg'}»`;
  if (['caption', 'ordner', 'slides', 'produkte', 'modus'].some(k => get(z, k) !== get(r, k))) return 'Kandidat inzwischen geändert';
  if (bilder.some(b => postSeen(b))) return 'Bild inzwischen im gemeinsamen Ledger';
  return '';
};

// ---------------------------------------------------------------- Kandidat
const capSig = s => (s || '').toLowerCase().replace(/[#@].*/s, '').replace(/[^a-z0-9 ]/g, '').replace(/\s+/g, ' ').trim().slice(0, 45);
// 23.09. 22:58 (Prüfer): familieKuerzlich()/familieMerken() liefen NUR bei modus=produkt — das Halloween-Top-Set (Slide
// «Leuchtende Kürbis-Laterne» = Familie kuerbis-licht) hielt deshalb keinen 72-h-Abstand zum Reel der Kürbis-LED-Lampe und
// merkte sich keine Familie. Jetzt je WARE: Produkt-Set → Caption; Top-Set → jede nummerierte Caption-Zeile
// («4. Leuchtende Kürbis-Laterne · CHF 15.90») plus jedes Handle, gelesen wie post_guard.warenFamilie() Text liest.
// EINE Familie mit Post in den letzten 72 h haelt das ganze Set (bleibt ready) — die Betrachterin sieht das Karussell als
// Ganzes, ein leuchtender Kürbis auf Slide 5 nach dem Kürbis-Reel ist die Klasse «pinke Steine 2mal».
function familienDesSets(r, caption, handles) {   // Map familie → Text, der sie ergab (fuer familieKuerzlich/familieMerken)
  const texte = get(r, 'modus') === 'produkt' ? [caption]
    : [...caption.split('\n').filter(z => /^\s*\d+\.\s/.test(z)), ...handles];
  const m = new Map();
  for (const t of texte) { const f = warenFamilie(t); if (f && !m.has(f)) m.set(f, t); }
  return m;
}
const bereit = rows.slice(1).filter(r => get(r, 'status') === 'ready'
  && !socialPause({ slug: get(r, 'slug'), produkte: get(r, 'produkte'), caption: get(r, 'caption') }, _socialPause)   // 13.10. Anlass-Sperre
  && (!process.env.NUR_SLUG || get(r, 'slug') === process.env.NUR_SLUG));
// Produkt-Sets zuerst (ein Produkt, klare Wache), Top-Sets danach
bereit.sort((a, b) => (get(a, 'modus') === 'produkt' ? 0 : 1) - (get(b, 'modus') === 'produkt' ? 0 : 1));
if (!bereit.length) { console.log('Nichts faellig: kein ready-Karussell.'); process.exit(0); }

async function gql(q, v) {
  for (let a = 0; a < 3; a++) {
    try {
      const r = await fetch(`https://${SHOP}/admin/api/2026-01/graphql.json`, { method: 'POST', headers: { 'X-Shopify-Access-Token': STOK, 'Content-Type': 'application/json' }, body: JSON.stringify({ query: q, variables: v }) });
      const d = await r.json(); if (r.ok && d?.data && !d.errors?.length) return d.data;
    } catch {}
    await schlaf(2000 * (a + 1));
  }
  return null;
}
async function produktLive(handle) {
  if (!STOK) {
    // 27.09.2026: tokenlose Storefront API (frisch vom Ursprung) statt Abbruch.
    for (let a = 0; a < 3; a++) {
      try {
        const r = await fetch(`https://${SHOP}/api/2025-07/graphql.json`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ query: `query($h:String!){ product(handle:$h){ availableForSale onlineStoreUrl title priceRange{ minVariantPrice{ amount currencyCode } maxVariantPrice{ amount currencyCode } } } }`, variables: { h: handle } }) });
        const d = await r.json();
        if (r.ok && d?.data && !d.errors?.length) {
          const p = d.data.product;
          if (!p) return { ok: false, grund: 'Storefront API: nicht veroeffentlicht (ohne Token kein Urteil)' };
          return { ok: !!p.availableForSale && !!p.onlineStoreUrl, grund: `Storefront API ${p.availableForSale ? 'kaufbar' : 'nicht verfuegbar'} (ohne Token)`, title: p.title, url: p.onlineStoreUrl || '',
                   spanne: chfSpanne(p.priceRange) };
        }
      } catch {}
      await schlaf(2000 * (a + 1));
    }
    return { ok: false, grund: 'kein Shop-Token, Storefront API nicht erreichbar' };
  }
  const d = await gql(`query($h:String!){ productByHandle(handle:$h){ status onlineStoreUrl title priceRangeV2{ minVariantPrice{ amount currencyCode } maxVariantPrice{ amount currencyCode } } } }`, { h: handle });
  if (!d) return { ok: false, grund: 'Shopify nicht erreichbar' };
  const p = d.productByHandle; if (!p) return { ok: false, grund: 'Produkt existiert nicht mehr' };
  return { ok: p.status === 'ACTIVE' && !!p.onlineStoreUrl, grund: `status ${p.status}, onlineStoreUrl ${p.onlineStoreUrl ? 'ja' : 'nein'}`, title: p.title, url: p.onlineStoreUrl || '', spanne: chfSpanne(p.priceRangeV2) };
}
function chfSpanne(bereich) {
  function rappen(geld) {
    if (geld?.currencyCode !== 'CHF' || typeof geld.amount !== 'string' || !/^[0-9]+(?:\.[0-9]{1,2}0*)?$/.test(geld.amount)) return NaN;
    const [franken, rest = ''] = geld.amount.split('.');
    const wert = Number(franken) * 100 + Number(rest.slice(0, 2).padEnd(2, '0'));
    return Number.isSafeInteger(wert) && wert > 0 ? wert : NaN;
  }
  const min = rappen(bereich?.minVariantPrice), max = rappen(bereich?.maxVariantPrice);
  return min <= max ? { min, max } : null;
}

function preisZeile(spanne) {
  const betrag = rappen => (rappen / 100).toFixed(2);
  const tief = betrag(spanne.min);
  if (spanne.min === spanne.max) return 'CHF ' + tief.replace(/\.00$/, '.–');
  return `CHF ${tief}–${betrag(spanne.max)} je nach Variante`;
}

function preisePassen(text, modus, produkte) {
  const zeilen = text.trim().split(/\r?\n/);
  const passt = (zeile, p) => zeile?.replace(/(CHF [0-9]+)\.00$/, '$1.–').endsWith(' · ' + preisZeile(p.spanne));
  if (modus === 'produkt') return produkte.length === 1 && passt(zeilen[0], produkte[0]);
  const liste = zeilen.filter(z => /^\d+\. /.test(z));
  // Der Generator verspricht «unter CHF …» für das ganze Set, inklusive teureren Varianten.
  const grenze = /\bunter CHF (\d+)(?=\s|$)/.exec(zeilen[0]);
  return modus === 'top' && !!grenze && liste.length === produkte.length &&
    produkte.every((p, i) => liste[i].startsWith(`${i + 1}. `) && passt(liste[i], p) && p.spanne.max < Number(grenze[1]) * 100);
}

const sha256 = inhalt => createHash('sha256').update(inhalt).digest('hex');
// Die sieben vor der Umstellung wartenden Sets wurden am 28.11. am Erstellungscommit geprüft:
// Bildfolge und caption.txt wurden gemeinsam durch denselben Preis-Generator erzeugt.
// Schlüssel = vollständiger Git-Verzeichnisbaum. Der Wert bindet die Ware in der Originalreihenfolge.
const ALTE_PREISBELEGE = new Map([
  ['a5401d05584d914b8cd6218970e124bf7003b046', 'smartes-katzen-spielzeug-mit-sound-600300 kottensack-fur-wohnzimmer-623000 nachtlicht-aus-holz-fur-warme-atmosphare-602400 kabelloser-mini-staubsauger-furs-auto-f2796b yoga-massagerolle-390720'],  // af16e42c0036
  ['cd2e7c5fb46b035104f1ea41314bc8252eda39b7', 'mini-waffeleisen-fur-zuhause-445824'],  // e188640578e3
  ['56c36363a332740724c49419912ecbb0fc5e7fd8', 'strickmutze-fur-herbst-winter-852481'],  // e188640578e3
  ['32f9e2dd54e64aced259ae35bb2380eb1646a977', 'kristallspitzen-set-8-teilig-holzbox'],  // a11f4b9d7ee2
  ['a7c0bc9be38041819b32c0c8f19bfa492309a1ab', 'led-teelichter-flackernd-batteriebetrieben-594688'],  // a11f4b9d7ee2
  ['263448c1bb6bd37594df6600970c1035369593b0', 'funkmikrofon-set-mit-echo-und-klangregelung-736192'],  // 926e68de315e
  ['145c5213beccdff29c022465b35ede8aa15e4097', 'gusseisen-teekessel-diamond-1000ml-622400'],  // 8295fc76b50b
]);

function altpreisbeleg(ordner, n, handles) {
  const git = args => execFileSync('git', args, { stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 16 * 1024 * 1024 });
  const stand = git(['rev-parse', 'HEAD']).toString().trim();
  const baum = git(['rev-parse', stand + ':' + ordner]).toString().trim();
  if (ALTE_PREISBELEGE.get(baum) !== handles.join(' ')) return null;
  const anzahl = git(['ls-tree', '--name-only', baum]).toString().split('\n').filter(name => /^[0-9]{2}\.jpg$/.test(name)).length;
  if (n !== anzahl || n < 2) return null;
  const datei = name => git(['show', stand + ':' + ordner + '/' + name]);
  const slides = Array.from({ length: n }, (_, i) => sha256(datei(String(i + 1).padStart(2, '0') + '.jpg')));
  return { caption: datei('caption.txt').toString('utf8'), slides, alt: true };
}

function preisbeleg(ordner, n, handles) {
  try {
    if (!fs.existsSync(ordner + '/preisbeleg.json')) return altpreisbeleg(ordner, n, handles);
    const beleg = JSON.parse(fs.readFileSync(`${ordner}/preisbeleg.json`, 'utf8'));
    const inhalt = fs.readFileSync(`${ordner}/caption.txt`);
    if (JSON.stringify(beleg.produkte) !== JSON.stringify(handles)) return null;
    if (sha256(inhalt) !== beleg.caption || n < 2 || beleg.slides?.length !== n) return null;
    if (!beleg.slides.every(hash => /^[0-9a-f]{64}$/.test(hash))) return null;
    return { caption: inhalt.toString('utf8'), slides: beleg.slides };
  } catch { return null; }
}

async function bildstand(ordner, hashes) {
  // Der Anbieter erhält genau die geprüften Bytes unter einer unveränderlichen Commit-URL.
  // Die bisherige Branch-URL bleibt für den Abgleich im Veröffentlichungsregister erhalten.
  let stand;
  try { stand = execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim(); }
  catch { return { fehler: 'Git-Stand unbekannt' }; }
  const urls = hashes.map((_, i) => `${RAW_BASIS}${stand}/${ordner}/${String(i + 1).padStart(2, '0')}.jpg`);
  for (const [i, url] of urls.entries()) {
    try {
      const r = await fetch(url, { signal: AbortSignal.timeout(30000) });
      if (!r.ok) return { fehler: `HTTP ${r.status}`, nachPushPruefen: r.status === 404 };
      if (sha256(Buffer.from(await r.arrayBuffer())) !== hashes[i]) return { fehler: `SHA-256 auf Slide ${i + 1} abweichend`, nachPushPruefen: true };
    } catch { return { fehler: 'Bildabruf fehlgeschlagen' }; }
  }
  return { urls };
}
function pushen(pfade, msg) {
  // 23.09.2026: über git_sichern.sh (Merge statt Rebase+Autostash — Autostash verschluckte Quittungen laufender Poster).
  try { execFileSync('bash', ['automation/git_sichern.sh', msg.replace(/'/g, ''), ...pfade], { stdio: 'ignore', timeout: 300000 }); return true; } catch { return false; }
}
async function g(pfad, params) {
  const body = new URLSearchParams({ ...params, access_token: TOK });
  const r = await fetch(`https://graph.facebook.com/${V}/${pfad}`, { method: 'POST', body });
  const j = await r.json(); if (j.error) throw new Error(j.error.message); return j;
}
async function igLiveHas(caption) {
  const want = capSig(caption); if (!want || !IG_ID || !TOK) return false;
  for (let a = 0; a < 3; a++) {
    try { const r = await fetch(`https://graph.facebook.com/${V}/${IG_ID}/media?fields=caption&limit=25&access_token=${encodeURIComponent(TOK)}`); const j = await r.json(); if (Array.isArray(j.data)) return j.data.some(p => capSig(p.caption) === want); } catch {}
    await schlaf(2000 * (a + 1));
  }
  console.error('⚠️ IG-Live-Abgleich nicht erreichbar → nur lokale Wachen.'); return false;
}

let cand = null, bilder = [], quellen = [], caption = '', handles = [], shopUrl = '';
// 02.12.2026: wiederholen = ein Set scheiterte nur an der noch nicht abrufbaren Bild-URL → Exit 3, kein 24-h-Stopp.
// 06.12.2026: dasselbe, wenn ein Set nur WARTET («bleibt ready»: Warengruppen-Pause 72 h, Jury ohne Urteil) — gemessen: 1 Karussell in 3,5 Tagen statt täglich,
// weil «Kein postbares Karussell» mit Exit 0 die 24-h-Marke setzte (Autopilot 05.12. 21:53 → nächster Versuch erst 06.12. 21:53). `grund` nennt den Anlass im Log.
let nachgefragt = false, wiederholen = false;
const wiederholGruende = new Set();
const vormerken = grund => { wiederholen = true; wiederholGruende.add(grund); };
for (const r of bereit) {
  const slug = get(r, 'slug'), ordner = get(r, 'ordner'), n = parseInt(get(r, 'slides') || '0', 10);
  handles = get(r, 'produkte').split(/\s+/).filter(Boolean);
  caption = get(r, 'caption').replace(/ ⏎ /g, '\n').replace(/⏎/g, '\n');
  // Produkt-Sperre (plattformuebergreifend, nach WARE)
  const schon = handles.filter(h => produktGepostet(caption, h));
  if (get(r, 'modus') === 'produkt' ? schon.length : schon.length * 2 > handles.length) { console.log(`   ⛔ Ware schon beworben (${schon.join(',')}) → posted-dup-produkt: ${slug}`); if (!DRY) { setzen(r, 'status', 'posted-dup-produkt'); writeLedger(); } continue; }
  // 23.09. Neunte Schicht: Set (Produkt UND Top, je Ware) derselben Warengruppe wie ein Post der letzten 72 h → warten (bleibt ready)
  { const fk = [...familienDesSets(r, caption, handles).values()].map(t => familieKuerzlich(t)).find(Boolean);
    if (fk) { console.log(`   ⏸️ Warengruppe «${fk.familie}» vor ${fk.vorStunden} h gepostet → bleibt ready: ${slug}`); vormerken('Warengruppen-Pause'); continue; } }
  const modus = get(r, 'modus');
  if (!handles.length || (modus === 'produkt' && (handles.length !== 1 || handles[0] !== slug))) continue;
  const beleg = preisbeleg(ordner, n, handles);
  if (!beleg) { console.log(`   ${slug}: Bild-/Preisbeleg fehlt oder ist ungültig → übersprungen`); continue; }
  const produkte = [];
  for (const handle of handles) produkte.push(await produktLive(handle));
  shopUrl = modus === 'produkt' ? produkte[0].url || '' : '';
  const gesperrt = produkte.find(p => !p.ok);
  if (gesperrt) {
    console.log(`   ${slug}: ${gesperrt.grund}`);
    if (!DRY && modus === 'produkt' && /existiert nicht|status DRAFT|status ARCHIVED|onlineStoreUrl nein/.test(gesperrt.grund)) {
      setzen(r, 'status', 'produkt-nicht-aktiv'); writeLedger();
    }
    continue;
  }
  if (produkte.some(p => !p.spanne)) { console.log(`   ${slug}: CHF-Preisspanne unbekannt → übersprungen`); continue; }
  // Keine zusätzlichen Preisbehauptungen aus einer separat geänderten Queue übernehmen.
  const preiszeilen = text => text.split(/\r?\n/).filter(z => /\bCHF\b/.test(z))
    .map(z => z.trim().replace(/(CHF [0-9]+)\.00$/g, '$1.–')).join('\n');
  if (preiszeilen(beleg.caption) !== preiszeilen(caption)) {
    console.log(slug + ': Preiszeilen in Bildquelle und Queue verschieden → übersprungen'); continue;
  }
  if (!preisePassen(caption, modus, produkte) || (beleg.alt && produkte.some(p => p.spanne.min !== p.spanne.max))) {
    console.log(`   ${slug}: Render- oder Queue-Preis weicht vom Shop ab → preis-veraltet`);
    if (!DRY) { setzen(r, 'status', 'preis-veraltet'); writeLedger(); }
    continue;
  }
  bilder = Array.from({ length: n }, (_, i) => `${RAW}${ordner}/${String(i + 1).padStart(2, '0')}.jpg`);
  let stand = await bildstand(ordner, beleg.slides);
  if (stand.nachPushPruefen && !beleg.alt && !DRY && beleg.slides.every((hash, i) => {
    const datei = ordner + '/' + String(i + 1).padStart(2, '0') + '.jpg';
    return fs.existsSync(datei) && sha256(fs.readFileSync(datei)) === hash;
  }) && pushen([ordner, CSV], `IG-Karussell-Slides ${slug} [skip ci]`)) {
    // 02.12.2026: eine einzige Wartezeit von 8 s liess am 02.12. 15:35 UTC alle drei bereiten Sets an «HTTP 404» scheitern (raw.githubusercontent
    // hinkt dem Push nach); darum bis zu dreimal nachfragen (8 s, 30 s, 60 s) — nur beim ersten betroffenen Set je Lauf.
    for (const wartezeit of (nachgefragt ? [8000] : [8000, 30000, 60000])) {
      await schlaf(wartezeit);
      stand = await bildstand(ordner, beleg.slides);
      if (stand.urls || !stand.nachPushPruefen) break;
    }
    nachgefragt = true;
  }
  if (!stand.urls) { console.log(`   ${slug}: ${stand.fehler} → Bilder übersprungen`); if (stand.nachPushPruefen) vormerken('Bild-URL noch nicht abrufbar'); continue; }
  quellen = stand.urls;
  // 30.09.2026 Betreiber «immer sie markieren und auch andere orte»: Model-Material nur mit @tatjanalarsinamoira (post_guard.modelSperre)
  { const ms = modelSperre(bilder, caption); if (ms) { console.log(`   ⛔ ${slug}: ${ms}`); continue; } }
  if (bilder.some(b => postSeen(b))) { console.log(`   ⛔ ${slug}: Bild schon gepostet (gemeinsamer Ledger)`); if (!DRY) { setzen(r, 'status', 'posted-dup-skip'); writeLedger(); } continue; }
  // 28.09.2026 Gemini-Vision-Jury auf die Titelfolie (das Bild, das der Feed zeigt) — «jede post ein meisterwerk».
  { const lokal = `${ordner}/01.jpg`;
    const cover = fs.existsSync(lokal) && sha256(fs.readFileSync(lokal)) === beleg.slides[0] ? lokal : quellen[0];
    const j = juryPruefen(cover, caption, 'karussell');
    if (j.status === 4) { console.log(`   ⛔ ${slug}: Gemini-Jury ${j.info} → jury-skip`); if (!DRY) { setzen(r, 'status', 'jury-skip'); writeLedger(); } continue; }
    if (j.status !== 0) { console.log(`   ⚠️ ${slug}: Gemini-Jury ohne Urteil (${j.info}) → bleibt ready`); vormerken('Jury ohne Urteil'); continue; }
    console.log(`   ✅ Gemini-Jury: ${j.info}`); }
  cand = r; break;
}
if (!cand) { console.log('Kein postbares Karussell.' + (wiederholen ? ` (${[...wiederholGruende].join(' + ')} → Exit 3, Wiederholung in 2 h statt 24 h)` : '')); process.exit(wiederholen ? 3 : 0); }
console.log(`Karussell: ${get(cand, 'slug')} (${get(cand, 'modus')}, ${bilder.length} Slides)\n${caption.slice(0, 200)}…`);
const fbCaption = mitFolgen(fbTextLib(caption, shopUrl, 'karussell'));   // 07.10. «fb zu wenig follower»
if (DRY) {
  console.log('[DRY] wuerde jetzt IG-Karussell + FB-Album posten (nichts gepostet, nichts geschrieben).');
  console.log(`── Instagram-Caption ──\n${caption}\n── Facebook-Text ──\n${fbCaption}`);
  process.exit(0);
}
if (VIA_MC) {
  const release = postLock(20);
  { const w = nochBereit(cand, bilder); if (w) { console.log(`⛔ ${get(cand, 'slug')}: ${w} → nichts gepostet`); release(); process.exit(0); } }
  setzen(cand, 'status', 'posting'); setzen(cand, 'posted_at', new Date().toISOString()); writeLedger();
  let igPid = '';
  try {
    const media = []; for (const b of quellen) { media.push(await mcNorm(b)); await schlaf(500); }
    igPid = await mcPlan(media, caption, 'instagram');
    for (const b of bilder) postMark(b);                       // Ledger SOFORT nach IG
    for (const h of handles) produktMerken(caption, h);
    for (const t of familienDesSets(cand, caption, handles).values()) familieMerken(t, 'karussell');
    setzen(cand, 'status', 'posted-ig'); setzen(cand, 'post_url', `metricool:${igPid}`); writeLedger();
    console.log(`✅ IG-Karussell ueber Metricool geplant ${igPid}`);
    // 09.10.2026: Facebook bekommt keine Foto-Karussells mehr (Fotos 1 Aufruf je Beitrag, data/kanal_formate.json)
    if (FORMATE.facebook?.karussell !== false) try {
      const fbPid = await mcPlan(media, fbCaption, 'facebook');
      setzen(cand, 'status', 'posted-ig-fb'); setzen(cand, 'post_url', `metricool:${igPid} metricool:${fbPid}`); writeLedger();
      console.log(`✅ FB-Beitrag ueber Metricool geplant ${fbPid}`);
    } catch (e) { console.error(`⚠️ FB fehlgeschlagen (IG ist geplant): ${e.message}`); }
  } catch (e) {
    if (!igPid) { setzen(cand, 'status', 'ready'); setzen(cand, 'posted_at', ''); writeLedger(); }
    console.error('✗ Karussell (Metricool) fehlgeschlagen:', String(e.message || e)); release(); process.exit(1);
  }
  release();
  fs.appendFileSync('dropship/_karussell_done.txt', `${new Date().toISOString()}\tmetricool:${igPid}\t${get(cand, 'slug')}\n`);
  pushen([CSV, 'dropship/_karussell_done.txt', 'dropship/_posted_media.txt'], `IG-Karussell geplant (Metricool): ${get(cand, 'slug')} [skip ci]`);
  console.log('FERTIG.'); process.exit(0);
}
if (!IG_ID || !TOK) { console.error('⛔ IG_USER_ID / META_ACCESS_TOKEN fehlen.'); process.exit(1); }
if (await igLiveHas(caption)) { console.log('⛔ Auf IG bereits live (Caption-Signatur) → posted-dup-live'); setzen(cand, 'status', 'posted-dup-live'); writeLedger(); process.exit(0); }

const release = postLock(20);
{ const w = nochBereit(cand, bilder); if (w) { console.log(`⛔ ${get(cand, 'slug')}: ${w} → nichts gepostet`); release(); process.exit(0); } }
setzen(cand, 'status', 'posting'); setzen(cand, 'posted_at', new Date().toISOString()); writeLedger();
let igId = null;
try {
  const kinder = [];
  for (const b of quellen) { const j = await g(`${IG_ID}/media`, { image_url: b, is_carousel_item: 'true' }); kinder.push(j.id); await schlaf(1200); }
  const c = await g(`${IG_ID}/media`, { media_type: 'CAROUSEL', children: kinder.join(','), caption });
  for (let i = 0; i < 12 && !igId; i++) {
    await schlaf(5000);
    try { igId = (await g(`${IG_ID}/media_publish`, { creation_id: c.id })).id; }
    catch (e) { console.log(`   … warte (${e.message.slice(0, 60)})`); }
  }
  if (!igId) throw new Error('IG-Karussell nicht veroeffentlicht (12 Versuche)');
  for (const b of bilder) postMark(b);                       // Ledger SOFORT nach IG
  for (const h of handles) produktMerken(caption, h);
  for (const t of familienDesSets(cand, caption, handles).values()) familieMerken(t, 'karussell');   // auch Top-Sets, je Familie einmal
  setzen(cand, 'status', 'posted-ig'); setzen(cand, 'post_url', `ig:${igId}`); writeLedger();
  console.log(`✅ IG-Karussell veroeffentlicht ${igId}`);
} catch (e) {
  setzen(cand, 'status', 'ready'); setzen(cand, 'posted_at', ''); writeLedger();
  console.error('✗ IG-Karussell fehlgeschlagen:', String(e.message || e)); release(); process.exit(1);
}
// Facebook: unveroeffentlichte Fotos + Beitrag mit attached_media (Album) — nur nach IG-Erfolg
try {
  const ident = await fbSeitenIdentitaet(TOK, FB_ID); if (!ident.ok) throw new Error(`FB-Seitenwache: ${ident.grund}`);
  const fbIds = [];
  for (const b of quellen) { const f = await g(`${FB_ID}/photos`, { url: b, published: 'false' }); fbIds.push(f.id); await schlaf(800); }
  const feld = {}; fbIds.forEach((id, i) => { feld[`attached_media[${i}]`] = JSON.stringify({ media_fbid: id }); });
  const fb = await g(`${FB_ID}/feed`, { message: fbCaption, ...feld });   // FB: klickbarer Produktlink
  setzen(cand, 'status', 'posted-ig-fb'); setzen(cand, 'post_url', `ig:${igId} fb:${fb.id}`); writeLedger();
  console.log(`✅ FB-Album veroeffentlicht ${fb.id}`);
} catch (e) { console.error(`⚠️ FB fehlgeschlagen (IG ist raus): ${e.message}`); }
finally { release(); }
fs.appendFileSync('dropship/_karussell_done.txt', `${new Date().toISOString()}\t${igId}\t${get(cand, 'slug')}\n`);
pushen([CSV, 'dropship/_karussell_done.txt', 'dropship/_posted_media.txt'], `IG-Karussell gepostet: ${get(cand, 'slug')} [skip ci]`);
console.log('FERTIG.');
