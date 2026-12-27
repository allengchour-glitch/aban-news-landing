#!/usr/bin/env node
/* metricool_tiktok_post.mjs — postet GENAU EIN Reel aus automation/reels_seed.csv ueber Metricool
 * auf TikTok (Metricool ist TikTok-Partner und darf oeffentlich posten; unsere eigene TikTok-App
 * haengt seit 18.08. in der Pruefung).
 *
 * REGELN (GEHIRN 10, alle Schichten):
 *  · postLock() — EIN Lock fuer alle Poster (/tmp/ig_post.lock); seen()/mark() — EIN Ledger
 *    (_posted_media.txt, Video-Basename, PLATTFORMUEBERGREIFEND: ein Video, das auf IG/FB lief,
 *    geht NICHT auf TikTok; TikTok bekommt ein eigenes, noch nie gepostetes Reel).
 *  · nur status=ready; vor dem Post Zeile auf 'posting' (Claim), nach Erfolg 'posted-tiktok'.
 *    Der Meta-Poster nimmt nur 'ready' → keine Ueberschneidung.
 *  · Produkt muss ACTIVE und im Onlineshop sein (Reel-ID cjreel-<pid>), sonst kein Post.
 *  · Metricool bekommt NUR das Netzwerk tiktok. IG/FB bleiben beim Meta-Poster.
 *
 * ENV: METRICOOL_USER_TOKEN (oder /tmp/metricool.env mit METRICOOL_USER_TOKEN=…) ·
 *      METRICOOL_USER_ID (4801419) · METRICOOL_BLOG_ID (6227837, gemessen 23.09.) · MC_TZ (Europe/Zurich) ·
 *      VORLAUF_MIN (Default 10: Veroeffentlichung in N Minuten) · DRY=1 (zeigt den Body, plant und schreibt nichts)
 *      Direktlink (23.09., standardmaessig AUS, siehe dropship/DIREKTLINK.md): DIREKTLINK_TEXT=1 · DIREKTLINK_STICKER=1 ·
 *      DIREKTLINK=1 (beides) · MC_SMARTLINK_ID=<id>
 */
import { hashtagSet } from './lib/hashtags.mjs';
import { publishAt } from './lib/publish_at.mjs';
import { besteStunde, fensterLaden } from './lib/sperrfenster.mjs';   // 21.12.2026: ohne PUBLISH_AT nie eine Zeit im Sperrfenster des Netzes (YouTube 05:00–09:05)
import { fbText, mitFolgen } from './lib/fb_text.mjs';   // 07.10.: FB-eigener Text (klickbarer Link + Folge-Zeile)
import fs from 'node:fs';
import { trendTrack, trendMerken, videoDauer } from './lib/tt_trend.mjs';   // 18.10.2026: TikTok-Trendton (Commercial Music Library) ueber Metricool
import { verlaufLesen, musikSortieren } from './lib/musik_sortiert.mjs';   // 18.10.2026: kein Stueck zweimal hintereinander
import { gruppeAusVerlauf } from './lib/musik_ab.mjs';   // 15.12.2026: Musik-A/B — Trendton nur fuer Gruppe B
import { socialPause, pauseSchluessel } from './lib/social_pause.mjs';   // 13.10.: Anlass-Social-Sperre (Halloween-CJ 15.10.–01.11.)
import { stand as bildNetzeStand, bildReelErlaubt, gesperrteZaehlen, istBildReel, zielNetze, ersatzEntscheid, ersatzMerken, ersatzHeute, ERSATZ_MAX_TAG, zuerichTag, NETZ_GRUPPE } from './lib/bild_reel_netze.mjs';   // 03.12.2026: Plattform-Filter für Bild-Reels (A/B-Regel 2 je Kanal, fail-closed); 16.12.: Facebook getrennt + Ersatz-Regel
const _socialPause = pauseSchluessel();
import { socialTor } from './lib/social_tor.mjs';   // 22.12.2026 Social-Tor am Live-Produkt
import { familieSperre, planBelegung } from './lib/familie_abstand.mjs';
import { schreiben as queueSchreiben, schnappschuss as queueSchnappschuss, lesen as queueLesen } from './lib/queue_csv.mjs';
import { lock as postLock, seen as postSeen, mark as postMark, preisVeraltet, produktMerkenReel, nachVorrang, montageErst, montagePruefen, montageQuelle, juryPruefen, juryVorrang, modelSperre } from './post_guard.mjs';
// 22.09.: Adresse vor dem Post pruefen — 14 von 22 «ready»-Reels waren 404 (CDN-Dateien weg). 4xx → archived-deadurl.
import { execFileSync as _exf, spawnSync } from 'node:child_process';
const erreichbar = u => { try { const c = _exf('curl', ['-s', '-o', '/dev/null', '-w', '%{http_code}', '--max-time', '30', '-r', '0-1000', u], { encoding: 'utf8' }).trim(); return /^20[06]$/.test(c) ? true : c; } catch { return 'curl'; } };
function ersterErreichbare(liste, urlVon, statusSetzen) {
  for (const r of liste) {
    const e = erreichbar(urlVon(r)); if (e === true) return r;
    if (/^4\d\d$/.test(String(e))) { statusSetzen(r, 'archived-deadurl'); console.log(`   Adresse tot (${e}) → archived-deadurl: ${urlVon(r).slice(-50)}`); }
    else console.log(`   Adresse antwortet ${e} → uebersprungen: ${urlVon(r).slice(-50)}`);
  }
  return null;
}


