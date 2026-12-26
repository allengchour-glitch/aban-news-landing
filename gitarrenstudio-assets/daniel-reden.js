/* Daniel redet mehr (NEU, von Muse, 26.12.2026)
 * Original geschrieben. Grundsatz: ZUERST die vorhandene Stimm-Technik des
 * Projekts nutzen (eigene Stimm-Module/Audiodateien: u. a. stimmen.js,
 * profistimme.js, meisterstimme.js, stundenstimme.js, danielansagen.js –
 * feste Ansagen existieren dort). Browser-TTS ist nur die Ergänzung für
 * DYNAMISCHE Sätze, die man nicht vorproduzieren kann, weil sie echte
 * Messwerte enthalten (Takt, ms, Saite/Bund, Tempo).
 *
 * Regeln:
 * - Kein Crash ohne speechSynthesis: alles hinter Verfügbarkeits-Check,
 *   der Satz wird immer auch als TEXT zurückgegeben (Barrierefreiheit).
 * - Deutsch: Stimme de-DE bevorzugt, sonst erste deutsche, sonst Standard.
 * - Tempo leicht verlangsamt (rate 0.92, SETZUNG), Satz für Satz (Queue).
 * - Ein-/ausschaltbar, Zustand gespeichert: 'beatstudio.daniel-stimme.1'
 *   (eigener Schlüssel, bestehende Schlüssel unberührt). Default: an,
 *   ABER erst nach erster Nutzer-Interaktion sprechen (Autoplay-Regel).
 * - Während der Schüler spielt: KEINE Zwischenrufe – nur kurze Signale
 *   ('Stopp', 'Weiter', Takt-Zählung), alles andere nach dem Durchlauf.
 */
'use strict';

const STIMME_SCHLUESSEL = 'beatstudio.daniel-stimme.1';
const TTS_RATE = 0.92;   // SETZUNG: leicht verlangsamt für Unterricht
const TTS_PITCH = 1.0;

class DanielStimme {
  /** umgebung: {speechSynthesis, SpeechSynthesisUtterance, speicher} – für Tests injizierbar. */
  constructor(umgebung = {}) {
    this.synth = umgebung.speechSynthesis || (typeof speechSynthesis !== 'undefined' ? speechSynthesis : null);
    this.Utterance = umgebung.SpeechSynthesisUtterance ||
      (typeof SpeechSynthesisUtterance !== 'undefined' ? SpeechSynthesisUtterance : null);
    this.speicher = umgebung.speicher || (() => { const m = new Map(); return {
      getItem: k => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)) }; })();
    this.stufeId = umgebung.stufeId || null;   // für Stimm-Profile je Stufe (fortgeschrittene.js)
    this.an = this.speicher.getItem(STIMME_SCHLUESSEL) !== 'aus';
    this.spieltGerade = false;   // Schüler spielt → Daniel hält sich zurück
    this.warteschlange = [];
  }

  verfuegbar() { return !!(this.synth && this.Utterance && typeof this.synth.speak === 'function'); }

  einAus(neu) {
    this.an = neu === undefined ? !this.an : !!neu;
    this.speicher.setItem(STIMME_SCHLUESSEL, this.an ? 'an' : 'aus');
    if (!this.an && this.synth && typeof this.synth.cancel === 'function') this.synth.cancel();
    return this.an;
  }

  /** Deutsche Stimme wählen: exakt de-DE > de-* > Standard (null). */
  stimmeWaehlen() {
    if (!this.synth || typeof this.synth.getVoices !== 'function') return null;
    const stimmen = this.synth.getVoices() || [];
    return stimmen.find(s => s.lang === 'de-DE') || stimmen.find(s => s.lang && s.lang.startsWith('de')) || null;
  }

  /**
   * Einen Satz sprechen (oder nur als Text liefern).
   * art: 'normal' | 'signal' (Signal darf auch während des Spielens kommen).
   * Gibt immer {text, gesprochen:boolean, grund} zurück – der Aufrufer zeigt
   * den Text in jedem Fall an (ohne Ton nutzbar).
   */
  sprich(text, art = 'normal') {
    if (!text || typeof text !== 'string') return { text: '', gesprochen: false, grund: 'leer' };
    if (!this.an) return { text, gesprochen: false, grund: 'ausgeschaltet' };
    if (this.spieltGerade && art !== 'signal') {
      this.warteschlange.push(text);   // nach dem Durchlauf nachholen, nicht dazwischenrufen
      return { text, gesprochen: false, grund: 'zurueckgestellt-spiel-laeuft' };
    }
    if (!this.verfuegbar()) return { text, gesprochen: false, grund: 'keine-tts-verfuegbar' };
    const u = new this.Utterance(text);
    /* Stimme in allen Tönen (fortgeschrittene.js): Melodie/Betonung/Tempo je
     * Situation + Stufe variieren (ruhig erklären, ermutigen, streng bei
     * Profi+, begeistert bei Erfolg) – keine Cartoon-Verstellung. Ohne das
     * Modul gelten die bisherigen Konstanten. */
    const profil = (typeof stimmProfil === 'function') ? stimmProfil(art, this.stufeId) : null;
    u.lang = 'de-DE'; u.rate = profil ? profil.rate : TTS_RATE; u.pitch = profil ? profil.pitch : TTS_PITCH;
    const stimme = this.stimmeWaehlen(); if (stimme) u.voice = stimme;
    this.synth.speak(u);
    return { text, gesprochen: true, grund: 'ok' };
  }

  /** Nach dem Durchlauf: zurückgehaltene Sätze der Reihe nach sprechen. */
  nachDurchlauf() {
    this.spieltGerade = false;
    const saetze = this.warteschlange.splice(0);
    return saetze.map(s => this.sprich(s));
  }
}

