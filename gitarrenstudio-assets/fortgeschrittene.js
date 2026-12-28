/* Fortgeschrittene: Kalibrierung, Menge & Tempo (NEU, von Muse, 26.12.2026)
 * Besitzer-Präzisierungen 13:15–13:20:
 *  - «mehr für fortgeschrittene», «die meisten können das schon»:
 *    Könnens-Check statt Annahme; Gekonntes wird NICHT mehr serviert.
 *  - «die lernen schnell – viele übungen»: grosser Pool, Serien,
 *    1 sauberer Lauf = geschafft, Schnell-Lerner-Logik.
 *  - «stimme in aller mögliche töne»: Daniels Stimme variiert nach
 *    Situation/Stufe (TTS rate/pitch); Referenz-Töne für alle Tonlagen
 *    per WebAudio (ehrlich als Synth-Referenzton gekennzeichnet).
 *  - Tonarten: nur transponieren, wo Griffdaten im Projekt existieren
 *    (Em/Am verifiziert) – Abdeckung wird ehrlich ausgewiesen.
 *
 * Ehrlichkeit: Der Check wertet nur echte Messwerte aus (Timing-Fenster,
 * Quoten, sauberes Tempo). Liegen keine Messwerte vor, gilt der Fallback
 * (bisherige Einstufung) und wird als solcher gekennzeichnet.
 * Der Mess-Adapter Toncheck → Check bleibt der bekannte offene Punkt:
 * Diese Logik ist bereit und mit Beispieldaten getestet; die UI zeigt
 * den Check-Stand aus dem Schlüssel 'beatstudio.koennenscheck.1'.
 */
'use strict';

const CHECK_SCHLUESSEL = 'beatstudio.koennenscheck.1';

/* ---------- 1. Könnens-Check ---------- */
/* Aufgaben + Schwellen (aus den Stufen-Profilen in stufen.js abgeleitet:
   Profi 80 ms/80 %, Ultra Profi 50 ms/90 %. Check-Schwelle = Profi-Niveau,
   denn wer darunter liegt, übt zu Recht weiter.) */
const CHECK_AUFGABEN = [
  { id: 'wechsel', name: 'Wechsel-Geschwindigkeit', beschreibung: 'Em↔Am-Wechsel bei steigendem Tempo spielen; gemessen werden sauberes Ziel-Tempo, Griff-Quote und Timing-Quote.',
    schwelle: { tempoBpm: 96, griffQuote: 0.9, timingQuote: 0.85 } },
  { id: 'timing', name: 'Timing-Genauigkeit', beschreibung: 'Ein Muster exakt auf den Puls spielen; gemessen werden Median-Abweichung (ms) und Quote im Fenster.',
    schwelle: { fensterMs: 60, timingQuote: 0.85 } },
  { id: 'rhythmus', name: 'Rhythmus halten', beschreibung: 'Achtel-Muster bei 112 BPM über 16 Takte ohne Tempo-Abfall; gemessen werden Halte-Quote und Tempo-Drift.',
    schwelle: { tempoBpm: 112, halteQuote: 0.85, driftBpm: 3 } },
  { id: 'gehoer', name: 'Nach Gehör nachspielen', beschreibung: 'Ein kurzes Muster (aus Em/Am-Material) wird vorgespielt und ohne Anzeige nachgespielt; gemessen wird die Treffer-Quote.',
    schwelle: { trefferQuote: 0.8 } },
];

/** Eine Aufgabe gegen ihre Schwelle prüfen. Fehlende Messwerte = nicht gekonnt
 *  (ehrlich: nicht gemessen ≠ gekonnt). */
