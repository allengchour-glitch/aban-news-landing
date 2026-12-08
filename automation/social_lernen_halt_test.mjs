#!/usr/bin/env node
/* social_lernen_halt_test.mjs — Halten statt Aufrufe, Pinterest ohne Signal (08.12.2026, Messrunde «Automation + Social», C5-lernen)
 *
 * KLASSE: Die Lernschleife (automation/social_lernen.mjs) lernte auf TikTok aus den Aufrufen. TikTok gibt jedem Post dieselbe Start-Stichprobe
 * (Metricool 08.11.–07.12.: Median 234, ab 100 Aufrufen Variationskoeffizient 0,08) — die Gewichte für Thema, Hook, Musik und Länge waren Zufall;
 * dazu zählte Pinterest (471 von 1128 Beobachtungen, Median-Score 2–3) als «belastbar». Jetzt: TikTok-Lernwert aus der mittleren Sehdauer, ein
 * Kanal aus SIGNAL_KANAELE mit Median-Score < MIN_SIGNAL (20) zählt in keinem Gewicht.
 *
 * Das Skript läuft hier ECHT (Kindprozess) in einem Wegwerf-Ordner (cwd = Attrappen-Repo: automation/reels_seed.csv, social/_musik_verlauf.txt),
 * Metricool und Meta sind per `node --import` durch eine Attrappe ersetzt (kein Netz, nichts Echtes wird gelesen oder geschrieben; die Queue-Datei
 * entsteht nur in diesem Wegwerf-Ordner, nie im echten Repo). Die Zahlen der Erwartung rechnet der Test selbst nach (Formel aus der Spezifikation,
 * nicht aus dem Skript): ln((Sehdauer + 0,25) / (Median + 0,25)), Median der TikTok-Posts gleicher Art (Video/Foto) im Fenster ±21 Tage mit den
 * Rückfallstufen (gleiche Art zu jeder Zeit → jede Art im Fenster → alle; je mindestens 5 Posts), gekappt bei ±ln 8, Gewicht = exp(Σ ln(rel) / (n + 3)).
 * Köder: B-Posts haben MEHR Aufrufe aber kürzere Sehdauer als A-Posts (die alte Schleife bevorzugte B); Pinterest-Pins mit ein paar Treffern
 * bei Hashtag «#rauschtag» und Uhrzeit 03–06 (die alte Schleife machte daraus «belastbar»). Echter Fall: A hält länger; Pinterest mit echtem Signal zählt wieder.
 *
 * Läufe (je ein echter Aufruf des Skripts):
 *   V1 Pinterest ohne Signal (Köder) + alle Gewichte nachgerechnet · V2 Pinterest mit echtem Signal · V3 anderer Rauschkanal (Grenze 100) ·
 *   V4 keine Sehdauer verfügbar · V5 DRY schreibt nichts ·
 *   V6 das Hauptfeld averageTimeWatched fehlt bei ALLEN Posts → Ersatz totalTimeWatched/viewCount für alle (in V1, wo das Hauptfeld da ist, zählt er nie) ·
 *   V7 Pinterest-Median 19,5 → Rauschkanal · V8 Pinterest-Median genau 20 → zählt (Signalgrenze «mindestens 20» zwischen 19,5 und 20 festgenagelt) ·
 *   V9 ein Signal-Kanal ohne Beiträge (YouTube leer) ist kein Rauschkanal ·
 *   V10 SCHWANZLASTIGER Pinterest-Kanal (85 Pins mit 0–3 Impressionen + 5 Pins mit 1000: Median 2, Mittelwert ≈ 57) bleibt Rauschkanal — die Grenze gilt dem MEDIAN, nicht dem Mittelwert
 *       (echte Pinterest-Daten sind so geformt: 471 Pins in 90 Tagen, Median-Score 2, Mittelwert 11,5, Spitze 659; wenige virale Pins höben den Mittelwert über 20) ·
 *   V11 LINKSLASTIGER Pinterest-Kanal (44 Pins mit 0 + 46 Pins mit 25: Median 25, Mittelwert ≈ 12,8, Minimum 0) zählt — dieselbe Grenze von der anderen Seite.
 * In V1 stehen die Köder der Nachbesserung 08.12.2026: gültige Extremwerte gegen die Kappe ±ln 8 (40 s und 0,02 s), die Rückfallstufen 2–4 der Messlatte
 * (einzelnes Foto, einzelner neuer Typ, einzelner 85 Tage alter Post), ein Post ohne Typ-Angabe, Hooks mit «du» nur in einem Wort («Duft», «Kudu»),
 * «du» vor einer Zahl, eine Länge von 12 s, ein Instagram-Foto mit Sehdauer und der Mischfall (ein Post mit nur totalTimeWatched, wo das Hauptfeld sonst da ist).
 * Dazu die Köder der zweiten Nachbesserung (Zweitprüfer, 08.12.2026): ein Hook mit genau 2 Inhalten (bleibt «vorläufig», nicht in «hooks»), ein «?» mitten im Hook (keine Frage),
 * ein Pin von 23,5 h (zu jung: zählt nirgends, wird als «zu_jung» gezählt) und Pin 0 mit 24,5 h (zählt mit).
 * Grenzfälle immer von BEIDEN Seiten: 99 und 100 Aufrufe (TikTok), 29 und 30 (Instagram, Facebook, YouTube), 4 und 5 gleiche Posts im Fenster, 180 und 181 s (YouTube-Short),
 * 3600 und 3601 s Sehdauer, Pinterest-Median 19,5 und 20, 2 und 3 Inhalte je Hook, 23,5 und 24,5 h Alter. Nicht gepinnt (gleichwertig oder reine Anzeige): Zeitgleichheit auf die Millisekunde
 * bei ±21 Tagen, Randwächter der Anzeige-Statistik bei Kanälen mit weniger als 3 Posts, Ränge als lineare Umrechnung (ändern den Spearman-Wert nicht).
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
const quant = (a, p) => { const s = [...a].sort((x, y) => x - y); const i = (s.length - 1) * p, lo = Math.floor(i), hi = Math.ceil(i); return s[lo] + (s[hi] - s[lo]) * (i - lo); };
const vk = a => { const m = a.reduce((s, x) => s + x, 0) / a.length; return Math.sqrt(a.reduce((s, x) => s + (x - m) ** 2, 0) / a.length) / m; };   // Population
const rund = (x, s = 2) => Math.round(x * 10 ** s) / 10 ** s;
const raengeSpez = a => a.map(v => a.filter(w => w < v).length + (a.filter(w => w === v).length + 1) / 2);              // Rang = Zahl der kleineren + (Zahl der gleichen + 1) / 2
const spearmanSpez = (x, y) => { const a = raengeSpez(x), b = raengeSpez(y), ma = a.reduce((s, v) => s + v, 0) / a.length, mb = b.reduce((s, v) => s + v, 0) / b.length; let z = 0, na = 0, nb = 0;
  for (let i = 0; i < a.length; i++) { z += (a[i] - ma) * (b[i] - mb); na += (a[i] - ma) ** 2; nb += (b[i] - mb) ** 2; } return na > 0 && nb > 0 ? z / Math.sqrt(na * nb) : null; };
const mulberry32 = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const KAPPE = Math.log(8), K = 3, BODEN = 0.25, RAUSCH = 5, FENSTER = 21 * TAG, GRENZE = 20;
const mittel = a => a.reduce((s, x) => s + x, 0) / a.length;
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
const HOCH = 'Extrem lange geschaut', TIEF = 'Extrem kurz geschaut', STUFE2 = 'Einzelnes Foto', STUFE3 = 'Einzelner Typ', STUFE4 = 'Einzelner Alt-Typ', OHNETYP = 'Ohne Typ-Angabe',
  DUFT = 'Duft-Set für jedes Zimmer', KUDU = 'Kudu-Look für jede Reise', DU_ZAHL = '3 Teile für dich', ZWOELF = 'Zwölf Sekunden lang', FUENF = 'Fünfer-Art', VIER = 'Vierer-Art',
  ZWEI = 'Zweier-Art', FRAGE_MITTE = 'Wieso? Darum';
/** pinterest: 'rausch' | 'stark' | 'schwanz' | 'links' | Zahl (alle Pins mit so vielen Impressionen = genau dieser Median-Score) | Liste (reihum).
 *  schwanz = 85 Pins mit 0–3 Impressionen + 5 Pins mit 1000 (Median 2, Mittelwert ≈ 57): schwanzlastig, der Mittelwert läge weit über der Grenze 20, der Median weit darunter.
 *  links = 44 Pins mit 0 + 46 Pins mit 25 (Median 25, Mittelwert ≈ 12,8, Minimum 0): linkslastig, der Median erreicht die Grenze, Mittelwert und Minimum nicht.
 *  Jede Pinterest-Fixture trägt ausserdem einen Pin von 23,5 h (zu jung: zählt nirgends, 5000 Impressionen, #jungtag) und macht Pin 0 zu einem Pin von 24,5 h (zählt: knapp über 24 h).
 *  ohneHauptfeld: Metricool liefert averageTimeWatched bei keinem Post. */
