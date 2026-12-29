// laengenspanne.mjs — aus «Length: Short (40cm<length≤50cm)» machte unser Tag-Entferner «Short (40cm», und die Text-KI schrieb «Länge 40 cm» (29.12.2026).
//
// CJ liefert die Längenklasse mit offenen Spitzklammern, oft schon als kaputtes HTML: «(40cm \n <length ≤="" 50cm)<="" p="">». replace(/<[^>]+>/g) löscht die obere Grenze samt Rest der Zeile.
// Gemessen am 28.12.: 682 von 16'271 Kleidungstexten nennen genau 40, 50, 65, 80 oder 100 cm. Hier wird die Spanne VOR dem Entfernen der Tags gerettet.
const SPANNE = /(\d+(?:[.,]\d+)?)\s*cm\s*(?:<|&lt;)\s*(?:[a-z]+\s+){0,2}length\s*(?:≤|<=|&le;|&lt;=?|<)\s*(?:="")?\s*(\d+(?:[.,]\d+)?)\s*cm\s*\)?\s*(?:="")?\s*(?:<[a-z]*=""[^>]*>)?/giu;
const OFFEN = /(\d+(?:[.,]\d+)?)\s*cm\s*(?:<|&lt;)\s*(?:[a-z]+\s+){0,2}length\s*\)?(?:\s*>)?/giu;
/** Lieferantentext mit geretteten Längenspannen: «Short (40 to 50 cm) », «Extended (more than 100 cm) » */
export const laengeHeil = t => String(t || '').replace(SPANNE, '$1 to $2 cm) ').replace(OFFEN, 'more than $1 cm) ');
