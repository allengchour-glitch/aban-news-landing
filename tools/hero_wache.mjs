#!/usr/bin/env node
/**
 * tools/hero_wache.mjs — Titelbild-Wache (06.12.2026): hält das Startseiten-Titelbild, was es verspricht?
 *
 * WARUM (Betreiber 03.12./06.12.: «titelbild neu?», «lädt langsam», «lagt auf PC»): gemessen am Live-Shop (06.12.) verdeckten Cookie-Banner (46 px) und
 * untere Tab-Leiste (70 px) beim ERSTEN Besuch am Handy den Hauptknopf (390×844: 34 von 52 px; 360×640 ganz), PC-Seitenlast 6,1 MB (Video 4 MB),
 * LCP am PC 4,7 s. Das neue Titelbild (`snippets/lxh-hero.liquid`, Markierungen `data-hero` / `data-cta`) hält das ein — diese Wache sorgt dafür, dass
 * es dabei bleibt, auch wenn später jemand am Theme, am Cookie-Banner oder an der Produktliste dreht.
 *
 * Misst die LIVE-Seite in echten Handy-Grössen (erster Besuch, frischer Browser, Cookie-Banner da) und urteilt je Grösse:
 *   • Hauptknopf und H1 im Bild und von keiner fest montierten Fläche (Banner, Tab-Leiste) verdeckt
 *   • kein seitlicher Überlauf
 *   • kein Video im Titelbild, Bilder des Titelbilds ≤ 350 KB (Handy) / ≤ 600 KB (PC)
 *   • mindestens 3 Produktkarten (Link auf /products/…)
 *   • LCP nicht später als 4 s (grob: Headless-Chromium über den Agent-Proxy; die Zahl ist ein Hinweis, kein Urteil über Besucher)
 * Alte Fassung (Einstellung hero_version = alt, Rückweg) ist KEIN Fehler: «alte Fassung aktiv», nicht bewertet.
 * Kein Titelbild (weder data-hero noch das alte) ist ein Fehler.
 *
 * AUFRUF (Node = /opt/node22/bin/node):
 *   node tools/hero_wache.mjs              still, wenn heil und frisch; sonst «⚠️ HERO: …». Gemessen wird höchstens 1× je 24 h (nach einem Fund jede Stunde,
 *                                           damit eine Reparatur bald auffällt); Zustand in $HERO_WACHE_DATEI (Vorgabe /tmp/hero_wache.json)
 *   node tools/hero_wache.mjs --jetzt      misst jetzt und druckt immer eine Zeile
 *   node tools/hero_wache.mjs --zeile      druckt nur die gespeicherte Warnung (kein Browser, sofort) — der Aufseher startet die Messung getrennt im Hintergrund
 *   node tools/hero_wache.mjs --url=<u>    andere Adresse (Vorgabe https://luxestyle.ch/)
 *   node tools/hero_wache.mjs --selbsttest reine Urteile + Prüfseiten im echten Browser (tools/hero_wache_fixtures/); jede Schutzbedingung hat einen Köder
 *   node tools/hero_wache.mjs --mutationen jede Bedingung einzeln ausgebaut; der Selbsttest MUSS jedes Mal rot werden
 * ⚠️ Unsere Rechenzentrums-IP bekommt gelegentlich eine ältere Cache-Kopie der Startseite (CLAUDE.md 19.08.) — ein frisch geändertes Theme kann hier erst
 * nach Stunden erscheinen; die Wahrheit am Ursprung bleibt die Admin-API (apply.mjs liest zurück). Ohne Browser (z. B. auf dem Hetzner-Wächter) meldet die
 * Wache «unklar», nie «heil».
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const GROESSEN = [[360, 640], [375, 667], [390, 844], [412, 915], [430, 932]];   // Handys, erster Besuch (Cookie-Banner + Tab-Leiste)
export const ZUSATZ = [[768, 1024], [1440, 900]];                                       // Tablet und PC: nur Überlauf, Gewicht, Karten
export const GRENZEN = { bilderMobilKB: 350, bilderPcKB: 600, lcpMs: 4000, kartenMin: 3 };
export const FRIST_OK_H = 24, FRIST_FUND_H = 1;
export const STANDARD_URL = 'https://luxestyle.ch/';
export const ZUSTAND = process.env.HERO_WACHE_DATEI || '/tmp/hero_wache.json';
const MOBIL_UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Mobile Safari/537.36';

// ── reine Urteile (ohne Browser und Netz; der Selbsttest läuft zuerst auf diesen) ──────────────────────────────────────────────────────────────────────────
const schnitt = (a, b) => {
  if (!a || !b) return 0;
  const h = Math.min(a.b, b.b) - Math.max(a.y, b.y), w = Math.min(a.r, b.r) - Math.max(a.x, b.x);
  return h > 1 && w > 1 ? Math.round(h * w) : 0;       // 1 px Berührung zählt nicht (Teilpixel)
};
export const flaeche = (r) => (r ? Math.round(r.h * r.w) : 0);
/** m = Messung einer Bildschirmgrösse → Liste der Befunde (leer = heil). */
export function urteil(m, grenzen = GRENZEN) {
  const p = [];
  if (m.fehler) return [`${m.tag}: Seite nicht geladen (${m.fehler})`];
  if (m.version === 'alt') return [];                                     // Rückweg aktiv: nicht bewertet, steht in der Zeile
  if (!m.version) return [`${m.tag}: kein Titelbild gefunden (data-hero fehlt)`];
  const mobil = m.vw < 500;
  if (mobil) {
    if (!m.cta) p.push(`${m.tag}: Hauptknopf fehlt (data-cta)`);
    else {
      if (m.cta.b > m.vh || m.cta.y < 0) p.push(`${m.tag}: Hauptknopf nicht im ersten Bildschirm (y ${m.cta.y}–${m.cta.b} bei ${m.vh})`);
      const v = (m.ueberlagerungen || []).reduce((s, o) => s + schnitt(m.cta, o), 0);
      if (v > 0) p.push(`${m.tag}: Hauptknopf verdeckt (${Math.round(100 * v / Math.max(1, flaeche(m.cta)))} % der Fläche)`);
    }
    if (!m.h1) p.push(`${m.tag}: H1 fehlt`);
    else if ((m.ueberlagerungen || []).reduce((s, o) => s + schnitt(m.h1, o), 0) > 0) p.push(`${m.tag}: H1 verdeckt`);
  }
  if (m.ueberlauf) p.push(`${m.tag}: seitlicher Überlauf`);
  if (m.videos > 0) p.push(`${m.tag}: Video im Titelbild (${m.videos})`);
  const limit = mobil ? grenzen.bilderMobilKB : grenzen.bilderPcKB;
  if (m.bilderKB > limit) p.push(`${m.tag}: Bilder des Titelbilds ${m.bilderKB} KB (Grenze ${limit})`);
  if (m.karten < grenzen.kartenMin) p.push(`${m.tag}: nur ${m.karten} Produktkarten (mindestens ${grenzen.kartenMin})`);
  if (m.lcp && m.lcp.t > grenzen.lcpMs) p.push(`${m.tag}: LCP ${m.lcp.t} ms (Hinweisgrenze ${grenzen.lcpMs})`);
  return p;
}
/** alle Messungen → { ok, probleme, zeile } */
export function bewerten(messungen, grenzen = GRENZEN) {
  const probleme = messungen.flatMap(m => urteil(m, grenzen));
  const alt = messungen.length > 0 && messungen.every(m => m.version === 'alt');
  if (!messungen.length) return { ok: false, probleme: ['keine Messung'], zeile: 'HERO: unklar (keine Messung)' };
  if (probleme.length) return { ok: false, probleme, zeile: `⚠️ HERO: ${probleme.slice(0, 4).join(' · ')}${probleme.length > 4 ? ` · +${probleme.length - 4} weitere` : ''}` };
  if (alt) return { ok: true, probleme, zeile: 'HERO: alte Fassung aktiv (hero_version = alt) — nicht bewertet' };
  const mob = messungen.filter(m => m.vw < 500 && m.cta);
  const luft = mob.map(m => Math.min(...((m.ueberlagerungen || []).filter(o => o.y >= m.cta.b - 1).map(o => o.y - m.cta.b)), 9999)).filter(x => x < 9999);
  const kb = Math.max(...messungen.map(m => m.bilderKB || 0)), karten = Math.min(...messungen.map(m => m.karten ?? 0));
  const lcp = Math.max(...messungen.map(m => (m.lcp ? m.lcp.t : 0)));
  return { ok: true, probleme, zeile: `HERO: ✓ Knopf frei bei ${mob.length} Handygrössen${luft.length ? ` (kleinster Abstand zum Banner ${Math.min(...luft)} px)` : ''} · Bilder höchstens ${kb} KB · mindestens ${karten} Karten${lcp ? ` · LCP höchstens ${lcp} ms` : ''}` };
}
/** Throttle: soll jetzt gemessen werden? stand = gespeicherter Zustand { t, ok, zeile } oder null */
export function faellig(stand, jetzt = Date.now(), alle = false) {
  if (!alle && stand && Number.isFinite(stand.laeuftBis) && stand.laeuftBis > jetzt && stand.laeuftBis < jetzt + 600e3) return false;   // eine Messung läuft gerade (Marke, höchstens 10 min vorausschauend): keine zweite, auch nicht beim allerersten Mal
  if (alle || !stand || !Number.isFinite(stand.t)) return true;
  const frist = (stand.ok ? FRIST_OK_H : FRIST_FUND_H) * 3600e3;
  return jetzt - stand.t >= frist || stand.t > jetzt + 60e3;
}

