import {quote} from './daytrading_kern.js';

// Der letzte Handel bestätigt nicht das Alter eines zuvor abgerufenen Buchkurses.
export function liveQuote(q, now = Date.now()) {
  quote(q, now);
  if (!Number.isFinite(q.bookRequestedAt) || now - q.bookRequestedAt > 10000 || q.bookRequestedAt > now + 1000)
    throw Error('Buchkurs fehlt oder ist veraltet. Auf einen neuen Abruf warten.');
  return q;
}

// Retry-After kann Sekunden oder ein HTTP-Datum enthalten. Parallele Antworten dürfen nie verkürzen.
export function retryDeadline(value, now = Date.now(), previous = 0) {
  const text = String(value ?? '').trim(), seconds = Number(text);
  let requested = text && Number.isFinite(seconds) ? (seconds >= 0 ? now + seconds * 1000 : NaN) : Date.parse(text);
  if (!Number.isFinite(new Date(requested).getTime())) requested = NaN;
  // Ohne lesbare gültige Frist vorsichtiger fünf Minuten warten.
  return Math.max(Number.isFinite(previous) ? previous : 0,
    now + (Number.isFinite(requested) ? 60000 : 300000), Number.isFinite(requested) ? requested : 0);
}
