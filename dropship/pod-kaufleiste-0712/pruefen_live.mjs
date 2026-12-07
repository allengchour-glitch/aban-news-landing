// Prüft die klebende Handy-Leiste LX-KAUFLEISTE-POD-0712 am LIVE-Shop im echten Browser (390×844; ein Desktop-Lauf 1440×900).
//   node dropship/pod-kaufleiste-0712/pruefen_live.mjs [/products/<handle> …]    (Vorgabe: die vier Selbstgestalten-Seiten + Gegenproben)
// Je Seite: (1) Marke im ausgelieferten HTML? (2) Leiste sichtbar, fixed, z-index 4, Knopf antippbar (elementFromPoint), nichts liegt über dem Inhalt der Leiste
// (3) Kollision mit Hilfe-Knopf #luxas / Cookie-Banner / Wunschlisten-Hinweis gemessen (4) Gestalter im Bild → Leiste weg, dahinter wieder da, Seitenende → weg
// (5) Tipp auf den Knopf springt zum Gestalter. Gegenproben: normale Produktseite (keine Leiste, Theme-Leiste wie bisher), gesperrte Personalisierung (keine Leiste), Desktop (keine Leiste).
// FEINSCAN=erste (Vorgabe) | alle | aus: Feinscan alle 20 px auf der ersten / allen Seiten (je ≈ 60 s).
// Bot-Schutz des Shops: ≥ 10 s Abstand zwischen Seitenaufrufen; bei 429/403 100 s Pause und ein zweiter Versuch. Legt nichts in den Warenkorb.
// Hinweis: von der Cloud-IP kommt die öffentliche Seite teils aus einem älteren Zwischenspeicher. Fehlt die Marke, steht in der Ausgabe «MARKE FEHLT» —
// dann mit ?preview_theme_id=<MAIN> oder WebFetch gegenprüfen, nicht auf die Layoutzahlen vertrauen.
import { starte } from '../../tools/browser.mjs';

const ZIELE = [
  { pfad: '/products/shirt-zum-selbstgestalten', erwartung: 'leiste' },
  { pfad: '/products/tasse-zum-selbstgestalten', erwartung: 'leiste' },
  { pfad: '/products/unisex-hoodie-selbst-gestalten', erwartung: 'leiste' },
  { pfad: '/products/spiral-notizbuch-selbst-gestalten', erwartung: 'leiste' },
  { pfad: '/products/magnet-zum-selbstgestalten', erwartung: 'keine-gesperrt' },
  { pfad: '/products/schwarzer-langmantel-mit-fellkragen-602100', erwartung: 'keine-normal' },
];
const args = process.argv.slice(2).filter((a) => a.startsWith('/'));
const liste = args.length ? args.map((pfad) => ({ pfad, erwartung: 'leiste' })) : ZIELE;
const warte = (ms) => new Promise((r) => setTimeout(r, ms));
const cb = process.env.CACHEBUSTER ? `?lxk=${Date.now()}` : '';

