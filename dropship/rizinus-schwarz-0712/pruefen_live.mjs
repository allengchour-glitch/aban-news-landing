// Rizinus-Gewinnerseite: «Schwarz führt in Nicht verfügbar» — Messung im ECHTEN Browser (Handy 390×844, Touch), vorher UND nachher dieselbe Messung.
//   LABEL=vorher node dropship/rizinus-schwarz-0712/pruefen_live.mjs      schreibt dropship/rizinus-schwarz-0712/messung_vorher.json
//   LABEL=nachher node dropship/rizinus-schwarz-0712/pruefen_live.mjs     schreibt …/messung_nachher.json (legt in Szenario K einen Test-Warenkorb an und leert ihn wieder)
//   EINSPIELEN=1 LABEL=probe OUT_DIR=<ordner> node …                      spielt das Skript aus block.liquid NUR in die geladene Seite (kein Schreiben im Shop) = Vorabtest
//   OHNE_BLOCK=1 LABEL=vorher_neu node …                                   A/B am LIVE-Shop: legt das Skript des Blocks per Init-Skript still (window.lxRz0712 steht vor dem Skript schon auf true,
//                                                                           sein erster Satz «if (window.lxRz0712) return;» beendet es) → die Seite verhält sich wie vor dem Einbau (08.12. 02:3x, zweite Reproduktion des Fehlers)
//   BILD_DIR=<ordner>                                                      speichert je Szenario ein Bildschirmfoto der Auswahl (Vorgabe: keins) · NUR=A,C  nur diese Szenarien
// Szenarien (jeweils frische Seite, ≥ 10 s Abstand wegen Bot-Schutz; bei 429/403 100 s Pause):
//   A  Start → Tipp auf «Schwarz» (Bild-Knopf der Farbwahl)              [der gemeldete Fehler]
//   B  «Bauchwickel · Gummiband» gewählt → Tipp auf «Schwarz»             [zweiter Weg zum selben Fehler]
//   C  «Bauchwickel · Klett» + «Schwarz» (gibt es) → Tipp auf «Bauchwickel · Knöpfe»   [umgekehrte Richtung]
//   D  «Set Bauch + Nacken · Knöpfe» → Tipp auf «Schwarz» (gibt es: darf NICHT umgeleitet werden, kein Hinweis)
//   K  nachher: nach A den Hauptknopf drücken → Warenkorb enthält «Schwarz / Bauchwickel · Klett» (0 → 1), dann Warenkorb leeren
// Je Zustand gemessen: gewählte Optionen, ?variant= in der Adresse, Hauptknopf (Text/gesperrt), Preis, Kaufleiste, verstecktes Feld id, grüne Verfügbar-Zeile,
//   Hinweis unter der Auswahl, ob irgendwo «Nicht verfügbar» steht. Fehlerbild = Hauptknopf «Nicht verfügbar» ODER Preis leer ODER Feld id leer.
import { starte } from '../../tools/browser.mjs';
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';

const hier = path.dirname(fileURLToPath(import.meta.url));
const LABEL = process.env.LABEL || 'probe';
const FR = process.env.SPRACHE === 'fr';   // SPRACHE=fr: dieselben Szenarien auf /fr/ im Browser mit locale fr-CH (Optionswerte dort französisch übersetzt, per Admin-API gelesen 08.12.)
const PFAD = (FR ? '/fr' : '') + '/products/rizinusol-wickel-wiederverwendbar-bauch-nacken';
const UEBERSETZT = { 'Schwarz': 'Noir', 'Bauchwickel · Knöpfe': 'Enveloppement abdominal · Boutons', 'Bauchwickel · Klett': 'Enveloppement abdominal · Velcros', 'Bauchwickel · Gummiband': 'Enveloppement abdominal · Élastique', 'Set Bauch + Nacken · Knöpfe': 'Set ventre + cou · Boutons' };
const wort = (w) => (FR && UEBERSETZT[w]) || w;
const warte = (ms) => new Promise((r) => setTimeout(r, ms));
const EINSPIELEN = process.env.EINSPIELEN === '1';
const OHNE_BLOCK = process.env.OHNE_BLOCK === '1';
const OUT = process.env.OUT_DIR || hier;

// Skript des Blocks (nur die Zeichen zwischen <script data-lx-rz-skript> … </script>) + Daten aus der Storefront-JSON, wie Liquid sie liefern würde
async function einspielen(p) {
  const block = fs.readFileSync(path.join(hier, 'block.liquid'), 'utf8');
  const m = block.match(/<script data-lx-rz-skript>([\s\S]*?)<\/script>/); if (!m) throw new Error('Skript im Block nicht gefunden');
  const daten = await p.evaluate(() => fetch(location.pathname + '.js').then((r) => r.json()).then((j) => ({
    id: j.id, werte: j.options.map((o) => o.values), v: j.variants.map((v) => ({ id: v.id, o: v.options, a: v.available })) })));
  await p.evaluate((d) => { const s = document.createElement('script'); s.type = 'application/json'; s.setAttribute('data-lx-rz-varianten', ''); s.textContent = JSON.stringify(d); document.body.appendChild(s); }, daten);
  await p.addScriptTag({ content: m[1] });
}

