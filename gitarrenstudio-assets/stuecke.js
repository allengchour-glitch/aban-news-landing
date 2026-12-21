/* Ganze Stücke üben: Teile hintereinander, ein Teil in Schleife, Tempo, Daniel zählt ein.
   Ein Takt = 8 Achtel. Zeichen wie im Kurs: K Kick, T Tap, g leiser Tap, N Snare,
   E/A/D Akkord, 0–6 Ton (0 H, 1 C, 2 D, 3 E, 4 F, 5 G, 6 A), «.» Pause.
   Nur eigene Stücke, Begleitungen und gemeinfreie Melodien (keine geschützten Lieder). */
window.STUECKE = Object.freeze([
  {id:'auftritt', titel:'Erster Auftritt', art:'Eigenes Stück', bpm:80, begleitung:true,
   hinweis:'Akkorde E, A und D mit Kick und Tap. Wechsle den Griff schon auf der letzten Achtel.',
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
  let stueck = null, teil = -1, bpm = 0, laeuft = false, karte = [];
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
  function zeigen() {
    $('stueckListe').hidden = !!stueck; $('stueckSpieler').hidden = !stueck;
    if (!stueck) return;
    $('stueckTitel').textContent = stueck.titel;
    $('stueckArt').textContent = stueck.art;
    $('stueckHinweis').textContent = stueck.hinweis;
    $('stueckTempo').textContent = bpm;
    $('stueckBand').parentElement.hidden = !stueck.begleitung;
    const link = $('stueckLink'); link.hidden = !stueck.link;
    if (stueck.link) { link.href = stueck.link; link.textContent = stueck.linkText; }
    $('stueckTeile').innerHTML = '<button data-teil="-1" aria-pressed="' + (teil < 0) + '">Ganzes Stück</button>' +
      stueck.teile.map((t, i) => '<button data-teil="' + i + '" aria-pressed="' + (teil === i) + '">' + t.name + (t.mal > 1 ? ' ×' + t.mal : '') + '</button>').join('');
    $('stueckPlay').setAttribute('aria-label', laeuft ? 'Stoppen' : 'Abspielen');
    $('stueckPlay').firstElementChild.firstElementChild.setAttribute('href', laeuft ? '#stop' : '#play');
    $('stueckPlay').classList.toggle('laeuft', laeuft);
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
    const muster = karte.map(k => k.muster).join('');
    laeuft = true; zeigen();
    try {
      await Sound.start({pattern: muster, bpm, steps: 8, rounds: teil < 0 ? 1 : Infinity, countIn: true,
        metronome: !!$('stueckKlick').checked, backing: !!stueck.begleitung && !!$('stueckBand').checked,
        onStep: i => markieren(Math.floor(i / 8) % karte.length),
        onDone: () => { laeuft = false; markieren(-1); zeigen(); }});
    } catch (e) { laeuft = false; zeigen(); $('stueckHinweis').textContent = 'Wiedergabe nicht möglich: ' + e.message; }
  }
  function waehlen(id) { stopp(); stueck = STUECKE.find(s => s.id === id) || null; teil = -1; bpm = stueck ? stueck.bpm : 0; zeigen(); }
  function init() {
    const dlg = $('stuecke'); if (!dlg) return;
    liste(); zeigen();
    $('stueckListe').onclick = e => { const b = e.target.closest('[data-stueck]'); if (b) waehlen(b.dataset.stueck); };
    $('stueckZurueck').onclick = () => waehlen(null);
    $('stueckTeile').onclick = e => { const b = e.target.closest('[data-teil]'); if (!b) return; const war = laeuft; stopp(); teil = Number(b.dataset.teil); zeigen(); if (war) spielen(); };
    $('stueckPlay').onclick = () => spielen();
    $('stueckMinus').onclick = () => { bpm = Math.max(40, bpm - 4); if (laeuft) { stopp(); spielen(); } else zeigen(); };
    $('stueckPlus').onclick = () => { bpm = Math.min(160, bpm + 4); if (laeuft) { stopp(); spielen(); } else zeigen(); };
    $('stueckOeffnen').onclick = () => { $('library')?.open && $('library').close(); dlg.showModal(); };
    dlg.querySelector('.dismiss').onclick = () => dlg.close();
    dlg.addEventListener('close', stopp);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
  return Object.freeze({ablauf, dauer});
})();
