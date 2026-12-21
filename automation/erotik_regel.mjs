// erotik_regel.mjs — Importer-Zwilling von automation/erotik_regel.py:ist_erotik() (21.12.2026, dropship/EROTIK-TOR-2112.md).
// Anlass: 13 AKTIVE Erotik-Artikel (Bondage-Timer, Bondage-Harness, Penispumpe, Potenzöle, Latex-Fetischhauben …) — KEIN CJ-Importer hatte
// ein Anlege-Tor gegen die Klasse (nur Teil-Sperren auf dem englischen Namen: trending «sex|adult|vibrat», zwei Gruppen «adult»).
// Regel + Kanarien EINMAL in data/erotik_regel.json + data/erotik_kanarien.json; Gleichlauf py=js: erotik_gleichlauf_test.mjs.
// Folge im Importer: Erwachsenen-Ware wird NICHT angelegt (Log «erotik-tor» mit CJ-pid, Ledger-Eintrag) — geprüft werden der deutsche
// Titel (+ Typ, Tags) UND der englische CJ-Name (+ CJ-Kategorie), weil Groq neutral übersetzt («Latex Mundstück», Journal 22.09.).
// Fehlt die Regeldatei, startet der Importer nicht (fail-closed, wie rauchzubehoer.mjs).
import { readFileSync } from 'node:fs';

export const REGEL = JSON.parse(readFileSync(new URL('../data/erotik_regel.json', import.meta.url), 'utf8'));
const KANARIEN_URL = new URL('../data/erotik_kanarien.json', import.meta.url);

// Klein, ß→ss, ä→ae, ö→oe, ü→ue — sonst nichts (Zwilling: erotik_regel.py norm()).
export function norm(s) {
  return (s === null || s === undefined ? '' : String(s)).toLowerCase()
    .replace(/ß/g, 'ss').replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue');
}

function tagSet(tags) {
  if (tags === null || tags === undefined) return new Set();
  const a = typeof tags === 'string' ? tags.split(',') : Array.from(tags);
  return new Set(a.filter((t) => t !== null && t !== undefined).map((t) => norm(t).trim()));
}

export function baue(regel = REGEL) {
  const klassen = Object.entries(regel.klassen || {}).map(([name, k]) => ({
    name, muster: new RegExp(k.muster),
    nurMit: k.nur_mit ? new RegExp(k.nur_mit) : null, nicht: k.nicht ? new RegExp(k.nicht) : null,
  }));
  const einzel = (regel.einzel || []).map((e) => ({ titelN: norm(e.titel), tagsAny: new Set((e.tags_any || []).map(norm)), gid: String(e.gid) }));
  return { klassen, einzel };
}

const STD = baue();

// Treffer «klasse:wort» bzw. «einzel:<gid>» oder '' — wie Python: Titel + ' | ' + Typ; Tags zählen nur für Einzelurteile.
export function istErotik(titel, typ = '', tags = null, k = STD) {
  const tn = norm(titel), yn = norm(typ), text = tn + ' | ' + yn;
  for (const c of k.klassen) {
    const m = c.muster.exec(text);
    if (!m) continue;
    if (c.nurMit && !c.nurMit.test(text)) continue;
    if (c.nicht && c.nicht.test(text)) continue;
    return c.name + ':' + m[0];
  }
  if (k.einzel.length) {
    const tg = tagSet(tags);
    for (const e of k.einzel) {
      if (tn === e.titelN && (!e.tagsAny.size || [...e.tagsAny].some((t) => tg.has(t)))) return 'einzel:' + e.gid;
    }
  }
  return '';
}

// Importer-Tor: deutscher Titel (+ Typ, Tags) ODER englischer CJ-Name (+ CJ-Kategorie). '' = darf angelegt werden.
export function erotikTor({ titel = '', typ = '', tags = [], cjName = '', cjKategorie = '' } = {}) {
  const de = titel ? istErotik(titel, typ, tags) : '';
  if (de) return de;
  return (cjName || cjKategorie) ? istErotik(cjName, cjKategorie) : '';
}

let _kan = null;
export function kanarien() {
  if (!_kan) _kan = JSON.parse(readFileSync(KANARIEN_URL, 'utf8')).kanarien.map((x) => [x.t, x.typ || '', x.tags || [], !!x.soll, x.q || '']);
  return _kan;
}

export function kanarienFehler(k = STD) {
  return kanarien().filter(([t, ty, tg, soll]) => Boolean(istErotik(t, ty, tg, k)) !== soll);
}

export default istErotik;
