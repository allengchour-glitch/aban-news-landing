/**
 * Fracht-Messung, reine Logik: Stimmt der hinterlegte Einstand mit der echten Fracht des Lieferanten überein, und trägt der geplante Preis?
 * Kein Netz, keine Umgebung (Test: automation/cj_fracht_messen_test.mjs).
 *
 * WARUM: Der Einstand im Shop rechnet die Fracht mit einer Formel, die nur bis 1,25 kg gemessen ist (3.40 + 16.30 je kg). Schwere Ware
 * (Hanteln, Sets) war darum am 27.12.2026 nicht beurteilbar.
 */
import { cjNummer } from './cj_wache.mjs';

/** Wie tools/marge_wahrheit.py und preis_verlustschutz.py: Gebühr 2,9 % + 0.30, Währung 1,5 %, 15 % Rabatt-Reserve, Gratisversand. */
export const REGEL = Object.freeze({ gebuehr: 0.029, fix: 0.30, waehrung: 0.015, rabatt: 0.15 });
const cent = (n) => Math.round(n * 100) / 100;

/** Kleinster Preis ohne Verlust, auch mit 15 % Rabatt und Gratisversand. */
export const mindestpreis = (einstand, r = REGEL) => cent((einstand + r.fix) / (1 - r.gebuehr - r.waehrung) / (1 - r.rabatt));
/** Was bei vollem Preis und Gratisversand bleibt. */
export const gewinn = (preis, einstand, r = REGEL) => cent(preis * (1 - r.gebuehr - r.waehrung) - r.fix - einstand);

/** Auftrag prüfen: [{v:'Variantennummer', preis:Zahl}] ohne Doppel. Fremde Felder (z. B. ein Einkaufspreis) sind ein Fehler: das Repo ist öffentlich. */
export function auftragLesen(roh) {
  if (!Array.isArray(roh) || !roh.length) throw new Error('AUFTRAG: leere oder fehlende Liste');
  const gesehen = new Set();
  return roh.map((x) => {
    const zuviel = Object.keys(x || {}).filter((k) => k !== 'v' && k !== 'preis');
    if (zuviel.length) throw new Error(`AUFTRAG: unerlaubtes Feld «${zuviel[0]}» (keine Einkaufspreise ins öffentliche Repo)`);
    if (!/^\d{10,20}$/.test(String(x.v)) || !(Number(x.preis) > 0)) throw new Error(`AUFTRAG: Eintrag ungültig (${String(x?.v).slice(0, 24)})`);
    if (gesehen.has(x.v)) throw new Error(`AUFTRAG: doppelt (${x.v})`);
    gesehen.add(x.v);
    return { v: String(x.v), preis: Number(x.preis) };
  });
}

/** CJ-Ausführung zur Shop-SKU, nur bei genauem Treffer. Kein Treffer = null (nie die erste nehmen). */
export function cjAusfuehrung(sku, cjVarianten) {
  const s = cjNummer(sku).toLowerCase();
  if (!s) return null;
  return (cjVarianten || []).find((x) => String(x.variantSku || '').toLowerCase() === s || String(x.vid || '').toLowerCase() === s) || null;
}

/** Eine Anfrage je Gewicht: gleiche Ware, gleiches Gewicht, gleiche Fracht. @returns Map Gewicht → vid */
export function messgewichte(zeilen) {
  const m = new Map();
  for (const z of zeilen) { const g = Number(z.gewichtG); if (Number.isFinite(g) && g > 0 && z.vid && !m.has(g)) m.set(g, String(z.vid)); }
  return m;
}

/**
 * Urteil über eine Ausführung.
 * ok = der geplante Preis trägt die GEMESSENEN Kosten samt 15 % Rabatt · knapp = nur ohne Rabatt · verlust · nicht_lieferbar · unbekannt (nie als ok werten)
 */
export function urteil({ preis, wareUsd, frachtUsd, kurs, lieferbar, hinterlegt }) {
  if (lieferbar === false) return { urteil: 'nicht_lieferbar' };
  if (!(wareUsd > 0) || !(frachtUsd > 0) || !(kurs > 0)) return { urteil: 'unbekannt' };
  const einstand = cent((wareUsd + frachtUsd) * kurs), rest = gewinn(preis, einstand);
  return {
    urteil: preis >= mindestpreis(einstand) - 1e-9 ? 'ok' : rest > 0 ? 'knapp' : 'verlust',
    einstand, gewinn: rest, mindest: mindestpreis(einstand),
    ...(hinterlegt > 0 ? { verhaeltnis: Math.round((einstand / hinterlegt) * 100) / 100 } : {}),
  };
}
