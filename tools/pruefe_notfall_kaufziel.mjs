// Das echte Seitenskript mit erfundenen Katalogantworten prüfen, ohne Netz oder Mailprogramm.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import vm from 'node:vm';

const datei = process.argv[2] ? pathToFileURL(process.argv[2]) : new URL('../notfall-ordner.html', import.meta.url);
const html = readFileSync(datei, 'utf8');
const skripte = [...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)].map(m => m[1]);
const code = skripte.find(s => s.includes('ABAN_CHECKOUT.NOTFALL_BUY_URL'));
const produkt = skripte.find(s => s.includes('"@type": "Product"'));
const preis = html.match(/<div class="price">([^<]+)<small>/)[1];
const [, href, text] = html.match(/id="buybtn" href="(mailto:[^"]+)">([^<]+)<\/a>/);
const mail = href.replaceAll('&amp;', '&');
const link = 'https://buy.stripe.com/Beispiel19';
const artikel = {slug:'notfall-ordner', title:'Der Notfall-Ordner', price:'€19', buy:link};
let anzahl = 0;

async function pruefen(name, {ziel=link, liste=[artikel], config={}, status=200, fehler=false,
                             sichtbar=preis, daten=produkt, erlaubt=false, abrufe, redirected=false} = {}) {
  const knopf = {href:mail, textContent:text};
  const elemente = {buybtn:knopf, bestellhinweis:{}, direktkauf:{hidden:true},
    checkout:{}, 'ordner-produkt':{textContent:daten}};
  const document = {
    getElementById:id=>html.includes('id="' + id + '"') ? elemente[id] : null,
    querySelector:s=>s === '.buybox .price' ? {firstChild:{nodeValue:sichtbar}} : null
  };
  const window = {ABAN_CHECKOUT:{NOTFALL_BUY_URL:ziel, ...config}};
  const aufrufe = [];
  const fetch = async url => {
    aufrufe.push(url);
    if (fehler) throw Error('offline');
    return {ok:status === 200, status, redirected, json:async()=>liste};
  };
  await vm.runInNewContext(code, {window, document, URL, fetch, AbortSignal});
  assert.equal(knopf.href, mail, name + ' – Anfrageziel');
  assert.equal(knopf.textContent, 'Per E-Mail anfragen', name + ' – Anfragetext');
  assert.equal(elemente.direktkauf.hidden, !erlaubt, name);
  assert.equal(elemente.checkout.href, erlaubt ? ziel : undefined, name);
  assert.ok(aufrufe.length <= 1 && aufrufe.every(u=>u === '/data/shop-products.json'), name);
  if (abrufe !== undefined) assert.equal(aufrufe.length, abrufe, name);
  anzahl++;
}

await pruefen('Kein eigener Eintrag', {liste:[]});
for (const ziel of ['', ' ', {}, '/shop', '#', 'http://buy.stripe.com/Test', link+'?a', link+'/', link+'\n']) {
  await pruefen('Unbrauchbare Konfiguration', {ziel, abrufe:0});
}
await pruefen('Eindeutig', {erlaubt:true, abrufe:1});
for (const p of [{slug:'emergency-binder'}, {buy:''}, {buy:link+'2'}, {price:'CHF 19'}, {price:'€29'}, {price:19}]) {
  await pruefen('Fremdes Angebot oder falscher Preis', {liste:[{...artikel,...p}]});
}
await pruefen('Doppelte Kennung', {liste:[artikel, artikel]});
for (const title of [undefined, '', '   ', 19]) await pruefen('Fehlender Titel', {liste:[{...artikel,title}]});
await pruefen('Weiterleitung', {redirected:true});
await pruefen('Falscher sichtbarer Preis', {sichtbar:'29 €'});
await pruefen('Unlesbare Suchdaten', {daten:'{'});
await pruefen('Falsche Währung', {daten:produkt.replace('"EUR"', '"CHF"')});
for (const url of [link, link+'?ref=demo', link+'/#kaufen', link.replace('.com/', '.com:443/')]) {
  await pruefen('Bereits vom Abo belegt', {config:{MONITOR_ABO_URL:url}, abrufe:0});
  await pruefen('Fremde Shopkarte', {liste:[artikel, {slug:'anderes', buy:url}]});
}
for (const liste of [null, {}, [null, artikel]]) await pruefen('Defekter Katalog', {liste});
for (const status of [404,429,503]) await pruefen('HTTP ' + status, {status, abrufe:1});
await pruefen('Offline', {fehler:true, abrufe:1});
await pruefen('Wieder erreichbar', {erlaubt:true});

// Auch die gemeinsam auszuliefernden Dateien prüfen. Ein gesetzter Link muss nutzbar sein.
const seite = {};
vm.runInNewContext(readFileSync(new URL('js/checkout-config.js', datei), 'utf8'), {window:seite});
const config = seite.ABAN_CHECKOUT;
const ziel = config.NOTFALL_BUY_URL;
assert.equal(typeof ziel, 'string');
const liste = JSON.parse(readFileSync(new URL('data/shop-products.json', datei), 'utf8'));
await pruefen('Tatsächliche Shopzuordnung', {ziel, liste, config, erlaubt:!!ziel, abrufe:ziel ? 1 : 0});

const anfrage = new URL(mail);
assert.equal(anfrage.pathname, 'hallo@abannews.com');
assert.equal(anfrage.searchParams.get('subject'), 'Der Notfall-Ordner');
assert.equal(html.match(/id="empfaenger">([^<]+)</)[1], anfrage.pathname);
assert.equal(html.match(/<textarea id="anfragetext"[^>]*>([^<]+)</)[1], anfrage.searchParams.get('body'));
const kopiercode = skripte.find(s => s.includes('navigator.clipboard.writeText'));
for (const id of ['empfaenger','anfragetext']) {
  assert.ok(html.includes('data-kopie="' + id + '" hidden'));
  const inhalt = id === 'empfaenger' ? anfrage.pathname : anfrage.searchParams.get('body');
  let kopie, markiert, klick;
  const feld = id === 'empfaenger' ? {id, textContent:inhalt} : {id, value:inhalt, select(){markiert=this;}};
  const status = {};
  const knopf = {hidden:true, dataset:{kopie:id}, addEventListener(art,aktion){if (art==='click') klick=aktion;}};
  const document = {
    querySelectorAll:s=>s === '[data-kopie]' ? [knopf] : [],
    getElementById:k=>k === id ? feld : k === 'kopierstatus' ? status : null
  };
  const window = {getSelection:()=>({selectAllChildren:el=>{markiert=el;}})};
  const navigator = {clipboard:{writeText:async wert=>{kopie=wert;}}};
  vm.runInNewContext(kopiercode, {window, document, navigator});
  assert.equal(knopf.hidden, false);
  assert.equal(kopie, undefined);
  await klick();
  assert.equal(kopie, inhalt);
  navigator.clipboard.writeText = async()=>{throw Error('gesperrt');};
  await klick();
  assert.equal(markiert, feld);
  assert.match(status.textContent, /von Hand/);
}
assert.match(html, /id="direktkauf" hidden><a class="btn" id="checkout">/);
assert.equal(JSON.parse(produkt).offers.availability, undefined);
console.log(anzahl + ' Kaufzielprüfungen für den Notfall-Ordner bestanden.');
