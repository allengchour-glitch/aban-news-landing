// Klebende Handy-Leiste für Produktseiten mit Designzwang (eigener Gestalter), 07.12.2026 — Marke LX-KAUFLEISTE-POD-0712.
// BEFUND (GEMESSEN 07.12. 20:3x UTC, tools/kaufleiste_pruefen.mjs, Handy 390×844): /products/shirt-zum-selbstgestalten, tasse-zum-selbstgestalten, unisex-hoodie-selbst-gestalten,
//   spiral-notizbuch-selbst-gestalten haben KEINE klebende Kaufleiste (stuck=keine-leiste); der Kaufknopf-Block liegt bei 1623 / 1406 / 1695 / 1218 px, im ersten Bildschirm (844 px) stehen weder Preis noch Knopf.
// URSACHE: blocks/buy-buttons.liquid rendert bei lspod_designzwang == '1' nur den Link «Zuerst dein Design gestalten» statt des add-to-cart-Blocks, in dem die Leiste steckt;
//   sections/product-information.liquid lässt die Theme-Leiste für diese Produkte bewusst weg (sie wäre ein zweiter Kaufknopf OHNE Design).
// ÄNDERUNG (nur Zweig lspod_designzwang == '1', alles andere bleibt byte-gleich): direkt nach dem schliessenden </div> von .lspod-designzwang kommt der Block aus block.liquid
//   (Marke LX-KAUFLEISTE-POD-0712): <div class="lspod-leiste"> mit Preis links und «🎨 Jetzt gestalten» rechts (Link auf #lspod-start, den Sprung macht der vorhandene Klick-Handler), CSS nur am Handy
//   (≤ 749 px, fixed, z-index 4: über den Merken-Knöpfen (3), unter dem Hilfe-Knopf (5)), Skript: Leiste weg, solange Gestalter oder Fusszeile im Bild sind; über dem Cookie-Banner, wenn er steht; Preis folgt dem Variantenwechsel. KEIN Warenkorb-Knopf.
//   Nicht bei gesperrter Personalisierung (data-lspod-blocked) und nicht ausserhalb der Produktseite.
//
//   node dropship/pod-kaufleiste-0712/apply.mjs                       Trockenlauf (Vorgabe): Diff, Prüfsummen, Prüfungen — schreibt NICHTS
//   LIVE=1 node dropship/pod-kaufleiste-0712/apply.mjs                Sicherung (+ sha256) → themeFilesUpsert → Rücklesen (muss GENAU die erwartete Fassung sein, sonst Rückstellung)
//   ZURUECK=1 node dropship/pod-kaufleiste-0712/apply.mjs             Trockenlauf des Rückwegs
//   ZURUECK=1 LIVE=1 node dropship/pod-kaufleiste-0712/apply.mjs      spielt die Sicherung wieder ein und liest zurück (hat sich die Datei seither anderweitig geändert: nur der Block wird entfernt;
//                                                                      SICHERUNG_ERZWINGEN=1 spielt trotzdem die ganze Sicherung ein)
//   node dropship/pod-kaufleiste-0712/apply.mjs --selbsttest          ohne Netz: Anker, Rundlauf, Klammern, Gegenproben (SPIEGEL=<lokale Kopie der Live-Datei> oder sicherung/…vor-0712)
// Block später geändert (Marke steht schon, aber anderer Text): erst ZURUECK=1 LIVE=1 (Sicherung zurück, Rücklesen), dann LIVE=1 mit dem neuen block.liquid.
// Letzte Zeile jeder Ausführung: «RESULT {json}». Ausstiegscodes: 0 ok · 2 Aufruf · 3 userErrors beim Schreiben · 4 kein Token · 5 Anker/Zustand passt nicht (nichts geschrieben) · 6 Rücklesen abweichend (Rückstellung versucht) · 8 Theme ist nicht MAIN.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { fileURLToPath } from 'node:url';

