// Tatsächlichen Audit-Inlineclient mit erfundenen Katalogantworten ausführen.
// Optional: node functions/_audit_checkout.test.mjs /privat/audit-vorher.html
// Keine Checkout-Klicks, Zahlungen, Anbieter- oder echten Netzaufrufe.
import fs from 'node:fs';
import vm from 'node:vm';
import { setImmediate as weiter } from 'node:timers/promises';

const html = fs.readFileSync(process.argv[2] || new URL('../ki-sichtbarkeit-audit.html', import.meta.url), 'utf8');
const scripts = [...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)];
const source = scripts.find(m => m[1].includes('AUDIT_BUY_URL') && m[1].includes('buybtn'))?.[1];
const anchor = html.match(/<a\b[^>]*\bid="buybtn"[^>]*>([\s\S]*?)<\/a>/i);
const note = html.match(/<p\b[^>]*\bid="bestellhinweis"[^>]*>([\s\S]*?)<\/p>/i);
if (!source || !anchor || !note) throw new Error('Auditclient oder bestehender Anfrageknopf fehlt.');
const text = s => s.replace(/<[^>]*>/g, '').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const initialHref = text(anchor[0].match(/\bhref="([^"]*)"/i)[1]);
const initialText = text(anchor[1]), initialNote = text(note[1]);
const base = 'https://demo.invalid/ki-sichtbarkeit-audit.html';
const own = { slug: 'ki-sichtbarkeit-audit', buy: 'https://demo.invalid/audit-workbook', price: '29 €' };
const produkt = scripts.find(m => m[0].includes('id="workbook-produkt"'))?.[1];
const boxPreis = html.match(/<div class="price">([^<]+)<small>/)?.[1];
let ok = 0, fehler = 0;
function pruefe(wert, name) {
  if (wert) ok++;
  else { fehler++; console.error('FEHLER: ' + name); }
}

async function lauf(katalog, { zentral = '', ohneConfig = false, status = 200, netzfehler = false, jsonfehler = false, antwort,
                               controller = AbortController, config = {}, angebot = produkt, sichtbar = boxPreis } = {}) {
  const b = { target: '', rel: '', textContent: initialText, _href: new URL(initialHref, base).href,
    setAttribute(name, value) { this[name] = String(value); },
    removeAttribute(name) { this[name] = ''; } };
  // Wie beim echten HTMLAnchorElement werden auch falsche Werte in URLs umgewandelt.
  Object.defineProperty(b, 'href', {
    get() { return this._href; },
    set(value) {
      try { this._href = new URL(String(value), base).href; }
      catch { this._href = String(value); } // Der Browser wirft beim href-Setzen nicht.
    },
  });
  const hint = { textContent: initialNote }, calls = [];
  const window = ohneConfig ? {} : { ABAN_CHECKOUT: { ...config, AUDIT_BUY_URL: zentral } };
  const zeit = new Map(), hilfe = { hidden: true }, bestellung = { hidden: false }, meldung = {};
  const knopf = { setAttribute: b.setAttribute, addEventListener(name, fn) { this[name] = fn; } };
  hilfe.contains = el => el === knopf;
  const elemente = { buybtn:b, bestellhinweis:hint, kaufhilfe:hilfe, bestellung, erneut:knopf, pruefstatus:meldung,
    'workbook-produkt': angebot ? {textContent:angebot} : null };
  const document = { getElementById: id => elemente[id],
    querySelector: sel => sel === '.buybox .price' && sichtbar ? {firstChild:{nodeValue:sichtbar}} : null };
  b.focus = () => { document.activeElement = b; };
  vm.runInNewContext(source, { window, URL, document, AbortController: controller,
    setTimeout(fn, ms) { zeit.set(fn, ms); return fn; }, clearTimeout(fn) { zeit.delete(fn); },
    fetch: async (url, options) => {
      calls.push({ url, options });
      if (url !== '/data/shop-products.json') throw new Error('Nur die lokale Demo-Katalogantwort ist erlaubt.');
      if (antwort) return antwort(calls.length);
      if (netzfehler) throw new Error('Synthetischer Netzfehler');
      return { ok: status >= 200 && status < 300, status, json: async () => {
        if (jsonfehler) throw new Error('Synthetischer JSON-Fehler');
        return katalog;
      } };
    },
  });
  for (let i = 0; i < 4; i++) await weiter();
  return { b, hint, calls, zeit, hilfe, bestellung, meldung, knopf, document };
}

