// Hautpflege-Masken-Wache (15.12.2026) — Schutz-, Sport-, Kälte- und Kostümmasken gehören NICHT in Hautpflege.
// Anlass: cat_tags «gesichtsmaske» → ['beauty','hautpflege'] traf auch Staub-/Atemschutz- und Halloween-Masken;
// 30 aktive standen in hautpflege-tools / hautpflege-skincare (Bericht dropship/HAUTPFLEGE-MASKEN-1512.md).
// Regel: dieselbe wie im Importer (cat_tags.istMaskeNichtHaut) + Handliste dropship/hautpflege_masken_extra.txt
// (Titel, die die Regel nicht kennt; eine Zeile = ein exakter Titel).
//
// Aufruf:  node automation/hautpflege_masken_wache.mjs            → nur zählen/melden (Standard, schreibt NICHTS)
//          SCHARF=1 node automation/hautpflege_masken_wache.mjs   → Tags 'hautpflege' + 'beauty' entfernen (Deckel 60)
// Ausgabe: letzte Zeile «HAUTPFLEGE-MASKEN: n falsch einsortiert» (0 = sauber; > 0 mit «⚠️ » davor). Exit 0, Abfragefehler 2.
// Täglich: tools/taegliche_pruefungen.py (Art «wache», nur melden — die Tagesprüfung schreibt nie; Quelle heilt: Importer nutzen cat_tags).
import { readFileSync, existsSync, appendFileSync } from 'node:fs';
import { istMaskeNichtHaut } from './cat_tags.mjs';

const SHOP = 'au3j0y-hq.myshopify.com';
const TOK = (process.env.SHOPIFY_ADMIN_TOKEN || readFileSync('/tmp/cj_shop_token.txt', 'utf8')).trim();
const REPO = new URL('..', import.meta.url).pathname;
const EXTRA = `${REPO}dropship/hautpflege_masken_extra.txt`;
const LEDGER = `${REPO}dropship/_hautpflege_masken_entfernt.tsv`;
const DECKEL = 60;

async function gql(query, variables = {}) {
  for (let i = 0; i < 5; i++) {
    const r = await fetch(`https://${SHOP}/admin/api/2026-01/graphql.json`, {
      method: 'POST', headers: { 'X-Shopify-Access-Token': TOK, 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, variables }),
    });
    const d = await r.json();
    if (d.errors?.some(e => String(e.message).includes('Throttled'))) { await new Promise(s => setTimeout(s, 2000)); continue; }
    if (d.errors) throw new Error(JSON.stringify(d.errors).slice(0, 300));
    const avail = d.extensions?.cost?.throttleStatus?.currentlyAvailable;
    if (avail !== undefined && avail < 600) await new Promise(s => setTimeout(s, 1500));   // Eimer-Etikette
    return d.data;
  }
  throw new Error('Throttled 5×');
}

const extra = new Set(existsSync(EXTRA) ? readFileSync(EXTRA, 'utf8').split('\n').map(z => z.trim()).filter(z => z && !z.startsWith('#')) : []);
export function istFalsch(titel) { return istMaskeNichtHaut(titel) || extra.has(titel.trim()); }

let alle = [], cur = null;
try {
  for (;;) {
    const d = await gql(`query($c:String){products(first:250,after:$c,query:\"(tag:hautpflege OR tag:beauty OR product_type:Hautpflege) AND status:active\"){pageInfo{hasNextPage endCursor} nodes{id handle title tags productType}}}`, { c: cur });
    alle.push(...d.products.nodes);
    if (!d.products.pageInfo.hasNextPage) break;
    cur = d.products.pageInfo.endCursor;
  }
} catch (e) { console.log(`HAUTPFLEGE-MASKEN: unklar (Abfrage: ${e.message})`); process.exit(2); }

// 15.12. abends: auch Tag «beauty» und Typ «Hautpflege» zählen (Kollektionen beauty-pflege/hautpflege-tools ziehen danach).
// Tags heilt SCHARF=1; ein falscher Typ wird nur gemeldet («Typ!») — Typ ändern = Kollektionswechsel, von Hand mit Bericht.
// 16.12.2026: auch Titel ohne «Maske» (Kinder Ski-Gesichtsschutz-Set stand drin) — Filter breiter, Urteil bleibt istFalsch().
const falsch = alle.filter(p => /mask|schutz|schild|visier|balaclava|sturmhaube/i.test(p.title) && istFalsch(p.title) && (p.tags.some(t => ['hautpflege','beauty','Hautpflege'].includes(t)) || p.productType === 'Hautpflege'));
for (const p of falsch) console.log(`  ${p.handle} | ${p.title}${p.productType === 'Hautpflege' ? ' | Typ!' : ''}`);
if (process.env.SCHARF === '1' && falsch.length) {
  // 16.12.2026: Sicherung VOR dem Schreiben (volle Tags + Typ je Produkt), Rückweg = Tags aus dieser Datei wieder setzen.
  const VOR = process.env.VOR || `${REPO}dropship/_hautpflege_masken_vor_${new Date().toISOString().slice(8,10)}${new Date().toISOString().slice(5,7)}.jsonl`;
  for (const p of falsch.slice(0, DECKEL)) appendFileSync(VOR, JSON.stringify({ ts: new Date().toISOString(), id: p.id, handle: p.handle, title: p.title, productType: p.productType, tags: p.tags }) + '\n');
  let n = 0;
  for (const p of falsch.slice(0, DECKEL)) {
    const weg = p.tags.filter(t => ['hautpflege', 'beauty', 'Hautpflege'].includes(t));
    const d = await gql(`mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{message}}}`, { id: p.id, t: weg });
    if (d.tagsRemove.userErrors.length) { console.log(`  FEHLER ${p.handle}: ${d.tagsRemove.userErrors[0].message}`); continue; }
    appendFileSync(LEDGER, `${new Date().toISOString()}\t${p.id}\t${p.handle}\t${weg.join(',')}\n`);
    n++;
  }
  // Rücklesen
  const rest = [];
  for (const p of falsch.slice(0, DECKEL)) {
    const d = await gql(`query($id:ID!){product(id:$id){tags}}`, { id: p.id });
    if (d.product.tags.includes('hautpflege')) rest.push(p.handle);
  }
  console.log(`  geschrieben ${n}, zurückgelesen noch mit Tag: ${rest.length}${rest.length ? ' → ' + rest.join(', ') : ''}`);
  const offen = rest.length + Math.max(0, falsch.length - DECKEL);
  console.log(`${offen ? '⚠️ ' : ''}HAUTPFLEGE-MASKEN: ${offen} falsch einsortiert (vorher ${falsch.length}, ${n} bereinigt, ${alle.length} mit Tag hautpflege)`);
} else {
  console.log(`${falsch.length ? '⚠️ ' : ''}HAUTPFLEGE-MASKEN: ${falsch.length} falsch einsortiert (${alle.length} geprüfte Masken in Beauty/Hautpflege)${falsch.length ? ' → SCHARF=1 node automation/hautpflege_masken_wache.mjs' : ''}`);
}
