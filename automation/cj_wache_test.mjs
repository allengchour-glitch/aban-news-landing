// Tests zur CJ-Wache: reine Logik und ein ganzer Lauf mit nachgestelltem Shopify und CJ (kein Netz).
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { abfrageWeg, auspacken, bestandJeVid, cjNummer, einpassen, istCj, istPid, kurz, neuerStand, packen, passende, pruefe, schwere } from './lib/cj_wache.mjs';
let gut = 0, schlecht = 0;
const ist = (n, a, b) => { const x = JSON.stringify(a), y = JSON.stringify(b); if (x === y) gut++; else { schlecht++; console.log(`FEHLER ${n}\n  ist  ${x}\n  soll ${y}`); } };

ist('SKU mit Vorsatz', cjNummer('CJ-CJYD188109102BY'), 'CJYD188109102BY'); ist('SKU ohne Vorsatz bleibt', cjNummer('CJJX257816201AZ'), 'CJJX257816201AZ');
ist('Zahl', cjNummer('CJ-2609060811021611800'), '2609060811021611800'); ist('UUID', cjNummer('CJ-2E1F8D37-00A2-49EB-8759-49FEE746AE1C'), '2E1F8D37-00A2-49EB-8759-49FEE746AE1C');
ist('UUID mit Buchstabe vorn', cjNummer('CJ-B20D0D91-1CB0-40A6-84E8-EF7621C75644'), 'B20D0D91-1CB0-40A6-84E8-EF7621C75644');
ist('pid Zahl', istPid('2609060811021611800'), true); ist('pid UUID', istPid('2E1F8D37-00A2-49EB-8759-49FEE746AE1C'), true); ist('Ausführung ist keine pid', istPid('CJYD188109102BY'), false); ist('kurze Zahl ist keine pid', istPid('12345'), false);
ist('CJ erkannt', [istCj('CJ-1'), istCj('FGAHB12'), istCj(''), istCj(null)], [true, false, false, false]);
ist('Weg pid', abfrageWeg([{ sku: 'CJ-2609060811021611800' }]), 'product/query?pid=2609060811021611800');
ist('Weg Ausführung, fremde SKU übersprungen', abfrageWeg([{ sku: 'X1' }, { sku: 'CJ-CJYD1' }]), 'product/query?variantSku=CJYD1'); ist('Weg ohne CJ', abfrageWeg([{ sku: 'X1' }]), null);
const lagerDaten = { variantInventories: [{ vid: 1, inventory: [{ totalInventory: 5 }, { totalInventory: 7 }] }, { vid: '2', inventory: [{ totalInventoryNum: 0 }] }, { vid: '3', inventory: [] }, { vid: '4' }, { vid: '5', inventory: [{ totalInventory: 'x' }] }] };
ist('Bestand: Summe, 0, unbekannt fehlt', [...bestandJeVid(lagerDaten)], [['1', 12], ['2', 0]]); ist('Bestand ohne Daten', bestandJeVid(null).size, 0);