function anfrage(h, name) {
  pruefe(h.b.href === new URL(initialHref, base).href, name + ': bestehendes Anfrageziel erhalten');
  pruefe(h.b.textContent === initialText, name + ': Anfragetext erhalten');
  pruefe(h.hint.textContent === initialNote, name + ': Zahlungs-/Lieferhinweis nicht unbewiesen geändert');
  pruefe(h.b.target === '' && h.b.rel === '', name + ': keine Checkout-Fensterattribute gesetzt');
  pruefe(h.calls.length <= 1, name + ': kein automatischer Wiederholungsaufruf');
}
function checkout(h, url, name, preis = null) {
  pruefe(h.b.href === new URL(url).href, name + ': genau das bestätigte Kaufziel');
  pruefe(h.b.target === '_blank' && h.b.rel === 'noopener', name + ': vorhandene Fensterattribute');
  pruefe(h.b.textContent === (preis ? 'Workbook holen — ' + preis : 'Zum Workbook-Checkout'), name + ': passender Knopftext');
  pruefe(/Checkout für das Audit-Workbook/.test(h.hint.textContent), name + ': bestehender produktspezifischer Checkout-Hinweis');
}

{
  const h = await lauf([own]);
  checkout(h, own.buy, 'Eindeutiger Katalogeintrag', own.price);
  pruefe(h.calls.length === 1 && h.calls[0].url === '/data/shop-products.json' && h.calls[0].options.cache === 'no-cache', 'Bestehenden einzelnen Katalogabruf erhalten');
}
{
  const h = await lauf([null, 7, 'unbekannte Zeile', [], { slug: 'anderes-produkt', buy: 'https://demo.invalid/anderes' }, own]);
  checkout(h, own.buy, 'Unbrauchbare fremde Zeilen stören eindeutigen eigenen Eintrag nicht', own.price);
}
{
  const h = await lauf([own], { ohneConfig: true });
  checkout(h, own.buy, 'Fehlendes zentrales Configobjekt erlaubt vorhandenen Katalog', own.price);
}
for (const zentral of ['https://demo.invalid/zentral-audit?quelle=demo#kauf', ' https://demo.invalid/zentral-audit ']) {
  const h = await lauf([{ ...own, buy: 'https://demo.invalid/anderer-kataloglink' }], { zentral });
  checkout(h, zentral.trim(), 'Gültiger zentraler Link hat Vorrang');
  pruefe(h.calls.length === 0, 'Gültige zentrale Zuordnung braucht keinen Katalogabruf');
}

for (const [name, katalog] of [
  ['Leerer Katalog', []],
  ['Gesperrt mit altem Link', [{ ...own, available:false }]],
  ['Freigabe unklar', [{ ...own, available:null }]],
  ['Freigabe als Text', [{ ...own, available:'true' }]],
  ['Kein eigenes Produkt', [{ slug: 'anderes-produkt', buy: own.buy }]],
  ['Andere Schreibweise des Slugs', [{ ...own, slug: 'KI-Sichtbarkeit-Audit' }]],
  ['Slug nur als Teilstring', [{ ...own, slug: 'ki-sichtbarkeit-audit-demo' }]],
  ['Falsches Listenformat', { products: [own] }],
  ['Objekt statt Liste', { ...own }],
  ['Null statt Liste', null],
  ['Text statt Liste', 'keine Liste'],
  ['Boolescher Katalog', true],
  ['Zahl statt Katalog', 12],
  ['Fehlender Katalog', undefined],
]) anfrage(await lauf(katalog), name);

for (const [name, second] of [
  ['Widersprüchliches Kaufziel', { ...own, buy: 'https://demo.invalid/anderes-produkt', price: '19 €' }],
  ['Identische doppelte Zeile', { ...own }],
  ['Zweite Zeile ohne Kaufziel', { slug: own.slug, buy: '' }],
  ['Zweite Zeile mit falschem Kaufzieltyp', { slug: own.slug, buy: { url: own.buy } }],
]) {
  for (const katalog of [[own, second], [second, own]]) anfrage(await lauf(katalog), name + ': beide Reihenfolgen');
}

const badTargets = [null, undefined, false, true, 123, {}, [], [own.buy],
  '', '   ', '/anderes-produkt', 'anderes-produkt', '?kauf=1', '#kaufen', '//demo.invalid/anderes-produkt',
  'http://demo.invalid/anderes-produkt', 'mailto:anderes@example.invalid', 'javascript:alert(1)',
  'data:text/plain,nur-demo', 'https://', 'https://demo-user:demo-pass@demo.invalid/audit',
  'https://demo-user@demo.invalid/audit',
  // new URL ohne Basis kann diese Kurzformen akzeptieren. Beim anschliessenden
  // href-Setzen würden sie gegen die aktuelle HTTPS-Seite aufgelöst.
  'https:relative', 'https:/relative', 'HTTPS:relative', 'HTTPS:/relative',
  ' https:relative ', ' https:/relative ', ' \tHTTPS:relative\r\n', ' \tHTTPS:/relative\r\n'];