function aufgabeGekonnt(aufgabe, messung) {
  if (!messung) return false;
  const s = aufgabe.schwelle;
  if (s.tempoBpm !== undefined && !(messung.tempoBpm >= s.tempoBpm)) return false;
  if (s.griffQuote !== undefined && !(messung.griffQuote >= s.griffQuote)) return false;
  if (s.timingQuote !== undefined && !(messung.timingQuote >= s.timingQuote)) return false;
  if (s.fensterMs !== undefined && !(messung.fensterMs <= s.fensterMs)) return false;
  if (s.halteQuote !== undefined && !(messung.halteQuote >= s.halteQuote)) return false;
  if (s.driftBpm !== undefined && !(Math.abs(messung.driftBpm ?? 99) <= s.driftBpm)) return false;
  if (s.trefferQuote !== undefined && !(messung.trefferQuote >= s.trefferQuote)) return false;
  return true;
}

/**
 * Check auswerten. messungen: {wechsel:{…}, timing:{…}, rhythmus:{…}, gehoer:{…}}
 * Rückgabe: {gekonnt:[ids], offen:[ids], fallback:bool, danielSatz}
 * fallback=true, wenn gar keine Messung vorliegt (bisherige Einstufung gilt).
 */
function bewerteCheck(messungen) {
  const m = messungen || {};
  const hatMessung = CHECK_AUFGABEN.some(a => m[a.id]);
  const gekonnt = CHECK_AUFGABEN.filter(a => aufgabeGekonnt(a, m[a.id])).map(a => a.id);
  const offen = CHECK_AUFGABEN.filter(a => !gekonnt.includes(a.id)).map(a => a.id);
  return {
    gekonnt, offen, fallback: !hatMessung,
    danielSatz: !hatMessung
      ? 'Ohne Check-Messung bleibe ich bei deiner bisherigen Einstufung – nichts wird geraten.'
      : gekonnt.length
        ? 'Das sitzt – das üben wir nicht mehr, wir gehen weiter: ' + gekonnt.map(id => CHECK_AUFGABEN.find(a => a.id === id).name).join(', ') + '.'
        : 'Der Check zeigt: Da ist noch Luft – genau daran arbeiten wir jetzt.',
  };
}

/** Themen, die ein gekonnter Check aus dem Lernweg nimmt (für Auswahl/Profil). */
function gekonnteThemen(checkErgebnis) {
  if (!checkErgebnis || checkErgebnis.fallback) return [];
  const map = { wechsel: ['akkorde', 'wechsel'], timing: ['timing'], rhythmus: ['rhythmus'], gehoer: ['gehoer'] };
  return [...new Set((checkErgebnis.gekonnt || []).flatMap(id => map[id] || []))];
}

/* ---------- 2. Grosser Fortgeschrittenen-Pool ---------- */
/* Kombinatorik (offen gelegt, keine Doppelzählung – jede Übung unterscheidet
 * sich in ≥1 spielrelevanten Merkmal; merkmalSchluessel weist es nach):
 *  tempo:    6 Folgen × 5 Muster × 3 Tempi (96/112/128) × 2 Fenster (80/50 ms) = 180
 *  rhythmus: 6 Rhythmus-Aufgaben × 4 Folgen × 3 Tempi (84/96/112)               =  72
 *  technik:  5 Technik-Aufgaben × 5 Muster × 3 Tempi (84/96/112)                =  75
 *  gehoer:   4 Gehör-Aufgaben × 3 Schwierigkeiten                               =  12
 *  dynamik:  4 Dynamik-Aufgaben × 5 Muster × 2 Tempi (76/96)                    =  40
 *  GESAMT: 379 eindeutige Fortgeschrittenen-Übungen (dazu die 150 Profi-Etüden
 *  aus premium.js und 168 Basis-Übungen aus stufen.js). */
