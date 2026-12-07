#!/usr/bin/env node
/**
 * tools/pod_kaufleiste_wache.mjs — Wächter «POD-KAUFLEISTE» (07.12.2026): steht auf den Selbstgestalten-Seiten die klebende Handy-Leiste IM BILD?
 *
 * WARUM: Auf Produktseiten mit eigenem Gestalter (Designzwang) ersetzt blocks/buy-buttons.liquid den Kaufknopf durch den Link «Zuerst dein Design gestalten»;
 * die Theme-Leiste (.sticky-add-to-cart__bar) fehlt dort absichtlich (sie wäre ein zweiter Kaufknopf OHNE Design). Gemessen 07.12.2026 (Handy 390×844): Kaufknopf bei
 * 1623 / 1406 / 1695 / 1218 px, im ersten Bildschirm weder Preis noch Knopf. Die Änderung LX-KAUFLEISTE-POD-0712 (dropship/pod-kaufleiste-0712/, Bericht
 * dropship/POD-KAUFLEISTE-0712.md) setzt dort eine eigene Leiste `.lspod-leiste` (Preis + «Jetzt gestalten», springt zu #lspod-start). Dieses Gerät hält das fest:
 * jede Theme-Änderung, die sie wieder entfernt, verschiebt oder verdeckt, wird gemeldet (täglich über tools/taegliche_pruefungen.py, Eintrag POD-KAUFLEISTE).
 * tools/kaufleiste_pruefen.mjs misst NUR die Theme-Leiste und meldet für diese vier Seiten weiter «keine-leiste» — das ist dort kein Fehler, sondern ein anderes Bauteil.
 *
 * WAS ES MISST (je Selbstgestalten-Seite, Handy 390×844 mit Touch, frischer Browser-Kontext, nichts wird angetippt, nichts in den Warenkorb gelegt):
 *   SICHTBAR  genau EINE .lspod-leiste; sichtbar (display/visibility/opacity, auch durch Vorfahren) UND zu ≥ 98 % im Bild; Preis mit Zahl > 0; Knopf mit Text, mind. 36 px hoch,
 *             href="#lspod-start" mit vorhandenem Sprungziel, und der Mittelpunkt des Knopfes trifft den Knopf (nichts liegt darüber).
 *   NICHT     alles andere, mit Grund. Diagnose dazu: Marke LX-KAUFLEISTE-POD-0712 im ausgelieferten HTML (fehlt sie: Rückbau ODER ältere Kopie des Zwischenspeichers —
 *             dann mit ?preview_theme_id=<Live-Theme> oder WebFetch gegenprüfen), Personalisierung gesperrt (data-lspod-blocked: Adresse in der Liste streichen).
 *   GEGENPROBE  eine normale Produktseite (Liste GEGENPROBEN unten, die erste die klappt): Theme-Leiste data-stuck="true" UND keine .lspod-leiste. Zeigt, dass der
 *             Browser die klebende Leiste überhaupt erkennt und der Block nicht auf normale Seiten durchschlägt.
 *   EICHPROBE vor jeder Messung: vier künstliche Seiten (Leiste im Bild / keine / display:none / ausserhalb) und zwei normale (mit/ohne Theme-Leiste) laufen durch DIESELBE
 *             Messung; schlägt eine falsch aus, steht «Messgerät defekt» und keine Seite wird bewertet — ein NICHT kann nicht vom blinden Gerät kommen.
 *   Nicht messbar (HTTP 429/403/5xx, Zeitüberschreitung, Seite weg, Zeitbudget leer) ist «unklar» und zählt als ⚠️ — nie als sauber.
 *
 * Aufruf (Node: /opt/node22/bin/node):
 *   node tools/pod_kaufleiste_wache.mjs                     Live-Prüfung der Liste dropship/pod-kaufleiste-0712/seiten.txt (eine Adresse je Zeile, «#» = Kommentar)
 *   node tools/pod_kaufleiste_wache.mjs <url|/pfad> …         nur diese Seiten statt der Liste
 *   node tools/pod_kaufleiste_wache.mjs --seiten <datei>     andere Liste;  --normal <url|/pfad> (wiederholbar): andere Gegenprobe-Seiten
 *   node tools/pod_kaufleiste_wache.mjs --selbsttest         Gegenprobe des Messgeräts: künstliche Seiten (page.setContent) + Ende-zu-Ende gegen einen lokalen Server, kein Internet
 *   node tools/pod_kaufleiste_wache.mjs --formatprobe        druckt je eine echte Beispielausgabe «gut»/«schlecht» als JSON (für den Kreuztest in tools/taegliche_pruefungen.py)
 * Ausgang: 0 = alles stimmt · 1 = Befund oder unklar (letzte Zeile «⚠️ POD-KAUFLEISTE: …») · 2 = falscher Aufruf.   Schreibt nichts (keine Datei, kein Shop).
 * Umgebung (nur für Handläufe/Tests, alle optional): POD_WACHE_BASIS (https://luxestyle.ch), POD_WACHE_ABSTAND_MS (10000), POD_WACHE_BUDGET_MS (420000).
 * Bot-Schutz des Shops: ≥ 10 s Abstand zwischen zwei Seitenaufrufen; bei 429/403/Fehler 100 s bzw. 30 s Pause und EIN zweiter Versuch; Zeitbudget insgesamt 420 s.
 * Gemessen am Live-Shop 07.12.2026 mit tools/browser.mjs (Chromium, SPKI-Liste des Agent-Proxys). Selbsttest ausschliesslich ohne Netz (legt nur kurz eine Wegwerf-Datei im Temp-Ordner an und räumt sie wieder auf).
 */
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import os from 'node:os';
import { fileURLToPath } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
export const NAME = 'POD-KAUFLEISTE';
export const WARN = '⚠️';                       // «⚠️» MIT Variationsselektor — so sucht der Aufseher («^⚠️») und tools/taegliche_pruefungen.py
export const MARKE = 'LX-KAUFLEISTE-POD-0712';
const BASIS = process.env.POD_WACHE_BASIS || 'https://luxestyle.ch';
const SEITEN_DATEI = path.join(HIER, '..', 'dropship', 'pod-kaufleiste-0712', 'seiten.txt');
// Normale Produktseiten (gemessen 07.12.2026: Theme-Leiste data-stuck=true, keine .lspod-leiste). Die ersten beiden prüfte der unabhängige Layout-Prüfer,
// die letzten beiden sind Hero-Produkte der Startseite (templates/index.json home_hero_products) und bleiben darum im Sortiment. Die erste Seite, die klappt, zählt.
export const GEGENPROBEN = [
  '/products/schwarzer-langmantel-mit-fellkragen-602100',
  '/products/vintage-cap-heritage-washed-bestickt-unisex',
  '/products/kurze-kapuzenjacke-mit-fellkragen-626300',
  '/products/thermo-strumpfhose-mit-fleece-futter-065536',
];
const zahlAusUmgebung = (name, vorgabe) => { const w = process.env[name]; const z = Number(w); return w !== undefined && w !== '' && Number.isFinite(z) && z >= 0 ? z : vorgabe; };
const ABSTAND_MS = zahlAusUmgebung('POD_WACHE_ABSTAND_MS', 10000);
const BUDGET_MS = zahlAusUmgebung('POD_WACHE_BUDGET_MS', 420000);
const KONTEXT = { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true };
const warte = (ms) => new Promise((r) => setTimeout(r, ms));
const erste = (e) => String((e && e.message) || e).split('\n')[0].slice(0, 100);

// ───────────────────────────── reine Funktionen (kein Browser, kein Netz) ─────────────────────────────

