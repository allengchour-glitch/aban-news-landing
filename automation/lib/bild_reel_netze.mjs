// bild_reel_netze.mjs — Plattform-Filter für Bild-Reels («bildreel-<handle>», reel/bild_reel.py) (03.12.2026, Facebook getrennt + Ersatz-Regel 16.12.2026).
//
// WARUM: Der A/B-Test Bild- gegen Video-Reels (R2, 13.10.) hat eine Abbruchregel je Plattform: Bild-Median < 0,7 × Video-Median bei je ≥ 10 Posts →
// «dort keine Bild-Reels mehr». Die Poster hatten dafür keinen Filter, darum stoppte die Bild-Reel-Quelle (automation/bild_reel_auswahl.py) GANZ, sobald
// Instagram allein durchfiel (GEMESSEN 03.12.: IG n 10/64, 19.2 < 0,7 × 38.3; TikTok 15/85, 244 ≥ 0,7 × 278 = in Ordnung; YouTube nur 6 Posts = offen).
// Gleichzeitig war die CJ-Video-Quelle leer (0 Kandidaten, ready 1) → TikTok 27 h, YouTube 22 h, IG/FB 20 h ohne Post.
//
// 16.12.2026 FACEBOOK GETRENNT (GEMESSEN social/_lernen.json quelle_je_kanal, Posts ≥ 48 h): facebook Bild n=11 Median 90 gegen Video n=86 Median 16.5
// (Bild 5× besser), instagram Bild n=10 19.2 gegen Video n=83 53. Bisher hiess «instagram» Instagram UND Facebook → Facebook wurde mitgesperrt.
// Jetzt hat Facebook einen eigenen Schlüssel «facebook». Rückwärtskompatibel: ein Stand OHNE `kanaele` mit «facebook» (alte Datei) → Facebook folgt Instagram.
//
// 16.12.2026 ERSATZ-REGEL: Liegt für einen gesperrten Kanal KEIN Video-Reel im Vorrat (CJ-Video-Quelle 0 Kandidaten, reels_seed.csv 0 ready Video),
// darf ein Bild-Reel den Slot trotzdem füllen — höchstens ERSATZ_MAX_TAG je Kanal und Veröffentlichungstag (Zürich), protokolliert in
// dropship/_bild_reel_ersatz.tsv, und nur auf Kanälen, die bild_reel_auswahl.py in `ersatz` führt (Bild-Median ≥ ERSATZ_FAKTOR × Video-Median,
// dort als Konstante mit Datum). Ein leerer Slot bringt 0 Aufrufe, ein Bild-Reel auf YouTube Median 59, auf Instagram 19.
//
// Stand-Datei dropship/_bild_reel_netze_aus.json (geschrieben von bild_reel_auswahl.py stand()):
//   { zeit, lernen_gelesen, kanaele: [tiktok,youtube,instagram,facebook], aus: [...], gruende: {...}, ersatz: [...], ersatz_faktor }
// Die Poster fragen vor dem Claim `bildReelErlaubt(id, netz)` (bzw. `zielNetze` für die IG+FB-Gruppe):
//   · keine «bildreel-»-ID → immer erlaubt (CJ-Video-Reels laufen unverändert)
//   · Netz steht in `aus` → nicht erlaubt (ausser Ersatz frei, s. o.)
//   · FAIL-CLOSED: Stand fehlt, unlesbar, ohne Zeit, älter als 48 h oder Lernstand nicht gelesen → Bild-Reels auf KEINEM Netz, auch kein Ersatz.
//
// Nutzung:  import { stand as bildNetzeStand, bildReelErlaubt, istBildReel, zielNetze, ersatzEntscheid } from './lib/bild_reel_netze.mjs';
import fs from 'node:fs';

export const STAND_DATEI = new URL('../../dropship/_bild_reel_netze_aus.json', import.meta.url).pathname;
export const ERSATZ_DATEI = new URL('../../dropship/_bild_reel_ersatz.tsv', import.meta.url).pathname;
export const MAX_ALTER_H = 48;
export const ERSATZ_MAX_TAG = 1;   // 16.12.2026: höchstens EIN Bild-Reel als Ersatz je Kanal und Veröffentlichungstag (Zürich)
export const istBildReel = id => /^bildreel-/.test(id || '');
/** Poster-Netz → die Kanäle, die es bedient (NETZ=instagram plant Instagram UND Facebook als zwei Metricool-Posts). */
export const NETZ_GRUPPE = { instagram: ['instagram', 'facebook'], tiktok: ['tiktok'], youtube: ['youtube'] };

