/**
 * Sterne, die Google und ChatGPT nicht sehen — reine Regeln, kein Netz.
 *
 * WARUM (GEMESSEN 1.1.2027 an der Wasserwellen-Lampe): Die Produktseite zeigt im HTML ein
 * echtes Judge.me-Badge mit `data-average-rating="4.25" data-number-of-reviews="8"`, aber
 * der strukturierte Datenblock (JSON-LD, Typ ProductGroup) trägt KEIN `aggregateRating`.
 * Suchmaschinen und KI-Einkaufshilfen lesen diesen Block. Echter Sozialbeweis verpufft also,
 * obwohl er im Shop liegt.
 *
 * Dieses Werkzeug misst nur: wie viele aktive Produkte Bewertungen haben, und ob deren Seite
 * das Rating strukturiert ausgibt. Es ändert nichts.
 */

/** Judge.me-Metafeld `judgeme.review_widget_data` → {a: Schnitt, c: Anzahl} oder null. */
export function bewertung(json) {
  let d;
  try { d = typeof json === 'string' ? JSON.parse(json) : json; } catch { return null; }
  // NaN scheitert an den Vergleichen — eine eigene Finite-Pruefung waere gleichwertig.
  const c = Number(d?.number_of_reviews), a = Number(d?.average_rating);
  return c > 0 && a > 0 ? { a, c } : null;
}

/** Zaehlt ein Rating-Objekt? Nur wenn es einen Wert traegt. */
function echtesRating(r) {
  // Bei allem ausser einem Objekt ist ratingValue undefined, also NaN — kein Typtest noetig.
  return !!r && Number(r?.ratingValue) > 0;
}

/**
 * Was trägt die Seite? Nur was wirklich dasteht, nichts geraten.
 * `html` ist der Quelltext der Produktseite.
 */
export function seitenBefund(html) {
  const s = String(html || '');
  // Das Badge steht auch in einer CSS-Regel (`[data-average-rating="0.00"]`) — darum zählt
  // nur ein Treffer, dem unmittelbar `data-number-of-reviews` folgt: das ist das echte Badge.
  const badge = /data-average-rating="([0-9.]+)"\s+data-number-of-reviews="(\d+)"/.exec(s);
  let rating = false;
  for (const m of s.matchAll(/<script[^>]*application\/ld\+json[^>]*>([\s\S]*?)<\/script>/gi)) {
    let o; try { o = JSON.parse(m[1].trim()); } catch { continue; }
    for (const x of (Array.isArray(o) ? o : [o])) {
      if (!x || typeof x !== 'object') continue;
      const t = x['@type'];
      if (t === 'Product' || t === 'ProductGroup') {
        // Ein leeres `aggregateRating: {}` ist für Google wertlos — es zaehlt nur mit Wert.
        if (echtesRating(x.aggregateRating)) rating = true;
        for (const v of (x.hasVariant || [])) if (v && echtesRating(v.aggregateRating)) rating = true;
      }
    }
  }
  // 🚨 Ein Messgeraet, das nur «gefunden / nicht gefunden» kennt, meldet eine Fehlerseite wie
  // eine Seite ohne Badge (GEMESSEN 1.1.2027: 30 von 30 «kein Badge», obwohl das Badge dasteht).
  // Darum: eine echte Produktseite traegt immer die Judge.me-Dateien UND einen JSON-LD-Block.
  const echt = s.includes('judge.me') && /application\/ld\+json/i.test(s) && s.length > 50000;
  return {
    echt,
    bytes: s.length,
    badge: badge ? { a: Number(badge[1]), c: Number(badge[2]) } : null,
    aggregateRating: rating,
  };
}

/**
 * Urteil je Produkt. `b` ist die Bewertung aus dem Metafeld, `s` der Seitenbefund (oder null,
 * wenn die Seite nicht gelesen wurde).
 */
export function urteil(b, s) {
  if (!b) return { art: 'ohne-bewertung', text: 'keine Bewertung im Shop' };
  if (!s) return { art: 'ungemessen', text: `${b.c} Bewertungen, Seite nicht gelesen` };
  // Keine echte Produktseite (Fehler- oder Abwehrseite mit HTTP 200): kein Urteil, kein Befund.
  if (s.echt === false) return { art: 'ungemessen', text: `${b.c} Bewertungen, keine echte Produktseite (${s.bytes} Byte)` };
  if (s.aggregateRating) return { art: 'in-ordnung', text: 'Rating steht im strukturierten Block' };
  if (!s.badge) return { art: 'badge-fehlt', text: `${b.c} Bewertungen im Shop, aber kein Badge auf der Seite` };
  return { art: 'befund', text: `${b.c} Bewertungen (${b.a}) sichtbar, aber nicht im strukturierten Block` };
}

/**
 * Shopifys Standard-Metafelder `reviews.rating` (Typ rating: {value,scale_min,scale_max})
 * und `reviews.rating_count` (Zahl) → {a, c} oder null.
 * Genau die liest Shopifys eingebauter `structured_data`-Filter für `aggregateRating`.
 */
export function sterneMetafeld(ratingJson, countWert) {
  let a = null;
  if (ratingJson != null && ratingJson !== '') {
    try {
      const d = typeof ratingJson === 'string' ? JSON.parse(ratingJson) : ratingJson;
      // `JSON.parse('4.5')` gelingt und ergibt eine Zahl, kein Objekt — dann gibt es kein
      // `.value`, und der catch-Zweig greift nie. Beide Formen hier behandeln.
      const v = Number(typeof d === 'object' && d !== null ? d.value : d);
      if (v > 0) a = v;
    } catch {
      // Ein reiner Zahlwert ohne JSON-Huelle zaehlt auch.
      const v = Number(ratingJson);
      if (v > 0) a = v;
    }
  }
  const c = Number(countWert);
  return a !== null && c > 0 ? { a, c } : null;
}

/** Vergleicht Judge.mes Daten mit den Shopify-Standardfeldern. */
export function feldUrteil(jm, std) {
  if (!jm) return 'ohne-bewertung';
  if (!std) return 'standardfeld-leer';
  if (std.c !== jm.c) return 'standardfeld-veraltet';
  return 'standardfeld-gesetzt';
}