/** Liest die Adressliste: je Zeile eine Adresse (https://…) oder ein Pfad (/products/…); leere Zeilen und Zeilen mit «#» am Anfang zählen nicht. */
export function leseSeiten(text, basis = BASIS) {
  const urls = []; const fehler = [];
  String(text).split(/\r?\n/).forEach((roh, i) => {
    const z = roh.trim();
    if (!z || z.startsWith('#')) return;
    if (/^https?:\/\/\S+$/i.test(z)) urls.push(z);
    else if (/^\/\S*$/.test(z)) urls.push(basis.replace(/\/+$/, '') + z);
    else fehler.push(`Zeile ${i + 1}: «${z.slice(0, 50)}» ist weder Adresse (https://…) noch Pfad (/products/…)`);
  });
  return { urls: [...new Set(urls)], fehler };
}

/** Kurzname einer Adresse für die Meldungszeile: letztes Pfadstück («shirt-zum-selbstgestalten»). */
export function kurz(url) {
  try { const p = new URL(url).pathname.split('/').filter(Boolean); return p.length ? p[p.length - 1] : new URL(url).host; } catch { return String(url).slice(0, 60); }
}

/** Urteil über die Messung der Leiste (siehe messeLeiste). Rein. ok = SICHTBAR; gruende = Befunde, der wichtigste zuerst. */
export function urteilLeiste(m) {
  const g = [];
  if (!m || !m.anzahl) return { ok: false, gruende: ['Leiste fehlt'] };
  if (m.anzahl > 1) g.push(`${m.anzahl} Leisten statt einer`);
  const c = m.css || {};
  const opa = m.opaEff !== undefined && m.opaEff !== null ? m.opaEff : Number(c.opacity);   // wirksame Deckkraft: Produkt über Leiste und alle Vorfahren
  if (c.display === 'none') g.push('display:none');
  else if (c.visibility && c.visibility !== 'visible') g.push(`visibility:${c.visibility}`);
  else if (Number.isFinite(opa) && opa < 0.5) g.push(`opacity:${Math.round(opa * 100) / 100}`);
  else if (m.cv === false) g.push('unsichtbar (Vorfahr ausgeblendet)');
  const b = m.bar;
  if (!b || !(b.w > 0) || !(b.h > 0)) { if (!g.length) g.push('ohne Fläche'); }
  else {
    const breite = Math.max(0, Math.min(m.vw, b.r) - Math.max(0, b.x)); const hoehe = Math.max(0, Math.min(m.vh, b.b) - Math.max(0, b.y));
    const anteil = (breite * hoehe) / (b.w * b.h);
    if (anteil < 0.98) g.push(`nicht im Bild (y=${Math.round(b.y)}..${Math.round(b.b)}, Bild 0..${m.vh}, ${Math.round(anteil * 100)} % sichtbar)`);
  }
  if (!g.length) {                                                       // nur eine sichtbare Leiste hat Preis und Knopf zu zeigen
    const zahl = m.preis == null ? NaN : parseFloat(String(m.preis).replace(/[^\d.,]/g, '').replace(',', '.'));
    if (m.preis == null || !/\d/.test(m.preis) || Number.isNaN(zahl)) g.push('Preis fehlt');
    else if (!(zahl > 0)) g.push('Preis 0');
    const k = m.knopf;
    if (!k) g.push('Knopf fehlt');
    else {
      if (!(k.w >= 60 && k.h >= 36)) g.push(`Knopf zu klein (${Math.round(k.w)}×${Math.round(k.h)} px)`);
      if (!m.knopfText) g.push('Knopf ohne Text');
      if (m.knopfHref !== '#lspod-start') g.push(`Knopf springt nicht zum Gestalter (href=${m.knopfHref})`);
      else if (!m.ziel) g.push('Sprungziel #lspod-start fehlt auf der Seite');
      if (m.treffer !== 'knopf') g.push(`Knopf verdeckt oder nicht antippbar (oben liegt ${m.treffer})`);
    }
  }
  return { ok: g.length === 0, gruende: g };
}

/** Urteil über eine NORMALE Produktseite (siehe messeNormal): Theme-Leiste klebt UND keine .lspod-leiste. Rein. */
export function urteilNormal(m) {
  const g = [];
  if (m && m.lspod > 0) g.push(`${m.lspod}× .lspod-leiste auf einer normalen Seite`);
  const s = m ? m.stuck : 'keine-messung';
  if (s === 'keine-leiste') g.push('Theme-Leiste fehlt (keine .sticky-add-to-cart__bar)');
  else if (s !== 'true') g.push(`Theme-Leiste klebt nicht (stuck=${s})`);
  return { ok: g.length === 0, gruende: g };
}

/** Diagnose zu «Leiste fehlt». lang = Seitenzeile (mit Handlungshinweis), sonst kurz für die ⚠️-Schlusszeile. */
const leisteHinweis = (p, lang = false) => {
  if (!p.urteil.gruende.includes('Leiste fehlt')) return '';
  if (p.m && p.m.gesperrt) return lang ? ' (Personalisierung gesperrt, data-lspod-blocked: Adresse in seiten.txt streichen?)' : ' (gesperrt, data-lspod-blocked: Adresse streichen?)';
  if (p.m && p.m.marke) return ' (Marke da, Leiste nicht)';
  return lang ? ' (Marke fehlt: Rückbau oder alte Kopie des Zwischenspeichers? mit ?preview_theme_id=<Live-Theme> gegenprüfen)' : ' (Marke fehlt: Rückbau oder alter Zwischenspeicher?)';
};

/** Eine Ausgabezeile je Selbstgestalten-Seite. */
export function zeileSeite(r) {
  if (r.status === 'weg') return `WEG      ${r.hinweis} ${r.url}`;
  if (r.status !== 'ok') return `UNKLAR   ${r.hinweis} ${r.url}`;
  const m = r.m; const zusatz = r.umgeleitet ? ` (umgeleitet nach ${r.umgeleitet})` : '';
  if (r.urteil.ok) return `SICHTBAR leiste y=${Math.round(m.bar.y)}..${Math.round(m.bar.b)} preis=${m.preis} knopf=${Math.round(m.knopf.w)}x${Math.round(m.knopf.h)}px marke=${m.marke ? 'ja' : 'nein'}${zusatz} ${r.url}`;
  return `NICHT    ${r.urteil.gruende.join(', ')}${leisteHinweis(r, true)}${zusatz} ${r.url}`;
}

/** Eine Ausgabezeile je Gegenprobe-Seite. */
export function zeileNormal(r) {
  if (r.status === 'weg') return `GEGENPROBE weg      ${r.hinweis} ${r.url}`;
  if (r.status !== 'ok') return `GEGENPROBE unklar   ${r.hinweis} ${r.url}`;
  if (r.urteil.ok) return `GEGENPROBE ok       Theme-Leiste stuck=${r.m.stuck}, keine .lspod-leiste ${r.url}`;
  return `GEGENPROBE NICHT    ${r.urteil.gruende.join(', ')} ${r.url}`;
}

/** Schlusszeile und Ausstiegscode. pod = Ergebnisse der Selbstgestalten-Seiten, gegen = {ok, kurz | grund}. Exit 0 NUR wenn alles stimmt; die ⚠️-Zeile ist immer die letzte. */
export function abschluss(pod, gegen) {
  const n = pod.length; const gut = pod.filter((p) => p.status === 'ok' && p.urteil.ok);
  const probleme = [];
  for (const p of pod) {
    if (p.status === 'ok' && !p.urteil.ok) probleme.push(`${p.kurz}: ${p.urteil.gruende[0]}${leisteHinweis(p)}`);
    else if (p.status === 'weg') probleme.push(`${p.kurz}: ${p.hinweis}`);
    else if (p.status !== 'ok') probleme.push(`${p.kurz}: unklar — ${p.hinweis}`);
  }
  if (!gegen.ok) probleme.push(`Gegenprobe: ${gegen.grund}`);
  if (!n) probleme.push('keine Adressen in der Liste');
  if (!probleme.length) return { exit: 0, zeile: `${NAME}: ${gut.length} von ${n} Selbstgestalten-Seiten mit Leiste im Bild (Preis + Knopf), Gegenprobe ok (${gegen.kurz}: Theme-Leiste stuck=true, keine .lspod-leiste)` };
  return { exit: 1, zeile: `${WARN} ${NAME}: ${gut.length} von ${n} Selbstgestalten-Seiten mit Leiste im Bild — ${probleme.join('; ')}${gegen.ok ? ' · Gegenprobe ok' : ''} → dropship/POD-KAUFLEISTE-0712.md` };
}

