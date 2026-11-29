// Eigenes Bewertungsmodell für die Beobachtung von US-Aktien.
export const VALUE_ASSUMPTIONS = Object.freeze({
  discountRate: 0.10, stressRate: 0.12, stressCashFlowCut: 0.25, safetyMargin: 0.25,
  maxNetDebtToCashFlow: 3, maxQuoteAgeDays: 4, maxAnnualAgeDays: 550,
});

const DAY_MS = 86_400_000;
function dateStamp(value) {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return NaN;
  const stamp = Date.parse(value + 'T00:00:00Z');
  return Number.isFinite(stamp) && new Date(stamp).toISOString().slice(0, 10) === value ? stamp : NaN;
}

function primaryFiling(value) {
  try {
    const url = new URL(value);
    if (url.origin !== 'https://www.sec.gov' || url.username || url.password) return null;
    const path = url.pathname === '/ix' ? url.searchParams.get('doc') : url.pathname;
    if (!/^\/Archives\/edgar\/data\/\d+\/\d+\/[A-Za-z0-9._-]+\.html?$/i.test(path ?? '')) return null;
    return url.origin + path;
  } catch {
    return null;
  }
}

export function valueReview(input, now = Date.now()) {
  const a = VALUE_ASSUMPTIONS;
  const pending = message => ({state: 'unconfirmed', message});
  if (!input || !Number.isFinite(now) || !Number.isFinite(new Date(now).getTime()))
    return pending('Bewertungsdaten oder Prüfdatum fehlen.');
  const ticker = typeof input.ticker === 'string' ? input.ticker.trim().toUpperCase() : '';
  if (!/^[A-Z][A-Z0-9.-]{0,9}$/.test(ticker)) return pending('Gib das Börsenkürzel der US-Aktie ein.');
  const source = primaryFiling(input.filingUrl);
  const today = Math.floor(now / DAY_MS) * DAY_MS;
  const filed = dateStamp(input.filedOn);
  if (!source || !Number.isFinite(filed) || filed > today || today - filed > a.maxAnnualAgeDays * DAY_MS)
    return pending('Gib den SEC-Geschäftsbericht und sein aktuelles Veröffentlichungsdatum an.');
  const years = input.cashFlows;
  if (!Array.isArray(years) || years.length !== 3 || years.some(row => !row || !Number.isFinite(row.usdPerShare)))
    return pending('Drei jährliche Cashflows je Aktie fehlen.');
  const yearEnds = years.map(row => dateStamp(row.endedOn));
  const [latest, previous, oldest] = yearEnds;
  if (yearEnds.some(day => !Number.isFinite(day)) || latest > filed || today - latest > a.maxAnnualAgeDays * DAY_MS ||
      [latest - previous, previous - oldest].some(gap => gap < 330 * DAY_MS || gap > 400 * DAY_MS))
    return pending('Gib drei aufeinanderfolgende Geschäftsjahresenden an, beginnend mit dem jüngsten.');
  const priceDate = dateStamp(input.priceDate);
  const {price, netDebtPerShare} = input;
  if (!Number.isFinite(price) || price <= 0 || !Number.isFinite(priceDate) || priceDate > today ||
      today - priceDate > a.maxQuoteAgeDays * DAY_MS)
    return pending('Ein positiver USD-Kurs mit Datum aus den letzten vier Tagen fehlt.');
  if (!Number.isFinite(netDebtPerShare)) return pending('Gib die Nettofinanzschulden je Aktie an.');
  if (input.businessReviewed !== true) return pending('Prüfe Geschäftsmodell und Wettbewerbsvorteil anhand des Berichts.');

  const values = years.map(row => row.usdPerShare);
  if (values.some(value => value <= 0)) return {state: 'risk', ticker, message: 'Mindestens ein Geschäftsjahr weist keinen positiven freien Cashflow aus.'};
  const median = [...values].sort((left, right) => left - right)[1];
  const cashFlow = Math.min(values[0], median);
  const debt = Math.max(0, netDebtPerShare);
  const debtMultiple = debt / cashFlow;
  if (!Number.isFinite(debtMultiple) || debtMultiple > a.maxNetDebtToCashFlow)
    return {state: 'risk', ticker, message: 'Die Nettofinanzschulden übersteigen drei normalisierte Jahres-Cashflows.'};

  const value = Math.max(0, cashFlow / a.discountRate - debt);
  const stressValue = Math.max(0, cashFlow * (1 - a.stressCashFlowCut) / a.stressRate - debt);
  const maxPrice = stressValue * (1 - a.safetyMargin);
  if (![value, stressValue, maxPrice].every(Number.isFinite)) return pending('Die Bewertungsrechnung ist mit diesen Beträgen nicht darstellbar.');
  const candidate = price <= maxPrice;
  return {
    state: candidate ? 'candidate' : 'watch', ticker, source, price, cashFlow, debtMultiple, value, stressValue, maxPrice,
    message: candidate ? 'Kurs liegt innerhalb der Sicherheitsmarge.' : 'Kurs liegt über der Preisgrenze des Modells.',
  };
}
