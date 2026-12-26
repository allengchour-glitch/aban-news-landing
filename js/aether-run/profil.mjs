// Aether Run 3D – Profil: Rekorde je Stufe, Geist der Bestleistung,
// Wochen-Distanz und Einstellungen. Alles lokal auf dem Gerät –
// keine Server-Zahlen, keine Vermischung mit Neon-Flug-Fortschritt.
// Die Speicher-Schicht ist injizierbar (localStorage im Browser,
// Fake in den Node-Tests); kaputte Stände fallen ehrlich auf 0 zurück.

import { STUFEN, wochenSchluessel } from './kern.mjs?v=1';

export const SPEICHER_KEY = 'aether-run-3d-v1';

export function standardProfil() {
  const beste = {};
  for (const k of Object.keys(STUFEN)) beste[k] = { distanz: 0, punkte: 0 };
  return {
    beste,
    geister: {}, // stufe -> { distanz, proben: [[t, spur, y, haltung], ...] }
    woche: { schluessel: '', meter: 0 },
    einstellungen: { ton: true, tippzonen: true, neigung: false },
  };
}

function istZahl(x) { return typeof x === 'number' && Number.isFinite(x) && x >= 0; }

export function ladeProfil(speicher) {
  try {
    const roh = speicher.getItem(SPEICHER_KEY);
    if (!roh) return standardProfil();
    const p = JSON.parse(roh);
    const ok = standardProfil();
    if (p && typeof p === 'object') {
      for (const k of Object.keys(STUFEN)) {
        const b = p.beste && p.beste[k];
        if (b && istZahl(b.distanz) && istZahl(b.punkte)) ok.beste[k] = { distanz: b.distanz, punkte: b.punkte };
      }
      if (p.geister && typeof p.geister === 'object') {
        for (const k of Object.keys(STUFEN)) {
          const g = p.geister[k];
          if (g && istZahl(g.distanz) && Array.isArray(g.proben)) ok.geister[k] = g;
        }
      }
      if (p.woche && typeof p.woche.schluessel === 'string' && istZahl(p.woche.meter)) {
        ok.woche = { schluessel: p.woche.schluessel, meter: p.woche.meter };
      }
      if (p.einstellungen && typeof p.einstellungen === 'object') {
        for (const s of ['ton', 'tippzonen', 'neigung']) {
          if (typeof p.einstellungen[s] === 'boolean') ok.einstellungen[s] = p.einstellungen[s];
        }
      }
    }
    return ok;
  } catch {
    return standardProfil();
  }
}

export function speichereProfil(profil, speicher) {
  try {
    speicher.setItem(SPEICHER_KEY, JSON.stringify(profil));
    return true;
  } catch {
    return false; // Speicher voll/blockiert – das Spiel läuft trotzdem.
  }
}

// Vermerkt einen beendeten Lauf. Liefert { rekordDistanz, rekordPunkte }.
export function vermerkeLauf(profil, lauf, datum = new Date()) {
  const { stufe, distanz, punkte, proben } = lauf;
  if (!STUFEN[stufe]) throw new Error('unbekannte Stufe: ' + stufe);
  const best = profil.beste[stufe];
  const rekordDistanz = distanz > best.distanz;
  const rekordPunkte = punkte > best.punkte;
  if (rekordDistanz) {
    best.distanz = distanz;
    // Geist = die Eingabe-/Positions-Spur genau dieses Rekordlaufs.
    profil.geister[stufe] = { distanz, proben: proben || [] };
  }
  if (rekordPunkte) best.punkte = punkte;
  const schluessel = wochenSchluessel(datum);
  if (profil.woche.schluessel !== schluessel) {
    profil.woche = { schluessel, meter: 0 };
  }
  profil.woche.meter += Math.floor(distanz);
  return { rekordDistanz, rekordPunkte };
}
