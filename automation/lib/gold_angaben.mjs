/**
 * Goldangaben bei vergoldeter Ware richtigstellen (Edelmetallkontrollgesetz): Karat, Feingehalt, «goldplattiert» und «Echtgold» dürfen auf
 * Ersatzware nicht stehen, «vergoldet» schon (BAZG R-243, gelesen 17.11.2026, dropship/gold-bazg-1711/README.md).
 *
 * Anlass (27.12.2026, GEMESSEN über 34 982 Schmuck- und Modeartikel): seit der Bereinigung vom 17.11. kamen über die Importe wieder 60 Artikel
 * mit solchen Angaben dazu, einer davon als «18K Weissgold». Die Wortregeln vom November stehen in karat-werkzeug/regeln.mjs, hier kommen die
 * Wendungen dazu, bei denen sie schlechtes Deutsch ergäben. Reine Rechnung, kein Netz: automation/lib/gold_angaben_test.mjs.
 */
import { wende, wendeHtml } from '../../dropship/gold-bazg-1711/karat-werkzeug/regeln.mjs';

const KT = '(?:9|10|14|18|22|24)[\\s\\-‑]*(?:k|kt|karat|carat)(?![a-zäöüß])';
const NICHT = '(?![\\s\\-‑]*(?:\\p{L}*gold)?[\\s\\-‑]*(?:beschicht|überzogen|überzug|vergold|plattier|platier|verplatt|galvanis|elektroplatt|veredelt|auflage|legierung|filled|plated|plating|pvd|farb|optik|ton))';
const R = (s) => new RegExp(s, 'giu');
const VORHER = [
  [R('silber[-‑]\\s*(und|oder|bzw\\.)\\s*goldplattiert(?=e[nrsm]?(?!\\p{L}))'), 'silber- $1 goldfarben beschichtet'],
  [R('silber[-‑]\\s*(und|oder|bzw\\.)\\s*goldplattiert'), 'silber- $1 goldfarben beschichtet'],
  [R('mit\\s+(?:einer\\s+)?Silber[-‑]\\s*(?:und|oder)\\s*Goldplattierung(?:\\s+versehen)?'), 'mit silber- oder goldfarbener Beschichtung'],
  [R('(^|>)(\\s*)Silber[-‑]\\s*(?:und|oder)\\s*Goldplattierung'), '$1$2Silber- oder goldfarben beschichtet'],
  [R('mit (?:echtem |hochwertigem )gold (?:plattiert|beschichtet|überzogen|vergoldet)(\\p{L}*)'), (m, e) => `${m[0] === 'M' ? 'V' : 'v'}ergoldet${e}`],
  [R('besteht aus Goldplattierung'), 'ist goldfarben beschichtet'],
  [R('mit (?:einer )?(?:realen |echten )?Goldplattierung versehen'), 'vergoldet'],
  [R('Metall mit 18[\\s\\-‑]*K[\\s\\-‑]*Reinheit'), 'goldfarbenem Metall'],
  [R(`aus\\s+(?:echtem\\s+|massivem\\s+)?${KT}[\\s\\-‑]*weissgold(?!\\p{L})${NICHT}`), 'aus silberfarbenem Metall'],
  [R(`aus\\s+(?:echtem\\s+|massivem\\s+)?${KT}[\\s\\-‑]*(?:gelb|rosé|rose|rot)?gold(?!\\p{L})${NICHT}`), 'aus goldfarbenem Metall'],
  [R(`und\\s+${KT}[\\s\\-‑]*gold(?!\\p{L})${NICHT}`), 'mit goldfarbener Beschichtung'],
  [R(`${KT}[\\s\\-‑]*(?:karätige[rnms]?\\s+)?goldlegierung`), 'goldfarbene Legierung'],
  [R(`(?<=\\p{L})\\s+${KT}[\\s\\-‑]*gold\\s*$`), ', goldfarben'],
  [R('echtvergoldet'), 'vergoldet'],
];
const vor = (t) => VORHER.reduce((x, [a, b]) => x.replace(a, b), t);
const gross = (t) => t.charAt(0).toUpperCase() + t.slice(1);
/** Trifft eine Angabe, die bei vergoldeter Ware nicht stehen darf (Zahnkarat bei Steinen, «Goldfarben» und Kupfer-Reinheit zählen nicht). */
export const VERBOTEN = R(`(?<![\\w.,])${KT}(?=[\\s\\-‑]*(?:\\p{L}*gold|vergold|galvan|echt|real|pvd|polier|weiss|gelb|ros[ée]|reinheit|$|[,.;)|/]))|(?:9|10|14|18|22|24)[\\s\\-‑]*karätig\\p{L}*\\s+(?:gold|vergold)|gold[\\s\\-‑]?(?:plattier|platier|verplatt|filled|plated)|goldgefüllt|echt(?:e[sm]\\s+)?gold|echtvergold|feingold|massivgold`);
const hat = (t) => { VERBOTEN.lastIndex = 0; return VERBOTEN.test(t); };
const kopf = (h) => String(h || '').split(/<!-- ls-xsell|<div[^>]*>\s*<p[^>]*>\s*🛡️|🛡️/)[0].replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ');
/** Nur Schmuck und Uhren: «18K Pa» beim Staubsauger oder «24K» im Serum gehen uns hier nichts an. */
export const istSchmuck = (p) => /Jewelry|Watches/.test(p.category?.fullName || '') || /^(?:schmuck|uhren)/i.test(p.productType || '');
/** Behauptet der Text ganzes Gold, ohne ein anderes Metall zu nennen? Dann ist Umschreiben geraten: der Artikel gehört auf Entwurf (Entscheid des Inhabers 17.11.). */
const GANZ = R(`(?:aus|in|mit)\\s+(?:echtem\\s+|massivem\\s+)?${KT}[\\s\\-‑]*(?:weiss|gelb|rosé|rose|rot)?gold(?!\\p{L})${NICHT}|massivgold|feingold`);
const ANDERES = /edelstahl|stahl|kupfer|messing|titan|legierung|bronze|zink|silber|alu|vergold|beschicht|plattier|galvan/i;
export function massivGold(p) {
  const t = `${p.title || ''} . ${kopf(p.descriptionHtml)}`; GANZ.lastIndex = 0;
  return istSchmuck(p) && GANZ.test(t) && !ANDERES.test(t);
}
export const goldText = (t) => wende(vor(String(t)));
export const goldHtml = (h) => wendeHtml(vor(String(h)));
/** Was zu ändern ist: null oder {title?, descriptionHtml?, seo?, werte:[{option, alt, neu}]}. `options` als [{name, values:[…]}]. */
export function goldAngabe(p) {
  if (!istSchmuck(p)) return null;
  const aus = { werte: [] };
  if (hat(p.title || '')) { const t = gross(goldText(p.title).replace(/\s{2,}/g, ' ').trim()); if (t !== p.title) aus.title = t; }
  if (hat(kopf(p.descriptionHtml))) { const h = goldHtml(p.descriptionHtml); if (h !== p.descriptionHtml) aus.descriptionHtml = h; }
  const seo = {};
  for (const k of ['title', 'description']) { const s = p.seo?.[k]; if (s && hat(s)) { const n = goldText(s); if (n !== s) seo[k] = n; } }
  if (Object.keys(seo).length) aus.seo = { title: p.seo?.title ?? undefined, description: p.seo?.description ?? undefined, ...seo };
  for (const o of p.options || []) for (const v of o.values || []) if (hat(v)) {
    const n = gross(goldText(v).replace(/^Gold$/i, 'Goldfarben').replace(/\s{2,}/g, ' ').trim());
    // Gibt es den neuen Namen schon, bleibt der alte stehen: zwei gleiche Werte lehnt Shopify ab
    if (n && n !== v && ![...o.values, ...aus.werte.filter((w) => w.option === o.name).map((w) => w.neu)].includes(n)) aus.werte.push({ option: o.name, alt: v, neu: n });
  }
  return aus.title || aus.descriptionHtml || aus.seo || aus.werte.length ? aus : null;
}