const CSV = 'automation/reels_seed.csv';
const DRY = process.env.DRY === '1';
function tokenLesen() {
  if (process.env.METRICOOL_USER_TOKEN) return process.env.METRICOOL_USER_TOKEN.trim();
  try { const m = /METRICOOL_USER_TOKEN=([^\s'"]+)/.exec(fs.readFileSync('/tmp/metricool.env', 'utf8')); if (m) return m[1]; } catch {}
  return '';
}
const TOKEN = tokenLesen();
const USER = process.env.METRICOOL_USER_ID || '4801419';
const BLOG = process.env.METRICOOL_BLOG_ID || '6227837';   // 23.09.: simpleProfiles liefert Marke 6227837 (TikTok luxestyle.ch); 6394001 war eine unbelegte Altnotiz
const TZ = process.env.MC_TZ || 'Europe/Zurich';
const VORLAUF = parseInt(process.env.VORLAUF_MIN || '10', 10);
const BASE = 'https://app.metricool.com/api';
// 23.09.2026 «metricool maximal nutzen»: derselbe Poster bedient jetzt auch YouTube Shorts (NETZ=youtube).
// Metricool hat sechs Kanaele verbunden (FB, IG, TikTok, Pinterest, YouTube, Threads); YouTube lag brach.
// Threads bleibt aus (Hausregel 07.07.). Alle Wachen (Lock, Ledger, Produkt aktiv, Adresse) gelten je Netz.
const NETZ = (process.env.NETZ || 'tiktok').toLowerCase();
// 27.09.2026 (Betreiber «metricool push über sozial»): NETZ=instagram plant das Reel auf Instagram UND Facebook ueber
// Metricool — der Weg, wenn der Meta-Seiten-Token fehlt (frischer Container). Ein Video, zwei Kanaele desselben Konzerns,
// wie der Graph-Poster (IG + FB-Zwilling). Threads bleibt draussen (Hausregel 07.07.).
if (!['tiktok', 'youtube', 'instagram'].includes(NETZ)) { console.error(`NETZ=${NETZ} nicht unterstuetzt (tiktok|youtube|instagram)`); process.exit(1); }
const POSTED = `posted-${NETZ}`, FEHLER = `${NETZ}-fehler`;
// Beste Stunde aus Metricools eigener Auswertung (/v2/scheduler/besttimes/{netz}) statt «jetzt + 10 Min»:
// innerhalb der naechsten FENSTER_H Stunden die Stunde mit dem hoechsten Wert. Scheitert die Abfrage → jetzt + VORLAUF.
const FENSTER_H = parseInt(process.env.FENSTER_H || '6', 10);
async function besteZeit() {
  if ((process.env.PUBLISH_AT || '').trim()) return publishAt(VORLAUF * 60000);   // 18.10.2026: Vorlauf-Slot (automation/social_vorlauf.py) — Bestzeit-Suche entfällt
  const jetzt = Date.now() + VORLAUF * 60000;
  const wert = {};   // "wochentag-stunde" → Wert (Metricool: dayOfWeek 1=Mo … 7=So)
  try {
    const tag = d => d.toISOString().slice(0, 19);
    const r = await fetch(`${BASE}/v2/scheduler/besttimes/${NETZ}?userId=${USER}&blogId=${BLOG}&start=${tag(new Date(Date.now() - 28 * 86400000))}&end=${tag(new Date())}&timezone=${encodeURIComponent(TZ)}`, { headers: { 'X-Mc-Auth': TOKEN } });
    const j = await r.json();
    for (const d of j.data || []) for (const h of d.bestTimesByHour || []) wert[`${d.dayOfWeek}-${h.hourOfDay}`] = h.value;
  } catch (e) { console.log('   Bestzeit nicht lesbar → sofort:', String(e.message || e).slice(0, 80)); }
  // 21.12.2026 (Prüfer): dieselbe Wahl wie bisher, aber nie im Sperrfenster des Netzes — die Vorlauf-Drossel kann ablaufen, dann plant dieser Weg selbst
  const b = besteStunde({ jetzt, fensterH: FENSTER_H, wert, fenster: fensterLaden(NETZ), tz: TZ });
  if (b.quelle === 'bestzeit') console.log(`   Bestzeit ${NETZ}: Tag ${b.wd} ${b.hh}:05 (Wert ${b.v}, Fenster ${FENSTER_H} h)`);
  else if (b.quelle === 'fensterende') console.log(`   Sperrfenster ${NETZ}: «jetzt» liegt im Fenster → ${b.t.toISOString()} (Fensterende)`);
  return b.t;
}
if (!TOKEN && !DRY) { console.log('Kein METRICOOL_USER_TOKEN (Env oder /tmp/metricool.env) → No-op.'); process.exit(0); }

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
const esc = v => { v = String(v ?? ''); return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; };
const rows = queueLesen(CSV);   // 14.10.2026: geprüft gelesen — nie eine halb geschriebene Datei als Basis (Stummel-Zeilen)
const idx = Object.fromEntries(rows[0].map((h, i) => [h.trim(), i]));
// 14.10.2026: NIE die ganze Datei aus der Start-Kopie zurückschreiben — der Reel-Motor hängt währenddessen Zeilen an
// (8 fertige Reels verloren). queue_csv setzt nur die EIGENEN Änderungen in den frischen Stand (Sperre + 3-Wege).
let _queueBasis = queueSchnappschuss(rows);
const writeLedger = () => { queueSchreiben(CSV, _queueBasis, rows); _queueBasis = queueSchnappschuss(rows); };
const get = (r, k) => (r[idx[k]] || '').trim();

// 23.09.2026 PRUEFEN=1: Nachmessen statt glauben. «posted-tiktok» hiess bisher nur «bei Metricool GEPLANT»
// (der erste Post 380476730 wurde erst per Hand im Planer nachgelesen). Dieser Modus liest den Planer fuer
// alle Zeilen mit post_url `metricool:<id>` ohne TikTok-Adresse: PUBLISHED → `metricool:<id> tiktok:<url>`;
// ERROR/FAILED → status `tiktok-fehler` + Grund in post_url (Ampel meldet es; kein stiller Fehlschlag).
// Zeilen, die aelter als 2 h geplant und noch nicht veroeffentlicht sind, werden als «offen» gemeldet.
if (process.env.PRUEFEN === '1') {
  if (!TOKEN) { console.log('PRUEFEN: kein Token → No-op.'); process.exit(0); }
  // 16.12.2026: NETZ=instagram prüft auch Bild-Reels, die NUR auf Facebook geplant wurden (status posted-facebook, Bild-Reel-Regel Facebook getrennt).
  const _pruefStatus = NETZ === 'instagram' ? [POSTED, 'posted-facebook'] : [POSTED];
  const offen = rows.slice(1).filter(r => _pruefStatus.includes(get(r, 'status')) && /^metricool:\d+$/.test(get(r, 'post_url')));
  if (!offen.length) { console.log(`PRUEFEN: keine ungeprueften ${NETZ}-Posts.`); process.exit(0); }
  const tag = d => d.toISOString().slice(0, 10);
  const von = new Date(Date.now() - 4 * 86400000), bis = new Date(Date.now() + 2 * 86400000);
  const r = await fetch(`${BASE}/v2/scheduler/posts?userId=${USER}&blogId=${BLOG}&start=${tag(von)}T00:00:00&end=${tag(bis)}T23:59:59&timezone=${encodeURIComponent(TZ)}`, { headers: { 'X-Mc-Auth': TOKEN } });
  if (!r.ok) { console.error(`PRUEFEN: Planer antwortet ${r.status}`); process.exit(1); }
  const j = await r.json();
  const posts = Array.isArray(j) ? j : (j.data || j.posts || []);
  const byId = new Map(posts.map(p => [String(p.id), p]));
  let ok = 0, fehler = 0, wartet = 0;
  for (const row of offen) {
    const mid = get(row, 'post_url').split(':')[1];
    const p = byId.get(mid);
    if (!p) { console.log(`   ${get(row, 'id')}: Metricool-Post ${mid} nicht im Planer-Fenster → offen`); wartet++; continue; }
    const _pn = get(row, 'status') === 'posted-facebook' ? 'facebook' : NETZ;
    const prov = (p.providers || []).find(x => x.network === _pn) || {};
    const st = String(prov.status || p.status || '').toUpperCase();
    if (st === 'PUBLISHED' && prov.publicUrl) { row[idx.post_url] = `metricool:${mid} ${_pn}:${prov.publicUrl}`; ok++; console.log(`   ✅ ${get(row, 'id')} veroeffentlicht: ${prov.publicUrl}`); }
    else if (/ERROR|FAIL|REJECT|CANCEL/.test(st)) { row[idx.status] = FEHLER; row[idx.post_url] = `metricool-fehler:${mid} ${st} ${String(prov.detailedStatus || prov.error || '').slice(0, 120)}`; fehler++; console.log(`   ⚠️ ${get(row, 'id')} FEHLER: ${st} ${prov.detailedStatus || ''}`); }
    else {
      // 24.09.: «ueberfaellig» misst ab dem GEPLANTEN Sendetermin (publicationDate aus dem Planer), nicht ab der Planung —
      // Bestzeit-Posts (z. B. 10:05 CH) standen sonst um 06:00 als «2.1 h ueberfaellig» im Log, obwohl nichts offen war.
      const pd = p.publicationDate && (p.publicationDate.dateTime || p.publicationDate);
      const termin = pd ? Date.parse(String(pd).replace(' ', 'T')) : Date.parse(get(row, 'posted_at') || 0);
      const seit = (Date.now() - termin) / 3600000; wartet++;
      const lage = seit < 0 ? `Termin in ${(-seit).toFixed(1)} h` : `${seit.toFixed(1)} h nach Termin${seit > 2 ? ' ⚠️ ueberfaellig' : ''}`;
      console.log(`   ${get(row, 'id')}: ${st || 'ohne Status'} (${lage})`);
    }
  }
  if (ok || fehler) writeLedger();
  console.log(`PRUEFEN: ${ok} veroeffentlicht, ${fehler} Fehler, ${wartet} offen`);
  process.exit(fehler ? 2 : 0);
}

// Kandidat: ready, Video noch nirgends gepostet, NICHT stumm (TikTok ohne Ton wirkt tot — Plan 26.08.:
// stumme Marken-Videos bekommen den Trend-Sound in der TikTok-App, nicht ueber Metricool). Produkt-Reels
// (cjreel-*, mit Musik aus der ffmpeg-Pipeline) zuerst, Marken-Videos danach.
// 03.12.2026: Bild-Reels (bildreel-…) nur auf Kanälen, auf denen die A/B-Regel 2 sie noch zulässt (Stand aus automation/bild_reel_auswahl.py stand(), Datei
// dropship/_bild_reel_netze_aus.json; Stand fehlt/älter 48 h/Lernstand fehlt = fail-closed: Bild-Reels auf keinem Netz). CJ-Video-Reels (cjreel-…) unberührt.
const _bildNetze = bildNetzeStand();
const _basis = r => get(r, 'status') === 'ready' && get(r, 'video_url') && !postSeen(get(r, 'video_url')) && !/stumm/i.test(get(r, 'video_url'))
  && !socialPause({ id: get(r, 'id'), caption: get(r, 'caption') }, _socialPause);   // 13.10. Anlass-Sperre (TikTok/YouTube/IG über Metricool)
// 16.12.2026 (Bild-Reel-Regel, lib/bild_reel_netze.mjs): NETZ=instagram bedient zwei Kanäle (Instagram + Facebook), die jetzt GETRENNT bewertet werden —
// ein Bild-Reel darf «nur Facebook» geplant werden, wenn Instagram gesperrt ist. ERSATZ: liegt KEIN Video-Reel im Vorrat, darf auf einem gesperrten Kanal
// höchstens 1 Bild-Reel je Veröffentlichungstag (Zürich) den Slot füllen (nur Kanäle mit Bild-Median ≥ 0,3 × Video, Liste `ersatz` im Stand).
const _videoVorrat = rows.slice(1).filter(r => _basis(r) && !istBildReel(get(r, 'id'))).length;
const _pubTag = zuerichTag((() => { const t = Date.parse((process.env.PUBLISH_AT || '').trim()); return isFinite(t) ? t : Date.now() + VORLAUF * 60000; })());
const _ersatzFrei = new Set();
for (const n of NETZ_GRUPPE[NETZ] || [NETZ]) {
  const e = ersatzEntscheid({ netz: n, st: _bildNetze, videoVorrat: _videoVorrat, tag: _pubTag });
  if (e.ok) { _ersatzFrei.add(n); console.log(`   Ersatz frei — ${e.grund}`); }
}
// 22.12.2026 Abwechslung (lib/familie_abstand.mjs): höchstens 1 Video je Produktfamilie und Tag/Kanal, 2 in 3 Tagen — gegen den Vorlauf-Plan.
const _termin = (() => { const t = Date.parse((process.env.PUBLISH_AT || '').trim()); return new Date(isFinite(t) ? t : Date.now() + VORLAUF * 60000).toISOString().replace('.000Z', 'Z'); })();
const _belegt = planBelegung(NETZ, _termin);
let _famAus = 0;
const passt = r => { if (!_basis(r) || !zielNetze(get(r, 'id'), NETZ, _bildNetze, _ersatzFrei).length) return false;
  if (familieSperre(get(r, 'caption'), NETZ, _termin, _belegt)) { _famAus++; return false; } return true; };
for (const n of NETZ_GRUPPE[NETZ] || [NETZ]) {
  const _bn = gesperrteZaehlen(rows.slice(1).filter(r => get(r, 'status') === 'ready'), r => get(r, 'id'), n, _bildNetze);
  if (_bn) console.log(`   Bild-Reel-Filter: ${_bn} Bild-Reel(s) auf ${n} nicht erlaubt (${_bildNetze.ok ? 'A/B-Regel 2' : _bildNetze.grund})${_ersatzFrei.has(n) ? ' — Ersatz heute frei' : ''} — bleiben ready für andere Netze`);
}
const _alle = rows.slice(1).filter(passt);
if (_famAus) console.log(`   Abwechslungs-Regel: ${_famAus} Reel(s) derselben Produktfamilie am ${_termin.slice(0, 10)} zurückgestellt (bleiben ready)`);
const _reihe = montageErst(nachVorrang([..._alle.filter(r => /raw\.githubusercontent/.test(get(r, 'video_url'))), ..._alle.filter(r => !/raw\.githubusercontent/.test(get(r, 'video_url')) && /^cjreel-/.test(get(r, 'id'))), ..._alle.filter(r => !/raw\.githubusercontent/.test(get(r, 'video_url')) && !/^cjreel-/.test(get(r, 'id')))], r => get(r, 'caption')), r => get(r, 'id'));   // 25.09. Saison-Vorrang (Herbst) zuerst
// 09.10.2026 (Betreiber «fb, zeige weniger asiaten»): Instagram+Facebook bekommen zuerst Reels, die das PRODUKT zeigen —
// Reels mit Gesicht in ≥ max_anteil der Bilder (reel_gesicht.py, gleich wessen Gesicht) werden hinten angestellt, nicht gesperrt.
// Nach Herkunft/Aussehen wird nicht sortiert. Regel data/kanal_formate.json → reel_gesicht.
{
  let _rg = {}; try { _rg = JSON.parse(fs.readFileSync(new URL('./data/kanal_formate.json', import.meta.url), 'utf8')).reel_gesicht || {}; } catch {}
  if ((_rg.netze || []).includes(NETZ)) {
    const _g = new Map(); try { for (const z of fs.readFileSync(new URL('../dropship/_reel_gesicht.tsv', import.meta.url), 'utf8').split('\n')) { const [id, a] = z.split('\t'); if (id && a) _g.set(id, +a); } } catch {}
    const _hinten = r => (_g.get(get(r, 'id')) ?? 0) >= (_rg.max_anteil ?? 0.3);
    const _vorn = _reihe.filter(r => !_hinten(r)), _rest = _reihe.filter(_hinten);
    if (_rest.length) console.log(`   Gesicht-Regel: ${_rest.length} Model-Reel(s) hinten angestellt (${NETZ})`);
    _reihe.splice(0, _reihe.length, ..._vorn, ..._rest);
  }
}
// 18.10.2026 Betreiber «immer das gleiche ist nervend»: nicht blind das naechste ready-Reel, sondern eines, dessen Musik nicht gerade lief
// (Stueck wie das zuletzt gepostete +100, unter den letzten 2 dieses Netzes +50, gleiches Stueck+Fenster in 14 Tagen +20; stabil, nur die ersten 15).
{
  const _gp = rows.slice(1).filter(r => /^posted/.test(get(r, 'status')) && get(r, 'posted_at'))
    .map(r => ({ id: get(r, 'id'), netz: get(r, 'status') === 'posted-ig-fb' ? 'instagram' : (get(r, 'status').split('-')[1] || NETZ), t: Date.parse(get(r, 'posted_at')) })).filter(g => isFinite(g.t));
  const _ms = musikSortieren(_reihe, { id: r => get(r, 'id'), gepostet: _gp, netz: NETZ, verlauf: verlaufLesen(new URL('../social/_musik_verlauf.txt', import.meta.url).pathname) });
  if (_ms.bewegt) console.log('   ' + _ms.info);
}
// DRY schreibt nichts (23.09.: vorher setzte schon der DRY-Lauf tote Adressen auf archived-deadurl).
// 01.12.2026: wie meta_reel_post.mjs (seit 05.10.) — sind ALLE Bild-Jurys leer, gehen Kandidaten mit gültigem ok-Urteil im Cache (API oder Sitzung,
// automation/jury_sitzung.py) nach vorn. Ohne das blockierte ein Reel OHNE Urteil an der Spitze TikTok/YouTube stundenlang (GEMESSEN 01.12. 15:00–21:50 UTC:
// «Kandidat übersprungen» jeden Durchlauf, obwohl ein Reel mit Note 8.83 im Cache wartete). Ist das Kontingent frei, bleibt die Reihenfolge unverändert.
const cand = ersterErreichbare(juryVorrang(_reihe, r => get(r, 'video_url') || ''), r => get(r, 'video_url'), (r, st) => { if (DRY) return; r[idx.status] = st; writeLedger(); });
// 05.10.2026: Exit 3 statt 0 — «kein Kandidat» ist KEIN Post. Mit 0 setzte social_autopilot.sh die Kanal-Marke (TikTok 8 h,
// YouTube 12 h), als waere gepostet worden: 04.10. 20:13 YouTube «Nichts faellig» → naechster Versuch erst 08:13, obwohl um
// 20:17 neun Reels wieder ready waren (Ampel: YouTube 23,8 h ohne Post). Mit 3 bleibt die Marke alt, der 15-Minuten-Takt
// nimmt das naechste ready-Reel, sobald es da ist.
if (!cand) { console.log(`Nichts faellig: kein ready-Reel, dessen Video noch nirgends gepostet wurde (${NETZ}; Marke bleibt alt, Exit 3).`); process.exit(3); }

// 27.09.2026: Ohne Shop-Token (frischer Container, SHOPIFY_CLIENT_* nicht in der Umgebung) lag TikTok/YouTube 37 h still,
// obwohl der Metricool-Zugang da war. Ersatz: die OEFFENTLICHE Produktseite /products/<handle>.js — 200 + available =
// veroeffentlicht und kaufbar, Preise in Rappen. Handle aus der Caption (wie social_queue_saeubern). Strenger als der
// Token-Weg: ohne Handle oder bei Fehler KEIN Post (Exit 3), und ein 404 schreibt nichts ins Ledger — unsere IP kann
// eine veraltete Cache-Kopie sehen, ein Urteil «existiert nicht mehr» faellt deshalb nur mit Token.
function storefrontPruefung(caption) {
  // 27.09.2026 (von der Play-Store-App-Session gelernt): die Shopify STOREFRONT API liest ohne Token, frisch vom
  // Ursprung (myshopify-Domain, kein Bot-Cache unserer IP, keine 429 der Storefront-Seiten) — availableForSale + Preise.
  const m = /\/products\/([a-z0-9][a-z0-9-]*)/i.exec(caption || '');
  if (!m) return { ok: false, grund: 'kein Shop-Token und kein Produkt-Link in der Caption' };
  const q = JSON.stringify({ query: `{ product(handle:"${m[1]}"){ availableForSale onlineStoreUrl priceRange{ minVariantPrice{ amount } maxVariantPrice{ amount } } } }` });
  for (let a = 0; a < 3; a++) {
    const r = spawnSync('curl', ['-s', '--max-time', '25', '-H', 'Content-Type: application/json', '-d', q,
      'https://au3j0y-hq.myshopify.com/api/2025-07/graphql.json'], { encoding: 'utf8' });
    try {
      const d = JSON.parse(r.stdout || '');
      if (d && d.data) {
        const p = d.data.product;
        if (!p) return { ok: false, grund: 'Storefront API: Produkt nicht veroeffentlicht (ohne Token, kein Urteil)' };
        return { ok: !!p.availableForSale, grund: `Storefront API ${p.availableForSale ? 'kaufbar' : 'nicht verfuegbar'} (ohne Token)`,
                 url: p.onlineStoreUrl || `https://luxestyle.ch/products/${m[1]}`,
                 min: parseFloat(p.priceRange.minVariantPrice.amount), max: parseFloat(p.priceRange.maxVariantPrice.amount) };
      }
    } catch {}
    spawnSync('sleep', [String(5 * (a + 1))]);
  }
  return { ok: false, grund: 'Storefront API nicht erreichbar (ohne Token, kein Urteil)' };
}

// Produkt noch kaufbar? (gleiche Regel wie meta_reel_post.mjs)
async function produktAktiv(postId) {
  // 23.09.2026: v2-Reels tragen die CJ-pid (18–19-stellig oder UUID), v1 die Shopify-ID (13–14-stellig) — siehe meta_reel_post.
  // 13.10.2026: Bild-Reels (bildreel-<Shopify-Handle>, reel/bild_reel.py) wie in meta_reel_post.mjs über den Handle prüfen.
  // Vorher fielen sie hier auf «keine Produkt-ID» = ok:true — TikTok + YouTube posteten sie OHNE Status-/Preisprüfung.
  const bh = /^bildreel-([a-z0-9-]+)$/.exec(postId || '');
  const m = bh ? [null, 'handle'] : /^cjreel-([0-9A-Za-z-]{6,})$/.exec(postId || '');
  const istShopifyId = !bh && /^\d{12,15}$/.test(m ? m[1] : '');
  if (!m) return { ok: true, grund: 'keine Produkt-ID im Reel-Namen' };
  const shop = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';
  const tok = (process.env.SHOPIFY_ADMIN_TOKEN || (fs.existsSync('/tmp/cj_shop_token.txt') ? fs.readFileSync('/tmp/cj_shop_token.txt', 'utf8') : '')).trim();
  if (!tok) return storefrontPruefung(get(cand, 'caption'));
  for (let a = 0; a < 3; a++) {
    try {
      const r = await fetch(`https://${shop}/admin/api/2026-01/graphql.json`, { method: 'POST',
        headers: { 'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: bh
          ? `{ products(first:1, query:"handle:${bh[1]}"){ nodes{ id handle status onlineStoreUrl priceRangeV2{ minVariantPrice{ amount } maxVariantPrice{ amount } } title tags } } }`
          : istShopifyId
          ? `{ product(id:"gid://shopify/Product/${m[1]}"){ title tags id handle status onlineStoreUrl priceRangeV2{ minVariantPrice{ amount } maxVariantPrice{ amount } } } }`
          : `{ products(first:1, query:"sku:CJ-${m[1]}"){ nodes{ title tags id handle status onlineStoreUrl priceRangeV2{ minVariantPrice{ amount } maxVariantPrice{ amount } } } } }` }) });
      const d = await r.json();
      const p = istShopifyId ? (d && d.data && d.data.product) : ((d && d.data && d.data.products && d.data.products.nodes && d.data.products.nodes[0]) || (d && d.data ? null : undefined));
      if (p === null) return { ok: false, grund: 'Produkt existiert nicht mehr' };
      if (bh && p && p.handle !== bh[1]) return { ok: false, grund: 'Produkt existiert nicht mehr (Handle anders)' };
      if (p) return { ok: p.status === 'ACTIVE' && !!p.onlineStoreUrl, grund: `status ${p.status}, onlineStoreUrl ${p.onlineStoreUrl ? 'ja' : 'nein'}`, url: p.onlineStoreUrl || '', min: parseFloat(p.priceRangeV2?.minVariantPrice?.amount || 'NaN'), max: parseFloat(p.priceRangeV2?.maxVariantPrice?.amount || 'NaN'), gid: p.id || '', handle: p.handle || '', title: p.title || '', tags: p.tags || [] };
    } catch {}
    await new Promise(r => setTimeout(r, 2000 * (a + 1)));
  }
  return { ok: false, grund: 'Shopify nicht erreichbar' };
}
const pa = await produktAktiv(get(cand, 'id'));
if (!pa.ok) {
  console.error(`⛔ Kein Post — Produkt nicht kaufbar/pruefbar (${pa.grund}): ${get(cand, 'id')}`);
  if (!DRY && /nicht mehr|status DRAFT|status ARCHIVED|onlineStoreUrl nein/.test(pa.grund)) { cand[idx.status] = 'produkt-nicht-aktiv'; writeLedger(); }
  // 26.09.2026: Exit 3 statt 0 — «übersprungen, kein Post» (dieselbe Regel wie meta_reel_post.mjs seit 23.09.). Mit 0 setzte
  // social_autopilot.sh die 12-h-Marke, als waere gepostet worden: TikTok + YouTube lagen 25.09. 15:10 und 26.09. 04:08 je
  // einen ganzen Termin still, obwohl 17 postbare Reels warteten.
  process.exit(3);
}
// 22.12.2026 Social-Tor am LIVE-Produkt (Titel + Tags aus dem Shop; die Queue-Zeile wurde oben schon am Caption-Text geprueft)
{ const tg = pa.title ? socialTor({ titel: pa.title, handle: pa.handle, tags: pa.tags }) : '';
  if (tg) { console.error(`⛔ Kein Post — Social-Tor (${tg}): ${get(cand, 'id')}`); if (!DRY) { cand[idx.status] = 'social-tor-skip'; writeLedger(); } process.exit(3); } }
{ const pv = preisVeraltet(get(cand, 'caption'), pa.min, pa.max);   // 24.09.2026: eingebrannter Preis ≠ Live-Preis
  if (pv) { console.error(`⛔ Kein Post — Preis veraltet (${pv}): ${get(cand, 'id')}`); if (!DRY) { cand[idx.status] = 'preis-veraltet-skip'; writeLedger(); } process.exit(3); } }   // 3 = uebersprungen (s. oben)
// 27.09.2026 Betreiber «mache keine billige einfache post, jeder soll ein meisterwerk sein»: Meisterwerk-Tor an der
// fertigen Datei (Format, Dauer, Ton, Bewegung in der 1. Sekunde, Standbild-Anteil). Gemessen: 3 von 11 wartenden und
// 8 von 14 geposteten Reels hatten einen stehenden Einstieg — genau die Klasse, die TikTok (Ø 1,8 s von 11 s) verliert.
if (/^montage-/.test(get(cand, 'id') || '')) {   // 28.09.2026: Sammelvideo — alle 6 Bildpreise gegen den Shop
  const mp = montagePruefen(get(cand, 'video_url'));
  if (!mp.ok) { console.error(`⛔ Kein Post — Sammelvideo-Preise: ${mp.grund}`); if (!DRY) { cand[idx.status] = 'montage-preis-skip'; writeLedger(); } process.exit(3); }
  console.log(`  Sammelvideo: ${mp.grund}`);
}
{ const vu = get(cand, 'video_url'); const lm = /\/social\/reels\/([^/?#]+\.mp4)/.exec(vu);
  const quelle = montageQuelle(vu) || (lm && fs.existsSync(`social/reels/${lm[1]}`) ? `social/reels/${lm[1]}` : vu);
  const t = spawnSync('python3', ['automation/meisterwerk_tor.py', quelle], { encoding: 'utf8', timeout: 240000,
    env: { ...process.env, PREIS_SOLL: [...String(get(cand, 'caption') || '').matchAll(/CHF\s*(\d{1,4}[.,]\d{2})/g)].map(m => m[1]).join(',') } });   // 27.09.: Bildpreis = Caption-Preis
  if (t.status !== 0) {
    const zeile = (t.stdout || '').trim().split('\n').pop() || (t.stderr || '').slice(-120);
    console.error(`⛔ Kein Post — Meisterwerk-Tor: ${zeile.slice(0, 220)}`);
    if (!DRY && t.status === 4) { cand[idx.status] = 'meisterwerk-tor-skip'; writeLedger(); }
    process.exit(3);   // 3 = uebersprungen: naechster Durchlauf nimmt das naechste Reel
  }
  // 28.09.2026 Betreiber «mache jede post ein meisterwerk … jetzt hast du gemini» · «vision ai»: das Tor misst, die Jury SIEHT
  // (Fremdtext/Wasserzeichen, falsches Produkt, Hook ≠ Produkt, billige Wirkung). Kein Urteil (Exit 2) = kein Post, keine Marke.
  // 30.09.2026 Betreiber «immer sie markieren und auch andere orte»: Model-Material nur mit @tatjanalarsinamoira (post_guard.modelSperre)
  { const ms = modelSperre([quelle, get(cand, 'video_url')], get(cand, 'caption')); if (ms) { console.error('⛔ Kein Post —', ms); process.exit(3); } }
  const j = juryPruefen(quelle, get(cand, 'caption'), 'reel');
  if (j.status !== 0) {
    console.error(`⛔ Kein Post — Gemini-Jury: ${j.info}`);
    if (!DRY && j.status === 4) { cand[idx.status] = 'jury-skip'; writeLedger(); }
    process.exit(3);
  }
  console.log(`  Gemini-Jury: ${j.info}`); }
const id = get(cand, 'id'), url = get(cand, 'video_url'), tags = get(cand, 'hashtags');
// 16.12.2026: Zielkanäle dieses Reels (Bild-Reel: nur erlaubte Kanäle + freie Ersatz-Kanäle; Video-Reel: alle Kanäle der Gruppe)
const ziele = zielNetze(id, NETZ, _bildNetze, _ersatzFrei);
const ersatzNetze = istBildReel(id) ? ziele.filter(n => !bildReelErlaubt(id, n, _bildNetze)) : [];
if (NETZ === 'instagram' && ziele.length < 2) console.log(`  Bild-Reel-Regel: nur ${ziele.join(' + ')} (${(NETZ_GRUPPE.instagram).filter(n => !ziele.includes(n)).join(' + ')} gesperrt, A/B-Regel 2)`);
for (const n of ersatzNetze) console.log(`  Ersatz: kein Video im Vorrat → Bild-Reel auf ${n} (${_pubTag}, Kappe 1/Tag)`);
const POSTED_ZIEL = NETZ === 'instagram' && !ziele.includes('instagram') ? 'posted-facebook' : POSTED;
// ── 18.10.2026 Betreiber «tiktok trends musik»: TikTok-Beitraege bekommen einen Titel aus TikToks Commercial Music Library
//  (Metricool tiktokData.music), der eingebrannte eigene Ton wird mit originalVolume 0 stumm gestellt. Standard AUS (TT_TREND=1),
//  bis ein begleiteter Pilot belegt hat, dass TikTok den Titel uebernimmt (Seite: music.original=false). Jeder Fehler → wie bisher.
let trend = null;
const _stimmeReel = (() => { try { return !!verlaufLesen(new URL('../social/_musik_verlauf.txt', import.meta.url).pathname).get(id)?.stimme; } catch { return false; } })();
// 15.12.2026 (Musik-Workflow Schritt 5): A/B-Test — Gruppe B (Hash Warengruppe|Produkt-ID, lib/musik_ab.mjs) bekommt den Trendton,
// Gruppe A behaelt die eigene Musik. Ohne Verlaufszeile/Produkt-ID = keine Gruppe = eigene Musik. MUSIK_AB=0 = wie vorher (alle Trendton).
// Auswertung: tools/musik_ab_auswertung.py (Ergebnis erst ab n ≥ 30 je Gruppe und ≥ 0,3 s Unterschied).
const _abGruppe = (NETZ === 'tiktok' && process.env.TT_TREND === '1' && process.env.MUSIK_AB !== '0')
  ? (() => { try { return gruppeAusVerlauf(new URL('../social/_musik_verlauf.txt', import.meta.url).pathname, id); } catch { return null; } })() : 'B';
if (NETZ === 'tiktok' && process.env.TT_TREND === '1' && (_stimmeReel || /^montage-/.test(id))) {
  console.log(`  Trendton uebersprungen: ${_stimmeReel ? 'Reel traegt eine Sprecherstimme' : 'Sammelvideo (Montage)'} — originalVolume 0 wuerde sie stummschalten`);
} else if (NETZ === 'tiktok' && process.env.TT_TREND === '1' && _abGruppe !== 'B') {
  console.log(`  Musik-A/B: Gruppe ${_abGruppe || 'ohne Zuteilung'} → eigene Musik (kein Trendton)`);
} else if (NETZ === 'tiktok' && process.env.TT_TREND === '1') {
  console.log('  Musik-A/B: Gruppe B → Trendton');
  try {
    const sek = videoDauer(url);
    trend = await trendTrack({ token: TOKEN, user: USER, blog: BLOG, reelId: id, videoSek: sek, ledger: 'social/_tt_trend_verlauf.txt' });
    if (trend) console.log(`  Trendton: ${trend.info}`);
  } catch (e) { console.error('  Trendton: Fehler → ohne Musik:', String(e.message || e).slice(0, 160)); trend = null; }
}
// ── 23.09.2026 Paket «direktlink» — VORBEREITET, standardmaessig AUS. Ohne die Schalter bleibt der Body byte-gleich.
//  DIREKTLINK_TEXT=1: die Caption-Zeile «🔗 luxestyle.ch/products/… (Link in Bio)» ist auf TikTok FALSCH (Profil ohne
//    bioLink, gemessen 23.09.; Kanarienvogel: nike/gymshark tragen bioLink im selben HTML) und auf YouTube ebenso →
//    TikTok: Adresse ohne «(Link in Bio)»; YouTube: volle https-Adresse (in Shorts-Beschreibungen nicht klickbar, lesbar).
//  DIREKTLINK_STICKER=1: tiktokData.articleLink {url,title≤35} — laut Metricool-OpenAPI (ScheduledPostTikTokArticleLink)
//    «an external URL shown as a link sticker on the video», also fuer Videos vorgesehen. Ob TikTok ihn fuer
//    @luxestyle.ch (Privatkonto: commerceUser false, 553 Follower, gemessen 23.09.) anzeigt, ist UNBELEGT →
//    erst EIN begleiteter Post, danach PRUEFEN=1 (Status/detailedStatus) und Sichtprobe in der App.
//  DIREKTLINK=1 schaltet beide ein. MC_SMARTLINK_ID=<id> haengt zusaetzlich smartLinkData {targetUrl, ids} an — nur
//    sinnvoll, wenn die SmartLink-Seite aus linkinbio_sync.mjs existiert (gemessen 23.09.: 0 SmartLinks); Metricool
//    verknuepft SmartLinks im Planer mit Instagram-Posts, die Wirkung fuer TikTok/YouTube ist unbelegt.
const DL_TEXT = process.env.DIREKTLINK === '1' || process.env.DIREKTLINK_TEXT === '1';
const DL_STICKER = process.env.DIREKTLINK === '1' || process.env.DIREKTLINK_STICKER === '1';
const SMARTLINK_ID = (process.env.MC_SMARTLINK_ID || '').trim();
const produktUrl = (pa.url || '').replace(/^http:\/\//, 'https://');
const linkUtm = produktUrl ? `${produktUrl}?utm_source=${NETZ}&utm_medium=social&utm_campaign=${NETZ === 'youtube' ? 'short' : 'reel'}&utm_content=${encodeURIComponent(id)}` : '';
function captionMitDirektlink(c) {
  // 28.09.2026: Sammelvideos haben keine Produkt-URL — «(Link in Bio)» ist auf TikTok/YouTube trotzdem falsch (kein Bio-Link).
  if (!produktUrl) return c.replace(/\s*\(Link in Bio\)/g, '').replace(/🔗 luxestyle\.ch\//g, NETZ === 'youtube' ? '🔗 https://luxestyle.ch/' : '🔗 luxestyle.ch/');
  const zeile = NETZ === 'youtube' ? `🔗 ${produktUrl}` : `🔗 ${produktUrl.replace(/^https:\/\//, '')}`;
  const alt = /^.*luxestyle\.ch\/products\/[\w%-]+.*$/m;
  return alt.test(c) ? c.replace(alt, zeile) : `${c}\n${zeile}`;
}
const caption = DL_TEXT ? captionMitDirektlink(get(cand, 'caption')) : get(cand, 'caption');
// 04.10.2026 (Betreiber «hastag auch setzten für mehr follower»): Tags beim Posten neu wählen — gemessene Gewichte aus
// social/_lernen.json, Saison nach heutigem Datum, Plattform-Regel (IG/TikTok 5, YouTube #shorts vorne). Ohne Produktnamen
// in «…» bleibt die Queue-Liste (höchstens 5).
const produktName = (/«([^»]{4,})»/.exec(caption) || [])[1] || '';
const tagListe = produktName ? hashtagSet(produktName, { plattform: NETZ })
  : (NETZ === 'youtube' ? ['#shorts'] : []).concat((tags || '').split(/[,\s]+/).filter(t => t && t !== '#shorts')).slice(0, 5);
const text = `${caption}\n\n${tagListe.join(' ')}`.slice(0, 2100);
// Veroeffentlichungszeit in TZ, Format YYYY-MM-DDTHH:mm:ss
const wann = await besteZeit();
const teile = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: TZ, hour12: false, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' }).formatToParts(wann).filter(p => p.type !== 'literal').map(p => [p.type, p.value]));
const dateTime = `${teile.year}-${teile.month}-${teile.day}T${teile.hour === '24' ? '00' : teile.hour}:${teile.minute}:${teile.second}`;
console.log(`${NETZ} via Metricool: ${id}\n  Produkt: ${pa.grund}\n  Video: ${url.slice(0, 90)}\n  Zeit: ${dateTime} ${TZ}\n  Text: ${text.slice(0, 100)}…`);
// YouTube-Titel: der Produktname aus «…» der Caption, sonst die erste Zeile; max. 100 Zeichen inkl. #Shorts.
const ytTitel = (() => { const m = /«([^»]{4,})»/.exec(caption); const t = (m ? m[1] : caption.split('\n').find(z => z.trim().length > 8) || caption).replace(/[👀✨🔥]/gu, '').trim(); return (t.slice(0, 88) + ' #Shorts').trim(); })();
const ytTags = [...new Set([...tagListe, ...(tags || '').split(/[,\s]+/)].filter(Boolean).map(t => t.replace(/^#/, '')))].slice(0, 12);
if (NETZ === 'youtube') console.log(`  YouTube-Titel: ${ytTitel}`);
// 07.10.2026 (Betreiber «fb zu wenig follower»): IG und FB waren EIN Metricool-Post mit EINEM Text — Facebook bekam
// «(Link in Bio)» und keine Folge-Aufforderung (7 Follower, 659 Reel-Aufrufe → 0 Follows). Jetzt zwei Posts: IG mit IG-Text,
// FB-Reel mit klickbarem Produktlink + Folge-Zeile (lib/fb_text.mjs). Metricool kennt keinen Text je Netz.
const fbReelText = mitFolgen(fbText(text, produktUrl, 'reel'));
// 27.12.2026 (Betreiber: «kannst du auch produktbild ergänzen»): Titelbild im Profilraster = die Karte mit dem echten Produktbild
// am Schluss des Reels (reel/produktkarte.py, Ledger social/_produktkarte.tsv). Ohne Karte bleibt es beim ersten Bild des Films.
// Metricool-Feld videoCoverMilliseconds gilt für IG-Reel, FB-Reel und TikTok-Business; nicht für YouTube senden (Shorts-Titelbild
// nur auf freigeschalteten Kanälen, sonst lehnt Metricool den ganzen Beitrag ab).
const coverMs = (() => {
  if (NETZ === 'youtube' || process.env.PRODUKT_COVER === '0') return 0;
  try {
    const z = fs.readFileSync('social/_produktkarte.tsv', 'utf8').split('\n').map(l => l.split('\t')).filter(s => s[1] === id && s[2] === 'ja').pop();
    const ab = z ? parseFloat(z[3]) : NaN, dauer = z ? parseFloat(z[4]) : NaN;
    return Number.isFinite(ab) && Number.isFinite(dauer) ? Math.round((ab + Math.min(1.05, dauer * 0.6)) * 1000) : 0;
  } catch { return 0; }
})();
if (coverMs) console.log(`  Titelbild: Produktkarte bei ${(coverMs / 1000).toFixed(2)} s`);
function bauBody(media, nur) {
  const netze = nur ? [{ network: nur }] : (NETZ === 'instagram' ? [{ network: 'instagram' }, { network: 'facebook' }] : [{ network: NETZ }]);
  const body = { publicationDate: { dateTime, timezone: TZ }, text: nur === 'facebook' ? fbReelText : text, providers: netze, media: [media],
                 autoPublish: true, draft: false, shortener: false };
  // TikTok verlangt die Kennzeichnung von Werbung fuer die eigene Marke (Content-Disclosure «Your brand»).
  if (NETZ === 'tiktok') body.tiktokData = { autoPublish: true, commercialContentOwnBrand: true, commercialContentThirdParty: false };
  // Musik nur bei autoPublish (Metricool-Hilfe) und nur fuer Videos; autoAddMusic ist fuer Videos verboten (400, GEMESSEN 18.10.)
  if (NETZ === 'tiktok' && trend) body.tiktokData.music = trend.music;
  if (NETZ === 'tiktok' && DL_STICKER && linkUtm) body.tiktokData.articleLink = { url: linkUtm, title: 'Zum Produkt' };
  if (NETZ === 'youtube') body.youtubeData = { title: ytTitel, type: 'short', privacy: 'public', category: 'HOWTO_STYLE',
                                               madeForKids: false, notifySubscribers: true, isAiGeneratedContent: false, tags: ytTags };
  if (NETZ === 'instagram' && nur !== 'facebook') body.instagramData = { autoPublish: true, type: 'REEL', showReelOnFeed: true, isAiGenerated: false };
  if (NETZ === 'instagram' && nur !== 'instagram') body.facebookData = { type: 'REEL' };
  if (coverMs) body.videoCoverMilliseconds = coverMs;
  if (SMARTLINK_ID && linkUtm) body.smartLinkData = { targetUrl: linkUtm, ids: [Number(SMARTLINK_ID)] };
  return body;
}
if (DRY) {
  console.log(`  Direktlink: Text ${DL_TEXT ? 'AN' : 'aus'} · Sticker ${DL_STICKER ? 'AN' : 'aus'} · SmartLink ${SMARTLINK_ID || 'aus'} · Produkt-URL ${linkUtm || '(keine: Reel ohne Produkt-ID)'}`);
  if (NETZ === 'instagram') {
    console.log(`[DRY] Ziele: ${ziele.join(' + ')}${ersatzNetze.length ? ` (Ersatz: ${ersatzNetze.join(', ')})` : ''} → Status ${POSTED_ZIEL}`);
    if (ziele.includes('instagram')) console.log(`[DRY] Instagram-Body:\n${JSON.stringify(bauBody('(normalisiert)', 'instagram'), null, 1)}`);
    if (ziele.includes('facebook')) console.log(`[DRY] Facebook-Body:\n${JSON.stringify(bauBody('(normalisiert)', 'facebook'), null, 1)}`);
  } else console.log(`[DRY] Ziele: ${ziele.join(' + ')}${ersatzNetze.length ? ` (Ersatz: ${ersatzNetze.join(', ')})` : ''}\n[DRY] Body (media wird im echten Lauf ueber Metricool normalisiert, hier Platzhalter; NICHTS geplant):\n${JSON.stringify(bauBody(`(normalisiert aus ${url})`), null, 1)}`);
  process.exit(0);
}

const release = postLock(20);
// Nach dem Lock FRISCH prüfen (Prüfung 18.10.): zwischen «Kandidat gewählt» (Minuten, Jury) und «Lock erhalten» kann ein anderer Poster dasselbe Reel
// geplant haben — so entstand ein Doppelpost (19.10. 00:19 + 23.10. 08:05). Queue neu lesen, Ledger neu lesen, sonst Exit 3 (nächster Lauf nimmt das nächste Reel).
{
  let vergeben = false;
  try {
    const frisch = queueLesen(CSV);
    const z = frisch.slice(1).find(r => r[idx.id] === get(cand, 'id'));
    vergeben = postSeen(get(cand, 'video_url')) || (z && z[idx.status] !== 'ready');
  } catch (e) { console.error('   Frisch-Prüfung nicht möglich (' + String(e.message || e).slice(0, 80) + ') → weiter wie bisher'); }
  // 16.12.2026 (Prüfung): Ersatz-Kappe nach dem Lock FRISCH zählen — ein zweiter Poster desselben Netzes (Autopilot + Vorlauf) könnte den Tages-Ersatz
  // zwischen Entscheid und Lock schon verbraucht haben. Dann nichts planen (Exit 3), statt die Kappe 1/Tag zu überschreiten.
  for (const n of ersatzNetze) if (ersatzHeute(n, _pubTag) >= ERSATZ_MAX_TAG) { console.log(`   Ersatz ${n} ${_pubTag} inzwischen verbraucht (anderer Poster).`); vergeben = true; }
  if (vergeben) { console.log(`Kandidat ${get(cand, 'id')} ist inzwischen vergeben (anderer Poster) → nichts geplant, Exit 3.`); release(); process.exit(3); }
}
cand[idx.status] = 'posting'; cand[idx.posted_at] = new Date().toISOString(); writeLedger();   // Claim VOR dem Post
try {
  const n = await fetch(`${BASE}/actions/normalize/image/url?url=${encodeURIComponent(url)}&userId=${USER}&blogId=${BLOG}`, { headers: { 'X-Mc-Auth': TOKEN } });
  const nt = await n.text();
  if (!n.ok) throw new Error(`normalize ${n.status}: ${nt.slice(0, 200)}`);
  let norm = ''; try { const j = JSON.parse(nt); norm = j.data?.url || j.url || (typeof j.data === 'string' ? j.data : '') || (typeof j === 'string' ? j : ''); } catch { norm = nt.trim().replace(/^"|"$/g, ''); }
  if (!norm) throw new Error('normalize: keine URL in der Antwort: ' + nt.slice(0, 120));
  // 16.12.2026 (Saisonfilter): ERSETZE_ID/ERSETZE_UUID/ERSETZE_ZEIT = einen schon geplanten Post (Sommerware im Dezember) am selben Termin mit
  // diesem Reel ÜBERSCHREIBEN (PUT, nicht löschen); alle Wachen davor (Jury, Produkt aktiv, Preis, Ledger) gelten unverändert. Nur NETZ tiktok/youtube.
  const ERS = process.env.ERSETZE_ID && NETZ !== 'instagram' ? { id: process.env.ERSETZE_ID, uuid: process.env.ERSETZE_UUID || '', zeit: process.env.ERSETZE_ZEIT || '' } : null;
  if (ERS && !/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d$/.test(ERS.zeit)) throw new Error('ERSETZE_ZEIT fehlt/unlesbar');
  const planen = async body => {
    if (ERS) { body.publicationDate.dateTime = ERS.zeit; body.id = Number(ERS.id); if (ERS.uuid) body.uuid = ERS.uuid; console.log(`♻️ ersetzt Metricool-Post ${ERS.id} (Termin ${ERS.zeit} bleibt)`); }
    const senden = () => fetch(`${BASE}/v2/scheduler/posts${ERS ? '/' + ERS.id : ''}?userId=${USER}&blogId=${BLOG}`, { method: ERS ? 'PUT' : 'POST',
      headers: { 'X-Mc-Auth': TOKEN, 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    let r = await senden(), rt = await r.text();
    // Das Titelbild ist eine Zugabe: lehnt Metricool es ab (VIDEO_THUMBNAIL_NOT_APPLICABLE), geht der Beitrag ohne raus.
    if (!r.ok && body.videoCoverMilliseconds && r.status === 400 && /cover|thumbnail/i.test(rt)) {
      console.log(`   Titelbild abgelehnt (${rt.slice(0, 120)}) → ohne Titelbild`);
      delete body.videoCoverMilliseconds; r = await senden(); rt = await r.text();
    }
    if (!r.ok) throw new Error(`schedule ${r.status}: ${rt.slice(0, 300)}`);
    try { const j = JSON.parse(rt); return String(j.data?.id || j.id || ''); } catch { return ''; }
  };
  let pid = '';
  if (NETZ === 'instagram' && !ziele.includes('instagram')) {
    // 16.12.2026: Bild-Reel nur auf Facebook (Instagram gesperrt, A/B-Regel 2; Facebook Bild-Median 90 gegen Video 16.5)
    pid = await planen(bauBody(norm, 'facebook'));                  // scheitert es, ist nichts raus (Claim zurück)
    console.log(`   facebook: nur Facebook geplant ${pid || '?'} (Instagram für Bild-Reels gesperrt)`);
  } else if (NETZ === 'instagram') {
    pid = await planen(bauBody(norm, 'instagram'));                 // IG zuerst: scheitert es, ist nichts raus (Claim zurück)
    if (ziele.includes('facebook')) {
      try { const fid = await planen(bauBody(norm, 'facebook')); if (fid) pid += ` fb:${fid}`; console.log(`   facebook: eigener Text (Link klickbar + Folge-Zeile) geplant ${fid || '?'}`); }
      catch (fe) { console.error(`   ⚠️ Facebook-Reel nicht geplant (IG ist raus): ${String(fe.message || fe).slice(0, 200)}`); }
    } else console.log('   facebook: Bild-Reel dort gesperrt (A/B-Regel 2) → nur Instagram');
  } else {
    // Lehnt Metricool die Musik ab (400 «tiktokData.music…»), EIN zweiter Versuch ohne — der Beitrag geht wie bisher raus.
    pid = await planen(bauBody(norm)).catch(async e => {
      if (!(trend && /tiktokData\.music/.test(String(e.message || e)))) throw e;
      console.error('   ⚠️ Metricool lehnt die Musik ab → Versuch ohne:', String(e.message || e).slice(0, 200));
      trend = null; return planen(bauBody(norm));
    });
  }
  postMark(url);                                                   // Ledger SOFORT (plattformuebergreifend)
  cand[idx.status] = POSTED_ZIEL; cand[idx.posted_at] = new Date().toISOString(); cand[idx.post_url] = pid ? `metricool:${pid}` : 'metricool'; writeLedger();
  for (const n of ersatzNetze) { try { ersatzMerken(n, id, _pubTag); } catch (e) { console.error('⚠️ Ersatz-Protokoll nicht geschrieben:', String(e.message || e).slice(0, 120)); } }
  // 13.10.2026 (Prüfer R2): WARE merken wie die Bild-Poster — NACH writeLedger und in eigenem try/catch (13.10. abends,
  // Prüfer «Empfohlen» 1): sonst setzte der äussere catch die schon geplante Zeile auf «ready» zurück (Exit 1, Kadenz doppelt).
  try { produktMerkenReel(get(cand, 'caption'), id, pa.gid, pa.handle); }
  catch (e) { console.error('⚠️ produktMerkenReel fehlgeschlagen (Post ist geplant, Ledger steht):', String(e.message || e).slice(0, 200)); }
  try { trendMerken(trend, pid); } catch (e) { console.error('⚠️ trendMerken fehlgeschlagen (Post ist geplant):', String(e.message || e).slice(0, 160)); }
  console.log(`✅ auf ${ziele.join(' + ')} geplant (${dateTime} ${TZ}), Metricool-Post ${pid || '?'} · Ledger aktualisiert → ${id} ${POSTED_ZIEL}${ersatzNetze.length ? ` · Ersatz: kein Video im Vorrat (${ersatzNetze.join(', ')})` : ''}`);
} catch (e) {
  cand[idx.status] = 'ready'; cand[idx.posted_at] = ''; writeLedger();   // Claim zurueck: nichts ist raus
  console.error('✗ Metricool-Post fehlgeschlagen:', String(e.message || e));
  process.exit(1);
} finally { release(); }