/** → { ok, grund, aus: Set|null, ersatz: Set|null, getrennt }. ok=false heisst: Bild-Reels auf keinem Netz (fail-closed). */
export function stand(datei = STAND_DATEI, jetzt = Date.now()) {
  let d;
  try { d = JSON.parse(fs.readFileSync(datei, 'utf8')); }
  catch { return { ok: false, grund: 'Netz-Stand fehlt oder ist unlesbar', aus: null, ersatz: null, getrennt: false }; }
  const t = Date.parse(d && d.zeit);
  if (!isFinite(t)) return { ok: false, grund: 'Netz-Stand ohne Zeit', aus: null, ersatz: null, getrennt: false };
  const alterH = (jetzt - t) / 3600000;
  if (alterH > MAX_ALTER_H) return { ok: false, grund: `Netz-Stand ${Math.round(alterH)} h alt (Grenze ${MAX_ALTER_H} h)`, aus: null, ersatz: null, getrennt: false };
  if (!d.lernen_gelesen) return { ok: false, grund: 'Lernstand (social/_lernen.json) nicht gelesen', aus: null, ersatz: null, getrennt: false };
  return { ok: true, grund: '', aus: new Set(Array.isArray(d.aus) ? d.aus : []), ersatz: new Set(Array.isArray(d.ersatz) ? d.ersatz : []),
           getrennt: Array.isArray(d.kanaele) && d.kanaele.includes('facebook') };
}

/** Schlüssel, unter dem ein Netz im Stand steht: Facebook folgt Instagram, solange der Stand Facebook nicht getrennt führt (alte Datei). */
const schluessel = (netz, st) => (netz === 'facebook' && !st.getrennt ? 'instagram' : netz);

/** true = die Zeile darf auf diesem Netz regulär gepostet werden (ohne Ersatz). */
export function bildReelErlaubt(id, netz, st = stand()) {
  if (!istBildReel(id)) return true;
  if (!st.ok) return false;
  return !st.aus.has(schluessel(netz, st));
}

/** Zählt, wie viele der Zeilen wegen des Filters auf diesem Netz ausgelassen werden (für die Protokollzeile des Posters). */
export function gesperrteZaehlen(zeilen, idVon, netz, st = stand()) {
  let n = 0;
  for (const z of zeilen) { const id = idVon(z); if (istBildReel(id) && !bildReelErlaubt(id, netz, st)) n++; }
  return n;
}

/** Zürcher Kalendertag (JJJJ-MM-TT) eines Zeitpunkts — der Veröffentlichungstag zählt für die Ersatz-Kappe, nicht der Planungstag. */
export function zuerichTag(t = Date.now()) {
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Zurich', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date(t));
}

/** Ersatz-Posts dieses Netzes an diesem Tag (Zeilen «tag<TAB>netz<TAB>id<TAB>zeit<TAB>grund»). Unlesbar → 0 (Datei fehlt = noch keiner). */
export function ersatzHeute(netz, tag, datei = ERSATZ_DATEI) {
  let text = '';
  try { text = fs.readFileSync(datei, 'utf8'); } catch { return 0; }
  return text.split('\n').filter(z => { const f = z.split('\t'); return f[0] === tag && f[1] === netz; }).length;
}

export function ersatzMerken(netz, id, tag, grund = 'kein Video im Vorrat', datei = ERSATZ_DATEI) {
  fs.appendFileSync(datei, `${tag}\t${netz}\t${id}\t${new Date().toISOString()}\t${grund}\n`);
}

/** Darf auf `netz` (gesperrt) heute ein Bild-Reel als Ersatz laufen? → { ok, grund }. Nur wenn: Stand gültig, Netz in `ersatz`, regulär gesperrt,
 *  KEIN Video-Reel im Vorrat (videoVorrat === 0) und heute noch < ERSATZ_MAX_TAG Ersatz-Posts auf diesem Netz. */
export function ersatzEntscheid({ netz, st = stand(), videoVorrat, tag = zuerichTag(), datei = ERSATZ_DATEI }) {
  if (!st.ok) return { ok: false, grund: `fail-closed (${st.grund})` };
  const k = schluessel(netz, st);
  if (!st.aus.has(k)) return { ok: false, grund: 'regulär erlaubt, kein Ersatz nötig' };
  if (!st.ersatz.has(k)) return { ok: false, grund: 'Bild-Median unter der Ersatz-Schwelle' };
  if (!(videoVorrat === 0)) return { ok: false, grund: `Video-Vorrat ${videoVorrat}` };
  const n = ersatzHeute(netz, tag, datei);
  if (n >= ERSATZ_MAX_TAG) return { ok: false, grund: `Ersatz ${tag} schon ${n}/${ERSATZ_MAX_TAG}` };
  return { ok: true, grund: `Ersatz: kein Video im Vorrat (${netz} ${tag}, ${n + 1}/${ERSATZ_MAX_TAG})` };
}

/** Kanäle der Poster-Gruppe, auf die diese Zeile geplant werden darf. `ersatzFrei` = Menge der Netze, auf denen in diesem Lauf ein Ersatz frei ist. */
export function zielNetze(id, gruppe, st = stand(), ersatzFrei = new Set()) {
  return (NETZ_GRUPPE[gruppe] || [gruppe]).filter(n => bildReelErlaubt(id, n, st) || (istBildReel(id) && st.ok && ersatzFrei.has(n)));
}
