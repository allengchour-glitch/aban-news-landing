import { starte } from '../../tools/browser.mjs';
import fs from 'node:fs';
const SP = process.argv[2]; const css = fs.readFileSync(SP + '/knopf.css', 'utf8');
const INJ = process.env.INJ === '1';
const faelle = [['', 'kristall-set-3-teilig'], ['', 'rizinusol-wickel-wiederverwendbar-bauch-nacken'], ['fr/', 'kristall-set-3-teilig'], ['fr/', 'rizinusol-wickel-wiederverwendbar-bauch-nacken'], ['', 'schwarzer-langmantel-mit-fellkragen-602100']];
const messen = () => {
  const q = (s) => document.querySelector(s);
  const r = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return [Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height)]; };
  const host = q('sticky-add-to-cart'), bar = q('.sticky-add-to-cart__bar'), btn = q('.sticky-add-to-cart__button'), t = q('.sticky-add-to-cart__title');
  const inh = btn && btn.querySelector('.add-to-cart-text__content');
  const ps = inh ? getComputedStyle(inh, '::before').content : null;
  return { stuck: bar && bar.dataset.stuck, leiste: host && host.dataset.lxLeiste, waehlen: host && host.dataset.lxWaehlen, bar: r(bar), titel: r(t), titelSicht: t ? getComputedStyle(t).display : null,
    preis: r(q('.sticky-add-to-cart__price')), btn: r(btn), btnText: inh ? (getComputedStyle(inh).clip !== 'auto' && inh.getBoundingClientRect().width < 3 ? '(versteckt)' : ps) : null,
    icon: btn && btn.querySelector('.add-to-cart-icon') ? getComputedStyle(btn.querySelector('.add-to-cart-icon')).display : null, scrollW: document.documentElement.scrollWidth };
};
const b = await starte();
for (const w of [390, 360]) for (const [pre, h] of faelle) {
  const ctx = await b.newContext({ viewport: { width: w, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  await ctx.addInitScript(() => { try { localStorage.setItem('lx_cookie_consent_v1', 'accepted'); } catch (e) {} });
  const p = await ctx.newPage();
  try {
    await p.goto('https://luxestyle.ch/' + pre + 'products/' + h, { waitUntil: 'load', timeout: 90000 });
    await p.waitForTimeout(4000);
    if (INJ) await p.addStyleTag({ content: css });
    await p.waitForTimeout(300);
    const m = await p.evaluate(messen);
    let m2 = null;
    if (m.waehlen === 'true') { await p.evaluate(() => document.querySelector('sticky-add-to-cart').dataset.lxWaehlen = 'false'); await p.waitForTimeout(200); m2 = await p.evaluate(messen); }
    console.log(JSON.stringify({ w, pre, h: h.slice(0, 24), ...m, nachWahl: m2 && { btn: m2.btn, btnText: m2.btnText, titel: m2.titel } }));
    await p.screenshot({ path: `${SP}/shot_${INJ ? 'nach' : 'vor'}_${w}_${pre.replace('/', '')}${h.slice(0, 12)}.png`, clip: { x: 0, y: 844 - 110, width: w, height: 110 } });
  } catch (e) { console.log(w, h, 'FEHLER', e.message.slice(0, 100)); }
  await ctx.close();
}
await b.close();
