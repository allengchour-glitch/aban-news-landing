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
                             anzahlProdukte=1, anzahlPreise=1,
                             sichtbar=preis, daten=produkt, erlaubt=false, abrufe, redirected=false} = {}) {
  const knopf = {href:mail, textContent:text};
  const elemente = {buybtn:knopf, bestellhinweis:{}, direktkauf:{hidden:true},
    checkout:{}, 'ordner-produkt':{textContent:daten}};
  const document = {
    getElementById:id=>html.includes('id="' + id + '"') ? elemente[id] : null,
    querySelectorAll:s=>s === '#ordner-produkt' ? Array(anzahlProdukte).fill(elemente['ordner-produkt']) :
      s === '.buybox .price' ? Array(anzahlPreise).fill({firstChild:{nodeValue:sichtbar}}) : []
  };
  const window = {ABAN_CHECKOUT:{...config, NOTFALL_BUY_URL:ziel}};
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
for (const p of [{bundle:true}, {available:false}, {available:null}, {available:'true'}]) {
  await pruefen('Keine freigegebene Einzelausgabe', {liste:[{...artikel,...p}]});
}
for (const n of [0,2]) {
  await pruefen('Produkt nicht eindeutig', {anzahlProdukte:n, abrufe:0});
  await pruefen('Preis nicht eindeutig', {anzahlPreise:n, abrufe:0});
}
for (const typ of ['Product', 'Offer']) {
  await pruefen('Falscher Typ ' + typ, {daten:produkt.replace('"' + typ + '"', '"Thing"'), abrufe:0});
}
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
const karte = liste.find(p => p.slug === 'notfall-ordner' && p.buy);
if (karte && !ziel) {
  await pruefen('Shopkarte vor der Freischaltung', {ziel:karte.buy, liste, config, erlaubt:true, abrufe:1});
}

async function pruefeAnfrage(html, mail, betreff, manuell) {
  const anfrage = new URL(mail);
  assert.equal(anfrage.pathname, 'hallo@abannews.com');
  assert.equal(anfrage.searchParams.get('subject'), betreff);
  assert.equal(html.match(/id="empfaenger">([^<]+)</)[1], anfrage.pathname);
  assert.equal(html.match(/<textarea id="anfragetext"[^>]*>([^<]+)</)[1], anfrage.searchParams.get('body'));
  const skripte = [...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)].map(m => m[1]);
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
    assert.match(status.textContent, manuell);
  }
}

await pruefeAnfrage(html, mail, 'Der Notfall-Ordner', /von Hand/);
assert.match(html, /id="direktkauf" hidden><a class="btn" id="checkout">/);
assert.equal(JSON.parse(produkt).offers.availability, undefined);

// Die englische Ausgabe hat eine eigene Datei und einen eigenen Zahlungsweg.
const en = readFileSync(new URL('emergency-binder.html', datei), 'utf8');
const [, enMail] = en.match(/id="buybtn" href="(mailto:[^"]+)">Ask by email<\/a>/);
await pruefeAnfrage(en, enMail.replaceAll('&amp;', '&'), 'The Emergency Binder', /manually/);
assert.doesNotMatch(en, /Instant download|Payment via Lemon Squeezy/i);
assert.match(en, /href="\/downloads\/emergency-binder-preview\.pdf" download/);
const [, freigabe] = en.match(/id="direct" hidden><a class="btn" id="checkout" data-checkout-id="([^"]*)">/);
const [, enPreis] = en.match(/<div class="price">([^<]+)<small>/);
const enCode = [...en.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)].find(m=>m[1].includes('NOTFALL_EN_BUY_URL'))[1];
const testId = '11111111-2222-4333-8444-555555555555';
const testLink = 'https://abannews.lemonsqueezy.com/checkout/buy/' + testId;

function pruefeEnglisch(kennung, config, erlaubt=false, preis=enPreis) {
  const direct = {hidden:true};
  const checkout = {dataset:{checkoutId:kennung}};
  const document = {
    getElementById:id=>({direct,checkout})[id],
    querySelector:s=>s === '.buybox .price' ? {firstChild:{nodeValue:preis}} : null
  };
  vm.runInNewContext(enCode, {window:{ABAN_CHECKOUT:config}, document, URL});
  assert.equal(direct.hidden, !erlaubt);
  assert.equal(checkout.href, erlaubt ? config.NOTFALL_EN_BUY_URL : undefined);
  anzahl++;
}

const testKauf = {NOTFALL_EN_BUY_URL:testLink};
pruefeEnglisch(testId, undefined);
pruefeEnglisch('', testKauf);
pruefeEnglisch(testId, testKauf, true);
pruefeEnglisch(testId, testKauf, false, '€29');
for (const url of ['', '#', link, testLink+'?demo', testLink.replace('1111','2222'), testLink.replace('abannews.', 'andere.')]) {
  pruefeEnglisch(testId, {NOTFALL_EN_BUY_URL:url});
}
for (const url of [testLink, testLink+'?ref=demo', testLink+'/#kauf']) {
  pruefeEnglisch(testId, {...testKauf, MONITOR_ABO_URL:url});
}
assert.equal(typeof config.NOTFALL_EN_BUY_URL, 'string');
pruefeEnglisch(freigabe, config, !!config.NOTFALL_EN_BUY_URL);
console.log(anzahl + ' Kaufzielprüfungen für den Notfall-Ordner bestanden.');