// ───────────────────────────── Messung im Browser (Funktionen laufen IN der Seite: keine Verweise nach aussen!) ─────────────────────────────

/** Rohdaten der Leiste. Wird in die Seite geschickt (page.evaluate) — darf nichts ausserhalb von sich selbst benutzen. */
export function messeLeiste() {
  const vw = window.innerWidth, vh = window.innerHeight;
  const alle = document.querySelectorAll('.lspod-leiste');
  const bar = alle[0] || null;
  const rechteck = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return { x: b.left, y: b.top, w: b.width, h: b.height, r: b.right, b: b.bottom }; };
  const beschreibe = (e) => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/)[0] : '');
  const cs = bar ? getComputedStyle(bar) : null;
  const preisEl = bar ? bar.querySelector('.lspod-leiste__betrag') : null;
  const knopfEl = bar ? bar.querySelector('.lspod-leiste__button') : null;
  const kr = rechteck(knopfEl);
  let treffer = null;
  if (kr && kr.w > 0 && kr.h > 0) {
    const t = document.elementFromPoint(kr.x + kr.w / 2, kr.y + kr.h / 2);
    treffer = !t ? 'nichts' : (t.closest('.lspod-leiste__button') ? 'knopf' : beschreibe(t));
  }
  let opaEff = null;
  if (bar) { opaEff = 1; for (let e = bar; e && e.nodeType === 1; e = e.parentElement) opaEff *= Number(getComputedStyle(e).opacity); }
  let cv = null;
  if (bar && typeof bar.checkVisibility === 'function') {
    try { cv = bar.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true, opacityProperty: true, visibilityProperty: true }); } catch (e) { cv = null; }
  }
  return {
    vw, vh, anzahl: alle.length, bar: rechteck(bar), cv, opaEff,
    css: cs ? { display: cs.display, visibility: cs.visibility, opacity: cs.opacity, position: cs.position, z: cs.zIndex } : null,
    preis: preisEl ? preisEl.textContent.replace(/\s+/g, ' ').trim() : null,
    knopf: kr, knopfText: knopfEl ? (knopfEl.innerText || knopfEl.textContent || '').replace(/\s+/g, ' ').trim() : null,
    knopfHref: knopfEl ? knopfEl.getAttribute('href') : null, ziel: !!document.getElementById('lspod-start'), treffer,
    marke: document.documentElement.outerHTML.indexOf('LX-KAUFLEISTE-POD-0712') !== -1,
    designzwang: !!document.querySelector('.lspod-designzwang'), gesperrt: !!document.querySelector('[data-lspod-blocked], .lspod-v63-blocked'),
    breite: document.documentElement.scrollWidth,
  };
}

/** Rohdaten einer normalen Produktseite: Zustand der Theme-Leiste und ob eine .lspod-leiste (fälschlich) da ist. Läuft IN der Seite. */
export function messeNormal() {
  const th = document.querySelector('.sticky-add-to-cart__bar');
  return {
    stuck: th ? (th.dataset.stuck === undefined ? 'ohne-attribut' : th.dataset.stuck) : 'keine-leiste',
    lspod: document.querySelectorAll('.lspod-leiste, [data-lspod-leiste]').length, vw: window.innerWidth, vh: window.innerHeight,
  };
}

/** Misst wiederholt (alle taktMs, höchstens fristMs lang) und gibt zurück, sobald ZWEI Messungen hintereinander «ok» sind — die Leiste blendet sich beim Laden ein und die Seite
 *  setzt Attribute erst nach dem Laden. Ist bis zur Frist nie «ok», zählt die letzte Messung. */
export async function messeStabil(page, messe, urteil, fristMs, taktMs) {
  const ende = Date.now() + fristMs; let folge = 0; let m = null; let u = null;
  for (;;) {
    m = await page.evaluate(messe); u = urteil(m);
    if (u.ok) { folge++; if (folge >= 2) break; } else folge = 0;
    if (Date.now() >= ende) break;
    await page.waitForTimeout(taktMs);
  }
  return { m, urteil: u };
}

// ───────────────────────────── künstliche Seiten: Eichprobe vor jeder Messung und Selbsttest ─────────────────────────────

const KOPF = '<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>künstlich</title>'
  + '<style>html,body{margin:0;padding:0}main{height:3000px;background:#eee}</style></head><body>';
const FUSS = '</body></html>';
const L_STIL = 'display:flex;align-items:center;justify-content:space-between;gap:10px;position:fixed;left:0;right:0;bottom:0;z-index:4;box-sizing:border-box;margin:0;height:57px;padding:6px 66px 6px 14px;background:#fff;border-top:1px solid #ccc;font:16px sans-serif';
const L_PREIS = '<div class="lspod-leiste__preis" data-lspod-preis><span class="lspod-leiste__betrag">CHF 27.90</span></div>';
const K_STIL = 'display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 18px;background:#2c2c2c;color:#faf7f2;text-decoration:none';
const L_KNOPF = `<a class="button lspod-leiste__button" href="#lspod-start" style="${K_STIL}">🎨 Jetzt gestalten</a>`;
const ZIEL = '<div id="lspod-start" class="lsp6">Gestalter</div>';
const leiste = ({ stil = '', preis = L_PREIS, knopf = L_KNOPF, vorher = '', nachher = '' } = {}) => `${vorher}<div class="lspod-leiste" data-lspod-leiste style="${L_STIL};${stil}">${preis}${knopf}</div>${nachher}`;
const seite = (inhalt, ziel = ZIEL) => `${KOPF}<main>Seiteninhalt</main>${ziel}${inhalt}${FUSS}`;
const theme = (stuck = 'true') => `<div class="sticky-add-to-cart__bar" data-stuck="${stuck}" style="position:fixed;left:0;right:0;bottom:0;height:68px;background:#fff">Theme-Leiste</div>`;

