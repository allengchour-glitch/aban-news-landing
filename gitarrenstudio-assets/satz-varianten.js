/* Satz-Varianten-System (NEU, von Muse, 26.12.2026)
 * Feste Regel für ALLE Daniel-Texte (gesprochen + geschrieben, Meisterklasse,
 * Video-Gespräch, Toncheck-Feedback, Coach): Daniel wiederholt sich nicht
 * wortgleich. Sätze entstehen aus Bausteinen:
 *   Einstieg (rotiert) + Inhalt (aus ECHTEN Daten: Akkord, Saite, Takt, BPM,
 *   Fehlerart, Zähler) + Abschluss (rotiert).
 * Wiederholungs-Sperre: Dieselbe Variante kommt nicht zweimal in Folge;
 * zuletzt benutzte Varianten werden im Sitzungs-State gemerkt (optional
 * localStorage 'beatstudio.satzrotation.1') und erst wieder frei, wenn die
 * anderen dran waren. Fach-/Status-Texte der Technik sind ausgenommen.
 * Keine albernen Sprüche, keine erfundenen Fakten: Kontext-Sätze entstehen
 * nur aus mitgegebenen Verlaufszahlen (z. B. Fehler-Zähler, Timing-Vergleich).
 */
'use strict';

const ROTATION_SCHLUESSEL = 'beatstudio.satzrotation.1';

/* Einstiege/Abschlüsse je Aussage-Art. Häufige Typen: 5–6 Varianten. */
const BAUSTEINE = {
  begruessung: {
    einstieg: ['Gut, dass du da bist.', 'Schön, weiter geht es.', 'Bereit für die nächste Runde?', 'Hallo – Gitarre bereit?', 'Weiter im Kurs, Schritt für Schritt.'],
    abschluss: ['Ich zeige es dir zuerst, dann bist du dran.', 'Wir gehen es ruhig an.', 'Erst schauen, dann spielen.', 'Nimm dir Zeit, ich warte.', 'Wir bauen das Stück für Stück auf.'],
  },
  erklaerung: {
    einstieg: ['Achte auf drei Dinge:', 'Wichtig wird heute:', 'Konzentriere dich auf Folgendes:', 'Drei Sachen zählen hier:', 'Hör kurz zu, dann spielst du:'],
    abschluss: ['Alles andere kommt von allein.', 'Mehr musst du dir nicht merken.', 'Das reicht für den Anfang.', 'Den Rest üben die Finger.', 'Wir prüfen es gleich gemeinsam.'],
  },
  vormachen: {
    einstieg: ['Ich spiele es dir vor.', 'Schau mir einmal zu.', 'Ich mache es langsam vor.', 'Einmal von mir, dann von dir:', 'Achtung, ich zeige es:'],
    abschluss: ['Zuerst die Griffhand ansehen.', 'Beim zweiten Mal auf die Schlaghand schauen.', 'Finger gut beobachten.', 'Nicht mitschreiben – nur schauen.', 'Danach bist du dran.'],
  },
  lob: {
    einstieg: ['Sauber gespielt.', 'Das sass.', 'Genau so.', 'Stark – und zwar gemessen, nicht geraten:', 'Das war rund.', 'So klingt Fortschritt:'],
    abschluss: ['Weiter so.', 'Daran halten wir fest.', 'Das darfst du dir merken.', 'Genau dieses Gefühl suchen wir.', 'Darauf bauen wir auf.'],
  },
  tempoHinweis: {
    einstieg: ['Das Tempo wackelt noch.', 'Beim Tempo gibt es Arbeit:', 'Du ziehst davon –', 'Du bleibst etwas zurück –', 'Der Takt ist noch nicht stabil:'],
    abschluss: ['Zähle leise mit.', 'Atme auf der Eins aus.', 'Lieber langsamer und gleichmässig.', 'Wir senken kurz das Tempo.', 'Der Fuss darf mittippen.'],
  },
  wiederholung: {
    einstieg: ['Noch einmal diese Stelle.', 'Diese Takte nehmen wir erneut.', 'Zurück an die schwache Stelle.', 'Einmal mehr, aber langsamer.', 'Genau hier setzen wir noch einmal an.'],
    abschluss: ['Nur diese Takte, nichts sonst.', 'Kurz und gezielt.', 'Danach geht es weiter im Stück.', 'Bis es zweimal sauber läuft.', 'Ohne Druck – in Ruhe.'],
  },
  nichtVerstanden: {
    einstieg: ['Das habe ich nicht verstanden.', 'Da bin ich unsicher, was du meinst.', 'Das war mir nicht klar.', 'Kurz nachgefragt:'],
    abschluss: ['Wähle einfach einen der Knöpfe.', 'Tippe deine Antwort gern auch ein.', 'Oder sag es mit anderen Worten.'],
  },
  abschluss: {
    einstieg: ['Gute Stunde.', 'Das war es für heute.', 'Wir machen hier Schluss – an einem guten Punkt.', 'Stunde geschafft.'],
    abschluss: ['Bis bald.', 'Übe lieber kurz und oft als selten lang.', 'Nächstes Mal machen wir hier weiter.', 'Gitarre wegstellen, Hände ausschütteln.'],
  },
  liveAnsage: {
    einstieg: ['Ich höre jetzt zu.', 'Ich bin ganz Ohr.', 'Spiel los – ich höre zu.', 'Dein Durchlauf, ich höre mit.'],
    abschluss: ['Ich melde mich danach.', 'Spiel den Durchlauf ganz zu Ende.', 'Nicht auf mich achten – einfach spielen.'],
  },
};

