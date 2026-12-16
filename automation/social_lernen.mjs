#!/usr/bin/env node
/* social_lernen.mjs — die Lernschleife (Betreiber 22.09.2026: «pure automation mit verbesserung und
 * analyse und lernen mehrmals täglich»). NUR LESEND gegen die Plattformen. Schreibt
 *   · social/_lernen.json      — Gewichte je Hook, Thema, Zeitfenster, Format, Musik, Stimme — JEDES mit n
 *   · dropship/SOCIAL-LERNEN.md — Bericht: belastbare Befunde getrennt von vorläufigen
 *
 * v2 (23.09.2026, Audit-Befund 28): v1 lernte aus Einzelposts — «haustier 7.47» und der Hook «Endlich Ruhe beim
 * Gassi?» 12.68 kamen aus EINEM Reel (Futterspender, Reichweite 191); ein einziger Post versechsfachte ein
 * Themengewicht in 7 h, und der Reel-Motor bevorzugte Hooks nach Zufallstreffern. Jetzt:
 *   1. Mehr Daten: alle Instagram-Posts der letzten TAGE (Default 90, Graph API) + TikTok und Pinterest aus
 *      Metricool (gleiche Reels/Produkte, eigener Kanal-Massstab). Posts unter 24 h zählen nicht (Zahlen wachsen noch).
 *   2. Fairer Massstab: jeder Post wird am Median SEINES Kanals und Formats (±21 Tage) gemessen — ein Reel nicht an
 *      Bildern, ein Juli-Post nicht am September. rel = (Score+5)/(Median+5), gerechnet als ln(rel), gekappt bei ×8.
 *      Die +5 sind ein Rauschboden: Pinterest-Pins haben Median-Scores um 0–4, «7 statt 0» ist Zufall, kein ×8.
 *   3. Glättung (Bayes, Prior = Durchschnitt): vorsprung = Σ ln(rel) / (n + K), K = 3. Ein Einzelpost bewegt ein
 *      Gewicht höchstens um ×1.68; erst viele Posts in dieselbe Richtung ergeben ein starkes Gewicht.
 *   4. n zählt INHALTE (ein Reel auf Instagram und TikTok ist ein Inhalt mit zwei Messungen, gemittelt), nicht Posts.
 *   5. belastbar = n ≥ MIN_N (3). Der Reel-Motor liest `hooks` — dort stehen NUR belastbare Hooks, Wert = vorsprung
 *      (ln-Skala: 0 = Durchschnitt, > 0 besser, < 0 schwächer). Nicht gelistete Hooks zählen im Motor 0 = neutral,
 *      also genau wie ein Durchschnitts-Hook (v1: jeder gemessene Hook schlug jeden ungetesteten, auch ein schwacher).
 *   6. Musik und Stimme als Merkmal aus social/_musik_verlauf.txt (Reel-ID in Spalte 5), verknüpft über
 *      automation/reels_seed.csv (post_url = IG-Permalink bzw. «tiktok:…/video/<id>»).
 *   7. (13.10.2026, R2 A/B-Test) Quelle des Reels: «bild» (bildreel-…, reel/bild_reel.py) oder «video» (cjreel-…) — aus Spalte 8
 *      des Verlaufs («quelle:bild»), sonst aus dem Präfix der Reel-ID, bei Posts ohne Reel-ID (YouTube, FB) über den Produkt-Handle
 *      der Caption, wenn genau eine Quelle dieses Produkt in der Queue hat. «quelle_je_kanal» = Median-Score je Kanal und Quelle,
 *      nur Posts ab 48 h — daran misst bild_reel_auswahl.py die Abbruchregel (Bild < 0,7 × Video).
 *   8. (08.12.2026, C5-lernen — Messrunde «Automation + Social») HALTEN statt Aufrufe, Pinterest ohne Signal zählt nicht.
 *      a) TikTok gibt jedem Post dieselbe Start-Stichprobe: Aufrufe 08.11.–07.12. (Metricool, 75 Posts) Median 234; die 69 Posts mit mehr
 *         als 100 Aufrufen haben einen Variationskoeffizienten von 0,08 — sie tragen kein Signal, also lernte die Schleife aus Zufall (drei
 *         Posts vom 30.09. mit 26–39 Tsd. Aufrufen bei nur 1,0–1,1 s Sehdauer galten als ×8). Was variiert, ist die mittlere Sehdauer
 *         (Variationskoeffizient 0,53; die Videolänge trennt die Posts nach Sehdauer, Permutationstest p 0,03, nach Aufrufen nicht, p 0,90).
 *         Jeder Beitrag mit Sehdauer trägt jetzt `halt`: TikTok Metricool `averageTimeWatched` (Sekunden mit Dezimalen). Ersatz nur, wenn dieses
 *         Feld bei KEINEM TikTok-Post des Laufs da ist (Feld umbenannt): totalTimeWatched/viewCount, ≈ TKPO14/TKPO07, aber NICHT gleich — gemessen
 *         08.12. an den 75 Posts 08.11.–07.12. liegt das Verhältnis zum Hauptfeld bei 0,965–1,361 (Ø 1,06 = im Mittel +6 %, bis +36 %; bei den 69 Posts
 *         mit ≥ 100 Aufrufen 0,989–1,129). Beide Quellen werden darum nie in einer Messlatte gemischt: fehlt das Hauptfeld nur bei einzelnen Posts,
 *         lernen diese aus den Aufrufen. NICHT TKPO15 — die Kennzahl ist abgerundet ganzzahlig und machte aus «Ø 1,95 s» ein «Ø 1,6 s, 64 % höchstens
 *         1 s»; dazu Komplett-Sehrate (nur im Bericht, Einheit unklar: REST 0,0562 = MCP 5,6E-4) und Dauer.
 *         Instagram: averageWatchTime, reelsSkipRate; Facebook: postVideoAvgTimeWatchedSeconds; YouTube-Shorts: averageViewDuration.
 *         Der TikTok-Lernwert ln(rel) kommt, wo `halt` vorliegt (≥ 100 Aufrufe), aus der Sehdauer im Verhältnis zum Median der TikTok-Posts
 *         gleicher Art (Video/Foto, ±21 Tage); sonst unverändert aus den Aufrufen (ein auf 14 Aufrufe gedrosselter Post bleibt ein
 *         Warnzeichen). Instagram, Facebook und YouTube lernen weiter aus ihrem Score (auf Instagram verteilt die Plattform nach Halten:
 *         Skip-Rate ↔ Aufrufe ρ −0,67); ihre Sehdauer steht im Block `halt`. `score`, `formate` und `quelle_je_kanal` (Leser:
 *         bild_reel_auswahl.py) bleiben Aufrufe.
 *      b) Pinterest: 471 von 1128 Beobachtungen (42 %) bei Median-Score 2–3 galten als «belastbar» (03–06 Uhr Gewicht 1,47 bei n 131).
 *         Ein Kanal aus SIGNAL_KANAELE mit Median-Score < MIN_SIGNAL (20) zählt nicht in Themen/Hooks/Musik/Stimme/Quelle/Hashtags, seine
 *         Zeitfenster-Zeilen sind nie «belastbar», und er steht unter `lernbasis` getrennt. Erreichen die Pins je Median 20, zählen sie
 *         von selbst wieder. Die Pins bleiben im Betrieb (Betreiber 01.12.), nur ihre Gewichte zählen nicht.
 *      c) Neu: `laenge` (TikTok-Dauer-Klassen), `hook_typ` (frage / du-ansprache / zahl / aussage), `halt` (je Kanal), `lernbasis`.
 *         Alle alten Schlüssel und Eintragsfelder bleiben (nur additiv). Test: automation/social_lernen_halt_test.mjs (+ --mutationen).
 *      d) Wächter (Nachbesserung 08.12.): fällt die Sehdauer aus (Metricool-Felder geändert, Quelle gestört), lernt TikTok still wieder aus den flachen
 *         Aufrufen — automation/social_lernen_halt_wache.py (Aufseher, stündlich) liest social/_lernen.json und meldet es als «⚠️ SOCIAL-LERNEN».
 * Score (unverändert): Reichweite + 3·Likes + 5·Kommentare + 5·Speichern + 5·Teilen + 0,2·Views (IG);
 *   TikTok: Views + 3·Likes + 5·Kommentare + 5·Teilen; Pinterest: Impressionen + 5·Merken + 3·Pin-Klicks + 10·Ausgehende Klicks.
 *
 * ENV: DRY=1 (nur Tabelle zeigen, nichts schreiben) · TAGE=90 · N=150 (höchstens so viele IG-Posts) · K=3 · MIN_N=3 ·
 *      METRICOOL=0 (Metricool auslassen) · MIN_ALTER_H=24 · META_ACCESS_TOKEN (oder /tmp/meta_page_token) · IG_USER_ID (oder
 *      /tmp/meta_ig_id) · METRICOOL_USER_TOKEN (oder /tmp/metricool.env) · METRICOOL_USER_ID · METRICOOL_BLOG_ID ·
 *      MIN_SIGNAL=20 · SIGNAL_KANAELE=pinterest · HALT_MIN_AUFRUFE_TIKTOK=100 · HALT_BODEN=0.25
 */
