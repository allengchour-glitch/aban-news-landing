// Echtprobe fr_cookie_0312 (LX-FR-COOKIE-0312): Cookie-Banner französisch auf /fr/, deutsch auf /, passt einzeilig aufs Handy, Annehmen funktioniert.
//   /opt/node22/bin/node dropship/kaufleiste-0312/cookie_fr_test.mjs [breite]
import { starte } from '/home/user/aban-news-landing/tools/browser.mjs';
const breite = +process.argv[2] || 390;
const b = await starte();
for (const [u, erwartetFr] of [['https://luxestyle.ch/fr/', true], ['https://luxestyle.ch/', false]]) {
  const ctx = await b.newContext({ viewport: { width: breite, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  await p.goto(u, { waitUntil: 'load', timeout: 90000 });
  await p.waitForTimeout(3500);
  const z = await p.evaluate(() => {
    const e = document.getElementById('lx-cookie-banner'); if (!e) return null;
    const r = (x) => { const q = x.getBoundingClientRect(); return [Math.round(q.x), Math.round(q.y), Math.round(q.width), Math.round(q.height)]; };
    const bt = [...e.querySelectorAll('button')].map((x) => ({ t: x.innerText.trim(), r: r(x) }));
    return { lang: document.documentElement.lang, text: e.innerText.replace(/\s+/g, ' ').trim(), banner: r(e), anzeige: getComputedStyle(e).display, knoepfe: bt, scrollW: document.documentElement.scrollWidth, innerW: innerWidth };
  });
  await p.screenshot({ path: `/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/wf0312/cookie_${erwartetFr ? 'fr' : 'de'}_${breite}.png`, clip: { x: 0, y: 844 - 160, width: breite, height: 160 } });
  console.log(u.slice(20) || '/', JSON.stringify(z));
  const f = [];
  if (!z) f.push('kein Banner');
  else {
    const fr = /^fr/i.test(z.lang);
    if (fr !== erwartetFr) f.push(`Sprache ${z.lang}`);
    const kn = z.knoepfe.map((k) => k.t);
    if (erwartetFr ? !(kn.includes('Refuser') && kn.includes('Tout accepter')) : !(kn.includes('Nur notwendige') && kn.includes('Alle akzeptieren'))) f.push(`Knöpfe ${kn}`);
    if (erwartetFr && /Nur notwendige|Alle akzeptieren|Wir nutzen|Cookie-Richtlinie/.test(z.text)) f.push('deutscher Rest im französischen Banner');
    if (!erwartetFr && /Refuser|Tout accepter|Nous utilisons/.test(z.text)) f.push('französischer Text im deutschen Banner');
    if (z.banner[3] > 70 && breite < 500) f.push(`Banner ${z.banner[3]} px hoch (Handy soll einzeilig ≤ 70 bleiben)`);
    if (z.scrollW > z.innerW + 1) f.push(`Seitwärts-Scrollen ${z.scrollW} > ${z.innerW}`);
    if (z.knoepfe.some((k) => k.r[0] + k.r[2] > breite)) f.push('Knopf ragt über den Rand');
    // Annehmen
    await p.evaluate(() => { const k = [...document.querySelectorAll('#lx-cookie-banner button')].pop(); k.click(); });
    await p.waitForTimeout(800);
    const nach = await p.evaluate(() => ({ anzeige: getComputedStyle(document.getElementById('lx-cookie-banner')).display, key: (() => { try { return localStorage.getItem('lx_cookie_consent_v1'); } catch (e) { return 'x'; } })() }));
    if (nach.anzeige !== 'none') f.push(`Banner nach «Alle akzeptieren» noch da (${nach.anzeige})`);
    let wahl = null; try { wahl = JSON.parse(nach.key).choice; } catch (e) { wahl = nach.key; }
    if (wahl !== 'all') f.push(`Einwilligung nicht gespeichert (${nach.key})`);
  }
  console.log(`URTEIL ${breite} ${u.slice(20) || '/'}: ${f.length ? '✗ ' + f.join(' · ') : '✓'}`);
  await ctx.close();
}
await b.close();
