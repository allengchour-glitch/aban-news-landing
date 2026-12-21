/* Ganze Stücke üben: Teile hintereinander, ein Teil in Schleife, Tempo, Daniel zählt ein.
   Ein Takt = 8 Achtel. Zeichen wie im Kurs: K Kick, T Tap, g leiser Tap, N Snare,
   E/A/D Akkord, 0–6 Ton (0 H, 1 C, 2 D, 3 E, 4 F, 5 G, 6 A), «.» Pause.
   Nur eigene Stücke, Begleitungen und gemeinfreie Melodien (keine geschützten Lieder). */
window.STUECKE = Object.freeze([
  {id:'auftritt', titel:'Erster Auftritt', art:'Eigenes Stück', bpm:80, begleitung:true,
   hinweis:'Spiele Em, Am und D mit Kick und Tap. Bereite den nächsten Griff schon auf der letzten Achtel vor.',
   teile:[
    {name:'Intro', mal:2, takte:['K.T.K.T.']},
    {name:'Strophe', mal:2, takte:['E...E.E.','A...A.A.','D...D.D.','A...A.A.']},
    {name:'Refrain', mal:2, takte:['E.E.A.A.','D.D.A.A.']},
    {name:'Schluss', mal:1, takte:['E.......']}]},
  {id:'stomp', titel:'Stomp in E', art:'Eigenes Stück', bpm:72, begleitung:true,
   hinweis:'Drei Kicks und eine Snare tragen das Stück. In der Strophe ersetzt der Akkord den ersten Kick.',
   teile:[
    {name:'Groove', mal:2, takte:['K.K.K.N.']},
    {name:'Strophe', mal:2, takte:['E.K.K.N.','A.K.K.N.','E.K.K.N.','D.K.A.N.']},
    {name:'Break', mal:1, takte:['K...K...','N.N.N.N.']},
    {name:'Schluss', mal:1, takte:['E.K.K.N.','E.......']}]},
  {id:'abendlied', titel:'Abendlied', art:'Eigenes Stück', bpm:76, begleitung:true,
   hinweis:'Eine ruhige Melodie auf den zwei dünnsten Saiten. Lass jeden Ton klingen.',
   teile:[
    {name:'Teil A', mal:2, takte:['3.3.5...','4.3.2...','3.3.5.6.','5.......']},
    {name:'Teil B', mal:1, takte:['6.5.4.3.','2.3.4...','3.2.1.0.','1.......']}]},
  {id:'getit', titel:'Do You Get It – Begleitung', art:'Dein Suno-Song', bpm:64, begleitung:false,
   link:'/gitarrenstudio-song', linkText:'Mit dem Song üben ›',
   hinweis:'Die 3+1-Begleitung für deinen Song in seinem Übetempo. Zum Original wechselst du auf die Songseite.',
   teile:[
    {name:'Einstieg', mal:4, takte:['K.K.K.N.']},
    {name:'Groove', mal:4, takte:['K.K.K.N.','K.KgK.N.']},
    {name:'Schluss', mal:1, takte:['K.K.K.N.','K.......']}]},
  {id:'saints', titel:'When the Saints Go Marching In', art:'Volkslied, gemeinfrei', bpm:96, begleitung:false,
   hinweis:'Traditional aus den USA. Die Melodie liegt auf den Saiten H und hohes E.',
   teile:[
    {name:'Zeile 1', mal:1, takte:['1.3.4.5.','5.......','1.3.4.5.','5.......']},
    {name:'Zeile 2', mal:1, takte:['1.3.4.5.','3...1...','3...2...','2.......']},
    {name:'Zeile 3', mal:1, takte:['3.3.2.1.','1...3...','5.5.4...','4.......']},
    {name:'Zeile 4', mal:1, takte:['3.4.5.3.','1...2...','1.......']}]},
  {id:'freude', titel:'Ode an die Freude', art:'Beethoven, gemeinfrei', bpm:88, begleitung:false,
   hinweis:'Ludwig van Beethoven, 9. Sinfonie (1824). Fast nur Nachbartöne: ideal für saubere Wechsel.',
   teile:[
    {name:'Zeile 1', mal:1, takte:['3.3.4.5.','5.4.3.2.','1.1.2.3.','3..2.2..']},
    {name:'Zeile 2', mal:1, takte:['3.3.4.5.','5.4.3.2.','1.1.2.3.','2..1.1..']}]}
]);