const cjv = [{ variantSku: 'CJYD1AZ', vid: '11', variantSellPrice: '10.00' }, { variantSku: 'CJYD2BY', vid: '12', variantSellPrice: 20 }];
ist('passt über Ausführungsnummer', passende({ sku: 'CJ-cjyd2by' }, cjv, false).liste[0].vid, '12'); ist('passt über vid', passende({ sku: 'CJ-11' }, [{ vid: '11' }], false)?.liste.length, 1);
ist('passt nicht', passende({ sku: 'CJ-CJXX' }, cjv, false), null); ist('Einzelprodukt nimmt alle', passende({ sku: 'CJ-2609060811021611800' }, cjv, true), { liste: cjv, ungenau: true });
const v = (o) => ({ id: 'gid://shopify/ProductVariant/1', sku: 'CJ-CJYD1AZ', titel: 'A', vk: 50, ek: 20, kaufbar: true, ...o }), da = { gefunden: true, varianten: cjv };
const lager = new Map([['11', 5], ['12', 5]]), eins = { handle: 'x', varianten: [v()] }, zwei = { handle: 'x', varianten: [v(), v({ id: 'gid://shopify/ProductVariant/2', sku: 'CJ-CJYD2BY', titel: 'B' })] };
ist('alles gut', pruefe(zwei, da, lager), { befunde: [], preise: { 1: 10, 2: 20 } });
ist('bei CJ weg', pruefe(zwei, { gefunden: false }, new Map()).befunde, [{ art: 'weg', wieviele: 2, von: 2 }]);
ist('eine Ausführung weg', pruefe({ handle: 'x', varianten: [v(), v({ sku: 'CJ-CJZZ', titel: 'C' })] }, da, lager).befunde, [{ art: 'weg', wieviele: 1, von: 2, titel: ['C'] }]);
ist('ausverkauft', pruefe(eins, da, new Map([['11', 0]])).befunde, [{ art: 'ausverkauft', wieviele: 1, von: 1, titel: ['A'] }]);
ist('teilweise', pruefe(zwei, da, new Map([['11', 0], ['12', 3]])).befunde, [{ art: 'teilweise', wieviele: 1, von: 2, titel: ['A'] }]);
ist('Bestand unbekannt ist nicht leer', pruefe(eins, da, new Map()).befunde, []);
ist('nicht kaufbar zählt nicht', pruefe({ handle: 'x', varianten: [v({ kaufbar: false })] }, da, new Map([['11', 0]])), { befunde: [], preise: {} });
ist('fremde Ausführung zählt nicht', pruefe({ handle: 'x', varianten: [v(), v({ sku: 'FGA1', titel: 'F' })] }, da, lager).befunde, []);
ist('teurer', pruefe(eins, da, lager, { p: { 9: '1' } }).befunde, [{ art: 'teurer', wieviele: 1, von: 1, titel: [{ titel: 'A', von: 9, auf: 10 }] }]);
ist('unter 8 Prozent still', pruefe(eins, da, lager, { p: { 9.4: '1' } }).befunde, []); ist('genau 8 Prozent meldet', pruefe({ handle: 'x', varianten: [v()] }, { gefunden: true, varianten: [{ variantSku: 'CJYD1AZ', vid: '11', variantSellPrice: 10.8 }] }, lager, { p: { 10: '1' } }).befunde.length, 1);
ist('Grenze genau 8 Prozent', pruefe({ handle: 'x', varianten: [v()] }, { gefunden: true, varianten: [{ variantSku: 'CJYD1AZ', vid: '11', variantSellPrice: 27 }] }, lager, { p: { 25: '1' } }).befunde.map((b) => b.art), ['teurer']);
ist('Preis 0 von CJ ist kein Preis', pruefe(eins, { gefunden: true, varianten: [{ variantSku: 'CJYD1AZ', vid: '11', variantSellPrice: 0 }] }, lager).preise, {});
ist('billiger Einkauf rettet eine zu kleine Marge nicht', pruefe({ handle: 'x', varianten: [v({ vk: 21, ek: 20 })] }, da, lager, { p: { 15: '1' } }).befunde.map((b) => b.art), ['marge']);
ist('Rappenbetrag still', pruefe({ handle: 'x', varianten: [v()] }, { gefunden: true, varianten: [{ variantSku: 'CJYD1AZ', vid: '11', variantSellPrice: 1.4 }] }, lager, { p: { 1: '1' } }).befunde, []);
ist('billiger still', pruefe(eins, da, lager, { p: { 15: '1' } }).befunde, []);
ist('Marge zu klein', pruefe({ handle: 'x', varianten: [v({ vk: 21, ek: 20 })] }, da, lager).befunde, [{ art: 'marge', wieviele: 1, von: 1, titel: [{ titel: 'A', bleibt: 1 }] }]);
ist('Marge schrumpft durch Preissprung', pruefe({ handle: 'x', varianten: [v({ vk: 25, ek: 20 })] }, da, lager, { p: { 5: '1' } }).befunde.map((b) => b.art), ['teurer', 'marge']);
ist('ohne Einkaufspreis keine Marge', pruefe({ handle: 'x', varianten: [v({ vk: 1, ek: null })] }, da, lager).befunde, []);
ist('Preisspanne nimmt den tiefsten', pruefe({ handle: 'x', varianten: [v({ sku: 'CJ-2609060811021611800' })] }, { gefunden: true, varianten: [{ vid: '1', variantSellPrice: '7.5-9' }, { vid: '2', variantSellPrice: 6 }] }, new Map()).preise, { 1: 6 });
ist('Einzelprodukt leer nur, wenn alle leer', [new Map([['1', 0], ['2', 0]]), new Map([['1', 0], ['2', 4]]), new Map([['1', 0]])].map((m) => pruefe({ handle: 'x', varianten: [v({ sku: 'CJ-2609060811021611800' })] }, { gefunden: true, varianten: [{ vid: '1', variantSellPrice: 6 }, { vid: '2', variantSellPrice: 6 }] }, m).befunde.length), [1, 0, 0]);

