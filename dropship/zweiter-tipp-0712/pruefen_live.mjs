// Kaufleiste am Handy (assets/sticky-add-to-cart.js, A1 seit 03.12.): «zweiter Tipp legt die angezeigte Ausführung in den Warenkorb» — Messung im ECHTEN Browser
// (Handy 390×844, Touch, frischer Kontext je Seite), vorher UND nachher dieselbe Messung.
//   LABEL=vorher node dropship/zweiter-tipp-0712/pruefen_live.mjs [/products/<handle> …]    → messung_vorher.json
//   LABEL=nachher node dropship/zweiter-tipp-0712/pruefen_live.mjs                          → messung_nachher.json
//   LABEL=probe JS_DATEI=<lokale neue Fassung> node …     liefert die Datei NUR diesem Browser (page.route), schreibt nichts im Shop = Vorabtest (Fassung erzeugen: apply.mjs --ausgabe <datei>)
//   OUT_DIR=<ordner>  Ort der JSON-Datei (Vorgabe: dieser Ordner) · BILD_DIR=<ordner>  Bildschirmfotos (Vorgabe: keine) · ABSTAND=<Sekunden zwischen Seiten, Vorgabe 14>
// Seiten (Vorgabe): LED-Leuchte (hohe Auswahl: die Leiste bleibt nach Tipp 1 stehen), Halskette Rosée (10 Ausführungen), Cardigan (kurze Auswahl: nach Tipp 1 kommt der Hauptknopf ins Bild und die
//   Leiste tritt ab — gewollt), Rizinus-Wickel (Kontrolle, data-lx-leiste='aus': Verhalten darf sich NICHT ändern).
// Je Seite: 0 Ausgangslage · 1 Tipp 1 → Sprung zur Auswahl? Warenkorb unverändert? Knopftext · 2 (wenn die Leiste noch steht) Tipp 2 → Warenkorb 0 → 1 mit der angezeigten Ausführung?
//   3 nur nach Tipp 1: Leiste bei 360 und 320 px Breite (Knopf rechts bündig, nichts quer). Der Test-Warenkorb wird nach jeder Seite wieder geleert.
// Bot-Schutz des Shops: ≥ 10 s zwischen Seitenaufrufen, bei 429/403 100 s Pause und ein zweiter Versuch (die Test-IP wird mit anderen Wächtern geteilt: 429 kommt auch bei wenigen Aufrufen vor).
// Ergänzt 08.12.2026 (Sitzung nach dem Neustart): + Seite «pod» (Selbstgestalten-Shirt: POD-Leiste da, keine Theme-Leiste, kein Stil-Block) · + Pfad «Hochscrollen» bei kurzer Auswahl (die Leiste kommt zurück, Tipp 2 legt ein)
//   · + Szenario «eigene Wahl» (Tipp 1 → selbst eine andere Ausführung wählen → normaler Knopf, EIN Tipp legt GENAU diese ein; Regressionsprobe der Leiste vom 03.12.) · EIGENE_WAHL=1 (alle) oder EIGENE_WAHL=led,cardigan (nur Adressen mit diesen Teilen) auch für freie Seiten
//   · LOCALE=fr-CH für /fr/-Seiten (Standard-Browser en-US wird vom Shop von /fr/ auf die deutsche Seite umgeleitet: damit ist auch die alte «der Prüfer Layout sah /fr deutsch»-Beobachtung erklärt)
//   · am Ende «URTEIL»: grün/rot je Erwartung, Ausstieg 1 bei rot (auf dem ALTEN Code muss es rot sein = Mutationsprobe) · URTEIL_AUS=<messung_….json> urteilt nur über eine vorhandene Messdatei (keine Messung)
import { starte } from '../../tools/browser.mjs';
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';

const hier = path.dirname(fileURLToPath(import.meta.url));
const LABEL = process.env.LABEL || 'probe';
const ABSTAND = Number(process.env.ABSTAND || 14) * 1000;
const LOCALE = process.env.LOCALE || '';   // LOCALE=fr-CH für /fr/-Seiten (mit dem Standard en-US leitet der Shop /fr/ auf die deutsche Seite um, gemessen 08.12.)
const STANDARD = [
  { pfad: '/products/led-wasserwellen-projektionsleuchte-677504', art: 'hoch' },
  { pfad: '/products/halskette-rosee-kristall-tropfen-silber', art: 'hoch' },
  { pfad: '/products/cardigan-mit-kapuze-und-vier-knopfen-638100', art: 'kurz' },
  { pfad: '/products/rizinusol-wickel-wiederverwendbar-bauch-nacken', art: 'kontrolle' },
  { pfad: '/products/shirt-zum-selbstgestalten', art: 'pod' },   // Editor-Produkt (heilig): keine Theme-Leiste, POD-Leiste da, nichts vom Stil-Block
];
const args = process.argv.slice(2).filter((a) => a.startsWith('/'));
const SEITEN = args.length ? args.map((pfad) => ({ pfad, art: 'frei' })) : STANDARD;
const warte = (ms) => new Promise((r) => setTimeout(r, ms));
const OUT = process.env.OUT_DIR || hier;
const kurz = (pfad) => pfad.split('/').pop().slice(0, 18);