/** Fälle der Leiste: ok = soll SICHTBAR melden; g = Textstück, das in den Gründen stehen muss; eich = gehört zur Eichprobe vor jeder Live-Messung. */
export const FAELLE = [
  { n: 'Leiste im Bild (Normalfall)', h: seite(leiste()), ok: true, eich: true },
  { n: 'keine Leiste', h: seite(''), ok: false, g: 'Leiste fehlt', eich: true },
  { n: 'Leiste mit display:none', h: seite(leiste({ stil: 'display:none' })), ok: false, g: 'display:none', eich: true },
  { n: 'Leiste ausserhalb des Bildes (fest, unter dem Rand)', h: seite(leiste({ stil: 'bottom:-200px' })), ok: false, g: 'nicht im Bild', eich: true },
  { n: 'Leiste ausserhalb des Bildes (nicht klebend, am Seitenende)', h: seite(leiste({ stil: 'position:static' })), ok: false, g: 'nicht im Bild' },
  { n: 'Leiste nur halb im Bild', h: seite(leiste({ stil: 'bottom:-30px' })), ok: false, g: 'nicht im Bild' },
  { n: 'Leiste zu breit (läuft rechts hinaus)', h: seite(leiste({ stil: 'right:auto;width:500px' })), ok: false, g: 'nicht im Bild' },
  { n: 'visibility:hidden', h: seite(leiste({ stil: 'visibility:hidden' })), ok: false, g: 'visibility:hidden' },
  { n: 'opacity:0', h: seite(leiste({ stil: 'opacity:0' })), ok: false, g: 'opacity:0' },
  { n: 'Vorfahr mit opacity:0', h: seite(leiste({ vorher: '<div style="opacity:0">', nachher: '</div>' })), ok: false, g: 'opacity:0' },
  { n: 'Vorfahr mit display:none', h: seite(leiste({ vorher: '<div style="display:none">', nachher: '</div>' })), ok: false, g: 'Vorfahr' },
  { n: 'Preis leer', h: seite(leiste({ preis: '<div class="lspod-leiste__preis"><span class="lspod-leiste__betrag"></span></div>' })), ok: false, g: 'Preis fehlt' },
  { n: 'Preis ohne Zahl', h: seite(leiste({ preis: '<div class="lspod-leiste__preis"><span class="lspod-leiste__betrag">CHF –</span></div>' })), ok: false, g: 'Preis fehlt' },
  { n: 'Preis 0', h: seite(leiste({ preis: '<div class="lspod-leiste__preis"><span class="lspod-leiste__betrag">CHF 0.00</span></div>' })), ok: false, g: 'Preis 0' },
  { n: 'Preis ohne eigenes Betrags-Element', h: seite(leiste({ preis: '<div class="lspod-leiste__preis">CHF 27.90</div>' })), ok: false, g: 'Preis fehlt' },
  { n: 'kein Knopf', h: seite(leiste({ knopf: '' })), ok: false, g: 'Knopf fehlt' },
  { n: 'Knopf ohne Text', h: seite(leiste({ knopf: `<a class="button lspod-leiste__button" href="#lspod-start" style="${K_STIL};min-width:100px"></a>` })), ok: false, g: 'ohne Text' },
  { n: 'Knopf zu klein', h: seite(leiste({ knopf: `<a class="button lspod-leiste__button" href="#lspod-start" style="display:inline-block;width:20px;height:10px;background:#000">x</a>` })), ok: false, g: 'zu klein' },
  { n: 'Knopf mit falschem Sprungziel', h: seite(leiste({ knopf: L_KNOPF.replace('#lspod-start', '#woanders') })), ok: false, g: 'springt nicht zum Gestalter' },
  { n: 'Sprungziel fehlt auf der Seite', h: seite(leiste(), ''), ok: false, g: 'Sprungziel' },
  { n: 'Knopf von einer Fläche überdeckt', h: seite(leiste({ nachher: '<div style="position:fixed;left:150px;top:770px;width:200px;height:74px;z-index:99;background:rgba(0,0,0,0.01)"></div>' })), ok: false, g: 'verdeckt' },
  { n: 'Knopf nicht antippbar (pointer-events:none)', h: seite(leiste({ knopf: L_KNOPF.replace('style="', 'style="pointer-events:none;') })), ok: false, g: 'verdeckt' },
  { n: 'zwei Leisten', h: seite(leiste() + leiste()), ok: false, g: '2 Leisten' },
  { n: 'Hilfe-Knopf rechts neben dem Knopf (wie im Shop)', h: seite(leiste({ nachher: '<button style="position:fixed;right:10px;bottom:14px;width:48px;height:48px;z-index:5;border-radius:50%">?</button>' })), ok: true },
  { n: 'Cookie-Banner unten, Leiste darüber (wie im Shop)', h: seite(leiste({ stil: 'bottom:46px', nachher: '<div style="position:fixed;left:0;right:0;bottom:0;height:46px;z-index:99999;background:#ddd">Cookies</div>' })), ok: true },
];
/** Fälle normaler Seiten: ok = Gegenprobe besteht. */
export const FAELLE_NORMAL = [
  { n: 'normale Seite: Theme-Leiste klebt, keine .lspod-leiste', h: seite(theme('true'), ''), ok: true, eich: true },
  { n: 'normale Seite ohne Theme-Leiste', h: seite('', ''), ok: false, g: 'Theme-Leiste fehlt', eich: true },
  { n: 'normale Seite: Theme-Leiste klebt nicht (data-stuck=false)', h: seite(theme('false'), ''), ok: false, g: 'klebt nicht' },
  { n: 'normale Seite: Theme-Leiste ohne Attribut data-stuck', h: seite('<div class="sticky-add-to-cart__bar">x</div>', ''), ok: false, g: 'ohne-attribut' },
  { n: 'normale Seite mit durchgeschlagener .lspod-leiste', h: seite(theme('true') + leiste(), ''), ok: false, g: 'auf einer normalen Seite' },
];
const EICH_N = FAELLE.filter((f) => f.eich).length + FAELLE_NORMAL.filter((f) => f.eich).length;

/** Eichprobe: die Eich-Fälle laufen durch dieselbe Messung wie die echten Seiten. Gibt die Abweichungen zurück (leer = Gerät in Ordnung). */
async function eichprobe(browser, o) {
  const abw = []; const ctx = await browser.newContext(KONTEXT);
  try {
    const p = await ctx.newPage();
    for (const f of FAELLE.filter((x) => x.eich)) {
      await p.setContent(f.h, { waitUntil: 'load' });
      const u = o.urteilLeiste(await p.evaluate(messeLeiste));
      if (u.ok !== f.ok) abw.push(`«${f.n}» meldet ${u.ok ? 'SICHTBAR' : 'NICHT'} statt ${f.ok ? 'SICHTBAR' : 'NICHT'}`);
    }
    for (const f of FAELLE_NORMAL.filter((x) => x.eich)) {
      await p.setContent(f.h, { waitUntil: 'load' });
      const u = o.urteilNormal(await p.evaluate(messeNormal));
      if (u.ok !== f.ok) abw.push(`«${f.n}» meldet ${u.ok ? 'ok' : 'NICHT'} statt ${f.ok ? 'ok' : 'NICHT'}`);
    }
  } catch (e) { abw.push(`Eichprobe abgestürzt (${erste(e)})`); } finally { await ctx.close().catch(() => {}); }
  return abw;
}

// ───────────────────────────── Live-Lauf ─────────────────────────────

async function pruefeSeite(browser, url, art, o, z) {
  const k = kurz(url);
  const [messe, urteil, frist] = art === 'pod' ? [messeLeiste, o.urteilLeiste, o.fristMs] : [messeNormal, o.urteilNormal, o.fristNormalMs];
  let meldung = 'nicht gemessen';
  for (let versuch = 1; versuch <= 2; versuch++) {
    if (z.rest() < o.minRestMs) return { url, kurz: k, status: 'unklar', http: null, hinweis: 'Zeitbudget aufgebraucht, nicht gemessen' };
    await z.vorNavigation();
    const ctx = await browser.newContext(KONTEXT);
    try {
      const page = await ctx.newPage();
      let antwort = null; let fehler = '';
      try { antwort = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: o.ladeMs }); } catch (e) { fehler = erste(e); }
      const status = antwort ? antwort.status() : null;
      if (status === 200) {
        const r = await messeStabil(page, messe, urteil, frist, o.taktMs);
        let umgeleitet = '';
        try { const neu = new URL(page.url()); if (neu.pathname !== new URL(url).pathname) umgeleitet = neu.pathname; } catch { /* ohne Angabe */ }
        return { url, kurz: k, status: 'ok', http: 200, umgeleitet, ...r };
      }
      if (status === 404 || status === 410) return { url, kurz: k, status: 'weg', http: status, hinweis: `HTTP ${status} — Seite nicht mehr da, Adresse prüfen` };
      meldung = status ? `HTTP ${status}${status === 429 || status === 403 ? ' (gedrosselt)' : ''}` : `Abruf misslungen (${fehler || 'ohne Antwort'})`;
    } catch (e) { meldung = `Messung abgebrochen (${erste(e)})`; } finally { await ctx.close().catch(() => {}); }
    if (versuch === 1) { const pause = /gedrosselt/.test(meldung) ? o.pauseDrosselMs : o.pauseFehlerMs; if (z.rest() < pause + o.minRestMs) break; await warte(pause); }
  }
  return { url, kurz: k, status: 'unklar', http: null, hinweis: `${meldung}, nicht gemessen` };
}

