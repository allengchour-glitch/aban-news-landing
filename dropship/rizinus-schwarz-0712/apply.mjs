// Rizinus-Gewinnerseite: «Schwarz führt in Nicht verfügbar» beheben — Marke LX-RIZINUS-SCHWARZ-0712, 08.12.2026 (Betreiber «entscheide alles selber», Entscheid E8).
// BEFUND (GEMESSEN 08.12. im Echtbrowser, Handy 390×844, Touch; Zahlen in messung_vorher.json): /products/rizinusol-wickel-wiederverwendbar-bauch-nacken hat 22 Varianten, von 4 Farben × 6 Ausführungen
//   fehlen «Schwarz · Bauchwickel · Knöpfe» und «Schwarz · Bauchwickel · Gummiband» (nicht im Sortiment des Lieferanten). Ein Tipp auf «Schwarz» bei vorgewählter Ausführung «Knöpfe» oder «Gummiband» (und
//   umgekehrt) endet auf einer Kombination ohne Variante: Hauptknopf grau «Nicht verfügbar», Preis leer, verstecktes Feld id leer, Adresse ohne ?variant, Kaufleiste «Nicht verfügbar (1)» — 3 von 4 Wegen.
// DATEN-WEG GEPRÜFT, NICHT GANGBAR: die zwei Varianten anzulegen hiesse, Ware zu verkaufen, die der Lieferant nicht führt (bestellbar, aber nicht lieferbar).
// ÄNDERUNG: block.liquid (Skript + Variantenliste) in blocks/buy-buttons.liquid, im Zweig der Rizinus-Seite (product.id), direkt hinter dem Auswahl-Hinweis. Alles andere byte-gleich zur Sicherung.
//
//   node dropship/rizinus-schwarz-0712/apply.mjs                      Trockenlauf (Vorgabe): Diff, Prüfsummen, Prüfungen — schreibt NICHTS
//   LIVE=1 node dropship/rizinus-schwarz-0712/apply.mjs               Sicherung (+ sha256) → themeFilesUpsert → Rücklesen (muss GENAU die erwartete Fassung sein, sonst Rückstellung)
//   ZURUECK=1 node dropship/rizinus-schwarz-0712/apply.mjs            Trockenlauf des Rückwegs
//   ZURUECK=1 LIVE=1 node dropship/rizinus-schwarz-0712/apply.mjs     nimmt NUR diesen Block wieder heraus (POD-Leiste und alles andere in der Datei bleiben), liest zurück
//   node dropship/rizinus-schwarz-0712/apply.mjs --selbsttest         ohne Netz: Anker, Rundlauf, Klammern, erschöpfender Test der Auswahlfunktion (alle Zustände × alle Tipps), Mutationsprobe
// Block später geändert (Marke steht schon, aber anderer Text): erst ZURUECK=1 LIVE=1, dann LIVE=1 mit dem neuen block.liquid.
// Letzte Zeile jeder Ausführung: «RESULT {json}». Ausstiegscodes: 0 ok · 2 Aufruf · 3 userErrors beim Schreiben · 4 kein Token · 5 Anker/Zustand passt nicht (nichts geschrieben) · 6 Rücklesen abweichend (Rückstellung versucht) · 8 Theme ist nicht MAIN.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';

