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

// Regex-Quelltext der CJ-Namens-Liste (Zwilling: erotik_regel.py cj_muster()). «gespreizt»: zwischen je zwei Buchstaben darf EIN Leerzeichen/
// Bindestrich stehen («Masturb Ation»), LINKE Wortgrenze seit Prüfer R2 («Acrylic Lit Organizer» traf «c lit or»), rechts offen; «wort»: Alternativen mit beiden Wortgrenzen, « ?» = Leerzeichen/Bindestrich wahlweise.
export function cjMuster(cj = {}) {
  const teile = [];
  for (const w of cj.gespreizt || []) {
    if (!/^[a-z]+$/.test(w)) throw new Error('cj_name.gespreizt: nur Kleinbuchstaben erlaubt: ' + w);
    teile.push('(?<![a-z0-9])' + w.split('').join('[ -]?'));
  }
  if (cj.wort) teile.push('(?<![a-z0-9])(?:' + cj.wort.split(' ?').join('[ -]?') + ')(?![a-z0-9])');
  return teile.join('|');
}

export function baue(regel = REGEL) {
  const klassen = Object.entries(regel.klassen || {}).map(([name, k]) => ({
    name, muster: new RegExp(k.muster),
    nurMit: k.nur_mit ? new RegExp(k.nur_mit) : null, nicht: k.nicht ? new RegExp(k.nicht) : null,
  }));
  const einzel = (regel.einzel || []).map((e) => ({ titelN: norm(e.titel), tagsAny: new Set((e.tags_any || []).map(norm)), gid: String(e.gid) }));
  const cjm = cjMuster(regel.cj_name || {});
  return { klassen, einzel, cj: cjm ? new RegExp(cjm) : null };
}

const STD = baue();

// Treffer «klasse:wort» bzw. «einzel:<gid>» oder '' — wie Python: Titel + ' | ' + Typ; Tags zählen nur für Einzelurteile.
// gid (nur Bestandsprüfung): ein Einzelurteil trifft auch über die gid des beurteilten Produkts (Tag entfernt/Titel ergänzt).
export function istErotik(titel, typ = '', tags = null, k = STD, gid = null) {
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
    const gz = gid ? String(gid).split('/').pop() : '';
    for (const e of k.einzel) {
      if (gz && gz === e.gid) return 'einzel:' + e.gid;
      if (tn === e.titelN && (!e.tagsAny.size || [...e.tagsAny].some((t) => tg.has(t)))) return 'einzel:' + e.gid;
    }
  }
  return '';
}

// Importer-Tor am ENGLISCHEN CJ-Namen (+ CJ-Kategorie): istErotik ODER die breitere Liste «cj_name» (Treffer «cj_name:wort»). Nur für
// Neuanlagen (Listen-Tor und Anlege-Tor der Importer) — ein verlorener Import kostet nichts; Bestandsprodukte prüft allein istErotik.
export function istErotikCj(name, kategorie = '', k = STD) {
  const g = istErotik(name, kategorie, null, k);
  if (g) return g;
  if (!k.cj) return '';
  const m = k.cj.exec(norm(name) + ' | ' + norm(kategorie));
  return m ? 'cj_name:' + m[0] : '';
}

// 📝 22.12.2026 Textregel (JSON «text_regel», Zwilling: erotik_regel.py ist_erotik_text()): Beschreibung bzw. CJ-Beschreibung. ENG — «offener Schritt»
// höchstens «fenster» Zeichen neben einem Wäschewort, nie bei Formwäsche/Baby/Kinder/Tanz (dropship/importtore-2212/BERICHT.md).
const ENTI = [['&nbsp;', ' '], ['&amp;', '&'], ['&auml;', 'ä'], ['&ouml;', 'ö'], ['&uuml;', 'ü'], ['&Auml;', 'Ä'], ['&Ouml;', 'Ö'], ['&Uuml;', 'Ü'], ['&szlig;', 'ß']];
export function klartext(h) {
  let s = (h === null || h === undefined ? '' : String(h)).replace(/<[^>]*>/g, ' ');
  for (const [a, b] of ENTI) s = s.split(a).join(b);
  return norm(s.replace(/[\u2010-\u2015\u2212]/g, '-').replace(/[ \t\r\n\u00a0\u202f]+/g, ' '));
}
export function istErotikText({ titel = '', typ = '', name = '', text = '' } = {}, regel = REGEL) {
  const r = regel.text_regel;
  if (!r || !text) return '';
  const ware = klartext([titel, typ, name].map((x) => x || '').join(' | ')), t = klartext(text);
  if (r.nicht_ware && new RegExp(r.nicht_ware).test(ware)) return '';
  if (r.nicht_text && new RegExp(r.nicht_text).test(t)) return '';
  const nurMit = r.nur_mit ? new RegExp(r.nur_mit) : null;
  for (const m of t.matchAll(new RegExp(r.muster, 'g'))) {
    if (!nurMit || nurMit.test(t.slice(Math.max(0, m.index - r.fenster), m.index + m[0].length + r.fenster))) return 'text:' + m[0];
  }
  return '';
}
export function textKanarien() { return JSON.parse(readFileSync(new URL('../data/erotik_text_kanarien.json', import.meta.url), 'utf8')).kanarien; }
export function textKanarienFehler(regel = REGEL) {
  return textKanarien().filter((k) => Boolean(istErotikText({ titel: k.t, typ: k.typ, name: k.n, text: k.x }, regel)) !== k.soll);
}

// Importer-Tor: deutscher Titel (+ Typ, Tags) ODER englischer CJ-Name (+ CJ-Kategorie) ODER Textregel (text = Shop-Text, cjText = CJ-Beschreibung). '' = darf angelegt werden.
export function erotikTor({ titel = '', typ = '', tags = [], cjName = '', cjKategorie = '', text = '', cjText = '' } = {}) {
  const de = titel ? istErotik(titel, typ, tags) : '';
  if (de) return de;
  const en = (cjName || cjKategorie) ? istErotikCj(cjName, cjKategorie) : '';
  if (en) return en;
  return istErotikText({ titel, typ, name: cjName, text }) || istErotikText({ titel, typ, name: cjName, text: cjText });
}

let _kan = null;
export function kanarien() {
  if (!_kan) _kan = JSON.parse(readFileSync(KANARIEN_URL, 'utf8')).kanarien.map((x) => [x.t, x.typ || '', x.tags || [], !!x.soll, x.q || '', x.f || '', x.mit_gid || null]);
  return _kan;
}

// Treffer-Zeichenkette eines Kanarienvogels mit der Funktion, die er bewacht (f «cj» = istErotikCj, sonst istErotik, gid nur bei mit_gid).
export function kanarieWert([t, ty, tg, , , f, gid], k = STD) {
  return f === 'cj' ? istErotikCj(t, ty, k) : istErotik(t, ty, tg, k, gid);
}

export function kanarienFehler(k = STD) {
  return kanarien().filter((x) => Boolean(kanarieWert(x, k)) !== x[3]);
}

export default istErotik;