/** Gegenprobe: die erste normale Seite, die klappt. Eine .lspod-leiste auf einer normalen Seite ist sofort ein Befund (kein Ausweichen auf die nächste). */
async function gegenprobe(browser, o, z, aus) {
  let grund = 'keine normale Produktseite messbar';
  for (const pfad of o.normal) {
    const url = /^https?:/i.test(pfad) ? pfad : o.basis.replace(/\/+$/, '') + pfad;
    const r = await pruefeSeite(browser, url, 'normal', o, z); aus(zeileNormal(r));
    if (r.status !== 'ok') { grund = `${r.kurz}: ${r.hinweis}`; continue; }
    if (r.urteil.ok) return { ok: true, kurz: r.kurz };
    grund = `${r.kurz}: ${r.urteil.gruende[0]}`;
    if (r.m && r.m.lspod > 0) return { ok: false, grund };
  }
  return { ok: false, grund: o.normal.length > 1 ? `${grund} (alle ${o.normal.length} Seiten der Liste versucht)` : grund };
}

/** Der ganze Lauf. opt überschreibt die Vorgaben (die Tests tun das). Gibt {exit, zeilen, schluss} zurück; alle Zeilen laufen auch durch opt.ausgabe. */
export async function lauf(opt = {}) {
  const o = {
    basis: BASIS, seiten: [], normal: GEGENPROBEN, abstandMs: ABSTAND_MS, budgetMs: BUDGET_MS, minRestMs: 25000, ladeMs: 45000, fristMs: 9000, fristNormalMs: 6000, taktMs: 600,
    pauseDrosselMs: 100000, pauseFehlerMs: 30000, ausgabe: (z) => console.log(z), urteilLeiste, urteilNormal, browser: null, eichen: true, ...opt,
  };
  const zeilen = [];
  const aus = (z) => { zeilen.push(z); o.ausgabe(z); };
  const ende = (exit, z) => { aus(z); return { exit, zeilen, schluss: z }; };
  const fristEnde = Date.now() + o.budgetMs;
  const z = { rest: () => fristEnde - Date.now(), letzte: 0, async vorNavigation() { const w = this.letzte ? Math.max(0, o.abstandMs - (Date.now() - this.letzte)) : 0; if (w) await warte(w); this.letzte = Date.now(); } };
  if (!o.seiten.length) return ende(1, `${WARN} ${NAME}: unklar — keine Adressen in der Liste (dropship/pod-kaufleiste-0712/seiten.txt)`);
  let browser = o.browser; let eigener = false;
  if (!browser) {
    try { const { starte } = await import(new URL('./browser.mjs', import.meta.url).href); browser = await starte(); eigener = true; }
    catch (e) { return ende(1, `${WARN} ${NAME}: unklar — Browser nicht startbar (${erste(e)})`); }
  }
  try {
    if (o.eichen) {
      const abw = await eichprobe(browser, o);
      if (abw.length) return ende(1, `${WARN} ${NAME}: Messgerät defekt (Eichprobe: ${abw.join('; ')}) — Seiten nicht bewertet`);
      aus(`EICHPROBE ok (${EICH_N} künstliche Seiten durch dieselbe Messung: Leiste im Bild → SICHTBAR; keine Leiste, display:none, ausserhalb → NICHT; Theme-Leiste mit/ohne → ok/NICHT)`);
    }
    const pod = [];
    for (const url of o.seiten) { const r = await pruefeSeite(browser, url, 'pod', o, z); pod.push(r); aus(zeileSeite(r)); }
    const gegen = await gegenprobe(browser, o, z, aus);
    const a = abschluss(pod, gegen);
    return ende(a.exit, a.zeile);
  } catch (e) {
    return ende(1, `${WARN} ${NAME}: unklar — Messung abgestürzt (${erste(e)})`);
  } finally { if (eigener) await browser.close().catch(() => {}); }
}

// ───────────────────────────── Ausgabeprobe für den Kreuztest in tools/taegliche_pruefungen.py ─────────────────────────────

/** Echte Beispielausgaben aus den echten Formatierfunktionen (synthetische Messwerte, kein Browser): so merkt tools/taegliche_pruefungen.py, wenn jemand hier das Präfix ändert. */
export function formatprobe() {
  const messung = { bar: { x: 0, y: 787, w: 390, h: 57, r: 390, b: 844 }, preis: 'CHF 27.90', knopf: { x: 156, y: 794, w: 168, h: 44 }, marke: true, gesperrt: false };
  const gut = (k) => ({ url: `https://luxestyle.ch/products/${k}`, kurz: k, status: 'ok', http: 200, umgeleitet: '', m: messung, urteil: { ok: true, gruende: [] } });
  const nicht = { url: 'https://luxestyle.ch/products/tasse-zum-selbstgestalten', kurz: 'tasse-zum-selbstgestalten', status: 'ok', http: 200, umgeleitet: '', m: { ...messung, marke: false }, urteil: { ok: false, gruende: ['Leiste fehlt'] } };
  const unklar = { url: 'https://luxestyle.ch/products/spiral-notizbuch-selbst-gestalten', kurz: 'spiral-notizbuch-selbst-gestalten', status: 'unklar', http: null, hinweis: 'HTTP 429 (gedrosselt), nicht gemessen' };
  const gutPod = ['shirt-zum-selbstgestalten', 'tasse-zum-selbstgestalten', 'unisex-hoodie-selbst-gestalten', 'spiral-notizbuch-selbst-gestalten'].map(gut);
  const schlechtPod = [gut('shirt-zum-selbstgestalten'), nicht, gut('unisex-hoodie-selbst-gestalten'), unklar];
  const normal = { url: 'https://luxestyle.ch/products/schwarzer-langmantel-mit-fellkragen-602100', kurz: 'schwarzer-langmantel-mit-fellkragen-602100', status: 'ok', http: 200, m: { stuck: 'true' }, urteil: { ok: true, gruende: [] } };
  const bauen = (pod, gegen, normalZeile) => { const a = abschluss(pod, gegen); return { rc: a.exit, out: [...pod.map(zeileSeite), normalZeile, a.zeile].join('\n') + '\n' }; };
  return {
    gut: bauen(gutPod, { ok: true, kurz: normal.kurz }, zeileNormal(normal)),
    schlecht: bauen(schlechtPod, { ok: false, grund: `${normal.kurz}: Theme-Leiste klebt nicht (stuck=false)` }, zeileNormal({ ...normal, m: { stuck: 'false' }, urteil: { ok: false, gruende: ['Theme-Leiste klebt nicht (stuck=false)'] } })),
  };
}

// ───────────────────────────── Selbsttest: künstliche Seiten + Ende-zu-Ende gegen einen lokalen Server ─────────────────────────────

