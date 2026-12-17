// ⌚ 17.12.2026 — Uhr oder Uhrenarmband? (dropship/UHREN-ARMBAND-1712.md)
// CJ-Uhren kamen als «Wasserdichtes Herrenarmband», «Holz-Quartz-Armband», «Mechanischer Automatikarmband» in den Shop
// (Groq übersetzt die Uhr mit ihrem Band) — wer «Uhr» sucht, findet sie nicht, Google Shopping liest «Armband».
// CJ-Uhrenarmbänder aus den Uhren-Kategorien hiessen «Silikon-Armband» und trugen den Gruppen-Tag uhren.
// EINE Regel: data/uhren_titel_regel.json = automation/uhren_titel_armband.py (Bestand + Wächter UHREN-TITEL).
// Eingehängt in cj_copy_prompt.mjs fallenSicher (Titel, alle drei CJ-Importer) und in cj_category_fill/cj_trending_import (Tags).
import fs from 'node:fs';

export const REGEL = JSON.parse(fs.readFileSync(new URL('../data/uhren_titel_regel.json', import.meta.url), 'utf8'));
const re = (s) => new RegExp(s, 'i');
const UHR = re(REGEL.uhr_wort), ZUB = re(REGEL.zubehoer), GERAET = re(REGEL.geraet_zubehoer), TRACKER = re(REGEL.tracker);
const CJ_SMART = re(REGEL.cj_smart), CJ_UHR_ENDE = re(REGEL.cj_uhr_ende), CJ_UHR = re(REGEL.cj_uhr);
const CJ_ZUB = new RegExp(REGEL.cj_zubehoer, 'gi'), CJ_BAND = new RegExp(REGEL.cj_band, 'gi'), CJ_ZUB_SCHWACH = re(REGEL.cj_zubehoer_schwach);
const MATERIAL = new RegExp('^(?:' + REGEL.material + ')-?$', 'i');
const ARMBAND_WORT = /(?<![\wäöüÄÖÜß-])([\wäöüÄÖÜß-]*?)([Aa]rmband)(?![\wäöüß])/;
const ADJ = /^[A-Za-zäöüÄÖÜ]?[a-zäöü-]*(lich|ig|isch|al|iv|ell|dicht|fest|bar|los|haft|sam|ant|ent|är|ert|chen|eich|ark|arz|eiss|ld|en|rn|ot|ün|au|aun|eu|ein|oss|cht)(es|er)$/;

// Rest 17.12. (Regel «_kopf»): Zubehör-/Raumuhr-Wort im Kopf gewinnt über das Uhr-Wort (= klasse_kopf in Python).
const KOPF_TRENNER = re(REGEL.kopf_trenner), RAUMUHR = new RegExp(REGEL.raumuhr, 'gi'), KOPF_ZUB = new RegExp(REGEL.kopf_zubehoer, 'gi');
const UHR_G = new RegExp(REGEL.uhr_wort, 'gi'), UHR_SET = re(REGEL.uhr_set), KOPF_GERAET_BAND = re(REGEL.kopf_geraet_band);
const CJ_FUER = re(REGEL.cj_fuer), MESSWORT = re(REGEL.messwort);
const alle = (rx, s) => [...s.matchAll(rx)];

export const titelErlaubt = (t = '') => !MESSWORT.test(String(t || ''));

export function kopf(t = '') {
  const m = String(t).match(KOPF_TRENNER);
  return m ? t.slice(0, m.index) : t;
}

export function klasseKopf(t = '') {
  if (UHR_SET.test(t)) return null;
  const k = kopf(t);
  const u = alle(UHR_G, k), r = alle(RAUMUHR, k);
  const ende = (m) => m.index + m[0].length;
  if (r.length && (!u.length || ende(r.at(-1)) >= ende(u.at(-1)))) return 'raumuhr';
  const z = alle(KOPF_ZUB, k);
  if (!z.length) return null;
  if (!u.length) return UHR.test(t) ? 'zubehoer' : null;
  const lu = u.at(-1), lz = z.at(-1);
  if (lz.index < lu.index) return null;
  if (!k.slice(lu.index, lz.index).includes(' ')) return 'zubehoer';
  if (lu[0].toLowerCase() === 'watch') {
    const wort = (k.slice(0, ende(lz)).match(/[\wäöüÄÖÜß-]*$/)[0]) + (k.slice(ende(lz)).match(/^[\wäöüÄÖÜß-]*/)[0]);
    if (KOPF_GERAET_BAND.test(wort)) return null;
    return 'zubehoer';
  }
  return null;
}