window.Stuecke = (() => {
  'use strict';
  const $ = id => document.getElementById(id);
  let stueck = null, teil = -1, bpm = 0, laeuft = false, karte = [], modus = 'mit', fenster = 0;
  // Vormachen: nach jedem Takt ein leerer Takt zum Nachspielen.
  const vormachen = liste => liste.map(k => k.muster + '........').join('');
  // Zuhören: Beatcheck misst ein oder zwei Takte. Melodietöne zählen als Anschlag (T).
  const fensterListe = (s, nur) => {
    const takte = ablauf(s, nur < 0 ? 0 : nur).map(k => k.muster);
    const out = [];
    for (let i = 0; i < takte.length; i += 2) {
      const paar = takte.slice(i, i + 2).join('').replace(/[0-6F]/g, 'T');
      if (/[KTgSNXEAD]/.test(paar) && !out.some(f => f.muster === paar)) out.push({von: i + 1, bis: Math.min(takte.length, i + 2), muster: paar});
    }
    return out;
  };
  // Wie ein Lehrer: den schwächsten Takt benennen und ein Tempo vorschlagen.
  function urteil(result, tempo, f) {
    const takte = [0, 1].map(() => ({ok: 0, early: 0, late: 0, miss: 0, n: 0, summe: 0}));
    for (const r of result) { const t = takte[r.index < 8 ? 0 : 1]; t[r.kind]++; t.n++; if (r.delta !== null) t.summe += r.delta; }
    const alle = result.length, ok = result.filter(r => r.kind === 'ok').length;
    const schwach = takte.map((t, i) => ({...t, nr: f.von + i})).filter(t => t.n).sort((a, b) => (a.ok / a.n) - (b.ok / b.n))[0];
    const langsamer = Math.max(30, tempo - 8);
    if (ok === alle) return {stimme: 36, message: 'Sauber gespielt, alles im Takt. Nimm das nächste Taktpaar oder werde schneller.', nextBpm: Math.min(140, tempo + 4)};
    if (ok / alle >= .8) return {stimme: 37, message: 'Sehr gut. Nur Takt ' + schwach.nr + ' wackelt noch. Spiel ihn zweimal bewusst langsam.'};
    const grund = schwach.miss >= Math.max(schwach.early, schwach.late) ? 'fehlen Schläge' : schwach.early > schwach.late ? 'kommst du zu früh' : 'kommst du zu spät';
    const stimme = grund.includes('früh') ? 38 : grund.includes('spät') ? 39 : 40;
    return {stimme, message: 'In Takt ' + schwach.nr + ' ' + grund + '. Übe ihn bei ' + langsamer + ' BPM, dann wieder bei ' + tempo + '.'};
  }
  const ablauf = (s, nur) => {
    const liste = [];
    s.teile.forEach((t, i) => { if (nur < 0 || nur === i) for (let m = 0; m < t.mal; m++) t.takte.forEach(k => liste.push({teil: i, muster: k})); });
    return liste;
  };
  const dauer = (s, tempo) => Math.round(ablauf(s, -1).length * 4 * 60 / tempo);
  function liste() {
    $('stueckListe').innerHTML = STUECKE.map(s =>
      '<button data-stueck="' + s.id + '"><span><strong>' + s.titel + '</strong><small>' + s.art + ' · ' + s.bpm + ' BPM · ' +
      Math.max(1, Math.round(dauer(s, s.bpm) / 10) * 10) + ' s</small></span><svg><use href="#next"/></svg></button>').join('');
  }
  let tipps = null;
  const esc = t => String(t).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[c]);
  function tippsLaden() {
    if (!tipps) tipps = fetch('gitarrenstudio-assets/tipps-stuecke.json?v=2').then(r => r.ok ? r.json() : {}).catch(() => ({}));
    return tipps;
  }
  async function tippsZeigen() {
    const box = $('stueckTipps'), id = stueck?.id, j = await tippsLaden(), t = j[id];
    if (!box || stueck?.id !== id) return;
    box.hidden = !t?.length;
    if (t?.length) box.querySelector('ol').innerHTML = t.map((x, i) => '<li data-art="' + esc(x.art) + '"><em>' + esc(x.art) + '</em> ' + esc(x.text) +
      ' <button class="text tippHoeren" data-stueck-tipp="' + i + '" aria-label="Tipp anhören">Hören</button></li>').join('');
  }
  // Nach dem Zuhören: ein Tipp, der zum Fehler passt.
  async function tippFuer(stimme) {
    const t = (await tippsLaden())[stueck?.id];
    if (!t?.length) return '';
    const art = {36: 'Mut', 37: 'Hören', 38: 'Tempo', 39: 'Tempo', 40: 'Häufiger Fehler'}[stimme] || 'Übe-Idee';
    return (t.find(x => x.art === art) || t[0]).text;
  }
  function zeigen() {
    $('stueckListe').hidden = !!stueck; $('stueckSpieler').hidden = !stueck;
    if (!stueck) return;
    tippsZeigen();
    $('stueckTitel').textContent = stueck.titel;
    $('stueckArt').textContent = stueck.art;
    $('stueckHinweis').textContent = stueck.hinweis;
    $('stueckTempo').textContent = bpm;
    $('stueckBand').parentElement.hidden = !stueck.begleitung;
    const link = $('stueckLink'); link.hidden = !stueck.link;
    if (stueck.link) { link.href = stueck.link; link.textContent = stueck.linkText; }
    $('stueckTeile').innerHTML = '<button data-teil="-1" aria-pressed="' + (teil < 0) + '">Ganzes Stück</button>' +
      stueck.teile.map((t, i) => '<button data-teil="' + i + '" aria-pressed="' + (teil === i) + '">' + t.name + (t.mal > 1 ? ' ×' + t.mal : '') + '</button>').join('');
    $('stueckModus').querySelectorAll('[data-modus]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.modus === modus)));
    const hoer = modus === 'hoer';
    $('stueckSpielen').hidden = hoer; $('stueckHoeren').hidden = !hoer;
    if (hoer) hoeren(); else { try { window.Beatcheck?.close(); } catch (_) {} }
    if (!laeuft) $('stueckStatus').textContent = modus === 'vor' ? 'Daniel spielt einen Takt vor, im leeren Takt danach spielst du ihn nach.' : '';
    $('stueckPlay').setAttribute('aria-label', laeuft ? 'Stoppen' : 'Abspielen');
    $('stueckPlay').firstElementChild.firstElementChild.setAttribute('href', laeuft ? '#stop' : '#play');
    $('stueckPlay').classList.toggle('laeuft', laeuft);
  }
  function hoeren() {
    const liste = fensterListe(stueck, teil);
    if (fenster >= liste.length) fenster = 0;
    $('stueckFenster').innerHTML = liste.map((f, i) => '<button data-fenster="' + i + '" aria-pressed="' + (i === fenster) + '">Takt ' + f.von + (f.bis > f.von ? '–' + f.bis : '') + '</button>').join('');
    const f = liste[fenster]; if (!f || !window.Beatcheck) return;
    const tempo = Math.max(30, Math.min(140, bpm));
    Beatcheck.open($('stueckMessung'), {pattern: f.muster, bpm: tempo, steps: 8, title: stueck.titel, click: true,
      onGrade: ({result}) => {
        const u = urteil(result, tempo, f);
        try { if (u.stimme && window.Sound) Sound.voice(u.stimme).catch(() => {}); } catch (_) {}
        tippFuer(u.stimme).then(t => {
          if (!t) return;
          const p = document.createElement('p'); p.className = 'tippVersuch'; p.innerHTML = '<b>Tipp vom Lehrer</b> ' + esc(t);
          $('stueckMessung').append(p);
        });
        return {message: u.message, nextBpm: u.nextBpm};
      }});
  }
  function markieren(i) {
    const k = karte[i];
    $('stueckTeile').querySelectorAll('[data-teil]').forEach(b => b.classList.toggle('jetzt', k && Number(b.dataset.teil) === k.teil));
    const vor = karte.length ? Math.min(1, (i + 1) / karte.length) : 0;
    $('stueckFill').style.width = (vor * 100) + '%';
  }
  function stopp() {
    laeuft = false; try { window.Sound?.stop(); } catch (_) {}
    markieren(-1); $('stueckFill').style.width = '0%'; zeigen();
  }
  async function spielen() {
    if (laeuft) return stopp();
    karte = ablauf(stueck, teil);
    const vor = modus === 'vor';
    const muster = vor ? vormachen(karte) : karte.map(k => k.muster).join('');
    laeuft = true; zeigen();
    try {
      await Sound.start({pattern: muster, bpm, steps: 8, rounds: teil < 0 ? 1 : Infinity, countIn: true,
        metronome: !!$('stueckKlick').checked, backing: !vor && !!stueck.begleitung && !!$('stueckBand').checked,
        onStep: i => {
          const takt = Math.floor(i / 8);
          markieren((vor ? Math.floor(takt / 2) : takt) % karte.length);
          if (vor) $('stueckStatus').textContent = takt % 2 ? 'Jetzt du' : 'Hör zu';
        },
        onDone: () => { laeuft = false; markieren(-1); zeigen(); }});
    } catch (e) { laeuft = false; zeigen(); $('stueckHinweis').textContent = 'Wiedergabe nicht möglich: ' + e.message; }
  }
  function waehlen(id) { stopp(); try { window.Beatcheck?.close(); } catch (_) {} stueck = STUECKE.find(s => s.id === id) || null; teil = -1; fenster = 0; bpm = stueck ? stueck.bpm : 0; zeigen(); }
  function oeffnen(id) { $('library')?.open && $('library').close(); $('stuecke').showModal(); if (id) waehlen(id); }
  function init() {
    const dlg = $('stuecke'); if (!dlg) return;
    dlg.addEventListener('click', async e => {
      const b = e.target.closest('[data-stueck-tipp]'); if (!b) return;
      const i = Number(b.dataset.stueckTipp), t = (await tippsLaden())[stueck?.id]?.[i];
      if (!t) return;
      // Daniels Aufnahme (Paket t14000 + Stück·10), sonst die Browserstimme.
      const basis = 14000 + STUECKE.indexOf(stueck) * 10, ui = window.TippsUI;
      if (ui && await ui.paket(basis) && ui.spielen(basis + i)) return;
      window.FragDaniel?.vorlesen(t.text, true);
    });
    liste(); zeigen();
    $('stueckListe').onclick = e => { const b = e.target.closest('[data-stueck]'); if (b) waehlen(b.dataset.stueck); };
    $('stueckZurueck').onclick = () => waehlen(null);
    $('stueckTeile').onclick = e => { const b = e.target.closest('[data-teil]'); if (!b) return; const war = laeuft; stopp(); teil = Number(b.dataset.teil); fenster = 0; zeigen(); if (war) spielen(); };
    $('stueckPlay').onclick = () => spielen();
    $('stueckModus').onclick = e => { const b = e.target.closest('[data-modus]'); if (!b) return; stopp(); modus = b.dataset.modus; zeigen(); };
    $('stueckFenster').onclick = e => { const b = e.target.closest('[data-fenster]'); if (!b) return; fenster = Number(b.dataset.fenster); hoeren(); };
    $('stueckMinus').onclick = () => { bpm = Math.max(40, bpm - 4); if (laeuft) { stopp(); spielen(); } else zeigen(); };
    $('stueckPlus').onclick = () => { bpm = Math.min(160, bpm + 4); if (laeuft) { stopp(); spielen(); } else zeigen(); };
    $('stueckOeffnen').onclick = () => oeffnen(null);
    dlg.querySelector('.dismiss').onclick = () => dlg.close();
    dlg.addEventListener('close', () => { stopp(); try { window.Beatcheck?.close(); } catch (_) {} });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
  return Object.freeze({ablauf, dauer, vormachen, fensterListe, urteil, oeffnen});
})();
