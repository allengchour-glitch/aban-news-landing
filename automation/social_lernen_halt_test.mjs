#!/usr/bin/env node
/* social_lernen_halt_test.mjs — Halten statt Aufrufe, Pinterest ohne Signal (08.12.2026, Messrunde «Automation + Social», C5-lernen)
 *
 * KLASSE: Die Lernschleife (automation/social_lernen.mjs) lernte auf TikTok aus den Aufrufen. TikTok gibt jedem Post dieselbe Start-Stichprobe
 * (Metricool 08.11.–07.12.: Median 234, ab 100 Aufrufen Variationskoeffizient 0,08) — die Gewichte für Thema, Hook, Musik und Länge waren Zufall;
 * dazu zählte Pinterest (471 von 1128 Beobachtungen, Median-Score 2–3) als «belastbar». Jetzt: TikTok-Lernwert aus der mittleren Sehdauer, ein
 * Kanal aus SIGNAL_KANAELE mit Median-Score < MIN_SIGNAL zählt in keinem Gewicht.
 *
 * Das Skript läuft hier ECHT (Kindprozess) in einem Wegwerf-Ordner (cwd = Attrappen-Repo: automation/reels_seed.csv, social/_musik_verlauf.txt),
 * Metricool und Meta sind per `node --import` durch eine Attrappe ersetzt (kein Netz, nichts Echtes wird gelesen oder geschrieben). Die Zahlen der
 * Erwartung rechnet der Test selbst nach (Formel aus der Spezifikation, nicht aus dem Skript): ln((Sehdauer + 0,25) / (Median + 0,25)),
 * Median der TikTok-Posts gleicher Art (Video/Foto) im Fenster ±21 Tage, Gewicht = exp(Σ ln(rel) / (n + 3)).
 * Köder: B-Posts haben MEHR Aufrufe aber kürzere Sehdauer als A-Posts (die alte Schleife bevorzugte B); Pinterest-Pins mit ein paar Treffern
 * bei Hashtag «#rauschtag» und Uhrzeit 03–06 (die alte Schleife machte daraus «belastbar»). Echter Fall: A hält länger; Pinterest mit echtem Signal zählt wieder.
 *
 *   node automation/social_lernen_halt_test.mjs                       → Test (Exit 1 bei Fehler)
 *   node automation/social_lernen_halt_test.mjs --skript <Pfad>       → Test gegen eine Kopie des Skripts an anderem Pfad
 *   node automation/social_lernen_halt_test.mjs --mutationen          → jede Schutzbedingung einzeln ausgebaut; der Test MUSS jedes Mal rot werden
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const NODE = process.execPath;
const argSkript = (() => { const i = process.argv.indexOf('--skript'); return i > 0 && process.argv[i + 1] ? path.resolve(process.argv[i + 1]) : null; })();
const ECHTES_SKRIPT = argSkript || path.join(HIER, 'social_lernen.mjs');

// ------------------------------------------------------------------------------------------------ kleine Hilfen
const TAG = 86400e3;
const T0 = Math.floor(Date.now() / TAG) * TAG;                                   // heute 00:00 UTC
const zeitVor = (tage, stunde = 10, minute = 0) => new Date(T0 - tage * TAG + stunde * 3600e3 + minute * 60e3);
const stundeCH = t => Number(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Zurich', hour: '2-digit', hourCycle: 'h23' }).format(t));
const zuerichUm = (tage, stunde, minute = 30) => { for (let h = 0; h < 24; h++) { const t = new Date(T0 - tage * TAG + h * 3600e3 + minute * 60e3); if (stundeCH(t) === stunde) return t; } return zeitVor(tage); };
const median = a => { const s = [...a].sort((x, y) => x - y); const m = Math.floor(s.length / 2); return s.length ? (s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2) : 0; };
const rund = (x, s = 2) => Math.round(x * 10 ** s) / 10 ** s;
const mulberry32 = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const KAPPE = Math.log(8), K = 3, BODEN = 0.25, RAUSCH = 5, FENSTER = 21 * TAG;
const csv = z => '"' + String(z).replace(/"/g, '""') + '"';

// ------------------------------------------------------------------------------------------------ Attrappe für Metricool und Meta
const MOCK = `import fs from 'node:fs';
const dir = process.env.LERN_FIXTURE_DIR;
const karte = { 'posts/tiktok': 'tiktok.json', 'posts/instagram': 'ig_posts.json', 'reels/instagram': 'ig_reels.json', 'reels/facebook': 'fb_reels.json', 'posts/youtube': 'youtube.json', 'posts/pinterest': 'pinterest.json' };
globalThis.fetch = async (url) => {
  if (/graph\\.facebook\\.com/.test(String(url))) return new Response(JSON.stringify({ error: { message: 'Attrappe: kein Meta-Zugang' } }), { status: 400 });
  const m = /app\\.metricool\\.com\\/api\\/v2\\/analytics\\/([^?]+)/.exec(String(url));
  if (!m || !karte[m[1]]) throw new Error('kein Netz im Test: ' + String(url).slice(0, 60));
  return new Response(JSON.stringify({ data: JSON.parse(fs.readFileSync(dir + '/' + karte[m[1]], 'utf8')) }), { status: 200 });
};
`;

// ------------------------------------------------------------------------------------------------ Fixture
const OHNE = undefined;                                                          // JSON.stringify lässt das Feld weg
function fixtureBauen(pinterest /* 'rausch' | 'stark' */) {
  const rnd = mulberry32(20261208);
  const jit = (mitte, spanne) => mitte + (rnd() * 2 - 1) * spanne;
  const tikJson = [], tik = [], reels = [];
  let nr = 0;
  /** Ein TikTok-Post. e = was der Test vom Skript erwartet: sek (Sehdauer, die es ableiten soll, sonst null) und ok (genug Aufrufe). */
  function tiktok({ tage, views, sek, typ = 'VIDEO', dauer = 11, felder = {}, hook = null, musik = null, thema = null, text = null, erwSek = sek, zweite = 'Zeile zwei' }) {
    nr++;
    const videoId = '7100000000000' + String(100000 + nr);
    const zeit = zeitVor(tage, 10, nr % 50);
    tikJson.push({ videoId, type: typ, createTime: zeit.toISOString(), videoDescription: text || `Fixture ${nr}`, duration: dauer, viewCount: views, likeCount: 0, commentCount: 0, shareCount: 0,
      reach: Math.max(0, views - 10), averageTimeWatched: sek, totalTimeWatched: sek == null ? OHNE : Math.round(sek * views), fullVideoWatchedRate: 0.02, ...felder });
    let reelId = null;
    if (hook) { reelId = `cjreel-T${String(nr).padStart(3, '0')}`; reels.push({ id: reelId, videoId, caption: `${hook}\n${zweite}\nhttps://luxestyle.ch/products/fix-${nr}`, musik, thema, zeit }); }
    const e = { videoId, reelId, typ: typ.toLowerCase(), zeit: zeit.getTime(), hook, dauer, views, sek: erwSek, ok: erwSek != null && views >= 100 };
    tik.push(e); return e;
  }
  const A = 'Kennst du das schon?', B = 'Dreifach-Ladegerät', DU = 'Dein Lieblingsteil im Büro', ZAHL = '5 Gründe für mehr Ordnung', ALT = 'Ältere Hook';
  for (let i = 0; i < 12; i++) tiktok({ tage: 3 + i * 1.5, views: 214 + Math.round(jit(0, 3)), sek: rund(jit(3.4, 0.15)), dauer: 11, hook: A, musik: '/automation/music/a.wav', thema: 'kueche', zweite: 'Kaffee-Mixer für die Küche' });
  for (let i = 0; i < 12; i++) tiktok({ tage: 3.5 + i * 1.5, views: 246 + Math.round(jit(0, 3)), sek: rund(jit(1.3, 0.1)), dauer: 8, hook: B, musik: '/automation/music/b.wav', thema: 'gadget', zweite: 'USB-Ladestation für den Schreibtisch' });
  for (const t of [6, 10, 14]) tiktok({ tage: t, views: 230, sek: rund(jit(2.6, 0.1)), hook: DU });
  for (const t of [7, 11, 15]) tiktok({ tage: t, views: 230, sek: rund(jit(2.0, 0.1)), hook: ZAHL });
  tiktok({ tage: 12, views: 200, sek: OHNE, felder: { totalTimeWatched: 612 }, erwSek: 3.06, hook: 'Fallback-Frage?' });          // nur totalTimeWatched/viewCount = TKPO14/TKPO07
  tiktok({ tage: 13, views: 100, sek: 2.4, hook: 'Grenzfall-Hook' });                                                          // genau 100 Aufrufe: zählt
  tiktok({ tage: 8, views: 14, sek: 1.4 });                                                                                    // gedrosselt: Sehdauer da, aber < 100 Aufrufe → Aufrufe-Wert
  tiktok({ tage: 9, views: 230, sek: OHNE, felder: { totalTimeWatched: OHNE }, erwSek: null });                                // keine Sehdauer-Felder
  tiktok({ tage: 10, views: 230, sek: '2.2', felder: { totalTimeWatched: OHNE }, erwSek: null });                              // Zeichenfolge statt Zahl
  tiktok({ tage: 11, views: 250, sek: 99999, felder: { totalTimeWatched: OHNE }, erwSek: null });                              // absurd
  for (let i = 0; i < 6; i++) tiktok({ tage: 4 + i, views: 230, sek: 6.0, typ: 'PHOTO', dauer: 0, text: `Sommerkleid mit Gürtel Nr ${i}` });   // Fotos: eigene Messlatte
  for (let i = 0; i < 8; i++) tiktok({ tage: 55 + i, views: 235, sek: rund(jit(5.0, 0.2)), dauer: 10, hook: ALT, musik: '/automation/music/c.wav' });   // älteres Fenster mit anderer Messlatte
  // Instagram-Reels (Thema «fitness», damit ihr Gewicht aus dem Score — nicht aus der Sehdauer — nachrechenbar ist)
  const igViews = [40, 55, 70, 90, 120, 150, 25, 10], igSek = [2.0, 3.0, 3.5, 4.0, 2.5, 3.8, 1.5, 1.2], igSkip = [80, 70, 65, 60, 75, 62, 90, 95];
  const igJson = igViews.map((v, i) => ({ reelId: 'IG' + i, publishedAt: zeitVor(5 + i, 11, i).toISOString(), url: `https://www.instagram.com/reel/FIXIG${i}/`, content: `Yoga Matte Nr ${i}`,
    likes: 0, comments: 0, saved: 0, shares: 0, views: v, reach: v - 5, averageWatchTime: igSek[i], durationSeconds: 11, reelsSkipRate: igSkip[i] }));
  const fbPlays = [50, 60, 20, 5, 100, 80], fbSek = [2, 3, 1, 0.5, 4, 2.5];
  const fbJson = fbPlays.map((v, i) => ({ reelId: 'FB' + i, created: zeitVor(5 + i, 12, i).toISOString(), description: `Neu im Shop FB Nummer ${i}`, reelUrl: `https://www.facebook.com/reel/fix${i}`, blueReelsPlayCount: v,
    postImpressionsUnique: v, postVideoReactions: 0, postVideoSocialActions: 0, postVideoAvgTimeWatchedSeconds: fbSek[i], length: 10 }));
  const ytViews = [50, 80, 120, 200, 20, 300], ytSek = [2.0, 2.2, 3.0, 2.8, 1.0, 4.0];
  const ytJson = ytViews.map((v, i) => ({ videoId: 'YT' + i, publishedAt: zeitVor(5 + i, 13, i).toISOString(), title: `Neu im Shop YT ${i}`, description: '', watchUrl: `https://youtu.be/fix${i}`, views: v, likes: 0, comments: 0, shares: 0,
    averageViewDuration: ytSek[i], durationSeconds: 12, videoType: 'SHORT' }));
  ytJson.push({ videoId: 'YTlang', publishedAt: zeitVor(6, 13, 30).toISOString(), title: 'Neu im Shop YT lang', description: '', watchUrl: 'https://youtu.be/fixlang', views: 500, likes: 0, comments: 0, shares: 0, averageViewDuration: 1500, durationSeconds: 3000, videoType: 'VIDEO' });
  ytJson.push({ videoId: 'YTohne', publishedAt: zeitVor(7, 13, 31).toISOString(), title: 'Neu im Shop YT ohne Dauer', description: '', watchUrl: 'https://youtu.be/fixohne', views: 200, likes: 0, comments: 0, shares: 0, averageViewDuration: 2, videoType: 'SHORT' });
  // Pinterest: 90 Pins. rausch = 50 leise Pins (0–3 Impressionen) + 40 «Köder»-Pins (25–45 Impressionen, #rauschtag, 03:30 Uhr Zürich); stark = alle Pins 80–200
  const pinJson = [];
  for (let i = 0; i < 90; i++) {
    const kder = i >= 50;
    const impr = pinterest === 'stark' ? Math.round(jit(kder ? 160 : 100, 20)) : kder ? Math.round(jit(35, 10)) : Math.floor(rnd() * 4);
    pinJson.push({ id: 'pin' + i, createdAt: (kder ? zuerichUm(5 + (i - 50), 3) : zeitVor(3 + (i % 38), 10, i % 50)).toISOString(), link: `https://luxestyle.ch/products/hundebett-${i}`,
      title: `Hundebett ${i}`, description: kder ? '#rauschtag Hundebett' : 'Hundebett', mediaType: 'image', impressions: impr, saves: 0, pinClicks: 0, outboundClicks: 0 });
  }
  const seedCsv = 'id,post_url,caption\n' + reels.map(r => [r.id, csv(`https://www.tiktok.com/@luxestyle.ch/video/${r.videoId}`), csv(r.caption)].join(',')).join('\n') + '\n';
  const verlauf = reels.filter(r => r.musik).map(r => [new Date(r.zeit.getTime() - 3600e3).toISOString(), r.musik, '0', r.thema || 'allgemein', r.id, 'stimme:nein', '-', 'quelle:video'].join('\t')).join('\n') + '\n';
  return { dateien: { 'tiktok.json': tikJson, 'ig_posts.json': [], 'ig_reels.json': igJson, 'fb_reels.json': fbJson, 'youtube.json': ytJson, 'pinterest.json': pinJson },
    seedCsv, verlauf, tik, ig: { views: igViews, sek: igSek, skip: igSkip }, fb: { plays: fbPlays, sek: fbSek }, yt: { views: ytViews, sek: ytSek }, pins: pinJson, A, B, DU, ZAHL, ALT };
}

