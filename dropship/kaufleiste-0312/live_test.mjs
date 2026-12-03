// Echtprobe der Handy-Kaufleiste (LX-KAUFLEISTE-0312) gegen die LIVE-Seite — nur eigene, isolierte Browser-Kontexte (Warenkorb = Cookie dieses Kontexts), nichts wird bestellt.
//   /opt/node22/bin/node dropship/kaufleiste-0312/live_test.mjs <breite> <handle> [<handle> …]
//   PRE=fr/  → französische Seite (/fr/products/…), erwartet «Choisir»;  WAHL=bildwahl  → eigene Wahl über die Bild-Knöpfe (.lx-bildwahl__knopf) statt Radio/Select;  SHOT=ordner → Bildausschnitt der Leiste je Seite
// Urteil je Seite (Zeile «URTEIL»): Leiste ≤ 68 px, Knopf «Auswählen» vor der Wahl, 1 Tipp springt nur (Warenkorb bleibt 0), nach eigener Wahl legt 1 Tipp ein (0 → 1), kein Seitwärts-Scrollen.
import { starte } from '/home/user/aban-news-landing/tools/browser.mjs';
import fs from 'node:fs';
const breite = +process.argv[2] || 390;
const handles = process.argv.slice(3);
const SHOT = process.env.SHOT || '';
if (SHOT) fs.mkdirSync(SHOT, { recursive: true });
const messen = () => {
  const q = (s) => document.querySelector(s);
  const r = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return [Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height)]; };
  const host = q('sticky-add-to-cart'), bar = q('.sticky-add-to-cart__bar'), v = q('.sticky-add-to-cart__variant'), btn = q('.sticky-add-to-cart__button');
  const inh = btn ? btn.querySelector('.add-to-cart-text__content') : null;
  const pseudo = inh ? getComputedStyle(inh, '::before').content : null;
  const icon = btn ? btn.querySelector('.add-to-cart-icon') : null;
  const t = q('.sticky-add-to-cart__title');
  return {
    stuck: bar ? bar.dataset.stuck : null, leiste: host ? host.dataset.lxLeiste ?? null : null, waehlen: host ? host.dataset.lxWaehlen ?? null : null, avail: host ? host.dataset.variantAvailable : null,
    lang: document.documentElement.lang, bar: r(bar), variant: r(v), variantText: v ? v.innerText.trim() : null, kuerzt: v ? v.scrollWidth > v.clientWidth + 1 : null,
    titelSichtbar: t ? getComputedStyle(t).display !== 'none' : null, price: r(q('.sticky-add-to-cart__price')), btn: r(btn), btnText: btn ? btn.innerText.trim() : null,
    btnPseudo: pseudo, iconSichtbar: icon ? getComputedStyle(icon).display !== 'none' : null, scrollY: Math.round(scrollY), scrollW: document.documentElement.scrollWidth, innerW: innerWidth,
  };
};
const cartN = (p) => p.evaluate(() => fetch('/cart.js').then((r) => r.json()).then((c) => c.item_count));
const browser = await starte();
async function neueSeite(handle) {
  const ctx = await browser.newContext({ viewport: { width: breite, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  await ctx.addInitScript(() => { try { localStorage.setItem('lx_cookie_consent_v1', 'accepted'); } catch (e) {} });
  const seite = await ctx.newPage();
  await seite.goto('https://luxestyle.ch/' + (process.env.PRE || '') + 'products/' + handle, { waitUntil: 'load', timeout: 90000 });
  await seite.waitForTimeout(4500);
  return { ctx, seite };
}
for (const h of handles) {
  try {
    // A: Leiste sofort antippen (ohne eigene Wahl)
    let { ctx, seite } = await neueSeite(h);
    const m0 = await seite.evaluate(messen);
    const c0 = await cartN(seite);
    if (SHOT) await seite.screenshot({ path: `${SHOT}/${breite}_${h.slice(0, 22)}_vor.png`, clip: { x: 0, y: 844 - 200, width: breite, height: 200 } });
    let tap = 'kein Knopf';
    if (m0.btn && m0.stuck === 'true') { await seite.touchscreen.tap(m0.btn[0] + m0.btn[2] / 2, m0.btn[1] + m0.btn[3] / 2); await seite.waitForTimeout(1800); tap = 'ok'; }
    const m1 = await seite.evaluate(messen); const c1 = await cartN(seite);
    await ctx.close();
    // B: erst selbst eine Ausführung wählen, dann die Leiste antippen
    ({ ctx, seite } = await neueSeite(h));
    const art = process.env.WAHL || 'radio';
    let picked = 'keine Auswahl';
    for (let versuch = 0; versuch < 4; versuch++) {
      picked = await seite.evaluate(([art, versuch]) => {
        if (art === 'bildwahl') {
          const k = [...document.querySelectorAll('.lx-bildwahl__knopf')].filter((x) => !/active|selected|aktiv/.test(x.className) && x.getAttribute('aria-pressed') !== 'true' && x.getAttribute('aria-checked') !== 'true');
          const el = k[versuch]; if (!el) return 'keine Bildwahl'; el.click(); return 'bildwahl:' + el.innerText.trim().slice(0, 20);
        }
        const rs = [...document.querySelectorAll('variant-picker input[type="radio"]:not(:checked):not(:disabled)')];
        const inp = rs[versuch]; const sel = document.querySelector('variant-picker select');
        if (!inp && sel) { sel.selectedIndex = Math.min(sel.options.length - 1, versuch + 1); sel.dispatchEvent(new Event('change', { bubbles: true })); return 'select:' + sel.options[sel.selectedIndex].text.slice(0, 20); }
        if (!inp) return 'keine Auswahl';
        const lab = inp.closest('label') || document.querySelector(`label[for="${inp.id}"]`);
        (lab || inp).click(); return 'radio:' + ((lab && lab.innerText) || inp.value || '').trim().slice(0, 30);
      }, [art, versuch]);
      if (/^keine/.test(picked)) break;
      await seite.waitForTimeout(2200);
      const av = await seite.evaluate(() => { const e = document.querySelector('sticky-add-to-cart'); return e ? e.dataset.variantAvailable : null; });
      if (av === 'true') break;
    }
    await seite.waitForTimeout(400);
    const m2 = await seite.evaluate(messen); const c2 = await cartN(seite);
    if (SHOT) await seite.screenshot({ path: `${SHOT}/${breite}_${h.slice(0, 22)}_nachwahl.png`, clip: { x: 0, y: 844 - 200, width: breite, height: 200 } });
    let tap2 = 'kein Knopf';
    if (m2.btn && m2.stuck === 'true' && m2.avail === 'true') { await seite.touchscreen.tap(m2.btn[0] + m2.btn[2] / 2, m2.btn[1] + m2.btn[3] / 2); await seite.waitForTimeout(2600); tap2 = 'ok'; }
    const m3 = await seite.evaluate(messen); const c3 = await cartN(seite);
    await ctx.close();
    console.log(JSON.stringify({ breite, h, vor: m0, cart0: c0, tap, nachTipp: { scrollY: m1.scrollY, stuck: m1.stuck }, cart1: c1, wahl: picked, nachWahl: { waehlen: m2.waehlen, btnPseudo: m2.btnPseudo, iconSichtbar: m2.iconSichtbar, bar: m2.bar, variantText: m2.variantText, avail: m2.avail }, cart2: c2, tap2, nachTipp2: { scrollY: m3.scrollY }, cart3: c3 }));
    // Urteil
    const f = [];
    const rizinus = /rizinusol-wickel/.test(h);
    if (rizinus) { if (m0.leiste !== 'aus') f.push(`Rizinus: leiste=${m0.leiste} (soll aus)`); }
    else {
      if (m0.leiste !== 'an') f.push(`leiste=${m0.leiste} (soll an — Liquid beim Besucher noch nicht neu?)`);
      if (m0.bar && m0.bar[3] > 68) f.push(`Leiste ${m0.bar[3]} px hoch (soll ≤ 68)`);
      if (m0.scrollW > m0.innerW + 1) f.push(`Seitwärts-Scrollen ${m0.scrollW} > ${m0.innerW}`);
      const mitWahl = m0.waehlen === 'true';
      if (mitWahl) {
        const erwartet = /^fr/i.test(m0.lang) ? 'Choisir' : 'Auswählen';
        if (!(m0.btnPseudo || '').includes(erwartet)) f.push(`Knopftext ${m0.btnPseudo} (soll «${erwartet}»)`);
        if (m0.iconSichtbar) f.push('Warenkorb-Symbol sichtbar vor der Wahl');
        if (c1 !== c0) f.push(`erster Tipp legte ein (${c0} → ${c1}) statt zu springen`);
        if (m1.scrollY === m0.scrollY) f.push('erster Tipp sprang nicht zur Auswahl');
        if (!/^keine/.test(picked) && tap2 === 'ok') {
          if (m2.waehlen !== 'false') f.push(`nach eigener Wahl waehlen=${m2.waehlen} (soll false)`);
          if (c3 !== c2 + 1) f.push(`Tipp nach eigener Wahl: Warenkorb ${c2} → ${c3} (soll +1)`);
        } else f.push(`eigene Wahl nicht prüfbar (${picked}, tap2 ${tap2})`);
      } else if (m0.waehlen === 'false' || m0.waehlen === null) {
        // Produkt ohne Auswahl: Symbol bleibt, Tipp legt direkt ein
        if (m0.waehlen === 'true') f.push('Einzelprodukt zeigt Auswählen');
        if (m0.btn && m0.stuck === 'true' && c1 !== c0 + 1) f.push(`Einzelprodukt: Tipp legte nicht ein (${c0} → ${c1})`);
      }
    }
    console.log(`URTEIL ${breite} ${h}: ${f.length ? '✗ ' + f.join(' · ') : '✓'}`);
  } catch (e) { console.log('FEHLER', h, String(e).slice(0, 200)); }
}
await browser.close();
console.log('FERTIG');
