// Originalclient mit erfundenem DOM/Katalog ausführen; keine Netz- oder Anbieteraufrufe.
import fs from 'node:fs';
import vm from 'node:vm';
import { setImmediate as weiter } from 'node:timers/promises';

const quelle = fs.readFileSync(process.argv[2] || new URL('../js/kit-preis.js', import.meta.url), 'utf8');
let anzahl = 0, fehler = 0;
function pruefe(wert, text) {
  anzahl++;
  if (!wert) { fehler++; console.error('FEHLER: ' + text); }
}

function bedienung() {
  const aktiv = new Map();
  return {
    addEventListener(typ, fn) { aktiv.set(typ, fn); },
    removeEventListener(typ, fn) { if (aktiv.get(typ) === fn) aktiv.delete(typ); },
    druecken(typ, daten = {}) { aktiv.get(typ)?.({ currentTarget: this, ...daten }); },
    matches(s) { return s === ':active' && !!this.aktiv; },
    abgemeldet() { return aktiv.size === 0; },
  };
}

function kasten(slug = 'demo', mitKnopf = true) {
  let href = 'https://example.invalid/alter-checkout';
  const knopf = {
    ...bedienung(),
    target: '_blank', rel: 'noopener',
    textContent: 'Alter Titel — CHF 19',
    getAttribute(name) { return name === 'href' ? href : this[name] ?? null; },
    removeAttribute(name) { delete this[name]; },
  };
  // href liefert im Browser die gegen die aktuelle Seite aufgelöste URL.
  // Insbesondere https:relative kann dabei zu einem internen Pfad werden.
  Object.defineProperty(knopf, 'href', {
    get() {
      try { return new URL(href, 'https://example.invalid/ratgeber/seite.html').href; }
      catch { return href; }
    },
    set(wert) { href = String(wert); },
  });
  const attrs = { 'data-kit-slug': slug, 'aria-label': 'Alter Titel kaufen' };
  const zusage = { hidden:false };
  return {
    knopf, attrs, zusage,
    querySelectorAll(sel) { return sel === '[data-kit-zusage]' ? [zusage] : []; },
    getAttribute(name) { return attrs[name]; },
    setAttribute(name, wert) { attrs[name] = wert; },
    querySelector() { return mitKnopf ? knopf : null; },
  };
}

async function lauf(liste, { kaesten = [kasten()], ok = true, netzfehler = false, jsonfehler = false, ersatz, fokus, vorAntwort } = {}) {
  const aufrufe = [];
  vm.runInNewContext(quelle, {
    URL, window: { ABAN_SHOP: ersatz },
    document: { querySelectorAll: () => kaesten, activeElement: fokus },
    fetch: async (url, optionen) => {
      aufrufe.push({ url, optionen });
      vorAntwort?.();
      if (netzfehler) throw new Error('Nur synthetischer Netzfehler');
      return { ok, json: async () => {
        if (jsonfehler) throw new Error('Nur synthetischer JSON-Fehler');
        return liste;
      } };
    },
  });
  await weiter();
  return { kaesten, aufrufe };
}

function unveraendert(k, fall) {
  pruefe(k.knopf.href === 'https://example.invalid/alter-checkout', fall + ': Ziel erhalten');
  pruefe(k.knopf.textContent === 'Alter Titel — CHF 19', fall + ': Text erhalten');
  pruefe(k.knopf.target === '_blank', fall + ': Fensterziel erhalten');
  pruefe(k.attrs['aria-label'] === 'Alter Titel kaufen', fall + ': Beschriftung erhalten');
}

for (const slug of ['demo', 'demo & mehr/ä']) {
  const ziel = kasten(slug), fremd = kasten('andere-branche');
  const { aufrufe } = await lauf([{ slug, title: 'Neues Kit', price: 'CHF 14', buy: '' }], { kaesten: [ziel, fremd] });
  pruefe(ziel.knopf.getAttribute('href') === '/shop.html#kit-' + encodeURIComponent(slug), 'Leerziel: interner Produktanker');
  pruefe(!('target' in ziel.knopf) && !('rel' in ziel.knopf), 'Leerziel: kein neues Checkoutfenster');
  pruefe(ziel.knopf.textContent === 'Neues Kit im Shop ansehen', 'Leerziel: kein alter Kaufpreis');
  pruefe(ziel.attrs['aria-label'] === 'Neues Kit im Shop ansehen', 'Leerziel: passende Beschriftung');
  unveraendert(fremd, 'Anderes Produkt');
  pruefe(aufrufe.length === 1 && aufrufe[0].url === '/data/shop-products.json', 'Nur ein eigener Katalogabruf');
  pruefe(aufrufe[0].optionen.cache === 'no-cache', 'Katalog frisch abgleichen');
}

for (const titel of [undefined, null, '']) {
  const { kaesten } = await lauf([{ slug: 'demo', title: titel, buy: '' }]);
  pruefe(kaesten[0].knopf.getAttribute('href') === '/shop.html#kit-demo', 'Leerziel bleibt auch ohne Titel zurückgezogen');
  pruefe(kaesten[0].knopf.textContent === 'Dieses Kit im Shop ansehen', 'Neutraler Titel ohne alte Preiszusage');
}

for (const start of [kasten(), (() => { const k = kasten(); k.knopf.href = '/shop.html#kit-demo'; return k; })()]) {
  await lauf([{ slug: 'demo', title: 'Aktuelles Kit', price: 'CHF 12.95', buy: 'https://example.invalid/neuer-checkout' }], { kaesten: [start] });
  pruefe(start.knopf.href === 'https://example.invalid/neuer-checkout', 'Passendes Kaufziel aktualisiert');
  pruefe(start.knopf.textContent === 'Aktuelles Kit — CHF 12.95', 'Titel und Centpreis aktualisiert');
  pruefe(start.knopf.target === '_blank' && start.knopf.rel === 'noopener', 'Kaufziel mit ursprünglichen Linkattributen');
  pruefe(start.attrs['aria-label'] === 'Aktuelles Kit kaufen', 'Kaufbeschriftung aktualisiert');
}

const bestaetigt = { slug: 'demo', title: 'Demo', price: 'CHF 14', buy: '' };
for (const [name, liste, optionen] of [
  ['Netzfehler', [bestaetigt], { netzfehler: true }],
  ['HTTP-Fehler', [bestaetigt], { ok: false }],
  ['JSON-Fehler', [bestaetigt], { jsonfehler: true }],
  ['Fehlender Eintrag', [{ ...bestaetigt, slug: 'anderes-kit' }], {}],
  ['Leere Liste', [], {}],
  ['Keine Liste', { length: 1 }, {}],
  ['Null', null, {}],
  ['Fehlender Kaufbeleg', [{ slug: 'demo' }], {}],
  ['Ungültiger Kaufbeleg', [{ ...bestaetigt, buy: null }], {}],
  ['Boolescher Kaufbeleg', [{ ...bestaetigt, buy: false }], {}],
  ['Leerzeichen als Kaufziel', [{ ...bestaetigt, buy: ' ' }], {}],
  ['Doppelte Zuordnung', [bestaetigt, { ...bestaetigt, buy: 'https://example.invalid/anderes' }], {}],
  ['Unbekannter Preis', [{ ...bestaetigt, buy: 'https://example.invalid/neu', price: null }], {}],
]) {
  const { kaesten } = await lauf(liste, optionen);
  unveraendert(kaesten[0], name);
}