/** gespeicherter Zustand → Warnzeile (nur bei Fund; heil oder unbekannt = leer) — so zeigt der Aufseher sie ohne Messung */
export const warnzeile = (stand) => (stand && stand.ok === false && typeof stand.zeile === 'string' ? stand.zeile : '');

// ── Messung im echten Browser ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
export async function messeSeite(browser, url, [w, h], warteMs = 5000) {
  const tag = `${w}x${h}`;
  const mobil = w < 500;
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, isMobile: mobil, hasTouch: w < 800, locale: 'de-CH', userAgent: mobil ? MOBIL_UA : undefined });
  try {
    const page = await ctx.newPage();
    const netz = new Map();
    page.on('response', async (r) => {
      try {
        const t = r.request().resourceType();
        if (t !== 'image' && t !== 'media') return;
        const b = await r.body().catch(() => null);
        netz.set(r.url().replace(/^https?:\/\//, '').replace(/#.*$/, ''), b ? b.length : Number(r.headers()['content-length'] || 0));
      } catch { /* eine nicht lesbare Antwort ist kein Befund */ }
    });
    await page.addInitScript(() => {
      window.__lcp = null;
      try { new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lcp = { t: Math.round(e.startTime), tag: e.element ? e.element.tagName : null }; }).observe({ type: 'largest-contentful-paint', buffered: true }); } catch { /* ältere Browser */ }
    });
    let status = null;
    try { const r = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 }); status = r && r.status(); }
    catch (e) { return { tag, vw: w, vh: h, fehler: 'Laden: ' + String(e).slice(0, 80) }; }
    await page.waitForTimeout(warteMs);
    const m = await page.evaluate(([W, H]) => {
      const R = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return { x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height), b: Math.round(b.bottom), r: Math.round(b.right) }; };
      const hero = document.querySelector('[data-hero]');
      const altHero = !hero && document.querySelector('.lx-campaign-hero, .lx-hero');
      const cta = hero ? hero.querySelector('[data-cta]') : null;
      const h1 = hero ? (hero.querySelector('h1') || document.querySelector('h1')) : null;
      const ueber = [];
      for (const el of document.querySelectorAll('body *')) {
        const cs = getComputedStyle(el);
        if (cs.position !== 'fixed' && cs.position !== 'sticky') continue;
        if (cs.display === 'none' || cs.visibility === 'hidden' || Number(cs.opacity) < 0.05) continue;
        if (hero && hero.contains(el)) continue;
        const b = el.getBoundingClientRect();
        if (b.width > 40 && b.height > 20 && b.bottom > 0 && b.top < H) ueber.push({ x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height), b: Math.round(b.bottom), r: Math.round(b.right), tag: el.tagName.toLowerCase(), id: el.id || '', cls: String(el.className || '').slice(0, 40) });
      }
      return {
        vw: W, vh: H, version: hero ? 'neu' : (altHero ? 'alt' : null),      // die EMULIERTE Grösse, nicht innerWidth: überläuft eine Handy-Seite, weitet Chromium den Layout-Bildschirm auf die Inhaltsbreite
        cta: R(cta), h1: R(h1), ueberlagerungen: ueber, ueberlauf: Math.max(document.documentElement.scrollWidth, document.body ? document.body.scrollWidth : 0) > W + 1,
        bilder: hero ? [...hero.querySelectorAll('img')].map(i => (i.currentSrc || i.src || '').replace(/^https?:\/\//, '')) : [],
        videos: hero ? hero.querySelectorAll('video').length : 0,
        karten: hero ? hero.querySelectorAll('a[href*="/products/"]').length : 0,
        lcp: window.__lcp,
      };
    }, [w, h]);
    const bilder = [...new Set(m.bilder)].filter(Boolean);
    m.bilderKB = Math.round(bilder.reduce((s, u) => s + (netz.get(u) || 0), 0) / 1024);
    m.bilderAnzahl = bilder.length; delete m.bilder;
    m.tag = tag; m.status = status;
    return m;
  } finally { await ctx.close(); }
}
export async function messeAlles(url, groessen = [...GROESSEN, ...ZUSATZ], warteMs = 5000) {
  const { starte } = await import('./browser.mjs');
  const browser = await starte();
  try {
    const aus = [];
    for (const g of groessen) aus.push(await messeSeite(browser, url, g, warteMs));
    return aus;
  } finally { await browser.close(); }
}

