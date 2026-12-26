/* Meisterklasse – Live-Lehrer-KI (NEU, von Muse, 26.12.2026)
 * Original geschrieben. Echter Modus für das Gitarrenstudio, KEIN Fake:
 * Daniel "hört" nur über Mess-Objekte zu, die die vorhandene Tonerkennung
 * (toncheck.js / mitspielohr.js / beatcheck.js im Projekt) liefert.
 * Dieses Modul erfindet keine Erkennung: Kommt keine oder unsichere Messung,
 * sagt Daniel das offen und nutzt den Fallback (Takt-Modus, langsameres
 * Tempo, Selbsteinschätzung) – siehe grenzeMelden().
 *
 * Ablauf (Live-Stunde): aufwaermen → vormachen → zuhoeren → feedback →
 * (korrektur zeigen → erneut zuhoeren) → bewertung.
 * Fortschritt: eigener Schlüssel 'beatstudio.meisterklasse.1'
 * (bestehende Schlüssel wie beatstudio.kurs.1 bleiben unberührt).
 */
'use strict';

const MK_SCHLUESSEL = 'beatstudio.meisterklasse.1';

const MK_PHASEN = ['aufwaermen', 'vormachen', 'zuhoeren', 'feedback', 'bewertung'];
const MK_STATUS_TEXT = {
  bereit: 'Bereit',
  aufwaermen: 'Daniel wärmt mit dir auf',
  vormachen: 'Daniel spielt vor – schau auf die Finger',
  zuhoeren: 'Daniel hört zu …',
  feedback: 'Daniel gibt Feedback',
  bewertung: 'Meisterklasse-Bewertung',
};

/* Etappen nur aus VERIFIZIERTEN Projektdaten (Screenshot/HTML, 26.12.2026):
 * Profi 05–08 mit Titel+BPM und der Bühnencheck (8 bis 32 Takte).
 * Lektionen 01–04 werden bei der Integration aus den Profi-Daten des
 * Projekts injiziert (config.lektionen) – hier NICHT erfunden. */
const MK_ETAPPEN_STAND = [
  { id: 'pro-05', titel: 'Der federnde Daumen', bpm: 80, art: 'buehnenreife' },
  { id: 'pro-06', titel: 'Zwei Wege zum Akkord', bpm: 68, art: 'buehnenreife' },
  { id: 'pro-07', titel: 'Versetzte Akzente', bpm: 80, art: 'buehnenreife' },
  { id: 'pro-08', titel: 'Finale mit Auftakt', bpm: 84, art: 'buehnenreife' },
  { id: 'buehnencheck', titel: 'Bühnencheck (Meisterklasse-Prüfung)', bpm: 68, art: 'pruefung', takte: '8 bis 32' },
];

/** Ehrlichkeits-Schwelle: unter 60 % Sicherheit keine Aussage zum Griff. SETZUNG. */
const SICHERHEIT_MIN = 0.6;
/** Timing-Fenster in ms: |Abweichung| darüber = Daniel meldet es. SETZUNG. */
const TIMING_FENSTER_MS = 80;