const ohne = await lauf([bestaetigt], { kaesten: [] });
pruefe(ohne.aufrufe.length === 0, 'Seite ohne Kaufkasten lädt keinen Katalog');
const gut = kasten();
await lauf([null, bestaetigt], { kaesten: [kasten('demo', false), gut] });
pruefe(gut.knopf.getAttribute('href') === '/shop.html#kit-demo', 'Leerer Listeneintrag und Kasten ohne Knopf stören gültige Zuordnung nicht');

// Die bisherigen 88 Bedingungen bleiben erhalten. Ab hier die getrennte
// Kaufzielprüfung: eine unklare Antwort darf den gebauten Kaufweg nicht ersetzen.
function stand(k) {
  return {
    attribut: k.knopf.getAttribute('href'), href: k.knopf.href,
    text: k.knopf.textContent, target: k.knopf.target, rel: k.knopf.rel,
    beschriftung: k.attrs['aria-label'],
  };
}

function erhalten(k, vorher, fall) {
  const nachher = stand(k);
  for (const merkmal of Object.keys(vorher)) {
    pruefe(nachher[merkmal] === vorher[merkmal], fall + ': gebauter Stand erhalten (' + merkmal + ')');
  }
}

const kaufbar = { slug: 'demo', title: 'Aktuelles Kit', price: 'CHF 12.95' };
for (const [name, buy] of [
  ['Relativer Pfad', '/kein-checkout'],
  ['Relativer Name', 'anderer-checkout'],
  ['Protokollrelatives Ziel', '//example.invalid/kaufen'],
  ['HTTP', 'http://example.invalid/kaufen'],
  ['Mail', 'mailto:niemand@example.invalid'],
  ['JavaScript', 'javascript:void(0)'],
  ['Data', 'data:text/plain,kein-checkout'],
  ['HTTPS ohne Schrägstriche', 'https:relative'],
  ['HTTPS mit einem Schrägstrich', 'https:/relative'],
  ['HTTPS ohne Host', 'https://'],
  ['HTTPS mit ungültigem Host', 'https://[kein-host]/kaufen'],
  ['HTTPS mit ungültigem Port', 'https://example.invalid:kein-port/kaufen'],
  ['HTTPS mit zu grossem Port', 'https://example.invalid:99999/kaufen'],
  ['Benutzername', 'https://benutzer@example.invalid/kaufen'],
  ['Zugangsdaten', 'https://benutzer:passwort@example.invalid/kaufen'],
  ['Codierte Zugangsdaten', 'https://benutzer%40demo:passwort@example.invalid/kaufen'],
  ['Inneres Leerzeichen', 'https://example.invalid/kein checkout'],
  ['Innerer Tab', 'https://example.invalid/kein\tcheckout'],
  ['Innerer Zeilenumbruch', 'https://example.invalid/kein\ncheckout'],
  ['Innerer Wagenrücklauf', 'https://example.invalid/kein\rcheckout'],
  ['Inneres geschütztes Leerzeichen', 'https://example.invalid/kein\u00a0checkout'],
  ['Innerer Unicode-Zeilentrenner', 'https://example.invalid/kein\u2028checkout'],
  ['Inneres NUL', 'https://example.invalid/kein\u0000checkout'],
  ['Inneres DEL', 'https://example.invalid/kein\u007fcheckout'],
  ['Objekt als Ziel', { url: 'https://example.invalid/kaufen' }],
  ['Liste als Ziel', ['https://example.invalid/kaufen']],
  ['Zahl als Ziel', 12],
]) {
  const k = kasten(), vorher = stand(k);
  await lauf([{ ...kaufbar, buy }], { kaesten: [k] });
  erhalten(k, vorher, name);
}

for (const [name, buy] of [
  ['HTTPS mit Centpreis', 'https://example.invalid/kaufen'],
  ['HTTPS mit Randspaces', ' \t https://example.invalid/kaufen?preis=12.95 \r\n'],
  ['HTTPS mit Query und Fragment', 'https://example.invalid/kaufen?notiz=a%20b&preis=12.95#beleg'],
  ['HTTPS mit Unicode', 'https://bücher.example.invalid/zahlung/Grüsse?für=ä#Übersicht'],
  ['Normalisierte HTTPS-Adresse', 'HTTPS://EXAMPLE.invalid:443/a/../kaufen?preis=12.95'],
]) {
  const k = kasten(), erwartet = new URL(buy.trim()).href;
  await lauf([{ ...kaufbar, buy }], { kaesten: [k] });
  pruefe(k.knopf.getAttribute('href') === erwartet, name + ': normalisiertes absolutes HTTPS-Attribut');
  pruefe(k.knopf.href === erwartet, name + ': tatsächlich dasselbe Browserziel');
  pruefe(k.knopf.textContent === 'Aktuelles Kit — CHF 12.95', name + ': Centpreis und Titel übernommen');
  pruefe(k.knopf.target === '_blank' && k.knopf.rel === 'noopener', name + ': Checkoutattribute übernommen');
  pruefe(k.attrs['aria-label'] === 'Aktuelles Kit kaufen', name + ': Kaufbeschriftung übernommen');
}

const unklar = kasten('unklar'), korrekt = kasten('korrekt'), rueckzug = kasten('rueckzug'), unbeteiligt = kasten('unbeteiligt');
const unklarVorher = stand(unklar), unbeteiligtVorher = stand(unbeteiligt);
await lauf([
  { ...kaufbar, slug: 'unklar', buy: 'https:relative' },
  { ...kaufbar, slug: 'korrekt', buy: 'https://example.invalid/neues-kit?preis=12.95' },
  { ...kaufbar, slug: 'rueckzug', buy: '' },
], { kaesten: [unklar, korrekt, rueckzug, unbeteiligt] });
erhalten(unklar, unklarVorher, 'Gemischte Kästen: unklarer erster Eintrag');
erhalten(unbeteiligt, unbeteiligtVorher, 'Gemischte Kästen: unbeteiligtes Produkt');
pruefe(korrekt.knopf.href === 'https://example.invalid/neues-kit?preis=12.95', 'Gemischte Kästen: späteres gültiges Ziel verarbeitet');
pruefe(korrekt.knopf.textContent === 'Aktuelles Kit — CHF 12.95', 'Gemischte Kästen: gültiger Titel und Centpreis');
pruefe(korrekt.knopf.target === '_blank' && korrekt.knopf.rel === 'noopener', 'Gemischte Kästen: gültige Checkoutattribute');
pruefe(korrekt.attrs['aria-label'] === 'Aktuelles Kit kaufen', 'Gemischte Kästen: gültige Kaufbeschriftung');
pruefe(rueckzug.knopf.getAttribute('href') === '/shop.html#kit-rueckzug', 'Gemischte Kästen: ausdrücklicher Rückzug bleibt wirksam');
pruefe(!('target' in rueckzug.knopf) && !('rel' in rueckzug.knopf), 'Gemischte Kästen: Rückzug entfernt Checkoutattribute');
pruefe(rueckzug.knopf.textContent === 'Aktuelles Kit im Shop ansehen' && rueckzug.attrs['aria-label'] === 'Aktuelles Kit im Shop ansehen', 'Gemischte Kästen: Rückzug entfernt Kaufzusage');

