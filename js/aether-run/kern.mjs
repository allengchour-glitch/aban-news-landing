// Aether Run 3D – Kern: reine Lauf-Logik ohne DOM/Three.
// Tempo-Rampe, Strecken-Generator (Seed), Kollisionen, Punkte, Resonanz.
// Wird im Browser vom Spiel und in Node von den Test-Suiten benutzt.
//
// Reihen-Modell: Die Strecke ist in Reihen à 10 m gerastert. Jede Reihe hat
// genau EINEN Hindernis-Typ (darum sind Sprung + Gleiten nie gleichzeitig
// erzwungen) und eine garantiert sichere Spur ("sicher"), die der Generator
// nie mit Wand/Stein blockiert und die sich um höchstens 1 Spur pro
// 3 Reihen verschiebt. So hat jede erzeugte Strecke eine machbare Linie –
// der Generator-Fairness-Test beweist das per BFS über genau diese Regeln.

export const SPUR_BREITE = 2.2;          // Meter zwischen den Spuren
export const REIHEN_ABSTAND = 10;        // Meter pro Reihe
export const SEGMENT_LAENGE = 40;        // Meter pro Segment (4 Reihen)
export const SPUREN = [-1, 0, 1];
export const SCHRITT = 1 / 120;          // fester Simulations-Schritt (s)
export const SPRUNG_V = 8.5;             // Sprung-Anfangstempo (m/s)
export const GRAV = 22;                  // Fallbeschleunigung (m/s^2, straff)
export const GLEIT_DAUER = 0.8;          // Rutsch-Dauer (s)
export const PUFFER_S = 0.12;            // Eingabe-Puffer (s)
export const OVERDRIVE_S = 5;            // Overdrive-Dauer (s)
export const DASH_S = 0.45;              // Dash-Dauer (s)
export const DASH_KOSTEN = 3;            // Resonanz-Kosten des Dash
export const RESONANZ_MAX = 10;

export const STUFEN = {
  gleiter: { name: 'Gleiter',    start: 12, rampe: 0.25, kap: 24, leben: 2, punkteFaktor: 1, dichte: 0.8 },
  runner:  { name: 'Runner',     start: 14, rampe: 0.35, kap: 30, leben: 1, punkteFaktor: 1, dichte: 1.0 },
  sturm:   { name: 'Äthersturm', start: 18, rampe: 0.50, kap: 38, leben: 1, punkteFaktor: 2, dichte: 1.25 },
};

export const REGELN = {
  ringPunkte: 25,
  nahPunkte: 15,
  gleitPunkte: 10,        // Bonus für sauberes Gleiten unter einem Balken
  resonanzRing: 2,
  resonanzNah: 1,
  resonanzSauber: 1,
};

export function tempoBei(stufeKey, distanz) {
  const s = STUFEN[stufeKey];
  if (!s) throw new Error('unbekannte Stufe: ' + stufeKey);
  return Math.min(s.kap, s.start + s.rampe * (distanz / 100));
}

export function distanzStufeBei(distanz) {
  return Math.floor(distanz / 250) + 1;
}

// Welt-Index (0 Basalt/Orange, 1 Orbit/Cyan, 2 Perihelion/Violett),
// wechselt alle 500 m am Portal.
export function weltBei(distanz) {
  return Math.floor(distanz / 500) % 3;
}

export function istPortalReihe(r) {
  return r > 0 && r % 50 === 0; // Reihe alle 500 m
}

export function medailleFuer(distanz) {
  if (distanz >= 2000) return 'Gold';
  if (distanz >= 1000) return 'Silber';
  if (distanz >= 500) return 'Bronze';
  return null;
}

export function wochenSchluessel(datum) {
  // ISO-Woche als 'JJJJ-Www' – ehrlicher Schlüssel für die Wochen-Distanz.
  const d = new Date(Date.UTC(datum.getFullYear(), datum.getMonth(), datum.getDate()));
  const tag = (d.getUTCDay() + 6) % 7; // Mo=0
  d.setUTCDate(d.getUTCDate() - tag + 3); // Donnerstag dieser Woche
  const jahrStart = new Date(Date.UTC(d.getUTCFullYear(), 0, 4));
  const tagStart = (jahrStart.getUTCDay() + 6) % 7;
  jahrStart.setUTCDate(jahrStart.getUTCDate() - tagStart + 3);
  const woche = 1 + Math.round((d - jahrStart) / (7 * 24 * 3600 * 1000));
  return d.getUTCFullYear() + '-W' + String(woche).padStart(2, '0');
}