ist('kurz', [kurz('gid://shopify/ProductVariant/1'), kurz('gid://shopify/ProductVariant/51234567890123')], ['1', (51234567890123).toString(36).slice(-5)]);
ist('packen und zurück', [packen({ a: 9.55, b: 9.55, c: 7 }), auspacken({ '9.55': 'a b', 7: 'c' }), auspacken(undefined)], [{ 7: 'c', '9.55': 'a b' }, { c: 7, a: 9.55, b: 9.55 }, {}]);
{ // Grösse: 300 Produkte in echten Nummernabständen, Kurznummern je Produkt eindeutig; mit 30 Ausführungen passt alles, mit 60 fällt hinten etwas weg
  const viele = (n) => Array.from({ length: 300 }, (_, i) => ({ handle: 'ein-ziemlich-langer-produktname-mit-nummer-' + i, befunde: [], preise: Object.fromEntries(Array.from({ length: n }, (_, k) => [kurz(51234567890123 + i * 7e7 + k * 32768), 10 + (k % 6) * 1.35])) }));
  const byte = (x) => Buffer.byteLength(JSON.stringify(x)), a30 = neuerStand(null, viele(30), 'T'), a60 = neuerStand(null, viele(60), 'T');
  ist('Kurznummern eindeutig', viele(60).every((g) => Object.keys(g.preise).length === 60), true); ist('30 je Produkt passt ganz', [einpassen(a30), byte(a30) < 125000], [0, true]);
  const weg = einpassen(a60), rest = Object.values(a60.produkte); ist('60 je Produkt: eingepasst, vorne bleibt alles', [weg > 0 && weg < 100, byte(a60) <= 125000, byte(a60) > 118000, !!rest[0].p, !!rest.at(-1).p, rest.length], [true, true, true, true, false, 300]); }
const s1 = neuerStand(null, [{ handle: 'b', warum: ['besucht'], befunde: [{ art: 'teilweise' }], preise: { 1: 2 } }, { handle: 'a', warum: ['beworben'], befunde: [{ art: 'ausverkauft' }], preise: {} }, { handle: 'c', befunde: [], preise: { 3: 1 } }], 'T1');
ist('schwerster zuerst', s1.befunde.map((x) => [x.handle, x.seit]), [['a', 'T1'], ['b', 'T1']]);
const s2 = neuerStand(s1, [{ handle: 'a', warum: [], befunde: [{ art: 'ausverkauft' }], preise: {} }, { handle: 'c', fehler: 'HTTP 500' }, { handle: 'neu', fehler: 'x' }, { handle: 'b', befunde: [], preise: { 1: 3 } }], 'T2');
ist('seit bleibt', s2.befunde, [{ handle: 'a', warum: [], seit: 'T1', befunde: [{ art: 'ausverkauft' }] }]); ist('Störung behält die Preisbasis', s2.produkte.c, { p: { 1: '3' } });
ist('nicht lesbar genannt', [s2.nichtLesbar, s2.geprueft, s2.produkte.neu], [['c', 'neu'], 2, undefined]); ist('Befund weg, seit weg', s2.produkte.b, { p: { 3: '1' } });
ist('Schwere', ['ausverkauft', 'weg', 'marge', 'teurer', 'teilweise', '?'].map((art) => schwere({ art })), [0, 1, 2, 3, 4, 5]);