// ------------------------------------------------------------------------------------------------ Lauf des Skripts
function lauf(skript, fix, ordner, extraEnv = {}) {
  const repo = fs.mkdtempSync(path.join(os.tmpdir(), 'slh_repo_'));
  try {
    for (const d of ['automation', 'social', 'dropship']) fs.mkdirSync(path.join(repo, d));
    fs.writeFileSync(path.join(repo, 'automation', 'reels_seed.csv'), fix.seedCsv);
    fs.writeFileSync(path.join(repo, 'social', '_musik_verlauf.txt'), fix.verlauf);
    const env = { ...process.env };
    for (const k of Object.keys(env)) if (/^(META_|IG_USER_ID|METRICOOL|DRY$|TAGE$|K$|MIN_N$|N$|MIN_ALTER_H$|MIN_SIGNAL$|SIGNAL_KANAELE$|HALT_)/.test(k)) delete env[k];
    Object.assign(env, { METRICOOL_USER_TOKEN: 'attrappe', METRICOOL_USER_ID: '1', METRICOOL_BLOG_ID: '1', LERN_FIXTURE_DIR: ordner.fix, ...extraEnv });
    const r = spawnSync(NODE, ['--import', pathToFileURL(ordner.mock).href, skript], { cwd: repo, env, encoding: 'utf8', timeout: 60000 });
    const lj = path.join(repo, 'social', '_lernen.json'), md = path.join(repo, 'dropship', 'SOCIAL-LERNEN.md');
    let erg = null; try { erg = JSON.parse(fs.readFileSync(lj, 'utf8')); } catch {}
    return { rc: r.status, aus: (r.stdout || '') + (r.stderr || ''), erg, md: fs.existsSync(md) ? fs.readFileSync(md, 'utf8') : null, geschrieben: fs.existsSync(lj) || fs.existsSync(md) };
  } finally { fs.rmSync(repo, { recursive: true, force: true }); }
}

