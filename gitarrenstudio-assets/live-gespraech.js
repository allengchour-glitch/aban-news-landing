/* Live-Video-Gespräch mit Daniel (NEU, von Muse, 26.12.2026)
 * Besitzer-Entscheid 12:36: Videocall-Format als Herzstück der Meisterklasse.
 * Aufbau wie ein echtes Videogespräch: Daniel gross auf der vorhandenen
 * Bühne, Schüler im kleinen Eigenbild (Kamera, Bild-in-Bild), Steuerleiste
 * (Mikro an/aus, Kamera an/aus, Reden an/aus, Beenden rot), Live-Status
 * (hört zu / denkt nach / spricht / spielt vor).
 *
 * EHRLICHKEIT:
 * - Daniel ist in der UI als KI-Lehrer gekennzeichnet (kennzeichnung()).
 * - Daniel HÖRT über die echte Tonerkennung (Mess-Objekte wie Meisterklasse).
 * - Daniel SIEHT keine Finger: Die Kamera ist Eigenbild/Spiegel. Einzige
 *   Bild-Prüfung in diesem Modul: Helligkeit/Bewegung aus Frame-Mittelwerten
 *   (bildHinweis) – mehr wird nicht behauptet. Ob camera.js im Projekt mehr
 *   kann, war lokal nicht prüfbar (Ordner nicht ausgecheckt) – Grenze offen.
 * - Privatsphäre: Kamera/Mikro nur nach Browser-Freigabe, alles lokal,
 *   KEINE Aufnahme, KEIN Upload (dieses Modul enthält keinen Netz-/Speicher-
 *   Code für Medien). «Beenden» stoppt alle getUserMedia-Tracks wirklich.
 * - Fallbacks: ohne Kamera Ton-Gespräch, ohne Mikro Tippen, ohne TTS/
 *   Spracherkennung Text-Gespräch. Kein Pfad wirft unbehandelt.
 */
'use strict';

const LG_ZUSTAENDE = ['aus', 'begruessung', 'dialog', 'vormachen', 'spielen', 'feedback', 'abschluss', 'beendet'];
const LG_STATUS_TEXT = {
  aus: 'Kein Gespräch', begruessung: 'Daniel begrüsst dich', dialog: 'Daniel hört zu',
  vormachen: 'Daniel spielt vor', spielen: 'Du spielst – Daniel hört zu',
  feedback: 'Daniel gibt Feedback', abschluss: 'Daniel fasst zusammen', beendet: 'Gespräch beendet',
};
/* Klare KI-Kennzeichnung für die UI – kein echter Mensch wird vorgetäuscht. */
const LG_KENNZEICHNUNG = 'Daniel · KI-Lehrer (kein echter Mensch) – er hört dich live über den Toncheck. Deine Kamera ist dein Spiegel: Daniel sieht deine Finger nicht.';

class LiveGespraech {
  /**
   * @param {object} cfg
   * @param {object} [cfg.medien]  {getUserMedia} injizierbar (Tests); Default navigator.mediaDevices.
   * @param {object} [cfg.stimme]  DanielStimme aus daniel-reden.js (sprich/nachDurchlauf) – optional.
   * @param {object} [cfg.saetze]  SatzMaschine aus satz-varianten.js – optional.
   * @param {object} [cfg.lektion] Aktuelle Lektion {titel,bpm,akkord,...}.
   */
  constructor(cfg = {}) {
    this.medien = cfg.medien || (typeof navigator !== 'undefined' ? navigator.mediaDevices : null);
    this.stimme = cfg.stimme || null;
    this.saetze = cfg.saetze || null;
    this.lektion = cfg.lektion || null;
    this.zustand = 'aus';
    this.stream = null;
    this.mikroAn = false; this.kameraAn = false;
    this.eigenbildSichtbar = true;
    this.sprichtGerade = false;      // an TTS-Ereignisse gekoppelt (onstart/onend der Stimme)
    /* Gesprächs-Gedächtnis der Stunde – nur aus echten Ereignissen/Messungen: */
    this.gedaechtnis = { letzterAkkord: null, letzterFehler: null, tempo: this.lektion?.bpm || null, durchlaeufe: 0 };
    this.verlauf = [];               // {von:'schueler'|'daniel', text} – nur im RAM, löschbar per verlaufLoeschen()
  }