const messen = (p) => p.evaluate(() => {
  const r = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return { x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height), b: Math.round(b.bottom), r: Math.round(b.right) }; };
  const bar = document.querySelector('.lspod-leiste'), btn = document.querySelector('.lspod-leiste__button'), preis = document.querySelector('.lspod-leiste__betrag');
  const cs = bar ? getComputedStyle(bar) : null;
  const treffer = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); const t = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2); return t ? (t.closest('.lspod-leiste') ? 'leiste' : t.tagName.toLowerCase() + (t.id ? '#' + t.id : '')) : null; };
  const luxas = document.querySelector('#luxas .luxas-btn') || document.querySelector('#luxas');
  const banner = document.querySelector('#lx-cookie-banner');
  const R = { bar: r(bar), btn: r(btn), luxas: luxas && luxas.getClientRects().length ? r(luxas) : null, banner: banner && getComputedStyle(banner).display !== 'none' ? r(banner) : null };
  const ueber = (a, b) => !!(a && b && !(a.r <= b.x || b.r <= a.x || a.b <= b.y || b.b <= a.y));
  const th = document.querySelector('.sticky-add-to-cart__bar');
  return {
    scrollY: Math.round(scrollY), marke: document.documentElement.outerHTML.includes('LX-KAUFLEISTE-POD-0712'), hatLeiste: !!bar,
    aus: document.documentElement.hasAttribute('data-lspod-aus'), sicht: cs ? `${cs.display}/${cs.visibility}` : null, pos: cs?.position, z: cs?.zIndex,
    bar: R.bar, btn: R.btn, preis: preis ? preis.innerText.trim() : null, knopfText: btn ? btn.innerText.trim() : null,
    knopfTreffer: treffer(btn), preisTreffer: treffer(preis), luxas: R.luxas, banner: R.banner,
    inhaltKollidiertLuxas: ueber(R.btn, R.luxas), leisteUeberBanner: ueber(R.bar, R.banner), breite: document.documentElement.scrollWidth,
    themeLeiste: th ? th.dataset.stuck : 'keine', designzwang: !!document.querySelector('.lspod-designzwang'), blockiert: !!document.querySelector('.lspod-v63-blocked'),
  };
});
const z = (s) => JSON.stringify(s);

// Feinscan: alle 20 px durch die Seite; an jeder Stelle, an der die Leiste sichtbar ist, darf über ihr (ausser dem Hilfe-Knopf) nichts anderes liegen.
// Anlass 07.12.2026: bei z-index 3 lag der Merken-Knopf (.lux-wish--pdp, z-index 3, im Dokument später) über der Leiste und nahm Tipps weg; ein grober Durchlauf (alle 350 px) fand das nicht.
// Ohne Übergangsanimationen (reducedMotion), sonst zeigt das Ein-/Ausblenden kurz fremde Elemente.
const feinscan = (p, schritt = 20) => p.evaluate(async (schritt) => {
  const bar = document.querySelector('.lspod-leiste'); const hoehe = document.documentElement.scrollHeight;
  const beschr = (e) => { const s = getComputedStyle(e); return e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '') + ` [${s.position} z=${s.zIndex}]`; };
  let sichtbar = 0, versteckt = 0; const schlecht = new Map();
  for (let y = 0; y < hoehe; y += schritt) {
    window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 90));
    const cs = getComputedStyle(bar); if (cs.display === 'none' || cs.visibility === 'hidden') { versteckt++; continue; }
    sichtbar++; const b = bar.getBoundingClientRect();
    for (const x of [10, 40, 80, 130, 200, 260, 310]) for (const f of [0.1, 0.4, 0.75, 0.95]) {
      const e0 = document.elementsFromPoint(x, b.top + b.height * f)[0]; if (!e0 || e0.closest('.lspod-leiste') || e0.closest('#luxas')) continue;
      const k = beschr(e0); const w = schlecht.get(k) || { treffer: 0, ersteScrollY: Math.round(scrollY) }; w.treffer++; schlecht.set(k, w);
    }
  }
  window.scrollTo(0, 0);
  return { hoehe, sichtbar, versteckt, schlecht: [...schlecht.entries()].map(([element, v]) => ({ element, ...v })) };
}, schritt);
const FEIN = process.env.FEINSCAN || 'erste';   // erste | alle | aus