class MeisterklasseSitzung {
  /**
   * @param {object} cfg
   * @param {Array}  [cfg.lektionen]  Etappen aus den echten Profi-Daten des Projekts.
   * @param {object} [cfg.speicher]   localStorage-kompatibel (getItem/setItem); Default: Speicher im RAM.
   * @param {function} [cfg.jetzt]    Zeitquelle für Tests.
   */
  constructor(cfg = {}) {
    this.lektionen = Array.isArray(cfg.lektionen) && cfg.lektionen.length ? cfg.lektionen : MK_ETAPPEN_STAND;
    this.speicher = cfg.speicher || (() => { const m = new Map(); return {
      getItem: k => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)) }; })();
    this.jetzt = cfg.jetzt || (() => Date.now());
    this.phase = 'bereit';
    this.etappe = null;
    this.tempo = null;          // aktuelles Übungs-Tempo (BPM)
    this.zielTempo = null;
    this.messungen = [];        // nur echte Mess-Objekte der Tonerkennung
    this.schwacheTakte = new Set();
    this.saubereDurchlaeufe = 0;
    this.fortschritt = this._laden();
  }

  _laden() {
    try {
      const roh = this.speicher.getItem(MK_SCHLUESSEL);
      const daten = roh ? JSON.parse(roh) : null;
      if (daten && daten.version === 1 && typeof daten.bestanden === 'object') return daten;
    } catch (_) { /* defekter Stand wird ehrlich verworfen, nicht repariert geraten */ }
    return { version: 1, bestanden: {}, sitzungen: 0, letzteBewertung: null };
  }

  _sichern() {
    this.speicher.setItem(MK_SCHLUESSEL, JSON.stringify(this.fortschritt));
  }

  /** Stunde starten: Etappe wählen, Tempo = Zieltempo der Lektion. */
  starten(etappenId) {
    const e = this.lektionen.find(l => l.id === etappenId);
    if (!e) throw new Error('Unbekannte Meisterklasse-Etappe: ' + etappenId);
    this.etappe = e;
    this.zielTempo = e.bpm;
    this.tempo = e.bpm;
    this.messungen = [];
    this.schwacheTakte = new Set();
    this.saubereDurchlaeufe = 0;
    this.phase = 'aufwaermen';
    return { phase: this.phase, status: MK_STATUS_TEXT.aufwaermen,
      ansage: `Wir wärmen uns mit «${e.titel}» auf – langsam und locker, Zieltempo ${e.bpm} BPM. Ich höre erst nur auf dein Timing.` };
  }

  /** Phasen nur in der vorgesehenen Reihenfolge; Wiederholung führt zurück ins Zuhören. */
  weiter() {
    const folge = { aufwaermen: 'vormachen', vormachen: 'zuhoeren', zuhoeren: 'feedback',
      feedback: 'bewertung', bewertung: 'bewertung' };
    if (!(this.phase in folge)) throw new Error('Stunde zuerst starten.');
    this.phase = folge[this.phase];
    return { phase: this.phase, status: MK_STATUS_TEXT[this.phase] || this.phase };
  }

  /** Schwache Stelle gezielt wiederholen: zurück ins Zuhören, Tempo runter. */
  stelleWiederholen() {
    if (!this.schwacheTakte.size) return { ok: false, grund: 'Keine schwache Stelle gemessen – nichts zu wiederholen.' };
    this.phase = 'zuhoeren';
    this.tempo = Math.max(40, this.tempo - 6);
    return { ok: true, phase: this.phase, tempo: this.tempo,
      takte: [...this.schwacheTakte].sort((a, b) => a - b),
      ansage: `Wir nehmen die schwache Stelle noch einmal – bei ${this.tempo} BPM, nur diese Takte.` };
  }

  /**
   * Eine echte Messung der vorhandenen Tonerkennung entgegennehmen.
   * messung: {takt, timingMs, erwartet:{saite,bund}, gehoert:{saite,bund}|null,
   *           dynamik:0..1|null, sicherheit:0..1}
   * Gibt Daniels konkrete Rückmeldung zurück – oder ehrlich die Grenze.
   */
  messungAnnehmen(m) {
    if (this.phase !== 'zuhoeren') throw new Error('Daniel hört nur in der Phase «zuhoeren» zu.');
    if (!m || !Number.isInteger(m.takt) || !Number.isFinite(m.timingMs)) {
      throw new Error('Messung unvollständig (Takt/Timing fehlen) – keine Bewertung möglich.');
    }
    this.messungen.push(m);
    const hinweise = [];

    if (Math.abs(m.timingMs) > TIMING_FENSTER_MS) {
      this.schwacheTakte.add(m.takt);
      hinweise.push(m.timingMs > 0
        ? `Takt ${m.takt}: Du warst ${Math.round(m.timingMs)} ms zu spät dran. Atme auf der Eins aus und zähle leise mit.`
        : `Takt ${m.takt}: Du warst ${Math.round(-m.timingMs)} ms zu früh. Lass den Schlag ankommen, nicht jagen.`);
    }
    if (m.gehoert == null || !Number.isFinite(m.sicherheit) || m.sicherheit < SICHERHEIT_MIN) {
      /* Grenze offen sagen – KEINE Griff-Aussage ohne sichere Erkennung. */
      hinweise.push(this.grenzeMelden(m));
    } else if (m.erwartet && (m.gehoert.saite !== m.erwartet.saite || m.gehoert.bund !== m.erwartet.bund)) {
      this.schwacheTakte.add(m.takt);
      hinweise.push(`Takt ${m.takt}: Gehört habe ich Saite ${m.gehoert.saite}, Bund ${m.gehoert.bund} – ` +
        `zeigen wollte ich Saite ${m.erwartet.saite}, Bund ${m.erwartet.bund}. Schau auf meine Finger, ich zeige die Korrektur langsam.`);
    }
    if (m.dynamik != null && m.dynamik < 0.25) {
      hinweise.push(`Takt ${m.takt}: Der Anschlag war sehr leise. Etwas mehr aus dem Handgelenk, nicht aus der Schulter.`);
    }
    if (!hinweise.length) hinweise.push(`Takt ${m.takt}: Sauber – Timing und Griff sitzen. Weiter so.`);
    return { takt: m.takt, hinweise, schwach: this.schwacheTakte.has(m.takt) };
  }

  /** Ehrliche Grenze der Erkennung + Fallback, statt etwas vorzutäuschen. */
  grenzeMelden(m) {
    return `Takt ${m.takt}: Welche Saite und welcher Bund das genau war, konnte ich nicht sicher hören. ` +
      'Wir machen es im Takt-Modus weiter: Spiele die Stelle halb so schnell und sage mir selbst, ob der Griff sauber klang – dann zeige ich ihn dir noch einmal.';
  }

  /** Nach einem Durchlauf: Tempo live anpassen (runter bei Fehlern, rauf nur nach 2 sauberen Läufen). */
  durchlaufAuswerten() {
    if (!this.messungen.length) return { ok: false, grund: 'Noch keine Messung – Daniel bewertet nichts ohne zu hören.' };
    const fehler = this.schwacheTakte.size;
    if (fehler > 0) {
      this.saubereDurchlaeufe = 0;
      this.tempo = Math.max(40, this.tempo - 6);
      return { ok: true, tempo: this.tempo, richtung: 'runter',
        ansage: `${fehler} schwache Stelle(n) gefunden. Wir senken auf ${this.tempo} BPM und wiederholen genau diese Takte.` };
    }
    this.saubereDurchlaeufe++;
    if (this.saubereDurchlaeufe >= 2 && this.tempo < this.zielTempo) {
      this.tempo = Math.min(this.zielTempo, this.tempo + 4);
      return { ok: true, tempo: this.tempo, richtung: 'rauf',
        ansage: `Zwei saubere Durchläufe – wir gehen auf ${this.tempo} BPM hoch, Schritt für Schritt Richtung Zieltempo.` };
    }
    return { ok: true, tempo: this.tempo, richtung: 'gleich',
      ansage: 'Sauberer Durchlauf. Noch einer in diesem Tempo, dann steigern wir.' };
  }

  /** Abschluss: ehrliche Bewertung nur aus gemessenen Takten; ohne Daten keine Note. */
  bewerten() {
    this.phase = 'bewertung';
    const n = this.messungen.length;
    if (!n) return { bewertet: false, grund: 'Keine Messungen – keine Bewertung. Das wäre geraten, und das mache ich nicht.' };
    const timingOk = this.messungen.filter(m => Math.abs(m.timingMs) <= TIMING_FENSTER_MS).length;
    const griffMessbar = this.messungen.filter(m => m.gehoert != null && m.sicherheit >= SICHERHEIT_MIN);
    const griffOk = griffMessbar.filter(m => m.erwartet && m.gehoert.saite === m.erwartet.saite && m.gehoert.bund === m.erwartet.bund).length;
    const b = {
      bewertet: true,
      takteGemessen: n,
      timing: { ok: timingOk, von: n, sitzt: timingOk / n >= 0.8 },
      griff: griffMessbar.length
        ? { ok: griffOk, von: griffMessbar.length, sitzt: griffOk / griffMessbar.length >= 0.8 }
        : { ok: null, von: 0, sitzt: null, hinweis: 'Griff konnte nicht sicher genug erkannt werden – unbewertet.' },
      buehnenreif: false,
      naechsteSchritte: [],
    };
    b.buehnenreif = b.timing.sitzt && b.griff.sitzt === true && this.tempo >= this.zielTempo;
    if (!b.timing.sitzt) b.naechsteSchritte.push('Timing: schwache Takte im Takt-Modus bei reduziertem Tempo wiederholen.');
    if (b.griff.sitzt === false) b.naechsteSchritte.push('Griffwechsel: Ansatz → Kontakt → Ausklang in Zeitlupe üben (Wechsel üben).');
    if (b.griff.sitzt === null) b.naechsteSchritte.push('Griff: mit Kopfhörern und ruhiger Umgebung erneut spielen, damit Daniel sicher hört.');
    if (b.buehnenreif) b.naechsteSchritte.push('Bühnenreif für diese Etappe – nächste Etappe in «Deine Stunde heute» übernehmen.');
    if (b.buehnenreif && this.etappe) {
      this.fortschritt.bestanden[this.etappe.id] = { am: this.jetzt(), tempo: this.tempo };
    }
    this.fortschritt.sitzungen++;
    this.fortschritt.letzteBewertung = { etappe: this.etappe?.id || null, buehnenreif: b.buehnenreif, am: this.jetzt() };
    this._sichern();
    return b;
  }
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { MeisterklasseSitzung, MK_SCHLUESSEL, MK_ETAPPEN_STAND, MK_STATUS_TEXT, MK_PHASEN };
}