const lesen = (p) => p.evaluate(() => {
  const T = (e) => (e ? e.innerText.replace(/\s+/g, ' ').trim().slice(0, 120) : null);
  const host = document.querySelector('sticky-add-to-cart'); const bar = document.querySelector('.sticky-add-to-cart__bar');
  const knopf = document.querySelector('sticky-add-to-cart [ref="addToCartButton"]');
  const inhalt = knopf ? knopf.querySelector('.add-to-cart-text__content') : null;
  const pseudo = (x) => { if (!inhalt) return ''; const c = getComputedStyle(inhalt, x).content; return c && c !== 'none' && c !== 'normal' ? c.replace(/^"|"$/g, '') : ''; };
  const pk = document.querySelector('variant-picker'); const pb = pk ? pk.getBoundingClientRect() : null;
  const kopf = document.querySelector('header-component, header'); const kb = kopf ? kopf.getBoundingClientRect() : null;
  const kopfPos = kopf ? getComputedStyle(kopf).position : null; const oben = kopfPos === 'sticky' || kopfPos === 'fixed' ? (kb ? kb.bottom : 0) : 0;
  const bb = bar ? bar.getBoundingClientRect() : null; const unten = bb && bb.top < innerHeight ? bb.top : innerHeight;
  const sicht = pb ? Math.max(0, Math.min(pb.bottom, unten) - Math.max(pb.top, oben)) : 0;
  const hauptKnopf = document.querySelector('product-form-component [ref="addToCartButton"]'); const hk = hauptKnopf ? hauptKnopf.getBoundingClientRect() : null;
  const k2 = knopf ? knopf.getBoundingClientRect() : null;
  const preis = document.querySelector('.sticky-add-to-cart__price'); const pr = preis ? preis.getBoundingClientRect() : null;
  return {
    scrollY: Math.round(scrollY),
    leiste: { stuck: bar?.dataset.stuck ?? null, y: bb ? Math.round(bb.top) : null, h: bb ? Math.round(bb.height) : null, unten: bb ? Math.round(bb.bottom) : null },
    host: host ? { leiste: host.dataset.lxLeiste, waehlen: host.dataset.lxWaehlen ?? null, bereit: host.dataset.lxBereit ?? null, verfuegbar: host.dataset.variantAvailable, variantId: host.dataset.currentVariantId ?? null } : null,
    knopfText: T(knopf), knopfZeile1: pseudo('::before'), knopfZeile2: pseudo('::after'), knopfAria: knopf ? knopf.getAttribute('aria-label') : null,
    knopfBox: k2 ? { x: Math.round(k2.x), w: Math.round(k2.width), h: Math.round(k2.height), r: Math.round(k2.right) } : null,
    preisBox: pr ? { x: Math.round(pr.x), w: Math.round(pr.width), r: Math.round(pr.right) } : null,
    ausfuehrungInLeiste: T(document.querySelector('.sticky-add-to-cart__variant')), preisInLeiste: T(preis),
    gewaehlt: [...document.querySelectorAll('variant-picker input:checked')].map((r) => r.value),
    auswahl: pb ? { oben: Math.round(pb.top), hoehe: Math.round(pb.height), sichtbarPx: Math.round(sicht) } : null,
    bildwahl: (() => { const bw = document.querySelector('.lx-bildwahl'); if (!bw) return null; const r = bw.getBoundingClientRect(); return { oben: Math.round(r.top), hoehe: Math.round(r.height), sichtbarPx: Math.round(Math.max(0, Math.min(r.bottom, unten) - Math.max(r.top, oben))) }; })(),   // Bild-Knöpfe (LUX-BILDWAHL) der ersten Option
    hauptKnopfImBild: hk ? hk.top < innerHeight && hk.bottom > 0 : null,
    breite: document.documentElement.scrollWidth, fensterBreite: innerWidth,
  };
});
const warenkorb = (p) => p.evaluate(() => fetch('/cart.js').then((r) => r.json()).then((c) => ({ stueck: c.item_count, zeilen: c.items.map((i) => ({ titel: i.variant_title, id: i.variant_id, menge: i.quantity })) }))).catch(() => ({ stueck: -1, zeilen: [] }));