const F_FOLGEN = [['Em', 'Am'], ['Am', 'Em'], ['Em', 'Am', 'Em', 'Am'], ['Am', 'Em', 'Am', 'Em'], ['Em', 'Em', 'Am', 'Am'], ['Am', 'Am', 'Em', 'Em']];
const F_MUSTER = ['schlag', 'viertel', 'achtel', 'pop', 'zupfen'];
const F_RHYTHMUS = ['synkope-achtel', 'akzent-versetzt', 'gegen-puls', 'tempowechsel', 'metronom-nur-2-und-4', 'metronom-nur-1'];
const F_TECHNIK = ['palm-muting', 'alternate-picking', 'finger-unabhaengigkeit', 'ausdauer-16-takte', 'ausdauer-32-takte'];
const F_GEHOER = ['intervall-hoeren', 'akkord-hoeren', 'muster-nachspielen', 'zwei-toene-hoeren'];
const F_DYNAMIK = ['crescendo-8-takte', 'akzent-exakt', 'laid-back', 'push-ahead'];
const F_NAMEN = {
  'synkope-achtel': 'Synkopen-Achtel', 'akzent-versetzt': 'Versetzte Akzente+', 'gegen-puls': 'Muster gegen den Puls',
  'tempowechsel': 'Tempowechsel mitten drin', 'metronom-nur-2-und-4': 'Metronom nur 2+4', 'metronom-nur-1': 'Metronom nur auf der 1',
  'palm-muting': 'Palm-Muting', 'alternate-picking': 'Alternate Picking', 'finger-unabhaengigkeit': 'Finger-Unabhängigkeit',
  'ausdauer-16-takte': 'Ausdauer 16 Takte', 'ausdauer-32-takte': 'Ausdauer 32 Takte',
  'intervall-hoeren': 'Intervalle hören', 'akkord-hoeren': 'Akkorde hören (Em/Am)', 'muster-nachspielen': 'Muster nach Gehör nachspielen',
  'zwei-toene-hoeren': 'Zwei Töne unterscheiden', 'crescendo-8-takte': 'Crescendo über 8 Takte', 'akzent-exakt': 'Akzente exakt',
  'laid-back': 'Bewusst hinter dem Beat', 'push-ahead': 'Bewusst vor dem Beat',
};

function _leiter(zielBpm) { return [...new Set([60, 76, 84, 96, 112, 128].filter(t => t <= zielBpm))]; }
function _u(id, schwerpunkt, titel, rest) {
  return { id, schwerpunkt, titel, herkunft: 'fortgeschritten-generator', vormachbar: true, ...rest };
}