/** Lokaler Server mit künstlichen Produktseiten (nur 127.0.0.1, kein Internet). zaehler: Anzahl Abrufe je Pfad. */
function baueServer() {
  const zaehler = new Map();
  const srv = http.createServer((req, res) => {
    const pfad = new URL(req.url, 'http://x').pathname; const nr = (zaehler.get(pfad) || 0) + 1; zaehler.set(pfad, nr);
    const antwort = (code, text = '') => { res.writeHead(code, { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' }); res.end(text); };
    switch (pfad) {
      case '/products/pod-ok-a': case '/products/pod-ok-b': return antwort(200, seite(leiste()));
      case '/products/pod-ohne': return antwort(200, seite(''));
      case '/products/pod-weg': return antwort(404, 'nicht gefunden');
      case '/products/pod-429': return antwort(429, 'zu viele Anfragen');
      case '/products/pod-429-einmal': return nr === 1 ? antwort(429, 'zu viele Anfragen') : antwort(200, seite(leiste()));
      case '/products/pod-gesperrt': return antwort(200, seite('<div data-lspod-blocked>gesperrt</div>'));
      case '/products/pod-weiter': res.writeHead(302, { location: '/products/pod-ok-a' }); return res.end();
      case '/products/normal-ok': return antwort(200, seite(theme('true'), ''));
      case '/products/normal-weg': return antwort(404, 'nicht gefunden');
      case '/products/normal-ohne-theme': return antwort(200, seite('', ''));
      case '/products/normal-mit-pod': return antwort(200, seite(theme('true') + leiste(), ''));
      default: return antwort(404, 'unbekannt');
    }
  });
  return { srv, zaehler };
}

async function selbsttest() {
  const fehler = []; let n = 0;
  const gleich = (name, ist, soll) => { n++; if (JSON.stringify(ist) !== JSON.stringify(soll)) fehler.push(`${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); };
  const wahr = (name, b) => { n++; if (!b) fehler.push(name); };

  // A — reine Funktionen
  gleich('WARN trägt den Variationsselektor U+FE0F (so sucht ihn der Aufseher)', Buffer.from(WARN, 'utf8').toString('hex'), 'e29aa0efb88f');
  const gutM = { vw: 390, vh: 844, anzahl: 1, bar: { x: 0, y: 787, w: 390, h: 57, r: 390, b: 844 }, cv: true, css: { display: 'flex', visibility: 'visible', opacity: '1' }, preis: 'CHF 27.90', knopf: { x: 156, y: 794, w: 168, h: 44 }, knopfText: '🎨 Jetzt gestalten', knopfHref: '#lspod-start', ziel: true, treffer: 'knopf' };
  gleich('urteil: Normalfall ok', urteilLeiste(gutM), { ok: true, gruende: [] });
  gleich('urteil: keine Messung → Leiste fehlt', urteilLeiste(null).gruende, ['Leiste fehlt']);
  gleich('urteil: anzahl 0 → Leiste fehlt', urteilLeiste({ ...gutM, anzahl: 0 }).gruende, ['Leiste fehlt']);
  const teil = (anteil) => ({ ...gutM, bar: { x: 0, y: 844 - 57 * anteil, w: 390, h: 57, r: 390, b: 844 + 57 * (1 - anteil) } });
  gleich('urteil: 99 % im Bild gelten als im Bild', urteilLeiste(teil(0.99)).ok, true);
  gleich('urteil: 97 % im Bild gelten nicht als im Bild', urteilLeiste(teil(0.97)).ok, false);
  gleich('urteil: Preis mit Hochkomma-Tausender (CHF 1’234.50) ok', urteilLeiste({ ...gutM, preis: 'CHF 1’234.50' }).ok, true);
  gleich('urteil: Preis mit Komma (CHF 27,90) ok', urteilLeiste({ ...gutM, preis: 'CHF 27,90' }).ok, true);
  gleich('urteil: opacity 0.4 → unsichtbar', urteilLeiste({ ...gutM, css: { ...gutM.css, opacity: '0.4' } }).gruende, ['opacity:0.4']);
  gleich('urteil: wirksame Deckkraft (Vorfahr) 0.3 → unsichtbar, auch wenn die Leiste selbst 1 hat', urteilLeiste({ ...gutM, opaEff: 0.3 }).gruende, ['opacity:0.3']);
  gleich('urteil: opacity 0.6 bleibt sichtbar', urteilLeiste({ ...gutM, css: { ...gutM.css, opacity: '0.6' } }).ok, true);
  gleich('urteil: checkVisibility fehlt (null) blockiert nicht', urteilLeiste({ ...gutM, cv: null }).ok, true);
  gleich('urteil: Knopf 59 px breit → zu klein', urteilLeiste({ ...gutM, knopf: { x: 156, y: 794, w: 59, h: 44 } }).gruende.length, 1);
  gleich('urteil: Knopf 60×36 px noch in Ordnung', urteilLeiste({ ...gutM, knopf: { x: 156, y: 794, w: 60, h: 36 } }).ok, true);
  gleich('urteil: Treffer «nichts» (Knopf ausserhalb) → verdeckt', urteilLeiste({ ...gutM, treffer: 'nichts' }).ok, false);
  gleich('normal: ok', urteilNormal({ stuck: 'true', lspod: 0 }).ok, true);
  gleich('normal: stuck=false → NICHT', urteilNormal({ stuck: 'false', lspod: 0 }).ok, false);
  gleich('normal: .lspod-leiste da → NICHT (auch bei stuck=true)', urteilNormal({ stuck: 'true', lspod: 1 }).ok, false);
  gleich('normal: keine Messung → NICHT', urteilNormal(null).ok, false);
  const l1 = leseSeiten('# Kommentar\n\nhttps://luxestyle.ch/products/a\n  /products/b  \n/products/b\nhttp://x.test/c\r\n', 'https://luxestyle.ch/');
  gleich('Liste: Kommentar/leer/Pfad/Dublette/CRLF', l1, { urls: ['https://luxestyle.ch/products/a', 'https://luxestyle.ch/products/b', 'http://x.test/c'], fehler: [] });
  gleich('Liste: Unsinnszeile wird gemeldet, nicht verschluckt', leseSeiten('shirt-zum-selbstgestalten\nhttps://x.test/a b\n').fehler.length, 2);
  gleich('Liste: leerer Text → keine Adressen', leseSeiten('').urls, []);
  gleich('kurz: letztes Pfadstück', kurz('https://luxestyle.ch/products/shirt-zum-selbstgestalten?x=1'), 'shirt-zum-selbstgestalten');
  const okR = (k) => ({ url: 'u/' + k, kurz: k, status: 'ok', m: { bar: { y: 787, b: 844 }, preis: 'CHF 1', knopf: { w: 168, h: 44 }, marke: true }, urteil: { ok: true, gruende: [] } });
  gleich('abschluss: alles gut → Exit 0, Zeile ohne ⚠️, nennt «4 von 4»', ((a) => [a.exit, a.zeile.startsWith(NAME), a.zeile.includes('4 von 4')])(abschluss([okR('a'), okR('b'), okR('c'), okR('d')], { ok: true, kurz: 'x' })), [0, true, true]);
  const schlecht = { url: 'u/s', kurz: 's', status: 'ok', m: { marke: false }, urteil: { ok: false, gruende: ['Leiste fehlt'] } };
  const a1 = abschluss([okR('a'), schlecht], { ok: true, kurz: 'x' });
  gleich('abschluss: eine Seite ohne Leiste → Exit 1, ⚠️-Zeile mit Namen und Grund', [a1.exit, a1.zeile.startsWith(`${WARN} ${NAME}: 1 von 2`), a1.zeile.includes('s: Leiste fehlt')], [1, true, true]);
  gleich('abschluss: unklare Seite → Exit 1', abschluss([okR('a'), { url: 'u/u', kurz: 'u', status: 'unklar', hinweis: 'HTTP 429' }], { ok: true, kurz: 'x' }).exit, 1);
  gleich('abschluss: weggefallene Seite → Exit 1', abschluss([okR('a'), { url: 'u/w', kurz: 'w', status: 'weg', hinweis: 'HTTP 404' }], { ok: true, kurz: 'x' }).exit, 1);
  gleich('abschluss: Gegenprobe gescheitert → Exit 1, auch wenn alle Seiten gut sind', abschluss([okR('a')], { ok: false, grund: 'g' }).exit, 1);
  gleich('abschluss: keine Seiten → Exit 1 (leere Liste ist kein «sauber»)', abschluss([], { ok: true, kurz: 'x' }).exit, 1);
  gleich('Zeile: Seite ohne Marke nennt den Rückbau/Zwischenspeicher', zeileSeite(schlecht).includes('Marke fehlt'), true);
  gleich('Zeile: gesperrte Seite nennt die Sperre', zeileSeite({ ...schlecht, m: { marke: false, gesperrt: true } }).includes('data-lspod-blocked'), true);
  gleich('Schlusszeile: kurze Diagnose, Hinweis auf den Bericht, keine lange Anleitung', ((z) => [z.includes('Marke fehlt'), z.endsWith('→ dropship/POD-KAUFLEISTE-0712.md'), z.includes('preview_theme_id')])(abschluss([schlecht], { ok: true, kurz: 'x' }).zeile), [true, true, false]);
  const fp = formatprobe();
  gleich('Ausgabeprobe «gut»: Exit 0, keine Zeile mit ⚠️', [fp.gut.rc, fp.gut.out.includes(WARN)], [0, false]);
  gleich('Ausgabeprobe «schlecht»: Exit 1, letzte Zeile beginnt mit ⚠️ POD-KAUFLEISTE:', [fp.schlecht.rc, fp.schlecht.out.trimEnd().split('\n').pop().startsWith(`${WARN} ${NAME}:`)], [1, true]);

  // B — künstliche Seiten durch die ECHTE Messung (Browser, kein Netz)
  const { starte } = await import(new URL('./browser.mjs', import.meta.url).href);
  const browser = await starte();
  const ctx = await browser.newContext(KONTEXT); const p = await ctx.newPage();
  try {
    for (const f of FAELLE) {
      await p.setContent(f.h, { waitUntil: 'load' });
      const u = urteilLeiste(await p.evaluate(messeLeiste));
      gleich(`Leiste «${f.n}» → ${f.ok ? 'SICHTBAR' : 'NICHT'}`, u.ok, f.ok);
      if (f.g) wahr(`Leiste «${f.n}»: Grund enthält «${f.g}» (war: ${u.gruende.join(' | ') || '—'})`, u.gruende.join(' | ').includes(f.g));
    }
    for (const f of FAELLE_NORMAL) {
      await p.setContent(f.h, { waitUntil: 'load' });
      const u = urteilNormal(await p.evaluate(messeNormal));
      gleich(`Normalseite «${f.n}» → ${f.ok ? 'ok' : 'NICHT'}`, u.ok, f.ok);
      if (f.g) wahr(`Normalseite «${f.n}»: Grund enthält «${f.g}» (war: ${u.gruende.join(' | ') || '—'})`, u.gruende.join(' | ').includes(f.g));
    }
    await p.setContent(seite(leiste()), { waitUntil: 'load' });
    const m = await p.evaluate(messeLeiste);
    gleich('Messung am Normalfall: 390 breit, Leiste y 787..844, Knopf trifft sich selbst', [m.vw, Math.round(m.bar.y), Math.round(m.bar.b), m.treffer, m.anzahl], [390, 787, 844, 'knopf', 1]);
    gleich('messeStabil: eine Seite, die erst später die Leiste bekommt, wird nach der Einblendung ok', await (async () => {
      await p.setContent(seite('') + '<script>setTimeout(function(){document.body.insertAdjacentHTML("beforeend", ' + JSON.stringify(leiste()) + ')}, 500)</script>', { waitUntil: 'load' });
      return (await messeStabil(p, messeLeiste, urteilLeiste, 4000, 150)).urteil.ok;
    })(), true);
    gleich('messeStabil: eine Leiste, die nur kurz im Bild steht und dann verschwindet, gilt NICHT als sichtbar (zwei Messungen hintereinander nötig)', await (async () => {
      await p.setContent(seite(leiste()) + '<script>setTimeout(function(){var l=document.querySelector(".lspod-leiste");l.parentNode.removeChild(l)}, 400)</script>', { waitUntil: 'load' });
      return (await messeStabil(p, messeLeiste, urteilLeiste, 1000, 800)).urteil.ok;
    })(), false);
    gleich('messeStabil: eine Seite, die nie eine Leiste bekommt, endet nach der Frist mit NICHT', await (async () => {
      await p.setContent(seite(''), { waitUntil: 'load' }); const t0 = Date.now(); const r = await messeStabil(p, messeLeiste, urteilLeiste, 600, 150);
      return [r.urteil.ok, Date.now() - t0 < 3000];
    })(), [false, true]);
  } finally { await ctx.close().catch(() => {}); }

  // B2 — Aufruf: falsche Argumente und kaputte Adresslisten enden ohne Browser mit Exit 2 bzw. 1 (nie mit 0)
  const fange = async (fn) => {
    const alt = [console.log, console.error]; const aus = [];
    console.log = (...a) => aus.push(a.join(' ')); console.error = (...a) => aus.push(a.join(' '));
    try { return { rc: await fn(), text: aus.join('\n') }; } finally { console.log = alt[0]; console.error = alt[1]; }
  };
  let r = await fange(() => main(['--gibtsnicht']));
  gleich('Aufruf: unbekanntes Argument → Exit 2, «nichts gestartet»', [r.rc, r.text.includes('nichts gestartet')], [2, true]);
  r = await fange(() => main(['--seiten', path.join(os.tmpdir(), 'pod-wache-gibt-es-nicht.txt')]));
  gleich('Aufruf: Adressliste fehlt → Exit 1 mit ⚠️-Zeile «unklar»', [r.rc, r.text.startsWith(`${WARN} ${NAME}: unklar — Adressliste nicht lesbar`)], [1, true]);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pod-wache-'));
  try {
    fs.writeFileSync(path.join(tmp, 'kaputt.txt'), '# ok\nshirt-zum-selbstgestalten\n');
    r = await fange(() => main(['--seiten', path.join(tmp, 'kaputt.txt')]));
    gleich('Aufruf: Adressliste mit Unsinnszeile → Exit 1, nennt die Zeile', [r.rc, r.text.startsWith(`${WARN} ${NAME}: unklar — Adressliste fehlerhaft`), r.text.includes('Zeile 2')], [1, true, true]);
    fs.writeFileSync(path.join(tmp, 'leer.txt'), '# nur Kommentare\n\n');
    r = await fange(() => main(['--seiten', path.join(tmp, 'leer.txt')]));
    gleich('Aufruf: Adressliste ohne Adressen → Exit 1 (kein «sauber» ohne Messung)', [r.rc, r.text.includes('keine Adressen')], [1, true]);
  } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
  const echteListe = leseSeiten(fs.existsSync(SEITEN_DATEI) ? fs.readFileSync(SEITEN_DATEI, 'utf8') : '');
  gleich('Aufruf: die echte Liste (seiten.txt) ist fehlerfrei, nicht leer, alle Adressen auf luxestyle.ch/products/', fs.existsSync(SEITEN_DATEI) ? [echteListe.fehler.length, echteListe.urls.length >= 1, echteListe.urls.every((u) => /^https:\/\/luxestyle\.ch\/products\/[a-z0-9-]+$/.test(u))] : 'in einer Kopie ohne Repo nicht prüfbar', fs.existsSync(SEITEN_DATEI) ? [0, true, true] : 'in einer Kopie ohne Repo nicht prüfbar');

  // C — Ende zu Ende: der echte Lauf (laden, messen, urteilen, Ausstiegscode) gegen einen lokalen Server
  const { srv, zaehler } = baueServer();
  await new Promise((r) => srv.listen(0, '127.0.0.1', r));
  const basis = `http://127.0.0.1:${srv.address().port}`;
  const szenario = async (name, seiten, normal, extra = {}) => {
    const r = await lauf({ browser, basis, seiten: seiten.map((s) => basis + s), normal, abstandMs: 0, pauseDrosselMs: 0, pauseFehlerMs: 0, fristMs: 700, fristNormalMs: 700, taktMs: 150, ladeMs: 8000, minRestMs: 0, budgetMs: 120000, ausgabe: () => {}, ...extra });
    return { name, ...r, text: r.zeilen.join('\n') };
  };
  const N = ['/products/normal-ok'];
  try {
    let s = await szenario('alles gut', ['/products/pod-ok-a', '/products/pod-ok-b'], N);
    gleich('Ende-zu-Ende «alles gut»: Exit 0, 2 SICHTBAR, Gegenprobe ok, Schlusszeile ohne ⚠️', [s.exit, s.zeilen.filter((z) => z.startsWith('SICHTBAR')).length, s.text.includes('GEGENPROBE ok'), s.schluss.startsWith(`${NAME}: 2 von 2`)], [0, 2, true, true]);
    gleich('Ende-zu-Ende: die Eichprobe läuft vor den Seiten und steht in der Ausgabe', s.zeilen[0].startsWith('EICHPROBE ok'), true);
    s = await szenario('eine Seite ohne Leiste', ['/products/pod-ok-a', '/products/pod-ohne'], N);
    gleich('Ende-zu-Ende «Seite ohne Leiste»: Exit 1, Zeile NICHT, ⚠️-Schlusszeile nennt die Seite', [s.exit, s.text.includes('NICHT    Leiste fehlt'), s.schluss.startsWith(`${WARN} ${NAME}: 1 von 2`), s.schluss.includes('pod-ohne: Leiste fehlt')], [1, true, true, true]);
    s = await szenario('Seite weg', ['/products/pod-ok-a', '/products/pod-weg'], N);
    gleich('Ende-zu-Ende «Seite weg (404)»: Exit 1, WEG-Zeile', [s.exit, s.text.includes('WEG      HTTP 404'), s.schluss.includes('pod-weg: HTTP 404')], [1, true, true]);
    s = await szenario('gedrosselt', ['/products/pod-ok-a', '/products/pod-429'], N);
    gleich('Ende-zu-Ende «HTTP 429 bleibt»: Exit 1, UNKLAR, nicht gemessen — nie sauber', [s.exit, s.text.includes('UNKLAR   HTTP 429 (gedrosselt)'), s.schluss.includes('unklar')], [1, true, true]);
    const vorher = zaehler.get('/products/pod-429') || 0;
    gleich('Ende-zu-Ende «HTTP 429»: genau ein zweiter Versuch (2 Abrufe)', vorher, 2);
    s = await szenario('429 nur einmal', ['/products/pod-429-einmal'], N);
    gleich('Ende-zu-Ende «429 nur einmal»: der zweite Versuch klappt → Exit 0', [s.exit, zaehler.get('/products/pod-429-einmal')], [0, 2]);
    s = await szenario('Umleitung', ['/products/pod-weiter'], N);
    gleich('Ende-zu-Ende «Umleitung»: wird gefolgt, in der Zeile vermerkt', [s.exit, s.text.includes('umgeleitet nach /products/pod-ok-a')], [0, true]);
    s = await szenario('Seite gesperrt', ['/products/pod-gesperrt'], N);
    gleich('Ende-zu-Ende «gesperrte Personalisierung»: Exit 1 mit Hinweis, Adresse zu streichen', [s.exit, s.schluss.includes('data-lspod-blocked')], [1, true]);
    s = await szenario('Gegenprobe-Ausweichseite', ['/products/pod-ok-a'], ['/products/normal-weg', '/products/normal-ohne-theme', '/products/normal-ok']);
    gleich('Ende-zu-Ende «Gegenprobe: erste Seite weg, zweite ohne Theme-Leiste, dritte gut»: Exit 0 (die erste, die klappt)', [s.exit, s.text.includes('GEGENPROBE weg'), s.text.includes('GEGENPROBE NICHT'), s.text.includes('GEGENPROBE ok')], [0, true, true, true]);
    s = await szenario('Gegenprobe durchgeschlagen', ['/products/pod-ok-a'], ['/products/normal-mit-pod', '/products/normal-ok']);
    gleich('Ende-zu-Ende «.lspod-leiste auf normaler Seite»: Exit 1 sofort, kein Ausweichen auf die nächste', [s.exit, s.schluss.includes('auf einer normalen Seite'), s.text.includes('normal-ok')], [1, true, false]);
    s = await szenario('Gegenprobe nirgends', ['/products/pod-ok-a'], ['/products/normal-weg', '/products/normal-ohne-theme']);
    gleich('Ende-zu-Ende «keine normale Seite klappt»: Exit 1 trotz guter Seiten', [s.exit, s.schluss.includes('Gegenprobe:')], [1, true]);
    s = await szenario('leere Liste', [], N);
    gleich('Ende-zu-Ende «leere Liste»: Exit 1 (kein «sauber» ohne Messung)', [s.exit, s.schluss.includes('keine Adressen')], [1, true]);
    s = await szenario('Zeitbudget leer', ['/products/pod-ok-a'], N, { budgetMs: 100, minRestMs: 25000 });
    gleich('Ende-zu-Ende «Zeitbudget leer»: nicht gemessen = unklar, Exit 1', [s.exit, s.text.includes('Zeitbudget')], [1, true]);
    const blind = { urteilLeiste: () => ({ ok: true, gruende: [] }) };
    s = await szenario('blindes Gerät: sagt immer SICHTBAR', ['/products/pod-ohne'], N, blind);
    gleich('Eichprobe schlägt an, wenn das Gerät IMMER «SICHTBAR» sagt: Exit 1, «Messgerät defekt», keine Seite bewertet', [s.exit, s.schluss.includes('Messgerät defekt'), s.zeilen.filter((z) => /^(SICHTBAR|NICHT|UNKLAR|WEG)\s/.test(z)).length], [1, true, 0]);
    s = await szenario('taubes Gerät: sagt immer NICHT', ['/products/pod-ok-a'], N, { urteilLeiste: () => ({ ok: false, gruende: ['x'] }) });
    gleich('Eichprobe schlägt an, wenn das Gerät IMMER «NICHT» sagt', [s.exit, s.schluss.includes('Messgerät defekt')], [1, true]);
    s = await szenario('blinde Gegenprobe', ['/products/pod-ok-a'], N, { urteilNormal: () => ({ ok: true, gruende: [] }) });
    gleich('Eichprobe schlägt an, wenn die Gegenprobe IMMER «ok» sagt', [s.exit, s.schluss.includes('Messgerät defekt')], [1, true]);
  } finally { srv.closeAllConnections && srv.closeAllConnections(); await new Promise((r) => srv.close(r)); await browser.close().catch(() => {}); }

  if (fehler.length) { console.log(`SELBSTTEST FEHLER (${fehler.length} von ${n}):\n  ` + fehler.join('\n  ')); return 1; }
  console.log(`SELBSTTEST OK (${n} Prüfungen: reine Funktionen, ${FAELLE.length} Leisten-Seiten, ${FAELLE_NORMAL.length} Normalseiten, Ende-zu-Ende gegen lokalen Server)`);
  return 0;
}

// ───────────────────────────── Aufruf ─────────────────────────────

async function main(argv) {
  if (argv.includes('--selbsttest')) return selbsttest();
  if (argv.includes('--formatprobe')) { console.log(JSON.stringify(formatprobe())); return 0; }
  const adressen = []; const normal = []; let liste = null;
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--seiten' && argv[i + 1]) liste = argv[++i];
    else if (a === '--normal' && argv[i + 1]) normal.push(argv[++i]);
    else if (/^https?:\/\//i.test(a) || a.startsWith('/')) adressen.push(a);
    else { console.error(`Unbekanntes Argument «${a}» — nichts gestartet. Aufruf: siehe Kopf von tools/pod_kaufleiste_wache.mjs`); return 2; }
  }
  let urls = [];
  if (adressen.length) urls = leseSeiten(adressen.join('\n')).urls;
  else {
    const datei = liste || SEITEN_DATEI;
    let text;
    try { text = fs.readFileSync(datei, 'utf8'); } catch (e) { console.log(`${WARN} ${NAME}: unklar — Adressliste nicht lesbar (${path.basename(datei)}: ${erste(e)})`); return 1; }
    const l = leseSeiten(text);
    if (l.fehler.length) { console.log(`${WARN} ${NAME}: unklar — Adressliste fehlerhaft (${l.fehler.join('; ')})`); return 1; }
    urls = l.urls;
  }
  const wache = setTimeout(() => { console.log(`${WARN} ${NAME}: unklar — das Gerät hing (Frist ${Math.round((BUDGET_MS + 120000) / 1000)} s überschritten), abgebrochen`); process.exit(1); }, BUDGET_MS + 120000);
  try { return (await lauf({ seiten: urls, ...(normal.length ? { normal } : {}) })).exit; } finally { clearTimeout(wache); }
}

const alsProgramm = (() => { try { return !!process.argv[1] && fs.realpathSync(process.argv[1]) === fs.realpathSync(fileURLToPath(import.meta.url)); } catch { return false; } })();
if (alsProgramm) main(process.argv.slice(2)).then((code) => process.exit(code), (e) => { console.log(`${WARN} ${NAME}: unklar — abgestürzt (${erste(e)})`); process.exit(1); });
