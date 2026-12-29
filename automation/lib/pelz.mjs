// pelz.mjs — «Pelzkragen» heisst hier echter Pelz und braucht Tierart, Herkunft und Gewinnungsart (Pelzdeklarationsverordnung). Unsere Ware ist fast immer Kunstfell (29.12.2026).
//
// ANLASS: Zwei Mäntel aus Polyester kamen als «Langer Damenmantel mit Pelzkragen» in den Shop; im Bestand trugen 128 Artikel «Fellkragen» oder «Pelzkragen» ohne «Kunst».
// REGEL: Sagt der Lieferant «faux», «imitation», «仿…» oder nennt er nur Kunstfaser → «Kunstfell…». Sagt er ausdrücklich echt (Fuchs, Nerz, Kaninchen …) → der Artikel kommt nicht in den Shop.
// Sagt er nichts → «Plüsch…»: beschreibt das Aussehen, behauptet kein Material. Haustierartikel («Fellpflege», «Fellbürste») bleiben unberührt.
const TEIL = 'kragen|besatz|futter|kapuze|saum|jacke|mantel|weste|stiefel|mütze|schal|rand|bommel|einsatz|einfassung|innenfutter|manschetten?|ärmel|details?';
const WORT = new RegExp(`(?<![\\p{L}])(pelz|fell)(${TEIL})(n|s|en)?(?![\\p{L}])`, 'giu');
const ALLEIN = /(?<![\p{L}-])(?:echt(?:er|em|en)?\s+)?pelz(?![\p{L}])/giu;
const KUNST = /\b(?:faux|fake|artificial|imitation|imitated|synthetic|eco|vegan|man-?made)[\s-]*(?:[a-z]+[\s-]+){0,2}(?:fur|lamb|shearling|sherpa|mink|fox|rabbit)\b|\b(?:sherpa|teddy|plush|fleece)\b|仿[^,，。"\]]{0,4}(?:皮草|水貂|貂|狐|兔|羊羔|獭兔|毛领|毛)|人造毛|假毛/i;
const FASER = /\b(?:polyester|acrylic|acryl|nylon|spandex|polyamide)\b|聚酯|腈纶|涤纶/i;
const ECHT = /\b(?:real|genuine|natural)\s+(?:[a-z]+\s+){0,2}fur\b|(?<!faux |fake |imitation |artificial )\b(?:fox|mink|rabbit|raccoon|chinchilla|beaver|sable|marten)\s+(?:fur|hair)\b|真(?:皮草|毛领|狐狸?毛|貉子?毛|兔毛|水?貂)|(?<!仿)(?:貉子毛|狐狸毛|獭兔毛|水貂毛)/i;

const ECHT_KLAR = /\b(?:real|genuine|natural)\s+(?:[a-z]+\s+){0,2}fur\b|真(?:皮草|毛领|狐狸?毛|貉子?毛|兔毛|水?貂)/i;

/** 'kunst' | 'echt' | 'unklar' aus dem Lieferantentext (Name englisch + chinesisch + Beschreibung + Material) */
export function pelzStand(text) {
  const t = String(text || '').replace(/<[^>]+>/g, ' ');
  if (KUNST.test(t)) return 'kunst';
  if (/100\s*%\s*(?:polyester|acrylic|acryl)|(?:polyester|acrylic)[^.]{0,20}100\s*%/i.test(t) && !ECHT_KLAR.test(t)) return 'kunst';   // «Fabric Name: Rabbit Fur, 100% Polyester» ist Plüsch
  if (ECHT.test(t)) return 'echt';
  return FASER.test(t) ? 'kunst' : 'unklar';
}

/** true, wenn ein Kundentext Pelz oder Fell als Kleidungsteil nennt, ohne «Kunst» */
export function nenntPelz(text) {
  const t = String(text || '');
  return new RegExp(WORT.source, 'iu').test(t) || new RegExp(ALLEIN.source, 'iu').test(t);
}

const gross = (neu, alt) => (/^[A-ZÄÖÜ]/.test(alt) ? neu[0].toUpperCase() + neu.slice(1) : neu);

/** Kundentext richtigstellen: «Fellkragen» → «Kunstfellkragen» (kunst) oder «Plüschkragen» (unklar) */
export function pelzRichtig(text, stand) {
  if (!text) return text;
  const vor = stand === 'kunst' ? null : 'plüsch';
  return String(text)
    .replace(WORT, (m, art, teil, e = '') => gross((vor || `kunst${art.toLowerCase()}`) + teil.toLowerCase() + (e || ''), m))
    .replace(ALLEIN, m => gross(vor || 'kunstpelz', m.replace(/^echt\w*\s+/i, '')));
}


/** Tor für die Importer: null = nichts zu tun; {sperre, grund} = echter Pelz ohne Deklaration; sonst {titel, html, stand} mit richtiggestellten Wörtern */
export function pelzTor({ titel, html, quelle }) {
  const q = String(quelle || '').replace(/<[^>]+>/g, ' ');
  const nennt = nenntPelz(titel) || nenntPelz(html);
  const stand = pelzStand(q);
  if ((nennt && stand === 'echt') || (stand !== 'kunst' && ECHT_KLAR.test(q)) || (ECHT_KLAR.test(q) && !KUNST.test(q))) return { sperre: true, grund: 'echter Pelz ohne Pelzdeklaration' };
  if (!nennt) return null;
  return { titel: pelzRichtig(titel, stand), html: pelzRichtig(html, stand), stand };
}