function fortgeschritteneUebungen() {
  const liste = [];
  for (const folge of F_FOLGEN) for (const muster of F_MUSTER) for (const bpm of [96, 112, 128]) for (const fenster of [80, 50]) {
    liste.push(_u(`fort-tempo-${liste.length}`, 'tempo',
      `Tempo: ${folge.join('–')} · ${muster} · ${bpm} BPM · Fenster ${fenster} ms`,
      { folge, akkorde: [...new Set(folge)], muster, bpm, fensterMs: fenster, quoteZiel: fenster <= 50 ? 0.9 : 0.85,
        tempoLeiter: _leiter(bpm), toncheckZiel: `Wechsel ${folge.join('→')} bei ${bpm} BPM, Timing-Quote ≥ ${Math.round((fenster <= 50 ? 0.9 : 0.85) * 100)} % im ${fenster}-ms-Fenster.` }));
  }
  for (const aufgabe of F_RHYTHMUS) for (const folge of F_FOLGEN.slice(0, 4)) for (const bpm of [84, 96, 112]) {
    liste.push(_u(`fort-rhythmus-${liste.length}`, 'rhythmus',
      `Rhythmus: ${F_NAMEN[aufgabe]} · ${folge.join('–')} · ${bpm} BPM`,
      { folge, akkorde: [...new Set(folge)], muster: aufgabe, bpm, fensterMs: 60, quoteZiel: 0.85,
        tempoLeiter: _leiter(bpm), toncheckZiel: `${F_NAMEN[aufgabe]} bei ${bpm} BPM über 16 Takte halten, Drift ≤ 3 BPM, Quote ≥ 85 %.` }));
  }
  for (const aufgabe of F_TECHNIK) for (const muster of F_MUSTER) for (const bpm of [84, 96, 112]) {
    const ausdauer = aufgabe.startsWith('ausdauer');
    liste.push(_u(`fort-technik-${liste.length}`, 'technik',
      `Technik: ${F_NAMEN[aufgabe]} · ${muster} · ${bpm} BPM`,
      { folge: ['Em', 'Am'], akkorde: ['Em', 'Am'], muster, bpm, technik: aufgabe, fensterMs: 70, quoteZiel: 0.85,
        tempoLeiter: _leiter(bpm), toncheckZiel: ausdauer
          ? `${F_NAMEN[aufgabe]} bei ${bpm} BPM: Genauigkeits-Abfall zwischen erster und letzter Hälfte ≤ 5 Prozentpunkte (wird gemessen und gezeigt).`
          : `${F_NAMEN[aufgabe]} im Muster ${muster} bei ${bpm} BPM, Quote ≥ 85 %, keine Nebengeräusche auf Nachbarsaiten.` }));
  }
  for (const aufgabe of F_GEHOER) for (const stufe of ['langsam', 'schnell', 'zwei-toene']) {
    liste.push(_u(`fort-gehoer-${liste.length}`, 'gehoer',
      `Gehör: ${F_NAMEN[aufgabe]} · ${stufe}`,
      { folge: ['Em', 'Am'], akkorde: ['Em', 'Am'], muster: aufgabe, bpm: null, schwierigkeit: stufe,
        gehoerHinweis: 'Nur aktiv, wenn die Hör-Module (Akkordohr/Melodieohr) die Aufgabe hergeben – sonst ehrlich übersprungen.',
        toncheckZiel: `Treffer-Quote ≥ 80 % (${stufe}).` }));
  }
  for (const aufgabe of F_DYNAMIK) for (const muster of F_MUSTER) for (const bpm of [76, 96]) {
    liste.push(_u(`fort-dynamik-${liste.length}`, 'dynamik',
      `Dynamik: ${F_NAMEN[aufgabe]} · ${muster} · ${bpm} BPM`,
      { folge: ['Em', 'Am'], akkorde: ['Em', 'Am'], muster, bpm, dynamik: aufgabe, fensterMs: 70, quoteZiel: 0.85,
        tempoLeiter: _leiter(bpm), toncheckZiel: aufgabe === 'crescendo-8-takte'
          ? 'Crescendo über 8 Takte gleichmässig steigern (Pegel-Stufen in der Aufnahme vergleichbar), Timing bleibt im 70-ms-Fenster.'
          : `${F_NAMEN[aufgabe]} im Muster ${muster} bei ${bpm} BPM, Quote ≥ 85 % – Ausdruck wird per Aufnahme geprüft, nicht geraten.` }));
  }
  return liste;
}

/** Merkmal-Schlüssel für den Duplikat-Nachweis (spielrelevante Merkmale). */
function merkmalSchluessel(u) {
  return [u.schwerpunkt, (u.folge || []).join('>'), u.muster, u.bpm, u.technik || '', u.dynamik || '', u.fensterMs || '', u.schwierigkeit || ''].join('|');
}
function poolEindeutig(liste) {
  const s = new Set(liste.map(merkmalSchluessel));
  return s.size === liste.length;
}

/* ---------- 3. Serien & Schnell-Lerner ---------- */
/** Serie aus dem Pool: rotiert mit dem Tag, keine Wiederholung in der Serie,
 *  Gekonntes (ausschluss-IDs/-Schwerpunkte) wird übersprungen. */
