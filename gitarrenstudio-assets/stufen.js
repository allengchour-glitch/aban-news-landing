/* Stufen, Auswahl und Übungs-Pool (NEU, von Muse, 26.12.2026)
 * Besitzer-Vorgaben 12:38: Anfänger bis Ultra Profi, gute Auswahl, viele
 * Übungen (ehrlich), nur das Nötigste anzeigen (Layout-Teil liegt in
 * verbesserungen.css, Abschnitt Fokus-Modus).
 *
 * Stufen bauen auf dem Vorhandenen auf: coach.js im Projekt kennt laut
 * Mitspiel-Seite/Doku bereits Stufen-Namen (Einstieg/Aufbau/Profi), dazu
 * kommt die Bühnenreife aus dem Profi-Studio. Neu geordnet und nach oben
 * erweitert: einstieg → aufbau → profi → meisterklasse → ultra-profi.
 * Keine Sackgasse: Jede Stufe hat Ziel, Prüfung und Übergang.
 *
 * Übungen: KEINE neuen Stücke/Noten erfunden. Generiert wird nur aus
 * verifiziertem Projekt-Material:
 *  - Akkorde Em und Am (Bandprobe spielt Em/Am, Doku 20.12.; Em in Lektion 06)
 *  - Spielweisen aus dem Akkordtrainer der Hauptseite: Ein Schlag, Viertel,
 *    Achtel, Pop, Zupfen (Finger/Plektrum)
 *  - Tempi aus dem Akkordtrainer: 40/60/76/84/96/112 BPM
 *  - Percussive Anschläge der Hauptseite: K, N, T, g, S, X
 * Jede generierte Übung hat ein Toncheck-Ziel und ist von Daniel vormachbar
 * (Akkord/Muster/Tempo sind alles vorhandene Bausteine).
 */
'use strict';

const STUFEN_SCHLUESSEL = 'beatstudio.stufe.1';

const STUFEN = [
  { id: 'einstieg', name: 'Einstieg (Anfänger)', ziel: 'Erste Akkorde (Em, Am) sauber greifen und im langsamen Takt spielen.',
    pruefung: 'Griffwechsel Em↔Am bei 60 BPM, Timing in 6 von 8 Takten im Fenster.',
    uebergang: 'Prüfung bestanden → Aufbau wird vorgeschlagen (kein Zwang).',
    daniel: { tempoFaktor: 0.7, hilfen: ['finger-nummern', 'einzelsaiten', 'viel-vormachen', 'zeitlupe'], bewertung: { timingFensterMs: 120, quote: 0.7 }, ansagen: 'ausfuehrlich' } },
  { id: 'aufbau', name: 'Aufbau', ziel: 'Akkordwechsel fliessen, Viertel- und Achtel-Muster stabil, erstes Timing-Gefühl.',
    pruefung: 'Wechsel-Training bei 76 BPM ohne Stopp, Timing-Quote ≥ 75 %.',
    uebergang: 'Prüfung bestanden → Profi wird vorgeschlagen.',
    daniel: { tempoFaktor: 0.85, hilfen: ['finger-nummern', 'zeitlupe'], bewertung: { timingFensterMs: 100, quote: 0.75 }, ansagen: 'normal' } },
  { id: 'profi', name: 'Profi', ziel: 'Profi-Lektionen 01–08 und Bühnenreife: Timing und Tempo wie im Studio.',
    pruefung: 'Bühnencheck 8–32 Takte im Zieltempo der Lektion.',
    uebergang: 'Bühnencheck bestanden → Meisterklasse wird vorgeschlagen.',
    daniel: { tempoFaktor: 1, hilfen: ['zeitlupe'], bewertung: { timingFensterMs: 80, quote: 0.8 }, ansagen: 'normal' } },
  { id: 'meisterklasse', name: 'Meisterklasse', ziel: 'Live-Stunde mit Daniel: vormachen, zuhören, konkretes Feedback, Tempo-Anpassung.',
    pruefung: 'Meisterklasse-Bewertung «bühnenreif» in einer Etappe (siehe meisterklasse.js).',
    uebergang: 'Bühnenreif → Ultra Profi wird vorgeschlagen.',
    daniel: { tempoFaktor: 1, hilfen: [], bewertung: { timingFensterMs: 80, quote: 0.8 }, ansagen: 'knapp' } },
  { id: 'ultra-profi', name: 'Ultra Profi', ziel: 'Ausdruck und Dynamik auf Zieltempo: Anschlagstärken, Akzente, Bühnen-Sicherheit.',
    pruefung: 'Bühnencheck bei Zieltempo mit Dynamik-Aufgaben (leise/laut im Wechsel) und Timing-Quote ≥ 90 % im engen Fenster.',
    uebergang: 'Höchste Stufe – Ziel ist Halten und Verfeinern, Daniel schlägt Konzert-Stücke aus dem vorhandenen Regal vor.',
    daniel: { tempoFaktor: 1, hilfen: [], bewertung: { timingFensterMs: 50, quote: 0.9 }, ansagen: 'knapp' } },
];

