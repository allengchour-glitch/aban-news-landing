// fuellung.mjs — «Daunenjacke» verspricht Daunen, «Baumwollmantel» Baumwolle. Beides stand über Jacken mit Kunstfaser-Watte (29.12.2026).
//
// ANLASS: Beim Lieferanten heisst 棉服/棉衣 «wattierte Jacke» (englisch «cotton-padded jacket», «cotton coat») und 羽绒棉 / «down cotton» Daunen-IMITAT. Die Text-KI
// übersetzte wörtlich: «Kurze Daunenjacke», «aus Daunen und Baumwolle», «Kapuzenjacke aus Baumwolle» — bei 100 % Polyester. Gemessen: 127 Artikel mit «Daune», 102 mit «Baumwoll…jacke».
// REGEL: Echte Daune nur, wenn der Lieferant Ente oder Gans nennt (鸭绒, 鹅绒, duck/goose down) oder 羽绒服 ohne 棉. Sonst wird aus «Daunenjacke»/«Baumwolljacke» eine «Winterjacke»
// und aus «Daunen und Baumwolle» «Watte». «Baumwolle» bleibt, wenn der Lieferant den STOFF so nennt.
const TIER = /(?<!仿)(?:鸭绒|鹅绒|鸭毛|鹅毛)|(?<!imitation |faux |artificial |synthetic )\b(?:duck|goose)[\s-]*(?:down|feathers?)\b|\bwhite\s+duck\b/i;
const WATTE = /羽绒棉|仿羽绒|羽丝绒|丝[绵棉]|棉[服衣袄]|棉马[夹甲]|棉外套|棉大衣|太空棉|杜邦棉|\bdown[\s-]*(?:cotton|velvet|like|alternative|and\s+(?:cotton|polyester))\b|\b(?:imitation|faux|alternative|artificial|synthetic)[\s-]*down\b|\b(?:cotton[\s-]*(?:padded|filled)|padded[\s-]*cotton|cotton[\s-]*(?:coat|jacket|clothes|clothing|vest|parka)|silk[\s-]*cotton|pp[\s-]*cotton)\b/i;
const DAUNE = /(?<!仿)羽绒(?!棉)|\bdown[\s-](?:jacket|coat|vest|parka|pillow|filled|fill)\b|\bfill(?:er|ing)[^:]{0,12}:\s*down\b/i;
const STOFF = /(?:fabric(?:\s+name|\s+composition)?|shell|lining|material)\s*:\s*(?:\d+\s*%?\s*)?(?:pure\s+|100%\s*)?cotton\b(?![\s-]*(?:padd|fill|coat|jacket))|(?:全|纯)棉|\b100\s*%\s*cotton\b|\bcotton\s+(?:denim|canvas|corduroy|linen|twill)\b/i;
const TEIL = 'jacken?|mantel|mäntel|mänteln|westen?|parkas?|anoraks?|overalls?|shortjacken?|kapuzenjacken?|kapuzenmantel';
const FUELL = '(?:daunen|baumwoll(?:e|en)?|polster|gefüllte[rns]?|gefütterte[rns]?|padded|watte)';
const KLEID = new RegExp(`(?<![\\p{L}])(winter-?)?(?:daunen|baumwoll)(?:e|en)?(?:[-‑]? ?(?:und |& ?)?${FUELL})*[-‑ ]?(${TEIL})(s|n)?(?![\\p{L}])`, 'giu');
const gross = (neu, alt) => (/^\p{Lu}/u.test(alt) ? neu[0].toUpperCase() + neu.slice(1) : neu);