async function seite(browser, ziel) {
  const z = { pfad: ziel.pfad, art: ziel.art };
  for (let versuch = 1; versuch <= 2; versuch++) {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, ...(LOCALE ? { locale: LOCALE } : {}) });
    const p = await ctx.newPage(); const fehler = []; p.on('pageerror', (e) => fehler.push(String(e).slice(0, 200)));
    if (process.env.JS_DATEI) {   // Vorabtest: die geänderte Datei nur diesem Browser ausliefern
      const neu = fs.readFileSync(process.env.JS_DATEI, 'utf8');
      await p.route(/\/assets\/sticky-add-to-cart\.js/, (route) => route.fulfill({ status: 200, contentType: 'application/javascript; charset=utf-8', headers: { 'access-control-allow-origin': '*', 'cache-control': 'no-store' }, body: neu }));
    }
    const r = await p.goto('https://luxestyle.ch' + ziel.pfad, { waitUntil: 'load', timeout: 90000 }).catch(() => null);
    z.status = r ? r.status() : 'FEHLER';
    if (!r || r.status() === 429 || r.status() === 403) { await ctx.close(); await warte(100000); continue; }
    await p.waitForTimeout(4500);
    z.start = await lesen(p); z.warenkorbStart = await warenkorb(p);
    z.stilBlockDa = await p.evaluate(() => !!document.getElementById('lx-kaufleiste-zweiter-tipp-0712'));
    if (ziel.art === 'pod') {   // Selbstgestalten-Seite: nur messen, nichts antippen
      z.pod = await p.evaluate(() => {
        const b = document.querySelector('.lspod-leiste'); const kn = document.querySelector('.lspod-leiste__button'); const th = document.querySelector('.sticky-add-to-cart__bar');
        const r = b ? b.getBoundingClientRect() : null;
        return { podLeiste: !!b, podKnopf: kn ? kn.innerText.trim() : null, podY: r ? Math.round(r.top) : null, podUnten: r ? Math.round(r.bottom) : null,
          themeLeisteImDom: !!th, themeLeisteStuck: th ? th.dataset.stuck : null, stickyHost: !!document.querySelector('sticky-add-to-cart'), lxLeiste: document.querySelector('sticky-add-to-cart')?.dataset.lxLeiste ?? null,
          podMarke: document.documentElement.outerHTML.includes('LX-KAUFLEISTE-POD-0712'), designzwangLink: !!document.querySelector('a[href="#lspod-start"]'), breite: document.documentElement.scrollWidth };
      });
      z.jsFehler = fehler; await ctx.close(); break;
    }
    const knopf = p.locator('sticky-add-to-cart [ref="addToCartButton"]').first();
    const steht = async () => (await knopf.isVisible().catch(() => false)) && (await p.evaluate(() => document.querySelector('.sticky-add-to-cart__bar')?.dataset.stuck === 'true'));
    if (!(await steht())) { z.fehler = 'Leiste steht nicht'; z.jsFehler = fehler; await ctx.close(); break; }
    // Tipp 1
    await knopf.tap({ timeout: 8000 }).catch((e) => fehler.push('Tipp1: ' + e.message.split('\n')[0].slice(0, 100)));
    await p.waitForTimeout(2400);
    z.nachTipp1 = await lesen(p); z.warenkorbNachTipp1 = await warenkorb(p);
    z.stilBlockNachTipp1 = await p.evaluate(() => !!document.getElementById('lx-kaufleiste-zweiter-tipp-0712'));   // der Stil-Block entsteht erst beim ersten «bereit»
    if (process.env.BILD_DIR) await p.screenshot({ path: path.join(process.env.BILD_DIR, `zt_${LABEL}_${kurz(ziel.pfad)}_tipp1.png`) }).catch(() => {});
    // andere Fensterbreiten NACH Tipp 1 (gleiche Seite, nur das Fenster wird schmaler)
    if (z.nachTipp1.host?.bereit === 'true' && (await steht())) {   // Leiste bleibt nach Tipp 1 stehen (hohe Auswahl): schmalere Fenster messen
      z.breiten = {};
      for (const w of [360, 320]) {
        await p.setViewportSize({ width: w, height: 760 }); await p.waitForTimeout(700);
        const m = await lesen(p); m.leisteSichtbar = m.leiste.stuck === 'true';
        z.breiten[w] = { knopfBox: m.knopfBox, preisBox: m.preisBox, breite: m.breite, fensterBreite: m.fensterBreite, leiste: m.leiste, zeile1: m.knopfZeile1, zeile2: m.knopfZeile2, ueberlappt: !!(m.knopfBox && m.preisBox && m.preisBox.r > m.knopfBox.x), knopfRechtsBuendig: m.knopfBox ? m.knopfBox.r <= w : null };
        if (process.env.BILD_DIR) await p.screenshot({ path: path.join(process.env.BILD_DIR, `zt_${LABEL}_${kurz(ziel.pfad)}_${w}.png`), clip: { x: 0, y: 760 - 150, width: w, height: 150 } }).catch(() => {});
      }
      await p.setViewportSize({ width: 390, height: 844 }); await p.waitForTimeout(600);
    }
    // Tipp 2 — nur wenn die Leiste nach Tipp 1 noch steht
    z.leisteNachTipp1Steht = await steht();
    if (!z.leisteNachTipp1Steht && ziel.art !== 'kontrolle') {   // kurze Auswahl: die Leiste trat ab → wieder nach oben scrollen, die Leiste kommt zurück (Kaufknöpfe unter dem Bild) → Tipp 2 dort
      await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(2500);
      z.nachHochscrollen = await lesen(p); z.warenkorbNachHochscrollen = await warenkorb(p); z.leisteNachHochscrollenSteht = await steht();
      if (z.leisteNachHochscrollenSteht) {
        if (process.env.BILD_DIR) await p.screenshot({ path: path.join(process.env.BILD_DIR, `zt_${LABEL}_${kurz(ziel.pfad)}_hoch.png`) }).catch(() => {});
        await p.waitForTimeout(800);
        await knopf.tap({ timeout: 8000 }).catch((e) => fehler.push('TippHoch: ' + e.message.split('\n')[0].slice(0, 100)));
        await p.waitForTimeout(3000);
        z.nachTippHoch = await lesen(p); z.warenkorbNachTippHoch = await warenkorb(p);
      }
    }
    if (z.leisteNachTipp1Steht) {
      await knopf.tap({ timeout: 8000 }).catch((e) => fehler.push('Tipp2: ' + e.message.split('\n')[0].slice(0, 100)));
      await p.waitForTimeout(3000);
      z.nachTipp2 = await lesen(p); z.warenkorbNachTipp2 = await warenkorb(p);
      if (process.env.BILD_DIR) await p.screenshot({ path: path.join(process.env.BILD_DIR, `zt_${LABEL}_${kurz(ziel.pfad)}_tipp2.png`) }).catch(() => {});
    }
    await p.evaluate(() => fetch('/cart/clear.js', { method: 'POST' })).catch(() => {});
    z.warenkorbGeleert = (await warenkorb(p)).stueck;
    z.jsFehler = fehler;
    await ctx.close();
    break;
  }
  return z;
}