const hier = path.dirname(fileURLToPath(import.meta.url));
const shop = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';
const API = process.env.SHOPIFY_API_VERSION || '2026-10';
const THEME = process.env.THEME_ID || 'gid://shopify/OnlineStoreTheme/214565814663';
export const DATEI = 'blocks/buy-buttons.liquid';
export const MARKE = 'LX-KAUFLEISTE-POD-0712';
const SCHLUSS = '{%- comment -%} /' + MARKE + ' {%- endcomment -%}\n';
const SICH_DIR = path.join(hier, 'sicherung');
export const SICH = path.join(SICH_DIR, 'buy-buttons.liquid.vor-0712');
const SICH_SHA = SICH + '.sha256';
export const BLOCK = fs.readFileSync(path.join(hier, 'block.liquid'), 'utf8');
// Einfügestelle: hinter dem schliessenden </div> von .lspod-designzwang (Ende von A1), vor dem ersten <script> des Zweigs (Anfang von A2). Beide Hälften zusammen kommen genau einmal vor.
export const A1 = '                {%- endif -%}\n              </p>\n            </div>\n';
export const A2 = '            <script>\n              (function () {\n                var setzen = function () {';

const sha256 = (s) => crypto.createHash('sha256').update(s).digest('hex');
const md5 = (s) => crypto.createHash('md5').update(s).digest('hex');
const zaehle = (text, teil) => text.split(teil).length - 1;

/** Block-Tags, die genau ein End-Tag brauchen (Liquid-Klammerprüfung ohne Engine). Gibt eine Liste Fehlertexte zurück (leer = ausgewogen). */
export function liquidKlammern(text) {
  const fehler = [];
  // Inhalte, die nicht als Liquid gelesen werden: raw, comment, schema, stylesheet, javascript, doc
  const roh = ['raw', 'comment', 'schema', 'stylesheet', 'javascript', 'doc'];
  const blockTags = ['if', 'unless', 'case', 'for', 'capture', 'form', 'paginate', 'tablerow'];
  const stapel = [];
  const re = /\{%-?\s*([\s\S]*?)\s*-?%\}/g; let m; let innen = null;
  const verarbeite = (name, zeile) => {
    if (innen) { if (name === 'end' + innen) innen = null; return; }
    if (roh.includes(name)) { innen = name; return; }
    if (blockTags.includes(name)) stapel.push(name);
    else if (name.startsWith('end') && blockTags.includes(name.slice(3))) {
      const oben = stapel.pop();
      if (oben !== name.slice(3)) fehler.push(`${name} schliesst ${oben ?? 'nichts'} (${zeile.slice(0, 50)})`);
    } else if (name === 'elsif' || name === 'else' || name === 'when') {
      if (!stapel.length) fehler.push(`${name} ohne offenes Tag`);
    }
  };
  while ((m = re.exec(text))) {
    const inhalt = m[1];
    const name = inhalt.split(/\s+/)[0];
    if (name === 'liquid') { for (const z of inhalt.split('\n').slice(1)) { const t = z.trim(); if (t && !t.startsWith('#')) verarbeite(t.split(/\s+/)[0], t); } continue; }
    verarbeite(name, inhalt);
  }
  if (innen) fehler.push(`Tag ${innen} nicht geschlossen`);
  for (const o of stapel) fehler.push(`${o} nicht geschlossen`);
  return fehler;
}