// Dieselben Karten müssen auch bei einer ausgefallenen oder widersprüchlichen
// Katalogantwort erreichbar bleiben. Nur die lokalen Skripte ausführen.
const seiten = {
  'budget-rechner-schweiz': 'budget-plan',
  'finanz-kompass-schweiz': 'finanz-kompass',
  'mietzins-senkung-rechner': 'mietzins-paket',
  'schulden-oder-investieren': 'schulden-plan',
  'hochzeit-budget-rechner': 'hochzeits-budget',
  'wohnung-kuendigen-schweiz': 'umzugs-paket',
  'rentenluecke-rechner': 'pensions-check',
  'krankenkasse-wechseln-schweiz': 'krankenkasse-wechsel',
  'krankenkassen-vergleich-2027': 'krankenkasse-wechsel',
  'krankenkassen-franchise-rechner': 'krankenkasse-wechsel',
  'forex-lernen': 'strategie-pruefstand',
  'backtest-labor': 'strategie-pruefstand',
  'trading-lernen': 'strategie-pruefstand',
  'ki-trading-bot': 'strategie-pruefstand',
};
function seite(name) {
  return fs.readFileSync(new URL('../' + name + '.html', import.meta.url), 'utf8');
}

// Das KI-Werkzeug bietet ein Abo und daneben einen einzelnen Download an.
// Beide Auswahllisten und den Tabwechsel mit dem echten Seitenskript ausführen.
const kitZiele = [
  'friseure', 'gastronomie', null, 'kosmetikstudios', 'fitnessstudios', 'kfz-werkstaetten',
  'handwerker', null, null, null, 'immobilienmakler', 'hotels', null, 'fotografen', 'coaches',
  'reinigungsfirmen', 'garten-landschaftsbau', null, 'goldschmiede', null,
];
for (const sprache of ['', 'en/', 'fr/', 'it/']) {
  const name = sprache + 'ki-werkzeug', html = seite(name);
  const shop = sprache ? '/en/shop' : '/shop';
  const katalog = JSON.parse(fs.readFileSync(new URL('../data/shop-products' +
    (sprache ? '-en' : '') + '.json', import.meta.url), 'utf8'));
  const kit = /<a [^>]*id="kit-link" href="([^"]+)">([^<]+)<\/a>/.exec(html);
  pruefe(kit && kit[1] === shop && !/CHF 12|€12/.test(html), name + ' Kit ohne festen Preis zum richtigen Shop');
  const aboKnopf = html.match(/<a [^>]*id="pro-buy"[^>]*>/)?.[0];
  pruefe(aboKnopf && !aboKnopf.includes('href='), name + ' ohne Skript kein Abo-Link in den Kit-Shop');
  if (!kit) continue;
  const elemente = new Map();
  function feld(id) {
    if (!elemente.has(id)) elemente.set(id, {
      optionen: [], ereignisse: {},
      appendChild(o) { this.optionen.push(o.value); this.value ??= o.value; },
      addEventListener(typ, fn) { this.ereignisse[typ] = fn; },
      sende(typ) { this.ereignisse[typ].call(this); },
      getAttribute(k) { return this[k]; },
      setAttribute(k, v) { this[k] = v; },
    });
    return elemente.get(id);
  }
  feld('t-typ').value = 'produkt';
  const link = Object.assign(feld('kit-link'), { href: kit[1], textContent: kit[2] });
  const script = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].find(m => m[1].includes('STRIPE_PRO_LINK'))[1];
  const abo = [...script.matchAll(/const STRIPE_PRO(?:PLUS)?_LINK\s*=\s*"(https:\/\/buy\.stripe\.com\/[^"]+)"/g)].map(m => m[1]);
  const history = { state: null, replaceState(state) { this.state = state; } };
  const fenster = Object.assign(feld('window'), { location: { href: 'https://demo.invalid/' } });
  let nachRestore;
  vm.runInNewContext(script, {
    document: { getElementById: feld, createElement: () => ({}) },
    localStorage: { getItem: () => null }, window: fenster, URL, history,
    setTimeout(fn) { nachRestore = fn; },
  });
  function ziel(i) {
    const slug = kitZiele[i] && (sprache ? 'en-' : '') + kitZiele[i];
    const plus = [9, 10, 14].includes(i);
    pruefe(slug ? link.href === shop + '#kit-' + slug && link.textContent.endsWith(feld('t-branche').optionen[i]) &&
      katalog.some(p => p.slug === slug && p.buy && !p.bundle) :
      link.href === shop && link.textContent === kit[2], name + ' Kit oder Übersicht für Auswahl ' + i);
    pruefe(abo.length === 2 && abo[0] !== abo[1] && feld('pro-buy').href === abo[Number(plus)] &&
      feld('pro-name').textContent === (plus ? 'Pro+' : 'Pro') &&
      feld('pro-title').textContent === feld('pro-name').textContent &&
      feld('pro-price').textContent === (plus ? 'CHF 19.90' : 'CHF 9.90'), name + ' getrenntes Abo für Auswahl ' + i);
  }
  ziel(0);
  for (const [tab, id] of [['text', 't-branche'], ['plan', 'p-branche']]) {
    feld('tab-' + tab).sende('click');
    const auswahl = feld(id);
    pruefe(auswahl.optionen.length === kitZiele.length, name + ' vollständige Branchenliste');
    auswahl.optionen.forEach((b, i) => { auswahl.value = b; auswahl.sende('change'); ziel(i); });
  }
  feld('t-branche').value = feld('t-branche').optionen[10];
  feld('tab-text').sende('click'); ziel(10);
  feld('tab-plan').sende('click'); ziel(19);
  // Zurück aus dem Shop, der Browser setzt die Auswahl erst nach pageshow.
  pruefe(history.state.kwTab === 'plan', name + ' aktiver Tab für den Rückweg');
  feld('panel-plan').hidden = true;
  fenster.sende('pageshow');
  feld('p-branche').value = feld('p-branche').optionen[14];
  nachRestore();
  pruefe(!feld('panel-plan').hidden, name + ' Fahrplan wieder aktiv');
  ziel(14);
}

