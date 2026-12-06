// zahlen_wache.mjs — ERFUNDENE ZAHLEN in KI-Produkttexten (06.12.2026), rein, ohne Netz, ohne Importe (damit der Selbsttest eine mutierte Kopie an anderem Pfad prüfen kann).
//
// Anlass: Kimi k2.6 (bezahlte Reserve der Textkette) schrieb im Bake-off am 06.12. «Sie wird mit einer CR2032-Knopfzelle (DC 3 V) betrieben», obwohl die Features nur
// «Working voltage: DC3V» nennen — eine erfundene Angabe, und «NICHTS erfinden» ist die oberste Regel des Prompts. Ein Modell kann eine Prompt-Regel ignorieren, eine Prüfung nicht
// (Lehre messSicher/wirkSicher, 04.09.): Jede Zahl im Ergebnis muss in Name oder Features stehen — oder eine exakte Zehnerpotenz-Umrechnung davon sein (0,6 kg → 600 g, 22,5 cm → 225 mm).
//
// Was zählt: Zahlen in Titel und sichtbarem Text (Tags weg), Dezimalkomma und -punkt gleich, Zahlen in Codes zählen mit («CR2032» liefert 2032, steht der Code in der Quelle, ist 2032 belegt).
// Was nicht zählt: die 1 («1 Stück», «1 x»). Ohne Quelle (leer) prüft nichts — die Prüfung kann nur am echten Prompt hängen (quelleAusPrompt).

const ZAHL_RE = /\d+(?:[.,]\d+)?/g;
const FAKTOREN = [1, 10, 100, 1000, 0.1, 0.01, 0.001];

const zahlWert = (s) => { const n = Number(String(s).replace(',', '.')); return Number.isFinite(n) ? n : null; };
// Gleichheit mit Rundungstoleranz (0.6 × 1000 = 600.0000000000001)
const gleich = (a, b) => Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a), Math.abs(b));
const klartext = (s) => String(s || '').replace(/<[^>]+>/g, ' ').replace(/&nbsp;|&#160;/g, ' ').replace(/&amp;/g, '&');

export function zahlenIn(text) {
  const aus = [];
  for (const m of String(text || '').matchAll(ZAHL_RE)) { const w = zahlWert(m[0]); if (w != null) aus.push({ roh: m[0], wert: w }); }
  return aus;
}

// Ergebnisobjekt {title, html} gegen die Quelle: Liste der Zahlen (wie geschrieben), die weder in der Quelle noch als Zehnerpotenz davon stehen. Leere Quelle → [] (Prüfung aus).
export function erfundeneZahlen(o, quelle) {
  if (!o || !String(quelle || '').trim()) return [];
  const q = zahlenIn(quelle).map(z => z.wert);
  const gefunden = [], gesehen = new Set();
  for (const z of zahlenIn(klartext(o.title) + ' ' + klartext(o.html))) {
    if (gleich(z.wert, 1)) continue;                       // «1 Stück», «1 x» — kein Faktum
    if (gesehen.has(z.roh)) continue;
    const belegt = q.some(s => FAKTOREN.some(f => gleich(z.wert, s * f)));
    if (!belegt) { gefunden.push(z.roh); gesehen.add(z.roh); }
  }
  return gefunden;
}

// Die Produktdaten stehen im Importer-Prompt GANZ HINTEN (cj_copy_prompt.mjs, wegen des Prompt-Caches): alles nach der letzten «PRODUKTDATEN»-Zeile. Fehlt die Marke → '' (Prüfung aus).
export function quelleAusPrompt(prompt) {
  const p = String(prompt || ''), i = p.lastIndexOf('PRODUKTDATEN');
  return i < 0 ? '' : p.slice(i).replace(/^PRODUKTDATEN[^\n]*\n/, '').replace(/\nAntworte jetzt mit dem JSON[^\n]*$/, '');
}

// Zusatz für die zweite Anfrage, wenn Zahlen nicht belegt sind
export const zahlenHinweis = (liste) => `\n\nACHTUNG: Im vorigen Entwurf standen Zahlen, die NICHT in den Produktdaten stehen (${liste.join(', ')}). Schreibe den Text neu und nenne nur Zahlen und Angaben aus den Produktdaten (oder ihre exakte Umrechnung). Gleiche Form, nur das JSON.`;