  kennzeichnung() { return LG_KENNZEICHNUNG; }
  statusText() { return LG_STATUS_TEXT[this.zustand]; }

  /** Start: Medien NUR nach Freigabe anfordern; jede Ablehnung = Fallback, kein Crash. */
  async starten({ video = true, audio = true } = {}) {
    let medienFehler = null;
    if ((video || audio) && this.medien && typeof this.medien.getUserMedia === 'function') {
      try {
        this.stream = await this.medien.getUserMedia({ video, audio });
        this.kameraAn = video && this.stream.getVideoTracks().some(t => t.readyState === 'live');
        this.mikroAn = audio && this.stream.getAudioTracks().some(t => t.readyState === 'live');
      } catch (fehler) { medienFehler = fehler && fehler.name ? fehler.name : 'unbekannt'; }
    } else if (video || audio) { medienFehler = 'nicht-verfuegbar'; }
    this.zustand = 'begruessung';
    const begruessung = this.lektion
      ? `Hallo, ich bin Daniel, dein KI-Lehrer. Wir sind im Live-Gespräch – ich höre dich über den Toncheck, deine Kamera ist nur dein Spiegel. Heute: «${this.lektion.titel}» bei ${this.gedaechtnis.tempo} BPM.`
      : 'Hallo, ich bin Daniel, dein KI-Lehrer. Ich höre dich über den Toncheck; deine Kamera ist nur dein Spiegel.';
    this._danielSagt(begruessung);
    return { zustand: this.zustand, kameraAn: this.kameraAn, mikroAn: this.mikroAn, medienFehler,
      modus: this.kameraAn ? 'video' : (this.mikroAn ? 'nur-ton' : 'nur-text'),
      hinweis: medienFehler ? 'Ohne Kamera/Mikro geht es trotzdem: Tippe unten oder spiele über den Toncheck. Für Kamera/Mikro braucht der Browser eine sichere Verbindung (HTTPS) und deine Freigabe.' : null };
  }

  _danielSagt(text, art) {
    this.verlauf.push({ von: 'daniel', text });
    if (this.stimme) this.stimme.sprich(text, art);
    return text;
  }

  /** TTS-Kopplung: Die UI setzt Daniel in den Sprechzustand (Mund/Gestik aktiv),
   *  solange die Stimme spricht; beim Zuhören gelegentliches Nicken macht die UI
   *  per Timer – hier nur der Zustand, keine Behauptung über das 3D-Modell. */
  sprechEreignis(art) {
    if (art === 'start') this.sprichtGerade = true;
    if (art === 'ende' || art === 'fehler') this.sprichtGerade = false;
    return this.sprichtGerade;
  }

  mikroUmschalten() {
    if (!this.stream) return { ok: false, grund: 'kein-stream' };
    const tracks = this.stream.getAudioTracks();
    if (!tracks.length) return { ok: false, grund: 'kein-mikro' };
    this.mikroAn = !this.mikroAn;
    tracks.forEach(t => { t.enabled = this.mikroAn; });
    return { ok: true, mikroAn: this.mikroAn };
  }
  kameraUmschalten() {
    if (!this.stream) return { ok: false, grund: 'kein-stream' };
    const tracks = this.stream.getVideoTracks();
    if (!tracks.length) return { ok: false, grund: 'keine-kamera' };
    this.kameraAn = !this.kameraAn;
    tracks.forEach(t => { t.enabled = this.kameraAn; });
    return { ok: true, kameraAn: this.kameraAn };
  }
  eigenbildUmschalten() { this.eigenbildSichtbar = !this.eigenbildSichtbar; return this.eigenbildSichtbar; }