function rechnerLink(slug, titel) {
  return {
    ...bedienung(),
    href: '/shop.html#kit-' + slug, textContent: titel + ' im Shop ansehen',
    getAttribute(key) { return key === 'data-rechner-kauf' ? titel : this[key] ?? null; },
  };
}
const beispiel = { slug: 'demo', title: 'Demo', desc: 'Text', buy: 'https://buy.stripe.com/Demo12', price: 'CHF 12' };
for (const [name, slug] of Object.entries(seiten)) {
  const html = seite(name);
  const knoepfe = html.match(/<a [^>]*data-rechner-kauf="[^"]+"[^>]*>/g) || [];
  const knopf = knoepfe[0] || '';
  const titel = knopf.match(/data-rechner-kauf="([^"]+)"/)?.[1];
  pruefe(knoepfe.length === 1 && knopf.includes('href="/shop.html#kit-' + slug + '"'), name + ': richtige Ersatzkarte');
  pruefe(/<script defer src="\/js\/shop-config\.js"><\/script>\s*<script defer src="\/js\/kit-preis\.js"><\/script>/.test(html),
    name + ': erzeugte Vergleichsdaten vor dem Preisabgleich laden');
  pruefe((html.match(/src="\/js\/kit-preis\.js"/g) || []).length === 1 && !html.includes('/data/shop-products.json'),
    name + ': ein gemeinsamer Abruf, kein konkurrierender Inline-Kaufweg');
  const a = rechnerLink(slug, titel);
  const { aufrufe } = await lauf([null, { ...beispiel, slug }], { kaesten: [a], ersatz: [{ ...beispiel, slug }] });
  pruefe(aufrufe.length === 1 && a.href === beispiel.buy && a.rel === 'noopener' && !a.target &&
    a.textContent === titel + ' kaufen — CHF 12', name + ': direkter Checkout mit passendem Kurztext');
}

const shopQuelle = [...seite('shop').matchAll(/<script>([\s\S]*?)<\/script>/g)]
  .find(m => m[1].includes('/data/shop-products.json'))[1];
async function karten(liste, ok, ersatz = [beispiel]) {
  const grid = { contains: () => false };
  vm.runInNewContext(shopQuelle, {
    window: { ABAN_SHOP: ersatz }, location: { hash: '' },
    document: { ...bedienung(), getElementById: id => id === 'shop' ? grid : null },
    fetch: async () => ({ ok, json: async () => liste }),
  });
  await weiter();
  return grid.innerHTML;
}
const einzeln = aenderung => [{ ...beispiel, ...aenderung }];
for (const available of [false, null, 'false', 'true', 1]) {
  const liste = einzeln({ available });
  const k = kasten();
  k.knopf.href = beispiel.buy;
  await lauf(liste, { kaesten: [k] });
  pruefe(k.knopf.getAttribute('href') === '/shop.html#kit-demo' && !k.knopf.target &&
    !k.knopf.textContent.includes('CHF') && k.zusage.hidden, 'Ratgeber ohne Direktkauf bei Sperre ' + available);
  pruefe(!(await karten(null, false, liste)).includes(beispiel.buy), 'DE gesperrte Ersatzkarte ' + available);
  const frei = einzeln({ available:true });
  await lauf(frei, { kaesten: [k] });
  pruefe(k.knopf.href === beispiel.buy && (await karten(frei, true, liste)).includes(beispiel.buy),
    'Ratgeber und Shop nach ausdrücklicher Freigabe wieder kaufbar');
}
for (const [fall, liste] of [
  ['Rückzug', einzeln({ buy: '' })],
  ['Gesperrt mit altem Link', einzeln({ available:false })],
  ['Freigabe unklar', einzeln({ available:null })],
  ['Freigabe als Text', einzeln({ available:'true' })],
  ['Fremddomain', einzeln({ buy: 'https://example.invalid/fremd' })],
  ['Relativer Pfad', einzeln({ buy: '/anderes-produkt' })],
  ['Falscher Linktyp', einzeln({ buy: [beispiel.buy] })],
  ['Preis fehlt', einzeln({ price: null })],
  ['Preis ohne Währung', einzeln({ price: '12' })],
  ['Kennung doppelt', [{ ...beispiel, buy: 'https://buy.stripe.com/Falsch' }, beispiel]],
  ['Kennung zurückgezogen und aktiv', [beispiel, { ...beispiel, buy: '' }]],
  ['Checkout doppelt', [beispiel, { ...beispiel, slug: 'fremd' }]],
]) {
  const a = rechnerLink('demo', 'Beispiel');
  await lauf(liste, { kaesten: [a], ersatz: [beispiel] });
  pruefe(a.href === '/shop.html#kit-demo' && a.textContent === 'Beispiel im Shop ansehen', fall + ': Karte beibehalten');
  const html = await karten(liste, true);
  pruefe((html.match(/id="kit-demo"/g) || []).length === 1 && !html.includes('<a ') &&
    html.includes('Derzeit kein Kauf möglich'), fall + ': genau ein Anker ohne unbestätigten Checkout');
}
for (const price of ['CHF 14.95', '€29', '$15', 'GBP 19']) {
  const a = rechnerLink('demo', 'Beispiel');
  const neu = einzeln({ price, buy: 'https://buy.stripe.com/Neu' });
  await lauf(neu, { kaesten: [a], ersatz: [beispiel] });
  const html = await karten(neu, true);
  pruefe(a.href === neu[0].buy && a.textContent.endsWith(price) && html.includes('href="' + a.href + '"') &&
    html.includes('Kaufen — ' + price), 'Frische Zuordnung mit unveränderter Währung ' + price);
}
for (const optionen of [{ ok: false }, { netzfehler: true }, { jsonfehler: true }]) {
  const a = rechnerLink('demo', 'Beispiel');
  await lauf([beispiel], { ...optionen, kaesten: [a], ersatz: [beispiel] });
  pruefe(a.href === '/shop.html#kit-demo', 'Bei Abruffehler bleibt der Produktanker');
}
pruefe((await karten(einzeln({ buy: '' }), false)).includes('href="' + beispiel.buy + '"'), 'HTTP-Fehler erhält bereits geladene Ersatzkarte');
const gemischt = await karten([beispiel, { ...beispiel, slug: 'x', buy: '', desc: '<a href="/falsch">Falsch</a>' }], true);
pruefe(gemischt.includes('href="' + beispiel.buy + '"') && !gemischt.includes('<a href="/falsch"'), 'Intakte Karten bleiben nutzbar, Beschreibungen sind Text');

// Beide Shopseiten erst mit dem Ersatz und dann
// mit einer frischen Antwort ausführen. Kein Kaufziel wird aufgerufen.
const englisch = [...seite('en/shop').matchAll(/<script>([\s\S]*?)<\/script>/g)]
  .find(m => m[1].includes('/data/shop-products-en.json'))[1];