function serieZusammenstellen(pool, { schwerpunkt = null, anzahl = 5, tagIndex = 0, ausschlussIds = [], ausschlussSchwerpunkte = [] } = {}) {
  const basis = pool.filter(u => (!schwerpunkt || u.schwerpunkt === schwerpunkt) &&
    !ausschlussIds.includes(u.id) && !ausschlussSchwerpunkte.includes(u.schwerpunkt));
  if (!basis.length) return [];
  const start = ((tagIndex * anzahl) % basis.length + basis.length) % basis.length;
  const serie = [];
  for (let i = 0; i < Math.min(anzahl, basis.length); i++) serie.push(basis[(start + i) % basis.length]);
  return serie;
}

/** Fortgeschrittenen-Regel: 1 sauberer Lauf am Ziel-Tempo = geschafft. */
function uebungGeschafft(ergebnis, uebung) {
  if (!ergebnis) return false;
  const quoteZiel = uebung.quoteZiel || 0.85;
  const fenster = uebung.fensterMs || 80;
  return ergebnis.quote >= quoteZiel && (ergebnis.fensterMs === undefined || ergebnis.fensterMs <= fenster);
}

/** Schnell-Lerner erkennen: Verlauf = [{ersterLaufSauber:bool}, …] (alt→neu).
 *  3× in Folge erster Lauf sauber → Tempo anziehen (Feinschliff, höhere Starts).
 *  Fehler in den letzten 2 → ehrlich bremsen. */
function lernTempoAuswerten(verlauf) {
  const v = Array.isArray(verlauf) ? verlauf : [];
  const letzte3 = v.slice(-3);
  if (letzte3.length === 3 && letzte3.every(x => x.ersterLaufSauber)) {
    return { modus: 'schnell', erklaerTiefe: 'feinschliff', startTempoFaktor: 1.0, hinweis: 'Drei Übungen in Folge beim ersten Lauf geschafft – Daniel zieht an: nur noch Feinschliff-Erklärungen, Start am Ziel-Tempo, schwerere nächste Übung.' };
  }
  if (v.slice(-2).some(x => !x.ersterLaufSauber)) {
    return { modus: 'gebremst', erklaerTiefe: 'normal', startTempoFaktor: 0.9, hinweis: 'Die Genauigkeit ist gefallen – Daniel bremst ehrlich: Start 10 % unter Ziel-Tempo, bis zwei Läufe in Folge sauber sind.' };
  }
  return { modus: 'normal', erklaerTiefe: 'normal', startTempoFaktor: 0.95, hinweis: 'Normales Fortgeschrittenen-Tempo: ein sauberer Lauf zählt, dann geht es weiter.' };
}

/* ---------- 4. Stimme in allen Tönen + Referenz-Töne ---------- */
/* Daniels Stimm-Profile je Situation/Stufe (TTS-Parameter, keine Verstellung). */
const STIMM_PROFILE = {
  erklaeren: { rate: 0.9, pitch: 1.0, name: 'ruhig erklären' },
  ermutigen: { rate: 0.95, pitch: 1.05, name: 'ermutigen' },
  erfolg: { rate: 1.0, pitch: 1.08, name: 'begeistert bei Erfolg' },
  korrigieren: { rate: 0.92, pitch: 0.97, name: 'klar korrigieren' },
  streng: { rate: 0.95, pitch: 0.94, name: 'streng-korrigieren (nur Profi+)' },
  feinschliff: { rate: 1.0, pitch: 1.0, name: 'knapp & präzise (Ultra Profi)' },
};
function stimmProfil(situation, stufeId) {
  if (stufeId === 'ultra-profi' && (situation === 'korrigieren' || situation === 'erklaeren')) {
    return situation === 'korrigieren' ? STIMM_PROFILE.streng : STIMM_PROFILE.feinschliff;
  }
  if (stufeId === 'einstieg' && situation === 'erklaeren') return { ...STIMM_PROFILE.erklaeren, rate: 0.85 };
  return STIMM_PROFILE[situation] || STIMM_PROFILE.erklaeren;
}

/* Referenz-Töne: Standardstimmung + Akkordtöne Em/Am (echte Frequenzen).
 * Erzeugt per WebAudio-Oszillator – ehrlich als Synth-Referenzton benannt. */
