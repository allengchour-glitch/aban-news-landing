// Web Speech wird erst nach start() aktiviert. Der Browser kann Audio an
// seinen Erkennungsdienst senden. Hier werden keine Mitschriften gespeichert.
window.SprachBefehl = (() => {
  'use strict';
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const supported = typeof Recognition === 'function';
  const commands = new Map();
  for (const [id, phrases] of Object.entries({
    pause: ['pause'],
    resume: ['weiter', 'fortsetzen', 'los'],
    lesson: ['unterricht', 'unterricht starten'],
    repeat: ['nochmal', 'noch mal', 'noch einmal', 'wiederholen'],
    slower: ['langsamer'],
    faster: ['schneller'],
    normal: ['normal', 'normales tempo'],
    next: ['nächstes kapitel'],
    prev: ['zurück', 'vorheriges kapitel'],
    hand: ['zeig die hand', 'zeige die hand', 'zeig mir die hand', 'schlaghand'],
    teacher: ['lehrer', 'zeig den lehrer'],
    restart: ['von vorn', 'von vorne'],
    stop: ['stopp', 'stop'],
    pitch: ['toncheck', 'ton check'],
    monitor: ['mithören', 'mit hören', 'mithören an'],
    quiet: ['mithören aus', 'mit hören aus'],
    coach: ['training','mein training','training starten','nächste runde','übungsrunde'],
    drum: ['drumming', 'drumming starten', 'drumming üben', 'trommeln', 'drums', 'kick kick kick snare', 'schlagzeug'],
    click: ['nur klick', 'nur click', 'nur metronom'],
    beat: ['mit beat', 'beat an', 'mit schlagzeug'],
    practice: ['mitspielen', 'mit spielen'],
    help: ['hilfe'],
    off: ['mikro aus', 'mikrofon aus']
  })) for (const phrase of phrases) commands.set(phrase, id);

  function match(text, extras) {
    // Nur ganze, abgeschlossene Äusserungen. Nie im Lehrersatz nach Wörtern suchen.
    const phrase = String(text || '').normalize('NFKC').toLowerCase()
      .replace(/[.,:;!?…„“”"–—-]/g, ' ').trim().replace(/\s+/g, ' ')
      .replace(/^(?:hey )?daniel /, '');
    return extras?.get(phrase) || commands.get(phrase);
  }

  function errorText(code) {
    switch (code) {
      case 'not-allowed': case 'service-not-allowed':
      case 'NotAllowedError': case 'SecurityError':
        return 'Mikrofon oder Spracherkennung nicht freigegeben.';
      case 'audio-capture': case 'NotFoundError': case 'NotReadableError':
        return 'Mikrofon nicht verfügbar oder belegt.';
      case 'network': return 'Sprachdienst nicht erreichbar. Prüfe deine Verbindung.';
      case 'language-not-supported': return 'Deutsch ist hier nicht verfügbar.';
      default: return 'Spracherkennung beendet. Tippe zum Neustart.';
    }
  }

  function create({extras, onCommand = () => {}, onStatus = () => {}} = {}) {
    let wanted = false, current = null, retry = null, quickEnds = 0;
    let last = '', lastAt = 0;

    function abort(rec) {
      try { rec.abort(); } catch (_) { try { rec.stop(); } catch (_) {} }
    }

    function finish(reason) {
      wanted = false;
      clearTimeout(retry);
      retry = null;
      document.removeEventListener('visibilitychange', visibility);
      window.removeEventListener('pagehide', stop);
      const rec = current;
      current = null; // Auch synchron ausgelöste Fehler und Endereignisse ignorieren.
      if (rec) abort(rec);
      if (reason) onStatus('error', reason);
      else onStatus('off', 'Sprachsteuerung aus.');
    }

    function stop() { if (wanted) finish(); }
    function visibility() { if (document.hidden) stop(); }

    function listen() {
      retry = null;
      if (!wanted || current) return;
      if (document.hidden) return stop();
      let rec = null;
      try {
        rec = current = new Recognition();
        rec.lang = 'de-DE';
        rec.maxAlternatives = 1;
        rec.interimResults = false;
        rec.continuous = true;
        let done = 0, began = Date.now(), received = false, silence = false;
        rec.onstart = () => {
          // Ein Browser kann eine ausstehende Freigabe erst nach stop() bestätigen.
          if (current !== rec || !wanted) return abort(rec);
          if (document.hidden) return stop();
          began = Date.now();
          onStatus('listening', 'Ich höre zu.');
        };
        rec.onresult = event => {
          if (current !== rec || !wanted) return;
          if (document.hidden) return stop();
          const results = event.results;
          for (let i = Math.max(done, event.resultIndex || 0); i < results.length; i++) {
            const r = results[i];
            if (!r.isFinal || !r[0]) continue;
            done = i + 1;
            received = true;
            const id = match(r[0].transcript, extras), now = Date.now();
            if (!id || (last === id && now - lastAt < 850)) continue;
            last = id;
            lastAt = now;
            if (id === 'off') stop();
            onCommand(id);
            if (current !== rec || !wanted) return;
          }
        };
        rec.onerror = event => {
          if (current !== rec || !wanted) return;
          if (event.error !== 'no-speech') return finish(errorText(event.error));
          // Bei einer längeren Übung ist eine Sprechpause normal. Auf das
          // Endereignis warten, aber auch Browser ohne dieses Ereignis abfangen.
          if (!silence) {
            silence = true;
            retry = setTimeout(() => ended(true), 700);
          }
        };
        rec.onend = () => ended(false);
        function ended(abandon) {
          if (current !== rec || !wanted) return;
          clearTimeout(retry);
          current = null;
          if (abandon) abort(rec);
          if (document.hidden) return stop();
          // Manche Mobilbrowser beenden nach jedem Satz trotz continuous.
          // Gegen eine Endlosschleife bei sofortigem Abbruch absichern.
          quickEnds = !received && Date.now() - began < 1200 ? quickEnds + 1 : 0;
          if (quickEnds >= 3) return finish('Erkennung unterbrochen. Tippe zum Neustart.');
          retry = setTimeout(listen, 350 + quickEnds * 450);
          onStatus('start', 'Sprachsteuerung startet …');
        }
        rec.start();
      } catch (e) {
        if (wanted && current === rec) finish(errorText(e.name));
      }
    }

    function start() {
      if (wanted) return;
      if (!supported) return onStatus('error', 'Spracherkennung wird hier nicht unterstützt.');
      if (document.hidden) return onStatus('off', 'Sprachsteuerung aus.');
      wanted = true;
      quickEnds = lastAt = 0;
      last = '';
      document.addEventListener('visibilitychange', visibility);
      window.addEventListener('pagehide', stop);
      onStatus('start', 'Sprachsteuerung startet …');
      listen();
    }
    return {start, stop, active: () => wanted};
  }
  return {supported, create};
})();
