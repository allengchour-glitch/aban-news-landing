/**
 * Begleitung – ein kleines Begleitstück zum Mitspielen, live im Browser erzeugt.
 * Es folgt Tempo und Taktteilung der Lektion und braucht keine Audiodatei.
 * plan({pattern, steps, start, interval, total}, ctx, ausgang) legt die Töne auf
 * die Uhr des Audiogeräts. stop() beendet sie. Der Knopf merkt sich die Wahl.
 *
 * Art der Begleitung nach dem Rhythmus der Lektion:
 *   akkord  E, A oder D im Rhythmus: der Bass folgt dem gespielten Akkord.
 *   solo    Töne H bis A (Codes 0 bis 6): Am, F, C, G, alle Töne passen.
 *   perc    nur Schläge: Em, C, G, D als Fläche mit Bass, ohne Becken.
 */
(function () {
  'use strict';
  const KEY = 'aban.begleitung.v1';
  const hz = midi => 440 * 2 ** ((midi - 69) / 12);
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
    if (plan.kind !== 'perc') out.push({art: 'becken', at: k + .5, dauer: .1});
    return out;
  }

  let an = false, lauf = null, letzter = null, rauschen = null;
  try { an = localStorage.getItem(KEY) === '1'; } catch (_) {}

  function ton(ctx, ziel, form, frequenz, at, dauer, pegel, anstieg) {
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = form; o.frequency.value = frequenz;
    g.gain.setValueAtTime(0, at);
    // Auch kurze Akkorde vollständig vor dem nächsten Griff ausblenden.
    g.gain.linearRampToValueAtTime(pegel, at + Math.min(anstieg, dauer * .24));
    g.gain.setValueAtTime(pegel, at + dauer * .55);
    g.gain.linearRampToValueAtTime(pegel * .3, at + dauer * .8);
    g.gain.linearRampToValueAtTime(0, at + dauer);
    o.connect(g); g.connect(ziel);
    o.start(at); o.stop(at + dauer);
  }

  function spiele(e, l) {
    if (e.at >= l.ende) return;
    const {ctx, tief, hell} = l, at = l.start + e.at * l.beat;
    const dauer = Math.min(e.dauer, l.ende - e.at) * l.beat;
    if (at < ctx.currentTime - .02) return;
    if (e.art === 'bass') ton(ctx, tief, 'triangle', hz(e.midi), at, Math.min(dauer, 1.6), .5, .012);
    else if (e.art === 'flaeche') for (const m of e.midi) ton(ctx, hell, 'sine', hz(m), at, dauer, .085, .09);
    else {
      if (!rauschen || rauschen.sampleRate !== ctx.sampleRate) {
        rauschen = ctx.createBuffer(1, Math.ceil(ctx.sampleRate * .05), ctx.sampleRate);
        const d = rauschen.getChannelData(0);
        for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length) ** 2;
      }
      const q = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
      q.buffer = rauschen; f.type = 'highpass'; f.frequency.value = 7000; g.gain.value = .11;
      q.connect(f); f.connect(g); g.connect(hell); q.start(at);
    }
  }

  function pumpe(l) {
    if (lauf !== l) return;
    // Die kurze Bandprobe vor dem Einzählen vollständig auf die Audiouhr
    // legen. Ein langsames 3D-Bild kann dann keinen Einsatz verschlucken.
    const bis = l.vorplanen ? Infinity : l.ctx.currentTime + .45;
    while (l.k < l.ende && l.start + l.k * l.beat < bis) {
      for (const e of viertel(l.k, l)) spiele(e, l);
      l.k++;
    }
    if (l.k >= l.ende) { clearInterval(l.timer); l.timer = null; }
  }

  function starte() {
    if (!letzter || lauf || (!an && !letzter.info.probe)) return;
    const {info, ctx, ausgang} = letzter;
    const beat = info.interval * info.steps / 4;
    const haupt = ctx.createGain(), tief = ctx.createBiquadFilter(), hell = ctx.createGain();
    haupt.gain.value = .9; tief.type = 'lowpass'; tief.frequency.value = 520;
    tief.connect(haupt); hell.connect(haupt); haupt.connect(ausgang);
    const l = {ctx, haupt, tief, hell, start: info.start, beat, kind: art(info.pattern),
      takte: takte(info.pattern, info.steps),
      ende: Number.isFinite(info.total) ? info.total * 4 / info.steps : Infinity,
      // Auch noch ausstehende Anschläge im laufenden Viertel einplanen.
      k: Math.max(0, Math.floor((ctx.currentTime - info.start) / beat))};
    lauf = l;
    l.vorplanen = info.probe && l.ende <= 24;
    if (!l.vorplanen) l.timer = setInterval(() => pumpe(l), 90);
    pumpe(l);
  }

  function halt() {
    const l = lauf;
    lauf = null;
    if (!l) return;
    if (l.timer) clearInterval(l.timer);
    try {
      l.haupt.gain.setTargetAtTime(0, l.ctx.currentTime, .015);
      setTimeout(() => { try { l.haupt.disconnect(); } catch (_) {} }, 400);
    } catch (_) {}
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
