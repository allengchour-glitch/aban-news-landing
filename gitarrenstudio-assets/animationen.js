/* Gitarrenstudio – Animations-Kern (NEU, von Muse, 26.12.2026)
 * Original geschrieben, keine Repo-Datei kopiert. Stellt die Timing-Regeln
 * bereit, die der Besitzer verlangt, als kleine, testbare Bausteine, die
 * Daniels vorhandene Module (bewegung.js, mitspielhand.js, zeitlupe.js)
 * aufrufen KÖNNEN – Integration steht aus (siehe BERICHT.md, Kapitel Animationen).
 *
 * Regeln:
 *  1. Finger setzen VOR dem Schlag auf (Vorlauf), Wechsel ohne Teleport:
 *     Fingerposition wird über den Vorlauf interpoliert (easeInOut).
 *  2. Anschlag trifft den Beat: Zeitbasis ist eine einzige Uhr (performance.now
 *     oder AudioContext.currentTime), Anschlag-Zeitpunkt = Beat-Zeitpunkt.
 *  3. Saiten schwingen aus wie der Ton: Amplitude ~ exp(-t/tau), tau je Saite
 *     (tiefe Saiten länger), Frequenz = echte Saitenfrequenz (Standardstimmung).
 *  4. Atmung/Kopf: langsame, dezente Sinus-Bewegung, pausiert bei Reduced Motion.
 *  5. Alles über requestAnimationFrame + Transform-Werte (kein Layout-Thrashing).
 */
'use strict';

/* Standardstimmung, tiefe E-Saite zuerst (Hz, GEMESSEN an der Stimmton-Tabelle) */
const SAITEN_HZ = [82.41, 110.0, 146.83, 196.0, 246.94, 329.63];
/* Ausklingzeit tau (s) je Saite: tief klingt länger nach – SETZUNG, am Gerät zu prüfen */
const SAITEN_TAU = [1.6, 1.4, 1.2, 1.0, 0.85, 0.7];

const reduzierteBewegung = () =>
  typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches;

/** Dauer eines Schlags in ms bei gegebener BPM. */
function schlagMs(bpm) {
  if (!Number.isFinite(bpm) || bpm <= 0) throw new Error('BPM ungültig');
  return 60000 / bpm;
}

/** Vorlauf für Finger: max. 180 ms, höchstens 25 % eines Schlags – Finger sind
 *  vor dem Anschlag da, aber die Bewegung bleibt sichtbar statt hektisch. */
function fingerVorlaufMs(bpm) {
  return Math.min(180, schlagMs(bpm) * 0.25);
}

/** Interpolation 0→1 mit weichem Anfang/Ende (kein Ruckeln, kein Sliden am Ende). */
function easeInOut(t) {
  const x = Math.min(1, Math.max(0, t));
  return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
}

/** Fingerposition zwischen zwei Griffen zur Zeit t (0..1 des Vorlaufs).
 *  griffA/griffB: Arrays mit Bund je Saite (0 = leer, -1 = nicht gespielt).
 *  Gibt Zwischenpositionen zurück – der Aufrufer setzt sie als Transform/3D-Pose,
 *  statt die Finger hart umzusetzen (kein Teleportieren). */
function fingerZwischen(griffA, griffB, t) {
  if (!Array.isArray(griffA) || !Array.isArray(griffB) || griffA.length !== griffB.length) {
    throw new Error('Griffe müssen gleich lang sein');
  }
  const e = easeInOut(t);
  return griffA.map((bund, i) => bund + (griffB[i] - bund) * e);
}

/** Saiten-Auslenkung t Sekunden nach dem Anschlag (optisches Ausklingen).
 *  saite: 0 = tiefe E … 5 = hohe e. Ergebnis normiert, Start = staerke (0..1). */
function saitenAuslenkung(saite, tSek, staerke = 1) {
  if (saite < 0 || saite > 5) throw new Error('Saite 0..5');
  if (tSek < 0) return 0;
  const tau = SAITEN_TAU[saite];
  return staerke * Math.exp(-tSek / tau) * Math.cos(2 * Math.PI * SAITEN_HZ[saite] * tSek);
}

/** Dezente Atmung: Versatz in Pixeln (Aufrufer nutzt transform: translateY). */
function atmungPx(tSek) {
  if (reduzierteBewegung()) return 0;
  return Math.sin((2 * Math.PI * tSek) / 4.5) * 1.5; /* 4,5-s-Atemzyklus, ±1,5 px */
}

/** Ist der Anschlag auf dem Beat? Toleranz SETZUNG: ±45 ms = «auf dem Beat». */
function aufDemBeat(sollMs, istMs, toleranzMs = 45) {
  return Math.abs(istMs - sollMs) <= toleranzMs;
}