function stufe(id) { return STUFEN.find(s => s.id === id) || null; }
function naechsteStufe(id) {
  const i = STUFEN.findIndex(s => s.id === id);
  return i >= 0 && i < STUFEN.length - 1 ? STUFEN[i + 1] : null;
}

/** Einstufungs-VORSCHLAG aus vorhandenem Fortschritt + Toncheck-Quoten.
 *  Kein Zwang: Rückgabe ist ein Vorschlag mit Begründung; Wechsel jederzeit. */
function einstufen({ bestandeneLektionen = 0, timingQuote = null, griffQuote = null, buehnencheckBestanden = false, meisterklasseReif = false } = {}) {
  if (meisterklasseReif) return { stufe: 'ultra-profi', grund: 'Meisterklasse-Bewertung «bühnenreif» liegt vor.' };
  if (buehnencheckBestanden) return { stufe: 'meisterklasse', grund: 'Bühnencheck bestanden – die Live-Stunde mit Daniel passt jetzt.' };
  if (bestandeneLektionen >= 8 && (timingQuote ?? 0) >= 0.75) return { stufe: 'profi', grund: 'Mindestens 8 Lektionen und Timing-Quote ≥ 75 % gemessen.' };
  if (bestandeneLektionen >= 3) return { stufe: 'aufbau', grund: 'Erste Lektionen sitzen – jetzt Wechsel und Muster aufbauen.' };
  if (timingQuote !== null && timingQuote < 0.5 && bestandeneLektionen === 0) return { stufe: 'einstieg', grund: 'Noch keine Lektion abgeschlossen – wir starten am Anfang, in deinem Tempo.' };
  return { stufe: 'einstieg', grund: 'Start am Anfang; die Einstufung passt sich deinen Messungen an.' };
}

class StufenStand {
  constructor(speicher) {
    this.speicher = speicher || (() => { const m = new Map(); return { getItem: k => m.has(k) ? m.get(k) : null, setItem: (k, v) => m.set(k, String(v)) }; })();
    this.daten = { version: 1, aktuell: 'einstieg', vorschlag: null, gewechseltAm: null };
    try {
      const roh = JSON.parse(this.speicher.getItem(STUFEN_SCHLUESSEL) || 'null');
      if (roh && roh.version === 1 && stufe(roh.aktuell)) this.daten = roh;
    } catch (_) {}
  }
  vorschlagSetzen(v) { this.daten.vorschlag = v; this._sichern(); return v; }
  wechseln(id, jetzt = 0) {
    if (!stufe(id)) throw new Error('Unbekannte Stufe: ' + id);
    this.daten.aktuell = id; this.daten.vorschlag = null; this.daten.gewechseltAm = jetzt;
    this._sichern(); return this.daten.aktuell;
  }
  _sichern() { this.speicher.setItem(STUFEN_SCHLUESSEL, JSON.stringify(this.daten)); }
}

/* ---------------- Übungs-Pool: generiert aus vorhandenem Material ---------------- */

const AKKORDE = ['Em', 'Am'];
const MUSTER = [
  { id: 'schlag', name: 'Ein Schlag' }, { id: 'viertel', name: 'Viertel' },
  { id: 'achtel', name: 'Achtel' }, { id: 'pop', name: 'Pop' },
  { id: 'zupfen', name: 'Zupfen' },
];
const TEMPI = [40, 60, 76, 84, 96, 112];
const ANSCHLAEGE = ['K', 'N', 'T', 'g', 'S', 'X']; // Kick, Snare, Tap, leiser Tap, Slap, Snap (Hauptseite)

function stufeFuerTempo(bpm) { return bpm <= 60 ? 'einstieg' : bpm <= 84 ? 'aufbau' : 'profi'; }

