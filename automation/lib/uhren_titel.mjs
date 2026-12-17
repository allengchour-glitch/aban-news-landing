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

export function klasseTitel(t = '') {
  if (ZUB.test(t) || GERAET.test(t)) return 'zubehoer';
  if (TRACKER.test(t)) return 'tracker';
  if (UHR.test(t)) return 'uhr';
  return 'ohne';
}

const positionen = (rx, s) => [...s.matchAll(rx)].map(m => m.index);

export function cjArt(name = '') {
  const n = String(name || '').trim();
  if (!n) return null;
  if (CJ_SMART.test(n)) return 'smart';
  const zub = positionen(CJ_ZUB, n), band = positionen(CJ_BAND, n);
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
  return tags;
}
