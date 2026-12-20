/* Kurze Selbstkontrolle im Stimmfenster. Nur die bereits freigegebene Tonspur
   mitbenutzen. Die Spur und der Audiokontext des Stimmgeräts bleiben unberührt. */
(function (fenster) {
  'use strict';

  const LIMIT = 60;
  let ui = null, aufnahme = null, ton = null, wiedergabe = null;

  function uhr(sekunden) {
    const wert = Math.max(0, Math.floor(sekunden));
    return Math.floor(wert / 60) + ':' + String(wert % 60).padStart(2, '0');
  }

  function dauer(lauf) {
    return Math.min(LIMIT, (performance.now() - lauf.start) / 1000);
  }

  function zeit() {
    if (!ui) return;
    let jetzt = 0, ende = LIMIT;
    if (aufnahme) {
      jetzt = aufnahme.stopp ? aufnahme.dauer : dauer(aufnahme);
    } else if (ton) {
      ende = Math.max(1, Math.round(ton.dauer));
      if (wiedergabe && wiedergabe.quelle) {
        jetzt = Math.min(ende, wiedergabe.kontext.currentTime - wiedergabe.start);
      }
    }
    ui.zeit.textContent = uhr(jetzt) + ' / ' + uhr(ende);
  }

  function anzeigen(hinweis) {
    if (!ui) return;
    const bereit = typeof fenster.MediaRecorder === 'function' &&
      !!(fenster.AudioContext || fenster.webkitAudioContext) &&
      typeof Blob.prototype.arrayBuffer === 'function';
    ui.feld.dataset.modus = aufnahme ? 'aufnahme' : wiedergabe ? 'hoeren' : 'ruhe';
    ui.start.disabled = !bereit || !!(aufnahme && aufnahme.stopp);
    ui.start.textContent = aufnahme ? (aufnahme.stopp ? 'Einen Moment …' : 'Stopp') :
      wiedergabe ? 'Wiedergabe stoppen' : ton ? 'Abhören' : 'Aufnahme starten';
    ui.loeschen.hidden = !ton;
    ui.info.textContent = !bereit ? 'Dieser Browser unterstützt die Aufnahme nicht. Probiere einen aktuellen Browser.' :
      hinweis || (aufnahme ? 'Die Aufnahme endet nach 60 Sekunden.' :
        wiedergabe ? 'Du hörst deine Aufnahme.' :
        ton ? 'Nur hier im Speicher. Beim Schliessen wird die Aufnahme gelöscht.' :
        'Bis zu 60 Sekunden. Beim Schliessen wird die Aufnahme gelöscht.');
    zeit();
  }

  function aufraeumen(lauf) {
    clearInterval(lauf.zaehler);
    clearTimeout(lauf.grenze);
    clearTimeout(lauf.frist);
    lauf.spur.removeEventListener('ended', lauf.ende);
    lauf.rekorder.onstop = lauf.rekorder.onerror = lauf.rekorder.ondataavailable = null;
    lauf.teile.length = 0;
    // Nur den Rekorder beenden. Die Spur gehört weiterhin dem Stimmgerät.
    if (lauf.rekorder.state !== 'inactive') {
      try { lauf.rekorder.stop(); } catch (_) {}
    }
  }

  function fertig(lauf, fehler) {
    if (aufnahme !== lauf) return;
    aufnahme = null;
    if (!fehler && lauf.teile.length) {
      const typ = lauf.teile[0].type || lauf.rekorder.mimeType;
      ton = { blob: new Blob(lauf.teile, {type: typ}), dauer: lauf.dauer || dauer(lauf) };
    }
    aufraeumen(lauf);
    anzeigen(fehler || (!ton ? 'Kein Ton aufgenommen. Bitte versuche es noch einmal.' : ''));
  }

  function stoppen(lauf) {
    if (aufnahme !== lauf || lauf.stopp) return;
    lauf.stopp = true;
    lauf.dauer = dauer(lauf);
    clearInterval(lauf.zaehler);
    clearTimeout(lauf.grenze);
    anzeigen();
    // Auf das letzte dataavailable warten, auch wenn die Spur von selbst endet.
    lauf.frist = setTimeout(() => fertig(lauf, 'Aufnahme abgebrochen. Bitte erneut versuchen.'), 5000);
    try {
      if (lauf.rekorder.state !== 'inactive') lauf.rekorder.stop();
    } catch (_) {
      fertig(lauf, 'Die Aufnahme konnte nicht beendet werden.');
    }
  }

  function starten() {
    try {
      const strom = fenster.Tuner && fenster.Tuner.stream();
      const spur = strom && strom.getAudioTracks().find(s => s.readyState === 'live' && s.enabled);
      if (!spur) {
        anzeigen('Schalte zuerst das Mikrofon ein und tippe dann auf „Aufnahme starten“.');
        return;
      }
      // Auch bei gemischten Quellen gelangt ausschliesslich Audio in den Rekorder.
      const rekorder = new fenster.MediaRecorder(new fenster.MediaStream([spur]));
      const lauf = { rekorder, spur, teile: [], start: performance.now() };
      aufnahme = lauf;
      lauf.ende = () => stoppen(lauf);
      spur.addEventListener('ended', lauf.ende);
      rekorder.ondataavailable = e => {
        if (aufnahme === lauf && e.data && e.data.size) lauf.teile.push(e.data);
      };
      rekorder.onstop = () => fertig(lauf);
      rekorder.onerror = () => fertig(lauf, 'Aufnahme unterbrochen. Prüfe das Mikrofon.');
      rekorder.start();
      lauf.grenze = setTimeout(lauf.ende, LIMIT * 1000);
      lauf.zaehler = setInterval(() => {
        if (spur.readyState !== 'live' || !spur.enabled || dauer(lauf) >= LIMIT) stoppen(lauf);
        else zeit();
      }, 200);
      anzeigen();
    } catch (_) {
      if (aufnahme) fertig(aufnahme, 'Die Aufnahme konnte nicht starten. Prüfe das Mikrofon.');
      else anzeigen('Dieser Browser kann den Mikrofonton nicht aufnehmen.');
    }
  }

  function silence() {
    const lauf = wiedergabe;
    if (!lauf) return;
    wiedergabe = null;
    clearInterval(lauf.zaehler);
    if (lauf.quelle) {
      lauf.quelle.onended = null;
      try { lauf.quelle.stop(); } catch (_) {}
      lauf.quelle.disconnect();
    }
    if (lauf.kontext.state !== 'closed') lauf.kontext.close().catch(() => {});
    anzeigen();
  }

  async function abhoeren() {
    // Eigener Kontext im Klickereignis. Keine Audio-URL, kein Upload.
    let lauf;
    try {
      const Kontext = fenster.AudioContext || fenster.webkitAudioContext;
      const kontext = new Kontext();
      lauf = { kontext };
      wiedergabe = lauf;
      anzeigen('Der Ton wird vorbereitet.');
      if (kontext.state !== 'running') await kontext.resume();
      if (wiedergabe !== lauf) return;
      const daten = await ton.blob.arrayBuffer();
      if (wiedergabe !== lauf) return;
      const puffer = await kontext.decodeAudioData(daten);
      if (wiedergabe !== lauf) return;
      const quelle = lauf.quelle = kontext.createBufferSource();
      quelle.buffer = puffer;
      quelle.connect(kontext.destination);
      quelle.onended = () => { if (wiedergabe === lauf) silence(); };
      ton.dauer = Math.min(puffer.duration, LIMIT);
      lauf.start = kontext.currentTime;
      quelle.start(0, 0, ton.dauer);
      lauf.zaehler = setInterval(zeit, 200);
      anzeigen();
    } catch (_) {
      if (lauf && wiedergabe !== lauf) return;
      silence();
      anzeigen('Ton konnte nicht abgespielt werden. Bitte erneut versuchen.');
    }
  }

  function reset() {
    if (aufnahme) {
      const lauf = aufnahme;
      aufnahme = null;
      aufraeumen(lauf);
    }
    ton = null;
    silence();
    anzeigen();
  }

  function attach(container) {
    reset();
    if (ui) ui.feld.remove();
    if (!document.getElementById('gitarrenstudio-aufnahme-stil')) {
      const stil = document.createElement('style');
      stil.id = 'gitarrenstudio-aufnahme-stil';
      stil.textContent = `
        [data-gs-aufnahme]{display:grid;min-width:0;gap:9px;color:#f3f8f1;text-align:left;padding:14px 0 2px;border-top:1px solid #ffffff21}
        [data-gs-aufnahme] .gs-az{display:flex;flex-wrap:wrap;gap:5px 12px;align-items:center;justify-content:space-between;font-size:15px}
        [data-gs-aufnahme] .gs-zeit{font-size:14px;font-variant-numeric:tabular-nums;color:#b8f672;white-space:nowrap}
        [data-gs-aufnahme][data-modus="aufnahme"] .gs-zeit{color:#ffb69f}
        [data-gs-aufnahme][data-modus="aufnahme"] .gs-zeit::before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:#ff9178;margin-right:6px}
        [data-gs-aufnahme] .gs-aktionen{display:flex;flex-wrap:wrap;gap:8px}
        [data-gs-aufnahme] .gs-aktionen button{flex:1 1 auto;width:auto;min-height:44px;background:#253532;color:#f3f8f1;font:inherit;font-size:14px;font-weight:650;line-height:1.25;border:1px solid transparent;border-radius:12px;cursor:pointer;padding:10px 12px;touch-action:manipulation}
        [data-gs-aufnahme] .gs-aktionen button:first-child{color:#b8f672;border-color:#b8f6724d}
        [data-gs-aufnahme] .gs-aktionen button[hidden]{display:none}
        [data-gs-aufnahme] .gs-aktionen button:disabled{opacity:.65;cursor:default}
        [data-gs-aufnahme] .gs-aktionen button:focus-visible{outline:2px solid #b8f672;outline-offset:2px}
        [data-gs-aufnahme] .gs-aktionen button:active{background:#37504a}
        [data-gs-aufnahme] .gs-hinweis{color:#bdcdc6;font-size:13px;line-height:1.4;margin:0}
      `;
      document.head.appendChild(stil);
    }
    const feld = document.createElement('section');
    feld.setAttribute('data-gs-aufnahme', '');
    feld.setAttribute('aria-label', 'Eigene Aufnahme');
    feld.innerHTML = `
      <div class="gs-az"><strong>Eigene Aufnahme</strong><span class="gs-zeit" role="timer"></span></div>
      <div class="gs-aktionen"><button type="button"></button><button type="button" hidden>Verwerfen</button></div>
      <p class="gs-hinweis" role="status"></p>`;
    const [start, loeschen] = feld.querySelectorAll('button');
    ui = { feld, start, loeschen, info: feld.querySelector('.gs-hinweis'), zeit: feld.querySelector('.gs-zeit') };
    start.addEventListener('click', () => {
      if (aufnahme) stoppen(aufnahme);
      else if (wiedergabe) silence();
      else if (ton) abhoeren();
      else starten();
    });
    loeschen.addEventListener('click', () => { reset(); start.focus(); });
    container.appendChild(feld);
    anzeigen();
  }

  fenster.Recorder = Object.freeze({
    attach, reset, silence, busy: () => !!(aufnahme || wiedergabe), playing: () => !!wiedergabe
  });
})(window);
