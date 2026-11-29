import {valueReview} from './daytrading_value.js';

const el = id => document.getElementById('value-' + id);
const money = new Intl.NumberFormat('de-CH', {style: 'currency', currency: 'USD', maximumFractionDigits: 4});
const form = el('form');

form.addEventListener('submit', event => {
  event.preventDefault();
  const result = valueReview({
    ticker: el('ticker').value,
    filingUrl: el('source').value,
    filedOn: el('filed-on').value,
    cashFlows: [0, 1, 2].map(index => ({endedOn: el('year-' + index).value, usdPerShare: el('flow-' + index).valueAsNumber})),
    netDebtPerShare: el('debt').valueAsNumber,
    price: el('price').valueAsNumber,
    priceDate: el('price-date').value,
    businessReviewed: el('reviewed').checked,
  });
  const label = {candidate: 'Prüfkandidat', watch: 'Weiter beobachten', risk: 'Risiko prüfen', unconfirmed: 'Angaben prüfen'}[result.state];
  el('status').textContent = (result.ticker ? result.ticker + ' · ' : '') + label + ' · ' + result.message;
  const hasFigures = result.state === 'candidate' || result.state === 'watch';
  el('figures').hidden = !hasFigures;
  if (hasFigures) {
    for (const [id, value] of Object.entries({normalized: result.cashFlow, base: result.value, stress: result.stressValue, ceiling: result.maxPrice})) {
      el(id).textContent = money.format(value);
    }
  }
});

form.addEventListener('input', () => {
  el('figures').hidden = true;
  el('status').textContent = 'Berechne die Bewertung mit den aktuellen Angaben.';
});
