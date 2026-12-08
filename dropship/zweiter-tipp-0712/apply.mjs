// Kaufleiste am Handy: der ZWEITE Tipp legt die angezeigte Ausführung in den Warenkorb — Marke LX-KAUFLEISTE-ZWEITER-TIPP-0712, 08.12.2026
// (Betreiber «entscheide alles selber», Karte «Kaufleiste am Handy: zweiter Tipp direkt in den Warenkorb?», Standard JA «mit der Ausführung im Knopftext»).
// BEFUND (GEMESSEN 08.12. im Echtbrowser, Handy 390×844, Touch; messung_vorher.json): auf Produktseiten mit Auswahl zeigt die Leiste «Auswählen»; ein Tipp springt zur Auswahl (LED-Leuchte: Auswahl 704 von 720 px im Bild),
//   der nächste Tipp springt wieder (Warenkorb bleibt 0 → 0, Knopf bleibt «Auswählen»), solange die Besucherin nicht selbst etwas anderes wählt — wer mit der vorgewählten Ausführung zufrieden ist, kommt über die Leiste nie zum Einlegen.
// ÄNDERUNG (eine Datei: assets/sticky-add-to-cart.js, Live-Theme MAIN; alles in diesem Skript, vier Stellen; die Optik legt die Datei selbst als <style id="lx-kaufleiste-zweiter-tipp-0712"> an, ERST beim ersten Erreichen von «bereit» —
//   Normalseiten ohne Tipp, die Gewinnerseite und die Editor-Produkte bekommen weder Stil-Block noch neue Attribute):
//   Tipp 1 (unverändert) springt zur Auswahl und merkt sich das (#lxBereit); die Leiste zeigt dann «In den Warenkorb» + die angezeigte Ausführung im Knopf (data-lx-bereit, CSS-Variable --lx-sorte, aria-label);
//   Tipp 2 legt genau diese Ausführung ein (der bisherige Weg über den Hauptknopf des Formulars). Wählt die Besucherin selbst, gilt wie seit 03.12. das normale Warenkorb-Symbol.
//   Nur Seiten mit data-lx-leiste='an': die Rizinus-Seite (Gewinnerseite, 'aus'), Selbstgestalten-Seiten (haben diese Leiste gar nicht) und Desktop bleiben unverändert.
//
//   node dropship/zweiter-tipp-0712/apply.mjs                     Trockenlauf (Vorgabe): Diff, Prüfsummen, Prüfungen — schreibt NICHTS
//   LIVE=1 node dropship/zweiter-tipp-0712/apply.mjs              Sicherung (+ sha256) → themeFilesUpsert → Rücklesen (GENAU die erwartete Fassung, sonst Rückstellung)
//   ZURUECK=1 node dropship/zweiter-tipp-0712/apply.mjs           Trockenlauf des Rückwegs
//   ZURUECK=1 LIVE=1 node dropship/zweiter-tipp-0712/apply.mjs    nimmt NUR diese Änderung wieder heraus (spätere Änderungen anderer bleiben), liest zurück
//   node dropship/zweiter-tipp-0712/apply.mjs --selbsttest        ohne Netz: Anker, Rundlauf, Idempotenz, Syntax, Gegenproben (SPIEGEL=<lokale Kopie der Live-Datei> oder sicherung/…)
//   node dropship/zweiter-tipp-0712/apply.mjs --ausgabe <datei>   schreibt die neue Fassung lokal (für den Vorabtest im Browser: pruefen_live.mjs mit JS_DATEI)
// Letzte Zeile jeder Ausführung: «RESULT {json}». Ausstiegscodes: 0 ok · 2 Aufruf · 3 userErrors · 4 kein Token · 5 Anker/Zustand passt nicht (nichts geschrieben) · 6 Rücklesen abweichend (Rückstellung versucht) · 8 Theme ist nicht MAIN.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import crypto from 'node:crypto'; import { spawnSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';