// Regressionsprobe des bestehenden Verhaltens (A1, 03.12.): Tipp 1 → die Besucherin wählt SELBST eine andere Ausführung → die Leiste verhält sich wie bisher
// (kein Zustand «bereit», normaler Knopf) und EIN Tipp legt GENAU die gewählte Ausführung ein (0 → 1). Steht die Leiste nach der Wahl nicht (Hauptknopf im Bild), zählt der Hauptknopf der Seite.
async function eigeneWahl(browser, ziel) {
  const z = { pfad: ziel.pfad, art: ziel.art, szenario: 'eigene Wahl nach Tipp 1' };
  for (let versuch = 1; versuch <= 2; versuch++) {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, ...(LOCALE ? { locale: LOCALE } : {}) });
    const p = await ctx.newPage(); const fehler = []; p.on('pageerror', (e) => fehler.push(String(e).slice(0, 200)));
    if (process.env.JS_DATEI) {
      const neu = fs.readFileSync(process.env.JS_DATEI, 'utf8');
      await p.route(/\/assets\/sticky-add-to-cart\.js/, (route) => route.fulfill({ status: 200, contentType: 'application/javascript; charset=utf-8', headers: { 'access-control-allow-origin': '*', 'cache-control': 'no-store' }, body: neu }));
    }
    const r = await p.goto('https://luxestyle.ch' + ziel.pfad, { waitUntil: 'load', timeout: 90000 }).catch(() => null);
    z.status = r ? r.status() : 'FEHLER';
    if (!r || r.status() === 429 || r.status() === 403) { await ctx.close(); await warte(100000); continue; }
    await p.waitForTimeout(4500);
    z.start = await lesen(p); z.warenkorbStart = await warenkorb(p);
    const knopf = p.locator('sticky-add-to-cart [ref="addToCartButton"]').first();
    const steht = async () => (await knopf.isVisible().catch(() => false)) && (await p.evaluate(() => document.querySelector('.sticky-add-to-cart__bar')?.dataset.stuck === 'true'));
    if (!(await steht())) { z.fehler = 'Leiste steht nicht'; z.jsFehler = fehler; await ctx.close(); break; }
    await knopf.tap({ timeout: 8000 }).catch((e) => fehler.push('Tipp1: ' + e.message.split('\n')[0].slice(0, 100)));
    await p.waitForTimeout(2400);
    z.nachTipp1 = await lesen(p);
    // eigene Wahl: ein nicht gewählter Wert der LETZTEN Optionsgruppe, zu dem es eine Variante gibt (data-variant-id) und der nicht ausverkauft ist
    z.wahl = await p.evaluate(() => {
      const gruppen = [...document.querySelectorAll('variant-picker input[type="radio"]')];
      const frei = gruppen.filter((x) => !x.checked && !x.disabled && x.dataset.variantId && x.getAttribute('aria-disabled') !== 'true');
      if (!frei.length) return null;
      const letzte = Math.max(...frei.map((x) => Number(x.dataset.fieldsetIndex || 0)));
      const x = frei.filter((y) => Number(y.dataset.fieldsetIndex || 0) === letzte)[0];
      return { wert: x.value, variantId: x.dataset.variantId };
    });
    if (!z.wahl) { z.fehler = 'keine wählbare andere Ausführung gefunden'; z.jsFehler = fehler; await ctx.close(); break; }
    const antwort = p.waitForResponse((x) => /option_values/.test(x.url()), { timeout: 9000 }).catch(() => null);
    await p.locator(`variant-picker label:has(input[value="${z.wahl.wert.replace(/"/g, '\\"')}"])`).first().tap({ timeout: 10000, force: true }).catch((e) => fehler.push('Wahl: ' + e.message.split('\n')[0].slice(0, 100)));
    await antwort; await p.waitForTimeout(2200);
    z.nachWahl = await lesen(p); z.warenkorbNachWahl = await warenkorb(p);
    z.leisteNachWahlSteht = await steht();
    if (z.leisteNachWahlSteht) {
      await knopf.tap({ timeout: 8000 }).catch((e) => fehler.push('TippNachWahl: ' + e.message.split('\n')[0].slice(0, 100)));
      z.einlegenUeber = 'Leiste';
    } else {
      const haupt = p.locator('product-form-component [ref="addToCartButton"]').first();
      await haupt.scrollIntoViewIfNeeded().catch(() => {}); await p.waitForTimeout(500);
      await haupt.tap({ timeout: 8000 }).catch((e) => fehler.push('HauptknopfNachWahl: ' + e.message.split('\n')[0].slice(0, 100)));
      z.einlegenUeber = 'Hauptknopf (Leiste stand nicht)';
    }
    await p.waitForTimeout(3000);
    z.warenkorbNachEinlegen = await warenkorb(p);
    await p.evaluate(() => fetch('/cart/clear.js', { method: 'POST' })).catch(() => {});
    z.warenkorbGeleert = (await warenkorb(p)).stueck;
    z.jsFehler = fehler;
    await ctx.close();
    break;
  }
  return z;
}

