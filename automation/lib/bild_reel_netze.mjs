// bild_reel_netze.mjs — Plattform-Filter für Bild-Reels («bildreel-<handle>», reel/bild_reel.py) (03.12.2026).
//
// WARUM: Der A/B-Test Bild- gegen Video-Reels (R2, 13.10.) hat eine Abbruchregel je Plattform: Bild-Median < 0,7 × Video-Median bei je ≥ 10 Posts →
// «dort keine Bild-Reels mehr». Die Poster hatten dafür keinen Filter, darum stoppte die Bild-Reel-Quelle (automation/bild_reel_auswahl.py) GANZ, sobald
// Instagram allein durchfiel (GEMESSEN 03.12.: IG n 10/64, 19.2 < 0,7 × 38.3; TikTok 15/85, 244 ≥ 0,7 × 278 = in Ordnung; YouTube nur 6 Posts = offen).
// Gleichzeitig war die CJ-Video-Quelle leer (0 Kandidaten, ready 1) → TikTok 27 h, YouTube 22 h, IG/FB 20 h ohne Post.
//
// WIE: bild_reel_auswahl.py rechnet bei jedem Lauf (stand()) die gesperrten Netze und schreibt dropship/_bild_reel_netze_aus.json:
//   { zeit, lernen_gelesen, aus: ["instagram"], gruende: {instagram: "Bild-Median … < 0.7 × Video-Median …"} }
// «instagram» heisst Instagram UND Facebook (ein Poster plant beide zusammen). Die Poster fragen vor dem Claim `bildReelErlaubt(id, netz)`:
//   · keine «bildreel-»-ID → immer erlaubt (CJ-Video-Reels laufen unverändert)
//   · Netz steht in `aus` → nicht erlaubt (die Zeile bleibt «ready» und geht auf einem erlaubten Netz raus)
//   · FAIL-CLOSED: Stand fehlt, unlesbar, ohne Zeit, älter als 48 h oder Lernstand nicht gelesen → Bild-Reels auf KEINEM Netz.
//
// Nutzung:  import { stand as bildNetzeStand, bildReelErlaubt, istBildReel } from './lib/bild_reel_netze.mjs';
//           const _bn = bildNetzeStand();   const passt = r => … && bildReelErlaubt(id(r), 'tiktok', _bn);
import fs from 'node:fs';

export const STAND_DATEI = new URL('../../dropship/_bild_reel_netze_aus.json', import.meta.url).pathname;
export const MAX_ALTER_H = 48;
export const istBildReel = id => /^bildreel-/.test(id || '');

/** → { ok, grund, aus: Set<string>|null }. ok=false heisst: Bild-Reels auf keinem Netz (fail-closed). */
export function stand(datei = STAND_DATEI, jetzt = Date.now()) {
  let d;
  try { d = JSON.parse(fs.readFileSync(datei, 'utf8')); }
  catch { return { ok: false, grund: 'Netz-Stand fehlt oder ist unlesbar', aus: null }; }
  const t = Date.parse(d && d.zeit);
  if (!isFinite(t)) return { ok: false, grund: 'Netz-Stand ohne Zeit', aus: null };
  const alterH = (jetzt - t) / 3600000;
  if (alterH > MAX_ALTER_H) return { ok: false, grund: `Netz-Stand ${Math.round(alterH)} h alt (Grenze ${MAX_ALTER_H} h)`, aus: null };
  if (!d.lernen_gelesen) return { ok: false, grund: 'Lernstand (social/_lernen.json) nicht gelesen', aus: null };
  return { ok: true, grund: '', aus: new Set(Array.isArray(d.aus) ? d.aus : []) };
}

/** true = die Zeile darf auf diesem Netz gepostet werden. */
export function bildReelErlaubt(id, netz, st = stand()) {
  if (!istBildReel(id)) return true;
  if (!st.ok) return false;
  return !st.aus.has(netz);
}

/** Zählt, wie viele der Zeilen wegen des Filters auf diesem Netz ausgelassen werden (für die Protokollzeile des Posters). */
export function gesperrteZaehlen(zeilen, idVon, netz, st = stand()) {
  let n = 0;
  for (const z of zeilen) { const id = idVon(z); if (istBildReel(id) && !bildReelErlaubt(id, netz, st)) n++; }
  return n;
}