function enKarten(ersatz, frisch, fehler) {
  return katalogWechsel(ersatz, frisch, { fehler });
}
async function katalogWechsel(ersatz, frisch, { fehler, deutsch, positionen, nachStart }) {
  const aufrufe = [], staende = [], spruenge = [];
  const idZiel = deutsch ? 'kit-demo' : 'kit-en-demo';
  const location = { hash: positionen && !nachStart ? '#' + idZiel : '' };
  const karte = {
    style: {},
    querySelector: () => ({ getBoundingClientRect() {
      const top = positionen[staende.length - 1];
      return { top, bottom: top + 40, height: 40 };
    } }),
    scrollIntoView: () => spruenge.push(staende.length),
  };
  const grid = { contains: el => el === karte, set innerHTML(text) { staende.push(text); } };
  vm.runInNewContext(deutsch ? shopQuelle : englisch, {
    window: { [deutsch ? 'ABAN_SHOP' : 'ABAN_SHOP_EN']: ersatz, innerHeight: 800 }, location,
    document: { ...bedienung(), getElementById: id => id === 'shop' ? grid :
      id === idZiel && staende.at(-1)?.includes('id="' + idZiel + '"') ? karte : null },
    fetch: async (url, optionen) => {
      aufrufe.push([url, optionen.cache]);
      if (fehler === 'Netz') throw new Error('Offline');
      return { ok: fehler !== 'HTTP', json: async () => frisch };
    },
  });
  const start = staende[0];
  // Der Browser folgt dem internen Link, während die Antwort noch aussteht.
  if (nachStart) location.hash = '#' + idZiel;
  await weiter();
  const pfad = deutsch ? '/data/shop-products.json' : '/data/shop-products-en.json';
  pruefe(aufrufe.length === 1 && aufrufe[0][0] === pfad &&
    aufrufe[0][1] === 'no-store', pfad + ' nur einmal abrufen');
  return { start, ende: staende.at(-1), renders: staende.length, spruenge };
}
const enA = { ...beispiel, slug: 'en-demo', price: '€12' };
const enB = { ...enA, slug: 'en-zwei', buy: 'https://buy.stripe.com/Zwei' };
const intakt = { ...enA, slug: 'en-drei', buy: 'https://buy.stripe.com/Drei', price: '€12.50' };
const kaufziele = html => [...html.matchAll(/<a [^>]*href="([^"]+)"/g)].map(m => m[1]);
// Gleicher Preis, getrennte Produkte. Neue Links, Rückzug und Erholung
// mit demselben Client wie bei der Erstanzeige prüfen.
const zwei = { ...beispiel, slug: 'zwei', buy: 'https://buy.stripe.com/Zwei' };
const drei = { ...beispiel, slug: 'drei', buy: 'https://buy.stripe.com/Drei' };
const bestand = [beispiel, zwei, drei];
// Der Katalog kommt zwischen Drücken und Loslassen oder vor der Eingabetaste.
for (const typ of ['pointerdown', 'mousedown', 'touchstart', 'Fokus', 'Schon gedrückt']) {
  // Direkter Stripe-Knopf im Ratgeber. Auch bei gleicher URL kann sich
  // das beim Drücken sichtbare Angebot bis zum Loslassen ändern.
  for (const [fall, aenderung] of [
    ['Preis', { price: 'CHF 15' }], ['Titel', { title: 'Neu' }], ['gleich', {}],
  ]) {
    const k = kasten(), link = k.knopf;
    link.href = beispiel.buy;
    link.textContent = beispiel.title + ' — ' + beispiel.price;
    link.aktiv = typ === 'Schon gedrückt';
    const anderer = kasten();
    anderer.knopf.href = beispiel.buy;
    const neu = { ...beispiel, ...aenderung };
    await lauf([neu], {
      kaesten: [k, anderer], fokus: typ === 'Fokus' ? link : null,
      vorAntwort: () => link.druecken(typ),
    });
    const name = 'Direktkauf ' + typ + ' · ' + fall;
    const text = neu.title + ' — ' + neu.price;
    if (fall === 'gleich') {
      pruefe(link.href === beispiel.buy && link.target === '_blank' && link.textContent === text,
        name + ': unverändertes Angebot bleibt direkt kaufbar');
    } else {
      pruefe(link.getAttribute('href') === '/shop.html#kit-demo' && !link.target && !link.rel &&
        link.textContent === neu.title + ' im Shop ansehen' && k.attrs['aria-label'] === link.textContent,
        name + ': geändertes Angebot auf der richtigen Karte erneut wählen');
    }
    pruefe(anderer.knopf.href === beispiel.buy && anderer.knopf.textContent === text,
      name + ': nicht gewählter Knopf zeigt den aktuellen Stand');
    pruefe(link.abgemeldet() && anderer.knopf.abgemeldet(), name + ': Beobachtung beendet');
  }
  for (const rechner of [true, false]) {
    const k = rechner ? rechnerLink('demo', 'Demo') : kasten();
    const link = rechner ? k : k.knopf;
    link.href = '/shop.html#kit-demo';
    link.textContent = 'Demo im Shop ansehen';
    delete link.target;
    delete link.rel;
    const anderer = rechnerLink('zwei', 'Zwei');
    const fall = (rechner ? 'Rechner ' : 'Ratgeber ') + typ;
    link.aktiv = typ === 'Schon gedrückt';
    const { aufrufe } = await lauf(bestand, {
      kaesten: [k, anderer], ersatz: bestand, fokus: typ === 'Fokus' ? link : null,
      vorAntwort: () => link.druecken(typ),
    });
    pruefe(link.getAttribute('href') === '/shop.html#kit-demo' && !link.target && !link.rel &&
      link.textContent === 'Demo im Shop ansehen', fall + ': gewählte Shopkarte und Beschriftung behalten');
    pruefe(anderer.href === zwei.buy && aufrufe.length === 1, fall + ': nur diesen Link schützen');
    pruefe(link.abgemeldet() && anderer.abgemeldet(), fall + ': Beobachtung nach Abgleich beendet');
  }
}
{
  const k = kasten();
  k.knopf.href = beispiel.buy;
  await lauf([bestaetigt], { kaesten: [k], fokus: k.knopf, vorAntwort: () => k.knopf.druecken('pointerdown') });
  pruefe(k.knopf.getAttribute('href') === '/shop.html#kit-demo' && !k.knopf.target,
    'Ein zurückgezogener Checkout bleibt auch während der Bedienung gesperrt');
  const a = rechnerLink('demo', 'Demo');
  await lauf(bestand, { kaesten: [a], ersatz: bestand, netzfehler: true });
  pruefe(a.abgemeldet() && a.href === '/shop.html#kit-demo', 'Nach Netzfehler bleibt die Karte ohne Beobachtung');
}
for (const [fall, zeilen] of [
  ['Tausch', [{ ...beispiel, buy: zwei.buy }, { ...zwei, buy: beispiel.buy }]],
  ['Doppeltes Ziel', [beispiel, { ...zwei, buy: beispiel.buy }]],
  ['Doppelte Kennung', [beispiel, { ...beispiel, buy: '' }]],
  ['Kampagne', [{ ...zwei, buy: beispiel.buy + '?utm_source=test' }, beispiel]],
  ['Fremde Zeile', [beispiel, { slug: 'en-demo', buy: ' HTTPS://BUY.STRIPE.COM:443/Demo12/#test ' }]],
  ['Fehlende Kennung', [{ buy: beispiel.buy }, beispiel]],
  ['Falscher Besitzer nach Rückzug', [{ ...beispiel, buy: zwei.buy }, { ...zwei, buy: '' }]],
]) {
  const frisch = [...zeilen, drei];
  const k = kasten(), a = rechnerLink('demo', 'Demo'), b = rechnerLink('drei', 'Drei');
  k.knopf.href = beispiel.buy;
  await lauf(frisch, { kaesten: [k] });
  await lauf(frisch, { kaesten: [a, b], ersatz: bestand });
  pruefe(k.knopf.getAttribute('href') === '/shop.html#kit-demo' && !k.knopf.target && !k.knopf.rel &&
    k.knopf.textContent === (fall === 'Doppelte Kennung' ? 'Dieses Kit' : 'Demo') + ' im Shop ansehen' &&
    k.attrs['aria-label'] === k.knopf.textContent,
    fall + ': Ratgeber führt ohne Preisversprechen zur eigenen Karte');
  pruefe(a.href === '/shop.html#kit-demo' && b.href === drei.buy, fall + ': nur den betroffenen Rechner zurückhalten');
  const html = await karten(frisch, true, bestand);
  pruefe(kaufziele(html).join() === drei.buy && html.includes('id="kit-demo"'), fall + ': nur eigene eindeutige Shopziele');
  if (fall !== 'Tausch' && fall !== 'Falscher Besitzer nach Rückzug') {
    pruefe(kaufziele(await karten(null, false, frisch)).join() === drei.buy, fall + ': auch beim Start keine Doppelbelegung');
    pruefe(kaufziele(await karten(bestand, true, frisch)).join() === bestand.map(p => p.buy).join(),
      fall + ': nach Korrektur wieder kaufbar');
  }
}
for (const ersatz of [undefined, [], [zwei], [beispiel, beispiel]]) {
  const a = rechnerLink('demo', 'Demo');
  await lauf(bestand, { kaesten: [a], ersatz });
  pruefe(a.href === '/shop.html#kit-demo', 'Kein direkter Rechnerkauf ohne eindeutiges Vergleichsprodukt');
}
{
  const k = kasten(), a = rechnerLink('demo', 'Demo');
  k.knopf.href = beispiel.buy;
  await lauf([{ ...zwei, buy: beispiel.buy }], { kaesten: [k] });
  pruefe(k.knopf.getAttribute('href') === '/shop.html#kit-demo', 'Gebauter Link wurde einem anderen Produkt zugeteilt');
  await lauf(bestand, { kaesten: [k, a], ersatz: null });
  pruefe(k.knopf.href === beispiel.buy && a.href === '/shop.html#kit-demo', 'Ratgeber erholt sich, Rechner ohne Vergleich behält die Karte');
  const neu = { ...beispiel, buy: 'https://buy.stripe.com/Neu' };
  await lauf([neu], { kaesten: [k] });
  pruefe(k.knopf.getAttribute('href') === '/shop.html#kit-demo', 'Ratgeber lässt einen Linkwechsel im Shop prüfen');
  await lauf([neu], { kaesten: [a], ersatz: bestand });
  pruefe(a.href === neu.buy && kaufziele(await karten([neu], true, bestand)).join() === neu.buy, 'Neues freies Kaufziel zulassen');
  k.knopf.href = beispiel.buy;
  await lauf([{ ...beispiel, price: 'CHF 14.95' }, { ...zwei, buy: beispiel.buy.toLowerCase() }], { kaesten: [k] });
  pruefe(k.knopf.href === beispiel.buy && k.knopf.textContent.endsWith('CHF 14.95'),
    'Unterschiedliche Stripe-Kennungen bleiben getrennt, eine Preisaktualisierung bleibt möglich');
}
for (const [sprache, a, b] of [['DE', beispiel, zwei], ['EN', enA, enB]]) {
  for (const nachStart of [false, true]) {
    // 1 steht für die Erstanzeige, 2 für den Katalogwechsel.
    for (const [fall, vorher, nachher, positionen, direkt, intern] of [
      ['weitergelesen', [a, b], [b, a], [-220, 920], [1], []],
      ['weiter sichtbar', [a, b], [b, a], [100, 400], [1], []],
      ['aus dem Bild verschoben', [a, b], [b, a], [100, 920], [1, 2], [2]],
      ['Ziel erst in der Antwort', [b], [b, a], [null, 920], [2], [2]],
      ['Ziel entfernt', [a, b], [b], [100, null], [1], []],
    ]) {
      const h = await katalogWechsel(vorher, nachher, { deutsch: sprache === 'DE', positionen, nachStart });
      const erwartet = nachStart ? intern : direkt;
      pruefe(h.renders === 2 && h.spruenge.join() === erwartet.join(),
        sprache + (nachStart ? ' interner Link' : ' Direktaufruf') + ' · ' + fall);
    }
  }
}
{
  const tausch = [{ ...enA, buy: enB.buy }, { ...enB, buy: enA.buy }, intakt];
  const h = await enKarten([enA, enB, intakt], tausch);
  pruefe(kaufziele(h.ende).join() === intakt.buy, 'EN vertauschte Ziele trotz gleicher Preise sperren');
  const neu = { ...enA, buy: 'https://buy.stripe.com/DemoNeu', price: '€15' };
  const aktualisiert = await enKarten([enA], [neu]);
  pruefe(kaufziele(aktualisiert.ende).join() === neu.buy && aktualisiert.ende.includes('Buy — €15'),
    'EN neuer eigener Checkout ersetzt die bisherige Zuordnung');
}
for (const [fall, zeilen] of [
  ['Kennung doppelt', [enA, { ...enB, slug: enA.slug }]],
  ['Gesperrt mit altem Link', [{ ...enA, available:false }]],
  ['Freigabe unklar', [{ ...enA, available:null }]],
  ['Freigabe als Text', [{ ...enA, available:'true' }]],
  ['Kennung zurückgezogen und aktiv', [{ ...enA, buy: '' }, enA]],
  ['Ziel doppelt', [enA, { ...enB, buy: enA.buy }]],
  ['Ziel mit Kampagne wiederverwendet', [{ ...enB, buy: enA.buy + '?utm_source=demo' }, enA]],
  ['Ziel mit DE-Eintrag geteilt', [enA, beispiel]],
  ['Unbekanntes Ziel', [{ ...enA, buy: 'https://demo.invalid/anderes' }]],
  ['Preis fehlt', [{ ...enA, price: '' }]],
  ['Preis falsch formatiert', [{ ...enA, price: '12 <a href="/falsch">Text</a>' }]],
  ['Ziel als Liste', [{ ...enA, buy: [enA.buy] }]],
  ['Name fehlt', [{ ...enA, title: '' }]],
]) {
  const liste = [...zeilen, intakt];
  const ausfall = await enKarten(liste, null, 'Netz');
  const wechsel = await enKarten([enA, enB, intakt], liste);
  for (const html of [ausfall.start, ausfall.ende, wechsel.ende]) {
    pruefe((html.match(/id="kit-en-demo"/g) || []).length === 1, 'EN ein Sprungziel bei ' + fall);
    pruefe(kaufziele(html).join() === intakt.buy && html.includes('Buy — €12.50'),
      'EN nur unbeteiligte Karte kaufbar bei ' + fall);
  }
  const erholt = await enKarten(liste, [enA, enB, intakt]);
  pruefe(kaufziele(erholt.ende).join() === [enA.buy, enB.buy, intakt.buy].join(), 'EN korrigierte Antwort bei ' + fall);
}
for (const [liste, fehler] of [[[], null], [null, null], [[null, 1, {}], null], [[beispiel], null],
                               [[enA], null], [[enB], 'HTTP'], [[enB], 'Netz']]) {
  const h = await enKarten([enA], liste, fehler);
  pruefe(h.renders === 1 && kaufziele(h.ende).join() === enA.buy, 'EN intakten Ersatz ohne Neuzeichnen erhalten');
}
{
  const text = { ...enA, title: 'A & B', desc: '<a href="/falsch">Text</a>' };
  const h = await enKarten([], [null, text, beispiel, { ...enB, buy: '', price: '€14' }, intakt]);
  pruefe(!h.ende.includes('id="kit-demo"') && h.ende.includes('Coming soon') && h.ende.includes('€14'),
    'EN keine deutsche Karte und kein Kauf bei bewusst leerem Ziel');
  pruefe(h.ende.includes('A &amp; B') && h.ende.includes('&lt;a ') && !h.ende.includes('<a href="/falsch"'),
    'EN Produkttexte bleiben Text');
  pruefe(kaufziele(h.ende).join() === intakt.buy, 'EN Konflikt mit fremdsprachiger Zuordnung wird erkannt');
}