for (const buy of badTargets) {
  anfrage(await lauf([{ ...own, buy }]), 'Ungültiges Katalogkaufziel ' + JSON.stringify(buy));
  anfrage(await lauf([], { zentral: buy }), 'Ungültiger zentraler Link ' + JSON.stringify(buy));
}

for (const price of [undefined, null, '', '   ', 29, true, {}, ['29 €']]) {
  checkout(await lauf([{ ...own, price }]), own.buy, 'Optionaler ungültiger Preis bleibt ohne erfundene Preisbeschriftung');
}
for (const buy of ['https://demo.invalid/audit?plan=workbook#zahlung', 'https://demo.invalid:8443/audit']) {
  checkout(await lauf([{ ...own, buy }]), buy, 'Absolute HTTPS-URLs bleiben zulässig', own.price);
}
// Vollständige HTTPS-Ziele dürfen weiterhin in beiden bestehenden Quellen
// funktionieren, auch wenn der Browser Host, Port oder Unicode normalisiert.
for (const [name, buy] of [
  ['Vollständiges HTTPS-Ziel', 'https://demo.invalid/audit?plan=workbook#zahlung'],
  ['Normalisiertes HTTPS-Ziel', ' HTTPS://DEMO.invalid:443/a/../audit?plan=workbook#zahlung '],
  ['HTTPS-Ziel mit Unicode', 'https://bücher.example.invalid/prüfen?für=ä#Übersicht'],
]) {
  const katalog = await lauf([{ ...own, buy }]);
  checkout(katalog, buy.trim(), name + ' aus dem Katalog', own.price);
  pruefe(katalog.calls.length === 1, name + ': einzelner bestehender Katalogabruf');
  const zentral = await lauf([{ ...own, buy: 'https://demo.invalid/anderer-kataloglink' }], { zentral: buy });
  checkout(zentral, buy.trim(), name + ' aus der zentralen Config');
  pruefe(zentral.calls.length === 0, name + ': zentrale Config behält Vorrang');
}
pruefe(!!produkt && !produkt.includes('schema.org/InStock'), 'Keine unbestätigte Lagerzusage');
for (const price of ['CHF 29', '29 CHF', '€19', '29,01 €', '€29.99', '$29', '29', 'ab 29 €', '29 €/Monat']) {
  anfrage(await lauf([{ ...own, price }]), 'Abweichende oder unklare Konditionen ' + price);
}
for (const price of ['€29', 'EUR 29.00', '29,00 €', '29 €']) {
  checkout(await lauf([{ ...own, price }]), own.buy, 'Betrag und Währung stimmen überein', price);
}
for (const angebot of [null, 'kein JSON', '{}', '{"offers":{"price":29,"priceCurrency":"CHF"}}']) {
  anfrage(await lauf([own], {angebot}), 'Seitenpreis nicht bestätigt');
}
for (const sichtbar of [null, '29 CHF', '19 €']) {
  anfrage(await lauf([own], {sichtbar}), 'Abweichende Kaufbox bei Kataloglink');
  anfrage(await lauf([], {sichtbar, zentral:own.buy}), 'Abweichende Kaufbox bei zentralem Link');
}
anfrage(await lauf([{...own, price:'CHF 29'}], {angebot:'{"offers":{"price":"29","priceCurrency":"CHF"}}'}),
  'Katalog und Suchdaten in CHF reichen bei sichtbarem Europreis nicht');
for (const [buy, fremd] of [
  [own.buy, own.buy], [own.buy, ' HTTPS://DEMO.invalid:443/a/../audit-workbook '],
  ['https://buy.stripe.com/Demo1?utm_source=test', 'https://buy.stripe.com/Demo1#info'],
  ['https://buy.stripe.com/Demo1', 'https://buy.stripe.com/Demo1/?utm_source=test'],
]) {
  const zeile = {...own, buy}, andere = {slug:'anderes', buy:fremd};
  for (const liste of [[zeile, andere], [andere, zeile]]) {
    anfrage(await lauf(liste), 'Gleiches Kaufziel in zwei Produkten');
  }
  for (const config of [{MONITOR_ABO_URL:fremd}, {PAKET_BUY_URL:fremd}]) {
    anfrage(await lauf([zeile], {config}), 'Katalogziel schon anderweitig zugeordnet');
    const h = await lauf([], {config, zentral:buy});
    anfrage(h, 'Zentrales Ziel schon anderweitig zugeordnet');
    pruefe(h.calls.length === 0, 'Widerspruch in der Konfiguration nicht übergehen');
  }
}
checkout(await lauf([own], {config:{MONITOR_ABO_URL:own.buy+'-abo'}}), own.buy, 'Anderes Abo stört nicht', own.price);
for (const status of [401, 403, 404, 429, 500]) anfrage(await lauf([own], { status }), 'HTTP' + status);
anfrage(await lauf([own], { netzfehler: true }), 'Netzfehler');
anfrage(await lauf([own], { jsonfehler: true }), 'JSON-Fehler');

