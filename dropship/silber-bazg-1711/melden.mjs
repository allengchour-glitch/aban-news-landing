#!/usr/bin/env node
// Meldung nach einem Lauf des Silber-Wächters (Workflow silber-waechter.yml) im Protokoll. Reiner Kern + kleiner Aufrufer.
// Eingabe (Umgebung): LISTE (liste.json des Laufs), LEDGER (ledger.txt des Laufs), APPLY_RC (Exit-Code des Schreibschritts, leer = nicht gelaufen),
//   LISTE_RC (Exit-Code des Lesens), MODUS ('live' | 'lesen'), LAUFLINK, ALWAYS_NOTIFY=1.
// Gemeldet wird nur bei Treffern oder einem Fehler (keine Meldung an ruhigen Tagen).
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

/** Rücknahme eines Wächter-Laufs: die Sicherung dieses Laufs liegt nur als Artefakt, NICHT im Repo (der Standard von apply.mjs liest die Sicherung vom 17.11.). */
export const RUECKNAHME = 'Rücknahme: 1) dropship/SILBER-WAECHTER-FREI.txt löschen (sonst entwirft der Wächter morgen wieder), 2) Artefakt «silber-waechter-protokoll» des Laufs herunterladen, 3) SICHERUNG=<Pfad>/silber-sicherung.json ZURUECK=1 LIVE=1 node dropship/silber-bazg-1711/apply.mjs (ONLY=<handle,…> für einzelne Produkte; ohne SICHERUNG würde die Sicherung vom 17.11. mit 411 Produkten gelesen), 4) Fehltreffer in dropship/silber-bazg-1711/ausnahmen.json eintragen.';
const kurz = (liste, n = 8) => (liste?.eintraege || []).slice(0, n).map((e) => e.handle).join(', ') + ((liste?.eintraege?.length || 0) > n ? ` … (+${liste.eintraege.length - n})` : '');

/** Rückgabe {senden, text, rot}. `rot` = der Lauf soll rot enden (Fehler). */
export function meldung({ liste, ledgerZeilen = [], listeRc = '', applyRc = '', modus = 'lesen', lauflink = '', immer = false, freigabe = false }) {
  const anzahl = Number(liste?.anzahl ?? (liste?.eintraege || []).length ?? 0) || 0;
  const zeile = (art) => ledgerZeilen.filter((z) => String(z).split('|')[1] === art);
  const fehler = zeile('FEHLER').length + zeile('ABWEICHUNG').length;
  const link = lauflink ? `\n${lauflink}` : '';
  // Fehlt sowohl der Exit-Code des Lesens als auch die Liste, ist der Schritt gar nicht gelaufen (Checkout, Node oder Pfade ausgefallen): das ist ein Fehler, kein ruhiger Tag.
  if (listeRc === '' && !liste) return { senden: true, rot: true, text: `Silber-Wächter: FEHLER, der Katalog wurde nicht gelesen (kein Ergebnis des Lese-Schritts; ein früherer Schritt ist ausgefallen). Es wurde nichts geändert und nichts geprüft.${link}` };
  if (listeRc !== '' && Number(listeRc) !== 0) return { senden: true, rot: true, text: `Silber-Wächter: FEHLER beim Lesen des Katalogs (Exit ${listeRc}). Es wurde nichts geändert.${link}` };
  if (applyRc !== '' && Number(applyRc) !== 0) {
    return { senden: true, rot: true, text: `Silber-Wächter: FEHLER beim Setzen auf Entwurf (Exit ${applyRc}; 2 = Liste unplausibel oder über der Obergrenze, 6 = Rücklesen weicht ab). Treffer: ${anzahl}${anzahl ? ` (${kurz(liste)})` : ''}. Fehler im Protokoll: ${fehler}. Der Lauf ist fortsetzbar.${link}` };
  }
  if (anzahl === 0) return { senden: !!immer, rot: false, text: `Silber-Wächter: in Ordnung, keine neuen Produkte mit Silber-Feingehaltsangabe.${link}` };
  if (modus === 'live') {
    const fertig = zeile('ENTWURF').length;
    if (fertig === 0) return { senden: true, rot: false, text: `Silber-Wächter: ${anzahl} Treffer, aber keiner wurde auf Entwurf gesetzt (alle übersprungen: Ausnahmeliste, Status oder Text hat sich geändert): ${kurz(liste)}. Bitte ansehen.${link}` };
    return { senden: true, rot: false, text: `Silber-Wächter: ${fertig} von ${anzahl} neuen Produkten mit Silber-Feingehaltsangabe auf ENTWURF gesetzt (Edelmetallkontrolle): ${kurz(liste)}. ${RUECKNAHME}${link}` };
  }
  return { senden: true, rot: false, text: `Silber-Wächter (nur gelesen${freigabe ? ', Handstart ohne Schreiben' : ', keine Freigabedatei'}): ${anzahl} Produkte mit Silber-Feingehaltsangabe sind aktiv: ${kurz(liste)}. Zum Entwerfen: Handstart mit «schreiben» (nur mit Freigabedatei) oder apply.mjs von Hand.${link}` };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const E = process.env;
  const liste = E.LISTE && existsSync(E.LISTE) ? JSON.parse(readFileSync(E.LISTE, 'utf8')) : null;
  const ledgerZeilen = E.LEDGER && existsSync(E.LEDGER) ? readFileSync(E.LEDGER, 'utf8').split('\n').filter(Boolean) : [];
  const m = meldung({ liste, ledgerZeilen, listeRc: E.LISTE_RC ?? '', applyRc: E.APPLY_RC ?? '', modus: E.MODUS || 'lesen', lauflink: E.LAUFLINK || '', immer: E.ALWAYS_NOTIFY === '1', freigabe: E.FREIGABE === '1' });
  console.log(m.text);
  if (!m.senden) console.log('Nichts zu melden.');
  process.exit(m.rot ? 1 : 0);
}