// ── Zustand ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
export function zustandLesen(datei = ZUSTAND) { try { const j = JSON.parse(fs.readFileSync(datei, 'utf8')); return j && typeof j === 'object' ? j : null; } catch { return null; } }
export function zustandSchreiben(stand, datei = ZUSTAND) {
  try { const tmp = datei + '.tmp' + process.pid; fs.writeFileSync(tmp, JSON.stringify(stand)); fs.renameSync(tmp, datei); return true; } catch { return false; }
}

// ── Selbsttest ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
async function selbsttest() {
  let n = 0, fehler = 0;
  const gleich = (name, ist, soll) => { n++; if (JSON.stringify(ist) !== JSON.stringify(soll)) { fehler++; console.log(`FEHLER ${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); } };
  const R = (y, b, x = 16, r = 374) => ({ x, y, w: r - x, h: b - y, b, r });
  const gut = (tag = '390x844', vw = 390, vh = 844) => ({ tag, vw, vh, version: 'neu', cta: R(300, 352), h1: R(240, 290), ueberlagerungen: [R(vh - 128, vh - 82, 0, vw), R(vh - 70, vh, 0, vw)], ueberlauf: false, videos: 0, karten: 4, bilderKB: 31, lcp: { t: 800, tag: 'IMG' } });
  const mit = (m, k, v) => ({ ...m, [k]: v });
  // reine Urteile: ein Gutfall und je Schutzbedingung ein Köder
  gleich('urteil: Gutfall → keine Befunde', urteil(gut()), []);
  gleich('urteil: Knopf unter dem Banner → verdeckt', urteil(mit(gut('360x640', 360, 640), 'cta', R(520, 572, 16, 344))).some(x => x.includes('Hauptknopf verdeckt')), true);
  gleich('urteil: Knopf nur halb unter dem Banner → verdeckt (Anteil in %)', urteil(mit(gut('360x640', 360, 640), 'cta', R(500, 552, 16, 344))).some(x => /verdeckt \(\d+ % /.test(x)), true);
  gleich('urteil: Knopf 1 px über dem Banner (Berührung) → NICHT verdeckt', urteil(mit(gut('360x640', 360, 640), 'cta', R(460, 513, 16, 344))), []);
  gleich('urteil: Knopf unter dem unteren Rand → nicht im Bild', urteil(mit(gut('360x640', 360, 640), 'cta', R(600, 652, 16, 344))).some(x => x.includes('nicht im ersten Bildschirm')), true);
  gleich('urteil: Knopf über dem oberen Rand → nicht im Bild', urteil(mit(gut(), 'cta', R(-30, 22))).some(x => x.includes('nicht im ersten Bildschirm')), true);
  gleich('urteil: H1 unter dem Banner → verdeckt', urteil(mit(gut('360x640', 360, 640), 'h1', R(520, 560, 16, 344))).some(x => x.includes('H1 verdeckt')), true);
  gleich('urteil: kein Knopf → Befund', urteil(mit(gut(), 'cta', null)).some(x => x.includes('Hauptknopf fehlt')), true);
  gleich('urteil: keine H1 → Befund', urteil(mit(gut(), 'h1', null)).some(x => x.includes('H1 fehlt')), true);
  gleich('urteil: Überlauf → Befund', urteil(mit(gut(), 'ueberlauf', true)).some(x => x.includes('Überlauf')), true);
  gleich('urteil: Video → Befund', urteil(mit(gut(), 'videos', 1)).some(x => x.includes('Video')), true);
  gleich('urteil: Bilder 351 KB am Handy → Befund, 350 KB nicht', [urteil(mit(gut(), 'bilderKB', 351)).length, urteil(mit(gut(), 'bilderKB', 350)).length], [1, 0]);
  gleich('urteil: PC hat die Grenze 600 KB (400 KB am PC ok, am Handy nicht)', [urteil(mit(mit(gut('1440x900', 1440, 900), 'bilderKB', 400), 'cta', null)).length, urteil(mit(gut(), 'bilderKB', 400)).length], [0, 1]);
  gleich('urteil: 2 Karten → Befund, 3 nicht', [urteil(mit(gut(), 'karten', 2)).length, urteil(mit(gut(), 'karten', 3)).length], [1, 0]);
  gleich('urteil: LCP 4001 ms → Befund, 4000 nicht, ohne LCP kein Befund', [urteil(mit(gut(), 'lcp', { t: 4001, tag: 'IMG' })).length, urteil(mit(gut(), 'lcp', { t: 4000, tag: 'IMG' })).length, urteil(mit(gut(), 'lcp', null)).length], [1, 0, 0]);
  gleich('urteil: PC braucht keinen Hauptknopf im ersten Bildschirm (nur Handys)', urteil({ ...gut('1440x900', 1440, 900), cta: null, h1: null }), []);
  gleich('urteil: kein Titelbild → Befund', urteil({ tag: '390x844', vw: 390, vh: 844, version: null }).some(x => x.includes('kein Titelbild')), true);
  gleich('urteil: alte Fassung → kein Befund (Rückweg)', urteil({ tag: '390x844', vw: 390, vh: 844, version: 'alt', cta: null, videos: 1 }), []);
  gleich('urteil: Ladefehler → Befund', urteil({ tag: '390x844', vw: 390, vh: 844, fehler: 'Laden: x' }).length, 1);
  // bewerten und Zeilen
  const alle = [gut('360x640', 360, 640), gut(), gut('1440x900', 1440, 900)];
  gleich('bewerten: heil → ok und Zeile beginnt mit «HERO: ✓»', [bewerten(alle).ok, bewerten(alle).zeile.startsWith('HERO: ✓')], [true, true]);
  gleich('bewerten: ein Fund → nicht ok, Zeile «⚠️ HERO:»', [bewerten([...alle, mit(gut('412x915', 412, 915), 'karten', 1)]).ok, bewerten([...alle, mit(gut('412x915', 412, 915), 'karten', 1)]).zeile.startsWith('⚠️ HERO:')], [false, true]);
  gleich('bewerten: alle alte Fassung → ok, Zeile sagt «alte Fassung»', [bewerten([{ tag: 'a', vw: 390, vh: 844, version: 'alt' }]).ok, bewerten([{ tag: 'a', vw: 390, vh: 844, version: 'alt' }]).zeile.includes('alte Fassung')], [true, true]);
  gleich('bewerten: keine Messung → nicht ok (nie «heil» aus dem Nichts)', [bewerten([]).ok, bewerten([]).zeile.includes('unklar')], [false, true]);
  gleich('bewerten: mehr als vier Funde → «+N weitere»', bewerten(Array.from({ length: 6 }, () => mit(gut(), 'videos', 2))).zeile.includes('+2 weitere'), true);
  gleich('bewerten: Abstand zum Banner steht in der Zeile (Knopf endet y 352, Banner ab 716 → 364 px)', bewerten([gut()]).zeile.includes('364 px'), true);
  // Throttle
  const jetzt = Date.now();
  gleich('faellig: kein Zustand → ja', faellig(null, jetzt), true);
  gleich('faellig: heil, vor 23 h → nein; vor 25 h → ja', [faellig({ t: jetzt - 23 * 3600e3, ok: true }, jetzt), faellig({ t: jetzt - 25 * 3600e3, ok: true }, jetzt)], [false, true]);
  gleich('faellig: Fund, vor 30 min → nein; vor 61 min → ja (Reparatur fällt innerhalb einer Stunde auf)', [faellig({ t: jetzt - 30 * 60e3, ok: false }, jetzt), faellig({ t: jetzt - 61 * 60e3, ok: false }, jetzt)], [false, true]);
  gleich('faellig: --jetzt (alle) → immer ja', faellig({ t: jetzt, ok: true }, jetzt, true), true);
  gleich('faellig: Zeitstempel aus der Zukunft → ja (kein Einfrieren)', faellig({ t: jetzt + 5 * 3600e3, ok: true }, jetzt), true);
  gleich('faellig: kaputter Zeitstempel → ja', faellig({ t: 'x', ok: true }, jetzt), true);
  gleich('faellig: Messung läuft (Marke 3 min voraus) → nein, auch ohne früheren Zustand und trotz alter Messung; --jetzt misst trotzdem', [faellig({ laeuftBis: jetzt + 180e3 }, jetzt), faellig({ t: jetzt - 90 * 3600e3, ok: true, laeuftBis: jetzt + 180e3 }, jetzt), faellig({ laeuftBis: jetzt + 180e3 }, jetzt, true)], [false, false, true]);
  gleich('faellig: abgelaufene Marke (Messung abgestürzt) → wieder ja; Marke weit in der Zukunft (kaputt) zählt nicht', [faellig({ t: jetzt - 90 * 3600e3, ok: true, laeuftBis: jetzt - 1000 }, jetzt), faellig({ t: jetzt - 90 * 3600e3, ok: true, laeuftBis: jetzt + 3 * 3600e3 }, jetzt)], [true, true]);
  gleich('warnzeile: Fund → gespeicherte Zeile; heil → leer; kein Zustand → leer; Zeile fehlt → leer', [warnzeile({ ok: false, zeile: '⚠️ HERO: x' }), warnzeile({ ok: true, zeile: 'HERO: ✓' }), warnzeile(null), warnzeile({ ok: false })], ['⚠️ HERO: x', '', '', '']);
  // Zustand (Wegwerf-Ordner)
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'hero_wache_test_'));
  const zd = path.join(dir, 'z.json');
  gleich('zustand: schreiben + lesen', [zustandSchreiben({ t: 5, ok: true, zeile: 'x' }, zd), zustandLesen(zd)], [true, { t: 5, ok: true, zeile: 'x' }]);
  gleich('zustand: nicht beschreibbar → false, kein Absturz; fehlende Datei → null', [zustandSchreiben({ t: 1 }, '/nicht_vorhanden/x/z.json'), zustandLesen(path.join(dir, 'gibtsnicht.json'))], [false, null]);
  gleich('zustand: keine tmp-Reste', fs.readdirSync(dir), ['z.json']);
  fs.rmSync(dir, { recursive: true, force: true });
  if (fehler) { console.log(`❌ ${fehler} von ${n} Prüfungen fehlgeschlagen (reine Urteile; der Browser-Teil wurde nicht gestartet)`); return 1; }

  // Browser-Teil: kleine Prüfseiten (tools/hero_wache_fixtures) in den fünf Handy-Grössen — echter Chromium, fest montierte Flächen, Überlauf, Video, Karten
  if (process.env.HERO_WACHE_OHNE_BROWSER === '1') { console.log(`SELBSTTEST OK (hero_wache, ${n} Prüfungen, ohne Browser)`); return 0; }
  const fix = path.join(path.dirname(fileURLToPath(import.meta.url)), 'hero_wache_fixtures');
  const u = (name) => pathToFileURL(path.join(fix, name + '.html')).href;
  let browser;
  try { ({ starte: globalThis.__starte } = await import('./browser.mjs')); browser = await globalThis.__starte(); }
  catch (e) { console.log(`❌ kein Browser für den Selbsttest (${String(e).slice(0, 100)})`); return 1; }
  try {
    const messen = async (name, groessen = GROESSEN) => { const a = []; for (const g of groessen) a.push(await messeSeite(browser, u(name), g, 300)); return a; };
    const gutM = await messen('gut');
    gleich('browser: Gutseite → heil in allen fünf Handy-Grössen', [bewerten(gutM).ok, gutM.map(m => m.version), gutM.every(m => m.ueberlagerungen.length >= 2)], [true, Array(5).fill('neu'), true]);
    gleich('browser: Gutseite → Karten 3, Video 0, Überlauf nein', [gutM.map(m => m.karten), gutM.map(m => m.videos), gutM.map(m => m.ueberlauf)], [Array(5).fill(3), Array(5).fill(0), Array(5).fill(false)]);
    const verd = await messen('verdeckt');
    gleich('browser: Knopf hinter dem Banner → bei 360×640 und 375×667 verdeckt, bei 390×844 nicht', verd.slice(0, 3).map(m => urteil(m).some(x => x.includes('Hauptknopf verdeckt'))), [true, true, false]);
    const vid = await messen('video', [GROESSEN[2]]);
    gleich('browser: Video im Titelbild → Befund', urteil(vid[0]).some(x => x.includes('Video')), true);
    const ueb = await messen('ueberlauf', [GROESSEN[2]]);
    gleich('browser: 900 px breites Element → seitlicher Überlauf', urteil(ueb[0]).some(x => x.includes('Überlauf')), true);
    const zwei = await messen('zwei_karten', [GROESSEN[2]]);
    gleich('browser: zwei Karten → Befund', urteil(zwei[0]).some(x => x.includes('Produktkarten')), true);
    const alt = await messen('alt', [GROESSEN[2]]);
    gleich('browser: alte Fassung erkannt, kein Befund', [alt[0].version, urteil(alt[0])], ['alt', []]);
    const keins = await messen('keins', [GROESSEN[2]]);
    gleich('browser: kein Titelbild → Befund', [keins[0].version, urteil(keins[0]).some(x => x.includes('kein Titelbild'))], [null, true]);
    const fehl = await messeSeite(browser, 'file:///nicht/vorhanden.html', GROESSEN[2], 100);
    gleich('browser: nicht ladbare Adresse → Ladefehler als Befund, kein Absturz', urteil(fehl).some(x => x.includes('nicht geladen')), true);
  } finally { await browser.close(); }
  console.log(fehler ? `❌ ${fehler} von ${n} Prüfungen fehlgeschlagen` : `SELBSTTEST OK (hero_wache, ${n} Prüfungen)`);
  return fehler ? 1 : 0;
}

// ── Mutationsprobe: jede Schutzbedingung einzeln ausgebaut, der Selbsttest der Kopie MUSS rot werden ───────────────────────────────────────────────────────
const MUTATIONEN = [
  ['Verdeckung wird nicht geprüft', "if (v > 0) p.push(`${m.tag}: Hauptknopf verdeckt", "if (false) p.push(`${m.tag}: Hauptknopf verdeckt"],
  ['Berührung von 1 px zählt als Verdeckung', 'return h > 1 && w > 1 ? Math.round(h * w) : 0;', 'return h > 0 && w > 0 ? Math.round(h * w) : 0;'],
  ['H1-Verdeckung wird nicht geprüft', "else if ((m.ueberlagerungen || []).reduce((s, o) => s + schnitt(m.h1, o), 0) > 0) p.push(", "else if (false) p.push("],
  ['Knopf ausserhalb des Bildschirms wird nicht erkannt', 'if (m.cta.b > m.vh || m.cta.y < 0) p.push(', 'if (false) p.push('],
  ['fehlender Knopf wird nicht gemeldet', "if (!m.cta) p.push(`${m.tag}: Hauptknopf fehlt (data-cta)`);", "if (!m.cta) { }"],
  ['fehlende H1 wird nicht gemeldet', "if (!m.h1) p.push(`${m.tag}: H1 fehlt`);", "if (!m.h1) { }"],
  ['Überlauf wird nicht gemeldet', 'if (m.ueberlauf) p.push(', 'if (false) p.push('],
  ['Video wird nicht gemeldet', 'if (m.videos > 0) p.push(', 'if (false) p.push('],
  ['Handy-Bildgrenze gilt auch am PC (600 statt 350 vertauscht)', 'const limit = mobil ? grenzen.bilderMobilKB : grenzen.bilderPcKB;', 'const limit = grenzen.bilderPcKB;'],
  ['Bildgrenze: gleich der Grenze zählt schon als zu schwer', 'if (m.bilderKB > limit) p.push(', 'if (m.bilderKB >= limit) p.push('],
  ['Kartenzahl wird nicht geprüft', 'if (m.karten < grenzen.kartenMin) p.push(', 'if (false) p.push('],
  ['LCP wird nicht geprüft', 'if (m.lcp && m.lcp.t > grenzen.lcpMs) p.push(', 'if (false) p.push('],
  ['kein Titelbild gilt als heil', "if (!m.version) return [`${m.tag}: kein Titelbild gefunden (data-hero fehlt)`];", "if (!m.version) return [];"],
  ['alte Fassung gilt als Fehler', "if (m.version === 'alt') return [];", "if (m.version === 'alt') return [`${m.tag}: alte Fassung`];"],
  ['Ladefehler gilt als heil', 'if (m.fehler) return [`${m.tag}: Seite nicht geladen (${m.fehler})`];', 'if (m.fehler) return [];'],
  ['PC wird auf Hauptknopf im Bildschirm geprüft (nur Handys sollen es)', 'const mobil = m.vw < 500;\n  if (mobil) {', 'const mobil = m.vw < 500;\n  if (true) {'],
  ['keine Messung gilt als heil', "if (!messungen.length) return { ok: false,", "if (!messungen.length) return { ok: true,"],
  ['Fund-Zeile ohne ⚠️', 'zeile: `⚠️ HERO: ${probleme.slice(0, 4)', 'zeile: `HERO: ${probleme.slice(0, 4)'],
  ['Zeile verschweigt weitere Funde', "${probleme.length > 4 ? ` · +${probleme.length - 4} weitere` : ''}", "''"],
  ['Frist nach Fund = 24 h (Reparatur fällt erst am nächsten Tag auf)', 'FRIST_FUND_H = 1;', 'FRIST_FUND_H = 24;'],
  ['Frist nach heiler Messung = 1 h (Browser-Last jede Stunde)', 'export const FRIST_OK_H = 24,', 'export const FRIST_OK_H = 1,'],
  ['Zeitstempel aus der Zukunft friert die Wache ein', '|| stand.t > jetzt + 60e3;', ';'],
  ['--jetzt wird ignoriert', 'if (alle || !stand || !Number.isFinite(stand.t)) return true;', 'if (!stand || !Number.isFinite(stand.t)) return true;'],
  ['Zustand: Schreibfehler gilt als Erfolg', 'fs.renameSync(tmp, datei); return true; } catch { return false; }', 'fs.renameSync(tmp, datei); return true; } catch { return true; }'],
  ['Warnzeile zeigt auch eine heile Messung als Warnung', "stand.ok === false && typeof stand.zeile === 'string' ? stand.zeile : ''", "typeof stand.zeile === 'string' ? stand.zeile : ''"],
  ['Warnzeile ohne Zustand stürzt ab', 'export const warnzeile = (stand) => (stand && stand.ok', 'export const warnzeile = (stand) => (stand.ok'],
  ['Laufmarke wird ignoriert (zweite Messung startet parallel)', 'if (!alle && stand && Number.isFinite(stand.laeuftBis) && stand.laeuftBis > jetzt && stand.laeuftBis < jetzt + 600e3) return false;', ''],
  ['Laufmarke weit in der Zukunft sperrt für immer', ' && stand.laeuftBis < jetzt + 600e3) return false;', ') return false;'],
  ['Browser: fest montierte Flächen werden nicht gesammelt', "if (cs.position !== 'fixed' && cs.position !== 'sticky') continue;", "continue;"],
  ['Browser: Überlauf wird nicht gemessen', 'ueberlauf: Math.max(document.documentElement.scrollWidth, document.body ? document.body.scrollWidth : 0) > W + 1,', 'ueberlauf: false,'],
  ['Browser: Video wird nicht gezählt', "videos: hero ? hero.querySelectorAll('video').length : 0,", 'videos: 0,'],
  ['Browser: Karten werden falsch gezählt (alle Links)', "karten: hero ? hero.querySelectorAll('a[href*=\"/products/\"]').length : 0,", "karten: hero ? hero.querySelectorAll('a').length : 0,"],
  ['Browser: Überlauf wird gegen innerWidth statt gegen die emulierte Breite gemessen', 'document.body ? document.body.scrollWidth : 0) > W + 1,', 'document.body ? document.body.scrollWidth : 0) > innerWidth + 1,'],
  ['Browser: alte Fassung wird nicht erkannt', "const altHero = !hero && document.querySelector('.lx-campaign-hero, .lx-hero');", 'const altHero = null;'],
];
async function mutationen() {
  const { spawnSync } = await import('node:child_process');
  const hier = path.dirname(fileURLToPath(import.meta.url)), selbst = fileURLToPath(import.meta.url);
  const gesamt = fs.readFileSync(selbst, 'utf8');
  const ende = gesamt.indexOf('// ── Mutationsprobe'), quelle = gesamt.slice(0, ende), rest = gesamt.slice(ende);
  const nur = (process.argv.find(a => a.startsWith('--nur=')) || '').slice(6);
  let erkannt = 0, ungueltig = 0, soll = 0;
  for (const [name, von, nach] of MUTATIONEN) {
    if (nur && !name.includes(nur)) continue;
    soll++;
    const treffer = quelle.split(von).length - 1;
    if (treffer !== 1) { ungueltig++; console.log(`MUTATION UNGÜLTIG «${name}»: Anker kommt ${treffer}× vor`); continue; }
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'hero_mut_'));
    for (const f of fs.readdirSync(hier)) if (f !== 'hero_wache.mjs') { try { fs.symlinkSync(path.join(hier, f), path.join(dir, f)); } catch { /* Doppelgänger */ } }
    const kopie = path.join(dir, 'hero_wache.mjs');
    fs.writeFileSync(kopie, quelle.replace(von, nach) + rest);
    if (spawnSync(process.execPath, ['--check', kopie], { encoding: 'utf8' }).status !== 0) { ungueltig++; console.log(`MUTATION UNGÜLTIG «${name}»: kompiliert nicht`); fs.rmSync(dir, { recursive: true, force: true }); continue; }
    const r = spawnSync(process.execPath, [kopie, '--selbsttest'], { encoding: 'utf8', timeout: 240000, env: { ...process.env, HERO_WACHE_DATEI: path.join(dir, 'zustand.json') } });
    if (r.status !== 0) erkannt++; else console.log(`MUTATION NICHT ERKANNT: ${name}`);
    fs.rmSync(dir, { recursive: true, force: true });
  }
  console.log(`Mutationsprobe: ${erkannt}/${soll} erkannt` + (ungueltig ? `, ${ungueltig} ungültig` : ''));
  return erkannt === soll && !ungueltig ? 0 : 1;
}

// ── Lauf ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
async function lauf(argv) {
  const alle = argv.includes('--jetzt');
  const url = (argv.find(a => a.startsWith('--url=')) || '').slice(6) || STANDARD_URL;
  const stand = zustandLesen();
  if (argv.includes('--zeile')) { const z = warnzeile(stand); if (z) console.log(z); return; }       // nur die gespeicherte Warnung, ohne Messung (der Aufseher misst im Hintergrund)
  if (!faellig(stand, Date.now(), alle)) { const z = warnzeile(stand); if (z) console.log(z); return; }
  zustandSchreiben({ ...(stand || {}), laeuftBis: Date.now() + 300e3 });      // Laufmarke: eine zweite Messung beginnt nicht, solange diese läuft (5 min; ein Absturz hebt sie von selbst auf)
  let messungen;
  try { messungen = await messeAlles(url + (url.includes('?') ? '&' : '?') + 'hw=' + Date.now()); }
  catch (e) { console.log(`HERO: unklar (kein Browser oder Messung abgebrochen: ${String(e.message || e).slice(0, 80)})`); return; }   // nie «heil» ohne Messung, Zustand bleibt
  const b = bewerten(messungen);
  zustandSchreiben({ t: Date.now(), ok: b.ok, zeile: b.zeile, probleme: b.probleme.slice(0, 8) });
  if (alle || !b.ok) console.log(b.zeile);
}

const hauptDatei = () => { try { return pathToFileURL(fs.realpathSync(process.argv[1])).href; } catch { return ''; } };
if (process.argv[1] && import.meta.url === hauptDatei()) {
  const argv = process.argv.slice(2);
  if (argv.includes('--mutationen')) mutationen().then(c => process.exit(c));
  else if (argv.includes('--selbsttest')) selbsttest().then(c => process.exit(c), (e) => { console.log('❌ Selbsttest abgestürzt: ' + String(e && e.stack || e).slice(0, 300)); process.exit(1); });
  else lauf(argv).then(() => process.exit(0), (e) => { console.log('HERO: unklar (' + String(e && e.message || e).slice(0, 80) + ')'); process.exit(0); });
}