const zustand = (p) => p.evaluate(() => {
  const T = (e) => (e ? e.innerText.replace(/\s+/g, ' ').trim().slice(0, 140) : null);
  const picker = document.querySelector('variant-picker');
  const gew = [...picker.querySelectorAll('input[type=radio]:checked')].map((r) => r.value);
  const hauptKnopf = document.querySelector('product-form-component [ref="addToCartButton"]');
  const preis = document.querySelector('product-price');
  const leiste = document.querySelector('.sticky-add-to-cart__bar');
  const id = document.querySelector('product-form-component input[name=id]');
  const gruen = [...document.querySelectorAll('div,p,span,strong')].filter((e) => e.children.length <= 2 && (e.textContent || '').length < 90 && /Verf(ü|u)gbar\s*·\s*Direktversand/.test(e.textContent || '')).map((e) => T(e));
  const hinweis = document.querySelector('[data-lx-rz-hinweis]');
  return {
    gewaehlt: gew,
    variantParam: new URLSearchParams(location.search).get('variant'),
    hauptKnopf: hauptKnopf ? { text: T(hauptKnopf), gesperrt: !!hauptKnopf.disabled } : null,
    preis: T(preis), kaufleiste: T(leiste), formId: id ? id.value : null,
    gruenZeile: gruen[0] || null,
    hinweis: hinweis && !hinweis.hidden ? T(hinweis) : null,
    nichtVerfuegbarIrgendwo: /Nicht verf(ü|u)gbar/.test(document.body.innerText),
    deadEndRadios: [...picker.querySelectorAll('input[type=radio]')].filter((r) => !r.dataset.variantId).map((r) => r.value),
    selectedOptionIds: [...picker.querySelectorAll('input[type=radio]:checked')].map((r) => r.dataset.optionValueId),
  };
});
const fehlerbild = (z) => {
  const g = [];
  if (z.hauptKnopf && /Nicht verf(ü|u)gbar/.test(z.hauptKnopf.text || '')) g.push('Hauptknopf «Nicht verfügbar»');
  if (z.hauptKnopf && z.hauptKnopf.gesperrt) g.push('Hauptknopf gesperrt');
  if (!z.preis || !/\d/.test(z.preis)) g.push('Preis leer');
  if (!z.formId) g.push('Feld id leer');
  return g;
};

const tippFarbe = async (p, wert) => { await p.locator(`.lx-bildwahl__knopf[data-wert="${wort(wert)}"]`).tap({ timeout: 10000 }); };
// force: durchgestrichene (aria-disabled) Auswahlwerte kann die Kundin trotzdem antippen; Playwright würde sie sonst als «nicht aktiv» verweigern
const tippAusf = async (p, wert) => { await p.locator(`variant-picker label:has(input[value="${wort(wert)}"])`).tap({ timeout: 10000, force: true }); };
// nach einem Tipp warten, bis die Abschnitts-Antwort (option_values) da war und der Wähler neu gezeichnet ist
async function nachTipp(p, tipp) {
  const antwort = p.waitForResponse((r) => /option_values/.test(r.url()), { timeout: 9000 }).catch(() => null);
  await tipp();
  await antwort; await p.waitForTimeout(1800);
}

async function szenario(browser, name, schritte, extra) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, ...(FR ? { locale: 'fr-CH' } : {}) });   // fr-CH: mit dem Standard en-US leitet der Shop /fr/ auf die deutsche Seite um (gemessen 08.12.)
  if (OHNE_BLOCK) await ctx.addInitScript(() => { window.lxRz0712 = true; });   // Block-Skript beendet sich sofort (erste Zeile: if (window.lxRz0712) return;)
  const p = await ctx.newPage(); const jsFehler = []; p.on('pageerror', (e) => jsFehler.push(String(e).slice(0, 160)));
  let status = null;
  for (let versuch = 1; versuch <= 2; versuch++) {
    const a = await p.goto('https://luxestyle.ch' + PFAD + (process.env.CACHEBUSTER ? `?lxk=${Date.now()}` : ''), { waitUntil: 'load', timeout: 90000 }).catch(() => null);
    status = a ? a.status() : 'FEHLER';
    if (status === 429 || status === 403 || status === 'FEHLER') { await warte(100000); continue; }
    break;
  }
  await p.waitForTimeout(4000);
  if (EINSPIELEN) await einspielen(p);
  const out = { name, status, schritte: [] };
  out.start = await zustand(p);
  for (const [bez, f] of schritte) {
    await nachTipp(p, () => f(p));
    const z = await zustand(p); z.fehlerbild = fehlerbild(z); out.schritte.push({ schritt: bez, ...z });
  }
  if (extra) out.extra = await extra(p);
  out.jsFehler = jsFehler;
  if (process.env.BILD_DIR) await p.evaluate(() => { const v = document.querySelector('variant-picker'); if (v) window.scrollTo(0, v.getBoundingClientRect().top + scrollY - 230); }).then(() => p.waitForTimeout(700)).catch(() => {});
  if (process.env.BILD_DIR) await p.screenshot({ path: path.join(process.env.BILD_DIR, `rizinus_${LABEL}_${name}.png`) }).catch(() => {});
  await ctx.close();
  return out;
}

