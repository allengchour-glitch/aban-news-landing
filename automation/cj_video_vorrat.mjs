#!/opt/node22/bin/node
/**
 * cj_video_vorrat.mjs — Video-Vorrat für EIGENE aktive Shop-Produkte (17.12.2026, Auftrag «Reel-Video-Index»).
 *
 * ANLASS (dropship/REEL-NACHSCHUB-1712.md, REEL-VIDEO-INDEX-1712.md): Der Reel-Motor fragte CJ blind je Produkt
 * (`queryVideosByProductId`), ~93 % der Fragen endeten mit «kein Video». Der Katalog-Index (cj_video_index.mjs) kennt
 * zwar Videos, aber nur für pids aus dem Import-Ledger cj_niche_done.txt — 436 von 437 offenen Treffern sind nicht
 * (mehr) aktiv im Shop. Dieser Vorrat dreht es um: er geht die AKTIVEN Shop-Produkte (tag:cj-real) durch, fragt CJ je
 * Produkt einmal und merkt sich das Ergebnis — der Motor nimmt Kandidaten zuerst von hier und fragt CJ nur noch für
 * Produkte ohne Vorrat-Eintrag (mit Tageslimit).
 *
 * GEMESSEN 17.12.2026 (pointsInfo in jeder Antwort, Konto 1 und 2): `POST product/queryVideosByProductId` kostet
 * 0 CJ-Punkte (usedToday vor/nach je 4 Aufrufen unverändert; zum Vergleich product/list +50, product/listV2 +50).
 * Auch das leere Hauptkonto (remaining 73) antwortet. Die Kosten sind also ZEIT: im Hauptkonto teilt jede Frage die
 * Stempeluhr cj_takt (1,8 s Startabstand, globale Bremse bis 180 s) mit Grind, Bestellungen und Wächtern.
 * → Standard ist das Zusatzkonto 2 (/tmp/cj_konten_token.json['2']) mit eigenem Takt (≥ 1,5 s), wie cj_specs_backfill
 *   CJ_KONTO=2. Fehlt dessen Token, läuft es übers Hauptkonto mit cj_takt. CJ_KONTO=1 erzwingt das Hauptkonto.
 *
 * Ledger dropship/_cj_video_vorrat.tsv — eine Zeile je Frage (Anhängen, die jüngste Zeile je pid gilt):
 *     pid <TAB> handle <TAB> video-URLs (Leerzeichen-getrennt, grösste zuerst; «-» = CJ hat kein Video) <TAB> JJJJ-MM-TT
 * Idempotent: eine pid mit Eintrag wird nicht erneut gefragt — ausser «-» älter als NEU_TAGE (Standard 60; Lieferanten
 * laden Videos nach) bzw. URLs älter als URL_TAGE (Standard 45; die Adresse kann verfallen). Bekannte Antworten aus
 * anderen Ledgern werden NICHT erneut gefragt: _cj_reel_kein_video.txt (pid-Form), _cj_reel_gebaut.txt,
 * _reel_tor_abgelehnt.txt, Video-Nachtrag _cj_video_backfill.txt (Produkt-GID mit Status).
 *
 * Reihenfolge je Lauf: zuerst die NEUESTEN Produkte (Seite 1–2, damit Neuimporte sofort drankommen), dann der
 * Cursor über den Rest (Zustand dropship/_cj_video_vorrat_stand.json; am Katalogende wieder vorn).
 * Vorfilter wie der Motor (nur wer ein Reel werden kann): ACTIVE, ≥ CHF 14.90, ≥ 2 Bilder, keine Verbots-/Sperr-Wörter.
 *
 * ENV: VORRAT_MAX (CJ-Fragen je Lauf, Standard 200) · VORRAT_SEITEN (Shopify-Seiten à 100 je Lauf, Standard 40) ·
 *      CJ_KONTO=1|2 · DRY=1 (fragt CJ, schreibt nichts) · NEU_TAGE · URL_TAGE · VORRAT_TEST=1 (nur Selbsttest, kein Netz)
 */
import fs from 'node:fs';
import { pidSpeicher } from './lib/cj_pid.mjs';   // 27.12.2026: auch gratis abgeleitete Nummern (cj_pid_aufloesen.py) — vorher 71 % der Produkte wortlos übersprungen

export const VORRAT = 'dropship/_cj_video_vorrat.tsv';
const STAND = 'dropship/_cj_video_vorrat_stand.json';