  /** Beenden: ALLE Tracks wirklich stoppen, Zustand sauber zurücksetzen. */
  beenden() {
    let gestoppt = 0;
    if (this.stream) {
      for (const t of this.stream.getTracks()) { try { t.stop(); gestoppt++; } catch (_) {} }
      this.stream = null;
    }
    this.mikroAn = false; this.kameraAn = false; this.sprichtGerade = false;
    this.zustand = 'beendet';
    return { zustand: this.zustand, tracksGestoppt: gestoppt };
  }
  verlaufLoeschen() { this.verlauf = []; return true; }

  /** Einfache, wirklich implementierte Bild-Prüfung: nur Helligkeit (Mittelwert
   *  0..255) und Bewegung (Differenz 0..255). KEINE Finger-/Hand-Erkennung. */
  bildHinweis({ helligkeit, bewegung } = {}) {
    if (!Number.isFinite(helligkeit)) return null;
    if (helligkeit < 25) return 'Dein Bild ist sehr dunkel – mit mehr Licht siehst du dich selbst besser. Daniel hört dich trotzdem.';
    if (helligkeit > 240) return 'Dein Bild ist überstrahlt – etwas weniger direktes Licht hilft dir selbst beim Schauen.';
    if (Number.isFinite(bewegung) && bewegung > 90) return null; // viel Bewegung = Spielen, kein Hinweis nötig
    return null;
  }

  /** Echte Messung aus dem Spiel übernehmen → Gedächtnis + Feedback-Zustand. */
  spielErgebnis(messung) {
    this.gedaechtnis.durchlaeufe++;
    if (messung?.akkord) this.gedaechtnis.letzterAkkord = messung.akkord;
    if (messung?.fehler) this.gedaechtnis.letzterFehler = messung.fehler;
    if (Number.isFinite(messung?.tempo)) this.gedaechtnis.tempo = messung.tempo;
    this.zustand = 'feedback';
    if (this.stimme && typeof this.stimme.nachDurchlauf === 'function') this.stimme.nachDurchlauf();
    return { ...this.gedaechtnis };
  }