// ---------- ganzer Lauf ----------
const ordner = mkdtempSync(join(tmpdir(), 'cj-wache-')), log = join(ordner, 'log.json');
writeFileSync(join(ordner, 'netz.mjs'), `
import { writeFileSync } from 'node:fs';const L=[];const O=JSON.parse(process.env.FALL||'{}');const j=(x,s=200)=>new Response(JSON.stringify(x),{status:s,headers:{'content-type':'application/json'}});
const V=(n,sku,vk=50)=>({id:'gid://shopify/ProductVariant/'+n,sku,title:'V'+n,price:String(vk),availableForSale:true,inventoryItem:{unitCost:{amount:'20'}}});
const P={'led-wasserwellen-projektionsleuchte-677504':[V(1,'CJ-CJYD1AZ')],verkauft:[V(2,'CJ-2609060811021611800')],besucht:[V(3,'CJ-CJWEG1')],fremd:[V(4,'FGA1')],entwurf:[V(5,'CJ-CJENTWURF1')]};
globalThis.fetch=async(u,o={})=>{u=String(u);const b=o.body?JSON.parse(o.body):null;L.push([u.replace(/^https:\\/\\/[^/]+/,''),b?.variables??null]);writeFileSync(${JSON.stringify(log)},JSON.stringify(L));
 if(u.includes('/oauth/'))return j(O.ohneZugang?{}:{access_token:'t'},O.ohneZugang?400:200);if(u.includes('getAccessToken'))return j({code:200,result:true,data:{accessToken:'c',accessTokenExpiryDate:'2099-01-01T00:00:00+08:00'}});
 if(u.includes('/graphql.json')){const q=b.query;if(q.includes('orders('))return j({data:{orders:{pageInfo:{hasNextPage:!b.variables.a,endCursor:'E'},nodes:[{lineItems:{nodes:[{product:{handle:b.variables.a?'fremd':'verkauft'}},{product:{handle:'entwurf'}},{product:null}]}}]}}});
  if(q.includes('shopifyqlQuery'))return j({data:{shopifyqlQuery:{tableData:{rows:[{landing_page_path:'/products/besucht?variant=1',sessions:'5'},{landing_page_path:'/products/%E0%A4%A',sessions:'1'}]},parseErrors:[]}}});
  if(q.includes('metafieldsSet'))return j({data:{metafieldsSet:{metafields:[],userErrors:O.metaFehler?[{message:'nein'}]:[]}}});if(q.includes('metafield('))return j({data:{shop:{id:'gid://shopify/Shop/1',metafield:O.alt?{value:JSON.stringify(O.alt)}:null}}});
  const d={};for(const m of q.matchAll(/(p\\d+):productByHandle\\(handle:"([^"]+)"\\)/g))d[m[1]]=P[m[2]]?{handle:m[2],status:m[2]==='entwurf'?'DRAFT':'ACTIVE',variants:{nodes:P[m[2]]}}:null;return j({data:d})}
 if(!O.quote&&u.includes('getInventoryByPid')){if(O.kaputt)return j({},500);return j({success:true,code:200,message:'',data:{variantInventories:[{vid:'v1',inventory:[{totalInventory:0}]},{vid:'v2',inventory:[{totalInventory:9}]}]}})}
 if(O.quote&&/product\\/(query|stock)/.test(u))return j({code:429,result:false,message:'Insufficient API points'},429);
 if(u.includes('CJWEG1'))return j({code:1602002,result:false,message:'removed',data:null});if(u.includes('pid=2609'))return j({code:200,result:true,data:{pid:'2609',status:'3',variants:[{vid:'v2',variantSku:'S2',variantSellPrice:12}]}});
 return j({code:200,result:true,data:{pid:'P1',status:'3',variants:[{vid:'v1',variantSku:'CJYD1AZ',variantSellPrice:5}]}})};`);
