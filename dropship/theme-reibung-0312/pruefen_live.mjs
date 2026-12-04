// Prüft die Handy-Korrekturen vom 03./04.12.2026 am LIVE-Shop im echten Browser (390×844).
//   node dropship/theme-reibung-0312/pruefen_live.mjs [/products/<handle> …]   (Vorgabe: LED-Leuchte + Cardigan)
// Je Produkt: (1) Tipp auf die Kaufleiste «Auswählen» → liegt die Variantenwahl danach im Bild? (2) verfügbare Variante wählen → Warenkorb 0 → 1?
// (3) danach Warenkorbseite /cart: ist «Zur Kasse» frei (nicht vom Cookie-Banner verdeckt)? Legt nur einen Test-Warenkorb an und leert ihn wieder.
// Bot-Schutz des Shops: ≥ 10 s Abstand zwischen Seitenaufrufen, bei 429/403 100 s Pause und ein zweiter Versuch.
import { starte } from '../../tools/browser.mjs';

const PFADE = process.argv.slice(2).length ? process.argv.slice(2)
  : ['/products/led-wasserwellen-projektionsleuchte-677504', '/products/cardigan-mit-kapuze-und-vier-knopfen-638100'];
const warte = (ms) => new Promise((r) => setTimeout(r, ms));

const lesen = (p) => p.evaluate(() => {
  const bar = document.querySelector('.sticky-add-to-cart__bar');
  const pk = document.querySelector('variant-picker');
  const kopf = document.querySelector('header-component, header');
  const knopf = document.querySelector('sticky-add-to-cart [ref="addToCartButton"]');
  const barB = bar ? bar.getBoundingClientRect() : null;
  const pkB = pk ? pk.getBoundingClientRect() : null;
  const kopfB = kopf ? kopf.getBoundingClientRect() : null;
  const kopfPos = kopf ? getComputedStyle(kopf).position : null;
  const oben = kopfPos === 'sticky' || kopfPos === 'fixed' ? (kopfB ? kopfB.bottom : 0) : 0;
  const unten = barB && barB.top < innerHeight ? barB.top : innerHeight;
  const sicht = pkB ? Math.max(0, Math.min(pkB.bottom, unten) - Math.max(pkB.top, oben)) : 0;
  return { scrollY: Math.round(scrollY), pickerTop: pkB ? Math.round(pkB.top) : null, pickerH: pkB ? Math.round(pkB.height) : null, sichtbarPx: Math.round(sicht), knopfText: knopf ? (knopf.innerText || '').trim().slice(0, 30) : null };
});