function fixtureBauen(pinterest, { ohneHauptfeld = false } = {}) {
  const rnd = mulberry32(20261208);
  const jit = (mitte, spanne) => mitte + (rnd() * 2 - 1) * spanne;
  const tikJson = [], tik = [], reels = [];
  let nr = 0;
  const gueltigeSek = x => typeof x === 'number' && Number.isFinite(x) && x > 0 && x <= 3600;   // Spezifikation: eine Zahl, > 0, höchstens eine Stunde
  /** Ein TikTok-Post. Was das Skript daraus ableiten soll, rechnet die Fixture aus der Spezifikation: das Hauptfeld averageTimeWatched; nur wenn es im ganzen Lauf
   *  fehlt (ohneHauptfeld), totalTimeWatched / viewCount. ok = genug Aufrufe (≥ 100), damit die Sehdauer zählt. */
  function tiktok({ tage, views, sek, typ = 'VIDEO', ohneTyp = false, dauer = 11, felder = {}, hook = null, musik = null, thema = null, themaErw = null, text = null, zweite = 'Zeile zwei' }) {
    nr++;
    const videoId = '7100000000000' + String(100000 + nr);
    const zeit = zeitVor(tage, 10, nr % 50);
    const roh = { videoId, type: typ, createTime: zeit.toISOString(), videoDescription: text || `Fixture ${nr}`, duration: dauer, viewCount: views, likeCount: 0, commentCount: 0, shareCount: 0,
      reach: Math.max(0, views - 10), averageTimeWatched: ohneHauptfeld ? OHNE : sek, totalTimeWatched: sek == null ? OHNE : Math.round(sek * views), fullVideoWatchedRate: 0.02, ...felder };
    if (ohneTyp) delete roh.type;
    tikJson.push(roh);
    let reelId = null;
    if (hook) { reelId = `cjreel-T${String(nr).padStart(3, '0')}`; reels.push({ id: reelId, videoId, caption: `${hook}\n${zweite}\nhttps://luxestyle.ch/products/fix-${nr}`, musik, thema, zeit }); }
    const gesamt = roh.totalTimeWatched;
    const erw = ohneHauptfeld ? (typeof gesamt === 'number' && views > 0 && gueltigeSek(gesamt / views) ? gesamt / views : null) : (gueltigeSek(roh.averageTimeWatched) ? roh.averageTimeWatched : null);
    const e = { videoId, reelId, typ: ohneTyp ? 'video' : typ.toLowerCase(), zeit: zeit.getTime(), hook, dauer, views, sek: erw, ok: erw != null && views >= 100, themaErw,
      nurTotal: roh.averageTimeWatched == null && typeof gesamt === 'number' };
    tik.push(e); return e;
  }
  const A = 'Kennst du das schon?', B = 'Dreifach-Ladegerät', DU = 'Dein Lieblingsteil im Büro', ZAHL = '5 Gründe für mehr Ordnung', ALT = 'Ältere Hook';
  for (let i = 0; i < 12; i++) tiktok({ tage: 3 + i * 1.5, views: 214 + Math.round(jit(0, 3)), sek: rund(jit(3.4, 0.15)), dauer: 11, hook: A, musik: '/automation/music/a.wav', thema: 'kueche', themaErw: 'kueche', zweite: 'Kaffee-Mixer für die Küche' });
  for (let i = 0; i < 12; i++) tiktok({ tage: 3.5 + i * 1.5, views: 246 + Math.round(jit(0, 3)), sek: rund(jit(1.3, 0.1)), dauer: 8, hook: B, musik: '/automation/music/b.wav', thema: 'gadget', themaErw: 'gadget', zweite: 'USB-Ladestation für den Schreibtisch' });
  for (const t of [6, 10, 14]) tiktok({ tage: t, views: 230, sek: rund(jit(2.6, 0.1)), hook: DU });
  for (const t of [7, 11, 15]) tiktok({ tage: t, views: 230, sek: rund(jit(2.0, 0.1)), hook: ZAHL });
  tiktok({ tage: 12, views: 200, sek: OHNE, felder: { totalTimeWatched: 612 } });                                              // MISCHFALL: nur totalTimeWatched, wo das Hauptfeld sonst da ist → zählt nicht (in V6 ohne Hauptfeld: 3,06 s)
  tiktok({ tage: 13, views: 100, sek: 2.4, hook: 'Grenzfall-Hook' });                                                          // genau 100 Aufrufe: zählt
  tiktok({ tage: 8, views: 14, sek: 1.4 });                                                                                    // gedrosselt: Sehdauer da, aber < 100 Aufrufe → Aufrufe-Wert
  tiktok({ tage: 9, views: 230, sek: OHNE, felder: { totalTimeWatched: OHNE } });                                              // keine Sehdauer-Felder
  tiktok({ tage: 10, views: 230, sek: '2.2', felder: { totalTimeWatched: OHNE } });                                            // Zeichenfolge statt Zahl
  tiktok({ tage: 11, views: 250, sek: 99999, felder: { totalTimeWatched: OHNE } });                                            // absurd
  for (let i = 0; i < 6; i++) tiktok({ tage: 4 + i, views: 230, sek: 6.0, typ: 'PHOTO', dauer: 0, themaErw: 'mode', text: `Sommerkleid mit Gürtel Nr ${i}` });   // Fotos: eigene Messlatte
  for (let i = 0; i < 8; i++) tiktok({ tage: 55 + i, views: 235, sek: rund(jit(5.0, 0.2)), dauer: 10, hook: ALT, musik: '/automation/music/c.wav' });   // älteres Fenster mit anderer Messlatte
  // ---- Nachbesserung 08.12.2026 (Prüfer-Mängel 1–4): Köder und Randfälle, je ein Beitrag mit eigenem Hook (n = 1: der Vorsprung ist genau ln(rel)/(1+3)) ----
  tiktok({ tage: 7.3, views: 230, sek: 40, hook: HOCH });                                                                      // gültig (≤ 3600 s), aber weit über der Messlatte → Kappe oben
  tiktok({ tage: 8.3, views: 230, sek: 0.02, hook: TIEF });                                                                    // gültig (> 0), weit unter der Messlatte → Kappe unten
  tiktok({ tage: 70, views: 230, sek: 3.0, typ: 'PHOTO', dauer: 0, hook: STUFE2, text: 'Einzelnes Foto' });                    // Stufe 2: im Fenster kein anderes Foto → alle Fotos zu jeder Zeit
  tiktok({ tage: 5.3, views: 230, sek: 4.5, typ: 'CAROUSEL', dauer: 9, hook: STUFE3 });                                        // Stufe 3: einziger Beitrag dieses Typs → jede Art im Fenster ±21 Tage
  tiktok({ tage: 85, views: 230, sek: 4.0, typ: 'LIVE', dauer: 9, hook: STUFE4 });                                             // Stufe 4: einziger seiner Art, im Fenster kein anderer Post → alle
  tiktok({ tage: 6.6, views: 230, sek: 2.7, ohneTyp: true, hook: OHNETYP });                                                   // Typ fehlt → gilt als Video
  tiktok({ tage: 9.4, views: 230, sek: 2.2, hook: DUFT });                                                                     // «du» nur am Wortanfang von «Duft» → aussage
  tiktok({ tage: 10.4, views: 230, sek: 2.5, hook: KUDU });                                                                    // «du» nur am Wortende von «Kudu» → aussage
  tiktok({ tage: 11.4, views: 230, sek: 2.8, hook: DU_ZAHL });                                                                 // «du» (dich) vor Zahl → du-ansprache
  tiktok({ tage: 12.4, views: 230, sek: 3.0, dauer: 12, hook: ZWOELF });                                                       // Länge ≥ 12 s
  tiktok({ tage: 14.5, views: 99, sek: 2.0 });                                                                                 // 99 Aufrufe: knapp unter der Grenze 100 → Aufrufe-Wert
  tiktok({ tage: 15.5, views: 60, sek: 2.0 });                                                                                 // 60 Aufrufe: ebenfalls unter der Grenze (fängt eine zu tiefe Grenze, z. B. 25)
  tiktok({ tage: 16.5, views: 230, sek: 2000 });                                                                               // 2000 s: gültig (fängt eine zu tiefe Obergrenze, z. B. 1800)
  tiktok({ tage: 17.5, views: 230, sek: 3600 });                                                                               // genau 3600 s: gültig (erst darüber ist es absurd)
  tiktok({ tage: 18.5, views: 230, sek: 3601, felder: { totalTimeWatched: OHNE } });                                           // 3601 s: absurd
  tiktok({ tage: 19.5, views: 230, sek: 5000, felder: { totalTimeWatched: OHNE } });                                           // 5000 s: absurd (fängt eine zu hohe Obergrenze, z. B. 7200)
  for (let i = 0; i < 5; i++) tiktok({ tage: 30 + i * 0.2, views: 230, sek: 8.0, typ: 'ART5', hook: FUENF });                 // GENAU 5 Posts gleicher Art im Fenster: Stufe 1 gilt (Median 8 s)
  for (let i = 0; i < 4; i++) tiktok({ tage: 38 + i * 0.2, views: 230, sek: 8.0, typ: 'ART4', hook: VIER });                  // nur 4: Stufe 1 gilt NICHT, die Messlatte kommt aus dem Fenster aller Arten
  // ---- zweite Nachbesserung 08.12.2026 (Zweitprüfer Mangel 6): Mindestzahl «belastbar» und «?» im Hook (feste Werte, kein jit(): die Zufallsfolge der übrigen Fixture bleibt gleich) ----
  for (let i = 0; i < 2; i++) tiktok({ tage: 26.55 + i * 0.3, views: 230, sek: 5.5, dauer: 10, hook: ZWEI });                  // GENAU 2 Inhalte mit demselben Hook: bleibt «vorläufig» (n < 3), nicht in «hooks»
  tiktok({ tage: 27.45, views: 230, sek: 4.2, hook: FRAGE_MITTE });                                                            // «?» mitten im Hook, nicht am Ende: keine Frage, sondern eine Aussage
  if (ohneHauptfeld) tikJson.push({ videoId: '7100000000000999999', type: 'VIDEO', createTime: zeitVor(100, 10, 7).toISOString(), videoDescription: 'Fixture alt', duration: 11, viewCount: 230, likeCount: 0, commentCount: 0,
    shareCount: 0, reach: 220, averageTimeWatched: 2.0, totalTimeWatched: 460, fullVideoWatchedRate: 0.02 });                   // 100 Tage alt = ausserhalb des Fensters: sein Hauptfeld darf den Ersatz nicht sperren
  // Instagram-Reels (Thema «fitness», damit ihr Gewicht aus dem Score — nicht aus der Sehdauer — nachrechenbar ist)
  const igViews = [30, 55, 70, 90, 120, 150, 29, 10], igSek = [2.0, 3.0, 3.5, 4.0, 2.5, 3.8, 1.5, 1.2], igSkip = [80, 70, 65, 60, 75, 62, 90, 95];
  const igJson = igViews.map((v, i) => ({ reelId: 'IG' + i, publishedAt: zeitVor(5 + i, 11, i).toISOString(), url: `https://www.instagram.com/reel/FIXIG${i}/`, content: `Yoga Matte Nr ${i}`,
    likes: 0, comments: 0, saved: 0, shares: 0, views: v, reach: v - 5, averageWatchTime: igSek[i], durationSeconds: 11, reelsSkipRate: igSkip[i] }));
  // ein Instagram-FOTO, das (verirrt) eine Sehdauer trägt: gehört nicht in den Halte-Block (nur Reels)
  const igFoto = [{ postId: 'IGFOTO', publishedAt: zeitVor(6, 14, 0).toISOString(), url: 'https://www.instagram.com/p/FIXIGFOTO/', content: 'Foto Beitrag Nr 1', type: 'IMAGE', likes: 0, comments: 0, saved: 0, shares: 0,
    views: 150, reach: 150, averageWatchTime: 3.0, durationSeconds: 0 }];
  const fbPlays = [30, 60, 29, 5, 100, 80], fbSek = [2, 3, 1, 0.5, 4, 2.5];
  const fbJson = fbPlays.map((v, i) => ({ reelId: 'FB' + i, created: zeitVor(5 + i, 12, i).toISOString(), description: `Neu im Shop FB Nummer ${i}`, reelUrl: `https://www.facebook.com/reel/fix${i}`, blueReelsPlayCount: v,
    postImpressionsUnique: v, postVideoReactions: 0, postVideoSocialActions: 0, postVideoAvgTimeWatchedSeconds: fbSek[i], length: 10 }));
  const ytViews = [30, 80, 120, 200, 29, 300, 100], ytSek = [2.0, 2.2, 3.0, 2.8, 1.0, 4.0, 5.0], ytDauer = [12, 12, 12, 12, 12, 12, 180];   // das letzte Short ist genau 180 s lang: zählt noch
  const ytJson = ytViews.map((v, i) => ({ videoId: 'YT' + i, publishedAt: zeitVor(5 + i, 13, i).toISOString(), title: `Neu im Shop YT ${i}`, description: '', watchUrl: `https://youtu.be/fix${i}`, views: v, likes: 0, comments: 0, shares: 0,
    averageViewDuration: ytSek[i], durationSeconds: ytDauer[i], videoType: 'SHORT' }));
  ytJson.push({ videoId: 'YT181', publishedAt: zeitVor(8, 13, 32).toISOString(), title: 'Neu im Shop YT 181 s', description: '', watchUrl: 'https://youtu.be/fix181', views: 100, likes: 0, comments: 0, shares: 0, averageViewDuration: 5, durationSeconds: 181, videoType: 'SHORT' });   // 181 s: kein Short mehr
  ytJson.push({ videoId: 'YTlang', publishedAt: zeitVor(6, 13, 30).toISOString(), title: 'Neu im Shop YT lang', description: '', watchUrl: 'https://youtu.be/fixlang', views: 500, likes: 0, comments: 0, shares: 0, averageViewDuration: 1500, durationSeconds: 3000, videoType: 'VIDEO' });
  ytJson.push({ videoId: 'YTohne', publishedAt: zeitVor(7, 13, 31).toISOString(), title: 'Neu im Shop YT ohne Dauer', description: '', watchUrl: 'https://youtu.be/fixohne', views: 200, likes: 0, comments: 0, shares: 0, averageViewDuration: 2, videoType: 'SHORT' });
  // Pinterest: 90 Pins. rausch = 50 leise Pins (0–3 Impressionen) + 40 «Köder»-Pins (25–45 Impressionen, #rauschtag, 03:30 Uhr Zürich); stark = alle Pins 80–200;
  // schwanz = 85 Pins mit 0–3 + 5 Pins mit 1000 (i % 18 === 17); links = die ersten 44 Pins mit 0, die übrigen 46 mit 25;
  // Zahl = alle Pins genau so viele Impressionen (Median-Score = diese Zahl; ohne Treffer, Merken und Klicks ist Score = Impressionen)
  const pinJson = [];
  for (let i = 0; i < 90; i++) {
    const kder = i >= 50;
    const impr = typeof pinterest === 'number' ? pinterest : Array.isArray(pinterest) ? pinterest[i % pinterest.length]
      : pinterest === 'schwanz' ? (i % 18 === 17 ? 1000 : i % 4) : pinterest === 'links' ? (i < 44 ? 0 : 25)
      : pinterest === 'stark' ? Math.round(jit(kder ? 160 : 100, 20)) : kder ? Math.round(jit(35, 10)) : Math.floor(rnd() * 4);
    const erstellt = i === 0 ? new Date(Date.now() - 24.5 * 3600e3) : kder ? zuerichUm(5 + (i - 50), 3) : zeitVor(3 + (i % 38), 10, i % 50);   // Pin 0: 24,5 h alt = knapp über der Altersgrenze 24 h, zählt
    pinJson.push({ id: 'pin' + i, createdAt: erstellt.toISOString(), link: `https://luxestyle.ch/products/hundebett-${i}`,
      title: `Hundebett ${i}`, description: kder ? '#rauschtag Hundebett' : 'Hundebett', mediaType: 'image', impressions: impr, saves: 0, pinClicks: 0, outboundClicks: 0 });
  }
  // der 91. Pin ist 23,5 h alt = knapp unter der Altersgrenze: «zu jung», zählt nirgends (5000 Impressionen und #jungtag würden Beobachtungen, Median und Hashtags verändern); `pins` (Erwartung) bleibt bei den 90 reifen
  const jungerPin = { id: 'pinJung', createdAt: new Date(Date.now() - 23.5 * 3600e3).toISOString(), link: 'https://luxestyle.ch/products/hundebett-jung', title: 'Hundebett jung', description: '#jungtag Hundebett',
    mediaType: 'image', impressions: 5000, saves: 0, pinClicks: 0, outboundClicks: 0 };
  const seedCsv = 'id,post_url,caption\n' + reels.map(r => [r.id, csv(`https://www.tiktok.com/@luxestyle.ch/video/${r.videoId}`), csv(r.caption)].join(',')).join('\n') + '\n';
  const verlauf = reels.filter(r => r.musik).map(r => [new Date(r.zeit.getTime() - 3600e3).toISOString(), r.musik, '0', r.thema || 'allgemein', r.id, 'stimme:nein', '-', 'quelle:video'].join('\t')).join('\n') + '\n';
  return { dateien: { 'tiktok.json': tikJson, 'ig_posts.json': igFoto, 'ig_reels.json': igJson, 'fb_reels.json': fbJson, 'youtube.json': ytJson, 'pinterest.json': [...pinJson, jungerPin] },
    seedCsv, verlauf, tik, ig: { views: igViews, sek: igSek, skip: igSkip, dauer: 11 }, fb: { plays: fbPlays, sek: fbSek, dauer: 10 }, yt: { views: ytViews, sek: ytSek, dauer: ytDauer }, pins: pinJson, A, B, DU, ZAHL, ALT };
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
// Hook-Art: «?» am Ende → frage; sonst ein GANZES Wort du/dir/dich/dein… (zerlegt an allem, was kein Buchstabe oder keine Ziffer ist) → du-ansprache; sonst eine Ziffer → zahl; sonst aussage
const hookArtSpez = h => /\?\s*$/.test(h) ? 'frage' : h.toLowerCase().split(/[^a-zäöüß0-9]+/).some(w => w === 'du' || w === 'dir' || w === 'dich' || w.startsWith('dein')) ? 'du-ansprache' : /\d/.test(h) ? 'zahl' : 'aussage';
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
  const mitHook = ok.filter(p => p.hook);
  const igScore = fix.ig.views.map(v => (v - 5) + 0.2 * v), igMed = median(igScore);
  const igL = igScore.map(s => Math.max(-KAPPE, Math.min(KAPPE, Math.log((s + RAUSCH) / (igMed + RAUSCH)))));
  // Hook-Arten: die TikTok-Hooks aus der Sehdauer — und die 8 Instagram-Reels, deren Hook «Yoga Matte Nr i» eine Zahl trägt, mit ihrem Score-Wert
  const artListen = {};
  for (const p of mitHook) (artListen[hookArtSpez(p.hook)] ||= []).push(lHalt(p));
  for (const l of igL) (artListen.zahl ||= []).push(l);
  return {
    ok, lHalt, hooks: gruppeVon(mitHook, p => p.hook), hookArt: Object.fromEntries(Object.entries(artListen).map(([k, ls]) => [k, gewicht(ls)])),
    themen: { kueche: gewicht(fix.tik.filter(p => p.themaErw === 'kueche').map(lHalt)), gadget: gewicht(fix.tik.filter(p => p.themaErw === 'gadget').map(lHalt)), mode: gewicht(fix.tik.filter(p => p.themaErw === 'mode').map(lHalt)), fitness: gewicht(igL) },
    musik: gruppeVon(fix.tik.filter(p => p.ok && p.hook === fix.A), () => 'a.wav'), laenge: gruppeVon(ok.filter(p => p.dauer > 0), p => laenge(p.dauer)),
    medianScoreTikTok: median(fix.tik.map(p => p.views)), medianScoreTikTokVideo: median(fix.tik.filter(p => p.reelId).map(p => p.views)), nVideo: fix.tik.filter(p => p.reelId).length, igMedianScore: igMed,
    igSek: median(fix.ig.sek.filter((_, i) => fix.ig.views[i] >= 30)), igSkip: median(fix.ig.skip.filter((_, i) => fix.ig.views[i] >= 30)),
    fbSek: median(fix.fb.sek.filter((_, i) => fix.fb.plays[i] >= 30)), ytSek: median(fix.yt.sek.filter((_, i) => fix.yt.views[i] >= 30)),
    nNichtOk: fix.tik.length - ok.length, mitSehdauer: fix.tik.filter(p => p.sek != null).length,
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
    const fix6 = fixtureBauen('rausch', { ohneHauptfeld: true }), fix19 = fixtureBauen([GRENZE - 1, GRENZE]), fix20 = fixtureBauen(GRENZE);
    const fixY = fixtureBauen('rausch'); fixY.dateien['youtube.json'] = [];                                  // YouTube ohne einen Beitrag
    const fixT = fixtureBauen('schwanz'), fixL = fixtureBauen('links');                                       // schwanzlastiger und linkslastiger Pinterest-Kanal (V10, V11)
    const ordner = {};
    for (const [name, fx] of [['rausch', fixR], ['stark', fixS], ['ohneHauptfeld', fix6], ['p19', fix19], ['p20', fix20], ['ohneYt', fixY], ['schwanz', fixT], ['links', fixL]]) {
      const d = path.join(wurzel, 'fix_' + name); fs.mkdirSync(d); for (const [f, inhalt] of Object.entries(fx.dateien)) fs.writeFileSync(path.join(d, f), JSON.stringify(inhalt)); ordner[name] = { fix: d, mock };
    }
    const E = erwartung(fixR);

    // ---- V1: Pinterest ohne Signal (Köder) ---------------------------------------------------------------------------
    const v1 = lauf(skript, fixR, ordner.rausch);
    if (process.env.SLH_DUMP) fs.writeFileSync(process.env.SLH_DUMP, JSON.stringify(v1.erg, null, 1));   // Hilfsmittel zum Nachsehen
    gleich('V1: Exit 0', v1.rc, 0); wahr('V1: _lernen.json und Bericht geschrieben', !!v1.erg && !!v1.md);
    const g = v1.erg || {};
    for (const k of OLD_KEYS) wahr(`V1: alter Schlüssel «${k}» vorhanden`, k in g);
    for (const k of NEW_KEYS) wahr(`V1: neuer Schlüssel «${k}» vorhanden`, k in g);
    for (const grp of ['themen', 'hooks_detail', 'zeitfenster', 'musik', 'stimme', 'hashtags', 'quelle']) wahr(`V1: ${grp}: jeder Eintrag trägt ${EINTRAG.join('/')}`, Object.values(g[grp] || {}).every(e => EINTRAG.every(f => f in e)));
    wahr('V1: quellen_fehler enthält keinen Fehler des Halt-Teils', (g.quellen_fehler || []).every(z => /Instagram: Attrappe/.test(z)));
    gleich('V1: Beobachtungen TikTok/Pinterest/IG/FB/YT', [g.beobachtungen?.tiktok, g.beobachtungen?.pinterest, g.beobachtungen?.instagram, g.beobachtungen?.facebook, g.beobachtungen?.youtube], [fixR.tik.length, 90, 9, 6, fixR.yt.views.length + 3]);   // YouTube: die Shorts + Langvideo + Video ohne Dauer + 181 s
    // Mindestalter 24 h (Zweitprüfer Mangel 6): der Pin von 23,5 h ist zu jung (zählt nirgends), der Pin 0 von 24,5 h zählt (oben: 90 Pinterest-Beobachtungen)
    gleich('V1: zu junge Posts (unter 24 h): genau der eine Pin von 23,5 h', g.beobachtungen?.zu_jung, 1);
    // Halten statt Aufrufe: A hält länger (weniger Aufrufe), B kürzer (mehr Aufrufe) — die alte Schleife bevorzugte B
    const hd = g.hooks_detail || {};
    for (const [hook, e] of Object.entries(E.hooks)) {
      wahr(`V1: Hook «${hook}» vorhanden`, !!hd[hook]);
      if (hd[hook]) { gleich(`V1: Hook «${hook}» n`, hd[hook].n, e.n); nahe(`V1: Hook «${hook}» Vorsprung`, hd[hook].vorsprung, e.vorsprung, 0.002); gleich(`V1: Hook «${hook}» belastbar`, hd[hook].belastbar, e.n >= 3); }
    }
    wahr('V1: A (Sehdauer 3,4 s, 214 Aufrufe) schlägt B (1,3 s, 246 Aufrufe)', hd[fixR.A]?.vorsprung > 0.1 && hd[fixR.B]?.vorsprung < -0.1);
    gleich('V1: «hooks» (liest der Reel-Motor) trägt A mit dem Vorsprung', g.hooks?.[fixR.A], hd[fixR.A]?.vorsprung);
    gleich('V1: «hooks» trägt B mit dem Vorsprung', g.hooks?.[fixR.B], hd[fixR.B]?.vorsprung);
    // Mindestzahl «belastbar» von BEIDEN Seiten (Zweitprüfer Mangel 6): ein Hook mit genau 2 Inhalten bleibt vorläufig (nicht in «hooks»), Hooks mit genau 3 sind belastbar (in «hooks»)
    wahr('V1: die Fixture trägt einen Hook mit genau 2 Inhalten (kein leerer Beweis)', E.hooks[ZWEI]?.n === 2 && hd[ZWEI]?.n === 2);
    wahr('V1: der Hook mit n = 2 ist vorläufig und fehlt in «hooks» (liest der Reel-Motor)', hd[ZWEI]?.belastbar === false && !(ZWEI in (g.hooks || {})));
    wahr('V1: Hooks mit genau n = 3 sind belastbar und stehen in «hooks»', E.hooks[fixR.DU]?.n === 3 && E.hooks[fixR.ZAHL]?.n === 3 && hd[fixR.DU]?.belastbar === true && hd[fixR.ZAHL]?.belastbar === true && fixR.DU in (g.hooks || {}) && fixR.ZAHL in (g.hooks || {}));
    // Kappe ±ln 8 auf dem Halte-Wert (Nachbesserung, Mangel 2): ein GÜLTIGER Extremwert trägt genau ±ln(8)/(n+3), nicht mehr
    nahe('V1: Kappe oben: 40 s Sehdauer (Messlatte ≈ 2,7 s) tragen genau +ln(8)/(1+3)', hd[HOCH]?.vorsprung, KAPPE / (1 + K), 0.002);
    nahe('V1: Kappe unten: 0,02 s Sehdauer tragen genau −ln(8)/(1+3)', hd[TIEF]?.vorsprung, -KAPPE / (1 + K), 0.002);
    // Rückfallstufen der Messlatte (Mangel 4): jeder dieser Hooks hat n = 1, sein Vorsprung ist ln(rel)/(1+3) mit dem Median der jeweiligen Stufe (die Schleife über E.hooks oben prüft es)
    for (const h of [STUFE2, STUFE3, STUFE4, OHNETYP]) wahr(`V1: Fixture-Hook «${h}» steht in der Erwartung (kein leerer Beweis)`, !!E.hooks[h] && E.hooks[h].n === 1);
    wahr('V1: der Mischfall (nur totalTimeWatched, Hauptfeld sonst da) steht in der Fixture', fixR.tik.some(p => p.nurTotal && p.sek === null));
    for (const t of ['kueche', 'gadget', 'mode']) { const th = g.themen?.[t]; wahr(`V1: Thema «${t}» vorhanden`, !!th); if (th) { gleich(`V1: Thema «${t}» n`, th.n, E.themen[t].n); nahe(`V1: Thema «${t}» Gewicht`, th.gewicht, Math.exp(E.themen[t].vorsprung)); } }
    nahe('V1: Fotos haben eine eigene Messlatte (6 gleiche Fotos = genau 1,00)', g.themen?.mode?.gewicht, 1, 0.001);
    gleich('V1: Instagram-Reels lernen weiter aus dem Score (Thema fitness, n)', g.themen?.fitness?.n, 8);
    nahe('V1: Instagram-Reels lernen weiter aus dem Score (Thema fitness, Gewicht)', g.themen?.fitness?.gewicht, Math.exp(E.themen.fitness.vorsprung));
    const mu = g.musik || {};
    nahe('V1: Musik a.wav Gewicht', mu['a.wav']?.gewicht, Math.exp(E.musik['a.wav'].vorsprung)); gleich('V1: Musik a.wav n', mu['a.wav']?.n, 12);
    wahr('V1: Musik a.wav (lange Sehdauer) schlägt b.wav (kurze)', mu['a.wav']?.gewicht > 1.1 && mu['b.wav']?.gewicht < 0.9);
    const la = g.laenge || {};
    for (const [k, e] of Object.entries(E.laenge)) { wahr(`V1: Länge «${k}» vorhanden`, !!la[k]); if (la[k]) { gleich(`V1: Länge «${k}» n`, la[k].n, e.n); nahe(`V1: Länge «${k}» Gewicht`, la[k].gewicht, Math.exp(e.vorsprung)); } }
    gleich('V1: Länge: genau diese Klassen (Fotos zählen nicht; 12 s ist «≥ 12 s»)', Object.keys(la).sort(), Object.keys(E.laenge).sort());
    wahr('V1: die Klasse «≥ 12 s» ist besetzt (kein leerer Beweis)', !!E.laenge['≥ 12 s'] && E.laenge['≥ 12 s'].n === 1);
    const ha = g.hook_typ || {};
    for (const [k, e] of Object.entries(E.hookArt)) { wahr(`V1: Hook-Art «${k}» vorhanden`, !!ha[k]); if (ha[k]) { gleich(`V1: Hook-Art «${k}» n`, ha[k].n, e.n); nahe(`V1: Hook-Art «${k}» Gewicht`, ha[k].gewicht, Math.exp(e.vorsprung)); gleich(`V1: Hook-Art «${k}» belastbar`, ha[k].belastbar, true); } }
    gleich('V1: Hook-Arten sind genau frage/aussage/du-ansprache/zahl', Object.keys(ha).sort(), ['aussage', 'du-ansprache', 'frage', 'zahl']);
    gleich('V1: Spezifikation der Hook-Art (Selbstprüfung des Tests): «du» in «Duft» und «Kudu» zählt nicht, «dich» vor einer Zahl ja, ein «?» mitten im Hook ist keine Frage',
      [hookArtSpez(DUFT), hookArtSpez(KUDU), hookArtSpez(DU_ZAHL), hookArtSpez(fixR.A), hookArtSpez(FRAGE_MITTE)], ['aussage', 'aussage', 'du-ansprache', 'frage', 'aussage']);
    // Rückfälle und Grenzen
    gleich('V1: TikTok-Lernwert aus Sehdauer / aus Aufrufen', g.lernbasis?.tiktok_lernwert, { halt: E.ok.length, aufrufe: E.nNichtOk });
    const ht = g.halt?.je_kanal?.tiktok || {};
    gleich('V1: TikTok mit Sehdauer (Zeichenfolge, absurd, leer und der Mischfall zählen nicht; gedrosselt zählt mit)', ht.n_mit_sehdauer, E.mitSehdauer);
    gleich('V1: TikTok mit genug Aufrufen (100 genau zählt)', ht.n_genug_aufrufe, E.ok.length);
    // die Zahlen, auf die sich der Bericht beruft (Variationskoeffizient, Spanne): unabhängig nachgerechnet
    const sekOk = E.ok.map(p => p.sek), aufOk = E.ok.map(p => p.views), spanneSpez = a => (quant(a, 0.9) - quant(a, 0.1)) / median(a);
    gleich('V1: TikTok Median-Sehdauer (2 Stellen)', ht.median_sek, rund(median(sekOk), 2));
    gleich('V1: TikTok p10 / p90 der Sehdauer (2 Stellen)', [ht.p10_sek, ht.p90_sek], [rund(quant(sekOk, 0.1), 2), rund(quant(sekOk, 0.9), 2)]);
    gleich('V1: TikTok Variationskoeffizient der Sehdauer / der Aufrufe (Population, 3 Stellen)', [ht.vk_sek, ht.vk_aufrufe], [rund(vk(sekOk), 3), rund(vk(aufOk), 3)]);
    gleich('V1: TikTok Spanne (p90 − p10) / Median: Sehdauer / Aufrufe (3 Stellen)', [ht.spanne_sek, ht.spanne_aufrufe], [rund(spanneSpez(sekOk), 3), rund(spanneSpez(aufOk), 3)]);
    gleich('V1: TikTok Median-Aufrufe (1 Stelle)', ht.median_aufrufe, rund(median(aufOk), 1));
    gleich('V1: TikTok Median-Anteil Sehdauer / Videolänge (Fotos ohne Länge zählen nicht, 3 Stellen)', ht.median_anteil, rund(median(E.ok.filter(p => p.dauer > 0).map(p => p.sek / p.dauer)), 3));
    gleich('V1: TikTok ρ Sehdauer↔Aufrufe (Spearman, Gleichstände gemittelt, 3 Stellen)', ht.rho_sek_aufrufe, rund(spearmanSpez(sekOk, aufOk), 3));
    gleich('V1: TikTok Komplett-Sehrate: Median roh (nur im Bericht); ρ bei konstanter Rate ohne Wert', [ht.median_komplett_roh, ht.rho_sek_komplett], [0.02, null]);
    wahr('V1: die Komplett-Sehrate steht nur im TikTok-Block', !('median_komplett_roh' in (g.halt?.je_kanal?.instagram || {})) && !('median_komplett_roh' in (g.halt?.je_kanal?.youtube || {})) && !('median_komplett_roh' in (g.halt?.je_kanal?.facebook || {})));
    wahr('V1: die Fixture trägt TikTok-Posts mit 60 und 99 Aufrufen und die Grenze-Posts (kein leerer Beweis)', fixR.tik.some(p => p.views === 99 && !p.ok) && fixR.tik.some(p => p.views === 60 && !p.ok) && fixR.tik.some(p => p.views === 100 && p.ok));
    gleich('V1: Instagram: mit Sehdauer / genug Aufrufe (genau 30 zählt, 29 nicht; das Instagram-Foto mit Sehdauer zählt nicht)', [g.halt?.je_kanal?.instagram?.n_mit_sehdauer, g.halt?.je_kanal?.instagram?.n_genug_aufrufe], [8, fixR.ig.views.filter(v => v >= 30).length]);
    nahe('V1: Instagram Median-Sehdauer', g.halt?.je_kanal?.instagram?.median_sek, E.igSek, 0.006);
    gleich('V1: Instagram Median-Anteil Sehdauer / Videolänge (3 Stellen)', g.halt?.je_kanal?.instagram?.median_anteil, rund(median(fixR.ig.sek.filter((_, i) => fixR.ig.views[i] >= 30).map(s => s / fixR.ig.dauer)), 3)); gleich('V1: Instagram Median-Skip-Rate (1 Stelle)', g.halt?.je_kanal?.instagram?.median_skip_prozent, rund(E.igSkip, 1));
    gleich('V1: Instagram ρ Skip-Rate↔Aufrufe (Spearman, 3 Stellen)', g.halt?.je_kanal?.instagram?.rho_skip_aufrufe, rund(spearmanSpez(fixR.ig.skip.filter((_, i) => fixR.ig.views[i] >= 30), fixR.ig.views.filter(v => v >= 30)), 3));
    gleich('V1: Facebook: mit Sehdauer / genug Aufrufe (genau 30 zählt, 29 nicht)', [g.halt?.je_kanal?.facebook?.n_mit_sehdauer, g.halt?.je_kanal?.facebook?.n_genug_aufrufe], [6, fixR.fb.plays.filter(v => v >= 30).length]); nahe('V1: Facebook Median-Sehdauer', g.halt?.je_kanal?.facebook?.median_sek, E.fbSek, 0.006);
    gleich('V1: Facebook Median-Anteil Sehdauer / Videolänge (3 Stellen)', g.halt?.je_kanal?.facebook?.median_anteil, rund(median(fixR.fb.sek.filter((_, i) => fixR.fb.plays[i] >= 30).map(s => s / fixR.fb.dauer)), 3));
    gleich('V1: YouTube: nur Shorts bis 180 s mit Dauer (Langvideo, 181 s und Video ohne Dauer zählen nicht; genau 30 Aufrufe zählt, 29 nicht)', [g.halt?.je_kanal?.youtube?.n_mit_sehdauer, g.halt?.je_kanal?.youtube?.n_genug_aufrufe], [fixR.yt.views.length, fixR.yt.views.filter(v => v >= 30).length]); nahe('V1: YouTube Median-Sehdauer', g.halt?.je_kanal?.youtube?.median_sek, E.ytSek, 0.006);
    gleich('V1: YouTube Median-Anteil Sehdauer / Videolänge (3 Stellen)', g.halt?.je_kanal?.youtube?.median_anteil, rund(median(fixR.yt.sek.map((s, i) => [s, i]).filter(([, i]) => fixR.yt.views[i] >= 30).map(([s, i]) => s / fixR.yt.dauer[i])), 3));
    // Aufrufe-Kennzahlen bleiben Aufrufe (Leser: bild_reel_auswahl.py)
    gleich('V1: formate «tiktok reel» bleibt Aufrufe-Score (n, Median)', g.formate?.['tiktok reel'], { n: fixR.tik.length, median_score: rund(E.medianScoreTikTok, 1) });
    gleich('V1: quelle_je_kanal «tiktok video» bleibt Aufrufe-Score', [g.quelle_je_kanal?.['tiktok video']?.n, g.quelle_je_kanal?.['tiktok video']?.median_score, g.quelle_je_kanal?.['tiktok video']?.median_views], [E.nVideo, rund(E.medianScoreTikTokVideo, 1), rund(E.medianScoreTikTokVideo, 1)]);
    // Pinterest ohne Signal: sichtbar, aber nie belastbar, in keinem Gewicht
    const pz = Object.entries(g.zeitfenster || {}).filter(([k]) => k.startsWith('pinterest'));
    wahr('V1: Pinterest-Zeitfenster-Zeilen sind sichtbar (Köder-Zeile 03–06 da)', pz.some(([k]) => k === 'pinterest 03–06'));
    gleich('V1: belastbare Pinterest-Zeitfenster-Zeilen', pz.filter(([, e]) => e.belastbar).length, 0);
    wahr('V1: Pinterest-Zeilen nennen den Grund mit dem Median-Score und der Grenze', pz.length > 0 && pz.every(([, e]) => new RegExp(`^Rauschkanal: Median-Score \\d+(\\.\\d+)? < ${GRENZE}$`).test(e.grund || '')));
    wahr('V1: Köder-Hashtag #rauschtag zählt nicht', !('#rauschtag' in (g.hashtags || {})));
    wahr('V1: keine Pin-Inhalte in den Themen (kein «haustier»)', !('haustier' in (g.themen || {})));
    const rk = g.lernbasis?.rauschkanaele || {};
    wahr('V1: Pinterest als Rauschkanal ausgewiesen (Median-Score < 20)', !!rk.pinterest && rk.pinterest.n === 90 && rk.pinterest.median_score < GRENZE);
    gleich('V1: nicht gezählte Beobachtungen', g.lernbasis?.beobachtungen_nicht_gezaehlt, 90);
    gleich('V1: gezählte + nicht gezählte Beobachtungen = alle Posts', (g.lernbasis?.beobachtungen_gezaehlt ?? -1) + (g.lernbasis?.beobachtungen_nicht_gezaehlt ?? -1), g.posts);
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
    wahr('V2: der zu junge Pin (23,5 h, #jungtag) zählt auch bei zählendem Pinterest nirgends', !('#jungtag' in (s.hashtags || {})) && s.beobachtungen?.pinterest === 90 && s.beobachtungen?.zu_jung === 1);
    nahe('V2: Pinterest ändert die TikTok-Hook-Gewichte nicht (A)', s.hooks_detail?.[fixS.A]?.vorsprung, g.hooks_detail?.[fixR.A]?.vorsprung, 0.0005);
    nahe('V2: Pinterest ändert die TikTok-Hook-Gewichte nicht (B)', s.hooks_detail?.[fixS.B]?.vorsprung, g.hooks_detail?.[fixR.B]?.vorsprung, 0.0005);
    if (frueh && fehler.length) return { fehler, n };

    // ---- V3: anderer Kanal als Rauschkanal (Grenze 100, Facebook + Pinterest) --------------------------------------
    const v3 = lauf(skript, fixR, ordner.rausch, { MIN_SIGNAL: '100', SIGNAL_KANAELE: 'pinterest,facebook' }); const t3 = v3.erg || {};
    gleich('V3: Exit 0', v3.rc, 0);
    wahr('V3: Facebook ausgewiesen (Median-Score unter 100)', t3.lernbasis?.rauschkanaele?.facebook?.n === 6 && t3.lernbasis.rauschkanaele.facebook.median_score === rund(median(fixR.fb.plays), 1));
    gleich('V3: Facebook-Inhalte zählen nicht (Thema allgemein weniger genau 6)', (g.themen?.allgemein?.n || 0) - (t3.themen?.allgemein?.n || 0), 6);
    gleich('V3: Facebook-Zeitfenster nie belastbar', Object.entries(t3.zeitfenster || {}).filter(([k, e]) => k.startsWith('facebook') && e.belastbar).length, 0);
    gleich('V3: Hinweis-Liste (Instagram-Reels unter der Grenze 100, nicht ausgeschlossen)', t3.lernbasis?.nur_hinweis_unter_grenze, { 'instagram reel': { n: 8, median_score: rund(E.igMedianScore, 1) } });
    gleich('V3: die Grenze ändert die TikTok-Gewichte nicht', t3.hooks_detail?.[fixR.A]?.vorsprung, g.hooks_detail?.[fixR.A]?.vorsprung);
    if (frueh && fehler.length) return { fehler, n };

    // ---- V4: keine Sehdauer verfügbar (Grenze unerreichbar) → alles wie früher aus den Aufrufen --------------------------
    const v4 = lauf(skript, fixR, ordner.rausch, { HALT_MIN_AUFRUFE_TIKTOK: '100000' }); const h4 = v4.erg || {};
    gleich('V4: Exit 0', v4.rc, 0);
    gleich('V4: TikTok-Lernwert nur aus Aufrufen', h4.lernbasis?.tiktok_lernwert, { halt: 0, aufrufe: fixR.tik.length });
    gleich('V4: TikTok ohne ausreichende Aufrufe: keine Sehdauer-Kennzahlen', [h4.halt?.je_kanal?.tiktok?.n_genug_aufrufe, 'median_sek' in (h4.halt?.je_kanal?.tiktok || {})], [0, false]);
    wahr('V4: Rückfall folgt den Aufrufen — B (246) schlägt A (214), wie die alte Schleife', h4.hooks_detail?.[fixR.B]?.vorsprung > h4.hooks_detail?.[fixR.A]?.vorsprung);
    gleich('V4: Länge ohne Sehdauer leer', h4.laenge, {});
    if (frueh && fehler.length) return { fehler, n };

    // ---- V5: DRY schreibt nichts ----------------------------------------------------------------------------------
    const v5 = lauf(skript, fixR, ordner.rausch, { DRY: '1' });
    gleich('V5: Exit 0', v5.rc, 0); gleich('V5: DRY schreibt nichts', v5.geschrieben, false);
    wahr('V5: DRY zeigt den Bericht mit dem neuen Abschnitt', /\[DRY\] nichts geschrieben/.test(v5.aus) && /## Halten statt Aufrufe/.test(v5.aus));
    if (frueh && fehler.length) return { fehler, n };

    // ---- V6: das Hauptfeld averageTimeWatched fehlt bei ALLEN TikTok-Posts → Ersatz totalTimeWatched / viewCount für alle (Mangel 6: nie mischen) --------
    // (in V1 steht ein Post mit nur totalTimeWatched, wo das Hauptfeld sonst da ist: er zählt dort nicht — Mischung beider Quellen verschöbe die Messlatte um bis +36 %)
    const E6 = erwartung(fix6);
    const v6 = lauf(skript, fix6, ordner.ohneHauptfeld); const g6 = v6.erg || {};
    gleich('V6: Exit 0', v6.rc, 0);
    wahr('V6: die Fixture trägt viele gültige Ersatz-Werte (kein leerer Beweis)', E6.ok.length >= 40 && E6.ok.length > E.ok.length - 5);
    gleich('V6: TikTok-Lernwert aus dem Ersatz / aus Aufrufen', g6.lernbasis?.tiktok_lernwert, { halt: E6.ok.length, aufrufe: E6.nNichtOk });
    gleich('V6: TikTok mit Sehdauer', g6.halt?.je_kanal?.tiktok?.n_mit_sehdauer, E6.mitSehdauer);
    for (const hook of [fix6.A, fix6.B, HOCH, STUFE3]) { const e = E6.hooks[hook]; wahr(`V6: Hook «${hook}» in der Erwartung`, !!e); if (e) nahe(`V6: Hook «${hook}» Vorsprung aus total/views`, g6.hooks_detail?.[hook]?.vorsprung, e.vorsprung, 0.002); }
    wahr('V6: das 100 Tage alte Hauptfeld ausserhalb des Fensters sperrt den Ersatz nicht', (g6.lernbasis?.tiktok_lernwert?.halt || 0) > 0);
    if (frueh && fehler.length) return { fehler, n };

    // ---- V7: Pinterest-Median 19,5 (die Hälfte der Pins 19, die Hälfte 20) → knapp unter der Grenze 20 → Rauschkanal ---------------------------------
    const v7 = lauf(skript, fix19, ordner.p19); const g7 = v7.erg || {};
    gleich('V7: Exit 0', v7.rc, 0);
    gleich('V7: Pinterest-Median 19,5 < 20 → Rauschkanal (n, Median-Score auf eine Stelle)', g7.lernbasis?.rauschkanaele?.pinterest, { n: 90, median_score: GRENZE - 0.5 });
    gleich('V7: belastbare Pinterest-Zeitfenster-Zeilen', Object.entries(g7.zeitfenster || {}).filter(([k, e]) => k.startsWith('pinterest') && e.belastbar).length, 0);
    wahr('V7: #rauschtag zählt nicht', !('#rauschtag' in (g7.hashtags || {})));
    gleich('V7: nicht gezählte Beobachtungen', g7.lernbasis?.beobachtungen_nicht_gezaehlt, 90);
    if (frueh && fehler.length) return { fehler, n };

    // ---- V8: Pinterest-Median genau 20 → erreicht die Grenze → zählt ---------------------------------------------------
    const v8 = lauf(skript, fix20, ordner.p20); const g8 = v8.erg || {};
    gleich('V8: Exit 0', v8.rc, 0);
    wahr('V8: Pinterest-Median 20 erreicht die Grenze → kein Rauschkanal', !('pinterest' in (g8.lernbasis?.rauschkanaele || {})));
    wahr('V8: Pinterest-Zeile 03–06 ist belastbar', g8.zeitfenster?.['pinterest 03–06']?.belastbar === true);
    wahr('V8: #rauschtag zählt und ist belastbar (n 40)', g8.hashtags?.['#rauschtag']?.belastbar === true && g8.hashtags['#rauschtag'].n === 40);
    gleich('V8: nicht gezählte Beobachtungen', g8.lernbasis?.beobachtungen_nicht_gezaehlt, 0);
    gleich('V8: «nur Hinweis»-Liste leer (ein Median-Score von genau 20 liegt nicht unter der Grenze)', g8.lernbasis?.nur_hinweis_unter_grenze, {});
    if (frueh && fehler.length) return { fehler, n };

    // ---- V9: ein Signal-Kanal OHNE Beiträge (YouTube leer) ist kein Rauschkanal ---------------------------------------------
    const v9 = lauf(skript, fixY, ordner.ohneYt, { SIGNAL_KANAELE: 'pinterest,youtube' }); const g9 = v9.erg || {};
    gleich('V9: Exit 0', v9.rc, 0);
    gleich('V9: nur Pinterest ist Rauschkanal (der leere Kanal YouTube nicht)', Object.keys(g9.lernbasis?.rauschkanaele || {}), ['pinterest']);
    gleich('V9: YouTube hat keine Beobachtung', g9.beobachtungen?.youtube, 0);
    gleich('V9: nicht gezählte Beobachtungen = nur die 90 Pins', g9.lernbasis?.beobachtungen_nicht_gezaehlt, 90);
    wahr('V9: der Bericht nennt YouTube nicht als Rauschkanal', !/\*\*youtube\*\*/.test(v9.md || ''));
    if (frueh && fehler.length) return { fehler, n };

    // ---- V10: SCHWANZLASTIGER Kanal: 85 Pins mit 0–3 Impressionen + 5 Pins mit 1000 → Median 2 (weit unter 20), Mittelwert ≈ 57 (weit darüber) → bleibt Rauschkanal ----
    // (Zweitprüfer Mangel 2: «Median-Score mindestens 20». Wer die Grenze an den Mittelwert hängt, lässt wenige virale Pins einen sonst stummen Kanal zählen; echte Pinterest-Daten
    //  sind so geformt: 471 Pins in 90 Tagen, Median-Score 2, Mittelwert 11,5, Spitze 659.)
    const sT = fixT.pins.map(p => p.impressions);
    wahr('V10: die Fixture ist schwanzlastig (90 Pins, Median unter 5, Mittelwert über 20: kein leerer Beweis)', sT.length === 90 && median(sT) < 5 && mittel(sT) > GRENZE);
    const v10 = lauf(skript, fixT, ordner.schwanz); const g10 = v10.erg || {};
    gleich('V10: Exit 0', v10.rc, 0);
    gleich('V10: Pinterest bleibt Rauschkanal (n, Median-Score auf eine Stelle; der Median zählt, nicht der Mittelwert)', g10.lernbasis?.rauschkanaele?.pinterest, { n: 90, median_score: rund(median(sT), 1) });
    gleich('V10: belastbare Pinterest-Zeitfenster-Zeilen', Object.entries(g10.zeitfenster || {}).filter(([k, e]) => k.startsWith('pinterest') && e.belastbar).length, 0);
    wahr('V10: #rauschtag zählt nicht', !('#rauschtag' in (g10.hashtags || {})));
    wahr('V10: keine Pin-Inhalte in den Themen (kein «haustier»)', !('haustier' in (g10.themen || {})));
    gleich('V10: nicht gezählte Beobachtungen', g10.lernbasis?.beobachtungen_nicht_gezaehlt, 90);
    nahe('V10: die TikTok-Hook-Gewichte bleiben unberührt (A)', g10.hooks_detail?.[fixT.A]?.vorsprung, g.hooks_detail?.[fixR.A]?.vorsprung, 0.0005);
    if (frueh && fehler.length) return { fehler, n };

    // ---- V11: LINKSLASTIGER Kanal: 44 Pins mit 0 + 46 Pins mit 25 → Median 25 (erreicht die Grenze), Mittelwert ≈ 12,8 und Minimum 0 (beide darunter) → zählt ----------
    // (dieselbe Grenze von der anderen Seite: fängt die Umstellung auf Mittelwert UND auf Minimum)
    const sL = fixL.pins.map(p => p.impressions);
    wahr('V11: die Fixture ist linkslastig (90 Pins, Median ≥ 20, Mittelwert und Minimum unter 20: kein leerer Beweis)', sL.length === 90 && median(sL) >= GRENZE && mittel(sL) < GRENZE && Math.min(...sL) < GRENZE);
    const v11 = lauf(skript, fixL, ordner.links); const g11 = v11.erg || {};
    gleich('V11: Exit 0', v11.rc, 0);
    wahr('V11: Pinterest-Median 25 erreicht die Grenze → kein Rauschkanal', !('pinterest' in (g11.lernbasis?.rauschkanaele || {})));
    wahr('V11: Pinterest-Zeile 03–06 ist belastbar', g11.zeitfenster?.['pinterest 03–06']?.belastbar === true);
    wahr('V11: #rauschtag zählt und ist belastbar (n 40)', g11.hashtags?.['#rauschtag']?.belastbar === true && g11.hashtags['#rauschtag'].n === 40);
    gleich('V11: nicht gezählte Beobachtungen', g11.lernbasis?.beobachtungen_nicht_gezaehlt, 0);
  } finally { fs.rmSync(wurzel, { recursive: true, force: true }); }
  return { fehler, n };
}

// ------------------------------------------------------------------------------------------------ Mutationsprobe (Skill messgeraet-zuerst): jede Schutzbedingung einzeln ausgebaut
const HALT_L = 'Math.max(-KAPPE, Math.min(KAPPE, Math.log((o.halt.sek + HALT_BODEN) / (o.haltMed + HALT_BODEN))))';
const HOOK_DU = "/\\b(du|dir|dich|dein\\w*)\\b/i.test(h) ? 'du-ansprache'";
const MUTATIONEN = [
  ['TikTok-Lernwert wieder aus den Aufrufen', '  o.l = ' + HALT_L + ';', '  void 0;'],
  ['Rauschboden HALT_BODEN fehlt', 'Math.log((o.halt.sek + HALT_BODEN) / (o.haltMed + HALT_BODEN))', 'Math.log(o.halt.sek / o.haltMed)'],
  ['Sehdauer gilt auch bei gedrosselten Posts (zu wenige Aufrufe)', 'ok: (aufrufe || 0) >= (HALT_MIN_AUFRUFE[kanal] || 30)', 'ok: true'],
  ['Grenzfall «genau 100 Aufrufe» fällt heraus (≥ wird >)', '>= (HALT_MIN_AUFRUFE[kanal] || 30)', '> (HALT_MIN_AUFRUFE[kanal] || 30)'],
  ['Mindest-Aufrufe TikTok 100 → 10', "process.env.HALT_MIN_AUFRUFE_TIKTOK || '100'", "process.env.HALT_MIN_AUFRUFE_TIKTOK || '10'"],
  ['Ersatz totalTimeWatched/viewCount (≈ TKPO14/TKPO07) fehlt', 'if (!(sek > 0) && rueckfall && gesamt !== null && aufrufe > 0) sek = gesamt / aufrufe;', ';'],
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
  ['Hook-Art «du-ansprache» fehlt', HOOK_DU, "/\\bxdu\\b/i.test(h) ? 'du-ansprache'"],
  ['Hook-Art «zahl» fehlt', "/\\d/.test(h) ? 'zahl'", "/xx/.test(h) ? 'zahl'"],
  ['Kanal-Block: Mittelwert statt Median', 'median_sek: rund(median(sek))', 'median_sek: rund(mittel(sek))'],
  ['Kanal-Block ohne Mindest-Aufrufe', 'gut = mit.filter(o => o.halt.ok);', 'gut = mit;'],
  ['Kanal-Block auch ohne Daten befüllt', 'if (gut.length) {', 'if (true) {'],
  // ---- Nachbesserung 08.12.2026 (Prüfer-Mängel 1–6): die Schutzbedingungen, die die erste Probe (30/30) nicht abdeckte ----
  ['Signalgrenze 20 → 5 (Auftrag: mindestens 20)', "process.env.MIN_SIGNAL || '20'", "process.env.MIN_SIGNAL || '5'"],
  ['Signalgrenze 20 → 25', "process.env.MIN_SIGNAL || '20'", "process.env.MIN_SIGNAL || '25'"],
  ['Signalgrenze: genau 20 zählt nicht (< wird ≤)', 'median(s) < MIN_SIGNAL) rausch.set(', 'median(s) <= MIN_SIGNAL) rausch.set('],
  ['Median-Score des Rauschkanals nicht ausgewiesen', 'median_score: rund(median(s), 1) })', 'median_score: 0 })'],
  ['Standard-Signalkanäle leer (Pinterest zählt wieder)', "process.env.SIGNAL_KANAELE || 'pinterest'", "process.env.SIGNAL_KANAELE || ''"],
  ['leerer Signal-Kanal gilt als Rauschkanal (Wache s.length fehlt)', 'if (s.length && median(s) < MIN_SIGNAL) rausch.set(', 'if (median(s) < MIN_SIGNAL) rausch.set('],
  ['Grund der Pinterest-Zeilen ohne Median-Score', 'v.grund = `Rauschkanal: Median-Score ${r.median_score} < ${MIN_SIGNAL}`;', "v.grund = 'Rauschkanal';"],
  ['Zahl der gezählten Beobachtungen fest 0', 'beobachtungen_gezaehlt: reif.filter(zaehlt).length', 'beobachtungen_gezaehlt: 0'],
  ['Kappe ±ln 8 auf dem Halte-Wert entfernt (oben und unten)', HALT_L, 'Math.log((o.halt.sek + HALT_BODEN) / (o.haltMed + HALT_BODEN))'],
  ['Kappe oben (+ln 8) auf dem Halte-Wert entfernt', HALT_L, 'Math.max(-KAPPE, Math.log((o.halt.sek + HALT_BODEN) / (o.haltMed + HALT_BODEN)))'],
  ['Kappe unten (−ln 8) auf dem Halte-Wert entfernt', HALT_L, 'Math.min(KAPPE, Math.log((o.halt.sek + HALT_BODEN) / (o.haltMed + HALT_BODEN)))'],
  ['Messlatte: Mindestzahl Vergleichsposts 5 → 1 (Halte-Block)', 'if (peers.length >= 5) break; }\n  o.haltMed = median(', 'if (peers.length >= 1) break; }\n  o.haltMed = median('],
  ['Messlatte Stufe 2 (gleiche Art, jede Zeit) ohne die Art', 'p => mitHalt(p) && haltArt(p) === haltArt(o),', 'p => mitHalt(p),'],
  ['Messlatte Stufe 3 (jede Art im Fenster) ohne Fenster ±21 Tage', 'p => mitHalt(p) && Math.abs(p.t - o.t) <= FENSTER,', 'p => mitHalt(p),'],
  ['Messlatte Stufe 4 (alle Posts) fehlt', '    p => mitHalt(p),\n  ];', '    p => false,\n  ];'],
  ['TikTok-Post ohne Typ-Angabe gilt als Foto statt als Video', "String(p.type || 'video').toLowerCase()", "String(p.type || 'photo').toLowerCase()"],
  ['Hook-Art: «du» ohne Wortgrenze hinten («Duft» zählt als Ansprache)', HOOK_DU, "/\\b(du|dir|dich|dein\\w*)/i.test(h) ? 'du-ansprache'"],
  ['Hook-Art: «du» ohne Wortgrenze vorn («Kudu» zählt als Ansprache)', HOOK_DU, "/(du|dir|dich|dein\\w*)\\b/i.test(h) ? 'du-ansprache'"],
  ['Hook-Art: Zahl geht vor du-Ansprache', HOOK_DU + " : /\\d/.test(h) ? 'zahl'", "/\\d/.test(h) ? 'zahl' : /\\b(du|dir|dich|dein\\w*)\\b/i.test(h) ? 'du-ansprache'"],
  ['Hook-Art: du-Ansprache geht vor Frage', "/\\?\\s*$/.test(h) ? 'frage' : " + HOOK_DU, HOOK_DU + " : /\\?\\s*$/.test(h) ? 'frage'"],
  ['Längen-Klasse «11 s» reicht bis 12 s', "d <= 11 ? '11 s'", "d <= 12 ? '11 s'"],
  ['YouTube: Video ohne Dauer zählt als Short', 'if (!(dauer > 0 && dauer <= 180)) return null;', 'if (!(dauer <= 180)) return null;'],
  ['Instagram-Foto (kein Reel) bekommt eine Sehdauer', "halt: format === 'reel' ? haltVon('instagram', p) : null });", "halt: haltVon('instagram', p) });"],
  ['Variationskoeffizient mit Stichproben-Streuung', 'Math.sqrt(mittel(a.map(x => (x - m) ** 2))) / m', 'Math.sqrt(mittel(a.map(x => (x - m) ** 2)) * a.length / (a.length - 1)) / m'],
  ['Spanne mit p80 statt p90', '(quantil(a, 0.9) - quantil(a, 0.1)) / m', '(quantil(a, 0.8) - quantil(a, 0.1)) / m'],
  ['Ersatz total/views auch dort, wo das Hauptfeld sonst da ist (Mischung)', 'const tiktokHauptfeld = tiktokPosts.some(p => Date.parse(p.createTime) >= AB && endlich(p.averageTimeWatched) > 0);', 'const tiktokHauptfeld = false;'],
  ['Ersatz total/views nie erlaubt, auch wenn das Hauptfeld überall fehlt', "halt: haltVon('tiktok', p, !tiktokHauptfeld)", "halt: haltVon('tiktok', p, false)"],
  ['TikTok-Grenze «100 Aufrufe» wirkt als 25 (Zahlensystem 5 statt 10)', "process.env.HALT_MIN_AUFRUFE_TIKTOK || '100', 10)", "process.env.HALT_MIN_AUFRUFE_TIKTOK || '100', 5)"],
  ['Instagram-Grenze 30 → 29 Aufrufe', 'instagram: 30, facebook: 30, youtube: 30', 'instagram: 29, facebook: 30, youtube: 30'],
  ['Instagram-Grenze 30 → 31 Aufrufe', 'instagram: 30, facebook: 30, youtube: 30', 'instagram: 31, facebook: 30, youtube: 30'],
  ['Facebook-Grenze 30 → 29 Aufrufe', 'instagram: 30, facebook: 30, youtube: 30', 'instagram: 30, facebook: 29, youtube: 30'],
  ['Facebook-Grenze 30 → 31 Aufrufe', 'instagram: 30, facebook: 30, youtube: 30', 'instagram: 30, facebook: 31, youtube: 30'],
  ['YouTube-Grenze 30 → 29 Aufrufe', 'instagram: 30, facebook: 30, youtube: 30', 'instagram: 30, facebook: 30, youtube: 29'],
  ['YouTube-Grenze 30 → 31 Aufrufe', 'instagram: 30, facebook: 30, youtube: 30', 'instagram: 30, facebook: 30, youtube: 31'],
  ['Messlatte: Mindestzahl Vergleichsposts 5 → 4 (Halte-Block)', 'if (peers.length >= 5) break; }\n  o.haltMed = median(', 'if (peers.length >= 4) break; }\n  o.haltMed = median('],
  ['Messlatte: Mindestzahl Vergleichsposts 5 → 6 (Halte-Block)', 'if (peers.length >= 5) break; }\n  o.haltMed = median(', 'if (peers.length >= 6) break; }\n  o.haltMed = median('],
  ['YouTube-Short-Grenze 180 → 179 s', 'dauer <= 180', 'dauer <= 179'],
  ['YouTube-Short-Grenze 180 → 181 s', 'dauer <= 180', 'dauer <= 181'],
  ['Rundung der Kennzahlen 3 → 4 Stellen', 'const r3 = x => x == null ? null : rund(x, 3);', 'const r3 = x => x == null ? null : rund(x, 4);'],
  ['Quantil: Index ohne «− 1»', 'const i = (s.length - 1) * p', 'const i = (s.length - 0) * p'],
  ['Spearman: Gleichstände nicht gemittelt', 'r[ix[m][1]] = (k + j) / 2 + 1;', 'r[ix[m][1]] = k + 1;'],
  ['p10 der Sehdauer wird p20', 'p10_sek: rund(quantil(sek, 0.1))', 'p10_sek: rund(quantil(sek, 0.2))'],
  ['p90 der Sehdauer wird p80', 'p90_sek: rund(quantil(sek, 0.9))', 'p90_sek: rund(quantil(sek, 0.8))'],
  ['Komplett-Sehrate stattdessen bei den anderen Kanälen', "if (k === 'tiktok') { const kk =", "if (k !== 'tiktok') { const kk ="],
  ['Median-Score des Rauschkanals auf ganze Zahlen gerundet', 'median_score: rund(median(s), 1) })', 'median_score: rund(median(s), 0) })'],
  ['Ersatz total/views ohne die Freigabe «rueckfall» (Mischung der Quellen)', 'if (!(sek > 0) && rueckfall && gesamt !== null && aufrufe > 0) sek = gesamt / aufrufe;', 'if (!(sek > 0) && gesamt !== null && aufrufe > 0) sek = gesamt / aufrufe;'],
  ['Sehdauer-Obergrenze 3600 → 3601 s', 'if (!(sek > 0) || sek > 3600) return null;', 'if (!(sek > 0) || sek > 3601) return null;'],
  ['Sehdauer-Obergrenze 3600 → 7200 s', 'if (!(sek > 0) || sek > 3600) return null;', 'if (!(sek > 0) || sek > 7200) return null;'],
  ['Sehdauer-Obergrenze 3600 → 1800 s', 'if (!(sek > 0) || sek > 3600) return null;', 'if (!(sek > 0) || sek > 1800) return null;'],
  ['Sehdauer-Obergrenze: genau 3600 s schon absurd (> wird >=)', 'if (!(sek > 0) || sek > 3600) return null;', 'if (!(sek > 0) || sek >= 3600) return null;'],
  ['Anteil: Sehdauer mal Videolänge statt geteilt', 'anteil: dauer > 0 ? sek / dauer : null', 'anteil: dauer > 0 ? sek * dauer : null'],
  ['Median-Anteil als Mittelwert', 'e.median_anteil = r3(median(anteil))', 'e.median_anteil = r3(mittel(anteil))'],
  ['Hauptfeld-Prüfung zählt Posts ausserhalb des Fensters mit', 'tiktokPosts.some(p => Date.parse(p.createTime) >= AB && endlich(p.averageTimeWatched) > 0)', 'tiktokPosts.some(p => endlich(p.averageTimeWatched) > 0)'],
  // ---- zweite Nachbesserung 08.12.2026 (Zweitprüfer Mangel 2 und 6): die Signalgrenze gilt dem MEDIAN (nicht Mittelwert, nicht Minimum, nicht den unreifen Posts), Mindestzahl, Mindestalter, «?» am Ende ----
  ['Signalgrenze am Mittelwert statt am Median (wenige virale Pins lassen einen stummen Kanal zählen)', 'median(s) < MIN_SIGNAL', 'mittel(s) < MIN_SIGNAL'],
  ['Signalgrenze am Minimum statt am Median (ein einziger leiser Pin schliesst einen starken Kanal aus)', 'median(s) < MIN_SIGNAL', 'Math.min(...s) < MIN_SIGNAL'],
  ['Signalgrenze: der Median läuft über alle Posts, auch die zu jungen (obs statt reif)', 'const s = reif.filter(o => o.kanal === k).map(o => o.score);', 'const s = obs.filter(o => o.kanal === k).map(o => o.score);'],
  ['Mindestzahl «belastbar» 3 → 2 (zwei Inhalte gelten schon)', "process.env.MIN_N || '3'", "process.env.MIN_N || '2'"],
  ['Mindestzahl «belastbar» 3 → 4', "process.env.MIN_N || '3'", "process.env.MIN_N || '4'"],
  ['Mindestalter 24 h → 0 (zu junge Posts zählen mit)', "process.env.MIN_ALTER_H || '24'", "process.env.MIN_ALTER_H || '0'"],
  ['Mindestalter 24 h → 23 (der Pin von 23,5 h zählt mit)', "process.env.MIN_ALTER_H || '24'", "process.env.MIN_ALTER_H || '23'"],
  ['Mindestalter 24 h → 25 (der Pin von 24,5 h zählt nicht)', "process.env.MIN_ALTER_H || '24'", "process.env.MIN_ALTER_H || '25'"],
  ['Hook-Art: ein «?» irgendwo im Hook gilt als Frage (Zeilenende-Anker fehlt)', "/\\?\\s*$/.test(h) ? 'frage'", "/\\?\\s*/.test(h) ? 'frage'"],
  ['Hinweis-Liste: ein Median-Score von genau 20 gilt schon als darunter (< wird <=)', '&& v.median_score < MIN_SIGNAL));', '&& v.median_score <= MIN_SIGNAL));'],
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