/* Korrektur-Inhalte je Fehlerart (Inhalt kommt aus echten Daten, Wortlaut rotiert). */
const KORREKTUR_TEXTE = {
  timingSpaet: d => [
    `In Takt ${d.takt} warst du ${d.ms} Millisekunden zu spät.`,
    `Takt ${d.takt}: der Schlag kam ${d.ms} Millisekunden nach dem Takt.`,
    `${d.ms} Millisekunden Verspätung in Takt ${d.takt} – das holen wir rein.`,
    `Bei Takt ${d.takt} hing der Anschlag ${d.ms} Millisekunden hinterher.`,
  ],
  timingFrueh: d => [
    `In Takt ${d.takt} warst du ${d.ms} Millisekunden zu früh.`,
    `Takt ${d.takt}: ${d.ms} Millisekunden vor dem Schlag – nicht jagen.`,
    `Zu früh in Takt ${d.takt}, um ${d.ms} Millisekunden.`,
    `Bei Takt ${d.takt} warst du dem Takt ${d.ms} Millisekunden voraus.`,
  ],
  falscheSaite: d => [
    `Gehört habe ich Saite ${d.gehoert}, gezeigt hatte ich Saite ${d.erwartet}.`,
    `Das war Saite ${d.gehoert} statt Saite ${d.erwartet}.`,
    `Achtung: Saite ${d.gehoert} klang, gemeint war die ${d.erwartet}.`,
    `Ein Saitenwechsel fehlt: gespielt ${d.gehoert}, Ziel ${d.erwartet}.`,
  ],
  falscherBund: d => [
    `Bund ${d.gehoert} statt Bund ${d.erwartet} – ein Feld daneben.`,
    `Der Finger sass auf Bund ${d.gehoert}, richtig ist Bund ${d.erwartet}.`,
    `Knapp daneben: Bund ${d.gehoert} gehört, Bund ${d.erwartet} war das Ziel.`,
    `In Bund ${d.erwartet} muss der Finger, nicht in Bund ${d.gehoert}.`,
  ],
  zuLeise: d => [
    'Der Anschlag war sehr leise – mehr aus dem Handgelenk.',
    'Fast geflüstert: Der Schlag darf kräftiger kommen.',
    'Zu zaghaft an dieser Stelle – trau dich an die Saite.',
    'Der Ton trug kaum: etwas mehr Anschlag, gleiche Ruhe.',
  ],
};