// ---------------------------------------------------------------- reine Bausteine (auch vom Motor gelesen)
/** Ledger-Text → Map pid → {handle, urls[], datum} (jüngste Zeile je pid gewinnt; kaputte Zeilen werden übersprungen). */
export function vorratLesen(text) {
  const m = new Map();
  for (const z of String(text || '').split('\n')) {
    const [pid, handle, u, d] = z.split('\t');
    if (!pid || !pid.trim() || !/^\d{4}-\d{2}-\d{2}$/.test((d || '').trim())) continue;
    const urls = (u || '').trim() === '-' ? [] : (u || '').trim().split(/\s+/).filter(x => /^https?:\/\//.test(x));
    const alt = m.get(pid.trim());
    if (!alt || alt.datum <= d.trim()) m.set(pid.trim(), { handle: (handle || '').trim(), urls, datum: d.trim() });
  }
  return m;
}
/** Muss diese pid (erneut) gefragt werden? */
export function faellig(eintrag, heute, neuTage = 60, urlTage = 45) {
  if (!eintrag) return true;
  const alter = (Date.parse(heute) - Date.parse(eintrag.datum)) / 86400000;
  if (isNaN(alter)) return true;
  return eintrag.urls.length ? alter > urlTage : alter > neuTage;
}
export const zeile = (pid, handle, urls, datum) => `${pid}\t${handle}\t${urls.length ? urls.join(' ') : '-'}\t${datum}`;

function selbsttest() {
  let f = 0, n = 0;
  const ok = (name, ist, soll) => { n++; if (JSON.stringify(ist) !== JSON.stringify(soll)) { f++; console.log(`FEHLER ${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); } };
  const t = [zeile('1719592671573970944', 'augen-massage', ['https://a/1.mp4', 'https://a/2.mp4'], '2026-12-17'),
    zeile('2612160800371639500', 'ring-x', [], '2026-12-01'), 'kaputt', 'X\th\t-\tdatum',
    zeile('2612160800371639500', 'ring-x', ['https://b/9.mp4'], '2026-12-10')].join('\n');
  const m = vorratLesen(t);
  ok('zwei pids', m.size, 2);
  ok('urls', m.get('1719592671573970944').urls, ['https://a/1.mp4', 'https://a/2.mp4']);
  ok('jüngste gewinnt', m.get('2612160800371639500').urls, ['https://b/9.mp4']);
  ok('ohne eintrag fällig', faellig(undefined, '2026-12-17'), true);
  ok('frisch positiv nicht fällig', faellig({ urls: ['x'], datum: '2026-12-17' }, '2026-12-17'), false);
  ok('positiv alt fällig', faellig({ urls: ['x'], datum: '2026-10-01' }, '2026-12-17'), true);
  ok('negativ 30 T nicht fällig', faellig({ urls: [], datum: '2026-11-17' }, '2026-12-17'), false);
  ok('negativ 90 T fällig', faellig({ urls: [], datum: '2026-09-17' }, '2026-12-17'), true);
  ok('zeile leer', zeile('p', 'h', [], '2026-12-17'), 'p\th\t-\t2026-12-17');
  console.log(`cj_video_vorrat Selbsttest: ${n - f}/${n} grün`);
  return f;
}

// ---------------------------------------------------------------- Lauf
const istHaupt = import.meta.url === `file://${process.argv[1]}` || (process.argv[1] || '').endsWith('cj_video_vorrat.mjs');
if (istHaupt) {
  if (process.env.VORRAT_TEST === '1' || process.argv.includes('--test')) process.exit(selbsttest() ? 1 : 0);
  await lauf();
}

async function lauf() {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const SHOP = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';
  const MAX = parseInt(process.env.VORRAT_MAX || '200', 10);
  const SEITEN = parseInt(process.env.VORRAT_SEITEN || '40', 10);
  const NEU_TAGE = parseInt(process.env.NEU_TAGE || '60', 10), URL_TAGE = parseInt(process.env.URL_TAGE || '45', 10);
  const DRY = process.env.DRY === '1';
  const heute = new Date().toISOString().slice(0, 10);
  const TOK = (process.env.SHOPIFY_ADMIN_TOKEN || (fs.existsSync('/tmp/cj_shop_token.txt') ? fs.readFileSync('/tmp/cj_shop_token.txt', 'utf8') : '')).trim();
  if (!TOK) { console.log('VORRAT: kein Shopify-Token → No-op'); return; }
  const k2 = (() => { try { return JSON.parse(fs.readFileSync('/tmp/cj_konten_token.json', 'utf8'))['2'].accessToken || ''; } catch { return ''; } })();
  const k1 = (() => { try { return JSON.parse(fs.readFileSync('/tmp/cj_token.json', 'utf8')).accessToken || ''; } catch { return ''; } })();
  const konto = process.env.CJ_KONTO === '1' ? '1' : process.env.CJ_KONTO === '2' ? '2' : (k2 ? '2' : '1');
  const CJT = (konto === '2' ? k2 : k1) || '';
  if (!CJT) { console.log(`VORRAT: kein CJ-Token für Konto ${konto} → No-op`); return; }
  let takt;
  // 27.12.2026: Gratis-Eingang — die Video-Frage kostet 0 Punkte, die Punkte-Reserve hielt sie seit dem 22.12. trotzdem an
  if (konto === '1') takt = (await import('./cj_takt.mjs')).taktGratis;
  else { let letzt = 0; takt = async () => { const w = letzt + 1500 - Date.now(); if (w > 0) await sleep(w); letzt = Date.now(); }; }

  // ---- bekannte Antworten
  const erste = f => { try { return fs.readFileSync(f, 'utf8').split('\n').map(z => z.split('\t')[0].trim()).filter(Boolean); } catch { return []; } };
  const istPidForm = p => /^\d{15,}$/.test(p) || /^[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}$/i.test(p);
  const keinVideo = new Set(erste('dropship/_cj_reel_kein_video.txt').filter(istPidForm));
  const gebaut = new Set(erste('dropship/_cj_reel_gebaut.txt'));
  const tor = new Set(erste('dropship/_reel_tor_abgelehnt.txt'));
  const bf = new Set((() => { try { return fs.readFileSync('dropship/_cj_video_backfill.txt', 'utf8').split('\n').map(z => z.split('\t')[0].trim()).filter(Boolean); } catch { return []; } })());
  const vorrat = vorratLesen(fs.existsSync(VORRAT) ? fs.readFileSync(VORRAT, 'utf8') : '');
  const PID_CACHE = pidSpeicher({ abgeleitet: true });
  const cjPidAus = sku => { const rest = String(sku || '').trim().replace(/^CJ-/i, '').trim(); if (PID_CACHE[rest]) return PID_CACHE[rest];
    const k = (/^CJ-([0-9A-Za-z-]{10,})/.exec(String(sku || '').trim()) || [])[1] || ''; return k && istPidForm(k) ? k : ''; };
  const VERBOTEN = /kost[uü]m|erotik|sex|dildo|vibrator|messer|klinge|schwert|tabak|vape|e-?zigarette|waffe|airsoft/i;
  const sperr = tags => (tags || []).some(t => /-nicht-bewerben$|^nur-onlineshop$|^18plus$|^erotik$|^refurbished$|^kostu?e?m$/i.test(String(t)));

  async function gql(q, v) {
    for (let a = 0; a < 6; a++) {
      try {
        const r = await fetch(`https://${SHOP}/admin/api/2026-01/graphql.json`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': TOK }, body: JSON.stringify({ query: q, variables: v }) });
        const j = await r.json();
        if (j.data) return j;
        if (JSON.stringify(j.errors || '').includes('hrottl')) { await sleep(4000); continue; }
        console.log('  gql:', JSON.stringify(j.errors || j).slice(0, 160)); return null;
      } catch { await sleep(2000); }
    }
    return null;
  }
  // → {urls:[]} (Erfolg, evtl. leer) · {fehler} · wirft bei Punkte-/Konto-Sperre
  async function cjVideos(pid) {
    let letzter = 'keine Antwort';
    for (let a = 0; a < 3; a++) {
      await takt();
      try {
        const r = await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/queryVideosByProductId', { method: 'POST', headers: { 'CJ-Access-Token': CJT, 'Content-Type': 'application/json' }, body: JSON.stringify({ productId: String(pid) }) });
        const j = await r.json();
        if (Number(j?.code) === 1600200 || /QPS/i.test(String(j?.message || ''))) { letzter = 'Drossel'; await sleep(5000 * (a + 1)); continue; }
        if (Number(j?.code) === 16900500) throw new Error('CJ-Punkte erschöpft (16900500)');
        if (Number(j?.code) === 200 || Number(j?.code) === 0) {
          const d = Array.isArray(j.data) ? j.data : [];
          return { urls: [...new Set(d.filter(x => x && x.videoUrl).sort((x, y) => (y.videoSize || 0) - (x.videoSize || 0)).map(x => x.videoUrl))] };
        }
        return { fehler: `code ${j?.code} ${String(j?.message || '').slice(0, 50)}` };
      } catch (e) { if (/erschöpft/.test(String(e))) throw e; letzter = String(e.message || e).slice(0, 50); await sleep(3000); }
    }
    return { fehler: letzter };
  }

  const st = (() => { try { return JSON.parse(fs.readFileSync(STAND, 'utf8')); } catch { return { cursor: null, runden: 0 }; } })();
  const Q = `query($c:String){ products(first:100, after:$c, sortKey:CREATED_AT, reverse:true, query:"status:active tag:cj-real"){ pageInfo{hasNextPage endCursor} nodes{ id title handle tags mediaCount{count} priceRangeV2{minVariantPrice{amount}} variants(first:1){nodes{sku}} } } }`;
  let gefragt = 0, mit = 0, ohne = 0, fehler = 0, gesehen = 0, bekannt = 0, vorfilter = 0, seiten = 0, ohnePid = 0, stopp = '';
  const neu = [];
  const verarbeite = async nodes => {
    for (const n of nodes) {
      if (gefragt >= MAX) return;
      gesehen++;
      const pid = cjPidAus(n.variants.nodes[0]?.sku); if (!pid) { ohnePid++; continue; }   // 27.12.2026: ZÄHLEN, nie wortlos (fiel sieben Katalogrunden lang niemandem auf)
      if (!faellig(vorrat.get(pid), heute, NEU_TAGE, URL_TAGE)) { bekannt++; continue; }
      if (keinVideo.has(pid) || gebaut.has(pid) || tor.has(pid) || bf.has(n.id)) { bekannt++; continue; }
      if (parseFloat(n.priceRangeV2?.minVariantPrice?.amount || '0') < 14.9 || (n.mediaCount?.count || 0) < 2 || VERBOTEN.test(n.title) || sperr(n.tags)) { vorfilter++; continue; }
      gefragt++;
      const r = await cjVideos(pid);
      if (r.fehler) { fehler++; continue; }
      if (r.urls.length) mit++; else ohne++;
      const z = zeile(pid, n.handle, r.urls, heute);
      neu.push(z); vorrat.set(pid, { handle: n.handle, urls: r.urls, datum: heute });
      if (!DRY && neu.length % 20 === 0) { fs.appendFileSync(VORRAT, neu.splice(0).join('\n') + '\n'); }   // zwischendurch sichern (Container-Neustart)
    }
  };
  try {
    // 1) die neuesten zwei Seiten (Neuimporte)
    let c = null;
    for (let i = 0; i < 2 && gefragt < MAX; i++) {
      const r = await gql(Q, { c }); if (!r) break; seiten++;
      await verarbeite(r.data.products.nodes);
      if (!r.data.products.pageInfo.hasNextPage) break; c = r.data.products.pageInfo.endCursor;
    }
    // 2) Cursor über den Rest
    while (gefragt < MAX && seiten < SEITEN) {
      const r = await gql(Q, { c: st.cursor }); if (!r) break; seiten++;
      await verarbeite(r.data.products.nodes);
      const pi = r.data.products.pageInfo;
      if (gefragt >= MAX) break;          // Seite evtl. nicht fertig → Cursor bleibt (die erledigten pids sind im Ledger)
      if (!pi.hasNextPage) { st.cursor = null; st.runden = (st.runden || 0) + 1; console.log(`VORRAT: Katalogende — Runde ${st.runden}, Cursor vorn`); break; }
      st.cursor = pi.endCursor;
    }
  } catch (e) { stopp = String(e.message || e).slice(0, 80); }
  if (!DRY && neu.length) fs.appendFileSync(VORRAT, neu.join('\n') + '\n');
  st.stand = new Date().toISOString(); st.letzter = { gefragt, mit, ohne, fehler, ohnePid, gesehen, konto };
  if (!DRY) fs.writeFileSync(STAND, JSON.stringify(st));
  const allePos = [...vorrat.values()].filter(e => e.urls.length).length;
  console.log(`VORRAT${stopp ? ' (' + stopp + ')' : ''}: Konto ${konto} · ${seiten} Seiten, ${gesehen} Produkte · ${bekannt} schon bekannt · ${vorfilter} Vorfilter · ${ohnePid} ohne CJ-Nummer · CJ gefragt ${gefragt} → mit Video ${mit}, ohne ${ohne}, Fehler ${fehler} · Vorrat gesamt ${vorrat.size} (mit Video ${allePos})${DRY ? ' · DRY' : ''}`);
}
