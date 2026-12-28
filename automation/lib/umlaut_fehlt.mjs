// umlaut_fehlt.mjs — fehlende Umlaute in KI-Texten vor dem Anlegen berichtigen (28.12.2026). «fur», «verfugbar», «Lackoberflache», «verschiedenen Grossen», «Das kompaktes Design».
// Dieselbe Regel (data/umlaut_fehlt_regel.json) nutzt der Tageswächter umlaut_fehlt_heilen.py für den Bestand; Gleichlauf prüft umlaut_fehlt_test.mjs.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HIER = path.dirname(fileURLToPath(import.meta.url));
const R = JSON.parse(fs.readFileSync(path.join(HIER, '..', 'data', 'umlaut_fehlt_regel.json'), 'utf8'));
const WORT = /(?<![A-Za-zÄÖÜäöüß0-9/@#_.])[A-Za-zÄÖÜäöüß]{3,}(?![A-Za-zÄÖÜäöüß0-9@_]|\.[a-z])/g;
const FUR_NACH = new RegExp('(?:^|[^A-Za-z])(?:' + R.fur_nicht_nach + ')[\\s-]+$', 'i');
const FUR_VOR = new RegExp('^[\\s-]+(?:' + R.fur_nicht_vor + ')(?![a-zäöü])', 'i');
const ers = e => e.replace(/\{(\d)\}/g, (_, n) => '$' + n);
const MUSTER = R.muster.map(([m, e]) => [new RegExp(m, 'g'), ers(e)]);
const STAEMME = R.staemme.map(([m, e]) => [new RegExp(m, 'g'), ers(e)]);
const hat = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
function ersatz(w, s, a, b, weit) {
  if (hat(R.sicher, w)) {
    if (w.toLowerCase() === 'fur' && (FUR_NACH.test(s.slice(Math.max(0, a - 24), a)) || FUR_VOR.test(s.slice(b, b + 20)))) return null;
    return R.sicher[w];
  }
  if (!weit) return null;
  if (hat(R.weit, w)) return R.weit[w];
  let n = w;
  for (const [rx, e] of STAEMME) n = n.replace(rx, e);
  return n !== w ? n : null;
}
const teile = h => String(h ?? '').split(/(<[^>]*>)/);
const treffer = s => [...s.matchAll(WORT)].some(m => hat(R.sicher, m[0]) && ersatz(m[0], s, m.index, m.index + m[0].length, false));
function knoten(s, weit, liste) {
  let n = s.replace(WORT, (w, pos) => { const e = ersatz(w, s, pos, pos + w.length, weit); if (e) { liste.push(`${w}→${e}`); return e; } return w; });
  for (const [rx, e] of MUSTER) { const v = n.replace(rx, e); if (v !== n) { liste.push(rx.source.slice(0, 24)); n = v; } }
  return n;
}
/** o = {title, html, …} → dasselbe Objekt mit berichtigtem title/html; o.umlaut = Liste der Ersetzungen (nur wenn etwas geändert wurde). */
export function umlautSicher(o) {
  if (!o || typeof o !== 'object') return o;
  const felder = ['title', 'html'].filter(k => typeof o[k] === 'string');
  const vor = Object.fromEntries(felder.map(k => [k, o[k].normalize('NFC')]));
  const weit = felder.some(k => teile(vor[k]).some(t => !t.startsWith('<') && treffer(t)));
  const liste = felder.some(k => vor[k] !== o[k]) ? ['NFC'] : [];
  for (const k of felder) o[k] = teile(vor[k]).map(t => t.startsWith('<') ? t : knoten(t, weit, liste)).join('');
  if (liste.length) o.umlaut = liste;
  return o;
}