/** 'daune' | 'watte' | 'unklar' aus dem Lieferantentext (englischer + chinesischer Name, Beschreibung, Material) */
export function fuellungStand(text) {
  const t = String(text || '').replace(/<[^>]+>/g, ' ');
  if (TIER.test(t)) return 'daune';
  if (WATTE.test(t)) return 'watte';
  return DAUNE.test(t) ? 'daune' : 'unklar';
}
/** true, wenn der Lieferant den Stoff (nicht die Wattierung) Baumwolle nennt */
export const stoffBaumwolle = text => STOFF.test(String(text || '').replace(/<[^>]+>/g, ' '));
/** true, wenn der Kundentext Daunen verspricht («Kunstdaunen», «Daunenimitat» versprechen keine) */
export const nenntDaunen = text => /(?<![\p{L}])(?:gänse|enten)?daune/iu.test(String(text || '').replace(/keine[nr]?\s+daunen|(?<![\p{L}])daunen-?(?:imitat|ähnlich|alternativ|optik|ersatz)\p{L}*/giu, ''));

/** Kundentext richtigstellen. baumwolle=true: das Wort Baumwolle bleibt (Stoff ist belegt), nur «Daunen» fällt. */
export function fuellungRichtig(text, { baumwolle = false } = {}) {
  if (!text) return text;
  let t = String(text)
    .replace(KLEID, (m, w, teil, e = '') => (baumwolle && !/daunen/i.test(m) ? m : gross('winter' + teil.toLowerCase() + (e || ''), m)))
    // 29.12.2026: Die Text-KI liess das englische Wort stehen («mit Down‑Cotton gefüllt», «Füllmaterial aus Polyester‑Cotton»)
    .replace(/(?<![\p{L}])(?:Down|Daunen)[\s‐‑–-]*(?:Cotton|Velvet)(?:[\s‐‑–-]*(füllung|futter|fütterung|polsterung|wattierung))?(?![\p{L}])/giu, (m, a = '') => ('Watte' + a.toLowerCase()).replace('Wattewattierung', 'Wattierung'))
    .replace(/((?:Füllmaterial|Füllung|Futter|Fütterung)\s+(?:aus|mit)\s+|(?:gefüllt|gefüttert|wattiert)\s+mit\s+)(?:Polyester|PP|Silk|Space)[\s‐‑–-]*Cotton(?![\p{L}])/giu, '$1Polyesterwatte')
    .replace(/(?:Daunen|Down)(?:-|‑)?\s*(?:und|&|\/)?\s*(?:-|‑)?\s*(?:Baumwoll|Polyester)[-‑ ]?(?:misch)?(füllung|futter|fütterung|wattierung)/giu, (m, a) => 'Watte' + a.toLowerCase())
    .replace(/Daunen(?:-|‑)?\s*(?:und|&|\/)?\s*(?:-|‑)?\s*(?:Baumwoll|Polyester)[-‑ ]?(?:mischung|gemisch)/giu, 'Watte')
    .replace(/Daunen\s*(?:und|&|\/|-|‑)?\s*(?:weicher\s+)?Baumwolle/giu, 'Watte').replace(/Baumwolle\s*(?:und|&|\/)\s*Daunen/giu, 'Watte')
    .replace(/(?<![\p{L}-])(?:enten|gänse)?daunen(?:-|‑)?(füllung|futter|fütterung|polster|polsterung|wattierung)/giu, (m, a) => gross('watte' + a.toLowerCase(), m).replace(/Wattewattierung/, 'Wattierung'))
    .replace(/(?<![\p{L}-])(?<!\b(?:keine|ohne|nicht mit)\s)(?:weissen?\s+)?(?:enten|gänse)?daunen(?![\p{L}-])/giu, 'Watte');
  if (!baumwolle) t = t
    .replace(/(?<![\p{L}-])baumwoll(?:-|‑)?(füllung|futter|fütterung|polster|polsterung|wattierung)/giu, (m, a) => gross('watte' + a.toLowerCase(), m).replace(/Wattewattierung/, 'Wattierung'))
    .replace(/besteht\s+(?:zu\s+\d+\s*%\s+)?aus\s+(?:\p{Ll}+er\s+)?Baumwolle(?![\p{L}-])/gu, 'hat eine Wattefüllung')
    .replace(/(?<!Stoff )(?<!\d %? )aus\s+(?:\p{Ll}+er\s+)?Baumwolle(?![\p{L}-])/gu, 'mit Wattefüllung');
  t = t.replace(/(?<!(?:besteh(?:t|end|en)|[Ff]üllung|[Ff]ütterung|[Ff]utter|[Ff]üllstoff|[Mm]ischung|[Ww]attierung|gefüllt|gefertigt)\s)aus Watte(?![\p{L}-])/gu, 'mit Wattefüllung');
  t = t.replace(/(mit \p{Lu}\p{Ll}+) mit Wattefüllung/gu, '$1 und Wattefüllung').replace(/mit Wattefüllung mit (?=\p{Lu})/gu, 'mit Wattefüllung und ').replace(/^(Wattierte\p{Ll}* .*?) mit Watte(?:füllung)?$/u, '$1');
  return t.replace(/\b(Winter)-?\s*(?=Winter(?:jacke|mantel|weste|parka))/g, '');
}