const lauf = (fall = {}, env = {}) => { rmSync(log, { force: true }); const r = spawnSync(process.execPath, ['--import', join(ordner, 'netz.mjs'), fileURLToPath(new URL('./cj_wache.mjs', import.meta.url))], { encoding: 'utf8', timeout: 30000, env: { PATH: process.env.PATH, SHOPIFY_SHOP: 'test.myshopify.com', SHOPIFY_CLIENT_ID: 'a', SHOPIFY_CLIENT_SECRET: 'b', CJ_EMAIL: 'x@example.com', CJ_API_KEY: 'k', CJ_PAUSE_MS: '0', CJ_BACKOFF_MS: '0', CJ_TOKEN_CACHE: join(ordner, 'tok-' + Math.random() + '.json'), FALL: JSON.stringify(fall), ...env } }); let l = []; try { l = JSON.parse(readFileSync(log, 'utf8')); } catch { /* nichts */ } return { ...r, l, feld: l.filter((x) => x[1]?.m).map((x) => x[1].m[0]) }; };
const a = lauf(); ist('Lauf grün', [a.status, a.stderr], [0, '']); const stand = JSON.parse(a.feld[0]?.value ?? '{}');
ist('Metafeld', [a.feld.length, a.feld[0]?.namespace, a.feld[0]?.key, a.feld[0]?.type, a.feld[0]?.ownerId], [1, 'luxestyle', 'cj_wache', 'json', 'gid://shopify/Shop/1']);
ist('Befunde', stand.befunde?.map((b) => [b.handle, b.warum, b.befunde.map((x) => x.art)]), [['led-wasserwellen-projektionsleuchte-677504', ['beworben'], ['ausverkauft']], ['besucht', ['besucht'], ['weg']]]);
ist('fremde Ware nicht bei CJ gefragt', [stand.geprueft, a.l.some((x) => x[0].includes('FGA1'))], [3, false]); ist('Protokoll ohne Einkaufspreis', /ausverkauft \(1 von 1\)/.test(a.stdout) && !/USD|EK|12|\b5\b/.test(a.stdout), true);
ist('Entwurf wird nicht geprüft', a.l.some((x) => x[0].includes('CJENTWURF1')), false); ist('zweite Bestellseite gelesen', a.l.filter((x) => x[1]?.a === 'E').length, 1);
const t = lauf({ alt: { v: 1, produkte: { verkauft: { p: { 10: '2' } } } } }); ist('teurer gegen alten Stand', JSON.parse(t.feld[0].value).befunde.find((b) => b.handle === 'verkauft')?.befunde[0].art, 'teurer');
const tr = lauf({}, { TROCKEN: '1' }); ist('Trockenlauf schreibt nicht', [tr.status, tr.feld.length], [0, 0]);
ist('kein Shop-Zugang ist rot', lauf({ ohneZugang: 1 }).status, 1); ist('Metafeld abgelehnt ist rot', lauf({ metaFehler: 1 }).status, 1);
const k = lauf({ kaputt: 1 }); if (!k.feld[0]) console.log('kaputt:', k.status, k.stderr.slice(0, 300)); ist('Lager nicht lesbar: rot, aber Stand gerettet', [k.status, JSON.parse(k.feld[0]?.value ?? '{"nichtLesbar":[]}').nichtLesbar.length], [1, 2]);
const q = lauf({ quote: 1, alt: { v: 1, produkte: { verkauft: { p: { 10: '2' } } } } }), qs = JSON.parse(q.feld[0]?.value ?? '{}'); ist('Tagespunkte leer: eine Frage, Preisbasis bleibt, rot', [q.status, qs.nichtLesbar?.length, qs.produkte?.verkauft, q.l.filter((x) => /product\/query/.test(x[0])).length], [1, 3, { p: { 10: '2' } }, 1]);
rmSync(ordner, { recursive: true, force: true });
console.log(`${gut} gut, ${schlecht} Fehler`); process.exit(schlecht ? 1 : 0);