const befunde = []; const ok = (name, b, detail = '') => { if (!b) befunde.push(`${name}${detail ? ' — ' + detail : ''}`); return b; };
const browser = await starte();
try {
  let erste = true;
  for (const ziel of liste) {
    if (!erste) await warte(10000); erste = false;
    let p, ctx, status;
    for (let versuch = 1; versuch <= 2; versuch++) {
      ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
      p = await ctx.newPage(); const fehler = []; p.on('pageerror', (e) => fehler.push(String(e).slice(0, 160))); p.__fehler = fehler;
      const antwort = await p.goto('https://luxestyle.ch' + ziel.pfad + cb, { waitUntil: 'load', timeout: 90000 }).catch(() => null);
      status = antwort ? antwort.status() : 'FEHLER';
      if (status === 429 || status === 403 || status === 'FEHLER') { await ctx.close(); await warte(100000); continue; }
      break;
    }
    await p.waitForTimeout(4000);
    const a = await messen(p);
    console.log(`\n== ${ziel.pfad} (HTTP ${status}, erwartet: ${ziel.erwartung})`);
    if (ziel.erwartung !== 'leiste') {
      console.log('  oben ' + z({ hatLeiste: a.hatLeiste, marke: a.marke, themeLeiste: a.themeLeiste, designzwang: a.designzwang, blockiert: a.blockiert }));
      ok(`${ziel.pfad}: darf KEINE .lspod-leiste haben`, !a.hatLeiste);
      if (ziel.erwartung === 'keine-normal') ok(`${ziel.pfad}: Theme-Kaufleiste wie bisher (data-stuck=true)`, a.themeLeiste === 'true', 'stuck=' + a.themeLeiste);
      await ctx.close(); continue;
    }
    console.log('  A oben ' + z(a));
    if (!ok(`${ziel.pfad}: Marke im ausgelieferten HTML`, a.marke, 'MARKE FEHLT (Zwischenspeicher? mit ?preview_theme_id oder WebFetch gegenprüfen)')) { await ctx.close(); continue; }
    ok(`${ziel.pfad}: Leiste da`, a.hatLeiste);
    ok(`${ziel.pfad}: Leiste sichtbar im ersten Bildschirm, am unteren Rand`, a.sicht === 'flex/visible' && a.bar && a.bar.b === 844 && a.bar.y > 700, z(a.bar));
    ok(`${ziel.pfad}: fixed, z-index 4 (über den Merken-Knöpfen 3, unter dem Hilfe-Knopf 5)`, a.pos === 'fixed' && a.z === '4', `${a.pos}/${a.z}`);
    ok(`${ziel.pfad}: Preis steht in der Leiste`, /CHF\s?\d/.test(a.preis || ''), a.preis);
    ok(`${ziel.pfad}: Knopf antippbar (liegt oben)`, a.knopfTreffer === 'leiste', a.knopfTreffer);
    ok(`${ziel.pfad}: Preis liegt oben`, a.preisTreffer === 'leiste', a.preisTreffer);
    ok(`${ziel.pfad}: Inhalt der Leiste kollidiert nicht mit dem Hilfe-Knopf`, !a.inhaltKollidiertLuxas, z({ btn: a.btn, luxas: a.luxas }));
    ok(`${ziel.pfad}: keine waagrechte Verschiebung`, a.breite === 390, 'scrollWidth ' + a.breite);
    ok(`${ziel.pfad}: Knopf mindestens 44 px hoch`, a.btn && a.btn.h >= 44, z(a.btn));
    // B Gestalter im Bild → weg
    const ds = await p.evaluate(() => { const d = document.getElementById('lspod-start') || document.querySelector('.lspod-designer-v6'); if (!d) return null; const t = d.getBoundingClientRect().top + scrollY; window.scrollTo(0, t - 100); return Math.round(t); });
    await p.waitForTimeout(900);
    const b = await messen(p); console.log('  B Gestalter im Bild (Oberkante ' + ds + ') ' + z({ aus: b.aus, sicht: b.sicht, scrollY: b.scrollY }));
    ok(`${ziel.pfad}: Gestalter im Bild → Leiste ausgeblendet`, b.aus === true && /hidden/.test(b.sicht || ''), z({ aus: b.aus, sicht: b.sicht }));
    // C dahinter wieder da
    await p.evaluate(() => { const d = document.getElementById('lspod-start') || document.querySelector('.lspod-designer-v6'); const r = d.getBoundingClientRect(); window.scrollTo(0, r.bottom + scrollY + 40); });
    await p.waitForTimeout(900);
    const c = await messen(p); console.log('  C hinter dem Gestalter ' + z({ aus: c.aus, sicht: c.sicht, knopfTreffer: c.knopfTreffer, bar: c.bar, banner: c.banner, ueberBanner: c.leisteUeberBanner }));
    ok(`${ziel.pfad}: hinter dem Gestalter wieder sichtbar und antippbar`, c.aus === false && c.knopfTreffer === 'leiste', z({ aus: c.aus, t: c.knopfTreffer }));
    ok(`${ziel.pfad}: Leiste liegt nicht auf dem Cookie-Banner`, !c.leisteUeberBanner, z({ bar: c.bar, banner: c.banner }));
    // D Seitenende → weg
    await p.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight)); await p.waitForTimeout(900);
    const d = await messen(p); console.log('  D Seitenende ' + z({ aus: d.aus, sicht: d.sicht }));
    ok(`${ziel.pfad}: am Seitenende ausgeblendet (verdeckt die Fusszeile nicht)`, d.aus === true && /hidden/.test(d.sicht || ''), z({ aus: d.aus, sicht: d.sicht }));
    // E Tipp springt zum Gestalter
    await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(700);
    await p.locator('.lspod-leiste__button').tap({ timeout: 8000 }).catch((e) => befunde.push(`${ziel.pfad}: Tipp misslungen ${String(e).slice(0, 80)}`));
    await p.waitForTimeout(1800);
    const e = await p.evaluate(() => { const d = document.getElementById('lspod-start') || document.querySelector('.lspod-designer-v6'); return { top: d ? Math.round(d.getBoundingClientRect().top) : null, hash: location.hash }; });
    console.log('  E nach Tipp ' + z(e));
    ok(`${ziel.pfad}: Tipp springt zum Gestalter (Oberkante im Bild)`, e.top !== null && e.top >= -40 && e.top < 400, z(e));
    if (FEIN === 'alle' || (FEIN === 'erste' && ziel === liste[0])) {
      await p.emulateMedia({ reducedMotion: 'reduce' }); await p.waitForTimeout(300);
      await p.evaluate(async () => { for (let y = 0; y < document.documentElement.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 100)); } window.scrollTo(0, 0); });
      await p.waitForTimeout(1200);
      const f = await feinscan(p); console.log('  F Feinscan alle 20 px ' + z(f));
      ok(`${ziel.pfad}: Feinscan — nichts Fremdes über der sichtbaren Leiste`, f.schlecht.length === 0 && f.sichtbar > 20, z(f.schlecht) + ' sichtbar=' + f.sichtbar);
    }
    if (p.__fehler.length) console.log('  Seitenfehler: ' + p.__fehler.join(' | '));
    ok(`${ziel.pfad}: keine JavaScript-Fehler der Seite`, p.__fehler.length === 0, p.__fehler.join(' | '));
    await ctx.close();
  }
  // Desktop-Gegenprobe
  await warte(10000);
  const dctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const dp = await dctx.newPage();
  await dp.goto('https://luxestyle.ch/products/shirt-zum-selbstgestalten' + cb, { waitUntil: 'load', timeout: 90000 }).catch(() => null); await dp.waitForTimeout(3500);
  const dm = await messen(dp); console.log('\n== Desktop 1440×900 ' + z({ hatLeiste: dm.hatLeiste, sicht: dm.sicht, marke: dm.marke }));
  ok('Desktop: Leiste nicht sichtbar (display:none)', dm.hatLeiste ? /^none/.test(dm.sicht || '') : false, z(dm.sicht));
  await dctx.close();
} finally { await browser.close(); }
console.log(befunde.length ? `\nBEFUNDE (${befunde.length}):\n - ` + befunde.join('\n - ') : '\nALLE PRÜFUNGEN BESTANDEN');
process.exit(befunde.length ? 1 : 0);
