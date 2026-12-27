/* Tests für die Fracht-Messung: reine Logik und ein ganzer Lauf mit nachgestelltem Shopify und CJ (kein Netz). */
import assert from 'node:assert/strict';
import { mkdtemp, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { auftragLesen, cjAusfuehrung, gewinn, messgewichte, mindestpreis, urteil } from './lib/fracht_messen.mjs';

let n = 0; const gleich = (a, b, w) => { assert.deepEqual(a, b, w); n++; }, wirft = (f, re, w) => { assert.throws(f, re, w); n++; };

// ---- Mindestpreis: dieselbe Regel wie preis_verlustschutz.py (15 % Rabatt, Gratisversand)
for (const [ek, soll] of [[10.18, 12.90], [47.49, 58.81], [305.84, 376.74]]) gleich(mindestpreis(ek), soll, `Mindestpreis für ${ek}`);
for (const ek of [5, 47.49, 305.84]) { const p = mindestpreis(ek) * 0.85; gleich(Math.abs(gewinn(p, ek)) < 0.02, true, 'mit 15 % Rabatt genau null'); }

// ---- Auftrag
gleich(auftragLesen([{ v: '67814909149575', preis: 59.9 }]), [{ v: '67814909149575', preis: 59.9 }]);
wirft(() => auftragLesen([]), /leere/); wirft(() => auftragLesen([{ v: '67814909149575', preis: 59.9, ek: 47 }]), /unerlaubtes Feld «ek»/, 'Einkaufspreis im Auftrag');
wirft(() => auftragLesen([{ v: 'abc', preis: 5 }]), /ungültig/); wirft(() => auftragLesen([{ v: '67814909149575', preis: 0 }]), /ungültig/);
wirft(() => auftragLesen([{ v: '67814909149575', preis: 5 }, { v: '67814909149575', preis: 6 }]), /doppelt/);

// ---- Zuordnung: nur genauer Treffer
const cjv = [{ vid: '1', variantSku: 'CJJM104560301AZ' }, { vid: '2', variantSku: 'CJJM104560302BY' }];
gleich(cjAusfuehrung('CJ-CJJM104560302BY', cjv).vid, '2'); gleich(cjAusfuehrung('CJJM104560309ZZ', cjv), null, 'nie die erste nehmen'); gleich(cjAusfuehrung('', cjv), null);
gleich([...messgewichte([{ gewichtG: 250, vid: 'a' }, { gewichtG: 250, vid: 'b' }, { gewichtG: 950, vid: 'c' }, { gewichtG: null, vid: 'd' }, { gewichtG: 300 }])], [[250, 'a'], [950, 'c']], 'je Gewicht eine Anfrage');

// ---- Urteil
const u = (o) => urteil({ kurs: 0.8, lieferbar: true, ...o });
gleich(u({ preis: 59.9, wareUsd: 5, frachtUsd: 50 }).urteil, 'ok'); gleich(u({ preis: 50, wareUsd: 5, frachtUsd: 50 }).urteil, 'knapp', 'ohne Rabatt Gewinn, mit Rabatt nicht');
gleich(u({ preis: 44, wareUsd: 5, frachtUsd: 50 }).urteil, 'verlust'); gleich(u({ preis: 59.9, wareUsd: 5, frachtUsd: null }).urteil, 'unbekannt', 'fehlende Fracht ist nie ok');
gleich(u({ preis: 59.9, wareUsd: null, frachtUsd: 50 }).urteil, 'unbekannt'); gleich(urteil({ preis: 59.9, wareUsd: 5, frachtUsd: 50, kurs: 0.8, lieferbar: false }).urteil, 'nicht_lieferbar');
gleich(u({ preis: 59.9, wareUsd: 5, frachtUsd: 50, hinterlegt: 40 }).verhaeltnis, 1.1);

// ---- Ganzer Lauf mit Attrappe
const dir = await mkdtemp(join(tmpdir(), 'fracht-')), attrappe = join(dir, 'netz.mjs'), auftrag = join(dir, 'a.json'), protokoll = join(dir, 'log.json');
await writeFile(auftrag, JSON.stringify([{ v: '11111111111', preis: 59.9 }, { v: '22222222222', preis: 114.9 }, { v: '33333333333', preis: 19.9 }]));
await writeFile(attrappe, `import{writeFileSync}from'node:fs';const L=[];const j=(o,s=200)=>new Response(JSON.stringify(o),{status:s,headers:{'content-type':'application/json'}});
globalThis.fetch=async(url,o={})=>{const b=o.body?JSON.parse(o.body):null;url=String(url);L.push({url,b});writeFileSync(${JSON.stringify(protokoll)},JSON.stringify(L));
if(url.includes('/admin/oauth/'))return j({access_token:'t'});
if(url.includes('/graphql.json')){const q=b.query;if(q.startsWith('query($i'))return j({data:{nodes:b.variables.i.map(i=>i.endsWith('33333333333')?{id:i,sku:'CJXX00000000003',title:'fremd',product:{handle:'b',status:'ACTIVE'},inventoryItem:{unitCost:{amount:'9.00'}}}:{id:i,sku:i.endsWith('1')?'CJJM104560301AZ':'CJJM104560302BY',title:i.endsWith('1')?'2.5kg':'5kg',product:{handle:'a',status:'ACTIVE'},inventoryItem:{unitCost:{amount:'47.49'}}})}});
if(q.startsWith('query{shop'))return j({data:{shop:{id:'gid://shopify/Shop/1'}}});return j({data:{metafieldsSet:{metafields:[{updatedAt:'x'}],userErrors:[]}}});}
if(url.includes('getAccessToken'))return j({code:200,result:true,data:{accessToken:'c',accessTokenExpiryDate:'2099-01-01'}});
if(url.includes('product/query'))return j({code:200,result:true,pointsInfo:{remaining:9000},data:{pid:'p',variants:[{vid:'1000001',variantSku:'CJJM104560301AZ',variantSellPrice:5,variantWeight:2520},{vid:'1000002',variantSku:'CJJM104560302BY',variantSellPrice:9,variantWeight:5020}]}});
if(url.includes('freightCalculate')){const vid=b.products[0].vid;return j({code:200,result:true,pointsInfo:{remaining:8990},data:vid==='1000001'?[{logisticName:'CJPacket Ordinary',logisticPrice:48,logisticAging:'7-12'},{logisticName:'CJPacket Eub',logisticPrice:20,logisticAging:'12-50'}]:[]});}
throw new Error('unerwartet '+url)};`);
const lauf = (extra = {}) => spawnSync(process.execPath, ['--import', attrappe, 'automation/cj_fracht_messen.mjs'], { encoding: 'utf8', env: { PATH: process.env.PATH, AUFTRAG: auftrag, SHOPIFY_SHOP: 'x.myshopify.com', SHOPIFY_CLIENT_ID: 'i', SHOPIFY_CLIENT_SECRET: 'shpss_x', CJ_EMAIL: 'e', CJ_API_KEY: 'k', CJ_PAUSE_MS: '0', CJ_TOKEN_CACHE: join(dir, 'tok.json'), ...extra } });
const r = lauf(), log = JSON.parse(await (await import('node:fs/promises')).readFile(protokoll, 'utf8'));
gleich(r.status, 1, 'ein Drittel unbekannt: der Lauf meldet Fehler');
gleich(/a · 2\.5kg · 2520 g · ok/.test(r.stdout), true, 'mit der schnellen Linie gerechnet: ' + r.stdout + r.stderr);
gleich(/a · 5kg · 5020 g · nicht_lieferbar/.test(r.stdout), true); gleich(/b · fremd · \? g · unbekannt/.test(r.stdout), true, 'fremde Nummer wird nicht zugeordnet');
const m = log.find((x) => x.b?.query?.startsWith('mutation')), d = JSON.parse(m.b.variables.m[0].value);
gleich([m.b.variables.m[0].namespace, m.b.variables.m[0].key], ['luxestyle', 'fracht_messung']); gleich(log.filter((x) => /mutation/.test(x.b?.query || '')).length, 1, 'genau ein Schreibzugriff');
gleich(d.zeilen.find((z) => z.v === '11111111111').frachtUsd, 48, 'langsame Linie (50 Tage) zählt nicht'); gleich(d.zahl, { ok: 1, nicht_lieferbar: 1, unbekannt: 1 });
gleich(/\b48\b|variantSell|47\.49|USD/.test(r.stdout), false, 'keine Einkaufs- oder Frachtpreise im Protokoll');
gleich(log.filter((x) => x.url.includes('freightCalculate')).every((x) => x.b.endCountryCode === 'CH' && x.b.products.length === 1), true);
console.log(`cj_fracht_messen: ${n} Prüfungen ok`);