import fs from 'node:fs';

const DRY = process.env.DRY === '1';
const TAGE = parseFloat(process.env.TAGE || '90');
const N_MAX = parseInt(process.env.N || '150', 10);
const K = parseFloat(process.env.K || '3');
const MIN_N = parseInt(process.env.MIN_N || '3', 10);
const KAPPE = Math.log(8);
const RAUSCH = 5;                   // Rauschboden: kleine Zahlen (Pins mit 0–10 Impressionen) erzeugen keine Riesen-Verhältnisse
const MIN_ALTER_H = parseFloat(process.env.MIN_ALTER_H || '24');   // jüngere Posts zählen nicht (Zahlen wachsen noch)
// 08.12.2026 (C5-lernen): Halten statt Aufrufe, Rauschkanäle zählen nicht
const MIN_SIGNAL = parseFloat(process.env.MIN_SIGNAL || '20');     // Median-Score, ab dem ein Kanal in SIGNAL_KANAELE mitzählt (Pinterest 08.12.: 2–3)
const SIGNAL_KANAELE = new Set((process.env.SIGNAL_KANAELE || 'pinterest').split(',').map(s => s.trim()).filter(Boolean));
const HALT_MIN_AUFRUFE = { tiktok: parseInt(process.env.HALT_MIN_AUFRUFE_TIKTOK || '100', 10), instagram: 30, facebook: 30, youtube: 30 };   // darunter ist ein Mittelwert Zufall
const HALT_BODEN = parseFloat(process.env.HALT_BODEN || '0.25');   // Sekunden: Rauschboden im Verhältnis (wie RAUSCH bei den Scores)
const TOK = (process.env.META_ACCESS_TOKEN || (fs.existsSync('/tmp/meta_page_token') ? fs.readFileSync('/tmp/meta_page_token', 'utf8') : '')).trim();
const IG = (process.env.IG_USER_ID || (fs.existsSync('/tmp/meta_ig_id') ? fs.readFileSync('/tmp/meta_ig_id', 'utf8') : '')).trim();
// 09.10.2026: Meta-Datenzugang endete 05.10. — vorher hiess «kein Token» No-op, und der Autopilot rief das Lernen nur im
// Meta-Zweig auf: 4 Tage ohne Lernen. Jetzt: Instagram über Metricool, wenn die Graph-API nichts liefert; dazu FB-Reels + YouTube.
const META = !!(TOK && IG);
const V = 'v21.0';
const JETZT = Date.now();
const AB = JETZT - TAGE * 86400000;
const schlaf = ms => new Promise(r => setTimeout(r, ms));
const rund = (x, s = 2) => Math.round(x * 10 ** s) / 10 ** s;
const median = a => { const s = [...a].sort((x, y) => x - y); const m = Math.floor(s.length / 2); return s.length ? (s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2) : 0; };
// Kennzahlen für den Block «halt» (alles Population, Zahlen immer mit n)
const quantil = (a, p) => { const s = [...a].sort((x, y) => x - y); if (!s.length) return null; const i = (s.length - 1) * p, lo = Math.floor(i), hi = Math.ceil(i); return s[lo] + (s[hi] - s[lo]) * (i - lo); };
const mittel = a => a.reduce((s, x) => s + x, 0) / a.length;
const variationskoeff = a => { if (a.length < 2) return null; const m = mittel(a); return m > 0 ? Math.sqrt(mittel(a.map(x => (x - m) ** 2))) / m : null; };
const raenge = a => { const ix = a.map((v, i) => [v, i]).sort((x, y) => x[0] - y[0]); const r = new Array(a.length); for (let k = 0; k < ix.length;) { let j = k; while (j + 1 < ix.length && ix[j + 1][0] === ix[k][0]) j++; for (let m = k; m <= j; m++) r[ix[m][1]] = (k + j) / 2 + 1; k = j + 1; } return r; };
const spearman = (x, y) => {
  if (x.length < 5 || x.length !== y.length) return null;
  const a = raenge(x), b = raenge(y), ma = mittel(a), mb = mittel(b);
  const z = a.reduce((s, v, i) => s + (v - ma) * (b[i] - mb), 0), n = Math.sqrt(a.reduce((s, v) => s + (v - ma) ** 2, 0) * b.reduce((s, v) => s + (v - mb) ** 2, 0));
  return n > 0 ? z / n : null;
};
const endlich = x => (typeof x === 'number' && Number.isFinite(x)) ? x : null;
// Halte-Kennzahl eines Beitrags (nur Videos). sek = mittlere Sehdauer in Sekunden MIT Dezimalen. Fehlt etwas Brauchbares → null (nie raten).
// ok = genug Aufrufe, damit der Mittelwert mehr als Zufall ist (TikTok normal ~230 Aufrufe; 12–14 = gedrosselt, dann gilt der Aufrufe-Wert).
// rueckfall (nur TikTok): totalTimeWatched/viewCount statt des Hauptfelds averageTimeWatched — NUR wenn das Hauptfeld bei keinem Post des Laufs da ist
// (≈, nicht gleich: im Mittel +6 %, bis +36 %; nie in einer Messlatte mischen). Vorgabe false = nie raten.
function haltVon(kanal, p, rueckfall = false) {
  let sek = null, dauer = null, aufrufe = null, komplett = null, skip = null;
  if (kanal === 'tiktok') {
    aufrufe = endlich(p.viewCount); dauer = endlich(p.duration); sek = endlich(p.averageTimeWatched); komplett = endlich(p.fullVideoWatchedRate);
    const gesamt = endlich(p.totalTimeWatched);
    if (!(sek > 0) && rueckfall && gesamt !== null && aufrufe > 0) sek = gesamt / aufrufe;     // ≈ TKPO14 / TKPO07 (TKPO15 ist abgerundet ganzzahlig)
  } else if (kanal === 'instagram') {
    aufrufe = endlich(p.views); dauer = endlich(p.durationSeconds); sek = endlich(p.averageWatchTime); skip = endlich(p.reelsSkipRate);
  } else if (kanal === 'facebook') {
    aufrufe = endlich(p.blueReelsPlayCount); dauer = endlich(p.length); sek = endlich(p.postVideoAvgTimeWatchedSeconds);
  } else if (kanal === 'youtube') {
    aufrufe = endlich(p.views); dauer = endlich(p.durationSeconds); sek = endlich(p.averageViewDuration);
    if (!(dauer > 0 && dauer <= 180)) return null;                                 // Langvideos (Ø bis 1773 s) sind keine Shorts
  } else return null;
  if (!(sek > 0) || sek > 3600) return null;
  return { sek, dauer: dauer > 0 ? dauer : null, anteil: dauer > 0 ? sek / dauer : null, aufrufe: aufrufe || 0, komplett, skip, ok: (aufrufe || 0) >= (HALT_MIN_AUFRUFE[kanal] || 30) };
}

async function holJson(url) {
  for (let a = 0; a < 3; a++) { try { const r = await fetch(url); return await r.json(); } catch { await schlaf(2000 * (a + 1)); } }
  return {};
}
function graphUrl(pfad, params = {}) {
  const u = new URL(`https://graph.facebook.com/${V}/${pfad}`);
  for (const [k, v] of Object.entries(params)) u.searchParams.set(k, v);
  u.searchParams.set('access_token', TOK); return u.toString();
}