const hier = path.dirname(fileURLToPath(import.meta.url));
const shop = process.env.SHOPIFY_SHOP || 'au3j0y-hq.myshopify.com';
const API = process.env.SHOPIFY_API_VERSION || '2026-01';
const THEME = process.env.THEME_ID || 'gid://shopify/OnlineStoreTheme/214565814663';
export const DATEI = 'blocks/buy-buttons.liquid';
export const MARKE = 'LX-RIZINUS-SCHWARZ-0712';
const SCHLUSS = '{%- comment -%} /' + MARKE + ' {%- endcomment -%}\n';
const SICH_DIR = path.join(hier, 'sicherung');
export const SICH = path.join(SICH_DIR, 'buy-buttons.liquid.vor-rizinus-0712');
const SICH_SHA = SICH + '.sha256';
export const BLOCK = fs.readFileSync(path.join(hier, 'block.liquid'), 'utf8');
// Einfügestelle: hinter dem schliessenden {%- endif -%} des Rizinus-Zweigs (Auswahl-Hinweis), vor dem Live-Bereich des Formulars. Beide Hälften zusammen kommen genau einmal vor.
export const A1 = '          </div>\n        {%- endif -%}\n      {%- endif -%}\n';
export const A2 = '      <div\n        class="visually-hidden"\n        aria-live="assertive"';

const sha256 = (s) => crypto.createHash('sha256').update(s).digest('hex');
const md5 = (s) => crypto.createHash('md5').update(s).digest('hex');
const zaehle = (text, teil) => text.split(teil).length - 1;

/** Block-Tags, die genau ein End-Tag brauchen (Liquid-Klammerprüfung ohne Engine). Leer = ausgewogen. */
export function liquidKlammern(text) {
  const fehler = [];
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
    } else if (name === 'elsif' || name === 'else' || name === 'when') { if (!stapel.length) fehler.push(`${name} ohne offenes Tag`); }
  };
  while ((m = re.exec(text))) {
    const inhalt = m[1]; const name = inhalt.split(/\s+/)[0];
    if (name === 'liquid') { for (const z of inhalt.split('\n').slice(1)) { const t = z.trim(); if (t && !t.startsWith('#')) verarbeite(t.split(/\s+/)[0], t); } continue; }
    verarbeite(name, inhalt);
  }
  if (innen) fehler.push(`Tag ${innen} nicht geschlossen`);
  for (const o of stapel) fehler.push(`${o} nicht geschlossen`);
  return fehler;
}

