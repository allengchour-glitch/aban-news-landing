/**
 * Zweite Akustikgitarre für die Lektionen. Audio.js übergibt die bereits
 * dekodierten Saiten als Map von MIDI-Nummer auf AudioBuffer. Beide Stimmen
 * folgen derselben Audiouhr. Die Schaltfläche merkt sich die Auswahl.
 */
(function () {
  'use strict';
  const KEY = 'aban.begleitung.v1';
  const FOLGE = {
    perc: [[40, [52, 55, 59]], [36, [52, 55, 60]], [43, [50, 55, 59]], [38, [50, 54, 57]]],
    solo: [[45, [57, 60, 64]], [41, [57, 60, 65]], [36, [55, 60, 64]], [43, [55, 59, 62]]]
  };
  const AKKORD = {E: [40, [52, 55, 59]], A: [45, [57, 60, 64]], D: [38, [50, 54, 57]]};

  function art(pattern) {
    return /[EAD]/.test(pattern) ? 'akkord' : /[0-6]/.test(pattern) ? 'solo' : 'perc';
  }

  // Der Eintrag [Bass, Akkordtöne] gilt am Beginn des Viertels. Die
  // Anschläge im Viertel bleiben für Achtel, Triolen und Sechzehntel erhalten.
  function takte(pattern, steps) {
    const kind = art(pattern), jeViertel = steps / 4;
    if (kind !== 'akkord') return Array.from({length: 16}, (_, i) => FOLGE[kind][i >> 2]);
    const n = Math.ceil(pattern.length / jeViertel);
    let klang = AKKORD[pattern.match(/[EAD]/g).pop()];
    return Array.from({length: n}, (_, i) => {
      const teil = pattern.slice(i * jeViertel, (i + 1) * jeViertel);
      const anfang = AKKORD[teil[0]] || klang;
      const anschlaege = [];
      for (let j = 0; j < teil.length; j++) {
        if (!AKKORD[teil[j]]) continue;
        klang = AKKORD[teil[j]];
        anschlaege.push({offset: j / jeViertel, klang});
      }
      return Object.defineProperty([...anfang], 'anschlaege', {value: anschlaege});
    });
  }

  // Der Puls auf eins und drei lässt Platz, wenn ein Akkord erst auf
  // einer Unterteilung kommt. Jeder gespielte Wechsel bekommt einen Bass.
  function akkorde(k, takte) {
    const jetzt = takte[k % takte.length], danach = takte[(k + 1) % takte.length];
    const hits = jetzt.anschlaege?.length ? jetzt.anschlaege :
      k % 2 === 0 ? [{offset: 0, klang: jetzt}] : [];
    const weiter = danach.anschlaege?.[0]?.offset ?? (k % 2 === 0 ? 1 : 0);
    const out = [];
    for (let j = 0; j < hits.length; j++) {
      const {offset, klang} = hits[j], at = k + offset;
      const bis = hits[j + 1]?.offset ?? (1 + weiter);
      const dauer = Math.min(2, bis - offset);
      out.push({art: 'bass', at, dauer: dauer * .9, midi: klang[0]});
      out.push({art: 'flaeche', at, dauer: dauer * .95, midi: klang[1]});
    }
    return out;
  }

  // Alle Ereignisse eines Viertels, Zeiten in Vierteln ab Start.
  function viertel(k, plan) {
    const takt = plan.takte[k % plan.takte.length], schlag = k % 4;
    const folgt = plan.kind === 'akkord';
    const out = folgt ? akkorde(k, plan.takte) : [];
    if (!folgt && (schlag === 0 || schlag === 2)) {
      out.push({art: 'bass', at: k, dauer: 1.8, midi: takt[0] + (schlag === 2 ? 7 : 0)});
    }
    if (!folgt && schlag === 0) out.push({art: 'flaeche', at: k, dauer: 3.9, midi: takt[1]});
    // Die bisherige Und-Markierung bleibt Teil der öffentlichen Taktangaben.
    // Die Gitarre selbst folgt den Bass- und Harmonieereignissen.
    if (plan.kind !== 'perc') out.push({art: 'becken', at: k + .5, dauer: .1});
    return out;
  }

  let an = false, lauf = null, letzter = null;
  try { an = localStorage.getItem(KEY) === '1'; } catch (_) {}

  // Auch das tiefe C und D unter der offenen E-Saite verwenden die
  // nächstgelegene Aufnahme. Bei gleichem Abstand die tiefere bevorzugen.
  function aufnahme(saiten, midi) {
    if (saiten.get(midi)) return [saiten.get(midi), 1];
    let ton, abstand = Infinity;
    for (const [nr, buffer] of saiten) {
      if (!buffer) continue;
      const d = Math.abs(midi - nr);
      if (d < abstand || (d === abstand && nr < ton)) { ton = nr; abstand = d; }
    }
    return ton == null ? null : [saiten.get(ton), 2 ** ((midi - ton) / 12)];
  }

  function aufraeumen(l) {
    if (l.stimmen.size || (lauf === l && l.k < l.ende)) return;
    l.haupt.disconnect();
    l.tief.disconnect();
    l.hell.disconnect();
    if (lauf === l) { lauf = null; letzter = null; }
  }

  function zupfen(l, midi, von, bis, pegel, bass = false) {
    const {ctx, beat} = l;
    const at = l.start + von * beat;
    const ende = l.start + Math.min(l.ende, bis) * beat;
    if (at < ctx.currentTime - .012 || ende - at < .03) return;
    const ton = aufnahme(l.saiten, midi);
    if (!ton) return;
    const [buffer, rate] = ton;
    const dauer = Math.min(ende - at, buffer.duration / rate);
    const src = ctx.createBufferSource(), level = ctx.createGain();
    src.buffer = buffer;
    src.playbackRate.value = rate;
    src.connect(level);
    level.connect(bass ? l.tief : l.hell);
    // Den echten Anschlag und den natürlichen Pegelverlauf erhalten.
    // Die Saite erst kurz vor dem nächsten Griff abdämpfen.
    const aus = at + dauer;
    level.gain.setValueAtTime(0, at);
    level.gain.linearRampToValueAtTime(pegel, at + .001);
    level.gain.setValueAtTime(pegel, aus - Math.min(.14, dauer * .31));
    level.gain.linearRampToValueAtTime(0, aus);
    l.stimmen.set(src, at);
    src.onended = () => {
      src.disconnect();
      level.disconnect();
      l.stimmen.delete(src);
      aufraeumen(l);
    };
    src.start(at);
    src.stop(aus);
  }

  function spiele(e, l) {
    if (e.at >= l.ende) return;
    const {at, midi, dauer} = e;
    const bis = at + dauer;
    const schlag = l.kind === 'perc', griff = l.kind === 'akkord';
    if (e.art === 'bass') {
      const pegel = schlag ? .32 : griff ? .21 : .25;
      zupfen(l, midi, at, bis, pegel * (at % 4 === 0 ? 1 : .83), true);
      return;
    }
    if (e.art !== 'flaeche') return;

    // Bei Soli und Akkordgriffen bleibt die Oberstimme unter dem leeren H.
    // Der Daumen hat den Bass schon gespielt. Nur die Finger antworten.
    const toene = schlag ? midi : midi.map(m => m > 57 ? m - 12 : m).sort((a,b) => a - b);
    const und = l.steps === 12 ? 2/3 : .5;
    const antwort = Math.floor(at / 4) % 2;
    const finger = (i, offset, laenge, pegel) =>
      zupfen(l, toene[i], at + offset, Math.min(bis, at + offset + laenge), pegel);

    if (griff) {
      // Bei raschen Wechseln genügt der Bass. Den Anschlag des Spielers
      // auf der Zählzeit nicht mit einer zweiten vollen Gitarre verdoppeln.
      if (dauer > und + .26) finger(1, und, .88, .139);
      if (dauer > 1.42) finger(antwort ? 0 : 2, 1, .81, .12);
    } else if (schlag) {
      // Gebrochene Dreiklänge mit wechselnder Spitzennote, auch im 12er-Raster.
      finger(0, und, 1.43, .19);
      finger(antwort ? 1 : 2, 1, 1.58, .219);
      finger(antwort ? 2 : 1, 1 + und, 1.28, .16);
      finger(0, 2 + und, 1.37, .176);
      finger(antwort ? 2 : 1, 3, .89, .19);
    } else {
      // In Am, F und G greift der Wechselbass auf drei dieselbe Saite.
      // Sie vorher freigeben, damit die Aufnahme nicht doppelt klingt.
      const wechselbass = l.takte[at % l.takte.length][0] + 7;
      finger(0, 1, toene[0] === wechselbass ? .96 : 1.18, .145);
      finger(1, 1 + und, toene[1] === wechselbass ? .96 - und : 1.29, .131);
      finger(antwort && toene[0] !== wechselbass ? 0 : 2, 3, .86, .15);
    }
  }

  function pumpe(l) {
    if (lauf !== l) return;
    // Kurze Lektionen komplett einplanen. Nach Drosselung im Hintergrund
    // nur noch die ausstehenden Anschläge des aktuellen Taktes nachholen.
    const jetzt = l.ctx.currentTime;
    const bis = l.ende <= 64 ? Infinity : jetzt + 4;
    l.k = Math.max(l.k, 4 * Math.floor((jetzt - l.start) / (4 * l.beat)));
    while (l.k < l.ende && l.start + l.k * l.beat < bis) {
      for (const e of viertel(l.k, l)) spiele(e, l);
      l.k++;
    }
    if (l.k >= l.ende) {
      clearInterval(l.timer);
      l.timer = null;
      aufraeumen(l);
    }
  }

  function starte() {
    if (!letzter || lauf || (!an && !letzter.info.probe)) return;
    const {info, ctx, ausgang} = letzter;
    if (!info.saiten?.size || ctx.state === 'closed') return;
    const beat = info.interval * info.steps / 4;
    if (!Number.isFinite(beat) || beat <= 0 || !Number.isFinite(info.start)) return;
    const haupt = ctx.createGain(), tief = ctx.createBiquadFilter(), hell = ctx.createBiquadFilter();
    // Etwas weniger Plektrum und Griffgeräusch als bei der Hauptstimme.
    tief.type = hell.type = 'lowpass';
    tief.frequency.value = 1750;
    hell.frequency.value = 3850;
    tief.Q.value = hell.Q.value = .56;
    tief.connect(haupt); hell.connect(haupt); haupt.connect(ausgang);
    const l = {ctx, haupt, tief, hell, start: info.start, beat, kind: art(info.pattern),
      takte: takte(info.pattern, info.steps), steps: info.steps, saiten: info.saiten,
      ende: Number.isFinite(info.total) ? info.total * 4 / info.steps : Infinity,
      k: 0, stimmen: new Map(), timer: null};
    lauf = l;
    pumpe(l);
    if (l.k < l.ende) l.timer = setInterval(() => pumpe(l), 150);
  }

  function halt() {
    const l = lauf;
    lauf = null;
    if (!l) return;
    clearInterval(l.timer);
    const jetzt = l.ctx.currentTime;
    const sofort = l.ctx.state !== 'running';
    const aus = jetzt + (sofort ? 0 : .014);
    if (sofort) l.haupt.disconnect();
    else {
      l.haupt.gain.setValueAtTime(1, jetzt);
      l.haupt.gain.linearRampToValueAtTime(0, aus);
    }
    // Bereits vorausgeplante Saiten vor ihrem Start stoppen. Bei einer
    // pausierten Audiouhr darf beim Fortsetzen kein alter Ton zurückkehren.
    for (const [src, at] of l.stimmen) src.stop(at >= jetzt ? jetzt : aus);
    aufraeumen(l);
  }

  function plan(info, ctx, ausgang) {
    halt();
    letzter = {info, ctx, ausgang};
    starte();
  }

  function stop() { halt(); letzter = null; }

  function setze(wert) {
    an = !!wert;
    try { localStorage.setItem(KEY, an ? '1' : '0'); } catch (_) {}
    if (an) starte(); else halt();
    zeige();
  }

  function zeige() {
    if (typeof document === 'undefined') return;
    const b = document.getElementById('backing');
    if (!b) return;
    b.setAttribute('aria-pressed', String(an));
    b.title = an ? 'Begleitung ausschalten' : 'Begleitung zum Mitspielen einschalten';
  }

  function knopf() {
    const reihe = document.querySelector('.togs');
    if (!reihe || document.getElementById('backing')) return;
    const b = document.createElement('button');
    b.id = 'backing';
    b.setAttribute('aria-label', 'Begleitung');
    b.innerHTML = '<svg><use href="#note"/></svg>';
    b.addEventListener('click', () => setze(!an));
    reihe.insertBefore(b, document.getElementById('repeat'));
    zeige();
  }

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', knopf);
    else knopf();
  }

  const api = Object.freeze({plan, stop, setze, an: () => an, laeuft: () => !!lauf, art, takte, viertel});
  if (typeof window !== 'undefined') window.Begleitung = api;
  if (typeof module !== 'undefined') module.exports = api;
})();
