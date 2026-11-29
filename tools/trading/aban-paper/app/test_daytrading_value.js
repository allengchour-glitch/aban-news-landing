import assert from 'node:assert/strict';
import {test} from 'node:test';
import {valueReview} from './daytrading_value.js';

// Synthetische Zahlen ohne Zuordnung zu einem realen Unternehmen.
const now = Date.parse('2026-11-28T22:00:00Z');
const archive = '/Archives/edgar/data/999999/000000000026000001/example-20251231.htm';
const assessment = {
  ticker: 'RXQ', filingUrl: 'https://www.sec.gov' + archive, filedOn: '2026-03-01', netDebtPerShare: 2,
  price: 17.25, priceDate: '2026-11-27', businessReviewed: true,
  cashFlows: [
    {endedOn: '2025-12-31', usdPerShare: 5},
    {endedOn: '2024-12-31', usdPerShare: 4},
    {endedOn: '2023-12-31', usdPerShare: 3},
  ],
};

test('Sicherheitsmarge bewertet den Stresswert und berücksichtigt Schulden', () => {
  const copy = structuredClone(assessment);
  const result = valueReview(assessment, now);
  assert.equal(result.state, 'candidate');
  assert.equal(result.cashFlow, 4);
  assert.equal(result.value, 38);
  assert.equal(result.stressValue, 23);
  assert.equal(result.maxPrice, 17.25);
  assert.equal(valueReview({...assessment, price: 17.251}, now).state, 'watch');
  assert.deepEqual(assessment, copy);
});

test('Schwächerer jüngster Cashflow senkt die Bewertung; negative Nettoschulden erhöhen sie nicht', () => {
  const updated = structuredClone(assessment);
  updated.cashFlows[0].usdPerShare = 2;
  updated.netDebtPerShare = -5;
  const result = valueReview(updated, now);
  assert.equal(result.state, 'watch');
  assert.equal(result.cashFlow, 2);
  assert.equal(result.value, 20);
});

test('Fehlende Geschäftsprüfung, Kurs- und Berichtsdaten sperren den Prüfkandidaten', () => {
  for (const update of [
    {businessReviewed: false}, {price: 0}, {price: 1, priceDate: '2026-11-23'},
    {priceDate: '2026-11-29'}, {priceDate: '2026-11-31'}, {filedOn: '2025-02-28'},
    {filedOn: '2026-11-30'}, {cashFlows: []}, {netDebtPerShare: NaN},
    {cashFlows: [assessment.cashFlows[0], assessment.cashFlows[0], assessment.cashFlows[2]]},
    {cashFlows: assessment.cashFlows.map((row, index) => ({...row, endedOn: `${2024 - index}-12-31`}))},
  ]) assert.equal(valueReview({...assessment, ...update}, now).state, 'unconfirmed');
  assert.equal(valueReview({...assessment, priceDate: '2026-11-24'}, now).state, 'candidate');
});

test('Quelle ist eine direkte SEC-Datei; SEC-Viewer wird zum Dokument normalisiert', () => {
  for (const filingUrl of ['javascript:alert(1)', 'https://www.sec.gov.example.org' + archive,
    'https://user@www.sec.gov' + archive, 'http://www.sec.gov' + archive,
    'https://www.sec.gov/ix?doc=https://other.example' + archive]) {
    assert.equal(valueReview({...assessment, filingUrl}, now).state, 'unconfirmed');
  }
  const filingUrl = 'https://www.sec.gov/ix?doc=' + encodeURIComponent(archive);
  assert.equal(valueReview({...assessment, filingUrl}, now).source, assessment.filingUrl);
});

test('Schuldenlast und verlustreiche Jahre können niedrige Kurse ausschließen', () => {
  assert.equal(valueReview({...assessment, price: 1, netDebtPerShare: 12}, now).state, 'candidate');
  assert.equal(valueReview({...assessment, price: 1, netDebtPerShare: 12.001}, now).state, 'risk');
  const negative = structuredClone(assessment);
  negative.cashFlows[2].usdPerShare = -0.1;
  assert.equal(valueReview(negative, now).state, 'risk');
});