/* ---------- Satz-Generierung NUR aus vorhandenen Lektionsdaten ----------
 * Erlaubte Fakten: titel, bpm, akkord, saiten, buende (aus der Lektion).
 * Fehlt ein Lektionsziel, bleiben die Sätze generisch ohne falsche Fakten. */

function satzBegruessung(lektion, stundeZiel) {
  const ziel = stundeZiel ? ` Unser Ziel heute: ${stundeZiel}.` : '';
  return `Gut, dass du da bist. Wir üben «${lektion.titel}» bei ${lektion.bpm} BPM.${ziel} Ich zeige es dir zuerst, dann spielst du mit.`;
}
function satzErklaerung(lektion) {
  const akkord = lektion.akkord ? ` Der Akkord ist ${lektion.akkord}.` : '';
  const griff = Array.isArray(lektion.buende) ? ` Die Bünde sind ${lektion.buende.join(', ')}.` : '';
  return `Achte auf drei Dinge: Finger früh genug aufsetzen, den Schlag genau auf den Takt bringen und die Saiten ausklingen lassen.${akkord}${griff}`;
}
function satzVormachen(lektion) {
  return `Ich spiele «${lektion.titel}» jetzt einmal vor. Schau zuerst nur auf meine Griffhand, beim zweiten Mal auf die Schlaghand.`;
}
function satzHinweis(art) {
  return { tempo: 'Tempo halten – zähle leise mit: eins, zwei, drei, vier.',
    finger: 'Finger flach aufsetzen, nah am Bundstäbchen.',
    locker: 'Schulter locker lassen, der Schlag kommt aus dem Handgelenk.' }[art] || '';
}
/** Gesprochenes Feedback aus ECHTER Messung (Meisterklasse/Toncheck-Ergebnis). */
function satzFeedback(ergebnis) {
  if (!ergebnis || ergebnis.bewertet === false) {
    return 'Dazu kann ich ehrlich nichts sagen – ich habe zu wenig sicher gehört. Wir spielen die Stelle noch einmal, etwas langsamer.';
  }
  const teile = [];
  if (ergebnis.timing) teile.push(ergebnis.timing.sitzt
    ? `Dein Timing sitzt: ${ergebnis.timing.ok} von ${ergebnis.timing.von} Takten im Takt.`
    : `Beim Timing waren ${ergebnis.timing.von - ergebnis.timing.ok} Takte daneben – die wiederholen wir gezielt.`);
  if (ergebnis.griff && ergebnis.griff.sitzt === true) teile.push('Die Griffe waren sauber.');
  if (ergebnis.griff && ergebnis.griff.sitzt === false) teile.push('Bei den Griffen gab es Fehler – ich zeige dir die Korrektur langsam.');
  if (ergebnis.griff && ergebnis.griff.sitzt === null) teile.push('Welche Griffe es genau waren, konnte ich nicht sicher hören – das lasse ich unbewertet.');
  if (ergebnis.buehnenreif) teile.push('Das war bühnenreif. Stark – und das sage ich nur, weil die Messung es zeigt.');
  return teile.join(' ');
}
function satzAbschluss(lektion, naechsterSchritt) {
  const naechster = naechsterSchritt ? ` Nächster Schritt: ${naechsterSchritt}` : ' Beim nächsten Mal machen wir genau hier weiter.';
  return `Gute Stunde. «${lektion.titel}» haben wir bei ${lektion.bpm} BPM geübt.${naechster} Bis bald – und übe lieber kurz und oft als selten lang.`;
}
function satzMeisterklasse(zustand, extra = '') {
  return { zuhoeren: 'Ich höre jetzt zu. Spiel den Durchlauf ganz, ich melde mich danach.',
    vormachen: 'Ich spiele vor – schau auf meine Finger.',
    feedback: 'Der Durchlauf ist durch. Hier ist mein Feedback.',
    wiederholen: `Noch einmal die Stelle. ${extra}`.trim(),
    bewertung: 'Jetzt meine ehrliche Bewertung deiner Meisterklasse.' }[zustand] || '';
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { DanielStimme, STIMME_SCHLUESSEL, TTS_RATE,
    satzBegruessung, satzErklaerung, satzVormachen, satzHinweis, satzFeedback, satzAbschluss, satzMeisterklasse };
}
