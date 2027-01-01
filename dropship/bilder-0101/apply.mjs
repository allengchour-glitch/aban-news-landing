/**
 * Bild- und Textkorrektur 1.1.2027 — Werbebilder mit Wirkungsversprechen und fremden Marken vom
 * Produkt LÖSEN (die Datei bleibt in Shopify erhalten), Heilaussagen aus Produkttexten nehmen.
 *
 * TROCKENLAUF IST VORGABE. LIVE=1 schreibt, ZURUECK=1 LIVE=1 nimmt zurück.
 * Der Lauf geht nur über GitHub Actions: Claudes Shopify-Connector ist abgemeldet, in Actions
 * gelten dieselben Zugangsdaten weiter.
 *
 * Jede Änderung wird FRISCH ZURÜCKGELESEN. Vorher-Stand je Produkt in SICHERUNG.
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { auswahl, restPruefen, wirkungsSaetze, ersetzen, nochWirkung, schonErledigt } from './lib.mjs';

const LIVE = process.env.LIVE === '1';
const ZURUECK = process.env.ZURUECK === '1';
const NUR = process.env.NUR || '';   // 'bilder' | 'texte' — sonst beides
const PLAN = JSON.parse(readFileSync(process.env.PLAN || new URL('./plan.json', import.meta.url), 'utf8'));
const SICHERUNG = process.env.SICHERUNG || new URL('./sicherung.json', import.meta.url).pathname;

const SHOP = process.env.SHOPIFY_SHOP;
const r0 = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await r0.json()).access_token;
if (!tok) { console.error('Kein Shopify-Token — Zugangsdaten prüfen'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b, { maxWarteMs: 20000 });
const fehlerRaus = (e, was) => { if (e?.length) { console.error(`   ✗ ${was}: ${JSON.stringify(e)}`); process.exitCode = 3; return true; } return false; };

let sich = existsSync(SICHERUNG) ? JSON.parse(readFileSync(SICHERUNG, 'utf8')) : {};
const merken = (k, v) => { if (!(k in sich)) { sich[k] = v; writeFileSync(SICHERUNG, JSON.stringify(sich, null, 1)); } };

const LESEN = `query($id:ID!){node(id:$id){... on Product{
  id title status descriptionHtml
  media(first:30){nodes{... on MediaImage{id image{url}}}}
}}}`;
const lesen = async (id) => (await q(LESEN, { id })).node;

// ───────────────────────── Teil 1: Bilder ─────────────────────────
if (NUR !== 'texte') {
  console.log('\n═══ BILDER ═══');
  for (const e of PLAN.bilder || []) {
    const p = await lesen(e.id);
    if (!p) { console.error(`✗ ${e.id} nicht gefunden`); process.exitCode = 3; continue; }
    const medien = (p.media?.nodes || []).filter((m) => m?.id);
    console.log(`\n-- ${p.title} (${p.status}, ${medien.length} Bilder) --`);
    console.log(`   Grund: ${e.grund}`);

    if (ZURUECK) {
      const v = sich['bild:' + e.id];
      if (!v) { console.log('   Keine Sicherung — nichts zurückzunehmen.'); continue; }
      const fehlt = v.reihenfolge.filter((id) => !medien.some((m) => m.id === id));
      if (!fehlt.length) { console.log('   Alle Bilder hängen schon am Produkt.'); continue; }
      if (!LIVE) { console.log(`   [Trockenlauf] würde ${fehlt.length} Bild(er) wieder anhängen und die Reihenfolge herstellen`); continue; }
      const er = (await q(`mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{field message}}}`,
        { f: fehlt.map((id) => ({ id, referencesToAdd: [e.id] })) })).fileUpdate.userErrors;
      if (fehlerRaus(er, 'Anhängen')) continue;
      const neu = await lesen(e.id);
      const da = (neu.media?.nodes || []).map((m) => m.id);
      const zuege = v.reihenfolge.filter((id) => da.includes(id)).map((id, i) => ({ id, newPosition: String(i) }));
      const e2 = (await q(`mutation($id:ID!,$m:[MoveInput!]!){productReorderMedia(id:$id,moves:$m){userErrors{field message}}}`,
        { id: e.id, m: zuege })).productReorderMedia.userErrors;
      if (!fehlerRaus(e2, 'Reihenfolge')) console.log(`   ✓ ${fehlt.length} Bild(er) zurück, Reihenfolge hergestellt`);
      continue;
    }

    // Erledigt-Prüfung VOR der Auswahl: sonst zeigen die Nummern des Plans nach dem
    // Schreiben auf andere, gesunde Bilder. Gemessen am Rückenkissen (Lauf 53182314371):
    // nach dem Löschen von Bild 3 wäre «Bild 3» ein echtes Produktfoto gewesen.
    const erledigt = schonErledigt(medien, e.bleiben, sich['bild:' + e.id]?.geloest || []);
    if (erledigt) { console.log(`   ✓ schon erledigt: ${medien.length} Bilder, die gelösten sind weg`); continue; }

    let ziele;
    try { ziele = auswahl(medien, e.weg); }
    catch (err) { console.error(`   ✗ Plan veraltet: ${err.message}`); process.exitCode = 3; continue; }
    const r = restPruefen(medien, e.weg, e.bleiben);
    if (!r.ok) { console.error(`   ✗ abgelehnt: ${r.grund}`); process.exitCode = 3; continue; }
    for (const z of ziele) console.log(`   › löst Bild ${z.nummer}: ${z.url.split('?')[0].split('/').pop()}`);
    console.log(`   danach bleiben ${r.rest} Bilder`);
    if (!LIVE) { console.log('   [Trockenlauf] nichts geschrieben'); continue; }

    merken('bild:' + e.id, { titel: p.title, reihenfolge: medien.map((m) => m.id), geloest: ziele.map((z) => z.id) });
    const er = (await q(`mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{field message}}}`,
      { f: ziele.map((z) => ({ id: z.id, referencesToRemove: [e.id] })) })).fileUpdate.userErrors;
    if (fehlerRaus(er, 'Lösen')) continue;
    const neu = await lesen(e.id);
    const da = (neu.media?.nodes || []).filter((m) => m?.id).map((m) => m.id);
    const reste = ziele.filter((z) => da.includes(z.id));
    if (reste.length) { console.error(`   ✗ nach dem Schreiben hängen ${reste.length} noch am Produkt`); process.exitCode = 3; }
    else if (da.length !== e.bleiben) { console.error(`   ✗ zurückgelesen ${da.length} Bilder, erwartet ${e.bleiben}`); process.exitCode = 3; }
    else console.log(`   ✓ gelöst und zurückgelesen: ${da.length} Bilder`);
  }
}

// ───────────────────────── Teil 2: Texte ─────────────────────────
if (NUR !== 'bilder') {
  console.log('\n═══ TEXTE ═══');
  for (const e of PLAN.texte || []) {
    const p = await lesen(e.id);
    if (!p) { console.error(`✗ ${e.id} nicht gefunden`); process.exitCode = 3; continue; }
    console.log(`\n-- ${p.title} (${p.status}) --`);
    for (const s of wirkungsSaetze(p.descriptionHtml)) console.log(`   › ${s}`);

    if (ZURUECK) {
      const v = sich['text:' + e.id];
      if (!v) { console.log('   Keine Sicherung — nichts zurückzunehmen.'); continue; }
      if (!LIVE) { console.log('   [Trockenlauf] würde den alten Text zurückschreiben'); continue; }
      const er = (await q(`mutation($i:ProductInput!){productUpdate(input:$i){userErrors{field message}}}`,
        { i: { id: e.id, descriptionHtml: v.descriptionHtml } })).productUpdate.userErrors;
      if (!fehlerRaus(er, 'Rücknahme Text')) console.log('   ✓ zurückgeschrieben');
      continue;
    }

    // Ein Eintrag ohne Ersetzungen ist ein Planfehler, keine Ablehnung: sonst sieht es
    // aus, als liesse sich der Text nicht retten (erst so gefunden, Lauf 53184905235).
    if (!Array.isArray(e.ersetzungen) || e.ersetzungen.length === 0) {
      console.error('   ✗ Plan unvollständig: keine Ersetzungen eingetragen');
      process.exitCode = 3; continue;
    }
    const { text, fehler } = ersetzen(p.descriptionHtml, e.ersetzungen);
    if (fehler.length) {
      if (!nochWirkung(p.descriptionHtml)) { console.log('   ✓ schon erledigt (kein Wirkungswort mehr im Text)'); continue; }
      for (const f of fehler) console.error(`   ✗ Plan veraltet, nicht gefunden: «${f}»`);
      process.exitCode = 3; continue;
    }
    const rest = nochWirkung(text);
    if (rest) { console.error(`   ✗ abgelehnt: nach der Ersetzung bliebe «${rest}» im Text`); process.exitCode = 3; continue; }
    if (!LIVE) { console.log('   [Trockenlauf] nichts geschrieben'); continue; }

    merken('text:' + e.id, { titel: p.title, descriptionHtml: p.descriptionHtml });
    const er = (await q(`mutation($i:ProductInput!){productUpdate(input:$i){userErrors{field message}}}`,
      { i: { id: e.id, descriptionHtml: text } })).productUpdate.userErrors;
    if (fehlerRaus(er, 'Text schreiben')) continue;
    const neu = await lesen(e.id);
    const w = nochWirkung(neu.descriptionHtml);
    if (w) { console.error(`   ✗ zurückgelesen, «${w}» steht weiter im Text`); process.exitCode = 3; }
    else console.log('   ✓ geschrieben und zurückgelesen: kein Wirkungswort mehr');
  }
}
console.log(`\nFertig${process.exitCode ? ` MIT FEHLERN (Exit ${process.exitCode})` : ''}.`);