const hier = path.dirname(fileURLToPath(import.meta.url));
const shop = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';
const API = process.env.SHOPIFY_API_VERSION || '2026-01';
const THEME = process.env.THEME_ID || 'gid://shopify/OnlineStoreTheme/214565814663';
export const DATEI = 'assets/sticky-add-to-cart.js';
export const MARKE = 'LX-KAUFLEISTE-ZWEITER-TIPP-0712';
const SICH_DIR = path.join(hier, 'sicherung');
export const SICH = path.join(SICH_DIR, 'sticky-add-to-cart.js.vor-zweiter-tipp-0712');
const SICH_SHA = SICH + '.sha256';
const sha256 = (s) => crypto.createHash('sha256').update(s).digest('hex');
const md5 = (s) => crypto.createHash('md5').update(s).digest('hex');
const zaehle = (text, teil) => text.split(teil).length - 1;

// ───────────── die vier Änderungen: je (alt → neu), alt muss GENAU EINMAL im Live-Stand stehen ─────────────
const SEL = "sticky-add-to-cart[data-lx-leiste='an'][data-variant-available='true'][data-lx-bereit='true']";
export const CSS = [
  `/* ${MARKE} (08.12.2026): Zustand «bereit» = der erste Tipp ist erfolgt, der naechste legt die angezeigte Ausfuehrung ein. Nur Handy, nur data-lx-leiste='an'. Rueckweg: ZURUECK=1 LIVE=1 node dropship/zweiter-tipp-0712/apply.mjs */`,
  '@media screen and (max-width: 749px) {',
  `  ${SEL} .sticky-add-to-cart__info { display: none; }`,
  `  ${SEL} .sticky-add-to-cart__bar { gap: 12px; }`,
  `  ${SEL} .sticky-add-to-cart__button { width: auto; flex: 1 1 auto; min-width: 0; height: auto; min-height: 52px; padding: 6px 14px; }`,
  `  ${SEL} .add-to-cart-icon { display: none; }`,
  `  ${SEL} .add-to-cart-text { min-width: 0; max-width: 100%; }`,
  `  ${SEL} .add-to-cart-text__content { position: static; width: auto; height: auto; margin: 0; padding: 0; overflow: hidden; clip: auto; display: flex; flex-direction: column; align-items: center; min-width: 0; max-width: 100%; line-height: 1.25; }`,
  `  ${SEL} .add-to-cart-text__content > span { display: none !important; }`,
  `  ${SEL} .add-to-cart-text__content::before { content: 'In den Warenkorb'; font-weight: 600; white-space: nowrap; }`,
  `  :lang(fr) ${SEL} .add-to-cart-text__content::before { content: 'Ajouter au panier'; }`,
  `  ${SEL} .add-to-cart-text__content::after { content: var(--lx-sorte); font-size: 11px; font-weight: 400; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }`,
  '}',
].join('\n');