// URTEIL_AUS=<messung_….json>: keine Messung, nur das Urteil über eine vorhandene Messdatei (z. B. die vom alten Code) — schreibt die Datei mit dem Feld «urteil» zurück
const AUS = process.env.URTEIL_AUS || '';
const browser = AUS ? null : await starte();
const ergebnis = AUS ? JSON.parse(fs.readFileSync(AUS, 'utf8')) : { label: LABEL, zeit: new Date().toISOString(), jsDatei: process.env.JS_DATEI ? path.basename(process.env.JS_DATEI) : null, seiten: [], eigeneWahl: [] };
const AUSGABE = AUS || path.join(OUT, `messung_${LABEL}.json`);
if (!AUS) {
  try {
    let erste = true;
    for (const ziel of SEITEN) { if (!erste) await warte(ABSTAND); erste = false; ergebnis.seiten.push(await seite(browser, ziel)); }
    const wahlSeiten = SEITEN.filter((s, i, a) => (s.art === 'hoch' && a.findIndex((x) => x.art === 'hoch') === i) || s.art === 'kurz' || (s.art === 'frei' && !!process.env.EIGENE_WAHL && (process.env.EIGENE_WAHL === '1' || process.env.EIGENE_WAHL.split(',').some((x) => s.pfad.includes(x)))));
    for (const ziel of wahlSeiten) { await warte(ABSTAND); ergebnis.eigeneWahl.push(await eigeneWahl(browser, ziel)); }
  } finally { await browser.close(); }
  fs.writeFileSync(AUSGABE, JSON.stringify(ergebnis, null, 1));
}
const k = (x) => (x ? `«${[x.knopfZeile1, x.knopfZeile2].filter(Boolean).join(' / ') || x.knopfText || '(Symbol)'}»` : '–');
for (const s of ergebnis.seiten) {
  console.log(`\n== ${s.pfad} [${s.art}] (HTTP ${s.status})${s.fehler ? ' — ' + s.fehler : ''}`);
  if (!s.start) continue;
  console.log(`  0 Start: Leiste ${s.start.leiste.stuck} y${s.start.leiste.y} · host ${JSON.stringify(s.start.host)} · Knopf ${k(s.start)} · Ausführung «${s.start.ausfuehrungInLeiste}» · Warenkorb ${s.warenkorbStart.stueck}`);
  if (s.pod) { console.log(`  POD: ${JSON.stringify(s.pod)} · Stil-Block da ${s.stilBlockDa}`); if (s.jsFehler?.length) console.log('  JS-Fehler ' + JSON.stringify(s.jsFehler)); continue; }
  if (!s.nachTipp1) continue;
  console.log(`  1 nach Tipp 1: scrollY ${s.nachTipp1.scrollY} · Auswahl im Bild ${s.nachTipp1.auswahl ? s.nachTipp1.auswahl.sichtbarPx + '/' + s.nachTipp1.auswahl.hoehe : '–'} px · Leiste ${s.nachTipp1.leiste.stuck} · host ${JSON.stringify(s.nachTipp1.host)} · Knopf ${k(s.nachTipp1)} ${JSON.stringify(s.nachTipp1.knopfBox)} · aria «${s.nachTipp1.knopfAria}» · Hauptknopf im Bild ${s.nachTipp1.hauptKnopfImBild} · Warenkorb ${s.warenkorbNachTipp1.stueck}`);
  if (s.breiten) for (const [w, b] of Object.entries(s.breiten)) console.log(`    ${w} px: Knopf ${JSON.stringify(b.knopfBox)} Preis ${JSON.stringify(b.preisBox)} · scrollWidth ${b.breite}/${b.fensterBreite} · Überlappung ${b.ueberlappt} · Leiste ${b.leiste.stuck}`);
  if (s.nachTipp2) console.log(`  2 nach Tipp 2: Warenkorb ${s.warenkorbNachTipp2.stueck} ${JSON.stringify(s.warenkorbNachTipp2.zeilen)} · Knopf ${k(s.nachTipp2)}`);
  else console.log(`  2 Leiste nach Tipp 1 ${s.leisteNachTipp1Steht ? 'steht noch' : 'abgetreten (Hauptknopf im Bild)'} — kein Tipp 2`);
  if (s.nachTippHoch) console.log(`  3 Leiste nach Hochscrollen ${s.leisteNachHochscrollenSteht ? 'steht' : 'steht NICHT'} · Knopf ${k(s.nachHochscrollen)} · host ${JSON.stringify(s.nachHochscrollen.host)} → Tipp: Warenkorb ${s.warenkorbNachTippHoch.stueck} ${JSON.stringify(s.warenkorbNachTippHoch.zeilen)}`);
  else if (s.nachHochscrollen) console.log(`  3 Leiste nach Hochscrollen ${s.leisteNachHochscrollenSteht ? 'steht' : 'steht NICHT'} · Knopf ${k(s.nachHochscrollen)} · host ${JSON.stringify(s.nachHochscrollen.host)}`);
  if (s.pod) console.log(`  POD: ${JSON.stringify(s.pod)} · Stil-Block da ${s.stilBlockDa}`);
  if (s.jsFehler?.length) console.log('  JS-Fehler ' + JSON.stringify(s.jsFehler));
}
for (const s of ergebnis.eigeneWahl) {
  console.log(`\n== EIGENE WAHL ${s.pfad} [${s.art}] (HTTP ${s.status})${s.fehler ? ' — ' + s.fehler : ''}`);
  if (!s.nachWahl) continue;
  console.log(`  Wahl «${s.wahl.wert}» · nach Wahl: Leiste ${s.leisteNachWahlSteht ? 'steht' : 'steht nicht'} · host ${JSON.stringify(s.nachWahl.host)} · Knopf ${k(s.nachWahl)} · Ausführung «${s.nachWahl.ausfuehrungInLeiste}» · gewählt ${JSON.stringify(s.nachWahl.gewaehlt)} · Warenkorb ${s.warenkorbNachWahl.stueck}`);
  console.log(`  Einlegen über ${s.einlegenUeber}: Warenkorb ${s.warenkorbNachEinlegen.stueck} ${JSON.stringify(s.warenkorbNachEinlegen.zeilen)} · danach geleert ${s.warenkorbGeleert}`);
  if (s.jsFehler?.length) console.log('  JS-Fehler ' + JSON.stringify(s.jsFehler));
}

