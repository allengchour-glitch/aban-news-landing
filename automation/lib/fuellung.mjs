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
