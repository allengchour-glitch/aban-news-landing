import {test} from 'node:test';
import assert from 'node:assert/strict';
import {liveQuote, retryDeadline} from './daytrading_live.js';
const now = Date.UTC(2026, 10, 14), q = {bid: 100, ask: 101, time: now, bookRequestedAt: now};
test('Neuer Handelszeitstempel macht einen alten Buchabruf nicht frisch', () => {
  assert.throws(() => liveQuote({...q, bookRequestedAt: now - 10001}, now), /Buchkurs/);
  assert.equal(liveQuote({...q, bookRequestedAt: now - 10000}, now).bid, 100);
});
test('Fehlender oder zukünftiger Buchzeitpunkt wird abgewiesen', () => {
  for (const t of [undefined, NaN, Infinity, now + 1001]) assert.throws(() => liveQuote({...q, bookRequestedAt: t}, now));
});
test('Längere parallele Drosselungsfrist bleibt erhalten', () => {
  const first = retryDeadline('300', now);
  assert.equal(retryDeadline('120', now + 5, first), now + 300000);
  assert.equal(retryDeadline('600', now + 5, first), now + 600005);
});
test('HTTP-Datum und ungültige Retry-After-Werte werden korrekt behandelt', () => {
  assert.equal(retryDeadline(new Date(now + 120000).toUTCString(), now), now + 120000);
  for (const v of ['', null, 'ungültig', '-1', 'Infinity', '1e99'])
    assert.equal(retryDeadline(v, now), now + 300000);
  assert.equal(retryDeadline(new Date(now - 1000).toUTCString(), now), now + 60000);
});
