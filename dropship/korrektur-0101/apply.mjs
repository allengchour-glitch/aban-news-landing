/**
 * Korrekturrunde 1.1.2027 — Armband-Titel ohne unbelegte Dichtheits-Angabe, Öl-Hinweis im
 * Rizinusöl-Ratgeber. TROCKENLAUF IST VORGABE (LIVE=1 schreibt), ZURUECK=1 LIVE=1 nimmt zurück.
 *
 * Der Lauf geht nur über GitHub Actions: Claudes Shopify-Connector ist abgemeldet und der
 * Client-Credentials-Grant antwortet in der Sitzung mit HTTP 400 (gemessen 1.1.); in Actions sind
 * dieselben Zugangsdaten gültig.
 *
 * Jede Änderung wird nach dem Schreiben FRISCH ZURÜCKGELESEN und gegen das Soll verglichen.
 * Vorher-Stand je Feld in SICHERUNG (Vorgabe: dropship/korrektur-0101/sicherung.json).
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { shopifyGql } from '../../automation/lib/shopify_gql.mjs';
import { shopifyClientSecret } from '../../automation/lib/shopify_secret.mjs';
import { nasseSaetze, nochNass, ersetzen, hinweisEinsetzen } from './lib.mjs';

const LIVE = process.env.LIVE === '1';
const ZURUECK = process.env.ZURUECK === '1';
const PLAN = JSON.parse(readFileSync(process.env.PLAN || new URL('./plan.json', import.meta.url), 'utf8'));
const SICHERUNG = process.env.SICHERUNG || new URL('./sicherung.json', import.meta.url).pathname;
const NUR = process.env.NUR || '';   // 'produkt' oder 'artikel' — sonst beides

const SHOP = process.env.SHOPIFY_SHOP;
const r0 = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: process.env.SHOPIFY_CLIENT_ID, client_secret: shopifyClientSecret(process.env.SHOPIFY_CLIENT_SECRET), grant_type: 'client_credentials' }),
});
const tok = (await r0.json()).access_token;
if (!tok) { console.error('Kein Shopify-Token — Zugangsdaten prüfen'); process.exit(1); }
const q = (a, b) => shopifyGql(SHOP, '2025-01', tok, a, b, { maxWarteMs: 20000 });
const fehlerRaus = (e, was) => { if (e?.length) { console.error(`✗ ${was}: ${JSON.stringify(e)}`); process.exitCode = 3; return true; } return false; };

let sich = existsSync(SICHERUNG) ? JSON.parse(readFileSync(SICHERUNG, 'utf8')) : {};
const merken = (k, v) => { if (!(k in sich)) { sich[k] = v; writeFileSync(SICHERUNG, JSON.stringify(sich, null, 1)); } };

// ───────────── Teil 1: Produkt ─────────────
if (NUR !== 'artikel') {
  const p = PLAN.produkt;
  const { productByHandle: a } = await q(`query($h:String!){productByHandle(handle:$h){id title descriptionHtml seo{title description} status variants(first:30){nodes{title}}}}`, { h: p.handle });
  if (!a) { console.error(`✗ Produkt ${p.handle} nicht gefunden`); process.exitCode = 3; }
  else {
    console.log(`\n== Produkt ${p.handle} (${a.status}) ==`);
    console.log(`   Titel: «${a.title}»`);
    console.log(`   Ausführungen (${a.variants.nodes.length}): ${a.variants.nodes.map(v => v.title).join(', ')}`);
    const nass = nochNass({ titel: a.title, text: a.descriptionHtml, seo_titel: a.seo?.title, seo_text: a.seo?.description });
    console.log(`   Unbelegte Dichtheits-Angabe in: ${nass.length ? nass.join(', ') : '— nichts'}`);
    for (const s of nasseSaetze(a.descriptionHtml)) console.log(`   › ${s}`);

    if (ZURUECK) {
      const v = sich['produkt:' + p.handle];
      if (!v) console.log('   Keine Sicherung — nichts zurückzunehmen.');
      else if (!LIVE) console.log('   [Trockenlauf] würde den alten Stand zurückschreiben');
      else {
        const e = (await q(`mutation($i:ProductInput!){productUpdate(input:$i){userErrors{field message}}}`,
          { i: { id: a.id, title: v.title, descriptionHtml: v.descriptionHtml, seo: { title: v.seo?.title ?? '', description: v.seo?.description ?? '' } } })).productUpdate.userErrors;
        if (!fehlerRaus(e, 'Rücknahme Produkt')) console.log('   ✓ zurückgeschrieben');
      }
    } else {
      const { text, fehler } = ersetzen(a.descriptionHtml, p.ersetzungen || []);
      for (const f of fehler) { console.error(`   ✗ Plan veraltet: ${f}`); process.exitCode = 3; }
      const soll = { title: p.titel_neu, descriptionHtml: text, seo: { title: p.seo_titel, description: p.seo_text } };
      const restNass = nochNass({ titel: soll.title, text: soll.descriptionHtml, seo_titel: soll.seo.title, seo_text: soll.seo.description });
      if (restNass.length) { console.error(`   ✗ nach der Korrektur stünde es noch in: ${restNass.join(', ')} — nicht geschrieben`); process.exitCode = 3; }
      else if (!fehler.length) {
        console.log(`   → Titel neu: «${soll.title}»`);
        console.log(`   → Text: ${a.descriptionHtml.length} → ${soll.descriptionHtml.length} Zeichen`);
        if (!LIVE) console.log('   [Trockenlauf] nichts geschrieben');
        else {
          merken('produkt:' + p.handle, { title: a.title, descriptionHtml: a.descriptionHtml, seo: a.seo });
          const e = (await q(`mutation($i:ProductInput!){productUpdate(input:$i){userErrors{field message}}}`, { i: { id: a.id, ...soll } })).productUpdate.userErrors;
          if (!fehlerRaus(e, 'Produkt schreiben')) {
            const { productByHandle: n } = await q(`query($h:String!){productByHandle(handle:$h){title descriptionHtml seo{title description}}}`, { h: p.handle });
            const gleich = n.title === soll.title && n.descriptionHtml === soll.descriptionHtml && n.seo.title === soll.seo.title && n.seo.description === soll.seo.description;
            const rest = nochNass({ titel: n.title, text: n.descriptionHtml, seo_titel: n.seo?.title, seo_text: n.seo?.description });
            console.log(`   ${gleich ? '✓ zurückgelesen GLEICH' : '✗ zurückgelesen ABWEICHUNG'} · Dichtheits-Angabe übrig: ${rest.length ? rest.join(', ') : 'keine'}`);
            if (!gleich || rest.length) process.exitCode = 3;
          }
        }
      }
    }
  }
}

// ───────────── Teil 2: Ratgeber-Artikel ─────────────
if (NUR !== 'produkt') {
  const s = PLAN.artikel;
  const { articles } = await q(`query($q:String!){articles(first:5,query:$q){nodes{id handle title body blog{handle}}}}`, { q: 'handle:' + s.handle });
  const art = articles.nodes.find(x => x.handle === s.handle);
  if (!art) { console.error(`✗ Artikel ${s.handle} nicht gefunden`); process.exitCode = 3; }
  else {
    console.log(`\n== Artikel /blogs/${art.blog.handle}/${art.handle} ==`);
    console.log(`   Länge: ${art.body.length} Zeichen · Marker da: ${art.body.includes(`<!-- ${s.marker} -->`) ? 'ja' : 'nein'}`);
    if (ZURUECK) {
      const v = sich['artikel:' + s.handle];
      if (!v) console.log('   Keine Sicherung — nichts zurückzunehmen.');
      else if (!LIVE) console.log('   [Trockenlauf] würde den alten Text zurückschreiben');
      else {
        const e = (await q(`mutation($i:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$i,article:$a){userErrors{field message}}}`, { i: art.id, a: { body: v.body } })).articleUpdate.userErrors;
        if (!fehlerRaus(e, 'Rücknahme Artikel')) console.log('   ✓ zurückgeschrieben');
      }
    } else {
      // Den Roll-on nur verlinken, wenn es ihn wirklich gibt und er kaufbar ist (fail closed).
      const { productByHandle: ro } = await q(`query($h:String!){productByHandle(handle:$h){handle status title}}`, { h: s.roll_on_handle });
      const mitLink = ro && ro.status === 'ACTIVE';
      console.log(`   Roll-on ${s.roll_on_handle}: ${ro ? ro.status : 'nicht gefunden'} → Hinweis ${mitLink ? 'mit' : 'ohne'} Link`);
      const block = mitLink ? s.block_mit_link.replace('/products/PLATZHALTER', '/products/' + ro.handle) : s.block_ohne_link;
      const { text, wo } = hinweisEinsetzen(art.body, { marker: s.marker, block, nach: s.nach });
      console.log(`   Einbau: ${wo} · ${art.body.length} → ${text.length} Zeichen`);
      if (wo === 'schon da') console.log('   nichts zu tun');
      else if (!LIVE) console.log('   [Trockenlauf] nichts geschrieben');
      else {
        merken('artikel:' + s.handle, { body: art.body });
        const e = (await q(`mutation($i:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$i,article:$a){userErrors{field message}}}`, { i: art.id, a: { body: text } })).articleUpdate.userErrors;
        if (!fehlerRaus(e, 'Artikel schreiben')) {
          const { articles: nn } = await q(`query($q:String!){articles(first:5,query:$q){nodes{handle body}}}`, { q: 'handle:' + s.handle });
          const neu = nn.nodes.find(x => x.handle === s.handle);
          const gleich = neu?.body === text;
          console.log(`   ${gleich ? '✓ zurückgelesen GLEICH' : '✗ zurückgelesen ABWEICHUNG'}`);
          if (!gleich) process.exitCode = 3;
        }
      }
    }
  }
}
console.log(`\nFertig${LIVE ? '' : ' (Trockenlauf)'}${process.exitCode ? ' — MIT BEFUND' : ''}.`);