class SatzMaschine {
  /** speicher optional (localStorage-kompatibel); ohne Speicher gilt die Sperre pro Sitzung. */
  constructor(speicher) {
    this.speicher = speicher || null;
    this.zuletzt = {};        // typ -> Index der zuletzt benutzten Variante
    this.benutzt = {};        // typ -> Set benutzter Indizes im laufenden Zyklus
    this.fehlerZaehler = {};  // fehlerart -> Anzahl in dieser Stunde (echter Verlauf)
    this.letztesTimingMs = null;
    if (this.speicher) {
      try {
        const roh = JSON.parse(this.speicher.getItem(ROTATION_SCHLUESSEL) || 'null');
        if (roh && typeof roh.zuletzt === 'object') this.zuletzt = roh.zuletzt;
      } catch (_) { /* defekt = frisch starten, nichts raten */ }
    }
  }

  _merken(typ, idx) {
    this.zuletzt[typ] = idx;
    if (this.speicher) {
      try { this.speicher.setItem(ROTATION_SCHLUESSEL, JSON.stringify({ zuletzt: this.zuletzt })); } catch (_) {}
    }
  }

  /** Nächste Variante eines Typs wählen – nie dieselbe zweimal in Folge,
   *  und erst wiederholen, wenn alle anderen dran waren (Zyklus). */
  waehle(typ, varianten) {
    if (!Array.isArray(varianten) || !varianten.length) return '';
    if (varianten.length === 1) return varianten[0];
    const benutzt = this.benutzt[typ] || (this.benutzt[typ] = new Set());
    let freie = varianten.map((_, i) => i).filter(i => !benutzt.has(i) && i !== this.zuletzt[typ]);
    if (!freie.length) { benutzt.clear(); freie = varianten.map((_, i) => i).filter(i => i !== this.zuletzt[typ]); }
    const idx = freie[0];
    benutzt.add(idx); this._merken(typ, idx);
    return varianten[idx];
  }

  /** Satz aus Bausteinen: Einstieg + Inhalt + Abschluss, getrennt rotiert. */
  baue(typ, inhalt) {
    const b = BAUSTEINE[typ];
    if (!b) return inhalt || '';
    const teile = [];
    if (b.einstieg) teile.push(this.waehle(typ + ':einstieg', b.einstieg));
    if (inhalt) teile.push(inhalt);
    if (b.abschluss) teile.push(this.waehle(typ + ':abschluss', b.abschluss));
    return teile.join(' ');
  }

  /** Korrektur-Satz zu einer Fehlerart; zählt das Vorkommen echt mit und
   *  baut ab dem 3. Mal den Verlauf in den Satz ein. */
  korrektur(art, daten = {}) {
    const vorlagen = KORREKTUR_TEXTE[art];
    if (!vorlagen) return '';
    this.fehlerZaehler[art] = (this.fehlerZaehler[art] || 0) + 1;
    let satz = this.waehle('korrektur:' + art, vorlagen(daten));
    if (this.fehlerZaehler[art] >= 3) {
      satz += ` Das ist jetzt das ${this.fehlerZaehler[art]}. Mal bei dieser Stelle – die schauen wir uns gezielt an.`;
    }
    return satz;
  }

  /** Timing-Feedback mit echtem Vergleich zum vorigen Durchlauf, wenn vorhanden. */
  timingFeedback(timingMs) {
    const ms = Math.abs(Math.round(timingMs));
    const varianten = timingMs > 0
      ? [`Du warst ${ms} Millisekunden zu spät.`, `${ms} Millisekunden nach dem Takt – der Schlag hing hinterher.`, `Etwas spät diesmal: ${ms} Millisekunden.`]
      : [`Du warst ${ms} Millisekunden zu früh.`, `${ms} Millisekunden vor dem Takt – nicht jagen.`, `Etwas früh diesmal: ${ms} Millisekunden.`];
    const art = timingMs > 0 ? 'timingSpaet' : 'timingFrueh';
    this.fehlerZaehler[art] = (this.fehlerZaehler[art] || 0) + 1;
    let satz = this.waehle('korrektur:' + art + ':ohneTakt', varianten);
    if (this.letztesTimingMs != null && Math.abs(timingMs) < Math.abs(this.letztesTimingMs)) {
      satz += ' Diesmal warst du näher am Takt als vorhin.';
    }
    this.letztesTimingMs = timingMs;
    return satz;
  }
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { SatzMaschine, BAUSTEINE, KORREKTUR_TEXTE, ROTATION_SCHLUESSEL };
}
