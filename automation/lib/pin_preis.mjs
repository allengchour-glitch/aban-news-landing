// Geldbeträge ohne Rundung. Fehlende oder ungültige Daten sperren diesen Pin.
function pinRappen(amount) {
  if (typeof amount !== 'string') return null;
  const m = /^(0|[1-9]\d{0,12})(?:\.(\d{1,2})0*)?$/.exec(amount);
  if (!m) return null;
  const n = Number(m[1] + (m[2] || '').padEnd(2, '0'));
  return n > 0 && Number.isSafeInteger(n) ? n : null;
}

export function pinPreis(range) {
  const lo = range?.minVariantPrice, hi = range?.maxVariantPrice;
  if (lo?.currencyCode !== 'CHF' || hi?.currencyCode !== 'CHF') return null;
  const von = pinRappen(lo.amount), bis = pinRappen(hi.amount);
  if (!von || !bis || von > bis) return null;
  const betrag = n => Math.floor(n / 100) + '.' + String(n % 100).padStart(2, '0');
  const min = betrag(von), max = betrag(bis);
  return { von, bis, min, max, text: (von < bis ? 'ab ' : '') + 'CHF ' + min };
}

// Erst am einzelnen gewählten Produkt prüfen, ob der beworbene Preis kaufbar ist.
export function pinPreisBestaetigt(alt, p) {
  const neu = pinPreis(p?.priceRangeV2), v = p?.variants;
  if (!neu || neu.von !== alt?.von || neu.bis !== alt?.bis || neu.text !== alt?.text
      || v?.pageInfo?.hasNextPage !== false || !Array.isArray(v.nodes) || !v.nodes.length) return false;
  const preise = v.nodes.map(n => pinRappen(n?.price));
  if (preise.some(n => !n) || v.nodes.some(n => typeof n.id !== 'string' || !/^gid:\/\/shopify\/ProductVariant\/[1-9]\d*$/.test(n.id) || typeof n.availableForSale !== 'boolean')
      || new Set(v.nodes.map(n => n.id)).size !== v.nodes.length) return false;
  return Math.min(...preise) === neu.von && Math.max(...preise) === neu.bis
    && v.nodes.some((n, i) => n.availableForSale && preise[i] === neu.von);
}

// Die 2:3-Fassung von bild_formate.py gruppiert Tausender mit einem Apostroph.
// Auch den Text prüfen. Alte Fassungen können bei einer Rappendifferenz «ab» verlieren.
export function pinBildpreis(preis, manifest) {
  return !!preis && manifest?.preis_min === preis.min && manifest.preis_max === preis.max
    && manifest.preis_text === preis.text.replace(/\B(?=(\d{3})+\.)/g, "'");
}

// Preisangaben im automatisch übernommenen Shoptext können veraltet sein.
// Den geprüften Preis und die Versandgrenze fügt der Poster getrennt an.
export function pinGeldImText(s) {
  return /(?<!\p{L})(?:CHF|SFr|EUR|USD|Franken|Fr\.)(?!\p{L})|[€$£]|\d[.,][–—-]|\b(?:Preis|Angebotspreis|statt|nur|für)\s*:?\s*\d+[.,]\d{2}\b/iu.test(s);
}
