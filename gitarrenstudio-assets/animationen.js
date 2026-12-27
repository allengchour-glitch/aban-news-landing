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

/* ---- Anatomie & Gesicht (Besitzer 13:17/13:19: «perfekte hände, arme,
 * handgelenke» + «gesicht auch perfekt und kopf und alles») ----
 * EHRLICHKEIT ZUM RIG: Das eigentliche 3D-Rig Daniels liegt in den
 * Bestands-Dateien des Studios (Bewegungs-/Hand-Module) und in Claudes
 * PR #3570 (kurswechsel.js, Finger-Lift) – hier wird NICHT behauptet,
 * welche Knochen das Modell hat. Dieses Modul liefert die anatomischen
 * SOLL-Werte und Prüf-Funktionen als Parameter, die ein Renderer auf
 * seine vorhandenen Knoten abbildet:
 *  - Hat das Rig Finger-Glieder (Grund/Mitte/Ende), gelten die Posen unten.
 *  - Hat es nur einen Kiefer-Knoten, gilt die Kiefer-Annäherung beim Sprechen
 *    (sprechMund) – KEINE Lippensynchron-Behauptung.
 *  - Fehlt ein Knoten (z. B. Augenlider), ist die zugehörige Funktion der
 *    Soll-Wert für den Tag, an dem das Rig ihn bekommt – Grenze im Bericht.
 * Fein-Clipping am echten Rendering entscheidet nur das Auge (Geräte-Test). */

/* Gelenk-Grenzen in Grad [min, max] – anatomisch plausibel, keine Überstreckung. */
const GELENK_GRENZEN = {
  griffHandgelenkBeugung: [-15, 25],   // weitgehend neutral, kein «Schwanenhals»
  griffHandgelenkSeite: [-10, 10],
  fingerGrundgelenk: [0, 90],
  fingerMittelgelenk: [0, 100],
  fingerEndgelenk: [0, 70],
  daumenBeugung: [0, 50],
  schlagHandgelenkBeugung: [-20, 20],
  schlagHandgelenkNachlauf: [0, 8],    // Follow-Through in Grad
  ellbogenBeugung: [15, 120],
  schulterHeben: [0, 8],               // Schulter bleibt unten (max. 8° «Heben»)
  kopfNicken: [-12, 18],
  kopfDrehen: [-55, 55],
  kopfNeigen: [-18, 18],
  kieferOeffnung: [0, 1],              // normiert
  halsVerzoegerungMs: [40, 90],        // Hals folgt dem Kopf minimal verzögert
};

/* Griff-Posen (Soll): Winkel je Finger [grund, mittel, ende] in Grad,
 * Daumen hinter dem Hals gegenüber Zeige-/Mittelfinger, Handgelenk neutral.
 * Em: Mittel A-Saite Bund 2, Ring D-Saite Bund 2 (Standardgriff, Kurs-Material).
 * Am: Zeige B-Saite Bund 1, Mittel D-Saite Bund 2, Ring G-Saite Bund 2. */
const GRIFF_POSEN = {
  Em: { handgelenk: 5, daumen: { position: 'hinter-hals', gegenueber: 'mittel', beugung: 15 },
    finger: { zeige: [8, 10, 5], mittel: [55, 40, 20], ring: [55, 40, 20], klein: [20, 15, 10] } },
  Am: { handgelenk: 5, daumen: { position: 'hinter-hals', gegenueber: 'zeige-mittel', beugung: 15 },
    finger: { zeige: [50, 35, 15], mittel: [55, 40, 20], ring: [55, 40, 20], klein: [20, 15, 10] } },
};

/** Pose gegen die Gelenk-Grenzen prüfen → Liste der Verletzungen (leer = ok). */
function posePruefen(pose) {
  const fehler = [];
  if (!pose) return ['keine-pose'];
  const g = GELENK_GRENZEN;
  if (pose.handgelenk < g.griffHandgelenkBeugung[0] || pose.handgelenk > g.griffHandgelenkBeugung[1]) fehler.push('handgelenk-ausserhalb-neutral');
  for (const [name, w] of Object.entries(pose.finger || {})) {
    if (w[0] < g.fingerGrundgelenk[0] || w[0] > g.fingerGrundgelenk[1]) fehler.push(name + '-grundgelenk');
    if (w[1] < g.fingerMittelgelenk[0] || w[1] > g.fingerMittelgelenk[1]) fehler.push(name + '-mittelgelenk');
    if (w[2] < g.fingerEndgelenk[0] || w[2] > g.fingerEndgelenk[1]) fehler.push(name + '-endgelenk');
  }
  if (pose.daumen && pose.daumen.position !== 'hinter-hals') fehler.push('daumen-nicht-hinter-hals');
  return fehler;
}