/** Tor für die Importer: null = nichts zu tun, sonst {titel, html, stand} mit richtiggestellten Wörtern. Nur Kleidung; Kissen und Plüsch bleiben für die Handprüfung. */
export function fuellungTor({ titel, html, quelle }) {
  const stand = fuellungStand(quelle);
  if (stand !== 'watte' || !new RegExp(TEIL, 'iu').test(titel || '')) return null;
  const baumwolle = stoffBaumwolle(quelle), t = fuellungRichtig(titel, { baumwolle }), h = fuellungRichtig(html, { baumwolle });
  return t === titel && h === html ? null : { titel: t, html: h, stand };
}

// 29.12.2026: «PP-Baumwolle» (PP棉, «PP cotton») ist die Handelsbezeichnung für Polypropylen-/Polyesterwatte. 402 Artikel (Kissen, Plüschtiere, Hundebetten) schrieben es wörtlich ab und klangen nach Baumwolle.
// Genus bleibt: «aus weicher PP-Baumwolle» → «aus weicher Kunstfaserwatte», «PP-Baumwollkern» → «Kunstfaserkern». EINE Regel für Import (kunstfaserWort) und Bestand (watte_wort_wache.py ruft kunstfaserStellen).
const LUECKE = '[\\s\\u00a0\\u202f\\u2010-\\u2013-]';
const TEILWORT = 'kissenfüllung(?:en)?|füllung(?:en)?|füllmaterial|füllkissen|kissen(?:kern|inlett|einlage)?|innenkissen|kern|inlett|einlage|vlies|material|futter|fütterung|polsterung|watte|fasern?';
const PPB = new RegExp(`(?<![\\p{L}\\d])(?:(?:\\d{1,2}D|Export)${LUECKE}+)*PP${LUECKE}*(?:(baumwoll)(\\p{Ll}*)|cotton)(?:${LUECKE}+(${TEILWORT})(?![\\p{L}]))?(-(?=\\s))?`, 'giu');
const NACHBAR = [[/(?<![\p{L}-])Baumwoll-?(füllung(?:en)?)(?!\p{L})/giu, (m, a) => 'Kunstfaser' + a.toLowerCase()],
  [/(?<=(?:gefüllt|Füllung)\s(?:mit|aus)\s(?:\p{Ll}+er\s)?)Baumwolle(?![\p{L}-])/giu, () => 'Kunstfaserwatte'], [/(?<=\bmit\s(?:\p{Ll}+er\s)?)Baumwolle(?=\sgefüllt)/giu, () => 'Kunstfaserwatte']];