const REFERENZ_TOENE = [
  { name: 'E (tiefe E-Saite, leer)', hz: 82.41 }, { name: 'A (A-Saite, leer)', hz: 110.0 },
  { name: 'D (D-Saite, leer)', hz: 146.83 }, { name: 'G (G-Saite, leer)', hz: 196.0 },
  { name: 'B (B-Saite, leer)', hz: 246.94 }, { name: 'e (hohe e-Saite, leer)', hz: 329.63 },
  { name: 'F# (tiefe E-Saite, Bund 2 – Em-Bassweg)', hz: 92.5 },
  { name: 'B (A-Saite, Bund 2 – Em/Am-Griff)', hz: 123.47 },
  { name: 'E (D-Saite, Bund 2 – Em/Am-Griff)', hz: 164.81 },
  { name: 'C (B-Saite, Bund 1 – Am-Zeigefinger)', hz: 261.63 },
];
/** Referenzton abspielen (nur Browser; in Node ein No-op mit Rückgabe der Daten). */
function referenzTonSpielen(index, audioCtx) {
  const ton = REFERENZ_TOENE[index];
  if (!ton) return null;
  if (audioCtx && typeof audioCtx.createOscillator === 'function') {
    const o = audioCtx.createOscillator(); const g = audioCtx.createGain();
    o.type = 'sine'; o.frequency.value = ton.hz;
    g.gain.setValueAtTime(0.0001, audioCtx.currentTime);
    g.gain.exponentialRampToValueAtTime(0.25, audioCtx.currentTime + 0.03);
    g.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + 1.6);
    o.connect(g); g.connect(audioCtx.destination); o.start(); o.stop(audioCtx.currentTime + 1.7);
  }
  return { ...ton, kennzeichnung: 'Synth-Referenzton (WebAudio), keine Gitarrenaufnahme' };
}

/* Tonarten-Abdeckung – ehrlich aus dem verifizierten Griff-Bestand (Em/Am).
 * Weitere Tonarten fehlen, bis ihre Griffdaten im Projekt existieren. */
const TONART_ABDECKUNG = {
  vorhanden: [
    { tonart: 'e-Moll (Em)', status: 'voll', grund: 'Em-Griff + Töne im Projekt verifiziert (Lektion 06, Bandprobe).' },
    { tonart: 'a-Moll (Am)', status: 'voll', grund: 'Am-Griff + Töne im Projekt verifiziert (Bandprobe/Akkordtrainer).' },
  ],
  fehlend: ['G-Dur', 'C-Dur', 'D-Dur', 'A-Dur', 'E-Dur', 'd-Moll', 'weitere'],
  regel: 'Transponieren nur mit Griffdaten aus dem Projekt. Fehlende Tonarten werden nicht erfunden, sondern hier als fehlend geführt.',
};

/* ---------- 5. Lehrer immer sichtbar (Besitzer 13:26) ---------- */
/* Im Browser bestimmt der tatsächliche Bildrand die Schwelle. */
const BUEHNE_KOMPAKT_AB = 320, BUEHNE_GROSS_AB = 80;
function buehneModus(scrollY, bildende = BUEHNE_KOMPAKT_AB) { return scrollY > bildende ? 'kompakt' : 'gross'; }

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { CHECK_SCHLUESSEL, CHECK_AUFGABEN, aufgabeGekonnt, bewerteCheck, gekonnteThemen,
    BUEHNE_KOMPAKT_AB, BUEHNE_GROSS_AB, buehneModus,
    fortgeschritteneUebungen, merkmalSchluessel, poolEindeutig, serieZusammenstellen, uebungGeschafft,
    lernTempoAuswerten, STIMM_PROFILE, stimmProfil, REFERENZ_TOENE, referenzTonSpielen, TONART_ABDECKUNG };
}