const browser = await starte();
const ergebnis = { label: LABEL, zeit: new Date().toISOString(), einspielen: EINSPIELEN, ohneBlock: OHNE_BLOCK, seite: PFAD, szenarien: [] };
try {
  const plan = [
    ['A', [['Tipp Schwarz', (p) => tippFarbe(p, 'Schwarz')]]],
    ['B', [['Tipp Gummiband', (p) => tippAusf(p, 'Bauchwickel · Gummiband')], ['Tipp Schwarz', (p) => tippFarbe(p, 'Schwarz')]]],
    ['C', [['Tipp Klett', (p) => tippAusf(p, 'Bauchwickel · Klett')], ['Tipp Schwarz', (p) => tippFarbe(p, 'Schwarz')], ['Tipp Knöpfe', (p) => tippAusf(p, 'Bauchwickel · Knöpfe')]]],
    ['D', [['Tipp Set Knöpfe', (p) => tippAusf(p, 'Set Bauch + Nacken · Knöpfe')], ['Tipp Schwarz', (p) => tippFarbe(p, 'Schwarz')]]],
  ];
  let erste = true;
  const nur = (process.env.NUR || '').split(',').filter(Boolean);   // NUR=A,C → nur diese Szenarien
  for (const [name, schritte] of plan) {
    if (nur.length && !nur.includes(name)) continue;
    if (!erste) await warte(10000); erste = false;
    ergebnis.szenarien.push(await szenario(browser, name, schritte));
  }
  if (LABEL.startsWith('nachher')) {   // K: Warenkorb mit der umgeleiteten Ausführung
    await warte(10000);
    ergebnis.szenarien.push(await szenario(browser, 'K', [['Tipp Schwarz', (p) => tippFarbe(p, 'Schwarz')]], async (p) => {
      const vor = await p.evaluate(() => fetch('/cart.js').then((r) => r.json()).then((c) => c.item_count));
      const knopf = p.locator('product-form-component [ref="addToCartButton"]').first();
      await knopf.scrollIntoViewIfNeeded(); await p.waitForTimeout(600); await knopf.tap({ timeout: 8000 }); await p.waitForTimeout(3000);
      const nach = await p.evaluate(() => fetch('/cart.js').then((r) => r.json()));
      const zeilen = nach.items.map((i) => ({ titel: i.variant_title, id: i.variant_id, preis: i.price / 100 }));
      await p.evaluate(() => fetch('/cart/clear.js', { method: 'POST' }));
      const leer = await p.evaluate(() => fetch('/cart.js').then((r) => r.json()).then((c) => c.item_count));
      return { warenkorbVor: vor, warenkorbNach: nach.item_count, zeilen, nachLeeren: leer };
    }));
  }
} finally { await browser.close(); }

fs.writeFileSync(path.join(OUT, `messung_${LABEL}.json`), JSON.stringify(ergebnis, null, 1));
// Kurzfassung
for (const s of ergebnis.szenarien) {
  console.log(`\n== Szenario ${s.name} (HTTP ${s.status})  Start: ${JSON.stringify(s.start.gewaehlt)}`);
  for (const t of s.schritte) console.log(`  ${t.schritt}: gewählt ${JSON.stringify(t.gewaehlt)} · ?variant=${t.variantParam} · Knopf «${t.hauptKnopf?.text}»${t.hauptKnopf?.gesperrt ? ' (gesperrt)' : ''} · Preis «${t.preis}» · Feld id ${t.formId || 'LEER'} · grün «${t.gruenZeile}» · Hinweis ${t.hinweis ? '«' + t.hinweis + '»' : '–'} · Fehlerbild ${t.fehlerbild.length ? 'JA (' + t.fehlerbild.join('; ') + ')' : 'nein'}`);
  if (s.extra) console.log('  extra ' + JSON.stringify(s.extra));
  if (s.jsFehler.length) console.log('  JS-Fehler ' + JSON.stringify(s.jsFehler));
}