// ------------------------------------------------------------------------------------------------ Erwartung (aus der Spezifikation, nicht aus dem Skript)
function erwartung(fix) {
  const ok = fix.tik.filter(p => p.ok);
  const peersVon = p => {
    const stufen = [q => q.typ === p.typ && Math.abs(q.zeit - p.zeit) <= FENSTER, q => q.typ === p.typ, q => Math.abs(q.zeit - p.zeit) <= FENSTER, () => true];
    for (const f of stufen) { const l = ok.filter(f); if (l.length >= 5) return l; }
    return ok;
  };
  const lHalt = p => Math.max(-KAPPE, Math.min(KAPPE, Math.log((p.sek + BODEN) / (median(peersVon(p).map(q => q.sek)) + BODEN))));
  const gewicht = ls => ({ n: ls.length, vorsprung: ls.reduce((s, x) => s + x, 0) / (ls.length + K) });
  const gruppeVon = (liste, schl) => { const g = {}; for (const p of liste) { const k = schl(p); if (k != null) (g[k] ||= []).push(lHalt(p)); } return Object.fromEntries(Object.entries(g).map(([k, ls]) => [k, gewicht(ls)])); };
  const laenge = d => d <= 8 ? '≤ 8 s' : d <= 10 ? '9–10 s' : d <= 11 ? '11 s' : '≥ 12 s';
  const hookArt = { [fix.A]: 'frage', 'Fallback-Frage?': 'frage', [fix.B]: 'aussage', 'Grenzfall-Hook': 'aussage', [fix.ALT]: 'aussage', [fix.DU]: 'du-ansprache', [fix.ZAHL]: 'zahl' };
  const mitHook = ok.filter(p => p.hook);
  const igScore = fix.ig.views.map(v => (v - 5) + 0.2 * v), igMed = median(igScore);
  const igL = igScore.map(s => Math.max(-KAPPE, Math.min(KAPPE, Math.log((s + RAUSCH) / (igMed + RAUSCH)))));
  // Hook-Arten: die TikTok-Hooks aus der Sehdauer — und die 8 Instagram-Reels, deren Hook «Yoga Matte Nr i» eine Zahl trägt, mit ihrem Score-Wert
  const artListen = {};
  for (const p of mitHook) (artListen[hookArt[p.hook]] ||= []).push(lHalt(p));
  for (const l of igL) (artListen.zahl ||= []).push(l);
  return {
    ok, lHalt, hooks: gruppeVon(mitHook, p => p.hook), hookArt: Object.fromEntries(Object.entries(artListen).map(([k, ls]) => [k, gewicht(ls)])),
    themen: { kueche: gewicht(fix.tik.filter(p => p.hook === fix.A).map(lHalt)), gadget: gewicht(fix.tik.filter(p => p.hook === fix.B).map(lHalt)), mode: gewicht(fix.tik.filter(p => p.typ === 'photo').map(lHalt)), fitness: gewicht(igL) },
    musik: gruppeVon(fix.tik.filter(p => p.ok && p.hook === fix.A), () => 'a.wav'), laenge: gruppeVon(ok.filter(p => p.dauer > 0), p => laenge(p.dauer)),
    medianScoreTikTok: median(fix.tik.map(p => p.views)), medianScoreTikTokVideo: median(fix.tik.filter(p => p.reelId).map(p => p.views)), igMedianScore: igMed,
    igSek: median(fix.ig.sek.filter((_, i) => fix.ig.views[i] >= 30)), igSkip: median(fix.ig.skip.filter((_, i) => fix.ig.views[i] >= 30)),
    fbSek: median(fix.fb.sek.filter((_, i) => fix.fb.plays[i] >= 30)), ytSek: median(fix.yt.sek.filter((_, i) => fix.yt.views[i] >= 30)),
    nNichtOk: fix.tik.length - ok.length,
  };
}