// --- Deterministischer Zufall -------------------------------------------

export function mulberry32(a) {
  a = a >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function hashSeed(seed, i) {
  let h = (seed >>> 0) ^ Math.imul((i | 0) + 0x9E3779B9, 0x85EBCA6B);
  h = Math.imul(h ^ (h >>> 13), 0xC2B2AE35);
  return (h ^ (h >>> 16)) >>> 0;
}

// --- Strecken-Generator ---------------------------------------------------
// Erzeugt Reihen der Reihe nach (steigende Reihen-Nummer) und puffert sie.
// Gleicher Seed + gleiche Stufe => exakt gleiche Strecke (Geist-Replays).

const TYPEN = ['leer', 'wand', 'barriere', 'balken', 'luecke', 'rampe', 'nebel', 'stein', 'portal'];

export class StreckenGenerator {
  constructor(seed, stufeKey) {
    if (!STUFEN[stufeKey]) throw new Error('unbekannte Stufe: ' + stufeKey);
    this.seed = seed >>> 0;
    this.stufe = STUFEN[stufeKey];
    this.rng = mulberry32(hashSeed(this.seed, 0xA37E));
    this.reihen = new Map();
    this.erzeugtBis = -1;
    this.sicher = 0;              // aktuell garantiert sichere Spur
    this.sicherSeit = 0;          // Reihe des letzten Sicher-Wechsels
    this.letztesHindernis = -10;  // Reihe des letzten echten Hindernisses
    this.lueckeRest = 0;          // noch ausstehende Lücken-Reihen (nach Rampe)
    this.nachLueckeLeer = false;  // erste Reihe nach einer Lücke bleibt leer
    this.letzteRampe = -100;
  }

  reihe(r) {
    if (r < 0) throw new Error('negative Reihe');
    while (this.erzeugtBis < r) {
      this.erzeugtBis++;
      this.reihen.set(this.erzeugtBis, this._erzeuge(this.erzeugtBis));
    }
    return this.reihen.get(r);
  }

  // Kurven-Richtung eines Segments (-1/0/1), deterministisch pro Segment.
  segmentKurve(i) {
    return this._kurve(i);
  }

  _kurve(i) {
    const rng = mulberry32(hashSeed(this.seed, 7919 * (i + 1) + 13));
    if (i % 4 !== 2) return 0;
    return rng() < 0.5 ? -1 : 1;
  }

  _erzeuge(r) {
    const z = r * REIHEN_ABSTAND;
    const basis = { r, z, typ: 'leer', spuren: [], ring: null, sicher: this.sicher };
    if (z < 30) return basis; // Anlauf ohne Hindernisse

    if (istPortalReihe(r)) { basis.typ = 'portal'; return basis; }

    if (this.lueckeRest > 0) {
      this.lueckeRest--;
      basis.typ = 'luecke';
      basis.spuren = [-1, 0, 1];
      if (this.lueckeRest === 0) this.nachLueckeLeer = true;
      return basis;
    }
    if (this.nachLueckeLeer) {
      this.nachLueckeLeer = false;
      this.letztesHindernis = r;
      return basis;
    }

    // Sichere Spur darf sich frühestens alle 3 Reihen um 1 verschieben.
    if (r - this.sicherSeit >= 3 && this.rng() < 0.45) {
      const ziel = this.sicher + (this.rng() < 0.5 ? -1 : 1);
      if (ziel >= -1 && ziel <= 1) { this.sicher = ziel; this.sicherSeit = r; }
      basis.sicher = this.sicher;
    }

    const ds = distanzStufeBei(z);
    const rng = this.rng;

    // Nebel ist kein Hindernis (nur Sicht) und darf jederzeit auftauchen.
    if (ds >= 2 && rng() < 0.10) {
      basis.typ = 'nebel';
      this._ringVielleicht(basis, rng);
      return basis;
    }

    const abstandOk = r - this.letztesHindernis >= 2;
    const p = Math.min(0.30 + 0.04 * (ds - 1), 0.55) * this.stufe.dichte;
    if (abstandOk && rng() < p) {
      const art = this._waehleArt(ds, r, rng);
      if (art) {
        basis.typ = art;
        if (art === 'wand') {
          const andere = SPUREN.filter(s => s !== this.sicher);
          basis.spuren = rng() < 0.45 ? andere.slice() : [andere[Math.floor(rng() * 2)]];
        } else if (art === 'barriere' || art === 'balken') {
          basis.spuren = this._hindernisSpuren(rng);
        } else if (art === 'stein') {
          const andere = SPUREN.filter(s => s !== this.sicher);
          basis.spuren = [andere[Math.floor(rng() * 2)]];
        } else if (art === 'luecke') {
          basis.spuren = [-1, 0, 1];
        } else if (art === 'rampe') {
          basis.spuren = [];
          this.lueckeRest = 3;
          this.letzteRampe = r;
        }
        this.letztesHindernis = r;
      }
    }
    this._ringVielleicht(basis, rng);
    return basis;
  }

  _hindernisSpuren(rng) {
    // Barriere/Balken: 1–3 Spuren belegt; die sichere Spur ist per Aktion
    // (Sprung/Gleiten) immer passierbar, darum darf sie belegt sein.
    const w = rng();
    if (w < 0.4) return [SPUREN[Math.floor(rng() * 3)]];
    if (w < 0.75) {
      const a = SPUREN[Math.floor(rng() * 3)];
      let b = SPUREN[Math.floor(rng() * 3)];
      if (b === a) b = SPUREN[(SPUREN.indexOf(a) + 1) % 3];
      return [a, b];
    }
    return [-1, 0, 1];
  }

  _ringVielleicht(basis, rng) {
    if (basis.typ === 'luecke' || basis.typ === 'rampe' || basis.typ === 'portal') return;
    if (rng() < 0.30) {
      basis.ring = rng() < 0.7 ? basis.sicher : SPUREN[Math.floor(rng() * 3)];
    }
  }

  _waehleArt(ds, r, rng) {
    const liste = [['wand', 3], ['barriere', 3]];
    if (ds >= 2) liste.push(['balken', 2.5]);
    if (ds >= 3) { liste.push(['stein', 1.5]); liste.push(['luecke', 1.2]); }
    if (ds >= 4 && r - this.letzteRampe >= 25) liste.push(['rampe', 0.9]);
    let summe = 0;
    for (const [, g] of liste) summe += g;
    let x = rng() * summe;
    for (const [art, g] of liste) { x -= g; if (x <= 0) return art; }
    return 'wand';
  }
}

// --- Kollisions-Regeln ------------------------------------------------------
// zustand: { y, gleiten, gleitflug }
// Ergebnis: 'durch' | 'sturz' | 'nah' | 'rampe'
// 'nah' = knapp an Wand/Stein vorbei (Belohnungs-Moment, kein Schaden).

export function pruefeReihe(reihe, spur, zustand) {
  const effY = zustand.gleitflug ? 1.5 : (zustand.y || 0);
  switch (reihe.typ) {
    case 'leer':
    case 'nebel':
    case 'portal':
      return 'durch';
    case 'rampe':
      return 'rampe';
    case 'wand':
    case 'stein': {
      if (reihe.spuren.includes(spur)) return 'sturz';
      if (reihe.spuren.some(s => Math.abs(s - spur) === 1)) return 'nah';
      return 'durch';
    }
    case 'barriere': {
      if (!reihe.spuren.includes(spur)) return 'durch';
      return (effY > 0.9 || zustand.gleitflug) ? 'durch' : 'sturz';
    }
    case 'balken': {
      if (!reihe.spuren.includes(spur)) return 'durch';
      if (zustand.gleiten) return 'durch';
      return 'sturz';
    }
    case 'luecke': {
      return (effY > 0.9 || zustand.gleitflug) ? 'durch' : 'sturz';
    }
    default:
      return 'durch';
  }
}

// Ring wird eingesammelt, wenn die Spur stimmt, kein Sturz passiert und der
// Ring nicht hinter einer Barriere in Bodennähe hängt (dann braucht es Sprung).
export function ringGesammelt(reihe, spur, zustand, ergebnis) {
  if (reihe.ring === null || reihe.ring !== spur || ergebnis === 'sturz') return false;
  if (reihe.typ === 'barriere' && reihe.spuren.includes(spur)) {
    return (zustand.y || 0) > 0.5 || !!zustand.gleitflug;
  }
  return true;
}

// --- Der Lauf (Simulation) --------------------------------------------------

export class Lauf {
  constructor({ seed = 1, stufe = 'runner' } = {}) {
    if (!STUFEN[stufe]) throw new Error('unbekannte Stufe: ' + stufe);
    this.stufeKey = stufe;
    this.stufe = STUFEN[stufe];
    this.generator = new StreckenGenerator(seed, stufe);
    this.status = 'laeuft'; // 'laeuft' | 'sturz'
    this.schrittZaehler = 0;
    this.laufzeit = 0;
    this.distanz = 0;
    this.spurPos = 0;       // kontinuierlich, in Spuren (-1..1)
    this.zielSpur = 0;
    this.y = 0;
    this.vy = 0;
    this.gleitenT = 0;
    this.gleitflug = false;
    this.gleitZielZ = 0;
    this.dashT = 0;
    this.resonanz = 0;
    this.overdriveT = 0;
    this.schild = false;
    this.unverwundbarT = 0;
    this.leben = this.stufe.leben;
    this.punkte = 0;
    this.punkteDistanz = 0;
    this.ringe = 0;
    this.nahZahl = 0;
    this.letzteReihe = -1;
    this.letzteDistanzStufe = 1;
    this.letzteWelt = 0;
    this.geistProben = [];
    this._naechsteProbe = 0;
    this._puffer = null;      // { aktion:'sprung', bisSchritt }
    this._gleitenBeiLandung = false;
    this._geplant = [];       // geplante Eingaben { schritt, aktion }
    this.eingabeLog = [];     // { schritt, aktion } – für Geist-Replays
    this.sturzGrund = null;
  }

  get tempo() { return tempoBei(this.stufeKey, this.distanz); }
  get tempoEff() { return this.tempo * (this.dashT > 0 ? 1.3 : 1); }
  get gleiten() { return this.gleitenT > 0; }
  get overdrive() { return this.overdriveT > 0; }
  get spur() { return Math.round(this.spurPos); }

  // Eingabe sofort (beiSchritt weglassen) oder für einen festen Schritt
  // geplant (Geist-Replay / Tests – so ist das Ergebnis unabhängig davon,
  // in welchen dt-Häppchen schritt() aufgerufen wird).
  eingabe(aktion, beiSchritt) {
    if (beiSchritt !== undefined && beiSchritt > this.schrittZaehler) {
      this._geplant.push({ schritt: beiSchritt, aktion });
      return;
    }
    this._wendeAn(aktion);
  }

  _wendeAn(aktion) {
    this.eingabeLog.push({ schritt: this.schrittZaehler, aktion });
    if (this.status !== 'laeuft') return;
    switch (aktion) {
      case 'links':
        this.zielSpur = Math.max(-1, this.zielSpur - 1);
        break;
      case 'rechts':
        this.zielSpur = Math.min(1, this.zielSpur + 1);
        break;
      case 'sprung':
        if (this.gleitflug) break;
        if (this.y <= 0) this._springe();
        else this._puffer = { aktion: 'sprung', bisSchritt: this.schrittZaehler + Math.round(PUFFER_S * 120) };
        break;
      case 'gleiten':
        if (this.gleitflug) break;
        if (this.y > 0.3) { this.vy = Math.min(this.vy, -20); this._gleitenBeiLandung = true; }
        else this.gleitenT = GLEIT_DAUER;
        break;
      case 'dash':
        if (!this.overdrive && this.resonanz >= DASH_KOSTEN && this.dashT <= 0) {
          this.resonanz -= DASH_KOSTEN;
          this.dashT = DASH_S;
          if (this.gleitflug) this.y = Math.max(this.y, 1.6);
        }
        break;
    }
  }

  _springe() {
    this.vy = SPRUNG_V;
    this.y = Math.max(this.y, 0.001);
    this.gleitenT = 0;
  }

  // dt beliebig – intern wird immer in festen 1/120-Schritten gerechnet,
  // darum ist das Ergebnis unabhängig von der Aufruf-Granularität.
  schritt(dt) {
    const ereignisse = [];
    if (this.status !== 'laeuft') return ereignisse;
    this._rest = (this._rest || 0) + dt;
    let schritte = Math.floor((this._rest + 1e-6) / SCHRITT);
    this._rest -= schritte * SCHRITT;
    if (schritte > 240) schritte = 240; // Hänger abfangen (max. 2 s)
    while (schritte-- > 0 && this.status === 'laeuft') {
      this._einSchritt(ereignisse);
    }
    return ereignisse;
  }

  _einSchritt(ev) {
    this.schrittZaehler++;
    this.laufzeit = this.schrittZaehler * SCHRITT;

    // Geplante Eingaben exakt am Ziel-Schritt anwenden.
    for (let i = this._geplant.length - 1; i >= 0; i--) {
      if (this._geplant[i].schritt <= this.schrittZaehler) {
        const g = this._geplant[i];
        this._geplant.splice(i, 1);
        this._wendeAn(g.aktion);
      }
    }

    // Timer
    if (this.gleitenT > 0) this.gleitenT -= SCHRITT;
    if (this.dashT > 0) this.dashT -= SCHRITT;
    if (this.unverwundbarT > 0) this.unverwundbarT -= SCHRITT;
    if (this.overdriveT > 0) {
      this.overdriveT -= SCHRITT;
      this.resonanz = Math.max(0, (this.overdriveT / OVERDRIVE_S) * RESONANZ_MAX);
      if (this.overdriveT <= 0) { this.schild = false; ev.push({ art: 'overdrive-aus' }); }
    }

    // Spur-Bewegung (schneller Schritt, kein Sekunden-Gleiten)
    const dSpur = this.zielSpur - this.spurPos;
    const maxD = 4.5 * SCHRITT;
    this.spurPos += Math.max(-maxD, Math.min(maxD, dSpur));

    // Vertikal
    if (this.gleitflug) {
      const rest = Math.max(1, this.gleitZielZ - this.distanz);
      const tRest = rest / Math.max(1, this.tempoEff);
      this.y -= (this.y / Math.max(tRest, 0.05)) * SCHRITT;
      if (this.distanz >= this.gleitZielZ || this.y <= 0.05) {
        this.y = 0; this.gleitflug = false;
        ev.push({ art: 'landung' });
      }
    } else if (this.y > 0 || this.vy > 0) {
      this.vy -= GRAV * SCHRITT;
      this.y += this.vy * SCHRITT;
      if (this.y <= 0) {
        this.y = 0; this.vy = 0;
        ev.push({ art: 'landung' });
        if (this._gleitenBeiLandung) { this.gleitenT = GLEIT_DAUER; this._gleitenBeiLandung = false; }
        if (this._puffer && this._puffer.bisSchritt >= this.schrittZaehler) {
          this._puffer = null;
          this._springe();
        }
      }
    }
    if (this._puffer && this._puffer.bisSchritt < this.schrittZaehler) this._puffer = null;

    // Vorwärts
    const vorher = this.distanz;
    this.distanz += this.tempoEff * SCHRITT;
    const mult = (this.overdrive ? 2 : 1) * this.stufe.punkteFaktor;
    const dp = this.tempoEff * SCHRITT * mult;
    this.punkte += dp;
    this.punkteDistanz += dp;

    // Reihen überqueren
    let r = Math.floor(this.distanz / REIHEN_ABSTAND);
    while (this.letzteReihe < r) {
      this.letzteReihe++;
      this._verarbeiteReihe(this.generator.reihe(this.letzteReihe), ev);
      if (this.status !== 'laeuft') return;
      if (this._positionsSprung) { this._positionsSprung = false; break; }
    }

    // Stufen-/Welt-Ankündigungen
    const ds = distanzStufeBei(this.distanz);
    if (ds !== this.letzteDistanzStufe) {
      this.letzteDistanzStufe = ds;
      ev.push({ art: 'stufe', stufe: ds, distanz: this.distanz });
    }
    const w = weltBei(this.distanz);
    if (w !== this.letzteWelt) { /* Weltwechsel wird an der Portal-Reihe gemeldet */ }

    // Geist-Probe alle 0,25 s
    if (this.laufzeit >= this._naechsteProbe) {
      this._naechsteProbe += 0.25;
      const haltung = this.gleitflug ? 3 : (this.y > 0 ? 1 : (this.gleiten ? 2 : 0));
      this.geistProben.push([+this.laufzeit.toFixed(2), +this.spurPos.toFixed(2), +this.y.toFixed(2), haltung, +this.distanz.toFixed(1)]);
    }
    void vorher;
  }

  _verarbeiteReihe(reihe, ev) {
    const zustand = { y: this.y, gleiten: this.gleiten, gleitflug: this.gleitflug };
    const erg = pruefeReihe(reihe, this.spur, zustand);

    if (reihe.typ === 'portal') {
      this.letzteWelt = weltBei(reihe.z + 1);
      ev.push({ art: 'portal', welt: this.letzteWelt, distanz: reihe.z });
    }
    if (erg === 'rampe' && !this.gleitflug) {
      this.gleitflug = true;
      this.y = 2.0;
      this.vy = 0;
      this.gleitZielZ = reihe.z + 4 * REIHEN_ABSTAND;
      ev.push({ art: 'gleitflug-an', distanz: reihe.z });
    }

    // Ring vor Sturz werten (wer stürzt, bekommt den Ring nicht mehr).
    if (ringGesammelt(reihe, this.spur, zustand, erg)) {
      this.ringe++;
      const mult = (this.overdrive ? 2 : 1) * this.stufe.punkteFaktor;
      const p = REGELN.ringPunkte * mult;
      this.punkte += p;
      this._resonanzPlus(REGELN.resonanzRing, ev);
      ev.push({ art: 'ring', punkte: p, distanz: reihe.z });
    }

    if (erg === 'nah') {
      this.nahZahl++;
      const mult = (this.overdrive ? 2 : 1) * this.stufe.punkteFaktor;
      const p = REGELN.nahPunkte * mult;
      this.punkte += p;
      this._resonanzPlus(REGELN.resonanzNah, ev);
      ev.push({ art: 'nah', punkte: p, distanz: reihe.z });
    }

    if (erg === 'durch' && (reihe.typ === 'barriere' || reihe.typ === 'balken') && reihe.spuren.includes(this.spur)) {
      // Sauber gemeistert: Sprung über Barriere bzw. Gleiten unter Balken.
      const mult = (this.overdrive ? 2 : 1) * this.stufe.punkteFaktor;
      let p = 0;
      if (reihe.typ === 'balken' && this.gleiten) p = REGELN.gleitPunkte * mult;
      this.punkte += p;
      this._resonanzPlus(REGELN.resonanzSauber, ev);
      ev.push({ art: 'sauber', typ: reihe.typ, punkte: p, distanz: reihe.z });
    }

    if (erg === 'sturz') {
      if (this.unverwundbarT > 0) return;
      if (this.schild && this.overdrive) {
        this.schild = false;
        this.overdriveT = 0;
        this.resonanz = 0;
        this.unverwundbarT = 1;
        ev.push({ art: 'schild-verbraucht', distanz: reihe.z });
        return;
      }
      if (this.leben > 1) {
        this.leben--;
        const ziel = Math.floor(this.distanz / 250) * 250;
        ev.push({ art: 'leben-verloren', leben: this.leben, distanz: this.distanz });
        this.distanz = ziel;
        this.letzteReihe = Math.floor(ziel / REIHEN_ABSTAND) - 1;
        this.y = 0; this.vy = 0; this.gleitenT = 0; this.gleitflug = false;
        this.spurPos = 0; this.zielSpur = 0;
        this.unverwundbarT = 2;
        this._positionsSprung = true;
        return;
      }
      this.status = 'sturz';
      this.sturzGrund = reihe.typ === 'luecke' ? 'fall' : reihe.typ;
      ev.push({ art: 'sturz', grund: this.sturzGrund, distanz: this.distanz });
    }
  }

  _resonanzPlus(n, ev) {
    if (this.overdrive) return;
    this.resonanz = Math.min(RESONANZ_MAX, this.resonanz + n);
    if (this.resonanz >= RESONANZ_MAX) {
      this.overdriveT = OVERDRIVE_S;
      this.schild = true;
      ev.push({ art: 'overdrive-an' });
    }
  }

  ergebnis() {
    return {
      distanz: Math.floor(this.distanz),
      punkte: Math.floor(this.punkte),
      ringe: this.ringe,
      nah: this.nahZahl,
      zeit: +this.laufzeit.toFixed(1),
      medaille: medailleFuer(this.distanz),
      grund: this.sturzGrund,
    };
  }
}

export { TYPEN };