// ---------------------------------------------------------------- Einteilung (Kopie aus cj_video_reel_engine.mjs)
// Gleiche Themen wie der Reel-Motor, damit ein gelerntes Gewicht zu seiner Einteilung passt.
function thema(t) {
  const s = t.toLowerCase();
  if (/hund|katze|haustier|welpe|\bpet\b/.test(s)) return 'haustier';
  if (/fitness|yoga|training|hantel|widerstand|faszien|sport/.test(s)) return 'fitness';
  if (/küche|kuchen|mixer|kaffee|tee|entsafter|grill|messbecher|topf|pfanne/.test(s)) return 'kueche';
  if (/kind|baby|kleinkind|spielzeug|lern/.test(s)) return 'kinder';
  if (/lampe|licht|led|deko|vase|kerze|diffuser|aroma|kissen|decke|organizer|regal/.test(s)) return 'home';
  if (/beamer|projektor|kopfhörer|kopfhoerer|lautsprecher|ladegerät|kabel|usb|bluetooth|smart|kamera|drohne|gadget|tracker|hülle|huelle/.test(s)) return 'gadget';
  if (/serum|gua|roller|creme|pflege|haar|nagel|wimper|augenbraue|makeup|make-up|massage|beauty|glätt/.test(s)) return 'beauty';
  if (/kette|ohrring|armreif|armband|\bring\b|schmuck|anhänger|uhr/.test(s)) return 'schmuck';
  if (/kleid|rock|bluse|hose|jacke|mantel|hoodie|shirt|pullover|sneaker|schuh|tasche|rucksack|gürtel|schal|cap|mütze/.test(s)) return 'mode';
  return 'allgemein';
}
// Themen-Text: die ersten drei Zeilen ohne Hashtags (Hashtags waren teils falsch, z. B. #skincare auf einem Bauchroller)
// plus der Produkt-Handle, wenn der Text ihn trägt.
function themenText(caption) {
  const h = (/luxestyle\.ch\/products\/([\w%-]+)/.exec(caption || '') || [])[1] || '';
  return String(caption || '').split('\n').slice(0, 3).join(' ').replace(/#\S+/g, ' ') + ' ' + h.replace(/-/g, ' ');
}
// Hook = erste Zeile ohne Emoji/Anführungszeichen (v1 nahm Emoji ohne u-Flag heraus und zerschnitt dabei Ersatzpaare:
// «\udf0d» stand in der JSON). Code-Punkte, nicht UTF-16-Einheiten, werden gekürzt.
function hookVon(caption) {
  const z = String(caption || '').split('\n')[0]
    .replace(/[\p{Extended_Pictographic}\p{Regional_Indicator}\u{1F3FB}-\u{1F3FF}\uFE0F\u200D]/gu, '')
    .replace(/[«»"]/g, '').replace(/\s+/g, ' ').trim();
  return Array.from(z).slice(0, 60).join('').trim() || null;
}
const capSig = s => String(s || '').toLowerCase().replace(/#.*$/s, '').replace(/[^a-z0-9äöü ]/g, '').replace(/\s+/g, ' ').trim().slice(0, 45);
const handleVon = s => (/luxestyle\.ch\/products\/([\w%-]+)/.exec(s || '') || [])[1] || null;

// ---------------------------------------------------------------- Zuordnung Reel-ID ↔ Post (reels_seed.csv)
function parseCsv(text) {
  const rows = []; let row = [], cur = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += c; }
    else if (c === '"') q = true; else if (c === ',') { row.push(cur); cur = ''; }
    else if (c === '\n') { row.push(cur); rows.push(row); row = []; cur = ''; } else if (c !== '\r') cur += c;
  }
  if (cur.length || row.length) { row.push(cur); rows.push(row); }
  return rows;
}
const reelVon = new Map();      // 'ig:<shortcode>' | 'igid:<media-id>' | 'tt:<videoId>' → {id, caption}
const handleQuellen = new Map(); // Produkt-Handle → Set der Reel-Quellen in der Queue (bild|video) — für Posts ohne Reel-ID
const quelleVonId = id => /^bildreel-/.test(id || '') ? 'bild' : /^cjreel-/.test(id || '') ? 'video' : null;
const reelCaption = new Map();  // Reel-ID → Caption aus der Queue (Hook = erste Zeile, Wahrheit des Motors)
try {
  const rows = parseCsv(fs.readFileSync('automation/reels_seed.csv', 'utf8'));
  const ix = Object.fromEntries(rows[0].map((h, i) => [h.trim(), i]));
  for (const r of rows.slice(1)) {
    const id = (r[ix.id] || '').trim(), pu = r[ix.post_url] || ''; if (!id) continue;
    reelCaption.set(id, r[ix.caption] || '');
    const q = quelleVonId(id), hq = id.startsWith('bildreel-') ? id.slice(9) : handleVon(r[ix.caption] || '');
    if (q && hq) (handleQuellen.get(hq) || handleQuellen.set(hq, new Set()).get(hq)).add(q);
    for (const m of pu.matchAll(/instagram\.com\/(?:reel|reels|p)\/([\w-]+)/g)) reelVon.set('ig:' + m[1], id);
    for (const m of pu.matchAll(/tiktok\.com\/@[^/\s]+\/video\/(\d+)/g)) reelVon.set('tt:' + m[1], id);
    const nackt = /^\s*(\d{15,20})\s*$/.exec(pu); if (nackt) reelVon.set('igid:' + nackt[1], id);
  }
} catch (e) { console.log('   reels_seed.csv nicht lesbar:', String(e.message || e).slice(0, 80)); }
// 15.12.2026 (Musik-Workflow Schritt 5a): seit 06.10. trägt reels_seed.csv für IG-Reels über Metricool nur «metricool:<id> fb:<id>»
// (GEMESSEN: 82 IG-Reels seit 06.10., 0 mit Reel-ID). automation/post_adressen_nachtrag.py liest den Metricool-Planer (nur GET) und
// schreibt die öffentlichen Adressen nach social/_post_adressen.tsv (reel_id · netz · mc_id · url · termin · nachgetragen).
// Vor jedem echten Lauf einmal nachtragen (DRY liest nur), dann wie post_url zuordnen. POST_NACHTRAG=0 schaltet den Aufruf ab.
const POST_ADRESSEN = 'social/_post_adressen.tsv';
if (!DRY && process.env.POST_NACHTRAG !== '0') {
  try {
    const { spawnSync } = await import('node:child_process');
    const r = spawnSync('python3', ['automation/post_adressen_nachtrag.py'], { encoding: 'utf8', timeout: 180000 });
    const zeile = ((r.stdout || '') + (r.stderr || '')).trim().split('\n').pop();
    if (zeile) console.log('   ' + zeile.slice(0, 200));
  } catch (e) { console.log('   Post-Adressen-Nachtrag nicht gelaufen:', String(e.message || e).slice(0, 80)); }
}
let adressenNachtrag = 0;
try {
  for (const z of fs.readFileSync(POST_ADRESSEN, 'utf8').split('\n')) {
    const [id, netz, , url] = z.split('\t'); if (!id || !url) continue;
    let k = null;
    if (netz === 'instagram') { const m = /instagram\.com\/(?:reel|reels|p)\/([\w-]+)/.exec(url); if (m) k = 'ig:' + m[1]; }
    else if (netz === 'tiktok') { const m = /tiktok\.com\/@[^/\s]+\/video\/(\d+)/.exec(url); if (m) k = 'tt:' + m[1]; }
    if (k && !reelVon.has(k)) { reelVon.set(k, id); adressenNachtrag++; }
  }
} catch { /* Datei fehlt: nur post_url */ }
const kurzcode = url => (/instagram\.com\/(?:reel|reels|p)\/([\w-]+)/.exec(url || '') || [])[1] || null;

// Musik-Verlauf: Zeit · Musikdatei · Einstieg · Thema · Reel-ID · stimme:ja|nein · Stimme/Grund (TSV, ohne Kopf)
const VERLAUF = 'social/_musik_verlauf.txt';
const musikZeilen = new Map();
let verlaufZeilen = 0;
if (fs.existsSync(VERLAUF)) {
  for (const z of fs.readFileSync(VERLAUF, 'utf8').split('\n')) {
    const f = z.split('\t'); if (f.length < 5 || !f[4]) continue; verlaufZeilen++;
    const e = { t: Date.parse(f[0]) || 0, musik: (f[1] || '').split('/').pop(), thema: f[3] || '', stimme: /stimme:ja/.test(f[5] || '') ? 'mit Stimme' : (f[5] ? 'ohne Stimme' : null),
      quelle: (/^quelle:(\w+)/.exec(f[7] || '') || [])[1] || null };
    (musikZeilen.get(f[4]) || musikZeilen.set(f[4], []).get(f[4])).push(e);
  }
}
// Die Fassung, die gepostet wurde: letzte Verlaufszeile VOR dem ersten Post (+5 Min). Später neu gerendert = unbekannt.
function musikFuer(reelId, ersterPost) {
  const l = (musikZeilen.get(reelId) || []).filter(e => e.t && e.t <= ersterPost + 5 * 60000).sort((a, b) => a.t - b.t);
  return l.length ? l[l.length - 1] : null;
}

// ---------------------------------------------------------------- Messungen lesen
const obs = [];      // {kanal, format, t, caption, score, reach, likes, comments, saved, shares, views, url, reelId}
const quellen = { instagram: 0, tiktok: 0, pinterest: 0, facebook: 0, youtube: 0, fehler: [] };

// Instagram (Graph API, paginiert bis TAGE oder N)
if (META) {
  let url = graphUrl(`${IG}/media`, { fields: 'id,caption,media_type,media_product_type,timestamp,like_count,comments_count,permalink', limit: '50' });
  const medien = [];
  for (let s = 0; s < 8 && url && medien.length < N_MAX; s++) {
    const j = await holJson(url);
    if (!Array.isArray(j.data)) { quellen.fehler.push('Instagram: ' + (j.error?.message || 'keine Antwort').slice(0, 80)); break; }
    let alt = false;
    for (const m of j.data) { if (Date.parse(m.timestamp) < AB) { alt = true; break; } medien.push(m); if (medien.length >= N_MAX) break; }
    url = alt ? null : j.paging?.next || null;
  }
  for (const m of medien) {
    const format = m.media_type === 'CAROUSEL_ALBUM' ? 'karussell' : (m.media_product_type === 'REELS' || m.media_type === 'VIDEO') ? 'reel' : 'bild';
    const metriken = format === 'reel' ? 'reach,saved,shares,views' : 'reach,saved,shares';
    let ins = await holJson(graphUrl(`${m.id}/insights`, { metric: metriken }));
    if (ins.error) ins = await holJson(graphUrl(`${m.id}/insights`, { metric: 'reach,saved' }));
    const w = {}; for (const d of (ins.data || [])) w[d.name] = d.values?.[0]?.value ?? d.total_value?.value ?? 0;
    const reach = Number(w.reach || 0), likes = Number(m.like_count || 0), comments = Number(m.comments_count || 0), saved = Number(w.saved || 0), shares = Number(w.shares || 0), views = Number(w.views || 0);
    const kc = kurzcode(m.permalink);
    const reelId = (kc && reelVon.get('ig:' + kc)) || reelVon.get('igid:' + m.id) || null;
    obs.push({ kanal: 'instagram', format, t: Date.parse(m.timestamp), caption: m.caption || '', reach, likes, comments, saved, shares, views,
      score: reach + 3 * likes + 5 * comments + 5 * saved + 5 * shares + 0.2 * views, url: m.permalink, reelId });
  }
  quellen.instagram = medien.length;
}

// Metricool: TikTok und Pinterest (Instagram kommt direkt aus der Graph API; Facebook hat 16 von 176 Posts mit Zahlen > 0)
function mcToken() {
  if (process.env.METRICOOL_USER_TOKEN) return process.env.METRICOOL_USER_TOKEN.trim();
  try { const m = /METRICOOL_USER_TOKEN=([^\s'"]+)/.exec(fs.readFileSync('/tmp/metricool.env', 'utf8')); if (m) return m[1]; } catch {}
  return '';
}
const MC = process.env.METRICOOL === '0' ? '' : mcToken();
if (MC) {
  const tag = t => new Date(t).toISOString().slice(0, 10);
  const q = `userId=${process.env.METRICOOL_USER_ID || '4801419'}&blogId=${process.env.METRICOOL_BLOG_ID || '6227837'}&from=${tag(AB)}T00:00:00&to=${tag(JETZT + 86400000)}T23:59:59&timezone=${encodeURIComponent('Europe/Zurich')}`;
  async function mc(netz) {
    for (let a = 0; a < 3; a++) {
      try {
        const pfad = netz.includes('/') ? netz : `posts/${netz}`;   // 09.10.: auch reels/instagram, reels/facebook, posts/youtube
        const r = await fetch(`https://app.metricool.com/api/v2/analytics/${pfad}?${q}`, { headers: { 'X-Mc-Auth': MC } });
        const j = await r.json(); if (Array.isArray(j.data)) return j.data;
        quellen.fehler.push(`Metricool ${netz}: HTTP ${r.status}`); return [];
      } catch { await schlaf(2000 * (a + 1)); }
    }
    quellen.fehler.push(`Metricool ${netz}: nicht erreichbar`); return [];
  }
  const tiktokPosts = await mc('tiktok');
  // Hauptfeld averageTimeWatched bei mindestens einem Post des Laufs da? Nur wenn bei KEINEM, gilt der Ersatz totalTimeWatched/viewCount (nie mischen).
  const tiktokHauptfeld = tiktokPosts.some(p => Date.parse(p.createTime) >= AB && endlich(p.averageTimeWatched) > 0);
  for (const p of tiktokPosts) {
    const t = Date.parse(p.createTime); if (!t || t < AB) continue;
    const views = Number(p.viewCount || 0), likes = Number(p.likeCount || 0), comments = Number(p.commentCount || 0), shares = Number(p.shareCount || 0);
    obs.push({ kanal: 'tiktok', format: 'reel', t, caption: p.videoDescription || p.title || '', reach: Number(p.reach || 0), likes, comments, saved: 0, shares, views,
      score: views + 3 * likes + 5 * comments + 5 * shares, url: `https://www.tiktok.com/@luxestyle.ch/video/${p.videoId}`, reelId: reelVon.get('tt:' + p.videoId) || null,
      halt: haltVon('tiktok', p, !tiktokHauptfeld), typ: String(p.type || 'video').toLowerCase() });
    quellen.tiktok++;
  }
  // Metricool-Zeit {dateTime, timezone:"Europe/Madrid"} → ms (Madrid = Zürich-Zeitzone; Offset über Intl, Sommer-/Winterzeit)
  const mcZeit = d => {
    if (!d) return 0; if (typeof d === 'string') return Date.parse(d);
    const roh = Date.parse((d.dateTime || '') + 'Z'); if (!roh) return 0;
    const tz = d.timezone || 'Europe/Zurich';
    const teil = new Intl.DateTimeFormat('en-US', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' }).formatToParts(new Date(roh));
    const g = Object.fromEntries(teil.map(x => [x.type, x.value]));
    const alsUtc = Date.UTC(+g.year, +g.month - 1, +g.day, +g.hour, +g.minute, +g.second);
    return roh - (alsUtc - roh);
  };
  // 09.10.2026: Instagram über Metricool (Meta-Datenzugang seit 05.10. aus)
  // 13.10.2026 (R2): die Graph-API liefert seit dem Ende des Meta-Datenzugangs (05.10.) nur noch alte Posts — mit «nur wenn die
  // Graph-API nichts liefert» fehlten alle IG-Posts ab 06.10. (GEMESSEN: Bild-Reel «Provence» 06.10. fehlte, Graph 136 Posts).
  // Jetzt immer Metricool dazu; Posts, die die Graph-API schon hat (gleicher Kurzcode), zählen nicht doppelt.
  const igSchon = new Set(obs.filter(o => o.kanal === 'instagram').map(o => kurzcode(o.url)).filter(Boolean));
  {
    for (const [ep, fmt] of [['posts/instagram', null], ['reels/instagram', 'reel']]) {
      for (const p of await mc(ep)) {
        const t = mcZeit(p.publishedAt); if (!t || t < AB) continue;
        if (!fmt && /REEL/.test(p.type || '')) continue;            // Reels kommen aus reels/instagram
        const format = fmt || (/CAROUSEL/.test(p.type || '') ? 'karussell' : 'bild');
        const reach = Number(p.reach || 0), likes = Number(p.likes || 0), comments = Number(p.comments || 0), saved = Number(p.saved || 0), shares = Number(p.shares || 0), views = Number(p.views || 0);
        const kc = kurzcode(p.url);
        if (kc && igSchon.has(kc)) continue;
        if (kc) igSchon.add(kc);
        obs.push({ kanal: 'instagram', format, t, caption: p.content || '', reach, likes, comments, saved, shares, views,
          score: reach + 3 * likes + 5 * comments + 5 * saved + 5 * shares + 0.2 * views, url: p.url || '', reelId: (kc && reelVon.get('ig:' + kc)) || null,
          halt: format === 'reel' ? haltVon('instagram', p) : null });
        quellen.instagram++;
      }
    }
  }
  // 09.10.2026: Facebook-Reels (seit 06.10. über Metricool 140–205 Plays, vorher 0–5) und YouTube Shorts (Median ~170)
  for (const p of await mc('reels/facebook')) {
    const t = mcZeit(p.created); if (!t || t < AB) continue;
    const views = Number(p.blueReelsPlayCount || 0), likes = Number(p.postVideoReactions || 0), shares = Number(p.postVideoSocialActions || 0);
    obs.push({ kanal: 'facebook', format: 'reel', t, caption: p.description || '', reach: Number(p.postImpressionsUnique || 0), likes, comments: 0, saved: 0, shares, views,
      score: views + 5 * likes + 5 * shares, url: p.reelUrl || '', reelId: null, halt: haltVon('facebook', p) });
    quellen.facebook++;
  }
  for (const p of await mc('posts/youtube')) {
    const t = mcZeit(p.publishedAt); if (!t || t < AB) continue;
    const views = Number(p.views || 0), likes = Number(p.likes || 0), comments = Number(p.comments || 0), shares = Number(p.shares || 0);
    obs.push({ kanal: 'youtube', format: 'reel', t, caption: `${p.title || ''}\n${p.description || ''}`, reach: 0, likes, comments, saved: 0, shares, views,
      score: views + 3 * likes + 5 * comments + 5 * shares, url: p.watchUrl || '', reelId: null, halt: haltVon('youtube', p) });
    quellen.youtube++;
  }
  for (const p of await mc('pinterest')) {
    const t = Date.parse(p.createdAt); if (!t || t < AB) continue;
    const kc = kurzcode(p.link);
    obs.push({ kanal: 'pinterest', format: p.mediaType === 'video' ? 'pin-video' : 'pin', t, caption: `${p.title || ''}\n${p.description || ''}\n${p.link || ''}`,
      reach: Number(p.impressions || 0), likes: 0, comments: 0, saved: Number(p.saves || 0), shares: 0, views: 0,
      score: Number(p.impressions || 0) + 5 * Number(p.saves || 0) + 3 * Number(p.pinClicks || 0) + 10 * Number(p.outboundClicks || 0),
      url: p.link || '', reelId: (kc && reelVon.get('ig:' + kc)) || null, pinKlicks: Number(p.pinClicks || 0), ausgehend: Number(p.outboundClicks || 0) });
    quellen.pinterest++;
  }
} else if (process.env.METRICOOL !== '0') quellen.fehler.push('Metricool: kein Token (Env oder /tmp/metricool.env) → nur Instagram');

// Quelle je Reel-Beobachtung (R2): Reel-ID-Präfix, sonst eindeutiger Produkt-Handle der Caption (YouTube/FB tragen keine Reel-ID)
for (const o of obs) {
  if (o.format !== 'reel') continue;
  const vq = o.reelId ? (musikZeilen.get(o.reelId) || []).map(e => e.quelle).find(Boolean) : null;
  const hq = handleQuellen.get(handleVon(o.caption) || '');
  o.quelle = vq || quelleVonId(o.reelId) || (hq && hq.size === 1 ? [...hq][0] : null);
}
const reif = obs.filter(o => JETZT - o.t >= MIN_ALTER_H * 3600000);
const zuJung = obs.length - reif.length;
if (!reif.length) { console.log('Keine auswertbaren Posts (Token/Netz?) → nichts gelernt.', quellen.fehler.join(' · ')); process.exit(0); }

// ---------------------------------------------------------------- Massstab je Post: Median seines Kanals+Formats (±21 T)
const FENSTER = 21 * 86400000;
for (const o of reif) {
  const stufen = [
    p => p.kanal === o.kanal && p.format === o.format && Math.abs(p.t - o.t) <= FENSTER,
    p => p.kanal === o.kanal && p.format === o.format,
    p => p.kanal === o.kanal && Math.abs(p.t - o.t) <= FENSTER,
    p => p.kanal === o.kanal,
  ];
  let peers = []; for (const f of stufen) { peers = reif.filter(f); if (peers.length >= 5) break; }
  o.med = median(peers.map(p => p.score));
  o.l = Math.max(-KAPPE, Math.min(KAPPE, Math.log((o.score + RAUSCH) / (o.med + RAUSCH))));
}

// ---------------------------------------------------------------- Halte-Mass (08.12.2026, C5-lernen)
// TikTok: wo `halt` vorliegt (≥ 100 Aufrufe), kommt ln(rel) aus der Sehdauer im Verhältnis zum Median der TikTok-Posts gleicher Art
// (Video/Foto) im Fenster ±21 Tage — nicht aus den Aufrufen (flach). Sonst bleibt der Aufrufe-Wert. `score`/`med` bleiben Aufrufe.
const haltArt = o => o.kanal === 'tiktok' ? (o.typ || 'video') : o.format;
for (const o of reif) {
  o.lart = 'aufrufe';
  if (o.kanal !== 'tiktok' || !o.halt || !o.halt.ok) continue;
  const mitHalt = p => p.kanal === 'tiktok' && p.halt && p.halt.ok;
  const stufen = [
    p => mitHalt(p) && haltArt(p) === haltArt(o) && Math.abs(p.t - o.t) <= FENSTER,
    p => mitHalt(p) && haltArt(p) === haltArt(o),
    p => mitHalt(p) && Math.abs(p.t - o.t) <= FENSTER,
    p => mitHalt(p),
  ];
  let peers = []; for (const f of stufen) { peers = reif.filter(f); if (peers.length >= 5) break; }
  o.haltMed = median(peers.map(p => p.halt.sek));
  o.l = Math.max(-KAPPE, Math.min(KAPPE, Math.log((o.halt.sek + HALT_BODEN) / (o.haltMed + HALT_BODEN))));
  o.lart = 'halt';
}
// Rauschkanäle: Kanal aus SIGNAL_KANAELE mit Median-Score < MIN_SIGNAL (Pinterest 08.12.: 2–3) — seine Posts zählen nicht in die Gewichte.
const rausch = new Map();
for (const k of SIGNAL_KANAELE) {
  const s = reif.filter(o => o.kanal === k).map(o => o.score);
  if (s.length && median(s) < MIN_SIGNAL) rausch.set(k, { n: s.length, median_score: rund(median(s), 1) });
}
const zaehlt = o => !rausch.has(o.kanal);

// ---------------------------------------------------------------- Inhalte (ein Reel auf IG + TikTok + Pin = ein Inhalt)
// Ältere Pins verlinken nur einen Instagram-Post (ohne Titel) → sie gehören zum Inhalt dieses Posts.
const inhalte = new Map(), igInhalt = new Map();
const zuordnen = (o, key) => { (inhalte.get(key) || inhalte.set(key, { key, obs: [] }).get(key)).obs.push(o); };
for (const o of reif.filter(o => o.kanal !== 'pinterest' && zaehlt(o))) {
  const h = handleVon(o.caption);
  const key = o.reelId || (h ? 'produkt:' + h : 'sig:' + capSig(o.caption) + ':' + o.kanal);
  if (o.kanal === 'instagram' && kurzcode(o.url)) igInhalt.set(kurzcode(o.url), key);
  zuordnen(o, key);
}
for (const o of reif.filter(o => o.kanal === 'pinterest' && zaehlt(o))) {
  const h = handleVon(o.caption), kc = kurzcode(o.url);
  zuordnen(o, o.reelId || (kc && igInhalt.get(kc)) || (h ? 'produkt:' + h : 'pin:' + (kc || capSig(o.caption))));
}
let musikVerknuepft = 0;
for (const c of inhalte.values()) {
  c.l = c.obs.reduce((s, o) => s + o.l, 0) / c.obs.length;
  const erster = Math.min(...c.obs.map(o => o.t));
  const reelId = c.obs.find(o => o.reelId)?.reelId || null;
  const istReel = c.obs.some(o => o.format === 'reel');
  const queueCap = reelId ? reelCaption.get(reelId) : '';
  const igCap = c.obs.find(o => o.kanal === 'instagram')?.caption || '';
  const mz = reelId ? musikFuer(reelId, erster) : null;
  c.thema = mz?.thema || thema(themenText(queueCap || igCap || c.obs[0].caption));
  // Hook nur bei Reels: aus der Queue (Wahrheit des Motors), sonst aus der IG-Caption. Metricool liefert TikTok-Texte
  // ohne Zeilenumbrüche — dort gäbe «erste Zeile» den ganzen Text.
  c.hook = istReel ? hookVon(queueCap || igCap) : null;
  c.musik = mz?.musik || null; c.stimme = mz?.stimme || null; if (mz) musikVerknuepft++;
  c.quelle = istReel ? (mz?.quelle || quelleVonId(reelId) || c.obs.find(o => o.quelle)?.quelle || null) : null;
}

// ---------------------------------------------------------------- Gewichte mit n
function gruppe(elemente, schluessel) {
  const g = new Map();
  for (const e of elemente) { const k = schluessel(e); if (k == null) continue; (g.get(k) || g.set(k, []).get(k)).push(e.l); }
  const aus = {};
  for (const [k, ls] of [...g.entries()].sort((a, b) => b[1].reduce((s, x) => s + x, 0) / (b[1].length + K) - a[1].reduce((s, x) => s + x, 0) / (a[1].length + K))) {
    const n = ls.length, vorsprung = ls.reduce((s, x) => s + x, 0) / (n + K);
    aus[k] = { n, gewicht: rund(Math.exp(vorsprung)), vorsprung: rund(vorsprung, 3), median_rel: rund(Math.exp(median(ls))), belastbar: n >= MIN_N };
  }
  return aus;
}
const C = [...inhalte.values()];
const stundeCH = t => Number(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Zurich', hour: '2-digit', hourCycle: 'h23' }).format(new Date(t)));
const block = t => { const a = Math.floor(stundeCH(t) / 3) * 3; return `${String(a).padStart(2, '0')}–${String(a + 3).padStart(2, '0')}`; };
const themen = gruppe(C, c => c.thema);
const hooksDetail = gruppe(C, c => c.hook);
const musik = gruppe(C, c => c.musik);
const stimme = gruppe(C, c => c.stimme);
const quelle = gruppe(C, c => c.quelle);
// A/B-Rohwerte je Kanal und Quelle (Posts ab 48 h): Median des Kanal-Scores — Abbruchregel in bild_reel_auswahl.py
const quelleJeKanal = {};
for (const o of reif.filter(o => o.quelle && JETZT - o.t >= 48 * 3600000)) { const k = `${o.kanal} ${o.quelle}`; (quelleJeKanal[k] ||= []).push(o); }
for (const [k, l] of Object.entries(quelleJeKanal)) quelleJeKanal[k] = { n: l.length, median_score: rund(median(l.map(o => o.score)), 1), median_views: rund(median(l.map(o => o.views)), 1) };
// 16.12.2026 (Video-Nachschub): ZEITGLEICHER Vergleich je Kanal — nur Posts ab dem ersten Bild-Reel dieses Kanals (beide Quellen).
// GEMESSEN 16.12.: die Video-Reels stammen grossteils aus Sep/Okt (andere Reichweite), die Bild-Reels aus Okt–Dez; der Rohvergleich oben
// mischt also Zeit und Format. Die zeitbereinigte Gesamtsicht «quelle» zeigte Bild 0.85 vs Video 1.09 (−22 %), roh YouTube 59 vs 182 (−68 %).
// bild_reel_auswahl.netze_aus() nimmt diesen Block, sobald beide Seiten ≥ 10 Posts haben, sonst den Rohblock.
const quelleJeKanalZeitgleich = {};
{
  const erstBild = {};
  for (const o of reif) if (o.quelle === 'bild' && JETZT - o.t >= 48 * 3600000) erstBild[o.kanal] = Math.min(erstBild[o.kanal] ?? Infinity, o.t);
  const g = {};
  for (const o of reif.filter(o => o.quelle && JETZT - o.t >= 48 * 3600000 && erstBild[o.kanal] != null && o.t >= erstBild[o.kanal])) (g[`${o.kanal} ${o.quelle}`] ||= []).push(o);
  for (const [k, l] of Object.entries(g)) quelleJeKanalZeitgleich[k] = { n: l.length, median_score: rund(median(l.map(o => o.score)), 1), median_views: rund(median(l.map(o => o.views)), 1), ab: new Date(erstBild[k.split(' ')[0]]).toISOString().slice(0, 10) };
}
const zeitfenster = gruppe(reif, o => `${o.kanal} ${block(o.t)}`);
// Rauschkanal: seine Zeilen bleiben sichtbar, sind aber nie «belastbar» (Pinterest 08.12.: 8 von 8 Zeilen waren es, Median-Score 2–3)
for (const [k, v] of Object.entries(zeitfenster)) {
  const r = rausch.get(k.split(' ')[0]);
  if (r) { v.belastbar = false; v.grund = `Rauschkanal: Median-Score ${r.median_score} < ${MIN_SIGNAL}`; }
}
// 04.10.2026 (Betreiber «hastag auch setzten für mehr follower»): Hashtags je Post gemessen — jeder Tag eines Posts
// bekommt dessen ln(rel). IG erlaubt seit 12/2025 nur 5 Tags; welche 5, entscheidet diese Tabelle (hashtag_wahl in lib/hashtags.mjs).
const hashtags = gruppe(reif.filter(zaehlt).flatMap(o => [...new Set((o.caption.match(/#[\p{L}\p{N}_]+/gu) || []).map(t => t.toLowerCase()))]
  .map(tag => ({ tag, l: o.l }))), e => e.tag);
const hooks = Object.fromEntries(Object.entries(hooksDetail).filter(([, v]) => v.belastbar).map(([k, v]) => [k, v.vorsprung]));
const formate = {};
for (const o of reif) { const k = `${o.kanal} ${o.format}`; (formate[k] ||= []).push(o.score); }
const formatTabelle = Object.fromEntries(Object.entries(formate).map(([k, s]) => [k, { n: s.length, median_score: rund(median(s), 1) }]));

// ---------------------------------------------------------------- Halten: Länge, Hook-Typ, Block «halt», Lernbasis (08.12.2026, C5-lernen)
// Länge = TikTok-Dauer des Videos (Gewicht aus der Sehdauer); Hook-Art fasst die vielen Einzel-Hooks (n = 1) zu Arten mit n ≥ 3 zusammen.
const laengeKlasse = d => d <= 8 ? '≤ 8 s' : d <= 10 ? '9–10 s' : d <= 11 ? '11 s' : '≥ 12 s';
const hookTypVon = h => !h ? null : /\?\s*$/.test(h) ? 'frage' : /\b(du|dir|dich|dein\w*)\b/i.test(h) ? 'du-ansprache' : /\d/.test(h) ? 'zahl' : 'aussage';
const laenge = gruppe(reif.filter(o => o.lart === 'halt' && o.halt.dauer > 0), o => laengeKlasse(o.halt.dauer));   // Fotos haben Dauer 0 und fallen heraus
const hookTyp = gruppe(C, c => hookTypVon(c.hook));
const r3 = x => x == null ? null : rund(x, 3);
const spanne = a => { const m = median(a); return m > 0 ? r3((quantil(a, 0.9) - quantil(a, 0.1)) / m) : null; };   // (p90 − p10) / Median: unempfindlich gegen einzelne Ausreisser
const haltJeKanal = {};
for (const k of ['tiktok', 'instagram', 'facebook', 'youtube']) {
  const mit = reif.filter(o => o.kanal === k && o.halt), gut = mit.filter(o => o.halt.ok);
  const e = { n_mit_sehdauer: mit.length, n_genug_aufrufe: gut.length, min_aufrufe: HALT_MIN_AUFRUFE[k] };
  if (gut.length) {
    const sek = gut.map(o => o.halt.sek), auf = gut.map(o => o.halt.aufrufe), anteil = gut.filter(o => o.halt.anteil != null).map(o => o.halt.anteil);
    Object.assign(e, { median_sek: rund(median(sek)), p10_sek: rund(quantil(sek, 0.1)), p90_sek: rund(quantil(sek, 0.9)), vk_sek: r3(variationskoeff(sek)), spanne_sek: spanne(sek),
      median_aufrufe: rund(median(auf), 1), vk_aufrufe: r3(variationskoeff(auf)), spanne_aufrufe: spanne(auf), rho_sek_aufrufe: r3(spearman(sek, auf)) });
    if (anteil.length) e.median_anteil = r3(median(anteil));
    if (k === 'tiktok') { const kk = gut.filter(o => o.halt.komplett != null); e.median_komplett_roh = r3(median(kk.map(o => o.halt.komplett))); e.rho_sek_komplett = r3(spearman(kk.map(o => o.halt.sek), kk.map(o => o.halt.komplett))); }
    if (k === 'instagram') { const sk = gut.filter(o => o.halt.skip != null); e.median_skip_prozent = rund(median(sk.map(o => o.halt.skip)), 1); e.rho_skip_aufrufe = r3(spearman(sk.map(o => o.halt.skip), sk.map(o => o.halt.aufrufe))); }
  }
  haltJeKanal[k] = e;
}
const lernwertTikTok = { halt: reif.filter(o => o.kanal === 'tiktok' && o.lart === 'halt').length, aufrufe: reif.filter(o => o.kanal === 'tiktok' && o.lart !== 'halt').length };
// Kanal+Format unter der Signalgrenze, die NICHT ausgeschlossen sind: nur Hinweis, Gewichte unverändert (z. B. Facebook-Reels Median-Score 11)
const unterGrenze = Object.fromEntries(Object.entries(formatTabelle).filter(([k, v]) => !rausch.has(k.split(' ')[0]) && v.median_score < MIN_SIGNAL));
const lernbasis = { min_signal: MIN_SIGNAL, signal_kanaele: [...SIGNAL_KANAELE], rauschkanaele: Object.fromEntries(rausch), nur_hinweis_unter_grenze: unterGrenze,
  beobachtungen_gezaehlt: reif.filter(zaehlt).length, beobachtungen_nicht_gezaehlt: reif.filter(o => !zaehlt(o)).length, tiktok_lernwert: lernwertTikTok };

const alt = (() => { try { return JSON.parse(fs.readFileSync('social/_lernen.json', 'utf8')); } catch { return null; } })();
const ergebnis = {
  stand: new Date(JETZT).toISOString(),
  methode: `Score je Post am Median seines Kanals+Formats (±21 Tage) gemessen, rel = (Score+${RAUSCH})/(Median+${RAUSCH}), ln(rel) gekappt bei ×8; Gewicht = exp(Σ ln(rel) / (n + ${K})) — Bayes-Glättung Richtung Durchschnitt (1.0). n = Inhalte (ein Reel auf IG und TikTok zählt einmal). belastbar ab n ≥ ${MIN_N}. «hooks» (liest der Reel-Motor) enthält NUR belastbare Hooks, Wert = vorsprung auf ln-Skala (0 = Durchschnitt, <0 schwächer); nicht gelistete Hooks zählen dort 0 = neutral. Posts unter ${MIN_ALTER_H} h zählen nicht. 08.12.2026: TikTok-ln(rel) aus der mittleren Sehdauer (Metricool averageTimeWatched; Aufrufe sind dort flach) statt aus den Aufrufen, wo sie vorliegt (≥ ${HALT_MIN_AUFRUFE.tiktok} Aufrufe), Verhältnis zum Median der TikTok-Posts gleicher Art (Video/Foto, ±21 Tage); Kanäle aus «lernbasis.signal_kanaele» mit Median-Score < ${MIN_SIGNAL} (Pinterest) zählen in keinem Gewicht und sind nie belastbar. «score», «formate» und «quelle_je_kanal» bleiben Aufrufe-Scores.`,
  fenster_tage: TAGE, k_glaettung: K, min_n: MIN_N,
  beobachtungen: { instagram: reif.filter(o => o.kanal === 'instagram').length, tiktok: reif.filter(o => o.kanal === 'tiktok').length, pinterest: reif.filter(o => o.kanal === 'pinterest').length, facebook: reif.filter(o => o.kanal === 'facebook').length, youtube: reif.filter(o => o.kanal === 'youtube').length, zu_jung: zuJung },
  inhalte: C.length, posts: reif.length,
  musik_verlauf: { zeilen: verlaufZeilen, verknuepfte_inhalte: musikVerknuepft },
  quellen_fehler: quellen.fehler,
  hooks, hooks_detail: hooksDetail, themen, zeitfenster, formate: formatTabelle, musik, stimme, hashtags, quelle, quelle_je_kanal: quelleJeKanal, quelle_je_kanal_zeitgleich: quelleJeKanalZeitgleich,
  halt: { quelle: 'Metricool analytics/posts/tiktok (averageTimeWatched; ersatzweise totalTimeWatched/viewCount ≈ +6 % im Mittel, nur wenn das Hauptfeld im ganzen Lauf fehlt; fullVideoWatchedRate, duration), reels/instagram (averageWatchTime, reelsSkipRate), reels/facebook (postVideoAvgTimeWatchedSeconds), posts/youtube (averageViewDuration)',
    lernwert: 'TikTok: Sehdauer (Sekunden mit Dezimalen) im Verhältnis zum Median der TikTok-Posts gleicher Art; Instagram/Facebook/YouTube: Score wie bisher, Sehdauer nur hier ausgewiesen',
    je_kanal: haltJeKanal },
  laenge, hook_typ: hookTyp, lernbasis,
};

// ---------------------------------------------------------------- Ausgabe
const zeile = (k, v) => `| ${k} | ${v.n} | ${v.gewicht.toFixed(2)} | ${v.median_rel.toFixed(2)} | ${v.belastbar ? 'ja' : 'vorläufig'} |`;
const tabelle = (titel, obj, nurBelastbar = false, max = 50) => {
  const e = Object.entries(obj).filter(([, v]) => !nurBelastbar || v.belastbar);
  if (!e.length) return [`### ${titel}`, '', nurBelastbar ? `_Noch keiner mit n ≥ ${MIN_N}._` : '_Keine Daten._', ''];
  return [`### ${titel}`, '', '| Wert | n | Gewicht | Median rel | belastbar |', '|---|---:|---:|---:|---|', ...e.slice(0, max).map(([k, v]) => zeile(k.replace(/\|/g, '/'), v)), ''];
};
const beste = [...reif].sort((a, b) => b.l - a.l);
const postZeile = o => `- ×${Math.exp(o.l).toFixed(2)} (${o.lart === 'halt' ? `Sehdauer ${o.halt.sek.toFixed(2)} s, Median ${o.haltMed.toFixed(2)} s` : `Score ${Math.round(o.score)}, Median ${Math.round(o.med)}`}) · ${o.kanal} ${o.format} · ${(o.caption.split('\n').find(z => z.trim()) || '').replace(/^https?:\/\/\S+$/, '').slice(0, 70)}${o.url ? ' · ' + o.url : ''}`;
const vorl = Object.values(hooksDetail).filter(v => !v.belastbar).length;
const md = [
  `# Social-Lernen — Stand ${new Date(JETZT).toISOString().slice(0, 16).replace('T', ' ')} UTC`, '',
  `Gelesen (letzte ${TAGE} Tage, Posts ab ${MIN_ALTER_H} h Alter): Instagram ${ergebnis.beobachtungen.instagram} · TikTok ${ergebnis.beobachtungen.tiktok} · Pinterest ${ergebnis.beobachtungen.pinterest} · Facebook-Reels ${ergebnis.beobachtungen.facebook} · YouTube ${ergebnis.beobachtungen.youtube} → **${C.length} Inhalte**${rausch.size ? ` (${[...rausch.keys()].join(', ')} zählt nicht, siehe «Rauschkanal» unten)` : ''}; ${zuJung} zu junge Posts nicht gezählt.${quellen.fehler.length ? ' Lücken: ' + quellen.fehler.join('; ') + '.' : ''}`, '',
  `**So wird gerechnet:** Jeder Post wird am Median seines Kanals und Formats (±21 Tage) gemessen (×1.00 = typisch; +${RAUSCH} als Rauschboden, damit «7 statt 0 Impressionen» kein ×8 wird). Gewicht = exp(Σ ln(rel) / (n + ${K})): Bayes-Glättung Richtung Durchschnitt, ein Einzelpost bewegt ein Gewicht höchstens um ×${Math.exp(KAPPE / (1 + K)).toFixed(2)}. **n** = Inhalte. **Belastbar erst ab n ≥ ${MIN_N}** — alles darunter ist ein Hinweis, keine Erkenntnis. Der Reel-Motor bevorzugt nur belastbare Hooks.`, '',
  '## Belastbar (n ≥ ' + MIN_N + ')', '',
  ...tabelle('Themen', themen, true), ...tabelle('Hooks', hooksDetail, true), ...tabelle('Zeitfenster (Schweizer Zeit, je Kanal)', zeitfenster, true), ...tabelle('Hashtags', hashtags, true),
  ...tabelle('Musik', musik, true), ...tabelle('Stimme', stimme, true),
  '## Alle Werte mit n (vorläufige eingeschlossen)', '',
  ...tabelle('Themen', themen), ...tabelle('Zeitfenster (Schweizer Zeit, je Kanal)', zeitfenster),
  `### Hooks`, '', `${Object.keys(hooksDetail).length} Reel-Hooks gemessen, davon ${vorl} vorläufig (n < ${MIN_N}).`, '',
  ...tabelle('Hooks (Top 12)', hooksDetail, false, 12).slice(2),
  `### Musik und Stimme`, '', verlaufZeilen ? `${musikVerknuepft} Inhalte mit Musik aus \`${VERLAUF}\` verknüpft (${verlaufZeilen} Verlaufszeilen).` : `\`${VERLAUF}\` fehlt oder ist leer — Musik/Stimme werden verknüpft, sobald der Reel-Motor Zeilen schreibt.`, '',
  ...(Object.keys(musik).length ? tabelle('Musik', musik).slice(2) : []), ...(Object.keys(stimme).length ? tabelle('Stimme', stimme).slice(2) : []),
  `### Quelle: Bild- gegen Video-Reel (A/B-Test R2)`, '', ...(Object.keys(quelle).length ? tabelle('Quelle', quelle).slice(2) : ['_Noch keine Reels mit Quelle._', '']),
  ...(Object.keys(quelleJeKanal).length ? ['| Kanal Quelle (Posts ≥ 48 h) | n | Median-Score | Median-Views |', '|---|---:|---:|---:|',
    ...Object.entries(quelleJeKanal).sort().map(([k, v]) => `| ${k} | ${v.n} | ${v.median_score} | ${v.median_views} |`), ''] : []),
  '### Formate (roher Median-Score je Kanal)', '', '| Kanal Format | n | Median-Score |', '|---|---:|---:|',
  ...Object.entries(formatTabelle).map(([k, v]) => `| ${k} | ${v.n} | ${v.median_score}${v.median_score < MIN_SIGNAL ? ` (unter ${MIN_SIGNAL}${rausch.has(k.split(' ')[0]) ? ': zählt nicht' : ': nur Hinweis'})` : ''} |`), '',
  '## Halten statt Aufrufe (08.12.2026)', '',
  `Zahlen: letzte ${TAGE} Tage, Posts ab ${MIN_ALTER_H} h Alter, Quelle Metricool. TikTok verteilt jeden Post an dieselbe Start-Stichprobe, die Aufrufe sagen darum fast nichts. Der TikTok-Lernwert kommt jetzt aus der mittleren Sehdauer (Sekunden, mit Dezimalen): ${lernwertTikTok.halt} TikTok-Posts aus der Sehdauer, ${lernwertTikTok.aufrufe} aus den Aufrufen (zu wenige Aufrufe oder keine Sehdauer). Instagram, Facebook und YouTube lernen weiter aus ihrem Score; ihre Sehdauer steht hier zum Vergleich.`, '',
  '| Kanal | Posts mit Sehdauer / mit genug Aufrufen | Median Sehdauer (s) | p10–p90 (s) | Spanne Sehdauer | Spanne Aufrufe | Variationskoeff. Sehdauer | Variationskoeff. Aufrufe | ρ Sehdauer↔Aufrufe |', '|---|---|---:|---|---:|---:|---:|---:|---:|',
  ...Object.entries(haltJeKanal).map(([k, v]) => v.n_genug_aufrufe ? `| ${k} | ${v.n_mit_sehdauer} / ${v.n_genug_aufrufe} (ab ${v.min_aufrufe} Aufrufe) | ${v.median_sek} | ${v.p10_sek}–${v.p90_sek} | ${v.spanne_sek} | ${v.spanne_aufrufe} | ${v.vk_sek} | ${v.vk_aufrufe} | ${v.rho_sek_aufrufe ?? '–'} |` : `| ${k} | ${v.n_mit_sehdauer} / 0 (ab ${v.min_aufrufe} Aufrufe) | – | – | – | – | – | – | – |`), '',
  'Spanne = (p90 − p10) / Median, unempfindlich gegen einzelne Ausreisser (Variationskoeffizient: Population). Aufrufe sind auf TikTok flach, die Sehdauer streut; auf Instagram verteilt die Plattform nach Halten, dort sind beide Spannen gross.', '',
  ...tabelle('Länge (TikTok-Video, Gewicht aus der Sehdauer)', laenge), ...tabelle('Hook-Art (Gewicht je Inhalt)', hookTyp),
  '### Zählt nicht in die Gewichte (Rauschkanal)', '',
  ...(rausch.size ? [...rausch].map(([k, v]) => `- **${k}**: ${v.n} Beobachtungen, Median-Score ${v.median_score} < ${MIN_SIGNAL} → in keinem Gewicht (Themen, Hooks, Musik, Stimme, Quelle, Hashtags), Zeitfenster-Zeilen nie «belastbar». Der Kanal bleibt im Betrieb, nur seine Gewichte zählen nicht; erreicht er je Median-Score ${MIN_SIGNAL}, zählt er wieder.`) : [`_Kein Kanal unter Median-Score ${MIN_SIGNAL} (Kanäle geprüft: ${[...SIGNAL_KANAELE].join(', ')})._`]),
  ...(Object.keys(unterGrenze).length ? ['', `Nur Hinweis (Gewichte unverändert, Median-Score unter ${MIN_SIGNAL}): ${Object.entries(unterGrenze).map(([k, v]) => `${k} ${v.median_score} (n ${v.n})`).join(' · ')}.`] : []), '',
  '## Stärkste 5 (gegen den eigenen Kanal-Median)', ...beste.slice(0, 5).map(postZeile), '',
  '## Schwächste 5', ...beste.slice(-5).reverse().map(postZeile), '',
  'Score: Instagram = Reichweite + 3·Likes + 5·Kommentare + 5·Speichern + 5·Teilen + 0,2·Views; TikTok = Views + 3·Likes + 5·Kommentare + 5·Teilen; Pinterest = Impressionen + 5·Merken + 3·Pin-Klicks + 10·ausgehende Klicks. Gewichte stehen in `social/_lernen.json` (jedes mit n).',
].join('\n');

const kurz = (o, n = 8) => Object.entries(o).slice(0, n).map(([k, v]) => `${k} ${v.gewicht} (n=${v.n}${v.belastbar ? '' : ', vorläufig'})`).join(' · ');
console.log(`Gelernt aus ${reif.length} Posts = ${C.length} Inhalten (IG ${ergebnis.beobachtungen.instagram}, TikTok ${ergebnis.beobachtungen.tiktok}, Pinterest ${ergebnis.beobachtungen.pinterest}, FB ${ergebnis.beobachtungen.facebook}, YouTube ${ergebnis.beobachtungen.youtube}; zu jung ${zuJung})`);
console.log(`Lernwert TikTok: ${lernwertTikTok.halt} Posts aus der Sehdauer, ${lernwertTikTok.aufrufe} aus den Aufrufen · Rauschkanal (zählt nicht): ${[...rausch].map(([k, v]) => `${k} ${v.n} Beob., Median-Score ${v.median_score} < ${MIN_SIGNAL}`).join('; ') || '—'}`);
console.log(`Themen: ${kurz(themen, 10)}`);
console.log(`Belastbare Hooks für den Reel-Motor: ${Object.keys(hooks).length ? Object.entries(hooks).map(([k, v]) => `${k} ${v}`).join(' · ') : 'keiner (alle n < ' + MIN_N + ') → Motor wählt neutral'}`);
console.log(`Zeitfenster belastbar: ${kurz(Object.fromEntries(Object.entries(zeitfenster).filter(([, v]) => v.belastbar)), 8) || '—'}`);
{ const igR = reif.filter(o => o.kanal === 'instagram' && o.format === 'reel'); console.log(`IG-Reels mit Reel-ID: ${igR.filter(o => o.reelId).length}/${igR.length} (${adressenNachtrag} Adressen aus ${POST_ADRESSEN})`); }
console.log(`Musik: ${verlaufZeilen ? `${musikVerknuepft} verknüpft · ${kurz(musik, 6)}` : 'Verlauf fehlt'}`);
console.log(`Quelle zeitgleich (ab erstem Bild-Reel je Kanal): ${Object.entries(quelleJeKanalZeitgleich).sort().map(([k, v]) => `${k} n=${v.n} Median ${v.median_score}`).join(' · ') || '—'}`);
console.log(`Quelle (A/B): ${kurz(quelle, 4) || '—'} · je Kanal ≥ 48 h: ${Object.entries(quelleJeKanal).sort().map(([k, v]) => `${k} n=${v.n} Median ${v.median_score}`).join(' · ') || '—'}`);
if (alt?.themen) console.log(`Vorher (v1) Themen: ${Object.entries(alt.themen).map(([k, v]) => `${k} ${typeof v === 'number' ? v : v.gewicht}`).join(' · ')}`);
if (quellen.fehler.length) console.log('Lücken:', quellen.fehler.join(' · '));
if (DRY) { console.log('\n[DRY] nichts geschrieben. Bericht wäre:\n'); console.log(md); process.exit(0); }

fs.mkdirSync('social', { recursive: true });
fs.writeFileSync('social/_lernen.json.tmp', JSON.stringify(ergebnis, null, 2) + '\n');
fs.renameSync('social/_lernen.json.tmp', 'social/_lernen.json');     // der Reel-Motor liest nie eine halbe Datei
fs.writeFileSync('dropship/SOCIAL-LERNEN.md', md + '\n');
console.log('Geschrieben: social/_lernen.json + dropship/SOCIAL-LERNEN.md');