function ppErsatz(m, stamm, ende, zusatz, strich) {
  let w = String(ende || '').toLowerCase().replace(/^en?(?=$|f|k|v|m|i|w|p)/, '') || String(zusatz || '').toLowerCase();
  w = w.replace(/^(?:kissen|plüsch)(?=füllung)/, '').replace(/^futterung/, 'fütterung').replace(/^faser(n?)$/, '$1');
  if (w) return 'Kunstfaser' + w + (strich || '');
  return strich ? 'Kunstfaser-' : /fasern?$/i.test(`${ende || ''}${zusatz || ''}`) ? 'Kunstfaser' : 'Kunstfaserwatte';
}
// 30.12.2026: «牛筋底» / «beef tendon sole» ist eine Sohle aus Gummi (TPR), keine Sehne. 94 Schuhtexte versprachen eine «Sohle aus Rindersehnen». Gilt nur, wo der Text von Schuhen spricht (Kaustangen für Hunde sind echte Sehnen).
const SCHUH = /sohle|schuh|sandal|stiefel|pantolette|pumps|slipper|loafer|ballerina|sneaker/i, RIND = `(?:Rinder|Kuh|Ochsen|Beef)${LUECKE}*`;
const SEHNE = [[new RegExp(`(?<!\\p{L})(?:${RIND})?(?:Sehnen?|Tendons?)${LUECKE}*Sohle(n?)(?!\\p{L})`, 'giu'), (m, n) => 'Gummisohle' + n],
  [/(?<=\p{Ll}{3})er\s(?:Rinder|Kuh|Ochsen)sehne(?!\p{L})/gu, () => 'em Gummi'],
  [new RegExp(`(?<!\\p{L})(?:${RIND}(?:Sehnen?|Tendons?)(?:${LUECKE}*(?:material|imitat|optik|gummi))?|Sehnen-?material)(?!\\p{L})`, 'giu'), () => 'Gummi']];