const ALT1 = `  /* LX-KAUFLEISTE-0312: hat die Besucherin selbst eine Ausfuehrung gewaehlt? Dann legt der Tipp direkt ein (statt noch einmal zu springen). */
  #lxGewaehlt = false;
`;
const NEU1 = ALT1 + `  /* ${MARKE}: der erste Tipp (Sprung zur Auswahl) ist erfolgt; der naechste legt die angezeigte Ausfuehrung ein. */
  #lxBereit = false;
  #lxBereitSeit = 0;
`;
const ALT3 =`    if (this.#earlyMobile && this.#hatAuswahl() && !this.#lxGewaehlt) {
      this.#lxZurAuswahl();
      return;
    }
`;
const NEU3 = `    // ${MARKE}: Tipp 1 springt zur Auswahl und merkt es sich, Tipp 2 legt die angezeigte Ausfuehrung ein
    // (ein Doppeltipp innerhalb von 0,7 s zaehlt nicht als Tipp 2). Nur Seiten mit data-lx-leiste='an'; die Rizinus-Seite ('aus') springt wie bisher.
    if (this.#earlyMobile && this.#hatAuswahl() && !this.#lxGewaehlt) {
      if (this.dataset.lxLeiste !== 'an') {
        this.#lxZurAuswahl();
        return;
      }
      if (!this.#lxBereit) {
        this.#lxZurAuswahl();
        this.#lxBereit = true;
        this.#lxBereitSeit = Date.now();
        this.#lxLabel();
        return;
      }
      if (Date.now() - this.#lxBereitSeit < 700) return;
    }
`;
const ALT4 = `  #lxLabel() {
    if (this.dataset.lxLeiste !== 'an') return;
    this.dataset.lxWaehlen = this.#earlyMobile && this.#hatAuswahl() && !this.#lxGewaehlt ? 'true' : 'false';
  }
`;
const NEU4 = `  #lxLabel() {
    if (this.dataset.lxLeiste !== 'an') return;
    const offen = this.#earlyMobile && this.#hatAuswahl() && !this.#lxGewaehlt;
    this.dataset.lxWaehlen = offen && !this.#lxBereit ? 'true' : 'false';
    this.#lxBereitZeigen(offen && this.#lxBereit); /* ${MARKE} */
  }
`;
const ANKER5 = `  /**
   * LX-KAUFLEISTE-0312b (03.12.2026 spaet`;
const NEU5 = `  /**
   * ${MARKE} (08.12.2026): nach dem ersten Tipp steht die angezeigte Ausfuehrung im Knopftext
   * («In den Warenkorb» + Ausfuehrung, CSS data-lx-bereit; die Zeichenkette liegt in der CSS-Variable --lx-sorte, dazu aria-label).
   * Der naechste Tipp legt genau diese Ausfuehrung ein. Rueckweg: ZURUECK=1 LIVE=1 node dropship/zweiter-tipp-0712/apply.mjs
   * @param {boolean} an
   */
  #lxBereitZeigen(an) {
    const knopf = this.refs.addToCartButton;
    if (!an) {
      /* nichts anlegen, solange der Zustand nie erreicht wurde: Normalseiten, Gewinnerseite und Editor-Produkte behalten ihr DOM unveraendert */
      if (this.hasAttribute('data-lx-bereit')) this.removeAttribute('data-lx-bereit');
      this.style.removeProperty('--lx-sorte');
      if (knopf && knopf.hasAttribute('data-lx-aria')) { knopf.removeAttribute('aria-label'); knopf.removeAttribute('data-lx-aria'); }
      return;
    }
    this.#lxStil();
    this.dataset.lxBereit = 'true';
    const sorte = (this.querySelector('.sticky-add-to-cart__variant')?.textContent || '').replace(/\\s+/g, ' ').trim();
    this.style.setProperty('--lx-sorte', '"' + sorte.replace(/["\\\\]/g, ' ') + '"');
    if (knopf) {
      const fr = (document.documentElement.lang || '').toLowerCase().startsWith('fr');
      knopf.setAttribute('aria-label', (fr ? 'Ajouter au panier' : 'In den Warenkorb legen') + (sorte ? ': ' + sorte : ''));
      knopf.setAttribute('data-lx-aria', '1');
    }
  }

  /**
   * ${MARKE}: die Optik des Zustands «bereit» legt die Datei selbst an (eine Stelle, ein Rueckweg).
   */
  #lxStil() {
    if (document.getElementById('lx-kaufleiste-zweiter-tipp-0712')) return;
    const stil = document.createElement('style');
    stil.id = 'lx-kaufleiste-zweiter-tipp-0712';
    stil.textContent = ${JSON.stringify(CSS)};
    document.head.appendChild(stil);
  }

` + ANKER5;

export const AENDERUNGEN = [
  ['Feld #lxBereit', ALT1, NEU1], ['Tipp-Logik', ALT3, NEU3], ['Knopf-Beschriftung', ALT4, NEU4], ['Methoden', ANKER5, NEU5],
];