const OLD_KEYS = ['stand', 'methode', 'fenster_tage', 'k_glaettung', 'min_n', 'beobachtungen', 'inhalte', 'posts', 'musik_verlauf', 'quellen_fehler', 'hooks', 'hooks_detail', 'themen', 'zeitfenster', 'formate', 'musik', 'stimme', 'hashtags', 'quelle', 'quelle_je_kanal'];
const NEW_KEYS = ['halt', 'laenge', 'hook_typ', 'lernbasis'];
const EINTRAG = ['n', 'gewicht', 'vorsprung', 'median_rel', 'belastbar'];

// ------------------------------------------------------------------------------------------------ Prüfungen
function pruefen(skript, { frueh = false } = {}) {
  const fehler = []; let n = 0;
  const gleich = (name, ist, soll) => { n++; if (JSON.stringify(ist) !== JSON.stringify(soll)) fehler.push(`${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); };
  const nahe = (name, ist, soll, tol = 0.006) => { n++; if (typeof ist !== 'number' || !(Math.abs(ist - soll) <= tol)) fehler.push(`${name}: ${ist} ≉ ${rund(soll, 3)} (±${tol})`); };
  const wahr = (name, b) => { n++; if (!b) fehler.push(name); };
  const wurzel = fs.mkdtempSync(path.join(os.tmpdir(), 'slh_'));
  try {
    const mock = path.join(wurzel, 'mock.mjs'); fs.writeFileSync(mock, MOCK);
    const fixR = fixtureBauen('rausch'), fixS = fixtureBauen('stark');
    const ordner = {};
    for (const [name, fx] of [['rausch', fixR], ['stark', fixS]]) { const d = path.join(wurzel, 'fix_' + name); fs.mkdirSync(d); for (const [f, inhalt] of Object.entries(fx.dateien)) fs.writeFileSync(path.join(d, f), JSON.stringify(inhalt)); ordner[name] = { fix: d, mock }; }
    const E = erwartung(fixR);
    const ist = (v, k) => v?.[k];

    // ---- V1: Pinterest ohne Signal (Köder) ---------------------------------------------------------------------------
    const v1 = lauf(skript, fixR, ordner.rausch);
    if (process.env.SLH_DUMP) fs.writeFileSync(process.env.SLH_DUMP, JSON.stringify(v1.erg, null, 1));   // Hilfsmittel zum Nachsehen
    gleich('V1: Exit 0', v1.rc, 0); wahr('V1: _lernen.json und Bericht geschrieben', !!v1.erg && !!v1.md);
    const g = v1.erg || {};
    for (const k of OLD_KEYS) wahr(`V1: alter Schlüssel «${k}» vorhanden`, k in g);
    for (const k of NEW_KEYS) wahr(`V1: neuer Schlüssel «${k}» vorhanden`, k in g);
    for (const grp of ['themen', 'hooks_detail', 'zeitfenster', 'musik', 'stimme', 'hashtags', 'quelle']) wahr(`V1: ${grp}: jeder Eintrag trägt ${EINTRAG.join('/')}`, Object.values(g[grp] || {}).every(e => EINTRAG.every(f => f in e)));
    wahr('V1: quellen_fehler enthält keinen Fehler des Halt-Teils', (g.quellen_fehler || []).every(z => /Instagram: Attrappe/.test(z)));
    gleich('V1: Beobachtungen TikTok/Pinterest/IG/FB/YT', [g.beobachtungen?.tiktok, g.beobachtungen?.pinterest, g.beobachtungen?.instagram, g.beobachtungen?.facebook, g.beobachtungen?.youtube], [50, 90, 8, 6, 8]);
    // Halten statt Aufrufe: A hält länger (weniger Aufrufe), B kürzer (mehr Aufrufe) — die alte Schleife bevorzugte B
    const hd = g.hooks_detail || {};
    for (const [hook, e] of Object.entries(E.hooks)) {
      wahr(`V1: Hook «${hook}» vorhanden`, !!hd[hook]);
      if (hd[hook]) { gleich(`V1: Hook «${hook}» n`, hd[hook].n, e.n); nahe(`V1: Hook «${hook}» Vorsprung`, hd[hook].vorsprung, e.vorsprung, 0.002); gleich(`V1: Hook «${hook}» belastbar`, hd[hook].belastbar, e.n >= 3); }
    }
    wahr('V1: A (Sehdauer 3,4 s, 214 Aufrufe) schlägt B (1,3 s, 246 Aufrufe)', hd[fixR.A]?.vorsprung > 0.2 && hd[fixR.B]?.vorsprung < -0.2);
    gleich('V1: «hooks» (liest der Reel-Motor) trägt A mit dem Vorsprung', g.hooks?.[fixR.A], hd[fixR.A]?.vorsprung);
    gleich('V1: «hooks» trägt B mit dem Vorsprung', g.hooks?.[fixR.B], hd[fixR.B]?.vorsprung);
    for (const t of ['kueche', 'gadget', 'mode']) { const th = g.themen?.[t]; wahr(`V1: Thema «${t}» vorhanden`, !!th); if (th) { gleich(`V1: Thema «${t}» n`, th.n, E.themen[t].n); nahe(`V1: Thema «${t}» Gewicht`, th.gewicht, Math.exp(E.themen[t].vorsprung)); } }
    nahe('V1: Fotos haben eine eigene Messlatte (6 gleiche Fotos = genau 1,00)', g.themen?.mode?.gewicht, 1, 0.001);
    gleich('V1: Instagram-Reels lernen weiter aus dem Score (Thema fitness, n)', g.themen?.fitness?.n, 8);
    nahe('V1: Instagram-Reels lernen weiter aus dem Score (Thema fitness, Gewicht)', g.themen?.fitness?.gewicht, Math.exp(E.themen.fitness.vorsprung));
    const mu = g.musik || {};
    nahe('V1: Musik a.wav Gewicht', mu['a.wav']?.gewicht, Math.exp(E.musik['a.wav'].vorsprung)); gleich('V1: Musik a.wav n', mu['a.wav']?.n, 12);
    wahr('V1: Musik a.wav (lange Sehdauer) schlägt b.wav (kurze)', mu['a.wav']?.gewicht > 1.1 && mu['b.wav']?.gewicht < 0.9);
    const la = g.laenge || {};
    for (const [k, e] of Object.entries(E.laenge)) { wahr(`V1: Länge «${k}» vorhanden`, !!la[k]); if (la[k]) { gleich(`V1: Länge «${k}» n`, la[k].n, e.n); nahe(`V1: Länge «${k}» Gewicht`, la[k].gewicht, Math.exp(e.vorsprung)); } }
    gleich('V1: Länge: genau diese Klassen (Fotos zählen nicht)', Object.keys(la).sort(), Object.keys(E.laenge).sort());
    const ha = g.hook_typ || {};
    for (const [k, e] of Object.entries(E.hookArt)) { wahr(`V1: Hook-Art «${k}» vorhanden`, !!ha[k]); if (ha[k]) { gleich(`V1: Hook-Art «${k}» n`, ha[k].n, e.n); nahe(`V1: Hook-Art «${k}» Gewicht`, ha[k].gewicht, Math.exp(e.vorsprung)); gleich(`V1: Hook-Art «${k}» belastbar`, ha[k].belastbar, true); } }
    gleich('V1: Hook-Arten sind genau frage/aussage/du-ansprache/zahl', Object.keys(ha).sort(), ['aussage', 'du-ansprache', 'frage', 'zahl']);
    // Rückfälle und Grenzen
    gleich('V1: TikTok-Lernwert aus Sehdauer / aus Aufrufen', g.lernbasis?.tiktok_lernwert, { halt: E.ok.length, aufrufe: E.nNichtOk });
    const ht = g.halt?.je_kanal?.tiktok || {};
    gleich('V1: TikTok mit Sehdauer (Zeichenfolge, absurd, leer zählen nicht; gedrosselt zählt mit)', ht.n_mit_sehdauer, E.ok.length + 1);
    gleich('V1: TikTok mit genug Aufrufen (100 genau zählt)', ht.n_genug_aufrufe, E.ok.length);
    nahe('V1: TikTok Median-Sehdauer', ht.median_sek, median(E.ok.map(p => p.sek)), 0.006);
    gleich('V1: Instagram: mit Sehdauer / genug Aufrufe', [g.halt?.je_kanal?.instagram?.n_mit_sehdauer, g.halt?.je_kanal?.instagram?.n_genug_aufrufe], [8, 6]);
    nahe('V1: Instagram Median-Sehdauer', g.halt?.je_kanal?.instagram?.median_sek, E.igSek, 0.006); nahe('V1: Instagram Median-Skip-Rate', g.halt?.je_kanal?.instagram?.median_skip_prozent, E.igSkip, 0.06);
    gleich('V1: Facebook: mit Sehdauer / genug Aufrufe', [g.halt?.je_kanal?.facebook?.n_mit_sehdauer, g.halt?.je_kanal?.facebook?.n_genug_aufrufe], [6, 4]); nahe('V1: Facebook Median-Sehdauer', g.halt?.je_kanal?.facebook?.median_sek, E.fbSek, 0.006);
    gleich('V1: YouTube: nur Shorts mit Dauer (Langvideo und Video ohne Dauer zählen nicht)', [g.halt?.je_kanal?.youtube?.n_mit_sehdauer, g.halt?.je_kanal?.youtube?.n_genug_aufrufe], [6, 5]); nahe('V1: YouTube Median-Sehdauer', g.halt?.je_kanal?.youtube?.median_sek, E.ytSek, 0.006);
    // Aufrufe-Kennzahlen bleiben Aufrufe (Leser: bild_reel_auswahl.py)
    gleich('V1: formate «tiktok reel» bleibt Aufrufe-Score (n, Median)', g.formate?.['tiktok reel'], { n: 50, median_score: rund(E.medianScoreTikTok, 1) });
    gleich('V1: quelle_je_kanal «tiktok video» bleibt Aufrufe-Score', [g.quelle_je_kanal?.['tiktok video']?.n, g.quelle_je_kanal?.['tiktok video']?.median_score, g.quelle_je_kanal?.['tiktok video']?.median_views], [40, rund(E.medianScoreTikTokVideo, 1), rund(E.medianScoreTikTokVideo, 1)]);
    // Pinterest ohne Signal: sichtbar, aber nie belastbar, in keinem Gewicht
    const pz = Object.entries(g.zeitfenster || {}).filter(([k]) => k.startsWith('pinterest'));
    wahr('V1: Pinterest-Zeitfenster-Zeilen sind sichtbar (Köder-Zeile 03–06 da)', pz.some(([k]) => k === 'pinterest 03–06'));
    gleich('V1: belastbare Pinterest-Zeitfenster-Zeilen', pz.filter(([, e]) => e.belastbar).length, 0);
    wahr('V1: Pinterest-Zeilen nennen den Grund', pz.every(([, e]) => /Rauschkanal/.test(e.grund || '')));
    wahr('V1: Köder-Hashtag #rauschtag zählt nicht', !('#rauschtag' in (g.hashtags || {})));
    wahr('V1: keine Pin-Inhalte in den Themen (kein «haustier»)', !('haustier' in (g.themen || {})));
    const rk = g.lernbasis?.rauschkanaele || {};
    wahr('V1: Pinterest als Rauschkanal ausgewiesen (Median-Score < 20)', !!rk.pinterest && rk.pinterest.n === 90 && rk.pinterest.median_score < 20);
    gleich('V1: nicht gezählte Beobachtungen', g.lernbasis?.beobachtungen_nicht_gezaehlt, 90);
    gleich('V1: Hinweis-Liste unter der Grenze (nichts: alle anderen Kanäle ≥ 20)', g.lernbasis?.nur_hinweis_unter_grenze, {});
    wahr('V1: Bericht trägt den Abschnitt «Halten statt Aufrufe»', /## Halten statt Aufrufe/.test(v1.md || '') && /\*\*pinterest\*\*/.test(v1.md || ''));
    wahr('V1: Bericht listet keine belastbare Pinterest-Zeile', !/\| pinterest \d\d–\d\d \|[^\n]*\| ja \|/.test(v1.md || ''));
    if (frueh && fehler.length) return { fehler, n };

    // ---- V2: Pinterest mit echtem Signal zählt wieder -------------------------------------------------------------
    const v2 = lauf(skript, fixS, ordner.stark); const s = v2.erg || {};
    gleich('V2: Exit 0', v2.rc, 0);
    wahr('V2: Pinterest ist kein Rauschkanal mehr', !('pinterest' in (s.lernbasis?.rauschkanaele || {})));
    wahr('V2: Pinterest-Zeile 03–06 ist belastbar', s.zeitfenster?.['pinterest 03–06']?.belastbar === true);
    wahr('V2: #rauschtag zählt und ist belastbar', s.hashtags?.['#rauschtag']?.belastbar === true && s.hashtags['#rauschtag'].n === 40);
    wahr('V2: Pin-Inhalte zählen (Thema haustier, n ≥ 3)', (s.themen?.haustier?.n || 0) >= 3);
    gleich('V2: nicht gezählte Beobachtungen', s.lernbasis?.beobachtungen_nicht_gezaehlt, 0);
    nahe('V2: Pinterest ändert die TikTok-Hook-Gewichte nicht (A)', s.hooks_detail?.[fixS.A]?.vorsprung, g.hooks_detail?.[fixR.A]?.vorsprung, 0.0005);
    nahe('V2: Pinterest ändert die TikTok-Hook-Gewichte nicht (B)', s.hooks_detail?.[fixS.B]?.vorsprung, g.hooks_detail?.[fixR.B]?.vorsprung, 0.0005);
    if (frueh && fehler.length) return { fehler, n };

    // ---- V3: anderer Kanal als Rauschkanal (Grenze 100, Facebook + Pinterest) --------------------------------------
    const v3 = lauf(skript, fixR, ordner.rausch, { MIN_SIGNAL: '100', SIGNAL_KANAELE: 'pinterest,facebook' }); const t3 = v3.erg || {};
    gleich('V3: Exit 0', v3.rc, 0);
    wahr('V3: Facebook ausgewiesen (Median-Score 55 < 100)', t3.lernbasis?.rauschkanaele?.facebook?.n === 6 && t3.lernbasis.rauschkanaele.facebook.median_score === 55);
    gleich('V3: Facebook-Inhalte zählen nicht (Thema allgemein weniger genau 6)', (g.themen?.allgemein?.n || 0) - (t3.themen?.allgemein?.n || 0), 6);
    gleich('V3: Facebook-Zeitfenster nie belastbar', Object.entries(t3.zeitfenster || {}).filter(([k, e]) => k.startsWith('facebook') && e.belastbar).length, 0);
    gleich('V3: Hinweis-Liste (Instagram-Reels unter der Grenze 100, nicht ausgeschlossen)', t3.lernbasis?.nur_hinweis_unter_grenze, { 'instagram reel': { n: 8, median_score: rund(E.igMedianScore, 1) } });
    gleich('V3: die Grenze ändert die TikTok-Gewichte nicht', t3.hooks_detail?.[fixR.A]?.vorsprung, g.hooks_detail?.[fixR.A]?.vorsprung);
    if (frueh && fehler.length) return { fehler, n };

    // ---- V4: keine Sehdauer verfügbar (Grenze unerreichbar) → alles wie früher aus den Aufrufen --------------------------
    const v4 = lauf(skript, fixR, ordner.rausch, { HALT_MIN_AUFRUFE_TIKTOK: '100000' }); const h4 = v4.erg || {};
    gleich('V4: Exit 0', v4.rc, 0);
    gleich('V4: TikTok-Lernwert nur aus Aufrufen', h4.lernbasis?.tiktok_lernwert, { halt: 0, aufrufe: 50 });
    gleich('V4: TikTok ohne ausreichende Aufrufe: keine Sehdauer-Kennzahlen', [h4.halt?.je_kanal?.tiktok?.n_genug_aufrufe, 'median_sek' in (h4.halt?.je_kanal?.tiktok || {})], [0, false]);
    wahr('V4: Rückfall folgt den Aufrufen — B (246) schlägt A (214), wie die alte Schleife', h4.hooks_detail?.[fixR.B]?.vorsprung > h4.hooks_detail?.[fixR.A]?.vorsprung);
    gleich('V4: Länge ohne Sehdauer leer', h4.laenge, {});
    if (frueh && fehler.length) return { fehler, n };

    // ---- V5: DRY schreibt nichts ----------------------------------------------------------------------------------
    const v5 = lauf(skript, fixR, ordner.rausch, { DRY: '1' });
    gleich('V5: Exit 0', v5.rc, 0); gleich('V5: DRY schreibt nichts', v5.geschrieben, false);
    wahr('V5: DRY zeigt den Bericht mit dem neuen Abschnitt', /\[DRY\] nichts geschrieben/.test(v5.aus) && /## Halten statt Aufrufe/.test(v5.aus));
  } finally { fs.rmSync(wurzel, { recursive: true, force: true }); }
  return { fehler, n };
}

// ------------------------------------------------------------------------------------------------ Mutationsprobe (Skill messgeraet-zuerst): jede Schutzbedingung einzeln ausgebaut
const MUTATIONEN = [
  ['TikTok-Lernwert wieder aus den Aufrufen', "  o.l = Math.max(-KAPPE, Math.min(KAPPE, Math.log((o.halt.sek + HALT_BODEN) / (o.haltMed + HALT_BODEN))));", '  void 0;'],
  ['Rauschboden HALT_BODEN fehlt', 'Math.log((o.halt.sek + HALT_BODEN) / (o.haltMed + HALT_BODEN))', 'Math.log(o.halt.sek / o.haltMed)'],
  ['Sehdauer gilt auch bei gedrosselten Posts (zu wenige Aufrufe)', 'ok: (aufrufe || 0) >= (HALT_MIN_AUFRUFE[kanal] || 30)', 'ok: true'],
  ['Grenzfall «genau 100 Aufrufe» fällt heraus (≥ wird >)', '>= (HALT_MIN_AUFRUFE[kanal] || 30)', '> (HALT_MIN_AUFRUFE[kanal] || 30)'],
  ['Mindest-Aufrufe TikTok 100 → 10', "process.env.HALT_MIN_AUFRUFE_TIKTOK || '100'", "process.env.HALT_MIN_AUFRUFE_TIKTOK || '10'"],
  ['Rückfall totalTimeWatched/viewCount (TKPO14/TKPO07) fehlt', 'if (!(sek > 0) && gesamt !== null && aufrufe > 0) sek = gesamt / aufrufe;', ';'],
  ['Zeichenfolge statt Zahl wird angenommen', "const endlich = x => (typeof x === 'number' && Number.isFinite(x)) ? x : null;", "const endlich = x => (x === undefined || x === null || x === '' || !Number.isFinite(Number(x))) ? null : Number(x);"],
  ['absurde Sehdauer (> 3600 s) wird angenommen', 'if (!(sek > 0) || sek > 3600) return null;', 'if (!(sek > 0)) return null;'],
  ['Fotos und Videos teilen eine Messlatte', "const haltArt = o => o.kanal === 'tiktok' ? (o.typ || 'video') : o.format;", "const haltArt = o => 'video';"],
  ['Messlatte ohne Fenster ±21 Tage', 'p => mitHalt(p) && haltArt(p) === haltArt(o) && Math.abs(p.t - o.t) <= FENSTER,', 'p => mitHalt(p) && haltArt(p) === haltArt(o),'],
  ['Sehdauer-Lernwert auch für Instagram/Facebook/YouTube', "if (o.kanal !== 'tiktok' || !o.halt || !o.halt.ok) continue;", 'if (!o.halt || !o.halt.ok) continue;'],
  ['Pinterest-Grenze 0 (zählt immer)', 'if (s.length && median(s) < MIN_SIGNAL) rausch.set(', 'if (s.length && median(s) < 0) rausch.set('],
  ['Pinterest-Grenze verkehrt (zählt nur ohne Signal)', 'median(s) < MIN_SIGNAL) rausch.set(', 'median(s) > MIN_SIGNAL) rausch.set('],
  ['Pins bilden Inhalte (Themen, Hooks, Musik)', "for (const o of reif.filter(o => o.kanal === 'pinterest' && zaehlt(o))) {", "for (const o of reif.filter(o => o.kanal === 'pinterest')) {"],
  ['anderer Rauschkanal bildet Inhalte', "for (const o of reif.filter(o => o.kanal !== 'pinterest' && zaehlt(o))) {", "for (const o of reif.filter(o => o.kanal !== 'pinterest')) {"],
  ['Hashtags aus dem Rauschkanal', 'reif.filter(zaehlt).flatMap(', 'reif.flatMap('],
  ['Zeitfenster-Zeilen des Rauschkanals bleiben belastbar', 'if (r) { v.belastbar = false; v.grund =', 'if (r) { v.grund ='],
  ['Rauschkanal nicht ausgewiesen', 'rauschkanaele: Object.fromEntries(rausch)', 'rauschkanaele: {}'],
  ['Zahl der nicht gezählten Beobachtungen fest 0', 'beobachtungen_nicht_gezaehlt: reif.filter(o => !zaehlt(o)).length', 'beobachtungen_nicht_gezaehlt: 0'],
  ['Hinweis-Liste verkehrt', '&& v.median_score < MIN_SIGNAL));', '&& v.median_score > MIN_SIGNAL));'],
  ['TikTok-Score aus der Sehdauer (formate/quelle_je_kanal)', 'score: views + 3 * likes + 5 * comments + 5 * shares, url: `https://www.tiktok.com/@luxestyle.ch/video/${p.videoId}`', "score: ((haltVon('tiktok', p) || { sek: 0 }).sek * 100), url: `https://www.tiktok.com/@luxestyle.ch/video/${p.videoId}`"],
  ['YouTube-Langvideo zählt', 'if (!(dauer > 0 && dauer <= 180)) return null;', ';'],
  ['Längen-Klassen verschoben', "d <= 8 ? '≤ 8 s'", "d <= 7 ? '≤ 8 s'"],
  ['Länge zählt Fotos (Dauer 0)', "o.lart === 'halt' && o.halt.dauer > 0", "o.lart === 'halt'"],
  ['Hook-Art «frage» fehlt', "/\\?\\s*$/.test(h) ? 'frage'", "/\\?\\?\\?\\s*$/.test(h) ? 'frage'"],
  ['Hook-Art «du-ansprache» fehlt', "/\\b(du|dir|dich|dein\\w*)\\b/i.test(h) ? 'du-ansprache'", "/\\bxdu\\b/i.test(h) ? 'du-ansprache'"],
  ['Hook-Art «zahl» fehlt', "/\\d/.test(h) ? 'zahl'", "/xx/.test(h) ? 'zahl'"],
  ['Kanal-Block: Mittelwert statt Median', 'median_sek: rund(median(sek))', 'median_sek: rund(mittel(sek))'],
  ['Kanal-Block ohne Mindest-Aufrufe', 'gut = mit.filter(o => o.halt.ok);', 'gut = mit;'],
  ['Kanal-Block auch ohne Daten befüllt', 'if (gut.length) {', 'if (true) {'],
];

function mutationen() {
  const orig = fs.readFileSync(ECHTES_SKRIPT, 'utf8');
  const ungefangen = [];
  for (const [name, alt, neu] of MUTATIONEN) {
    const anzahl = orig.split(alt).length - 1;
    if (anzahl !== 1) { ungefangen.push(`${name}: Ersetzungsstelle kommt ${anzahl}× vor (muss genau 1× stehen — die Probe ist selbst kaputt)`); console.log(`  KAPUTT      ${name} (${anzahl}×)`); continue; }
    const d = fs.mkdtempSync(path.join(os.tmpdir(), 'slh_mut_'));
    try {
      const kopie = path.join(d, 'social_lernen.mjs'); fs.writeFileSync(kopie, orig.replace(alt, () => neu));
      const { fehler } = pruefen(kopie, { frueh: true });
      console.log((fehler.length ? '  gefangen    ' : '  UNGEFANGEN  ') + name + (fehler.length ? `  (${fehler[0].slice(0, 90)})` : ''));
      if (!fehler.length) ungefangen.push(name);
    } finally { fs.rmSync(d, { recursive: true, force: true }); }
  }
  console.log(`MUTATIONEN: ${MUTATIONEN.length - ungefangen.length}/${MUTATIONEN.length} gefangen` + (ungefangen.length ? ' — PROBLEM: ' + ungefangen.join('; ') : ''));
  return ungefangen.length ? 1 : 0;
}

if (process.argv.includes('--mutationen')) process.exit(mutationen());
const { fehler, n } = pruefen(ECHTES_SKRIPT);
console.log(fehler.length ? `TEST FEHLER (${n} Prüfungen):\n  ` + fehler.join('\n  ') : `TEST BESTANDEN (${n} Prüfungen)`);
process.exit(fehler.length ? 1 : 0);