// 31.12.2026: wörtlich übersetzte Modewörter aus den Lieferantennamen (rund 250 Artikel, jede Fundstelle gelesen). 荷叶边 «lotus leaf edge» = Rüschen, 灯笼袖 «lantern sleeve» = Ballonärmel,
// 娃娃领 «doll collar» = Bubikragen, 金丝绒 «gold velvet» = Samt (nicht goldfarben), 鱼尾 «fish tail» = Meerjungfrau-Schnitt, 一字扣 «one-word buckle» = Riemen mit Schnalle, 一字批 = Schlitz-Schraubendreher,
// 七分袖 / 九分裤 / 五分裤 = Dreiviertelärmel / 7/8-Hose / Knielänge, 藕粉 «lotus root» = Altrosa, 肉粉 = Nude-Rosa. Echte Lotusblätter (Schale, Kissen) und echte Fischschwänze (Pinsel, Kette) bleiben.
const S = '[\\u2010-\\u2013-]?', LB = `(?<!\\p{L})Lotus(?:blatt|blätter)?${S}`, klein = x => String(x || '').toLowerCase();
const MODE = [
  [new RegExp(`(?<!\\p{L})Lotus(?:blatt|blätter)${S}(?=Rüschen)`, 'gu'), () => ''],
  [new RegExp(`${LB}(saum|kragen|volant|besatz|ärmeln?)(?!\\p{Ll})`, 'giu'), (m, w) => 'Rüschen' + klein(w)],
  [new RegExp(`(?<!\\p{L})Laternen${S}(ärmeln?)(?!\\p{L})`, 'giu'), (m, w) => 'Ballon' + klein(w)],
  [new RegExp(`(?<!\\p{L})Puppen${S}(kragen)(?!\\p{L})`, 'giu'), (m, w) => 'Bubi' + klein(w)],
  [new RegExp(`(?<!\\p{L})Gold${S}(?:Samt|Velours)(?!\\p{Ll})`, 'giu'), () => 'Samt'],
  [new RegExp(`(?<!\\p{L})Fischschwanz${S}(strickkleid|kleid|rock)(e[sn]?|s)?(?!\\p{L})`, 'giu'), (m, w, e) => 'Meerjungfrau-' + w[0].toUpperCase() + klein(w.slice(1)) + (e || '')],
  [new RegExp(`(?<!\\p{L})Fischschwanz${S}(?:saum|umfang)(?!\\p{L})`, 'giu'), () => 'Glockensaum'],
  [/(?<!\p{L})(?:Ein|1)[\u2010-\u2013 -]Wort[\u2010-\u2013 -](?:Schnallen)?verschluss(es)?(?!\p{L})/giu, (m, e) => 'Schnallenverschluss' + (e || '')],
  [/(?<!\p{L})(?:Ein|1)[\u2010-\u2013 -]Wort[\u2010-\u2013 -]Schnallenriemen(?!\p{L})/giu, () => 'Schnallenriemen'],
  [/(?<!\p{L})(?:Ein|1)[\u2010-\u2013 -]Wort[\u2010-\u2013 -]Schnalle(?!\p{L})/giu, () => 'Riemenschnalle'],
  [/(?<!\p{L})(?:Ein|1)[\u2010-\u2013 -]Wort[\u2010-\u2013 -]Riemen(?!\p{L})/giu, () => 'Querriemen'],
  [/(?<!\p{L})(?:Ein|1)[\u2010-\u2013 -]Wort[\u2010-\u2013 -]Buckle(?!\p{L})/giu, () => 'Riemen mit Schnalle'],
  [/(?<!\p{L})(?:Ein|1)[\u2010-\u2013 -]Wort-(?=,| und (?:Kreuz|Y|Torx))/giu, () => 'Schlitz-'],
  [/(?<!\p{L})(?:Sieben|7)[\u2010-\u2013 -]?Punkte?[\u2010-\u2013 -]?ärmel(n)?(?!\p{L})/giu, (m, e) => 'Dreiviertelärmel' + (e || '')],
  [/(?<!\p{L})(?:Neun|9)[\u2010-\u2013 -]?Punkte?[\u2010-\u2013 -]?(hosen?|ärmellänge|ärmeln?|länge)(?!\p{L})/giu, (m, w) => '7/8-' + w[0].toUpperCase() + klein(w.slice(1))],
  [/(?<!\p{L})Neuntel[\u2010-\u2013-]?(hosen?|ärmeln?|länge)(?!\p{L})/giu, (m, w) => '7/8-' + w[0].toUpperCase() + klein(w.slice(1))],
  [/(?<!\p{L})im (?:Fünf|5)[\u2010-\u2013 -]?Punkt[\u2010-\u2013 -]?Stil(?!\p{L})/giu, () => 'in Knielänge'],
  [/(?<!\p{L})(?:Fünf|5)[\u2010-\u2013 -]?Punkt[\u2010-\u2013 -]?lang(?!\p{L})/giu, () => 'knielang'],
  [/(?<!\p{L})(?:Fünf|5)[\u2010-\u2013 -]?Punkt[\u2010-\u2013 -]?(?:hosen)?länge(?!\p{L})/giu, () => 'Knielänge'],
  [/(?<!\p{L})(?:Fünf|5)[\u2010-\u2013 -]?Punkt[\u2010-\u2013 -]?hose(?!\p{L})/giu, () => 'Hose in Knielänge'],
  [/(?<!\p{L})(?:Fünf|5)[\u2010-\u2013 -]?Punkt[\u2010-\u2013 -]?ärmeln(?!\p{L})/giu, () => 'halblangen Ärmeln'],
  [new RegExp(`(?<!\\p{L})(?<!(?:für|von|mit|aus)\\s)(?:Duftendes\\s)?Lotuswurzel${S}beige(?!\\p{L})`, 'giu'), () => 'Rosabeige'],
  [new RegExp(`(?<!\\p{L})(?<!(?:für|von|aus)\\s)(?:Duftendes\\s)?Lotuswurzel(?:${S}(?:rosa|pulver|puder|stärke|congee|farben?|farbton))?(?![\\p{L}\\u2010-\\u2013-])`, 'giu'), () => 'Altrosa'],
  // 31.12.2026: 皮粉/皮红 = Altrosa (nicht Leder), 紫羊绒 = Taupe (kein Kaschmir, kein Lila), «XINGX» = Rohkürzel des Lieferanten für Sterne
  [/(?<!\p{L})(?<!(?:aus|in|mit|und|echtem|echtes|veganem|weichem)\s)Leder[ \u2010-\u2013-]?(?:rosa|pink|rot)(?!\p{L})/giu, () => 'Altrosa'],
  [/(?<!\p{L})Hautrot(?!\p{L})/gu, () => 'Altrosa'],
  [/(?<!\p{L})Lila[ -]Kaschmir(?!\p{L})/giu, () => 'Taupe'],
  [/(?<!\p{L})Sternen (?:und )?[«(]?XINGX[»)]?/gu, () => 'Sternen'],
  [/[«(]?(?<!\p{L})XINGX(?!\p{L})[»)]?/gu, () => 'Sterne'],
  [/(?<!\p{L})Fleischrosa(?!\p{L})/giu, () => 'Nude-Rosa'],
  [/(?<!\p{L})Fleischfarben?(?!\p{L})/gu, () => 'Nude']];