/* ---------- Browser-Klebe-Schicht ---------- */
if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', () => {
    const $ = id => document.getElementById(id);
    const esc = s => String(s ?? '').replace(/[&<>"]/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));
    try {
      const pool = fortgeschritteneUebungen();
      let check = null;
      try { check = JSON.parse(localStorage.getItem(CHECK_SCHLUESSEL) || 'null'); } catch (_) {}
      const bewertung = check && check.messungen ? bewerteCheck(check.messungen) : { gekonnt: [], offen: CHECK_AUFGABEN.map(a => a.id), fallback: true, danielSatz: 'Noch kein Könnens-Check gespeichert – es gilt deine bisherige Einstufung.' };
      let serie = serieZusammenstellen(pool, { tagIndex: Math.floor(Date.now() / 86400000), ausschlussSchwerpunkte: [] });
      let seriePos = 0;

      const d = document.createElement('dialog');
      d.id = 'fortDialog'; d.setAttribute('aria-labelledby', 'fortTitel');
      d.innerHTML = '<div class="row"><h2 id="fortTitel">Fortgeschrittene – Check, schwere Übungen & Serien</h2>' +
        '<button class="dismiss" id="fortZu" aria-label="Schliessen">×</button></div>' +
        '<section class="fort-block"><h3>Könnens-Check</h3><p>' + esc(bewertung.danielSatz) + '</p><ul>' +
        CHECK_AUFGABEN.map(a => '<li><strong>' + esc(a.name) + '</strong> – ' + (bewertung.gekonnt.includes(a.id) ? 'kannst du schon ✓ (wird nicht mehr serviert)' : 'offen') + '<br><small>' + esc(a.beschreibung) + '</small></li>').join('') +
        '</ul><p><small>Der Check wertet echte Toncheck-Messungen aus. Der Mess-Adapter vom Toncheck in diesen Check ist der bekannte offene Punkt – ohne Messwerte gilt ehrlich der Fallback (bisherige Einstufung).</small></p></section>' +
        '<section class="fort-block"><h3>Heutige Serie (5 Übungen, ohne Suchen durch)</h3>' +
        '<label>Schwerpunkt <select id="fortFilter"><option value="">Alle Schwerpunkte</option><option value="tempo">Tempo</option><option value="rhythmus">Rhythmus</option><option value="technik">Technik</option><option value="gehoer">Gehör</option><option value="dynamik">Dynamik</option></select></label>' +
        '<div id="fortSerie"></div><div class="row"><button type="button" id="fortWeiter">Nächste Übung</button></div>' +
        '<p><small>Pool: ' + pool.length + ' schwere Fortgeschrittenen-Übungen (Generator, Merkmale offengelegt). Regel: 1 sauberer Lauf am Ziel-Tempo = geschafft, weiter geht es.</small></p></section>' +
        '<section class="fort-block"><h3>Referenz-Töne (Synth, WebAudio – keine Aufnahme)</h3><div class="fort-toene">' +
        REFERENZ_TOENE.map((t, i) => '<button type="button" data-ton="' + i + '">' + esc(t.name) + ' · ' + t.hz + ' Hz</button>').join('') + '</div></section>' +
        '<section class="fort-block"><h3>Tonarten</h3><p>' + TONART_ABDECKUNG.vorhanden.map(t => esc(t.tonart) + ' ✓').join(' · ') +
        '<br><small>Fehlend (keine Griffdaten im Projekt, werden nicht erfunden): ' + TONART_ABDECKUNG.fehlend.join(', ') + '.</small></p></section>';
      document.body.appendChild(d);

      const maleSerie = () => {
        const box = $('fortSerie'); if (!box) return;
        box.replaceChildren(...serie.map((u, i) => {
          const p = document.createElement('p'); p.className = 'fort-uebung' + (i === seriePos ? ' aktiv' : '');
          p.innerHTML = '<strong></strong><small></small>';
          p.querySelector('strong').textContent = (i + 1) + '. ' + u.titel;
          p.querySelector('small').textContent = 'Ziel: ' + u.toncheckZiel;
          return p;
        }));
      };
      maleSerie();
      $('fortFilter').onchange = () => { serie = serieZusammenstellen(pool, { schwerpunkt: $('fortFilter').value || null, tagIndex: Math.floor(Date.now() / 86400000) }); seriePos = 0; maleSerie(); };
      $('fortWeiter').onclick = () => { seriePos = Math.min(seriePos + 1, serie.length - 1); maleSerie(); };
      $('fortZu').onclick = () => d.close();
      for (const b of d.querySelectorAll('[data-ton]')) b.onclick = () => {
        try { const ctx = new (window.AudioContext || window.webkitAudioContext)(); referenzTonSpielen(Number(b.dataset.ton), ctx); } catch (_) {}
      };

      /* Einstieg: Knopf im Etüden-Dialog (wird von premium.js erzeugt) */
      const beobachter = new MutationObserver(() => {
        const et = $('etueden');
        if (et && !$('fortOeffnen')) {
          const b = document.createElement('button');
          b.id = 'fortOeffnen'; b.type = 'button'; b.className = 'practiceLink';
          b.innerHTML = '<span><strong>Fortgeschrittene: Check & schwere Übungen</strong><small>' + pool.length + ' Übungen, Serien, Könnens-Check – Gekonntes wird übersprungen</small></span>';
          b.onclick = () => { if (typeof d.showModal === 'function') d.showModal(); };
          et.appendChild(b);
        }
      });
      beobachter.observe(document.body, { childList: true, subtree: true });

      /* Nur Daniels animiertes Porträt wird zum Rückweg. Die Bühne mit
         Spielraster und Bedienelementen behält immer ihre volle Höhe. */
      const buehne = document.querySelector('section.stage');
      const platz = $('danielPlatz'), foto = $('photo'), kopf = $('dcKopf'), kontakt = $('dcKontakt');
      if (buehne && platz && foto && kopf && kontakt) {
        const zurueck = document.createElement('button');
        zurueck.type = 'button';
        zurueck.className = 'gs-kompakt';
        zurueck.title = 'Zurück zur Bühne';
        zurueck.setAttribute('aria-label', zurueck.title);
        zurueck.onclick = () => {
          if (kontakt.getAttribute('aria-expanded') === 'true') $('dcSchliessen').click();
          const oben = buehne.getBoundingClientRect().top + window.scrollY - platz.offsetHeight - 8;
          buehne.tabIndex = -1;
          buehne.focus({ preventScroll: true });
          window.scrollTo({ top: oben, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
        };
        const pruefeScroll = () => {
          const kompakt = platz.contains(kontakt) && !foto.classList.contains('grossBild') &&
            buehneModus(kontakt.parentElement.getBoundingClientRect().bottom, foto.getBoundingClientRect().bottom) === 'kompakt';
          if (kompakt === zurueck.isConnected) return;
          if (kompakt) {
            kontakt.before(zurueck);
            zurueck.append(kopf);
          } else {
            kontakt.prepend(kopf);
            zurueck.remove();
          }
        };
        window.addEventListener('scroll', pruefeScroll, { passive: true });
        // Beim Wechsel in Dialoge und Vollbild wandert die Leiste mit.
        // Ihr Platz bleibt frei, damit die Seite beim Schliessen nicht springt.
        const groesse = new ResizeObserver(() => {
          if (platz.contains(kontakt) && $('dcWunsch').hidden) {
            platz.style.setProperty('--gs-leistenhoehe', platz.getBoundingClientRect().height + 'px');
          }
          pruefeScroll();
        });
        for (const element of [platz, foto, buehne]) groesse.observe(element);
        new MutationObserver(pruefeScroll).observe(platz, { childList: true });
        pruefeScroll();
      }
    } catch (_) { /* Fortgeschrittenen-Block bleibt optional */ }
  });
}