/** Skripttext des Blocks (zwischen <script data-lx-rz-skript> und </script>). */
export const skriptTeil = (block = BLOCK) => { const m = block.match(/<script data-lx-rz-skript>\n([\s\S]*?)\n<\/script>/); return m ? m[1] : null; };
/** Reine Auswahlfunktion aus dem Skript (zwischen den Marken LX-RZ-REIN) als echte Funktion. */
export function ladeAusweichen(block = BLOCK) {
  const s = skriptTeil(block); if (!s) throw new Error('Skript nicht gefunden');
  const m = s.match(/\/\* LX-RZ-REIN-ANFANG[^*]*\*\/([\s\S]*?)\/\* LX-RZ-REIN-ENDE \*\//); if (!m) throw new Error('reiner Teil nicht gefunden');
  return vm.runInNewContext('(function(){' + m[1] + '\nreturn ausweichen;})()');
}

/** Formale Prüfung des Blocks. */
export function pruefeBlock(block = BLOCK) {
  const f = [];
  if (!block.endsWith('\n')) f.push('Block endet nicht mit Zeilenumbruch');
  if (block.includes('\r')) f.push('Block enthält CR');
  if (block.includes('\t')) f.push('Block enthält Tabulator');
  if (/[ ]+\n/.test(block)) f.push('Leerzeichen am Zeilenende');
  if (zaehle(block, SCHLUSS) !== 1) f.push('Schlussmarke nicht genau einmal');
  if (!block.endsWith(SCHLUSS)) f.push('Block endet nicht mit der Schlussmarke');
  if (zaehle(block, '<!-- ' + MARKE + ' -->') !== 1) f.push('HTML-Marke nicht genau einmal');
  if (zaehle(block, '{%- comment -%} ' + MARKE + ' (') !== 1) f.push('Startmarke nicht genau einmal');
  if (zaehle(block, '$') > 0) f.push('Block enthält «$» (Ersatzmuster beim Einfügen)');
  f.push(...liquidKlammern(block).map((x) => 'Liquid: ' + x));
  const js = skriptTeil(block);
  if (js === null) f.push('Skript nicht gefunden');
  else {
    if (/\{\{|\{%|%\}|\}\}/.test(js)) f.push('Skript enthält Liquid-Zeichen ({{ {% %} }})');
    if (/fetch\(|XMLHttpRequest|sendBeacon|cart\/add|\.js\b.*fetch/.test(js)) f.push('Skript enthält Netzwerk- oder Warenkorb-Aufruf');
    if (/innerHTML|outerHTML|insertAdjacentHTML|document\.write|eval\(|new Function/.test(js)) f.push('Skript schreibt HTML oder wertet Text aus');
    if (/\bletzte\b/.test(js)) f.push('Platzhalter im Skript');
    try { new vm.Script(js); } catch (e) { f.push('Skript ist kein gültiges JavaScript: ' + e.message); }
  }
  if (!/product\.id == 16592643817863/.test(block)) f.push('Zweig auf die Rizinus-Seite (product.id) fehlt');
  const ausgaben = [...block.matchAll(/\{\{[^}]*\}\}/g)].map((x) => x[0]);
  const erlaubt = ['{{ product.id }}', '{{ w.name | default: w | json }}', '{{ v.id }}', '{{ v.options | json }}', '{{ v.available | json }}'];
  for (const a of ausgaben) if (!erlaubt.includes(a)) f.push('unerwartete Liquid-Ausgabe ' + a);
  if (!/<script type="application\/json" data-lx-rz-varianten>/.test(block)) f.push('Variantenliste fehlt');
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

/** neu → alt (nur diesen Block entfernen). Fällt auf die Marken-Region zurück, wenn der Blocktext nicht mehr exakt passt. */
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
  const kurz = rueck ? [soll, alt] : [alt, soll];
  const idx = kurz[0].indexOf(A1 + A2);
  if (idx < 0) return '(Einfügestelle nicht auffindbar — keine Diff-Anzeige)';
  const pos = idx + A1.length;
  const zeilen = [`--- Live-Stand${rueck ? ' (mit Block)' : ' (ohne Block)'}`, `+++ Soll${rueck ? ' (ohne Block)' : ' (mit Block)'}`, `@@ hinter dem Auswahl-Hinweis der Rizinus-Seite (Zeile ${kurz[0].slice(0, pos).split('\n').length}) @@`];
  for (const z of kurz[0].slice(0, pos).split('\n').slice(-4, -1)) zeilen.push('  ' + z);
  const bz = BLOCK.replace(/\n$/, '').split('\n');
  for (const z of bz.slice(0, 6)) zeilen.push((rueck ? '- ' : '+ ') + (z.length > 150 ? z.slice(0, 150) + '…' : z));
  zeilen.push(`${rueck ? '-' : '+'} … (${bz.length - 6} weitere Zeilen, insgesamt ${bz.length})`);
  for (const z of kurz[0].slice(pos).split('\n').slice(0, 3)) zeilen.push('  ' + z);
  return zeilen.join('\n');
}

// ───────────────────────── Selbsttest (ohne Netz) ─────────────────────────
// Daten der Seite wie Liquid sie liefert, aus der Admin-API-Sicherung des Produkts
export function datenAusSicherung() {
  const p = JSON.parse(fs.readFileSync(path.join(hier, 'sicherung', 'produkt_vorher.json'), 'utf8'));
  return { id: 16592643817863, werte: p.options.map((o) => o.values), v: p.variants.nodes.map((v) => ({ id: Number(v.id.split('/').pop()), o: p.options.map((o) => v.selectedOptions.find((s) => s.name === o.name).value), a: v.availableForSale })) };
}
function selbsttest() {
  let ok = 0; const bad = [];
  const pruefe = (n, b) => { if (b) ok++; else bad.push(n); };
  const wirft = (n, f) => { try { f(); bad.push(n + ' (warf nicht)'); } catch { ok++; } };
  const bf = pruefeBlock(); pruefe('Block formal in Ordnung' + (bf.length ? ' — ' + bf.join('; ') : ''), bf.length === 0);
  pruefe('GEGENPROBE die Klammerprüfung erkennt ein fehlendes endif', liquidKlammern('{% if a %}x').length === 1);
  pruefe('GEGENPROBE …ein überzähliges endif', liquidKlammern('{% if a %}x{% endif %}{% endif %}').length >= 1);
  // Auswahlfunktion: erschöpfend
  const d = datenAusSicherung();
  pruefe('Daten der Sicherung: 22 Varianten, 2 Optionen', d.v.length === 22 && d.werte.length === 2);
  const aw = ladeAusweichen();
  const gibt = (o) => d.v.some((c) => c.o.every((w, i) => w === o[i]));
  let faelle = 0, umgeleitet = 0, exakt = 0, fehler = [];
  for (const start of d.v) {                                   // jeder erreichbare Zustand (= jede vorhandene Variante)
    for (let opt = 0; opt < d.werte.length; opt++) for (const wert of d.werte[opt]) {   // jeder mögliche Tipp
      const aktuell = start.o.slice(); aktuell[opt] = wert;     // so steht die Auswahl nach dem Tipp (vor der Umleitung)
      const z = aw(d, opt, wert, aktuell); faelle++;
      if (!z) { fehler.push(`kein Ziel für ${JSON.stringify(aktuell)}`); continue; }
      if (z.o[opt] !== wert) fehler.push(`Tipp ${wert} verloren: ${JSON.stringify(z.o)}`);
      if (!gibt(z.o)) fehler.push(`Ziel existiert nicht: ${JSON.stringify(z.o)}`);
      if (gibt(aktuell)) { exakt++; if (z.o.some((w, i) => w !== aktuell[i])) fehler.push(`Kombination gibt es, wurde aber umgeleitet: ${JSON.stringify(aktuell)} → ${JSON.stringify(z.o)}`); }
      else umgeleitet++;
      if (!z.a) fehler.push('Ziel nicht lieferbar');
    }
  }
  // 22 Zustände × 10 Tipps = 220; Sackgassen: «Schwarz» aus 6 Zuständen mit Knöpfe/Gummiband + «Knöpfe»/«Gummiband» aus 4 Schwarz-Zuständen = 6 + 8 = 14
  pruefe(`erschöpfend: ${faelle} Zustände×Tipps, ${exakt} bestehende Kombinationen bleiben unberührt, ${umgeleitet} Sackgassen werden umgeleitet, 0 Fehler` + (fehler.length ? ' — ' + fehler.slice(0, 3).join(' | ') : ''), fehler.length === 0 && faelle === 220 && exakt === 206 && umgeleitet === 14);
  // die vier Sackgassen-Fälle der Seite: 2 Farb-Tipps (Knöpfe, Gummiband → Schwarz) und 2 Ausführungs-Tipps
  const e = (opt, wert, aktuell) => { const z = aw(d, opt, wert, aktuell); return z ? z.o.join(' | ') : null; };
  pruefe('Schwarz bei «Bauchwickel · Knöpfe» → Klett', e(0, 'Schwarz', ['Schwarz', 'Bauchwickel · Knöpfe']) === 'Schwarz | Bauchwickel · Klett');
  pruefe('Schwarz bei «Bauchwickel · Gummiband» → Klett (Gleichstand mit «Set · Knöpfe»: die frühere Variante gewinnt)', e(0, 'Schwarz', ['Schwarz', 'Bauchwickel · Gummiband']) === 'Schwarz | Bauchwickel · Klett');
  pruefe('Tipp «Bauchwickel · Knöpfe» bei Schwarz → Weiss (nächste Farbe, die es gibt)', e(1, 'Bauchwickel · Knöpfe', ['Schwarz', 'Bauchwickel · Knöpfe']) === 'Weiss | Bauchwickel · Knöpfe');
  pruefe('Tipp «Bauchwickel · Gummiband» bei Schwarz → Weiss', e(1, 'Bauchwickel · Gummiband', ['Schwarz', 'Bauchwickel · Gummiband']) === 'Weiss | Bauchwickel · Gummiband');
  pruefe('Schwarz bei «Set Bauch + Nacken · Knöpfe» bleibt (gibt es)', e(0, 'Schwarz', ['Schwarz', 'Set Bauch + Nacken · Knöpfe']) === 'Schwarz | Set Bauch + Nacken · Knöpfe');
  pruefe('unbekannter Wert → null (Theme-Verhalten)', aw(d, 0, 'Pink', ['Pink', 'Nackenwickel']) === null);
  pruefe('unbekannte bisherige Wahl → die erste Variante mit dem Tipp-Wert', e(0, 'Schwarz', ['Schwarz', 'Unbekannt']) === 'Schwarz | Bauchwickel · Klett');
  // nicht lieferbar wird nur genommen, wenn es nichts Lieferbares gibt
  const d2 = JSON.parse(JSON.stringify(d)); for (const c of d2.v) if (c.o[0] === 'Schwarz' && c.o[1] === 'Bauchwickel · Klett') c.a = false;
  pruefe('lieferbar zuerst: nicht lieferbare Nachbarin wird übersprungen', aw(d2, 0, 'Schwarz', ['Schwarz', 'Bauchwickel · Knöpfe']).o[1] === 'Set Bauch + Nacken · Knöpfe');
  // Anker und Rundlauf gegen die Sicherung / eine lokale Kopie der Live-Datei
  const quelle = process.env.SPIEGEL || (fs.existsSync(SICH) ? SICH : null);
  if (!quelle) console.log('(keine lokale Kopie der Live-Datei: Rundlauf übersprungen — SPIEGEL=<Datei> setzen)');
  else {
    const alt = fs.readFileSync(quelle, 'utf8');
    pruefe('Anker steht genau einmal in der Vorlage', zaehle(alt, A1 + A2) === 1 || alt.includes(MARKE));
    const basis = alt.includes(MARKE) ? entfernen(alt) : alt;
    const neu = einfuegen(basis);
    pruefe('Soll ist um genau die Blocklänge länger', neu.length - basis.length === BLOCK.length);
    pruefe('Rundlauf: entfernen(einfuegen(x)) === x', entfernen(neu) === basis);
    pruefe('Idempotenz: einfuegen(einfuegen(x)) === einfuegen(x)', einfuegen(neu) === neu);
    pruefe('Ausser dem Block ist nichts verändert', neu.replace(BLOCK, '') === basis);
    pruefe('Klammern der ganzen Datei vorher == nachher', liquidKlammern(basis).length === liquidKlammern(neu).length);
    pruefe('Entfernen mit Marken-Region (Blocktext verändert) stellt trotzdem die Vorlage her', entfernen(neu.replace('LX-RZ-REIN-ANFANG', 'LX-RZ-REIN-ANFANG ')) === basis);
    pruefe('POD-Block (LX-KAUFLEISTE-POD-0712) bleibt beim Einfügen und Entfernen unberührt', !basis.includes('LX-KAUFLEISTE-POD-0712') || (neu.includes('LX-KAUFLEISTE-POD-0712') && entfernen(neu).includes('LX-KAUFLEISTE-POD-0712')));
    wirft('GEGENPROBE Anker fehlt → Fehler', () => einfuegen(basis.replace(A2, 'x')));
    wirft('GEGENPROBE Anker doppelt → Fehler', () => einfuegen(basis + A1 + A2));
    wirft('GEGENPROBE Marke da, Block verändert → Fehler', () => einfuegen(neu.replace('abstand += Math.abs(', 'abstand += Math.abs (')));
    wirft('GEGENPROBE nichts zu entfernen → Fehler', () => entfernen(basis));
  }
  // Mutationsprobe der Auswahlfunktion: jede Änderung muss einen Test rot machen
  const js = skriptTeil(); const mutanten = [
    ['lieferbar zuerst entfernt', 'c.a ? 0 : 1', '0'],
    ['Abstand ignoriert', 'abstand += Math.abs(pos(d.werte[j], c.o[j]) - pos(d.werte[j], aktuell[j]));', ''],
    ['Abstand mit falschem Vorzeichen (der grösste gewinnt)', 'abstand += Math.abs(', 'abstand -= Math.abs('],
    ['Gleichstand: die spätere Variante gewinnt', '[c.a ? 0 : 1, abstand, i]', '[c.a ? 0 : 1, abstand, -i]'],
    ['Tipp-Wert wird nicht verlangt', 'if (c.o[opt] !== wert) continue;', ''],
    ['Abstand wird nicht aus der Wertereihenfolge gebildet', 'pos(d.werte[j], c.o[j]) - pos(d.werte[j], aktuell[j])', '0'],
    ['unbekannter Wert zählt als letzter Nachbar (999 statt -1)', 'return liste.indexOf(wert);', 'var i = liste.indexOf(wert); return i < 0 ? 999 : i;'],
  ];
  for (const [name, von, nach] of mutanten) {
    if (!js.includes(von)) { bad.push(`Mutant «${name}»: Stelle nicht gefunden`); continue; }
    const mb = BLOCK.replace(von, () => nach);
    let tot = false;
    try {
      const f = ladeAusweichen(mb);
      const r = [f(d, 0, 'Schwarz', ['Schwarz', 'Bauchwickel · Knöpfe']), f(d, 0, 'Schwarz', ['Schwarz', 'Bauchwickel · Gummiband']), f(d, 1, 'Bauchwickel · Knöpfe', ['Schwarz', 'Bauchwickel · Knöpfe']), f(d, 0, 'Schwarz', ['Schwarz', 'Set Bauch + Nacken · Knöpfe']), f(d2, 0, 'Schwarz', ['Schwarz', 'Bauchwickel · Knöpfe']), f(d, 0, 'Pink', ['Pink', 'Nackenwickel']), f(d, 0, 'Schwarz', ['Schwarz', 'Unbekannt'])];
      const soll = ['Schwarz | Bauchwickel · Klett', 'Schwarz | Bauchwickel · Klett', 'Weiss | Bauchwickel · Knöpfe', 'Schwarz | Set Bauch + Nacken · Knöpfe', 'Schwarz | Set Bauch + Nacken · Knöpfe', null, 'Schwarz | Bauchwickel · Klett'];
      tot = r.some((x, i) => (x ? x.o.join(' | ') : null) !== soll[i]);
      if (!tot) { // zusätzlich der erschöpfende Lauf
        for (const start of d.v) for (let opt = 0; opt < 2 && !tot; opt++) for (const wert of d.werte[opt]) { const ak = start.o.slice(); ak[opt] = wert; const z = f(d, opt, wert, ak); if (!z || z.o[opt] !== wert || (gibt(ak) && z.o.some((w, i) => w !== ak[i]))) { tot = true; break; } }
      }
    } catch { tot = true; }
    pruefe(`Mutant «${name}» wird erkannt`, tot);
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
  console.log(`LIVE ${DATEI}: ${alt.length} Zeichen, md5 ${md5(alt)}, Marke ${alt.includes(MARKE) ? 'VORHANDEN' : 'nicht vorhanden'}, POD-Marke ${alt.includes('LX-KAUFLEISTE-POD-0712') ? 'vorhanden' : 'FEHLT'}`);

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
        soll = entfernen(alt);
        hinweis = soll === sich ? 'Block über die Marken-Region entfernt; das Ergebnis ist byte-gleich der Sicherung' : 'Live wich von «Sicherung + Block» ab (andere Änderungen seit dem Einbau, z. B. die POD-Leiste): nur der Block wurde entfernt, die Datei ist NICHT byte-gleich der Sicherung';
      }
    }
  } catch (e) { console.error('[' + (rueck ? 'zurueck' : 'einbauen') + '] ' + e.message); fertig(5, { fehler: e.message }); }
  if (hinweis) console.log('HINWEIS ' + hinweis);
  ergebnis.soll = { zeichen: soll.length, md5: md5(soll), sha256: sha256(soll), differenz: soll.length - alt.length };
  if (soll === alt) { console.log(`SCHON IM SOLL: nichts zu tun (md5 ${md5(alt)})`); fertig(0, { ok: true, live: true, aktion: 'schon im Soll', hinweis }); }
  console.log(`DIFFERENZ ${soll.length - alt.length > 0 ? '+' : ''}${soll.length - alt.length} Zeichen · md5 ${md5(alt)} → ${md5(soll)}`);
  console.log(diffAnzeige(alt, soll, rueck));
  let ohneBlock = null; try { ohneBlock = rueck ? entfernen(alt) : alt; } catch { /* kein Block im Live-Stand */ }
  const kl = [liquidKlammern(alt).length, liquidKlammern(soll).length];
  const aussen = rueck ? (ohneBlock === null ? 'n/a (kein Block im Live-Stand)' : (soll === ohneBlock ? 'ja' : 'NEIN (Sicherung weicht ab)')) : (soll.replace(BLOCK, '') === alt ? 'ja' : 'NEIN');
  console.log(`PRÜFUNGEN: Rundlauf ${rueck ? 'n/a' : (entfernen(soll) === alt ? 'ok' : 'FEHLER')} · Klammerfehler Live ${kl[0]} → Soll ${kl[1]} · ausserhalb des Blocks unverändert ${aussen} · POD-Marke im Soll ${soll.includes('LX-KAUFLEISTE-POD-0712') ? 'vorhanden' : 'FEHLT'}`);
  if (!rueck && aussen !== 'ja') { console.error('Das Soll verändert etwas ausserhalb des Blocks — nichts geschrieben'); fertig(5, { fehler: 'Soll verändert mehr als den Block' }); }
  if (alt.includes('LX-KAUFLEISTE-POD-0712') && !soll.includes('LX-KAUFLEISTE-POD-0712')) { console.error('Das Soll würde die POD-Leiste entfernen — nichts geschrieben'); fertig(5, { fehler: 'POD-Marke ginge verloren' }); }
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
    if (fs.readFileSync(SICH, 'utf8') !== alt) { console.error('Sicherung auf der Platte weicht ab — nichts geschrieben'); fertig(5, { fehler: 'Sicherung abweichend' }); }
    fs.writeFileSync(SICH_SHA, `${sha256(alt)}  ${path.basename(SICH)}\n`);
    ergebnis.sicherung_pfad = SICH; ergebnis.sicherung_sha256 = sha256(alt);
    console.log(`SICHERUNG ${path.relative(process.cwd(), SICH)} (${alt.length} Zeichen, sha256 ${sha256(alt)})`);
  } else { ergebnis.sicherung_pfad = SICH; }
  const jetzt = await lesen();
  if (jetzt !== alt) { console.error('Die Live-Datei hat sich seit dem Lesen verändert — nichts geschrieben, bitte neu starten'); fertig(5, { fehler: 'Live-Datei zwischenzeitlich geändert' }); }
  const r = await up(soll);
  if (r.userErrors.length) { console.error('Fehler beim Schreiben', JSON.stringify(r.userErrors)); fertig(3, { fehler: JSON.stringify(r.userErrors).slice(0, 300) }); }
  // Rücklesen mit Wiederholung: direkt nach dem Schreiben kann noch der alte Stand kommen. GENAU gleich — keine Toleranz.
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