/** Formale Prüfung des Blocks: LF-only, kein Leerraum am Zeilenende, Marken, Klammern, keine fremden Platzhalter in CSS/JS. */
export function pruefeBlock(block = BLOCK) {
  const f = [];
  if (!block.endsWith('\n')) f.push('Block endet nicht mit Zeilenumbruch');
  if (block.includes('\r')) f.push('Block enthält CR');
  if (block.includes('\t')) f.push('Block enthält Tabulator');
  if (/[ ]+\n/.test(block)) f.push('Leerzeichen am Zeilenende');
  if (zaehle(block, SCHLUSS) !== 1) f.push('Schlussmarke nicht genau einmal');
  if (!block.endsWith(SCHLUSS)) f.push('Block endet nicht mit der Schlussmarke');
  if (zaehle(block, '<!-- ' + MARKE + ' -->') !== 1) f.push('HTML-Marke nicht genau einmal');
  if (zaehle(block, '$') > 0) f.push('Block enthält «$» (Ersatzmuster beim Einfügen)');
  f.push(...liquidKlammern(block).map((x) => 'Liquid: ' + x));
  const ausgaben = [...block.matchAll(/\{\{[^}]*\}\}/g)].map((x) => x[0]);
  const erlaubt = ['{{ product.id }}', '{{ product.price | money }}', '{{ product.selected_or_first_available_variant.price | money }}'];
  for (const a of ausgaben) if (!erlaubt.includes(a)) f.push('unerwartete Liquid-Ausgabe ' + a);
  if (/z-index:\s*20\b/.test(block)) f.push('z-index 20 ist die Schubladen-Ebene');
  if (!/z-index:\s*4;/.test(block)) f.push('z-index 4 fehlt (3 liegt unter den Merken-Knöpfen, 5 über dem Hilfe-Knopf)');
  if (/z-index:\s*(?:[5-9]|1\d)\b/.test(block.replace(/\/\*[\s\S]*?\*\//g, ''))) f.push('z-index über 4 würde den Hilfe-Knopf (5) oder die Kopfzeile (8) überdecken');
  if (/add-to-cart|cart\/add|\.js\b.*fetch\(|XMLHttpRequest|fetch\(/.test(block)) f.push('Block enthält Warenkorb- oder Netzwerk-Aufruf');
  return f;
}

/** alt → neu (Einfügen). Idempotent: steht der Block schon exakt da, kommt alt unverändert zurück. Wirft Error, wenn der Anker nicht passt. */
export function einfuegen(alt) {
  if (alt.includes(MARKE)) {
    if (zaehle(alt, A1 + BLOCK + A2) === 1) return alt;
    throw new Error('Die Marke steht im Live-Stand, aber nicht als exakt dieser Block an dieser Stelle (alte Fassung oder Fremdänderung) — nichts geschrieben');
  }
  if (zaehle(alt, A1 + A2) !== 1) throw new Error(`Anker nicht genau einmal im Live-Stand (${zaehle(alt, A1 + A2)}×) — nichts geschrieben`);
  return alt.replace(A1 + A2, () => A1 + BLOCK + A2);
}

/** neu → alt (nur diesen Block entfernen). Fällt auf die Marken-Region zurück, wenn der Blocktext nicht mehr exakt passt. Wirft Error, wenn nichts zu entfernen ist. */
export function entfernen(text) {
  if (zaehle(text, A1 + BLOCK + A2) === 1) return text.replace(A1 + BLOCK + A2, () => A1 + A2);
  const von = text.indexOf('{%- comment -%} ' + MARKE + ' (');
  const bis = text.indexOf(SCHLUSS);
  if (von >= 0 && bis > von && zaehle(text, SCHLUSS) === 1 && zaehle(text, '{%- comment -%} ' + MARKE + ' (') === 1) {
    const zeilenAnfang = text.lastIndexOf('\n', von) + 1;
    return text.slice(0, zeilenAnfang) + text.slice(bis + SCHLUSS.length);
  }
  throw new Error('Block nicht gefunden (weder exakt noch als Marken-Region) — nichts zu entfernen');
}

function diffAnzeige(alt, soll, rueck) {
  const kurz = rueck ? [soll, alt] : [alt, soll];   // [ohne Block, mit Block]
  const idx = kurz[0].indexOf(A1 + A2);
  if (idx < 0) return '(Einfügestelle in der Datei ohne Block nicht auffindbar — keine Diff-Anzeige)';
  const pos = idx + A1.length;
  const vorher = kurz[0].slice(0, pos).split('\n').slice(-4, -1);
  const nachher = kurz[0].slice(pos).split('\n').slice(0, 3);
  const zeilen = [];
  zeilen.push('--- Live-Stand' + (rueck ? ' (mit Block)' : ' (ohne Block)'));
  zeilen.push('+++ Soll' + (rueck ? ' (ohne Block)' : ' (mit Block)'));
  zeilen.push(`@@ hinter «</div>» von .lspod-designzwang (Zeile ${kurz[0].slice(0, pos).split('\n').length}) @@`);
  for (const z of vorher) zeilen.push('  ' + z);
  for (const z of BLOCK.replace(/\n$/, '').split('\n')) zeilen.push((rueck ? '- ' : '+ ') + z);
  for (const z of nachher) zeilen.push('  ' + z);
  return zeilen.join('\n');
}

// ───────────────────────── Selbsttest (ohne Netz) ─────────────────────────
function selbsttest() {
  let ok = 0; const bad = [];
  const pruefe = (n, b) => { if (b) ok++; else bad.push(n); };
  const wirft = (n, f) => { try { f(); bad.push(n + ' (warf nicht)'); } catch { ok++; } };
  const bf = pruefeBlock(); pruefe('Block formal in Ordnung' + (bf.length ? ' — ' + bf.join('; ') : ''), bf.length === 0);
  pruefe('Block ist als Liquid ausgewogen', liquidKlammern(BLOCK).length === 0);
  pruefe('GEGENPROBE die Klammerprüfung erkennt ein fehlendes endif', liquidKlammern('{% if a %}x').length === 1);
  pruefe('GEGENPROBE …ein überzähliges endunless', liquidKlammern('{% unless a %}x{% endunless %}{% endunless %}').length >= 1);
  pruefe('GEGENPROBE …ein else ohne offenes Tag', liquidKlammern('{% else %}').length === 1);
  pruefe('Klammerprüfung liest «liquid»-Mehrzeiler und Kommentare richtig', liquidKlammern('{% liquid\n assign a = 1\n if a\n echo a\n endif\n%}{% comment %}{% if x %}{% endcomment %}').length === 0);
  const quelle = process.env.SPIEGEL || (fs.existsSync(SICH) ? SICH : null);
  if (!quelle) { console.log('(keine lokale Kopie der Live-Datei: Rundlauf übersprungen — SPIEGEL=<Datei> setzen)'); }
  else {
    const alt = fs.readFileSync(quelle, 'utf8');
    pruefe('Anker steht genau einmal in der Vorlage', zaehle(alt, A1 + A2) === 1 || alt.includes(MARKE));
    const basis = alt.includes(MARKE) ? entfernen(alt) : alt;
    const neu = einfuegen(basis);
    pruefe('Soll ist um genau die Blocklänge länger', neu.length - basis.length === BLOCK.length);
    pruefe('Rundlauf: entfernen(einfuegen(x)) === x', entfernen(neu) === basis);
    pruefe('Idempotenz: einfuegen(einfuegen(x)) === einfuegen(x)', einfuegen(neu) === neu);
    pruefe('Soll beginnt und endet wie die Vorlage (nur Einfügung)', neu.startsWith(basis.slice(0, 2000)) && neu.endsWith(basis.slice(-2000)));
    const ohneBlock = (t) => t.replace(BLOCK, '');
    pruefe('Ausser dem Block ist nichts verändert', ohneBlock(neu) === basis);
    const gb = liquidKlammern(basis), gn = liquidKlammern(neu);
    pruefe('Klammern der ganzen Datei vorher == nachher (' + gb.length + ' / ' + gn.length + ' Fehler)', gb.length === gn.length);
    pruefe('Blocktags der ganzen Datei: if/endif-Zahl wächst um genau die des Blocks', zaehle(neu, '{%- if ') + zaehle(neu, '{% if ') - zaehle(basis, '{%- if ') - zaehle(basis, '{% if ') === zaehle(BLOCK, '{%- if '));
    pruefe('Entfernen mit Marken-Region (Blocktext verändert) stellt trotzdem die Vorlage her', (() => { const ver = neu.replace('Jetzt gestalten', 'Jetzt GESTALTEN'); return entfernen(ver) === basis; })());
    wirft('GEGENPROBE Anker fehlt → Fehler', () => einfuegen(basis.replace(A2, 'x')));
    wirft('GEGENPROBE Anker doppelt → Fehler', () => einfuegen(basis + A1 + A2));
    wirft('GEGENPROBE Marke da, Block verändert → Fehler', () => einfuegen(neu.replace('Jetzt gestalten', 'Jetzt GESTALTEN')));
    wirft('GEGENPROBE nichts zu entfernen → Fehler', () => entfernen(basis));
  }
  console.log(`${ok} Prüfungen bestanden, ${bad.length} gescheitert`);
  for (const b of bad) console.log('  ✗ ' + b);
  return bad.length === 0;
}

// ───────────────────────── Ausführung ─────────────────────────
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  if (process.argv.includes('--selbsttest')) process.exit(selbsttest() ? 0 : 1);
  const live = process.env.LIVE === '1', rueck = process.env.ZURUECK === '1';
  const ergebnis = { ok: false, live: false, aktion: rueck ? 'zurueck' : 'einbauen', datei: DATEI, theme: THEME };
  const fertig = (code, zusatz = {}) => { Object.assign(ergebnis, zusatz); console.log('RESULT ' + JSON.stringify(ergebnis)); process.exit(code); };

  const bf = pruefeBlock(); if (bf.length) { console.error('Block formal nicht in Ordnung:\n - ' + bf.join('\n - ')); fertig(5, { fehler: 'Block formal nicht in Ordnung' }); }
  if (!process.env.SHOPIFY_CLIENT_ID || !process.env.SHOPIFY_CLIENT_SECRET) { console.error('SHOPIFY_CLIENT_ID/SHOPIFY_CLIENT_SECRET fehlen in der Umgebung'); fertig(4, { fehler: 'kein Zugang' }); }
  const tr = await (await fetch(`https://${shop}/admin/oauth/access_token`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: process.env.SHOPIFY_CLIENT_SECRET, grant_type: 'client_credentials' }) })).json();
  if (!tr.access_token) { console.error('kein Token'); fertig(4, { fehler: 'kein Token' }); }
  // Admin-GraphQL; gedrosselte Aufrufe warten nach Shopify-Vorgabe (der Kostentopf wird mit den Dauerläufern geteilt)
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
  console.log(`LIVE ${DATEI}: ${alt.length} Zeichen, md5 ${md5(alt)}, Marke ${alt.includes(MARKE) ? 'VORHANDEN' : 'nicht vorhanden'}`);

  // Sollzustand bestimmen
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
      else if (alt === einfuegen(sich)) soll = sich;                                   // Normalfall: Live = Sicherung + Block → Sicherung exakt
      else if (process.env.SICHERUNG_ERZWINGEN === '1') { soll = sich; hinweis = 'Live wich von «Sicherung + Block» ab; SICHERUNG_ERZWINGEN=1: ganze Sicherung eingespielt (spätere Fremdänderungen gehen verloren)'; }
      else {
        soll = entfernen(alt);   // Blocktext weicht vom heutigen block.liquid ab (ältere Fassung) oder die Datei wurde seither anderweitig geändert: nur die Marken-Region wird entfernt
        hinweis = soll === sich ? 'Block über die Marken-Region entfernt (Blocktext war eine ältere Fassung); das Ergebnis ist byte-gleich der Sicherung'
          : 'Live wich von «Sicherung + Block» ab (andere Änderungen seit dem Einbau): nur der Block wurde entfernt, die Datei ist NICHT byte-gleich der Sicherung';
      }
    }
  } catch (e) { console.error('[' + (rueck ? 'zurueck' : 'einbauen') + '] ' + e.message); fertig(5, { fehler: e.message }); }
  if (hinweis) console.log('HINWEIS ' + hinweis);
  ergebnis.soll = { zeichen: soll.length, md5: md5(soll), sha256: sha256(soll), differenz: soll.length - alt.length };
  if (soll === alt) { console.log(`SCHON IM SOLL: nichts zu tun (md5 ${md5(alt)})`); fertig(0, { ok: true, live: true, aktion: 'schon im Soll', hinweis }); }
  console.log(`DIFFERENZ ${soll.length - alt.length > 0 ? '+' : ''}${soll.length - alt.length} Zeichen · md5 ${md5(alt)} → ${md5(soll)}`);
  console.log(diffAnzeige(alt, soll, rueck));
  let ohneBlock = null; try { ohneBlock = rueck ? entfernen(alt) : alt; } catch { /* kein Block im Live-Stand: bei ZURUECK mit SICHERUNG_ERZWINGEN möglich */ }
  const kl = [liquidKlammern(alt).length, liquidKlammern(soll).length];
  const aussen = rueck ? (ohneBlock === null ? 'n/a (kein Block im Live-Stand)' : (soll === ohneBlock ? 'ja' : 'NEIN (Sicherung weicht ab)')) : (soll.replace(BLOCK, '') === alt ? 'ja' : 'NEIN');
  console.log(`PRÜFUNGEN: Rundlauf ${rueck ? 'n/a' : (entfernen(soll) === alt ? 'ok' : 'FEHLER')} · Klammerfehler Live ${kl[0]} → Soll ${kl[1]} · ausserhalb des Blocks unverändert ${aussen}`);
  if (!rueck && aussen !== 'ja') { console.error('Das Soll verändert etwas ausserhalb des Blocks — nichts geschrieben'); fertig(5, { fehler: 'Soll verändert mehr als den Block' }); }
  if (kl[1] > kl[0]) { console.error('Das Soll hat mehr Klammerfehler als der Live-Stand — nichts geschrieben'); fertig(5, { fehler: 'Klammerfehler im Soll' }); }
  if (!live) { console.log('TROCKENLAUF: nichts geschrieben (LIVE=1 schreibt).'); fertig(0, { ok: true, live: false, aktion: (rueck ? 'zurueck' : 'einbauen') + ' (Trockenlauf)', hinweis }); }

  // LIVE: Sicherung zuerst (nur beim Einbauen), dann erneut lesen (nichts dazwischen verändert?), schreiben, zurücklesen
  if (!rueck) {
    fs.mkdirSync(SICH_DIR, { recursive: true });
    if (fs.existsSync(SICH) && fs.readFileSync(SICH, 'utf8') !== alt) {
      const archiv = SICH + '.bis-' + new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14);
      fs.renameSync(SICH, archiv); if (fs.existsSync(SICH_SHA)) fs.renameSync(SICH_SHA, archiv + '.sha256');
      console.log('ältere Sicherung abgelegt: ' + path.relative(process.cwd(), archiv));
    }
    if (!fs.existsSync(SICH)) fs.writeFileSync(SICH, alt);
    const geprueft = fs.readFileSync(SICH, 'utf8');
    if (geprueft !== alt) { console.error('Sicherung auf der Platte weicht ab — nichts geschrieben'); fertig(5, { fehler: 'Sicherung abweichend' }); }
    fs.writeFileSync(SICH_SHA, `${sha256(alt)}  ${path.basename(SICH)}\n`);
    ergebnis.sicherung_pfad = SICH; ergebnis.sicherung_sha256 = sha256(alt);
    console.log(`SICHERUNG ${path.relative(process.cwd(), SICH)} (${alt.length} Zeichen, sha256 ${sha256(alt)})`);
  } else { ergebnis.sicherung_pfad = SICH; }
  const jetzt = await lesen();
  if (jetzt !== alt) { console.error('Die Live-Datei hat sich seit dem Lesen verändert — nichts geschrieben, bitte neu starten'); fertig(5, { fehler: 'Live-Datei zwischenzeitlich geändert' }); }
  const r = await up(soll);
  if (r.userErrors.length) { console.error('Fehler beim Schreiben', JSON.stringify(r.userErrors)); fertig(3, { fehler: JSON.stringify(r.userErrors).slice(0, 300) }); }
  // Rücklesen mit Wiederholung: direkt nach dem Schreiben kann noch der alte Stand kommen (03.12.2026 23:53 UTC). GENAU gleich — keine Toleranz.
  let nach = null, gleich = false;
  for (const wartMs of [0, 1500, 3000, 5000, 8000, 12000]) {
    await new Promise((res) => setTimeout(res, wartMs));
    nach = await lesen();
    if (nach === soll) { gleich = true; break; }
  }
  if (!gleich) {
    let i = 0; const n = Math.min((nach ?? '').length, soll.length); while (i < n && nach[i] === soll[i]) i++;
    console.error(`RÜCKLESEN ABWEICHEND nach 6 Versuchen (Länge ist ${nach?.length}, soll ${soll.length}, erste Abweichung bei ${i}) — stelle den alten Stand her`);
    console.error('   soll:', JSON.stringify(soll.slice(Math.max(0, i - 40), i + 80))); console.error('   ist :', JSON.stringify((nach ?? '').slice(Math.max(0, i - 40), i + 80)));
    await up(alt); await new Promise((res) => setTimeout(res, 3000));
    const zur = await lesen();
    const zurueckOk = zur === alt;
    console.error(`alter Stand ${zurueckOk ? 'wiederhergestellt (md5 ' + md5(zur) + ')' : 'NICHT bestätigt — Datei von Hand prüfen: ' + DATEI}`);
    fertig(6, { fehler: 'Rücklesen abweichend', rueckstellung_bestaetigt: zurueckOk });
  }
  console.log(`GESCHRIEBEN, Rücklesen GENAU GLEICH (md5 ${md5(nach)}, ${nach.length} Zeichen)`);
  fertig(0, { ok: true, live: true, readback_gleich: true, live_nachher: { zeichen: nach.length, md5: md5(nach), sha256: sha256(nach) }, hinweis });
}