/** alt → neu. Idempotent: steht die Marke schon in der erwarteten Fassung da, kommt alt unverändert zurück. */
export function einfuegen(alt) {
  if (alt.includes(MARKE)) {
    for (const [name, , neu] of AENDERUNGEN) if (!alt.includes(neu)) throw new Error(`Die Marke steht im Live-Stand, aber «${name}» nicht in der erwarteten Fassung (alte Fassung oder Fremdänderung) — nichts geschrieben`);
    return alt;
  }
  let t = alt;
  for (const [name, von] of AENDERUNGEN) if (zaehle(alt, von) !== 1) throw new Error(`Anker «${name}» nicht genau einmal im Live-Stand (${zaehle(alt, von)}×) — nichts geschrieben`);
  for (const [, von, neu] of AENDERUNGEN) t = t.replace(von, () => neu);
  return t;
}
/** neu → alt: jede Änderung einzeln zurück (so bleiben spätere Änderungen anderer an anderen Stellen erhalten). */
export function entfernen(text) {
  let t = text, n = 0;
  for (const [, von, neu] of [...AENDERUNGEN].reverse()) { if (zaehle(t, neu) === 1) { t = t.replace(neu, () => von); n++; } }
  if (n === 0) throw new Error('Keine der Änderungen gefunden — nichts zu entfernen');
  if (t.includes(MARKE)) throw new Error('Nach dem Entfernen steht die Marke noch im Text (Teiländerung?) — nichts geschrieben');
  return t;
}
/** Syntaxprüfung mit Node (die Datei ist ein ES-Modul). */
export function syntaxFehler(text) {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'lx-zt-')); const f = path.join(d, 'check.mjs'); fs.writeFileSync(f, text);
  const r = spawnSync(process.execPath, ['--check', f], { encoding: 'utf8' });
  fs.rmSync(d, { recursive: true, force: true });
  return r.status === 0 ? null : (r.stderr || 'Syntaxfehler').split('\n').slice(0, 4).join(' | ');
}

function diffAnzeige(alt, soll, rueck) {
  const z = [`--- Live-Stand${rueck ? ' (mit Änderung)' : ''}`, `+++ Soll${rueck ? ' (ohne Änderung)' : ' (mit Änderung)'}`];
  for (const [name, von, neu] of AENDERUNGEN) {
    const a = von.split('\n'), b = neu.split('\n'); let i = 0; while (i < a.length && i < b.length && a[i] === b[i]) i++;
    z.push(`@@ ${name} @@`);
    for (const l of (rueck ? b : a).slice(i).filter((x) => x.trim()).slice(0, 3)) z.push('- ' + l.slice(0, 150));
    for (const l of (rueck ? a : b).slice(i).filter((x) => x.trim()).slice(0, 4)) z.push('+ ' + l.slice(0, 150));
  }
  return z.join('\n');
}