// Die echte Seite muss alle vorhandenen Ziele schon vor der JSON-Antwort zeigen.
for (const [name, code, variable, produkte] of [
  ['shop', shopQuelle, 'ABAN_SHOP', [beispiel, zwei]],
  ['en/shop', englisch, 'ABAN_SHOP_EN', [enA, enB]],
]) {
  const html = seite(name);
  // Cloudflare kann vor dem nächsten Skript nach einer Mailadresse
  // die blockierende Entschlüsselung einfügen.
  const vorKontakt = html.split(/mailto:|\/cdn-cgi\/l\/email-protection|email-decode\.min\.js/i, 1)[0];
  pruefe(vorKontakt.includes(code), name + ' zeigt die Karten vor der E-Mail-Hilfe');
  const vorStart = html.slice(0, html.indexOf(code));
  const ersatz = /<div [^>]*id="shop">([\s\S]*?)<\/div>/.exec(vorStart);
  pruefe(vorStart.includes('id="shop-hinweis"') && ersatz && ersatz[1].includes('JavaScript') &&
    !ersatz[1].includes('buy.stripe.com'), name + ' hat vor dem Start einen Hinweis ohne Direktkauf');
  const katalog = /<script id="shop-katalog">([\s\S]*?)<\/script>/.exec(html);
  pruefe(katalog && katalog.index < html.indexOf(code) && !html.includes('src="/js/shop-config'),
    name + ' lädt den Katalog vor dem Client ohne Skriptabruf');
  if (katalog) {
    const grid = { contains: () => false };
    let aufrufe = 0;
    const ctx = vm.createContext({
      window: {}, location: { hash: '' },
      document: { ...bedienung(), getElementById: id => id === 'shop' ? grid : null },
      fetch: () => { aufrufe++; return new Promise(() => {}); },
    });
    vm.runInContext(katalog[1], ctx);
    vm.runInContext(code, ctx);
    const ziele = ctx.window[variable].map(p => p.buy).filter(Boolean);
    const sofort = kaufziele(grid.innerHTML).filter(h => h.startsWith('https://buy.stripe.com/'));
    pruefe(ziele.length && sofort.join() === ziele.join() && aufrufe === 1,
      name + ' zeigt alle Kaufziele bei hängendem Abruf');
  }

  pruefe(html.includes('hidden id="shop-hinweis" tabindex="-1"'), name + ' Hinweis beim Wechsel fokussierbar');
  // Bei Touch kann der Browser den Klick erst nach dem Austausch der Karten zuordnen.
  for (const art of ['pointerdown', 'touchstart']) {
    const [a, b] = produkte;
    const neu = { ...a, buy: 'https://buy.stripe.com/Neu42' };
    for (const [fall, start, ende, sperren] of [
      ['gleiche Auswahl', a, a, false],
      ['anderes Produkt', a, b, true],
      ['neuer Preis', a, { ...a, price: 'CHF 17' }, true],
      ['anderer Link', a, neu, true],
      ['vorher kein Link', null, b, true],
      ['ausserhalb gelandet', a, null, true],
    ]) {
      const knopf = { before: el => { el.vorKnopf = true; } };
      const karte = { id: 'kit-' + a.slug, querySelector: () => knopf };
      const hinweis = { hidden: true, focus() { this.fokussiert = true; } };
      function ziel(p, aussen) {
        const el = {
          textContent: p?.price, getAttribute: () => p?.buy,
          closest: s => s === '.card' ? (aussen ? null : { id: 'kit-' + (p || a).slug }) :
            (p || aussen ? el : null),
        };
        return el;
      }
      const vorher = ziel(start, false), nachher = ziel(ende, !ende);
      const grid = { contains: x => x === vorher || x === karte || (x === nachher && !!ende) };
      const doc = {
        ...bedienung(),
        getElementById: id => id === 'shop' ? grid : id === 'shop-hinweis' ? hinweis : karte,
      };
      vm.runInNewContext(code, {
        window: { [variable]: produkte, PointerEvent: art === 'pointerdown' }, document: doc,
        location: { hash: '' }, fetch: async () => ({ ok: true, json: async () => [b, ende?.slug === a.slug ? ende : a] }),
      });
      doc.druecken(art, { target: vorher });
      await weiter();
      let blockiert = 0;
      const klick = { target: nachher, detail: 1, preventDefault() { blockiert++; } };
      doc.druecken('click', klick);
      pruefe(blockiert === Number(sperren) && (!sperren || (!hinweis.hidden && hinweis.fokussiert && hinweis.vorKnopf)),
        name + ' ' + art + ' bei Katalogwechsel: ' + fall);
      doc.druecken(art, { target: nachher });
      doc.druecken('click', klick);
      pruefe(blockiert === Number(sperren) && (!ende || hinweis.hidden), name + ' erneute Auswahl möglich: ' + fall);
    }
  }

  // Im einspaltigen Shop wird die gelesene Karte beim Nachladen versetzt.
  for (const [fall, vorher, nachher, versatz] of [
    ['ohne Sprungziel', 380, -940, -1320],
    ['älteres Sprungziel', 380, 1280, 900],
    ['sichtbares Sprungziel', 380, 1280, 0],
    ['sichtbarer Fokus', 380, 1280, 0],
    ['früherer Fokus', 380, 1280, 900],
    ['zurückgezogen', 380, -440, -820],
    ['entfernt', 380, null, 0],
    ['weiter sichtbar', 380, 260, 0],
    ['zuvor nicht sichtbar', 830, 980, 0],
    ['Berührung', 380, 1200, 0],
    ['zwei Spalten', 380, 1200, 0],
    ['Seitenanfang', 380, 1200, 0],
    ['ausserhalb', 380, 1200, 0],
  ]) {
    const [a, b] = produkte;
    const staende = [], bewegungen = [];
    const karte = {
      id: 'kit-' + a.slug, closest: s => s === '.card' ? karte : null,
      querySelector: () => ({ getBoundingClientRect() {
        const top = staende.length === 1 ? vorher : nachher;
        return { top, bottom: top + 40, height: 40 };
      } }),
    };
    // Ein früherer Link auf B kann noch fokussiert sein, während A in der Mitte steht.
    const mitFokus = fall.endsWith('Fokus');
    const oben = fall.startsWith('sichtbar') ? 80 : -600;
    let fokusErhalten = false;
    const link = {
      tagName: 'A', textContent: b.price, getAttribute: () => b.buy, closest: () => alt,
      getBoundingClientRect: () => ({ top: oben, bottom: oben + 40, height: 40 }),
      focus: opts => { fokusErhalten = opts.preventScroll; },
    };
    const alt = { id: 'kit-' + b.slug, style: {}, querySelector: () => link, querySelectorAll: () => [link] };
    const grid = { contains: el => [karte, alt, link].includes(el), set innerHTML(text) { staende.push(text); } };
    const breite = fall === 'zwei Spalten' ? 680 : 390;
    const doc = {
      ...bedienung(), activeElement: mitFokus ? link : null,
      elementFromPoint: (x, y) => fall !== 'ausserhalb' && x === breite / 2 && y === 400 ? karte : null,
      getElementById: key => key === 'shop' ? grid : key === 'kit-' + b.slug ? alt :
        key === karte.id && staende.at(-1)?.includes('id="' + key + '"') ? karte : null,
    };
    const frisch = nachher === null ? [b] : [b, fall === 'zurückgezogen' ? { ...a, buy: '' } : a];
    vm.runInNewContext(code, {
      window: { [variable]: produkte, innerHeight: 800, innerWidth: breite,
        scrollY: fall === 'Seitenanfang' ? 0 : 1800, scrollBy: opts => bewegungen.push(opts.top) },
      location: { hash: fall.endsWith('Sprungziel') && fall !== 'ohne Sprungziel' ? '#' + alt.id : '' }, document: doc,
      fetch: async () => ({ ok: true, json: async () => frisch }),
    });
    if (fall === 'Berührung') doc.druecken('touchstart', { target: karte });
    await weiter();
    pruefe(staende.length === 2 && fokusErhalten === mitFokus && bewegungen.join() === (versatz ? String(versatz) : '') &&
      kaufziele(staende.at(-1)).join() === frisch.map(p => p.buy).filter(Boolean).join(),
      name + ' Leseposition und Kaufziele bei Umsortierung · ' + fall);
  }

  // Gleicher Link bleibt fokussiert. Ein Ersatzziel muss bewusst gewählt werden.
  const produkt = produkte[0], id = 'kit-' + produkt.slug;
  for (const [fall, buy, vorher, nachher, erwartet, spruenge] of [
    ['gleicher Link verschoben', produkt.buy, 100, 920, 'Link', 1],
    ['gleicher Link im Bild', produkt.buy, 100, 420, 'Link', 0],
    ['gleicher Link ausserhalb', produkt.buy, -200, 980, 'Link', 0],
    ['neuer Preis', produkt.buy, 100, 420, 'Karte', 0],
    ['neues Ziel', 'https://buy.stripe.com/Neu42', 100, 920, 'Karte', 1],
    ['zurückgezogen', '', 100, 920, 'Karte', 1],
    ['weiterhin im Bild', '', 100, 200, 'Karte', 0],
    ['weitergelesen', '', -200, 920, null, 0],
    ['Karte entfernt', null, 100, 920, null, 0],
  ]) {
    let renders = 0, bewegung = 0;
    const fokus = [];
    const alt = {
      tagName: 'A', textContent: produkt.price, getAttribute: () => produkt.buy, closest: () => ({ id }),
      getBoundingClientRect: () => ({ top: vorher, bottom: vorher + 40, height: 40 }),
    };
    const preis = fall === 'neuer Preis' ? 'CHF 13' : produkt.price;
    const knopf = {
      textContent: buy ? preis : 'Demo-Pause', getAttribute: () => buy,
      getBoundingClientRect: () => ({ top: nachher, bottom: nachher + 40, height: 40 }),
      focus: opts => { fokus.push(opts.preventScroll && 'Link'); },
      scrollIntoView: () => { bewegung++; },
    };
    const karte = {
      querySelectorAll: () => buy ? [knopf] : [],
      querySelector: s => s === '.btn' ? knopf : { textContent: produkt.title },
      setAttribute(k, v) { this[k] = v; },
      focus: opts => { fokus.push(opts.preventScroll && 'Karte'); },
    };
    const grid = { contains: a => renders === 1 ? a === alt : a === karte, set innerHTML(_) { renders++; } };
    const frisch = buy === null ? [produkte[1]] : [produkte[1], { ...produkt, buy, price: preis }];
    vm.runInNewContext(code, {
      window: { [variable]: produkte, innerHeight: 568 }, location: { hash: '' },
      document: {
        ...bedienung(), activeElement: alt,
        getElementById: key => key === 'shop' ? grid : key === id && buy !== null ? karte : null,
      },
      fetch: async () => ({ ok: true, json: async () => frisch }),
    });
    await weiter();
    pruefe(renders === 2 && fokus.length === Number(!!erwartet) && (fokus[0] ?? null) === erwartet && bewegung === spruenge,
      name + ' sichere Fokusposition bei ' + fall);
    if (erwartet === 'Karte') pruefe(karte.tabIndex === -1 && karte.role === 'group' &&
      karte['aria-label']?.includes(produkt.title) && karte['aria-label'].includes(knopf.textContent),
      name + ' Produkt und aktueller Kaufstatus bei ' + fall);
  }
}

console.log(`${anzahl - fehler} ok, ${fehler} Fehler`);
process.exitCode = fehler ? 1 : 0;