const ergebnis = [];
const browser = await starte();
try {
  for (const pfad of PFADE) {
    const z = { pfad };
    for (let versuch = 1; versuch <= 2; versuch++) {
      const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1 });
      const p = await ctx.newPage();
      const fehler = []; p.on('pageerror', (e) => fehler.push(e.message.slice(0, 100)));
      const r = await p.goto('https://luxestyle.ch' + pfad, { waitUntil: 'load', timeout: 90000 }).catch(() => null);
      z.status = r ? r.status() : 'FEHLER';
      if (!r || r.status() === 429 || r.status() === 403) { await ctx.close(); await warte(100000); continue; }
      await warte(4500);
      const prod = await p.evaluate((x) => fetch(x + '.js').then((a) => a.json()), pfad).catch(() => null);
      const verf = prod && prod.variants.find((v) => v.available);
      z.verfuegbareVariante = verf ? verf.options : null;
      z.vorher = await lesen(p);
      const knopf = p.locator('sticky-add-to-cart [ref="addToCartButton"]').first();
      if (await knopf.isVisible().catch(() => false)) {
        await knopf.click({ timeout: 8000 }).catch((e) => fehler.push('Klick1: ' + e.message.slice(0, 80)));
        await warte(1800);
        z.nachTipp = await lesen(p);
        z.auswahlImBild = z.nachTipp.pickerH ? z.nachTipp.sichtbarPx / z.nachTipp.pickerH : null;
      } else z.nachTipp = 'Kaufleiste nicht sichtbar';
      if (verf) {
        // genau die Werte der verfügbaren Variante anklicken (Optionsfelder oder Auswahlliste)
        z.gewaehlt = await p.evaluate((werte) => {
          const pk = document.querySelector('variant-picker'); if (!pk) return 'kein picker';
          const getan = [];
          for (const w of werte) {
            const rd = [...pk.querySelectorAll('input[type=radio]')].find((x) => x.value === w);
            if (rd) { if (!rd.checked) { const l = pk.querySelector(`label[for="${rd.id}"]`) || rd.closest('label'); (l || rd).click(); } getan.push('radio:' + w); continue; }
            const sel = [...pk.querySelectorAll('select')].find((s) => [...s.options].some((o) => o.value === w || o.text.trim() === w));
            if (sel) { const o = [...sel.options].find((o) => o.value === w || o.text.trim() === w); sel.value = o.value; sel.dispatchEvent(new Event('change', { bubbles: true })); getan.push('select:' + w); }
          }
          return getan.join(' | ');
        }, verf.options);
        await warte(2500);
        z.nachWahl = await lesen(p);
        const zaehle = () => p.evaluate(() => fetch('/cart.js').then((x) => x.json()).then((c) => c.item_count)).catch(() => -1);
        // (a) Tipp auf die Kaufleiste: bei VORGEWÄHLTER Variante springt sie nur zur Auswahl (Absicht vom 03.12.: nie still die erste Variante einlegen) → 0 erwartbar
        const vor = await zaehle();
        const stick = p.locator('sticky-add-to-cart [ref="addToCartButton"]').first();
        if (await stick.isVisible().catch(() => false)) { await stick.click({ timeout: 8000 }).catch((e) => fehler.push('Klick Leiste: ' + e.message.slice(0, 80))); await warte(2500); }
        z.warenkorbUeberLeiste = { vor, nach: await zaehle() };
        // (b) Haupt-Kaufknopf im Produktformular (ins Bild holen, dann klicken) — der eigentliche Kaufweg
        const kauf = p.locator('product-form-component [ref="addToCartButton"]').first();
        await kauf.scrollIntoViewIfNeeded().catch(() => {}); await warte(800);
        await kauf.click({ timeout: 8000 }).catch((e) => fehler.push('Klick Kaufknopf: ' + e.message.slice(0, 80)));
        await warte(3000);
        const nach = await zaehle();
        z.warenkorb = { vor: z.warenkorbUeberLeiste.nach, nach };
        // Warenkorbseite: Cookie-Banner offen (frischer Kontext), «Zur Kasse» frei?
        if (nach > 0) {
          await warte(10000);
          const rc = await p.goto('https://luxestyle.ch/cart', { waitUntil: 'load', timeout: 90000 }).catch(() => null);
          z.cartStatus = rc ? rc.status() : 'FEHLER';
          if (rc && rc.status() === 200) {
            await warte(5000);
            z.cart = await p.evaluate(() => {
              const b = document.getElementById('lx-cookie-banner'); const bb = b ? b.getBoundingClientRect() : null;
              const k = document.querySelector('button[name="checkout"], #checkout'); const kb = k ? k.getBoundingClientRect() : null;
              let frei = null;
              if (kb) { frei = 0; for (const [fx, fy] of [[.5, .5], [.15, .5], [.85, .5], [.5, .2], [.5, .8]]) { const x = kb.left + kb.width * fx, y = kb.top + kb.height * fy; if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) continue; const e = document.elementFromPoint(x, y); if (e && (e === k || k.contains(e))) frei++; } }
              return { banner: bb && getComputedStyle(b).display !== 'none' ? { top: Math.round(bb.top), bottom: Math.round(bb.bottom) } : 'nicht sichtbar', knopf: kb ? { top: Math.round(kb.top), bottom: Math.round(kb.bottom) } : null, freiVon5: frei, styleBlock: !!document.getElementById('lx-cookie-oben-cart-0312') };
            });
          }
        }
      }
      z.jsFehler = fehler.slice(0, 3);
      await p.evaluate(() => fetch('/cart/clear.js', { method: 'POST' })).catch(() => {});
      await ctx.close();
      break;
    }
    ergebnis.push(z);
    await warte(10000);
  }
} finally { await browser.close(); }
console.log(JSON.stringify(ergebnis, null, 1));