/* Ehrliche Lehrer-Rückmeldungen, wenn die Tonerkennung etwas NICHT sicher
 * unterscheiden kann (keine Fake-Erkennung): Fallback = Selbsteinschätzung
 * oder langsameres Tempo vorschlagen. */
const DANIEL_UNSICHER = [
  'Das konnte ich nicht sicher hören. Spiel die Stelle noch einmal langsam, nur diese zwei Takte.',
  'Ich höre den Rhythmus, aber nicht sicher jeden Bund. Lass uns das Tempo senken und den Wechsel einzeln üben.',
  'Nicht schlimm – wir prüfen es anders: Tippe die Saite an, die du gespielt hast, dann zeige ich dir den Unterschied.',
];

/* ---- Erweiterung 12:35 «alles mögliche Animationen» ---- */

/** Weicher Wert (Tuner-Nadel, Pegel, Fortschritt): nähert sich dem Ziel
 *  exponentiell an statt zu springen. faktor 0..1 je Frame (SETZUNG 0.18). */
function weicherWert(aktuell, ziel, faktor = 0.18) {
  return aktuell + (ziel - aktuell) * Math.min(1, Math.max(0, faktor));
}

/** Metronom-Puls exakt im BPM: Skala für den Takt-Punkt zur Zeit tMs im Schlag.
 *  1.0 am Beat, fällt weich ab; bei Reduced Motion konstant 1 (kein Puls). */
function metronomPuls(bpm, tMs) {
  if (reduzierteBewegung()) return 1;
  const phase = (tMs % schlagMs(bpm)) / schlagMs(bpm);
  return 1 + 0.18 * Math.exp(-phase * 5);
}

/** Taktbalken: Fortschritt 0..1 innerhalb eines Takts (4/4-Default) zur Zeit tMs. */
function taktFortschritt(bpm, tMs, schlaegeProTakt = 4) {
  const gesamt = schlagMs(bpm) * schlaegeProTakt;
  return (tMs % gesamt) / gesamt;
}

/** Akkordwechsel-Voranzeige: Ab wann (Anteil des Takts) der nächste Akkord
 *  eingeblendet wird – SETZUNG: ab 75 % des Takts, damit der Wechsel vorbereitet ist. */
function wechselVoranzeigeAb() { return 0.75; }
function wechselSichtbar(taktAnteil) { return taktAnteil >= wechselVoranzeigeAb(); }

/** Zustandswechsel Daniel (vormachen/zuhoeren/feedback): Überblend-Dauer in ms,
 *  0 bei Reduced Motion (harter, ehrlicher Schnitt statt Bewegung). */
function zustandUebergangMs() { return reduzierteBewegung() ? 0 : 240; }

/** Körperhaltung: Ziel-Neigung (Grad, SETZUNG) – Spielen leicht vor, Erklären aufrecht.
 *  Der Aufrufer interpoliert mit weicherWert() statt zu springen. */
function haltungGrad(zustand) {
  return { spielen: 4, vormachen: 4, zuhoeren: 1, erklaeren: 0, feedback: 0 }[zustand] ?? 0;
}

/** Leistungs-Wache: aus gemessenen Frame-Zeiten entscheiden, ob Effekte
 *  reduziert werden (Ziel Handy flüssig). SETZUNG: Schnitt > 24 ms über
 *  30 Frames = reduzieren (weniger Partikel/Pulse, Kerneffekte bleiben). */
function leistungReduzieren(frameMsListe) {
  if (!Array.isArray(frameMsListe) || frameMsListe.length < 30) return false;
  const schnitt = frameMsListe.reduce((a, b) => a + b, 0) / frameMsListe.length;
  return schnitt > 24;
}

/** Stimmwirbel/Tuner-Moment: Nadelwinkel aus Cent-Abweichung, geklemmt ±50 Cent
 *  → ±40 Grad (SETZUNG), Anzeige danach mit weicherWert() führen. */
function tunerWinkelGrad(cent) {
  const c = Math.max(-50, Math.min(50, cent));
  return c * 0.8;
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { SAITEN_HZ, SAITEN_TAU, schlagMs, fingerVorlaufMs, easeInOut,
    fingerZwischen, saitenAuslenkung, atmungPx, aufDemBeat, DANIEL_UNSICHER,
    weicherWert, metronomPuls, taktFortschritt, wechselSichtbar, wechselVoranzeigeAb,
    zustandUebergangMs, haltungGrad, leistungReduzieren, tunerWinkelGrad };
}