// ───────────── URTEIL (grün = das gewollte Verhalten; auf dem alten Code muss die Mutationsprobe rot werden) ─────────────
const norm = (s) => String(s ?? '').replace(/\s+/g, ' ').trim();
// dieselbe Ausführung? Mit der Varianten-ID der Leiste (sprachunabhängig: /cart.js nennt den Titel immer deutsch), sonst über den Titel
const gleiche = (zeile, s) => !!zeile && (s.start.host?.variantId ? String(zeile.id) === String(s.start.host.variantId) : norm(zeile.titel) === norm(s.start.ausfuehrungInLeiste));
const INFOS = [];
const U = []; const ok = (name, b, was) => U.push({ name, ok: !!b, was: was === undefined ? undefined : String(was).slice(0, 160) });
for (const s of ergebnis.seiten) {
  const n = kurz(s.pfad);
  if (!s.start) { ok(`${n}: Seite messbar`, false, s.fehler || `HTTP ${s.status}`); continue; }
  const titel = norm(s.start.ausfuehrungInLeiste);
  if (s.art === 'hoch' || s.art === 'kurz' || s.art === 'frei') {
    ok(`${n}: Tipp 1 springt (die Seite scrollt) und legt nichts ein`, s.nachTipp1.scrollY > s.start.scrollY + 100 && s.warenkorbNachTipp1.stueck === 0, `scrollY ${s.start.scrollY} → ${s.nachTipp1.scrollY}, Warenkorb ${s.warenkorbNachTipp1.stueck}`);
    INFOS.push(`${n}: nach Tipp 1 im Bild — Wähler ${s.nachTipp1.auswahl ? s.nachTipp1.auswahl.sichtbarPx + '/' + s.nachTipp1.auswahl.hoehe : '–'} px · Bild-Knöpfe ${s.nachTipp1.bildwahl ? s.nachTipp1.bildwahl.sichtbarPx + '/' + s.nachTipp1.bildwahl.hoehe : '–'} px (Sprungziel ist Verhalten der Leiste vom 03.12., unverändert)`);
    if (s.leisteNachTipp1Steht) {   // die Leiste bleibt stehen (hohe Auswahl): Tipp 2 direkt auf ihr
      ok(`${n}: nach Tipp 1 zeigt die Leiste «In den Warenkorb» + die Ausführung im Knopftext`, s.nachTipp1.host?.bereit === 'true' && /In den Warenkorb|Ajouter au panier/.test(s.nachTipp1.knopfZeile1) && norm(s.nachTipp1.knopfZeile2) === titel && !!s.nachTipp1.knopfAria, `bereit ${s.nachTipp1.host?.bereit} · «${s.nachTipp1.knopfZeile1}» / «${s.nachTipp1.knopfZeile2}» · Ausführung «${titel}»`);
      ok(`${n}: Tipp 2 legt die angezeigte Ausführung ein (Warenkorb 0 → 1)`, s.warenkorbNachTipp2 && s.warenkorbNachTipp2.stueck === 1 && s.warenkorbNachTipp2.zeilen.length === 1 && gleiche(s.warenkorbNachTipp2.zeilen[0], s), s.warenkorbNachTipp2 ? `Warenkorb ${s.warenkorbNachTipp2.stueck} ${JSON.stringify(s.warenkorbNachTipp2.zeilen)}` : 'kein Tipp 2');
      if (s.breiten) ok(`${n}: bei 360 und 320 px Knopf rechts bündig, keine Überlappung, kein Querscrollen`, Object.values(s.breiten).every((b) => b.knopfRechtsBuendig && !b.ueberlappt && b.breite <= b.fensterBreite), JSON.stringify(Object.fromEntries(Object.entries(s.breiten).map(([w, b]) => [w, { buendig: b.knopfRechtsBuendig, ueberlappt: b.ueberlappt, breite: b.breite }]))));
    } else {   // der Hauptknopf der Seite kam ins Bild, die Leiste trat ab: nach dem Hochscrollen kommt sie zurück
      ok(`${n}: Leiste trat nach Tipp 1 ab (Hauptknopf im Bild) und kommt beim Hochscrollen zurück mit «In den Warenkorb» + Ausführung; Tipp legt ein (0 → 1)`, s.leisteNachHochscrollenSteht && s.nachHochscrollen?.host?.bereit === 'true' && /In den Warenkorb|Ajouter au panier/.test(s.nachHochscrollen?.knopfZeile1 || '') && norm(s.nachHochscrollen?.knopfZeile2) === titel && s.warenkorbNachTippHoch && s.warenkorbNachTippHoch.stueck === 1 && gleiche(s.warenkorbNachTippHoch.zeilen[0], s), s.nachHochscrollen ? `Leiste ${s.leisteNachHochscrollenSteht}, bereit ${s.nachHochscrollen.host?.bereit}, «${s.nachHochscrollen.knopfZeile1}» / «${s.nachHochscrollen.knopfZeile2}», Warenkorb ${s.warenkorbNachTippHoch?.stueck}` : 'kein Hochscrollen gemessen');
    }
    ok(`${n}: Stil-Block entsteht erst nach Tipp 1, nicht beim Laden`, s.stilBlockDa === false && (s.nachTipp1.host?.bereit !== 'true' || s.stilBlockNachTipp1 === true), `beim Laden ${s.stilBlockDa}, nach Tipp 1 ${s.stilBlockNachTipp1}`);
  } else if (s.art === 'kontrolle') {
    ok(`${n}: Gewinnerseite unverändert (data-lx-leiste «aus», kein Stil-Block, nie «bereit», 2 Tipps legen weiter nichts ein wie vorher)`, s.start.host?.leiste === 'aus' && s.stilBlockDa === false && s.stilBlockNachTipp1 !== true && s.nachTipp1.host?.bereit == null && (!s.warenkorbNachTipp2 || s.warenkorbNachTipp2.stueck === 0), `host ${JSON.stringify(s.nachTipp1.host)} · Stil ${s.stilBlockDa}/${s.stilBlockNachTipp1} · Warenkorb nach Tipp 2: ${s.warenkorbNachTipp2?.stueck}`);
  } else if (s.art === 'pod') {
    ok(`${n}: Editor-Produkt unverändert (POD-Leiste mit Knopf da, keine Theme-Leiste klebt, kein Stil-Block, nichts quer)`, s.pod?.podLeiste && s.pod.podMarke && !!s.pod.podKnopf && s.pod.themeLeisteStuck !== 'true' && s.stilBlockDa === false && s.pod.breite <= 390, JSON.stringify(s.pod));
  }
  ok(`${n}: keine JS-Fehler der Seite`, !(s.jsFehler && s.jsFehler.length), (s.jsFehler || []).join(' | '));
}
for (const s of ergebnis.eigeneWahl) {
  const n = 'eigene Wahl ' + kurz(s.pfad);
  if (!s.nachWahl) { ok(`${n}: messbar`, false, s.fehler || `HTTP ${s.status}`); continue; }
  ok(`${n}: nach eigener Wahl kein Zustand «bereit», die gewählte Ausführung steht in der Leiste`, s.nachWahl.host?.bereit == null && norm(s.nachWahl.ausfuehrungInLeiste).includes(norm(s.wahl.wert)), `bereit ${s.nachWahl.host?.bereit} · Leiste «${s.nachWahl.ausfuehrungInLeiste}» · gewählt «${s.wahl.wert}»`);
  ok(`${n}: ein Tipp legt GENAU die gewählte Ausführung ein (0 → 1)`, s.warenkorbNachEinlegen.stueck === 1 && s.warenkorbNachEinlegen.zeilen.length === 1 && norm(s.warenkorbNachEinlegen.zeilen[0].titel).includes(norm(s.wahl.wert)), `über ${s.einlegenUeber}: ${JSON.stringify(s.warenkorbNachEinlegen.zeilen)}`);
  ok(`${n}: Test-Warenkorb wieder leer`, s.warenkorbGeleert === 0, s.warenkorbGeleert);
}
for (const s of ergebnis.seiten) if (s.warenkorbGeleert !== undefined && s.warenkorbGeleert !== 0 && s.warenkorbGeleert !== -1) ok(`${kurz(s.pfad)}: Test-Warenkorb wieder leer`, false, s.warenkorbGeleert);
const rot = U.filter((u) => !u.ok);
console.log(`\nURTEIL ${ergebnis.label}${process.env.JS_DATEI ? ' (Datei ' + path.basename(process.env.JS_DATEI) + ')' : ''}: ${U.length - rot.length} von ${U.length} Erwartungen erfüllt`);
for (const u of U) console.log(`  ${u.ok ? 'GRÜN' : 'ROT '} ${u.name}${u.ok ? '' : ' — ' + (u.was ?? '')}`);
for (const i of INFOS) console.log('  INFO ' + i);
ergebnis.urteil = U; fs.writeFileSync(AUSGABE, JSON.stringify(ergebnis, null, 1));
process.exitCode = rot.length ? 1 : 0;