// ───────────────────────── Selbsttest (ohne Netz) ─────────────────────────
function selbsttest() {
  let ok = 0; const bad = [];
  const pruefe = (n, b) => { if (b) ok++; else bad.push(n); };
  const wirft = (n, f) => { try { f(); bad.push(n + ' (warf nicht)'); } catch { ok++; } };
  const quelle = process.env.SPIEGEL || (fs.existsSync(SICH) ? SICH : null);
  if (!quelle) { console.log('Keine lokale Kopie der Live-Datei (SPIEGEL=<Datei> oder sicherung/): Selbsttest nicht möglich'); return false; }
  const roh = fs.readFileSync(quelle, 'utf8');
  const basis = roh.includes(MARKE) ? entfernen(roh) : roh;
  for (const [name, von] of AENDERUNGEN) pruefe(`Anker «${name}» steht genau einmal in der Vorlage`, zaehle(basis, von) === 1);
  const neu = einfuegen(basis);
  pruefe('Vorlage ist gültiges JavaScript (ES-Modul)', syntaxFehler(basis) === null);
  pruefe('Soll ist gültiges JavaScript (ES-Modul)' + (syntaxFehler(neu) ? ' — ' + syntaxFehler(neu) : ''), syntaxFehler(neu) === null);
  pruefe('Marke steht im Soll', neu.includes(MARKE) && !basis.includes(MARKE));
  pruefe('Rundlauf: entfernen(einfuegen(x)) === x', entfernen(neu) === basis);
  pruefe('Idempotenz: einfuegen(einfuegen(x)) === einfuegen(x)', einfuegen(neu) === neu);
  pruefe('Alle Marken der Vorlage bleiben (LX-KAUFLEISTE-0312, lxZurAuswahl, earlyMobile, #lxGewaehlt)', ['LX-KAUFLEISTE-0312', 'lxZurAuswahl', 'earlyMobile', '#lxGewaehlt'].every((m) => neu.includes(m)));
  pruefe("Rizinus-Schutz: bei data-lx-leiste !== 'an' springt der Tipp wie bisher und merkt nichts", neu.includes("if (this.dataset.lxLeiste !== 'an') {\n        this.#lxZurAuswahl();\n        return;\n      }\n      if (!this.#lxBereit) {") && neu.includes("if (this.dataset.lxLeiste !== 'an') return;\n    const offen"));
  pruefe('Tipp 2 fällt durch zum bisherigen Einlegen (der puppet-Klick steht hinter der Bedingung)', neu.indexOf('if (Date.now() - this.#lxBereitSeit < 700) return;') > 0 && neu.indexOf('if (Date.now() - this.#lxBereitSeit < 700) return;') < neu.indexOf("this.#targetAddToCartButton.dataset.puppet = 'true'"));
  pruefe('Doppeltipp-Sperre 700 ms steht hinter Tipp 1 und vor dem Einlegen', neu.includes('this.#lxBereitSeit = Date.now();') && neu.includes('< 700) return;'));
  pruefe('CSS steht als ein JSON-Literal im Soll (keine Zeilenumbrüche im String), nur Handy-Abfrage', neu.includes('stil.textContent = ' + JSON.stringify(CSS) + ';') && CSS.includes('@media screen and (max-width: 749px)') && !CSS.includes('@media screen and (min-width'));
  pruefe('Alle CSS-Regeln tragen den Selektor von «bereit» (kein Durchschlagen auf andere Zustände)', CSS.split('\n').filter((l) => /^\s{2}.*\{/.test(l) && !/^\s{2}:lang/.test(l)).every((l) => l.includes("[data-lx-bereit='true']")) && CSS.includes(":lang(fr) " + SEL));
  pruefe('Ausser den vier Änderungen ist nichts verändert', AENDERUNGEN.reduce((t, [, von, n]) => t.replace(n, () => von), neu) === basis);
  wirft('GEGENPROBE Anker fehlt → Fehler', () => einfuegen(basis.replace(ALT3, 'x')));
  wirft('GEGENPROBE Anker doppelt → Fehler', () => einfuegen(basis + ALT1));
  wirft('GEGENPROBE Marke da, eine Änderung fehlt → Fehler', () => einfuegen(neu.replace(NEU4, ALT4)));
  wirft('GEGENPROBE nichts zu entfernen → Fehler', () => entfernen(basis));
  console.log(`${ok} Prüfungen bestanden, ${bad.length} gescheitert`);
  for (const b of bad) console.log('  ✗ ' + b);
  return bad.length === 0;
}

// ───────────────────────── Ausführung ─────────────────────────
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  if (process.argv.includes('--selbsttest')) process.exit(selbsttest() ? 0 : 1);
  if (process.argv.includes('--ohne-aenderung')) {   // stdin → stdout: der Text OHNE diese Änderung (für automation/kaufleiste_0312.py --pruefen: der A1-Vergleich läuft auf dem A1-Stand; ohne Marke unverändert)
    const roh = fs.readFileSync(0, 'utf8');
    let aus; try { aus = roh.includes(MARKE) ? entfernen(roh) : roh; } catch (e) { console.error(e.message); process.exit(1); }
    const buf = Buffer.from(aus, 'utf8'); let off = 0;
    while (off < buf.length) { try { off += fs.writeSync(1, buf, off, buf.length - off); } catch (e) { if (e.code !== 'EAGAIN') throw e; } }
    process.exit(0);
  }
  const ai = process.argv.indexOf('--ausgabe');
  if (ai >= 0) {   // lokale neue Fassung für den Vorabtest im Browser (aus der Sicherung bzw. SPIEGEL)
    const q = process.env.SPIEGEL || SICH; if (!fs.existsSync(q)) { console.error('Quelle fehlt: ' + q); process.exit(2); }
    const alt = fs.readFileSync(q, 'utf8'); const neu = einfuegen(alt.includes(MARKE) ? entfernen(alt) : alt);
    fs.writeFileSync(process.argv[ai + 1], neu); console.log(`geschrieben: ${process.argv[ai + 1]} (${neu.length} Zeichen, md5 ${md5(neu)})`); process.exit(0);
  }
  const live = process.env.LIVE === '1', rueck = process.env.ZURUECK === '1';
  const ergebnis = { ok: false, live: false, aktion: rueck ? 'zurueck' : 'einbauen', datei: DATEI, theme: THEME };
  const fertig = (code, zusatz = {}) => { Object.assign(ergebnis, zusatz); console.log('RESULT ' + JSON.stringify(ergebnis)); process.exit(code); };
  if (!process.env.SHOPIFY_CLIENT_ID || !process.env.SHOPIFY_CLIENT_SECRET) { console.error('SHOPIFY_CLIENT_ID/SHOPIFY_CLIENT_SECRET fehlen in der Umgebung'); fertig(4, { fehler: 'kein Zugang' }); }
  const tr = await (await fetch(`https://${shop}/admin/oauth/access_token`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: process.env.SHOPIFY_CLIENT_SECRET, grant_type: 'client_credentials' }) })).json();
  if (!tr.access_token) { console.error('kein Token'); fertig(4, { fehler: 'kein Token' }); }
  const gql = async (q, v) => {
    for (let versuch = 0; versuch < 20; versuch++) {
      const j = await (await fetch(`https://${shop}/admin/api/${API}/graphql.json`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': tr.access_token }, body: JSON.stringify({ query: q, variables: v }) })).json();
      if (j.errors?.[0]?.extensions?.code === 'THROTTLED') { const c = j.extensions.cost; await new Promise((r) => setTimeout(r, Math.max(500, Math.ceil(((c.requestedQueryCost - c.throttleStatus.currentlyAvailable) / c.throttleStatus.restoreRate) * 1000) + 300))); continue; }
      if (j.errors) throw new Error(JSON.stringify(j.errors).slice(0, 300));
      return j.data;
    }
    throw new Error('dauerhaft gedrosselt');
  };
  const th = (await gql(`query($id:ID!){theme(id:$id){id name role updatedAt}}`, { id: THEME })).theme;
  if (!th) { console.error('Theme nicht gefunden: ' + THEME); fertig(8, { fehler: 'Theme nicht gefunden' }); }
  console.log('THEME', th.id, `«${th.name}»`, th.role, th.updatedAt);
  if (th.role !== 'MAIN') { console.error(`Theme ist nicht MAIN (${th.role}) — nichts geschrieben`); fertig(8, { fehler: 'Theme nicht MAIN' }); }
  const lesen = async () => (await gql(`query($id:ID!,$f:[String!]!){theme(id:$id){files(filenames:$f,first:1){nodes{body{... on OnlineStoreThemeFileBodyText{content}}}}}}`, { id: THEME, f: [DATEI] })).theme.files.nodes[0]?.body?.content;
  const up = async (text) => (await gql(`mutation($id:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$f){upsertedThemeFiles{filename} userErrors{field message}}}`, { id: THEME, f: [{ filename: DATEI, body: { type: 'TEXT', value: text } }] })).themeFilesUpsert;
  const alt = await lesen();
  if (typeof alt !== 'string' || !alt.length) { console.error('Live-Datei nicht lesbar'); fertig(5, { fehler: 'Live-Datei nicht lesbar' }); }
  ergebnis.live_vorher = { zeichen: alt.length, md5: md5(alt), sha256: sha256(alt), marke_vorhanden: alt.includes(MARKE) };
  console.log(`LIVE ${DATEI}: ${alt.length} Zeichen, md5 ${md5(alt)}, Marke ${alt.includes(MARKE) ? 'VORHANDEN' : 'nicht vorhanden'}, LX-KAUFLEISTE-0312 ${alt.includes('LX-KAUFLEISTE-0312') ? 'vorhanden' : 'FEHLT'}`);

  let soll, hinweis = null;
  try {
    if (!rueck) soll = einfuegen(alt);
    else {
      if (!fs.existsSync(SICH) || !fs.existsSync(SICH_SHA)) { console.error('Sicherung fehlt: ' + SICH); fertig(5, { fehler: 'Sicherung fehlt' }); }
      const sich = fs.readFileSync(SICH, 'utf8');
      const erwartet = fs.readFileSync(SICH_SHA, 'utf8').trim().split(/\s+/)[0];
      if (sha256(sich) !== erwartet) { console.error('Sicherung stimmt nicht mit ihrer Prüfsumme überein — nichts geschrieben'); fertig(5, { fehler: 'Sicherung beschädigt' }); }
      ergebnis.sicherung_sha256 = erwartet;
      if (alt === sich) soll = alt;
      else if (alt === einfuegen(sich)) soll = sich;                       // Normalfall: Live = Sicherung + Änderung → Sicherung exakt
      else if (process.env.SICHERUNG_ERZWINGEN === '1') { soll = sich; hinweis = 'Live wich von «Sicherung + Änderung» ab; SICHERUNG_ERZWINGEN=1: ganze Sicherung eingespielt (spätere Fremdänderungen gehen verloren)'; }
      else { soll = entfernen(alt); hinweis = soll === sich ? 'Änderungen einzeln entfernt; das Ergebnis ist byte-gleich der Sicherung' : 'Live wich von «Sicherung + Änderung» ab (andere Änderungen seit dem Einbau): nur diese Änderung wurde entfernt, die Datei ist NICHT byte-gleich der Sicherung'; }
    }
  } catch (e) { console.error('[' + (rueck ? 'zurueck' : 'einbauen') + '] ' + e.message); fertig(5, { fehler: e.message }); }
  if (hinweis) console.log('HINWEIS ' + hinweis);
  ergebnis.soll = { zeichen: soll.length, md5: md5(soll), sha256: sha256(soll), differenz: soll.length - alt.length };
  if (soll === alt) { console.log(`SCHON IM SOLL: nichts zu tun (md5 ${md5(alt)})`); fertig(0, { ok: true, live: true, aktion: 'schon im Soll', hinweis }); }
  console.log(`DIFFERENZ ${soll.length - alt.length > 0 ? '+' : ''}${soll.length - alt.length} Zeichen · md5 ${md5(alt)} → ${md5(soll)}`);
  console.log(diffAnzeige(alt, soll, rueck));
  const syn = syntaxFehler(soll);
  const aussen = rueck ? 'n/a' : (AENDERUNGEN.reduce((t, [, von, n]) => t.replace(n, () => von), soll) === alt ? 'ja' : 'NEIN');
  console.log(`PRÜFUNGEN: Syntax ${syn === null ? 'ok' : 'FEHLER ' + syn} · ausserhalb der vier Änderungen unverändert ${aussen} · Marken LX-KAUFLEISTE-0312 / lxZurAuswahl im Soll ${soll.includes('LX-KAUFLEISTE-0312') && soll.includes('lxZurAuswahl') ? 'vorhanden' : 'FEHLEN'}`);
  if (syn !== null) { console.error('Das Soll ist kein gültiges JavaScript — nichts geschrieben'); fertig(5, { fehler: 'Syntaxfehler im Soll' }); }
  if (!rueck && aussen !== 'ja') { console.error('Das Soll verändert etwas ausserhalb der vier Änderungen — nichts geschrieben'); fertig(5, { fehler: 'Soll verändert mehr' }); }
  if (alt.includes('LX-KAUFLEISTE-0312') && !soll.includes('LX-KAUFLEISTE-0312')) { console.error('Das Soll würde die Kaufleiste vom 03.12. entfernen — nichts geschrieben'); fertig(5, { fehler: 'LX-KAUFLEISTE-0312 ginge verloren' }); }
  if (!live) { console.log('TROCKENLAUF: nichts geschrieben (LIVE=1 schreibt).'); fertig(0, { ok: true, live: false, aktion: (rueck ? 'zurueck' : 'einbauen') + ' (Trockenlauf)', hinweis }); }

  if (!rueck) {
    fs.mkdirSync(SICH_DIR, { recursive: true });
    if (fs.existsSync(SICH) && fs.readFileSync(SICH, 'utf8') !== alt) {
      const archiv = SICH + '.bis-' + new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14);
      fs.renameSync(SICH, archiv); if (fs.existsSync(SICH_SHA)) fs.renameSync(SICH_SHA, archiv + '.sha256');
      console.log('ältere Sicherung abgelegt: ' + path.relative(process.cwd(), archiv));
    }
    if (!fs.existsSync(SICH)) fs.writeFileSync(SICH, alt);
    if (fs.readFileSync(SICH, 'utf8') !== alt) { console.error('Sicherung auf der Platte weicht ab — nichts geschrieben'); fertig(5, { fehler: 'Sicherung abweichend' }); }
    fs.writeFileSync(SICH_SHA, `${sha256(alt)}  ${path.basename(SICH)}\n`);
    ergebnis.sicherung_pfad = SICH; ergebnis.sicherung_sha256 = sha256(alt);
    console.log(`SICHERUNG ${path.relative(process.cwd(), SICH)} (${alt.length} Zeichen, sha256 ${sha256(alt)})`);
  } else { ergebnis.sicherung_pfad = SICH; }
  const jetzt = await lesen();
  if (jetzt !== alt) { console.error('Die Live-Datei hat sich seit dem Lesen verändert — nichts geschrieben, bitte neu starten'); fertig(5, { fehler: 'Live-Datei zwischenzeitlich geändert' }); }
  const r = await up(soll);
  if (r.userErrors.length) { console.error('Fehler beim Schreiben', JSON.stringify(r.userErrors)); fertig(3, { fehler: JSON.stringify(r.userErrors).slice(0, 300) }); }
  let nach = null, gleich = false;
  for (const wartMs of [0, 1500, 3000, 5000, 8000, 12000]) {
    await new Promise((res) => setTimeout(res, wartMs));
    nach = await lesen();
    if (nach === soll) { gleich = true; break; }
  }
  if (!gleich) {
    let i = 0; const n = Math.min((nach ?? '').length, soll.length); while (i < n && nach[i] === soll[i]) i++;
    console.error(`RÜCKLESEN ABWEICHEND nach 6 Versuchen (Länge ist ${nach?.length}, soll ${soll.length}, erste Abweichung bei ${i}) — stelle den alten Stand her`);
    await up(alt); await new Promise((res) => setTimeout(res, 3000));
    const zur = await lesen(); const zurueckOk = zur === alt;
    console.error(`alter Stand ${zurueckOk ? 'wiederhergestellt (md5 ' + md5(zur) + ')' : 'NICHT bestätigt — Datei von Hand prüfen: ' + DATEI}`);
    fertig(6, { fehler: 'Rücklesen abweichend', rueckstellung_bestaetigt: zurueckOk });
  }
  console.log(`GESCHRIEBEN, Rücklesen GENAU GLEICH (md5 ${md5(nach)}, ${nach.length} Zeichen)`);
  fertig(0, { ok: true, live: true, readback_gleich: true, live_nachher: { zeichen: nach.length, md5: md5(nach), sha256: sha256(nach) }, hinweis });
}