/** Wechsel-Bewegung als EINE zusammenhängende Bewegung: Arm/Handgelenk führen
 *  (easeInOut auf t), Finger folgen minimal verzögert (t um 0.08 verschoben) –
 *  wie echt: erst bewegt sich der Arm, die Finger formen sich unterwegs. */
function poseZwischen(poseA, poseB, t) {
  const arm = easeInOut(t);
  const fingerT = easeInOut(Math.min(1, Math.max(0, (t - 0.08) / 0.92)));
  const lerp = (a, b, k) => a + (b - a) * k;
  const out = { handgelenk: lerp(poseA.handgelenk, poseB.handgelenk, arm),
    daumen: { ...poseB.daumen, beugung: lerp(poseA.daumen.beugung, poseB.daumen.beugung, arm) }, finger: {} };
  for (const name of Object.keys(poseA.finger)) {
    out.finger[name] = poseA.finger[name].map((w, i) => lerp(w, poseB.finger[name][i], fingerT));
  }
  return out;
}

/** Sprung-Prüfung: grösste Gelenk-Änderung zwischen zwei Frames (Grad).
 *  Schwelle SETZUNG: 25° pro Frame bei 10 Zwischenframes = kein sichtbarer Sprung. */
function wechselMaxSprung(poseA, poseB, frames = 10) {
  let max = 0; let vorher = poseZwischen(poseA, poseB, 0);
  for (let i = 1; i <= frames; i++) {
    const p = poseZwischen(poseA, poseB, i / frames);
    for (const name of Object.keys(p.finger)) {
      for (let g = 0; g < 3; g++) max = Math.max(max, Math.abs(p.finger[name][g] - vorher.finger[name][g]));
    }
    max = Math.max(max, Math.abs(p.handgelenk - vorher.handgelenk));
    vorher = p;
  }
  return max;
}

/* Schlaghand-Kinematik: Bewegung aus Unterarm-Drehung + lockerem Handgelenk,
 * Ellbogen-Anteil klein, symmetrisch für Ab-/Aufschlag, Nachlauf inklusive. */
const ANSCHLAG_KINEMATIK = {
  quelle: 'unterarm-rotation', ellbogenAnteilMax: 0.15, handgelenkAnteil: 0.35, unterarmAnteil: 0.5,
  nachlaufGrad: 6, nachlaufMs: 90, ruheposition: 'ueber-schallloch', schulterMaxHebenGrad: 8,
};
/** Anschlag-Winkel (Grad) zur Phase 0..1 eines Schlags; aufschlag = gespiegelt. */
function anschlagWinkel(phase, richtung = 'ab') {
  const basis = Math.sin(Math.min(1, Math.max(0, phase)) * Math.PI) * 22;
  return richtung === 'auf' ? -basis : basis;
}

/* ---- Gesicht & Kopf ---- */
/* Blinzeln: unregelmässige Intervalle (2.2–5.4 s, deterministisch geseedet),
 * Schliessung 120 ms. Rückgabe: Lid-Schluss 0..1 zur Zeit tMs. */
function _blinzelIntervalle() {
  const out = []; let seed = 42;
  const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
  let t = 1200;
  for (let i = 0; i < 64; i++) { out.push(t); t += 2200 + Math.floor(rnd() * 3200); }
  return out;
}
const BLINZEL_STARTS = _blinzelIntervalle();
function blinzelZustand(tMs) {
  for (const start of BLINZEL_STARTS) {
    if (tMs >= start && tMs <= start + 240) {
      const ph = (tMs - start) / 240;
      return ph < 0.5 ? ph * 2 : (1 - ph) * 2;   // 120 ms zu, 120 ms auf
    }
    if (start > tMs) break;
  }
  return 0;
}

