// seo_titel.mjs — SEO-Titel aus dem Produkttitel bauen, OHNE dass Shopify ihn still kappt (05.10.2026, Prüfer «titel-neuimport»).
//
// ANLASS: Die Importer schrieben `(title + ' | LuxeStyle CH').slice(0, 70)`. Shopify nimmt für seo.title höchstens
// 70 Zeichen (gemessen 05.10.: 0 von 1'150 Produkten > 70, 23 exakt 70) — ab 55 Zeichen Titel endete der Meta-Titel
// im Google-Gratis-Eintrag mitten im Wort oder mit halber Marke («… | LuxeSt», «… | »). 15 von 900 Neuimporten.
//
// EINE REGEL (dieselbe wie seo_titel_grenze.py `seo_titel()`): längste saubere Form, die in 70 Zeichen passt —
//   Titel | LuxeStyle CH  →  Titel | LuxeStyle  →  Titel allein  →  Titel an Wortgrenze gekürzt (nie mitten im Wort,
//   nie mit offener Klammer, nie mit Satzzeichen am Ende).
//
// 21.12.2026 (Google-Titel, dropship/GOOGLE-TITEL-2112.md): Ziel ist der SEO-Titel OHNE Shop-Zusatz — Google nimmt ihn als Produkttitel
// (Richtlinie 6324415 «Don't add … your company's name»), das Theme hängt « – LuxeStyle» im <title> selbst an. ABER: SEO-Titel = Produkttitel
// speichert Shopify als null, und der Shop-Autopilot (Actions shop-autopilot.yml auf main, LIVE=1) füllt bei den 250 zuletzt geänderten
// Produkten jeden LEEREN SEO-Titel mit «clip(titel,57) | LuxeStyle» + Werbe-Beschreibung (WELCOME10) und überschreibt damit die gute
// Importer-Beschreibung — gemessen 21.12. 16:00 UTC: 170 der 250 waren Neuimporte von heute. Darum gilt die Regel ohne Zusatz erst, wenn
// origin/main den reparierten Autopiloten trägt (Marke AUTOPILOT_MARKE in automation/shop_autopilot.mjs, Patch
// dropship/google-titel-2112/shop_autopilot_main.patch). Bis dahin: alter Zusatz; automation/google_titel_2112.py nimmt ihn bei Google-Produkten
// täglich NACH dem Autopilot-Lauf weg. Dieselbe Weiche in seo_titel_grenze.py. SEO_MARKE=an|aus erzwingt eine Form (Tests).
import { execFileSync } from 'node:child_process';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

export const GRENZE = 70;
export const AUTOPILOT_MARKE = 'LX-SEO-OHNE-MARKE-2112';
export const MARKE_ALT = ['LuxeStyle CH', 'LuxeStyle'];

// true = SEO-Titel ohne Shop-Zusatz. Fail-safe: jeder Fehler (kein git, kein origin/main) → false (alter Zusatz).
export function ohneMarkeFrei(env = process.env, lesen = null) {
  if (env.SEO_MARKE === 'an') return false;
  if (env.SEO_MARKE === 'aus') return true;
  try {
    const src = lesen ? lesen() : execFileSync('git', ['-C', resolve(dirname(fileURLToPath(import.meta.url)), '..'), 'show',
      'origin/main:automation/shop_autopilot.mjs'], { stdio: ['ignore', 'pipe', 'ignore'], timeout: 10000 }).toString();
    return String(src || '').includes(AUTOPILOT_MARKE);
  } catch { return false; }
}
export const MARKE = ohneMarkeFrei() ? [] : MARKE_ALT;