pruefe(/<div id="kaufhilfe" hidden>[^]*?href="\/shop#kit-ki-sichtbarkeit-audit"[^]*?<button [^>]*id="erneut"[^>]*>[^]*?<\/div>/.test(html),
  'Zunächst verborgene Hilfe mit passender Shopkarte und manueller Wiederholung');
for (const optionen of [{netzfehler:true}, {jsonfehler:true}, {status:503}]) {
  const h = await lauf([own], optionen);
  pruefe(!h.hilfe.hidden && !h.bestellung.hidden && h.meldung.textContent && !h.zeit.size,
    'Bei technischer Störung sind Shop, Anfrage und Wiederholung erreichbar');
}
for (const status of [401, 403, 404, 429]) {
  const h = await lauf([own], {status});
  pruefe(h.hilfe.hidden && !h.bestellung.hidden && !h.zeit.size, 'Keine Ausweichroute bei HTTP ' + status);
}
for (const katalog of [[], [own, own], [{...own, price:'€19'}], [own, {...own, slug:'fremd'}]]) {
  const h = await lauf(katalog);
  pruefe(h.hilfe.hidden && !h.bestellung.hidden && !h.zeit.size, 'Keine Ausweichroute bei unklarer Zuordnung');
}
// Auch ohne Abbruchsignal gilt die Frist bis zum Lesen des Antworttexts.
for (const controller of [null, class { constructor() { throw new Error('Kein Abbruchsignal'); } }]) {
  const direkt = await lauf([own], {controller});
  checkout(direkt, own.buy, 'Browser ohne Abbruchsignal', own.price);
  let spaet;
  const h = await lauf([], { controller, antwort: nr => nr === 1
    ? {ok:true, json:() => new Promise(resolve => { spaet = resolve; })}
    : {ok:true, json:async () => [own]} });
  const [[timeout, ms] = []] = h.zeit;
  pruefe(ms === 8000 && h.calls.length === 1 && !h.calls[0].options.signal,
    'Zeitgrenze auch ohne Abbruchsignal');
  if (!timeout) continue;
  timeout();
  await weiter();
  pruefe(!h.hilfe.hidden && !h.bestellung.hidden && !h.zeit.size, 'Hilfe nach Zeitablauf ohne Signal');
  h.knopf.click();
  h.knopf.click();
  await weiter();
  spaet([{...own, buy:'https://demo.invalid/alt'}]);
  await weiter();
  pruefe(h.calls.length === 2 && !h.zeit.size && h.hilfe.hidden, 'Genau eine manuelle Wiederholung ohne Signal');
  checkout(h, own.buy, 'Verspätete Antwort ohne Signal verworfen', own.price);
}

for (const [name, neu] of [['Erholung', [own]], ['Preiswechsel', [{...own, price:'€19'}]],
                           ['Doppelte Zuordnung', [own, own]], ['Drosselung', null]]) {
  let spaet;
  const h = await lauf([], { antwort: nr => nr === 1
    ? {ok:true, json:() => new Promise(resolve => { spaet = resolve; })}
    : neu ? {ok:true, json:async () => neu} : {ok:false, status:429} });
  const [[timeout, ms] = []] = h.zeit;
  pruefe(h.zeit.size === 1 && ms === 8000 && h.bestellung.hidden && h.hilfe.hidden,
    name + ': begrenzte Wartezeit auch beim Lesen des Antworttexts');
  pruefe(typeof h.knopf.click === 'function', name + ': Wiederholung ist bedienbar');
  if (!timeout || !h.knopf.click) continue;
  timeout();
  await weiter();
  anfrage(h, name + ': Zeit abgelaufen');
  pruefe(h.calls[0].options.signal.aborted && !h.hilfe.hidden && !h.bestellung.hidden, name + ': Abbruch und Hilfe');
  h.document.activeElement = h.knopf;
  h.knopf.click();
  h.knopf.click();
  await weiter();
  pruefe(h.calls.length === 2 && !h.calls[1].options.signal.aborted && h.calls[1].options.cache === 'no-cache',
    name + ': Doppelklick startet genau einen neuen Abruf');
  pruefe(!h.zeit.size && h.hilfe.hidden && !h.bestellung.hidden && h.document.activeElement === h.b,
    name + ': Fokus folgt dem Ergebnis und Zeitlimit ist aufgehoben');
  spaet([{...own, buy:'https://demo.invalid/veraltet'}]);
  await weiter();
  if (neu?.length === 1 && neu[0] === own) checkout(h, own.buy, name, own.price);
  else pruefe(h.b.href === initialHref && h.hint.textContent === initialNote, name + ': alte Antwort ersetzt die Anfrage nicht');
}

console.log(`${ok} ok, ${fehler} Fehler`);
process.exitCode = fehler ? 1 : 0;