/* Blickführung: Blick wechselt VOR der Hand (Vorlauf 100–200 ms, SETZUNG 150). */
const BLICK_ZIELE = {
  erklaeren: { ziel: 'schueler', vorlaufMs: 0 },
  vormachen: { ziel: 'griffhand', vorlaufMs: 0 },
  zuhoeren: { ziel: 'schueler', vorlaufMs: 0 },
  feedback: { ziel: 'schueler', vorlaufMs: 0 },
  akkordwechsel: { ziel: 'griffbrett', vorlaufMs: 150 },
};
function blickZiel(zustand) { return BLICK_ZIELE[zustand] || BLICK_ZIELE.zuhoeren; }

/* Sprechen: Kiefer-Öffnung 0..1 folgt einem Silben-Rhythmus, NUR solange TTS
 * aktiv ist; in Sprech-Pausen (alle ~1.4 s für 180 ms) schliesst der Mund
 * vollständig. Ohne TTS immer 0 (kein Dauer-Offen, kein Flattern).
 * Annäherung über EINEN Kiefer-Knoten – keine Lippensynchron-Behauptung. */
function sprechMund(ttsAktiv, tMs) {
  if (!ttsAktiv) return 0;
  const zyklus = tMs % 1400;
  if (zyklus > 1220) return 0;                       // Sprech-Pause: Mund zu
  const silbe = Math.abs(Math.sin(tMs / 95));        // ~Silben-Takt
  const huelle = 0.55 + 0.45 * Math.sin((zyklus / 1220) * Math.PI);
  return Math.min(1, silbe * huelle + 0.08);
}

/* Mimik-Basis je Zustand (dosiert, keine Grimassen): Werte 0..1, die UI
 * überblendet weich (zustandUebergangMs). */
const MIMIK = {
  erklaeren: { laecheln: 0.25, konzentration: 0.2 },
  vormachen: { laecheln: 0.1, konzentration: 0.6 },
  zuhoeren: { laecheln: 0.15, konzentration: 0.8 },
  erfolg: { laecheln: 0.6, konzentration: 0.2 },
  korrektur: { laecheln: 0.2, konzentration: 0.65 },
  feedback: { laecheln: 0.3, konzentration: 0.4 },
};
function mimik(zustand) { return MIMIK[zustand] || MIMIK.erklaeren; }

/* Kopf: dezentes Nicken im Takt (aus dem Nacken, max. 1.5°), beim Erklären aus.
 * Hals folgt verzögert – der Renderer nutzt halsVerzoegerungMs aus den Grenzen. */
function kopfNicken(bpm, tMs, zustand) {
  if (zustand === 'erklaeren' || reduzierteBewegung()) return 0;
  return Math.sin((2 * Math.PI * tMs) / (schlagMs(bpm) * 2)) * 1.5;
}
/** Kopf-Winkel gegen Grenzen prüfen (für Zustandswechsel-Posen). */
function kopfPruefen({ nicken = 0, drehen = 0, neigen = 0 } = {}) {
  const fehler = [];
  const g = GELENK_GRENZEN;
  if (nicken < g.kopfNicken[0] || nicken > g.kopfNicken[1]) fehler.push('kopf-nicken');
  if (drehen < g.kopfDrehen[0] || drehen > g.kopfDrehen[1]) fehler.push('kopf-drehen');
  if (neigen < g.kopfNeigen[0] || neigen > g.kopfNeigen[1]) fehler.push('kopf-neigen');
  return fehler;
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { SAITEN_HZ, SAITEN_TAU, schlagMs, fingerVorlaufMs, easeInOut,
    fingerZwischen, saitenAuslenkung, atmungPx, aufDemBeat, DANIEL_UNSICHER,
    weicherWert, metronomPuls, taktFortschritt, wechselSichtbar, wechselVoranzeigeAb,
    zustandUebergangMs, haltungGrad, leistungReduzieren, tunerWinkelGrad,
    GELENK_GRENZEN, GRIFF_POSEN, posePruefen, poseZwischen, wechselMaxSprung,
    ANSCHLAG_KINEMATIK, anschlagWinkel, blinzelZustand, BLICK_ZIELE, blickZiel,
    sprechMund, MIMIK, mimik, kopfNicken, kopfPruefen };
}
