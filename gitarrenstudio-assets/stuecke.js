/* Ganze Stücke üben: Teile hintereinander, ein Teil in Schleife, Tempo, Daniel zählt ein.
   Ein Takt hat 8, 12 oder 16 Schritte. Zeichen wie im Kurs: K Kick, T Tap, g leiser Tap, S Slap, N Snare,
   E/A/D Akkord, 0–6 Ton (0 H, 1 C, 2 D, 3 E, 4 F, 5 G, 6 A), «.» kein neuer Anschlag.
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
    {name:'Zeile 2', mal:1, takte:['3.3.4.5.','5.4.3.2.','1.1.2.3.','2..1.1..']}]},
  ...(window.PROFISTUECKE || []),
  ...(window.SPIELBUCH || []),
  ...(window.SONGTAB || []),
  ...(window.KONZERT || [])
].map(s => window.Konzertspuren?.hat(s) ? {...s,begleitung:true} : s));

window.Stuecke = (() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const esc = t => String(t).replace(/[&<>"]/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;'})[c]);
  const namen = {K:'Kick', N:'Snare', S:'Slap', X:'Snap', g:'Leiser Tap', T:'Tap', F:'Schnipsen', E:'Em', A:'Am', D:'D'};
  const silben = {8:['','&'], 12:['','te','le'], 16:['','e','&','a']};
  const zaehlzeit = (i, steps) => (1 + Math.floor(i % steps / (steps / 4))) + silben[steps][i % (steps / 4)];
  const schritte = s => s.steps || 8;
  const ablauf = (s, nur = -1) => {
    const liste = [];
    s.teile.forEach((t, teil) => {
      for (let m = 0; m < t.mal; m++)
        for (const muster of t.takte) liste.push({teil, muster, nr:liste.length + 1});
    });
    return nur < 0 ? liste : liste.filter(k => k.teil === nur);
  };
  const dauer = (s, tempo) => Math.round(ablauf(s).length * 240 / tempo);
  const vormachen = liste => liste.map(k => k.muster + '.'.repeat(k.muster.length)).join('');
  const spur = (muster, art) => muster.replace(/[^.]/g, k => {
    const saite = /[0-6EAD]/.test(k);
    return art === 'klick' || art === 'puls' && saite || art === 'saiten' && !saite ? '.' : k;
  });
  // Eine Position im Takt entspricht immer einer Spalte, auch bei Triolen.
  function spalte(key) {
    const ton = window.SAITE[key];
    const griff = window.Sound.tab[key];
    const tab = griff || (ton ? String(ton.fret).padStart(ton.string).padEnd(6) : '      ');
    const beschreibung = ton ? ton.name + ' · Saite ' + ton.string + (ton.fret ? ' · Bund ' + ton.fret : ' · leer')
      : griff ? namen[key] + ' · ab Saite ' + griff.trimEnd().length : namen[key] || '';
    return {tab, beschreibung, zeichen:griff ? namen[key] : ton || key === '.' ? '' : key};
  }

  function urteil(result, tempo, f, extra = []) {
    const steps = f.steps || 8;
    const fehler = result.filter(r => r.kind !== 'ok');
    if (!result.length) return {message:'Versuche es noch einmal mit einem hörbaren Anschlag.'};
    if (!fehler.length) {
      if (extra.length) return {message:'Alle Einsätze passen. Ich höre noch ' + extra.length +
        (extra.length === 1 ? ' zusätzlichen Anschlag.' : ' zusätzliche Anschläge.') + ' Dämpfe die Saiten in den Lücken und wiederhole das Tempo.'};
      return {stimme:36, message:'Alle Anschläge im Puls. Nimm den nächsten Abschnitt oder steigere das Tempo.',
        nextBpm:Math.min(140, tempo + 4)};
    }
    // Nach Anteil unsauberer Einsätze vergleichen, damit dichte Takte nicht benachteiligt sind.
    const teile = [0,1].map(i => {
      const hits = result.filter(r => Math.floor(r.index / steps) === i);
      const falsch = hits.filter(r => r.kind !== 'ok');
      return {falsch, nr:f.von + i, anteil:falsch.length / (hits.length || 1)};
    });
    const t = teile[0].anteil >= teile[1].anteil ? teile[0] : teile[1];
    const zahl = art => t.falsch.filter(r => r.kind === art).length;
    const art = ['miss','early','late'].sort((a,b) => zahl(b)-zahl(a))[0];
    const r = t.falsch.find(r => r.kind === art);
    const wo = 'Takt ' + t.nr + ' auf ' + zaehlzeit(r.index, steps);
    const grund = art === 'miss' ? 'fehlt der Anschlag' : 'kommst du zu ' + (art === 'early' ? 'früh' : 'spät');
    const langsamer = Math.max(30, tempo - 8);
    const fast = fehler.length <= .2 * result.length && !extra.length;
    return {takt:t.nr, ueben:fast ? tempo : langsamer, stimme:fast ? 37 : {miss:40,early:38,late:39}[art],
      message:'In ' + wo + ' ' + grund + '. ' + (fast ? 'Übe diese Stelle zweimal einzeln.' :
        'Spiel den Takt erst bei ' + langsamer + ' BPM, dann bei ' + tempo + '.')};
  }

  let stueck = null, takte = [], teil = -1, nr = 1, bpm, modus = 'mit', einzeln = false, test = 2;
  let lauf = 0, spielt = false, fortschritt = {}, licht = null;
  let schlaege = '', bild = 0, band = null, weiterNr = null;
  let phrasen, phrase = null, vorherigesTempo;
  function bereich() {
    return phrase.von === phrase.bis ? 'Takt '+phrase.von : 'Takte '+phrase.von+'–'+phrase.bis;
  }
  function freigeben() {
    if (!phrase) return;
    bpm = vorherigesTempo;
    phrase = null;
  }
  // Die Startwerte bleiben pro Stück im Lernprofil. Eine Endlosschleife
  // beginnt aber immer erst auf ausdrücklichen Wunsch.
  function schleife(wahl) {
    aendern(() => {
      if (!phrase) vorherigesTempo = bpm;
      phrase = fortschritt.phrase = wahl;
      teil = -1; einzeln = false;
      bpm = wahl.start; nr = wahl.von;
    },true);
    $('stueckPlay').focus({preventScroll:true});
    $('stuecke').scrollTop = 0;
    $('stueckStatus').scrollIntoView({block:'nearest'});
  }
  const ruhig = window.matchMedia?.('(prefers-reduced-motion: reduce)');
  const technik = {
    K:'Der weiche Handballen setzt neben dem Steg auf und federt gleich zurück.',
    T:'Zeige- und Mittelfinger tippen mit den Kuppen aufs Schlagbrett.',
    S:'Die linke Hand dämpft locker. Der Daumen trifft die dicke E-Saite.',
    g:'Beide Fingerkuppen tippen aus wenigen Millimetern Höhe aufs Schlagbrett.',
    N:'Zwei Fingerkuppen geben dem Schlagbrett einen kurzen, kräftigen Akzent.',
    X:'Der Zeigefinger hebt die gedämpfte tiefe E-Saite leicht an und lässt sie los.',
    F:'Daumen und Mittelfinger schnipsen.'
  };
  const speicher = s => (window.Schueler?.key('aban.stueck.1.')||'aban.stueck.1.') + s.id;
  function lesen(s) {
    try {
      const daten = JSON.parse(localStorage.getItem(speicher(s)));
      if (daten && typeof daten === 'object' && Array.isArray(daten.best)) return daten;
    } catch (_) {}
    return {best:[]};
  }
  function merken() {
    if (!stueck) return;
    fortschritt.bpm = phrase ? vorherigesTempo : bpm;
    fortschritt.nr = nr;
    try { localStorage.setItem(speicher(stueck), JSON.stringify(fortschritt)); } catch (_) {}
  }
  const zeit = sek => Math.floor(sek/60) + ':' + String(sek%60).padStart(2,'0');
  function liste(profi) {
    // Die alten Indizes gehören zu den eingesprochenen Tipps.
    const katalog = window.Auswahl?.sortieren(STUECKE) || STUECKE;
    const zeile = s => {
      const fort = lesen(s);
      const takte = ablauf(s).length;
      const bis = Number.isInteger(fort.nr) && fort.nr > 1 && fort.nr <= takte ? ' · ab Takt ' + fort.nr : '';
      return '<button data-stueck="' + s.id + '"><span><strong>' + esc(s.titel) + '</strong><small>' +
        esc(s.art) + ' · ' + s.bpm + ' BPM' + bis + '</small></span><span class="stLaenge">' +
        zeit(dauer(s,s.bpm)) + '<svg><use href="#next"/></svg></span></button>';
    };
    if (window.Musikauswahl) {
      Musikauswahl.anzeigen({box:$('stueckListe'), stuecke:katalog, zeile, profi,
        importieren:() => waehlen('eigen')});
      window.Auswahl?.einrichten($('stueckListe'),katalog);
      return;
    }
    const gruppe = pro => katalog.filter(s => !!s.profi === pro).map(zeile).join('');
    $('stueckListe').innerHTML = (window.PROFISTUECKE?.length ?
      '<h3>Profi · Originalstücke</h3>' + gruppe(true) : '') + '<h3>Zum Einstieg &amp; Mitspielen</h3>' + gruppe(false);
  }
  let tipps;
  function tippsLaden() {
    if (!tipps) tipps = fetch('gitarrenstudio-assets/tipps-stuecke.json?v=2').then(r => r.ok ? r.json() : {}).catch(() => ({}));
    return tipps;
  }
  async function tippsZeigen(s) {
    const box = $('stueckTipps');
    box.hidden = true;
    box.querySelector('ol').replaceChildren();
    if (s.profi) return;
    const t = (await tippsLaden())[s.id];
    if (s !== stueck || !t?.length) return;
    box.querySelector('ol').innerHTML = t.map((x,i) => '<li data-art="' + esc(x.art) + '"><em>' + esc(x.art) + '</em> ' + esc(x.text) +
      ' <button class="text tippHoeren" data-stueck-tipp="' + i + '" aria-label="Tipp anhören">Hören</button></li>').join('');
    box.hidden = modus === 'hoer';
  }
  const aktuell = () => takte[nr - 1];
  const abschnitt = () => stueck.teile[aktuell().teil];
  const auswahl = () => phrase ? takte.slice(phrase.von-1,phrase.bis) :
    teil < 0 ? takte : takte.filter(t => t.teil === teil);
  const testlaenge = () => Math.min(test, auswahl().at(-1).nr - nr + 1);
  function kopf(k, rechts) {
    const akkord = modus==='mit' && ($('stSpur').value==='duett' || ($('stSpur').value==='alles' && $('stueckBand').checked))
      ? window.Konzertspuren?.name(stueck,k) : '';
    if(akkord) rechts = '<b title="Zweite Gitarre">'+esc(akkord)+'</b> · '+rechts;
    return '<div class="stZeile"><b>' + k.nr + '</b> ' + esc(stueck.teile[k.teil].name) +
      '<span>' + rechts + '</span></div>';
  }
  function beschriftung() {
    return '<div class="stSaite"><small>4/4</small><strong>Ton</strong>' +
      [...'eHGDAE'].map(s => '<i>' + s + '</i>').join('') +
      (schlaege ? '<span class="stBeat">Beat</span>' : '') + '</div>';
  }
  function spalten(k, statisch) {
    if (!k) return '';
    const steps = k.muster.length;
    let html = '';
    for (let i=0; i<steps; i++) {
      const key = k.muster[i], sp = spalte(key);
      const sub = silben[steps][i % (steps/4)];
      const label = 'Takt ' + k.nr + ' auf ' + zaehlzeit(i,steps) + ' · ' + sp.beschreibung;
      const tag = statisch && key !== '.' && modus !== 'hoer' ? 'button' : 'div';
      const ton = window.SAITE[key]?.name || (Sound.tab[key] ? sp.zeichen : '');
      const stumm = modus !== 'hoer' && key!=='.' && spur(key,$('stSpur').value)==='.' && $('stSpur').value!=='klick';
      html += '<' + tag + ' class="stSpalte' + (sub ? '' : ' stSchlag') + (stumm ? ' stStumm' : '') + '" data-key="' + key + '"' +
        (tag === 'button' ? ' aria-label="' + esc(label) + '"' : '') + '><small>' +
        (sub || zaehlzeit(i,steps)) + '</small><strong>' + ton + '</strong>' +
        [...sp.tab].map(z => z === ' ' ? '<i></i>' : '<i><b>' + z + '</b></i>').join('') +
        (schlaege ? '<span class="stBeat">' + (technik[key] ? key : '') + '</span>' : '') +
        '</' + tag + '>';
    }
    return html;
  }
  function tafel(k, noch = false) {
    return '<div class="stBlatt' + (noch ? ' stWeiter' : '') + '" data-nr="' + k.nr + '">' +
      kopf(k, noch ? 'Danach' : '4/4') + '<div class="stSystem">' + beschriftung() +
      spalten(k,true) + '</div></div>';
  }
  function schrittMelden(i,takt=nr) {
    if (stueck) $('stTab').dispatchEvent(new CustomEvent('stTaktschritt',{detail:{
      index:i,key:licht?.dataset.key,nr:takt,spiel:stueck,steps:schritte(stueck),folge:takte,modus,
      danach:takt===nr ? weiterNr : takte[takt]?.nr ?? null
    }}));
  }
  function lichtAn(i) {
    licht?.classList.remove('stJetzt');
    licht = i < 0 ? null : (band?.mitte || $('stTab')).querySelectorAll('.stSpalte')[i];
    licht?.classList.add('stJetzt');
    schrittMelden(i);
    for(const b of $('stPads').children) b.classList.toggle('stTreffer', b.dataset.stPad===licht?.dataset.key);
  }
  function bandAus() {
    if (bild) cancelAnimationFrame(bild);
    bild = 0;
    band = null;
  }
  // Die Spielmarke liegt fest. Die Tabulatur folgt der hörbaren Zeit,
  // auch nach einem langsamen Bild und bei jeder Wiederholung.
  function schieben() {
    if (!band || !plan) return;
    const {zeile,beginn,dauer} = band;
    const anteil = Math.min(1, Math.max(0, (Sound.audible()-beginn)/dauer));
    zeile.style.transform = 'translate3d(' + ((.20 - 1 - anteil - .5/plan.uhr.steps)*100) + '%,0,0)';
    bild = requestAnimationFrame(schieben);
  }
  function laufband(vorher, k, danach, schritt) {
    const {start,interval,steps} = plan.uhr;
    const dauer = steps*interval;
    const runde = Math.round((Sound.audible()-start-schritt*interval)/dauer);
    const rahmen = (t, mitte) => '<div class="stTaktfeld' + (mitte?' stMitte':'') + '">' + spalten(t,false) + '</div>';
    $('stTab').innerHTML = kopf(k, danach ? 'Danach · '+danach.nr : 'Schluss') +
      '<div class="stSystem">' + beschriftung() +
      '<div class="stSicht"><div class="stBand">' + rahmen(vorher) + rahmen(k,true) + rahmen(danach) + '</div></div></div>';
    band = {zeile:$('stTab').querySelector('.stBand'),mitte:$('stTab').querySelector('.stMitte'),
      beginn:start+runde*dauer,dauer};
    schieben();
  }
  function blatt(folge, vorher, schritt) {
    bandAus();
    const k = aktuell(), teil = abschnitt();
    $('stTakt').value = nr;
    $('stVor').disabled = nr === 1;
    $('stNach').disabled = nr === takte.length;
    $('stueckFill').style.width = ((nr-1)/takte.length*100) + '%';
    $('stFinger').textContent = teil.tipp || '';
    $('stLehrer').hidden = !teil.tipp;
    $('stTipp').hidden = !stueck.profi;
    if (folge === undefined) folge = modus === 'hoer' ? (testlaenge() > 1 && takte[nr])
      : !einzeln && (auswahl().find(t => t.nr === nr + 1) || (phrase && takte[phrase.von-1]));
    licht = null;
    weiterNr = folge?.nr ?? (einzeln ? nr : null);
    if (schritt != null && plan && !ruhig?.matches) laufband(vorher,k,folge,schritt);
    else $('stTab').innerHTML = tafel(k) + (folge && folge !== k ? tafel(folge, true) : '');
    if (schritt == null) schrittMelden(-1);
  }
  function bestwert() {
    const werte = Array.from({length:testlaenge()}, (_,i) => fortschritt.best[nr-1+i] || 0);
    const min = Math.min(...werte);
    $('stBest').textContent = min > 0 ? 'Im Puls · ' + min + ' BPM' : 'Nur Timing';
  }
  function hoeren() {
    const anzahl = testlaenge(), token = lauf;
    const pattern = takte.slice(nr-1,nr-1+anzahl).map(k => k.muster).join('');
    const steps = schritte(stueck);
    $('stueckFenster').querySelectorAll('[data-takte]').forEach(b => {
      b.setAttribute('aria-pressed', Number(b.dataset.takte) === anzahl);
      b.disabled = Number(b.dataset.takte) === 2 && nr === auswahl().at(-1).nr;
    });
    bestwert();
    const f = {von:nr, steps};
    Beatcheck.open($('stueckMessung'), {pattern, steps, firstBar:nr, bpm:Math.min(140,bpm), title:stueck.titel, click:true,
      onStep:i => { if (lauf === token) lichtAn(i); },
      onGrade:({result,extra,bpm:tempo}) => {
        if (lauf !== token) return;
        const u = urteil(result,tempo,f,extra);
        if (u.stimme === 36) {
          for (let i=0; i<anzahl; i++) {
            const j = nr-1+i;
            fortschritt.best[j] = Math.max(fortschritt.best[j] || 0, tempo);
          }
          merken(); bestwert();
        }
        if (u.stimme) Sound.voice(u.stimme).catch(() => {});
        if (stueck.profi && u.stimme !== 36) u.message += ' ' + stueck.teile[takte[(u.takt || nr)-1].teil].tipp;
        if (!stueck.profi && u.stimme) {
          const art = {36:'Mut',37:'Hören',38:'Tempo',39:'Tempo',40:'Häufiger Fehler'}[u.stimme];
          const tipps = $('stueckTipps');
          const t = !tipps.hidden && tipps.querySelector('[data-art="' + art + '"]');
          if (t) u.message += ' ' + t.childNodes[1].textContent.trim();
        }
        if (u.takt) {
          u.knopf = 'Takt ' + u.takt + ' üben · ' + u.ueben + ' BPM';
          u.weiter = () => {
            aendern(() => {
              nr = u.takt; bpm = u.ueben; modus = 'mit'; einzeln = true;
              $('stSpur').value = 'alles';
            },true);
            $('stuecke').scrollTop = 0;
          };
        } else if (u.stimme === 36 && nr + anzahl <= auswahl().at(-1).nr) {
          u.knopf = 'Weiter ab Takt ' + (nr+anzahl);
          u.weiter = () => {
            aendern(() => { nr += anzahl; bpm = tempo; });
            $('stuecke').scrollTop = 0;
          };
        }
        return u;
      }});
  }

  // Eine Leinwand für den Kurs und alle Stücke. Während des Kamerawechsels
  // bleibt dieselbe Audiouhr massgeblich, auch mitten in einer Schleife.
  let buehne = null, plan = null, nachspiel = null, bildfehler = false, blick = 'lehrer';
  function ausblenden(fehler = false) {
    if (buehne) {
      $('nah').removeEventListener('webglcontextlost',ausfall);
      buehne.release();
      buehne = null;
    }
    $('st3D').setAttribute('aria-pressed', 'false');
    $('stStudio').hidden = true;
    $('stOhneBild').hidden = !fehler;
  }
  function ausfall() {
    bildfehler = true;
    ausblenden(true);
    $('st3D').hidden = modus === 'hoer';
  }
  function haltung() {
    const muster = plan?.muster || aktuell().muster;
    const tempo = plan?.tempo || bpm;
    Handbild.reset(muster,tempo,schritte(stueck),true);
    if (plan) Handbild.run(muster,tempo,plan.uhr,plan.runden,plan.wechsel);
    else Handbild.wake();
  }
  function kamera(blick) {
    if (!window.Handbild || !window.Nah || !window.Links || !window.Rechts) return ausfall();
    const neu = !buehne;
    $('stStudio').hidden = false;
    $('stOhneBild').hidden = true;
    if (neu) {
      buehne = Handbild.dock($('stBild'));
      $('nah').addEventListener('webglcontextlost',ausfall);
    }
    if (!buehne.camera(blick)) return ausfall();
    bildfehler = false;
    $('st3D').hidden = true;
    $('st3D').setAttribute('aria-pressed','true');
    for (const b of $('stWinkel').children) b.setAttribute('aria-pressed',b.dataset.blick === blick);
    if (neu) haltung();
  }
  function knopf() {
    $('stueckPlay').setAttribute('aria-label', spielt ? 'Stoppen' : 'Abspielen');
    $('stueckPlay').querySelector('use').setAttribute('href', spielt ? '#stop' : '#play');
    $('stueckPlay').classList.toggle('laeuft', spielt);
    $('stTipp').disabled = spielt;
    $('stPads').hidden = !schlaege || modus === 'hoer';
  }
  function anzeigen() {
    lernleiste();
    const hoer = modus === 'hoer';
    $('stueckModus').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.modus === modus));
    $('stueckSpielen').hidden = hoer;
    $('stueckHoeren').hidden = !hoer;
    phrasen?.zeigen(modus==='mit',phrase);
    $('stueckTeile').querySelector('[value="-2"]')?.remove();
    if(phrase) $('stueckTeile').append(new Option('↻ '+bereich(),-2));
    $('stueckTeile').value = phrase ? -2 : teil;
    $('stueckTempo').textContent = bpm;
    $('stueckArt').textContent = stueck.art + ' · ' + bpm + ' BPM · ' + zeit(dauer(stueck,bpm));
    $('stLangsam').setAttribute('aria-pressed', bpm === stueck.bpm / 2);
    $('stLoop').setAttribute('aria-pressed', einzeln);
    $('stueckKlick').disabled = $('stSpur').value === 'klick';
    const solo = $('stSpur').querySelector('[value=duett]');
    solo.hidden = solo.disabled = modus!=='mit' || !window.Konzertspuren?.hat(stueck);
    if(solo.disabled && $('stSpur').value==='duett') $('stSpur').value='alles';
    $('stueckBand').parentElement.hidden = !stueck.begleitung || modus!=='mit' || $('stSpur').value!=='alles';
    $('stueckTipps').hidden = hoer || stueck.profi || !$('stueckTipps').querySelector('li');
    $('stueckStatus').textContent = modus === 'vor' ? 'Hör einen Takt, dann spiel ihn nach.' :
      phrase ? bereich() + ' · Bereit bei ' + bpm + ' BPM' :
      einzeln ? 'Takt ' + nr + ' in Schleife' : teil >= 0 ? abschnitt().name + ' in Schleife' :
      nr > 1 ? 'Weiter ab Takt ' + nr + ' von ' + takte.length : 'Vier Schläge zum Einzählen · ' + takte.length + ' Takte';
    knopf();
    blatt();
    nachspiel?.zeigen(modus === 'vor');
    $('st3D').hidden = hoer || !bildfehler;
    if (hoer) { ausblenden(); hoeren(); }
    else if (buehne) haltung();
    else if (!bildfehler) kamera(blick);
    else $('stOhneBild').hidden = false;
  }
  function stopp() {
    ++lauf;
    if (runde) {
      runde=null;
      window.DanielCoach?.ruhe();
      lernleiste();
    }
    nachspiel?.aus();
    bandAus();
    plan = null;
    if (buehne) Handbild.stop(true);
    spielt = false;
    window.Sound?.stop();
    window.Beatcheck?.close();
    lichtAn(-1);
    $('stTipp').setAttribute('aria-pressed',false);
    knopf();
  }
  function aendern(fn, weiter = spielt && !runde && !nachspiel?.aktiv()) {
    stopp();
    fn();
    if (phrase) nr = phrase.von;
    merken();
    anzeigen();
    if (weiter && modus !== 'hoer') spielen();
  }
  function springen(ziel) {
    if (ziel < 1 || ziel > takte.length) return;
    aendern(() => {
      freigeben();
      nr = ziel;
      if (teil !== aktuell().teil) teil = -1;
    });
  }
  async function spielen(aufgabe) {
    const gefuehrt = !!runde && runde===aufgabe;
    if (spielt) return aendern(() => {},false);
    if (!gefuehrt) stopp();
    const antwort=gefuehrt&&aufgabe.phase==='du';
    const token = lauf, vor = modus === 'vor', steps = schritte(stueck);
    const loop = !!phrase || einzeln || teil >= 0;
    const quelle = auswahl();
    const karte = gefuehrt ? takte.slice(aufgabe.von-1,aufgabe.bis)
      : einzeln ? [aktuell()] : quelle.filter(k => k.nr >= nr);
    if (loop && !einzeln) karte.push(...quelle.filter(k => k.nr < nr));
    const noten = vor ? vormachen(karte) : karte.map(k => k.muster).join('');
    const art = antwort ? 'klick' : $('stSpur').value;
    const duett = art==='duett';
    const mitBand = (!gefuehrt||aufgabe.phase==='ganz') && !vor && (duett || art==='alles' && !!stueck.begleitung && $('stueckBand').checked);
    const arrangement = mitBand ? window.Konzertspuren?.plan(stueck,karte) : null;
    const pattern = duett ? '.'.repeat(noten.length) : spur(noten,art);
    if (!duett && art !== 'klick' && !/[^.]/.test(pattern)) {
      $('stueckStatus').textContent = 'Diese Spur hat hier Pause. Wähle „Alle Stimmen“.';
      return;
    }
    const treppe = phrase && Phrasen.treppe(phrase,pattern.length,steps);
    spielt = true;
    knopf();
    const status = $('stueckStatus');
    status.textContent = 'Ton wird vorbereitet …';
    let takt = -1, durchgang = -1, anfang;
    try {
      const gestartet = await Sound.start({pattern, bpm, steps, treppe, rounds:loop ? Infinity : 1, countIn:true,
        metronome:art === 'klick' || $('stueckKlick').checked,
        backing:mitBand && !arrangement, arrangement,
        onReady:uhr => {
          if (token !== lauf) return;
          // Beim reinen Klick bleibt die Vorlage sichtbar, in Antworttakten kein Anschlag.
          anfang = uhr.start;
          plan = {muster:duett || art === 'klick' ? noten : pattern, uhr, runden:loop ? Infinity : 1};
          if (buehne) haltung();
        },
        onStep:(i,runde) => {
          if (token !== lauf) return;
          if (i < 0) { status.textContent = 'Einzählen · ' + (i+5) + ' / 4'; return; }
          const pos = Math.floor(i / steps);
          const index = vor ? Math.floor(pos/2) : pos;
          if (takt !== pos || durchgang !== runde) {
            takt = pos;
            durchgang = runde;
            // Zum Wechsel die Uhr auf das neue Raster setzen. Die Zahl
            // gespielter Takte und damit die Haltung am Übergang bleiben gleich.
            if (treppe && plan) {
              const s = treppe.stufe(runde*pattern.length);
              if ((plan.tempo || bpm) !== s.bpm) {
                plan.tempo = s.bpm;
                $('stLangsam').setAttribute('aria-pressed', s.bpm===stueck.bpm/2);
                plan.uhr = {start:anfang+s.zeit-s.beginn*s.interval,interval:s.interval,steps};
                $('stueckTempo').textContent = s.bpm;
                if (buehne) haltung();
              }
            }
            nr = karte[index].nr;
            const vorher = karte[index-1] || (loop ? karte.at(-1) : null);
            const danach = karte[index+1] || (loop ? karte[0] : null);
            blatt(vor && pos%2===0 ? karte[index] : danach, vor && pos%2 ? karte[index] : vorher, i%steps);
            status.textContent = phrase ? 'Runde '+(runde+1)+' · Takt '+nr+
              (treppe ? (plan?.tempo===phrase.ziel ? ' · Zieltempo' : ' · Ziel '+phrase.ziel+' BPM') : '') :
              (gefuehrt ? (antwort?'Jetzt du':aufgabe.phase==='ganz'?'Zusammen':'Hör zu') :
                vor ? (pos % 2 ? 'Jetzt du' : 'Hör zu') : abschnitt().name) +
              ' · Takt ' + nr + ' / ' + takte.length + (loop ? ' · Schleife' : '');
          }
          lichtAn(i % steps);
          $('stueckFill').style.width = ((nr-1 + (i%steps+1)/steps) * 100 / takte.length) + '%';
        },
        onDone:() => {
          if (token !== lauf) return;
          plan = null;
          if (buehne) Handbild.stop(true);
          lichtAn(-1);
          if(!loop && !vor && art!=='klick' && karte[0].nr===1 && karte.length===takte.length){
            document.dispatchEvent(new CustomEvent('atelier:stueck',{detail:stueck.id}));
          }
          if (gefuehrt) { lernschritt(); return; }
          spielt = false; nr = 1;
          merken(); anzeigen();
          status.textContent = 'Bis zum Schluss gespielt · Noch einmal ab Takt 1';
        }});
      if (gestartet===false && token===lauf) stopp();
    } catch (_) {
      if (token !== lauf) return;
      stopp();
      status.textContent = 'Ton konnte nicht starten. Bitte erneut versuchen.';
    }
  }
  function begleiten() {
    if (modus !== 'vor' || !stueck) return;
    stopp();
    const token = lauf, steps = schritte(stueck);
    const status = meldung => { $('stueckStatus').textContent = meldung; };
    const gruppe = einzeln ? [aktuell()] : auswahl().filter(k=>k.nr>=nr);
    const art = $('stSpur').value;
    if (art === 'klick') {status('Für den Vergleich eine hörbare Stimme wählen.');return;}
    const aufgaben = gruppe.map(k=>({...k,muster:spur(k.muster,art)})).filter(k=>/[^.]/.test(k.muster));
    if (!aufgaben.length) {status('Hier pausiert die gewählte Stimme.');return;}
    spielt = true;
    knopf();
    status('Mit Kopfhörern spielen · Mikrofon wird vorbereitet');
    let stelle, ergebnis, vorher;
    function markieren() {
      const felder = (band?.mitte || $('stTab')).querySelectorAll('.stSpalte');
      if (stelle != null) felder[stelle]?.classList.add('stProbe');
      if (ergebnis) for (const z of ergebnis.ziele) felder[z.i].dataset.antwort=z.art;
    }
    function reaktion() {
      if (buehne && ergebnis && !ergebnis.still) Handbild.rueckblick?.({
        treffer:ergebnis.gut,gesamt:ergebnis.ziele.length,extra:ergebnis.extra
      });
    }
    nachspiel.starten({
      takte:aufgaben, bpm, steps, status,
      takt(k,tempo,ziel) {
        nr=k.nr; stelle=ziel; ergebnis=null; vorher=null;
        $('stueckTempo').textContent=tempo;
        blatt(null); markieren(); merken();
      },
      bereit(muster,uhr) {
        plan={muster,uhr,runden:1,tempo:240/(uhr.interval*steps),wechsel:{play:.5}};
        if(buehne)haltung();
      },
      schritt(i,antwort) {
        if(vorher!==antwort){
          vorher=antwort;
          blatt(antwort?null:aktuell(),antwort?aktuell():null,i);
          markieren();
        }
        lichtAn(i);
        $('stueckFill').style.width=((nr-1+(i+1)/steps)*100/takte.length)+'%';
      },
      zeigen(r) {
        ergebnis=r;stelle=r.fehler?.i;
        plan=null;
        if(buehne)Handbild.stop();
        lichtAn(-1);blatt(null);markieren();
        status('Takt '+nr+' · '+r.gut+' von '+r.ziele.length+' bestätigt');
        if(r.fehler)reaktion();
      },
      ende() {
        if(lauf!==token)return;
        stopp();merken();anzeigen();markieren();reaktion();
        status('Mikrofon aus · Takt '+nr);
      }
    });
  }
  function waehlen(id, ab) {
    merken(); stopp(); ausblenden(); freigeben();
    const eigen = (id === 'eigen'||id === 'probe') && !!window.Musikraum;
    const raum = $('musikraum');
    if (!raum.hidden) Musikraum.verlassen();
    raum.hidden = !eigen;
    stueck = STUECKE.find(s => s.id === id) || null;
    $('stuecke').scrollTop = 0;
    $('stueckListe').hidden = !!stueck || eigen;
    if (eigen) {
      $('stueckSpieler').hidden = true;
      $('stueckZurueck').hidden = false;
      $('stueckKopf').textContent = 'Dein Song';
      $('stueckArt').textContent = 'Anhören · Vorspielen · Nachspielen';
      Musikraum.zeigen(raum,id==='probe');
      return;
    }
    $('stueckSpieler').hidden = $('stueckZurueck').hidden = !stueck;
    $('stueckKopf').textContent = stueck?.titel || 'Ganze Stücke';
    if (!stueck) {
      $('stueckArt').textContent = 'Tabs · Vorspielen · Timing-Test';
      liste(id === 'profi'); return;
    }
    const s = stueck;
    const params = new URL(location.href).searchParams;
    const kameraWunsch = params.get('stueck')===id ? params.get('kamera') : '';
    blick = ['lehrer','links','rechts','ich'].includes(kameraWunsch) ? kameraWunsch : 'lehrer';
    teil = -1; einzeln = false; modus = 'mit'; test = 2;
    fortschritt = lesen(s);
    takte = ablauf(s);
    lernplan=einteilen();
    try { localStorage.setItem(letzterKey(),s.id); } catch (_) {}
    const start = ab || fortschritt.nr;
    nr = Number.isInteger(start) && start > 0 && start <= takte.length ? start : 1;
    bpm = Number.isInteger(fortschritt.bpm) && fortschritt.bpm >= 30 && fortschritt.bpm <= 160 ? fortschritt.bpm : s.bpm;
    $('stueckHinweis').textContent = s.hinweis;
    $('stHilfe').open = $('stueckTipps').open = false;
    const download = s.profi || s.konzert || s.id==='feuerfalter';
    $('stMaterial').hidden = !download;
    $('stProfiPdf').hidden = !s.profi;
    $('stDuettPdf').hidden = !s.konzert && s.id!=='feuerfalter';
    if (download) $('stMp3').href = 'gitarrenstudio-assets/' + s.id + '.mp3';
    const link = $('stueckLink');
    link.hidden = !s.link;
    if (s.link) { link.href = s.link; link.textContent = s.linkText; }
    $('stueckTeile').replaceChildren(new Option('Ganzes Stück','-1'),
      ...s.teile.map((t,i) => new Option('↻ ' + t.name,i)));
    $('stTakt').replaceChildren(...takte.map(k => new Option('Takt ' + k.nr,k.nr)));
    const mix = takte.map(t => t.muster).join('');
    schlaege = [...'KTSgNXF'].filter(c=>mix.includes(c)).join('');
    $('stPads').innerHTML = [...schlaege].map(c=>'<button type="button" data-st-pad="'+c+
      '" aria-label="'+namen[c]+' anhören"><b>'+c+'</b>'+namen[c]+'</button>').join('');
    $('stSpur').value = 'alles';
    const gemischt = /[0-6EAD]/.test(mix) && /[KTgSXN]/.test(mix);
    for (const i of [1,2]) {
      const option = $('stSpur').options[i];
      option.hidden = option.disabled = !gemischt;
    }
    phrasen?.laden(fortschritt.phrase,nr,takte.length,bpm,s.bpm);
    tippsZeigen(s); anzeigen();
  }
  function oeffnen(id, ab) {
    if ($('library')?.open) $('library').close();
    window.Studio?.stop();
    if (window.Livebegleiter?.hoert || window.Livebegleiter?.wartet) window.Livebegleiter.stoppen(true);
    waehlen(id,ab);
    if (!$('stuecke').open) $('stuecke').showModal();
    if (buehne) Handbild.wake();
  }
  async function hinweis(e) {
    const b = e.target.closest('[data-stueck-tipp]');
    if (!b || !stueck || modus === 'hoer') return;
    if (spielt) aendern(() => {},false);
    stopp();
    const i = Number(b.dataset.stueckTipp), token = lauf;
    const basis = 14000 + STUECKE.indexOf(stueck)*10, ui = window.TippsUI;
    const t = (await tippsLaden())[stueck?.id]?.[i];
    if (!t || token !== lauf) return;
    const bereit = ui && await ui.paket(basis);
    if (token !== lauf || bereit && ui.spielen(basis+i)) return;
    window.FragDaniel?.vorlesen(t.text,true);
  }
  // Ein Lernschritt endet nach spätestens zwei Takten, auch vor einem
  // neuen Formteil. Nur die Schlussrunde spielt die gesamte Partitur.
  let lernplan = [], runde = null;
  function einteilen() {
    const teile = [];
    for (const k of takte) {
      const t = teile.at(-1);
      if (t && t.teil===k.teil && t.von===t.bis) t.bis=k.nr;
      else teile.push({von:k.nr,bis:k.nr,teil:k.teil});
    }
    return teile;
  }
  const letzterKey=()=>window.Schueler?.key('aban.stueck.zuletzt') || 'aban.stueck.zuletzt';
  function zuletzt() {
    try {
      const id=localStorage.getItem(letzterKey());
      if (STUECKE.some(s=>s.id===id)) return id;
    } catch (_) {}
    return 'stomp';
  }
  function fortsetzen() {
    const alt=fortschritt.unterricht;
    if (alt?.phase==='ganz') return {index:lernplan.length,phase:'ganz'};
    const index=lernplan.findIndex(t=>t.von===alt?.von);
    if (index>=0 && ['vor','du'].includes(alt.phase)) return {index,phase:alt.phase};
    return null;
  }
  function lernleiste() {
    const leiste=$('stLernen');
    if (!leiste || !stueck) return;
    const alt=fortsetzen();
    $('stueckSpieler').classList.toggle('stGefuehrt',!!runde);
    for (const id of ['stLernWieder','stLernWeiter','stLernFrei']) $(id).hidden=!runde;
    $('stLernStart').textContent=runde ? (runde.pause?'Weiter':'Pause')
      : alt ? 'Mit Daniel weiterlernen' : 'Mit Daniel lernen';
    if (!runde) {
      $('stLernInfo').textContent=alt ? (alt.phase==='ganz'?'Ganzes Stück':'Ab Takt '+lernplan[alt.index].von)
        : 'Abschnitt für Abschnitt';
      return;
    }
    const {phase,index,von,bis}=runde;
    const ort=von===bis?'Takt '+von:'Takte '+von+'–'+bis;
    const art=phase==='ganz'?'Ganzes Stück':(phase==='vor'?'Hör zu':'Spiel nach')+' · '+ort;
    $('stLernInfo').textContent=(runde.pause?'Pause · ':'')+art+' · '+(index+1)+' / '+(lernplan.length+1);
    $('stLernWeiter').hidden=phase==='ganz';
    $('stLernWeiter').textContent=index===lernplan.length-1?'Ganz spielen':'Nächste Stelle';
  }
  function lernknopf() {
    const bar=document.createElement('div');
    bar.id='stLernen';
    bar.setAttribute('role','group');
    bar.setAttribute('aria-label','Unterricht im Stück');
    bar.innerHTML='<span id="stLernInfo" role="status"></span>'+
      '<button id="stLernStart" type="button">Mit Daniel lernen</button>'+
      '<button id="stLernWieder" type="button" hidden>Nochmal</button>'+
      '<button id="stLernWeiter" type="button" hidden>Nächste Stelle</button>'+
      '<button id="stLernFrei" type="button" hidden>Frei spielen</button>';
    $('stueckModus').before(bar);
    $('stLernStart').onclick=()=>steuern(!runde?'lernen':runde.pause?'weiter':'pause');
    $('stLernWieder').onclick=()=>steuern('wiederholen');
    $('stLernWeiter').onclick=()=>steuern('naechster');
    $('stLernFrei').onclick=()=>steuern('frei');
  }
  function ansage(key) {
    return window.DanielCoach?.sage(window.DanielAnsagen?.[key]?.text || key,key);
  }
  function impuls({index,phase,von,bis}) {
    if (phase==='ganz') return 'ganz';
    if (phase==='du') return ['nachspiel','nachspiel2','nachspiel3'][index%3];
    if (!index) return 'startStueck';
    if (takte[von-2].teil!==takte[von-1].teil) return 'weiter';
    const muster=takte.slice(von-1,bis).map(t=>t.muster).join('');
    if (/[EAD]/.test(muster)) return 'vorspielGriff';
    if (/[0-6]/.test(muster)) return 'vorspielMelodie';
    return /[NTgXSF]/.test(muster)&&muster.includes('K')?'vorspielBeat':'vorspiel';
  }
  async function unterrichten(index,phase='vor',ansageKey,pause=false) {
    stopp();
    const token=lauf;
    freigeben();
    modus='mit';teil=-1;einzeln=false;
    $('stSpur').value='alles';
    if (index>=lernplan.length) phase='ganz';
    const ort=phase==='ganz'?{von:1,bis:takte.length}:lernplan[index];
    const aufgabe=runde={index,phase,pause,...ort};
    nr=ort.von;
    fortschritt.unterricht={von:nr,phase};
    merken();anzeigen();
    $('stueckStatus').textContent=pause?'Zum Fortsetzen auf „Weiter“ tippen.':
      phase==='du'?'Nach vier Schlägen bist du dran.':phase==='ganz'?'Wir spielen von Anfang bis Ende.':'Hör zu und schau auf die Hände.';
    if (pause) return;
    // Audio beim Tastendruck freigeben, bevor die gesprochene Erklärung endet.
    window.Sound?.unlock?.()?.catch(()=>{});
    try { await ansage(ansageKey||impuls(aufgabe)); } catch (_) {}
    if (token!==lauf || runde!==aufgabe || !$('stuecke').open) return;
    spielen(aufgabe);
  }
  function lernschritt() {
    const {index,phase}=runde;
    if (phase==='ganz') {
      delete fortschritt.unterricht;
      nr=1;
      stopp();merken();anzeigen();
      $('stueckStatus').textContent='Bis zum Schluss gespielt · Wähle einen Takt zum Vertiefen.';
      ansage('ende')?.catch?.(()=>{});
    } else if (phase==='vor') unterrichten(index,'du');
    else unterrichten(index+1);
  }
  function stand() {
    if (!$('stuecke')?.open || !stueck) return null;
    return {id:stueck.id,titel:stueck.titel,takt:nr,takte:takte.length,bpm,name:abschnitt().name,
      spielt:spielt||!!runde&&!runde.pause,lernen:!!runde,pause:!!runde?.pause,
      ansage:!!runde&&!spielt&&!runde.pause,kamera:buehne?blick:null,
      phase:runde?.phase||modus,von:runde?.von||auswahl()[0].nr,bis:runde?.bis||auswahl().at(-1).nr};
  }
  function einsatz(danach=false) {
    if (!stand() || modus==='hoer') return '';
    const karte=$('stEinsatz')?.children[danach?1:0];
    if (!karte) return '';
    const k=karte.dataset.key, ton=window.SAITE[k];
    if (!k) return danach?'Das war der letzte Anschlag. Lass ihn ausklingen.':'Hier ist eine Pause. Zähle weiter.';
    if (ton) {
      const saite=ton.string===1?'die hohe E-Saite':'die H-Saite';
      const finger={1:'Zeigefinger',3:'Ringfinger',5:'kleinen Finger'}[ton.fret];
      return ton.name+'. '+(ton.fret
        ? 'Greif '+saite+' mit dem '+finger+' im '+ton.fret+'. Bund, dicht hinter dem Bundstäbchen.'
        : 'Zupf '+saite+' leer. Lass sie frei schwingen.');
    }
    if (technik[k]) return namen[k]+'. '+technik[k];
    const griff={E:'E-Moll',A:'A-Moll',D:'D-Dur'}[k];
    return griff?griff+'. Schlag ab Saite '+Sound.tab[k].trimEnd().length+' nach unten.':'';
  }
  function steuern(aktion,wert) {
    if (aktion==='lernen'||aktion==='ganz') {
      const id=wert||stand()?.id||zuletzt();
      if (!STUECKE.some(s=>s.id===id)) return false;
      if (stand()?.id!==id) oeffnen(id);
    }
    if (!stand()) return false;
    const index=runde?.index??lernplan.findIndex(t=>t.von<=nr&&t.bis>=nr);
    switch(aktion) {
      case 'lernen': {
        const alt=fortsetzen();
        unterrichten(alt?.index??0,alt?.phase);
        break;
      }
      case 'ganz':
        aendern(()=>{freigeben();teil=-1;einzeln=false;modus='mit';nr=1;$('stSpur').value='alles'},true);
        break;
      case 'pause':
        if (runde) {
          if (!runde.pause) unterrichten(index,runde.phase,null,true);
        } else if (spielt) aendern(()=>{},false);
        break;
      case 'stopp':
      case 'frei':
        aendern(()=>{},false);
        break;
      case 'spielen':
      case 'weiter':
        if (runde) {
          if (runde.pause) unterrichten(index,runde.phase);
          else if (aktion==='weiter'&&runde.phase!=='ganz') lernschritt();
        } else if (!spielt) {
          if (modus==='hoer') aendern(()=>{modus='mit'},false);
          spielen();
        }
        break;
      case 'wiederholen':
        if (runde) unterrichten(index,'vor','nochmal');
        else aendern(()=>{freigeben();modus='mit';einzeln=true},true);
        break;
      case 'bereich': {
        const von=Number(wert?.von), bis=Number(wert?.bis);
        if (!Number.isInteger(von)||!Number.isInteger(bis)||von<1||von>bis||bis>takte.length) return false;
        const start=Math.max(30,Math.round(bpm));
        if (modus!=='mit') aendern(()=>{modus='mit'},false);
        phrasen?.laden({von,bis,start,ziel:start,plus:0},von,takte.length,start,stueck.bpm);
        schleife({von,bis,start,ziel:start,plus:0});
        break;
      }
      case 'zurueck':
      case 'naechster':
      case 'takt': {
        const delta=aktion==='naechster'?1:-1;
        const ziel=aktion==='takt'?Number(wert):nr+delta;
        if (runde&&aktion!=='takt') {
          const i=index+delta;
          if (i<0||i>lernplan.length) return false;
          unterrichten(i);
        } else {
          if (!Number.isInteger(ziel)||ziel<1||ziel>takte.length) return false;
          if (runde) unterrichten(lernplan.findIndex(t=>t.von<=ziel&&t.bis>=ziel));
          else springen(ziel);
        }
        break;
      }
      case 'langsamer':
      case 'schneller':
      case 'tempo': {
        const neu=aktion==='tempo'?Number(wert):Math.max(30,Math.min(160,bpm+(aktion==='schneller'?4:-4)));
        if (!Number.isFinite(neu)||neu<30||neu>160) return false;
        tempoAuf(neu);
        break;
      }
      case 'klick':
        if (typeof wert!=='boolean'||modus==='hoer'||$('stSpur').value==='klick') return false;
        $('stueckKlick').checked=wert;
        if (spielt&&runde?.phase!=='du') Sound.clicks(wert);
        break;
      case 'begleitung':
        if (typeof wert!=='boolean'||modus!=='mit'||!stueck.begleitung||$('stSpur').value!=='alles') return false;
        $('stueckBand').checked=wert;
        if (!runde) aendern(()=>{});
        else if (runde.phase==='ganz') unterrichten(index,'ganz',null,runde.pause);
        break;
      case 'timing':
      case 'vor':
      case 'mit':
        // Nur die Bedienung wechseln. Den Mikrofontest startet der Schüler selbst.
        aendern(()=>{freigeben(); modus=aktion==='timing'?'hoer':aktion},false);
        break;
      case 'kamera':
        if (!['ich','links','rechts','lehrer'].includes(wert)||modus==='hoer') return false;
        blick=wert;kamera(blick);
        return !!buehne;
      default:return false;
    }
    return true;
  }

  function tempoAuf(neu) {
    if (runde) {
      bpm=neu;
      unterrichten(runde.index,runde.phase,null,runde.pause);
      return;
    }
    aendern(() => {
      bpm = neu;
      if (phrase) {
        phrase.start = bpm;
        phrase.ziel = Math.max(phrase.ziel,bpm);
        phrasen.laden(phrase,nr,takte.length,bpm,stueck.bpm);
      }
    });
  }
  function init() {
    const dlg = $('stuecke'); if (!dlg) return;
    lernknopf();
    phrasen = window.Phrasen?.einrichten(schleife,() => aendern(freigeben,false));
    nachspiel = window.Nachspielen?.erstellen(begleiten);
    const pads = document.createElement('div');
    pads.id = 'stPads';
    pads.hidden = true;
    pads.setAttribute('role','group');
    pads.setAttribute('aria-label','Schläge auf der Gitarre anhören');
    $('stTab').before(pads);
    pads.onclick = e => {
      const b = e.target.closest('[data-st-pad]');
      if(!b || modus==='hoer' || nachspiel?.aktiv()) return;
      const key=b.dataset.stPad;
      if (!spielt) {
        stopp();
        $('stueckStatus').textContent = namen[key]+' · '+technik[key];
      }
      const token = lauf;
      Sound.pad(key,at=>{
        if(!spielt && buehne && token===lauf) Handbild.einzelanschlag(key,at,bpm);
      }).catch(()=>{
        if(token===lauf) $('stueckStatus').textContent='Bitte den Schlag erneut antippen.';
      });
    };
    dlg.addEventListener('click',hinweis);
    $('stueckListe').onclick = e => {
      const b = e.target.closest('[data-stueck]');
      if (b) waehlen(b.dataset.stueck);
    };
    $('stueckZurueck').onclick = () => waehlen(null);
    $('stueckTeile').onchange = () => aendern(() => {
      freigeben();
      teil = Number($('stueckTeile').value);
      einzeln = false;
      nr = auswahl()[0].nr;
    });
    $('stVor').onclick = () => springen(nr-1);
    $('stNach').onclick = () => springen(nr+1);
    $('stTakt').onchange = e => springen(Number(e.target.value));
    $('stLangsam').onclick = () => tempoAuf((phrase && plan?.tempo||bpm) === stueck.bpm/2 ? stueck.bpm : stueck.bpm/2);
    $('stLoop').onclick = () => aendern(() => { freigeben(); einzeln = !einzeln; });
    $('stueckPlay').onclick = () => spielen();
    $('st3D').onclick = () => kamera(blick);
    for (const b of $('stWinkel').children) b.onclick = () => { blick=b.dataset.blick; kamera(blick); };
    $('stueckModus').onclick = e => {
      const b = e.target.closest('[data-modus]');
      if (b && b.dataset.modus !== modus) aendern(() => { freigeben(); modus = b.dataset.modus; },false);
    };
    $('stueckFenster').onclick = e => {
      const b = e.target.closest('[data-takte]');
      if (b) aendern(() => { test = Number(b.dataset.takte); });
    };
    $('stueckMessung').addEventListener('click', e => {
      if (e.target.closest('.bc-action')) Sound.stop();
    },true);
    $('stueckMinus').onclick = () => tempoAuf(Math.max(30,(phrase && plan?.tempo||bpm)-4));
    $('stueckPlus').onclick = () => tempoAuf(Math.min(160,(phrase && plan?.tempo||bpm)+4));
    $('stueckKlick').onchange = e => { if (spielt) Sound.clicks(e.target.checked); };
    $('stueckBand').onchange = $('stSpur').onchange = () => aendern(() => {});
    $('stTab').onclick = e => {
      const b = e.target.closest('button[data-key]');
      if (!b || spielt || modus === 'hoer') return;
      stopp();
      const token = lauf;
      licht = b; licht.classList.add('stJetzt');
      const seite = b.closest('.stBlatt');
      schrittMelden([...seite.querySelectorAll('.stSpalte')].indexOf(b), Number(seite.dataset.nr));
      $('stueckStatus').textContent = b.getAttribute('aria-label') + (technik[b.dataset.key] ? ' · '+technik[b.dataset.key] : '');
      Sound.pad(b.dataset.key,at => {
        if (buehne && token === lauf) Handbild.einzelanschlag(b.dataset.key,at,bpm);
      }).catch(() => {
        if (token === lauf) $('stueckStatus').textContent = 'Bitte den Ton erneut antippen.';
      });
    };
    $('stTipp').onclick = async () => {
      const an = $('stTipp').getAttribute('aria-pressed') === 'true';
      stopp();
      if (an) return;
      const token = lauf;
      const ende = () => { if (token === lauf) $('stTipp').setAttribute('aria-pressed',false); };
      $('stTipp').setAttribute('aria-pressed',true);
      try { await Sound.voice(1000 + 20*PROFISTUECKE.indexOf(stueck) + aktuell().teil, ende); }
      catch (_) { ende(); if (token === lauf) $('stueckStatus').textContent = 'Spieltipp gerade nur als Text verfügbar.'; }
    };
    $('stueckOeffnen').onclick = () => oeffnen(null);
    dlg.querySelector('.dismiss').onclick = () => dlg.close();
    dlg.addEventListener('close', () => {
      if (dlg.open) return;
      if (!$('musikraum').hidden) Musikraum.verlassen();
      merken(); stopp(); ausblenden(); freigeben(); stueck = null;
      const url = new URL(location.href);
      if (url.searchParams.has('stueck')) {
        if(url.searchParams.get('stueck')==='eigen'){
          url.searchParams.delete('vergleich');url.searchParams.delete('video');
        }
        url.searchParams.delete('stueck'); url.searchParams.delete('takt'); url.searchParams.delete('kamera');
        history.replaceState(history.state,'',url);
      }
    });
    document.addEventListener('visibilitychange',()=>{
      if (document.hidden&&dlg.open&&runde&&!runde.pause) steuern('pause');
    });
    window.addEventListener('pagehide', () => { if (dlg.open) { merken(); stopp(); window.Musikraum?.stopp(); } });
    window.addEventListener('pageshow', e => { if (dlg.open && stueck && e.persisted) anzeigen(); });
    const params = new URL(location.href).searchParams;
    const id = params.get('stueck');
    if (id === 'profi' || id === 'eigen' || id === 'probe' || id === 'alle' || STUECKE.some(s => s.id === id)) oeffnen(id,Number(params.get('takt')));
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded',init); else init();
  return Object.freeze({ablauf, dauer, vormachen, urteil, spalte, spur, zaehlzeit, oeffnen, steuern, stand, zuletzt, einsatz});
})();