// Nur wo der Text von Kleid oder Rock spricht: «Fischschwanz-Silhouette», «im Fischschwanz-Stil»
const FISCH = [[new RegExp(`(?<!\\p{L})Fischschwanz${S}(silhouette|stil|schnitt|form)(?!\\p{L})`, 'giu'), (m, w) => 'Meerjungfrau-' + w[0].toUpperCase() + klein(w.slice(1))]];
function modewortStellen(t) {
  const aus = [], frei = m => !aus.some(([i, a]) => m.index < i + a.length && i < m.index + m[0].length);
  if (!/lotus|laternen|puppen|gold|fischschwanz|wort|punkt|neuntel|fleisch|leder|hautrot|kaschmir|xingx/i.test(t)) return aus;
  for (const [re, f] of /(?<!be)(?:kleid(?!ung)|rock(?!en))/i.test(t) ? [...MODE, ...FISCH] : MODE) for (const m of t.matchAll(re)) if (frei(m)) aus.push([m.index, m[0], f(...m)]);
  return aus;
}
/** [[Stelle, alt, neu], …] in Textreihenfolge. pp=true: der Lieferant nennt die Füllung «PP cotton», dann ist auch «Baumwollfüllung» Kunstfaser. */
export function kunstfaserStellen(text, { pp = false } = {}) {
  const t = String(text || ''), aus = [];
  for (const m of t.matchAll(PPB)) aus.push([m.index, m[0], ppErsatz(...m)]);
  if (pp || aus.length) for (const [re, f] of NACHBAR) for (const m of t.matchAll(re)) if (!aus.some(([i, a]) => m.index < i + a.length && i < m.index + m[0].length)) aus.push([m.index, m[0], f(...m)]);
  if (SCHUH.test(t)) for (const [re, f] of SEHNE) for (const m of t.matchAll(re)) if (!aus.some(([i, a]) => m.index < i + a.length && i < m.index + m[0].length)) aus.push([m.index, m[0], f(...m)]);
  for (const s of modewortStellen(t)) if (!aus.some(([i, a]) => s[0] < i + a.length && i < s[0] + s[1].length)) aus.push(s);
  return aus.sort((a, b) => a[0] - b[0]);
}
export function kunstfaserWort(text, opt = {}) {
  let t = String(text ?? ''); if (!text) return text;
  for (const [i, a, b] of kunstfaserStellen(t, opt).reverse()) t = t.slice(0, i) + b + t.slice(i + a.length);
  return t;
}
/** true, wenn der Lieferant die Füllung «PP cotton» nennt */
export const istPpWatte = quelle => /\bPP[\s-]*cotton\b|PP\s*棉/i.test(String(quelle || ''));