export function klasseTitel(t = '') {
  if (ZUB.test(t) || GERAET.test(t)) return 'zubehoer';
  if (TRACKER.test(t) && !UHR_SET.test(t)) return 'tracker';
  const k = klasseKopf(t);
  if (k) return k;
  if (UHR.test(t)) return 'uhr';
  return 'ohne';
}

const positionen = (rx, s) => [...s.matchAll(rx)].map(m => m.index);

export function cjArt(name = '') {
  let n = String(name || '').trim();
  if (!n) return null;
  let zub = positionen(CJ_ZUB, n), band = positionen(CJ_BAND, n);
  const sm = positionen(new RegExp(REGEL.cj_smart, 'gi'), n);
  if (sm.length) {
    const f = n.match(CJ_FUER);
    // «Strap For Smart Watch»: Smart-Wort nur hinter «for …», davor Band/Zubehör → kein Gerät (= cj_art in Python)
    if (!(f && Math.min(...sm) > f.index && [...zub, ...band].some(x => x < f.index))) return 'smart';
    n = n.slice(0, f.index).trim();
    band = band.filter(x => x < f.index); zub = zub.filter(x => x < f.index);
  }
  if (zub.length && (!band.length || Math.max(...zub) > Math.max(...band))) return 'zubehoer';
  if (band.length && !CJ_UHR_ENDE.test(n)) return 'band';
  if (zub.length || CJ_ZUB_SCHWACH.test(n)) return 'zubehoer';
  if (CJ_UHR.test(n)) return 'uhr';
  return null;
}

function adjektivFeminin(vorne) {
  const w = vorne.split(' ');
  let i = w.length - 1;
  if (i >= 0 && w[i] === '') i--;
  while (i >= 0 && ADJ.test(w[i])) { w[i] = w[i].slice(0, -1); i--; }
  return w.join(' ');
}

// Rückfall nur, wenn der Titel KEIN Uhr-Wort trägt und CJ eindeutig «Uhr» bzw. «Band» sagt (= titel_aus_cj in Python).
export function titelAusCj(titel = '', name = '') {
  const t = String(titel || '');
  const art = cjArt(name);
  if ((art !== 'uhr' && art !== 'band') || UHR.test(t) || TRACKER.test(t)) return t;
  const m = t.match(ARMBAND_WORT);
  if (art === 'band') {
    if (!m) return t;
    const pre = m[1];
    const neu = !pre ? 'Uhrenarmband' : (pre.endsWith('-') ? pre + 'Uhrenarmband' : pre + '-Uhrenarmband');
    return t.slice(0, m.index) + neu + t.slice(m.index + m[0].length);
  }
  if (!m) return t + ' – Armbanduhr';
  const pre = m[1];
  let neu;
  if (!pre) neu = 'Armbanduhr';
  else if (MATERIAL.test(pre)) neu = 'Uhr mit ' + pre + (pre.endsWith('-') ? 'A' : 'a') + 'rmband';
  else neu = pre + (pre.endsWith('-') ? 'Uhr' : 'uhr');
  return adjektivFeminin(t.slice(0, m.index)) + neu + t.slice(m.index + m[0].length);
}

// Tags beim Anlegen: Uhrenarmband/-zubehör aus einer CJ-Uhrenkategorie verliert den Gruppen-Tag uhren,
// ein Band bekommt den Tag der Kollektion «Uhrenarmbänder & Smartwatch-Armbänder» (sort-uhrenarmbaender-smartwatch).
export function uhrenTags(name, tags = [], titel = '') {
  const art = cjArt(name);
  const k = klasseTitel(titel);
  if (!tags.includes('uhren')) return tags;
  if (art === 'band' || (art === null && k === 'zubehoer' && /band/i.test(titel))) {
    const t = tags.filter(x => !REGEL.band_tags_weg.includes(x));
    for (const x of REGEL.band_tags_neu) if (!t.includes(x)) t.push(x);
    return t;
  }
  if (art === 'zubehoer' || (k === 'zubehoer' && art !== 'uhr')) return tags.filter(x => x !== 'uhren');
  if (k === 'raumuhr' && art !== 'uhr') return tags.filter(x => x !== 'uhren' && x !== 'kategorie-uhr');  // Rest 17.12.: Wand-/Tischuhr, Wecker
  return tags;
}