  /**
   * Schüler-Eingabe (Sprache de-DE / Text / Schnell-Knopf) → Intent + Aktion.
   * Intents bewusst klein und ehrlich; Unbekanntes = Rückfrage mit Auswahl.
   */
  schuelerSagt(text) {
    const roh = String(text || '').trim();
    this.verlauf.push({ von: 'schueler', text: roh });
    const t = roh.toLowerCase();
    const antwort = (intent, satz, aktion = null, optionen = null) =>
      ({ intent, text: this._danielSagt(satz), aktion, optionen });

    if (/^(weiter|nächste|naechste|nächste übung|weiter gehts|next)\b/.test(t)) {
      /* Schnell-Lerner-Fluss (Fortgeschrittene): nächste Übung ohne Menü-Weg. */
      return antwort('weiter', 'Weiter geht es – nächste Übung. Ein sauberer Lauf am Ziel-Tempo zählt, dann sind wir schon weiter.', 'naechste-uebung');
    }
    if (/(zeig|vormachen|vorzeigen|spiel.*vor)/.test(t)) {
      this.zustand = 'vormachen';
      return antwort('vormachen', 'Gern – ich spiele es langsam vor. Schau auf meine Griffhand.', 'vormachen');
    }
    if (/(langsam|tempo.*runter|zu schnell)/.test(t)) {
      this.gedaechtnis.tempo = Math.max(40, (this.gedaechtnis.tempo || 60) - 6);
      return antwort('langsamer', `Einverstanden – wir gehen auf ${this.gedaechtnis.tempo} BPM. Gleichmässig schlägt schnell.`, 'tempo', );
    }
    if (/(noch ?mal|wiederhol|von vorn)/.test(t)) {
      this.zustand = 'spielen';
      const stelle = this.gedaechtnis.letzterFehler
        ? ` Wir nehmen die Stelle mit dem letzten Fehler: ${this.gedaechtnis.letzterFehler}.`
        : '';
      return antwort('wiederholen', 'Noch einmal – ich höre wieder zu.' + stelle, 'stelle-wiederholen');
    }
    if (/(war das richtig|stimmt das|richtig gespielt|gut so)/.test(t)) {
      if (!this.gedaechtnis.durchlaeufe) {
        return antwort('bewertung-fehlt', 'Das kann ich erst sagen, wenn ich dich einmal gehört habe. Spiel einen Durchlauf – ich höre zu und messe mit.', 'zuhoeren-starten');
      }
      const bezug = this.gedaechtnis.letzterFehler
        ? `Zuletzt ist mir aufgefallen: ${this.gedaechtnis.letzterFehler}.`
        : 'Beim letzten Durchlauf ist mir kein Fehler aufgefallen, den ich sicher benennen könnte.';
      return antwort('bewertung', `${bezug} Aktuelles Tempo: ${this.gedaechtnis.tempo} BPM${this.gedaechtnis.letzterAkkord ? `, letzter Akkord: ${this.gedaechtnis.letzterAkkord}` : ''}.`, null);
    }
    /* Erklär-Intents für Fortgeschrittene (erklaerung.js, 26.12.2026):
       Daniel antwortet mit der passenden Erklär-Schicht (Warum / Technik /
       Fehler-Kontrolle) – gesprochen über die Stimme (via _danielSagt) + Text.
       Ohne geladenes Erklär-Modul: ehrliche Kurzantwort statt Schweigen. */
    if (typeof erklaerIntent !== 'undefined' && typeof erklaerAntwort !== 'undefined') {
      const eIntent = erklaerIntent(roh);
      if (eIntent) {
        const ctx = {
          typ: (this.lektion && this.lektion.typ) || 'wechsel',
          akkorde: this.lektion && this.lektion.akkord ? [this.lektion.akkord, 'Am'] : ['Em', 'Am'],
          folge: this.lektion && this.lektion.akkord ? [this.lektion.akkord, 'Am'] : ['Em', 'Am'],
          bpm: this.gedaechtnis.tempo || (this.lektion && this.lektion.bpm) || 68,
          muster: (this.lektion && this.lektion.muster) || 'Schlag',
        };
        const text = erklaerAntwort(eIntent, ctx, {
          saetze: this.saetze || undefined,
          gemessen: this.gedaechtnis.durchlaeufe > 0,
          letzterFehler: this.gedaechtnis.letzterFehler || undefined,
        });
        return antwort('erklaer-' + eIntent, text, null);
      }
    }
    if (/(toncheck|stimm|tuner|prüf.*ton|hoer.*zu|zuhören)/.test(t)) {
      this.zustand = 'spielen';
      return antwort('toncheck', 'Ich höre zu – der Toncheck läuft. Spiel, wenn du bereit bist.', 'toncheck-starten');
    }
    if (/(schluss|ende|fertig|danke|tschüss|aufhören)/.test(t)) {
      this.zustand = 'abschluss';
      return antwort('abschluss', 'Gute Stunde. Ich fasse zusammen, was die Messung gezeigt hat – den Rest üben wir nächstes Mal.', 'bewertung-zeigen');
    }
    /* Sackgasse ehrlich abfangen – mit Auswahl statt Schweigen oder Raten. */
    return antwort('nicht-verstanden',
      'Das habe ich nicht verstanden – meinst du: Soll ich es vormachen, oder willst du wissen, ob dein letzter Durchlauf richtig war?',
      null, ['Zeig mir das', 'War das richtig?']);
  }
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { LiveGespraech, LG_ZUSTAENDE, LG_STATUS_TEXT, LG_KENNZEICHNUNG };
}