export function kuerzen(s, n = GRENZE) {
  s = String(s || '').trim();
  if (s.length <= n) return s;
  let k = s.slice(0, n + 1);
  for (const z of ['. ', ' · ', ' – ', ', ']) {
    const i = k.lastIndexOf(z);
    if (i > n * 0.6) { k = k.slice(0, i + (z === '. ' ? 1 : 0)); break; }
  }
  if (k.length > n) k = k.slice(0, k.lastIndexOf(' ') > 0 ? k.lastIndexOf(' ') : n);
  k = k.replace(/[\s,;:–\-·|(]+$/u, '');
  if ((k.match(/\(/g) || []).length > (k.match(/\)/g) || []).length) k = k.slice(0, k.lastIndexOf('(')).replace(/[\s,;:–\-·|]+$/u, '');
  return k.trim();
}

export function seoTitel(titel, marke = MARKE) {
  const t = String(titel || '').replace(/\s+/g, ' ').trim();
  for (const m of marke) {
    const f = `${t} | ${m}`;
    if (f.length <= GRENZE) return f;
  }
  if (t.length <= GRENZE) return t;
  return kuerzen(t, GRENZE);
}

if (process.argv[1] && process.argv[1].endsWith('seo_titel.mjs') && process.argv.includes('--test')) {
  const faelle = [
    ['Rundes Haustierbett aus Cord', 'Rundes Haustierbett aus Cord | LuxeStyle CH'],
    ['304 Edelstahl Lebensmittelbehälter mit luftdichtem Deckel', '304 Edelstahl Lebensmittelbehälter mit luftdichtem Deckel | LuxeStyle'],   // 57 → 69
    ['Schuluniform-Set im Anime-Stil: Blazer, Rock, Hemd & Fliege (Cosplay)', 'Schuluniform-Set im Anime-Stil: Blazer, Rock, Hemd & Fliege (Cosplay)'],   // 69 → allein
    ['Doppelseitiger Blechschneider-Aufsatz für Bohrmaschine, 175 × 80 mm', 'Doppelseitiger Blechschneider-Aufsatz für Bohrmaschine, 175 × 80 mm'],   // 67
    ['Ergonomisches Kopfkissen aus Memory-Schaum mit Armauflagen (Schmetterlingsform) für Rücken- und Seitenschläfer',
     'Ergonomisches Kopfkissen aus Memory-Schaum mit Armauflagen'],   // > 70 → Wortgrenze, keine offene Klammer
  ];
  let fehler = 0;
  for (const [t, soll] of faelle) {
    const ist = seoTitel(t, MARKE_ALT);   // alte Form ausdrücklich (gilt bis zum reparierten Autopiloten auf main)
    if (ist !== soll || ist.length > GRENZE) { fehler++; console.log(`❌ ${t}\n   ist  ${ist} (${ist.length})\n   soll ${soll}`); }
  }
  // 21.12.2026: Form ohne Zusatz (Titel allein ≤ 70, sonst Wortgrenze) + Weiche
  const ohne = [
    ['Rundes Haustierbett aus Cord', 'Rundes Haustierbett aus Cord'],
    ['304 Edelstahl Lebensmittelbehälter mit luftdichtem Deckel', '304 Edelstahl Lebensmittelbehälter mit luftdichtem Deckel'],
    [faelle[4][0], 'Ergonomisches Kopfkissen aus Memory-Schaum mit Armauflagen'],
  ];
  for (const [t, soll] of ohne) {
    const ist = seoTitel(t, []);
    if (ist !== soll) { fehler++; console.log(`❌ ohne Zusatz ${t}\n   ist  ${ist}\n   soll ${soll}`); }
  }
  const weiche = [[{ SEO_MARKE: 'an' }, () => '// ' + AUTOPILOT_MARKE, false], [{ SEO_MARKE: 'aus' }, () => '', true],
                  [{}, () => 'x // ' + AUTOPILOT_MARKE + ' y', true], [{}, () => "const title = clip(t,57)+' | LuxeStyle';", false],
                  [{}, () => { throw new Error('kein git'); }, false]];
  for (const [env, lesen, soll] of weiche) {
    if (ohneMarkeFrei(env, lesen) !== soll) { fehler++; console.log(`❌ Weiche ${JSON.stringify(env)} → ${!soll}, soll ${soll}`); }
  }
  // Gleichlauf mit seo_titel_grenze.py: dieselbe Marke, dieselbe Grenze
  const py = (await import('node:fs')).readFileSync(new URL('./seo_titel_grenze.py', import.meta.url), 'utf8');
  if (!py.includes(`AUTOPILOT_MARKE = "${AUTOPILOT_MARKE}"`) || !py.includes(`GRENZE = ${GRENZE}`)) { fehler++; console.log('❌ Gleichlauf mit seo_titel_grenze.py (Marke/Grenze)'); }
  const n = faelle.length + ohne.length + weiche.length + 1;
  console.log(fehler ? `${fehler} Fehler` : `✅ ${n}/${n} Kanarienvögel richtig (MARKE jetzt ${JSON.stringify(MARKE)})`);
  process.exit(fehler ? 1 : 0);
}