/** Deterministischer Pool. Rückgabe: {uebungen, zaehlung:{wechsel,saite,rhythmus,anschlag,gesamt}} */
function uebungsPool() {
  const pool = []; const gesehen = new Set();
  const dazu = u => { if (!gesehen.has(u.id)) { gesehen.add(u.id); pool.push(u); } };
  // 1) Griffwechsel: Em→Am und Am→Em × Muster × Tempi
  for (const von of AKKORDE) for (const zu of AKKORDE) {
    if (von === zu) continue;
    for (const m of MUSTER) for (const bpm of TEMPI) {
      dazu({ id: `wechsel-${von}-${zu}-${m.id}-${bpm}`, thema: 'akkorde', stufe: stufeFuerTempo(bpm),
        titel: `Wechsel ${von} → ${zu} · ${m.name} · ${bpm} BPM`, bpm,
        ziel: { art: 'griffwechsel', von, zu }, vormachbar: true });
    }
  }
  // 2) Einzelsaiten: Saite 1–6 × Tempi (40/60/76/96) × Zupfart Finger/Plektrum
  for (let saite = 1; saite <= 6; saite++) for (const bpm of [40, 60, 76, 96]) for (const art of ['finger', 'plektrum']) {
    dazu({ id: `saite-${saite}-${art}-${bpm}`, thema: 'finger', stufe: stufeFuerTempo(bpm),
      titel: `Saite ${saite} einzeln · ${art === 'finger' ? 'Finger' : 'Plektrum'} · ${bpm} BPM`, bpm,
      ziel: { art: 'einzelsaite', saite }, vormachbar: true });
  }
  // 3) Rhythmus auf einem Akkord: Muster (Viertel/Achtel/Pop) × Akkord × Tempi
  for (const m of MUSTER.filter(x => ['viertel', 'achtel', 'pop'].includes(x.id))) for (const akkord of AKKORDE) for (const bpm of TEMPI) {
    dazu({ id: `rhythmus-${akkord}-${m.id}-${bpm}`, thema: 'rhythmus', stufe: stufeFuerTempo(bpm),
      titel: `${akkord} halten · ${m.name} · ${bpm} BPM`, bpm,
      ziel: { art: 'rhythmus', akkord, muster: m.id }, vormachbar: true });
  }
  // 4) Percussive Anschläge auf der Gitarre: Anschlag × Tempi (40/60/84/112)
  for (const a of ANSCHLAEGE) for (const bpm of [40, 60, 84, 112]) {
    dazu({ id: `anschlag-${a}-${bpm}`, thema: 'rhythmus', stufe: stufeFuerTempo(bpm),
      titel: `Anschlag ${a} im Takt · ${bpm} BPM`, bpm,
      ziel: { art: 'anschlag', anschlag: a }, vormachbar: true });
  }
  const zaehle = thema => pool.filter(u => u.thema === thema).length;
  return { uebungen: pool, zaehlung: { gesamt: pool.length, akkorde: zaehle('akkorde'), finger: zaehle('finger'), rhythmus: zaehle('rhythmus') } };
}

/** «Für dich jetzt»: EINE klare Empfehlung zuoberst – aus Stufe + Schwächen.
 *  schwaechen: z. B. ['akkorde'] – passende Themen werden vorgezogen. */
function empfehleJetzt(pool, { stufe: stufeId = 'einstieg', schwaechen = [], zuletztId = null } = {}) {
  const kandidaten = pool.filter(u => u.stufe === stufeId && u.id !== zuletztId);
  const treffer = kandidaten.find(u => schwaechen.includes(u.thema)) || kandidaten[0] || pool.find(u => u.id !== zuletztId) || null;
  return treffer ? { ueberschrift: 'Für dich jetzt', uebung: treffer,
    grund: schwaechen.includes(treffer.thema) ? `Passt zu deiner Schwäche «${treffer.thema}» und deiner Stufe.` : 'Passt zu deiner Stufe und wurde nicht gerade erst geübt.' } : null;
}

/** Stunde aus dem Pool ziehen: keine Übung zweimal in Folge, Schwächen öfter
 *  (jede 2. Übung aus einem Schwäche-Thema, solange vorhanden). */
function stundeZiehen(pool, { anzahl = 4, stufe: stufeId = 'einstieg', schwaechen = [] } = {}) {
  const stufenPool = pool.filter(u => u.stufe === stufeId);
  const quelle = stufenPool.length ? stufenPool : pool;
  const stunde = []; let zuletzt = null;
  for (let i = 0; i < anzahl; i++) {
    const willSchwaeche = schwaechen.length && i % 2 === 1;
    const kandidaten = quelle.filter(u => u.id !== zuletzt && (!willSchwaeche || schwaechen.includes(u.thema)));
    const wahl = (kandidaten.length ? kandidaten : quelle.filter(u => u.id !== zuletzt))[0];
    if (!wahl) break;
    stunde.push(wahl); zuletzt = wahl.id;
  }
  return stunde;
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { STUFEN, STUFEN_SCHLUESSEL, stufe, naechsteStufe, einstufen, StufenStand,
    uebungsPool, empfehleJetzt, stundeZiehen, AKKORDE, MUSTER, TEMPI, ANSCHLAEGE };
}
