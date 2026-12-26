/* Die grosse Ansicht verwendet denselben Lehrer, dieselben Noten und dieselbe Audiouhr. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const photo = $('photo'), stage = photo.closest('.stage'), start = $('grossStart');
  const raster = $('grossRaster'), frei = $('grossFrei'), noten = $('grossNoten');
  const icon = start.querySelector('path'), erweitern = icon.getAttribute('d');
  const fremd = [];
  const offen = () => photo.classList.contains('grossBild');
  const drums = () => document.body.matches('.trommeln:not(.drFree)');
  const detail = () => stage.classList.contains('studying');
  const text = (el, s) => { if (el.textContent !== s) el.textContent = s; };
  let vorher, tab = false, bild = 0, nativ = false, anfrage = 0, rasterId;
  const symbol = (id,name) => $(id).querySelector('use').setAttribute('href', '#' + name);
  const hinweis = (el, label) => { el.title = label; el.setAttribute('aria-label',label); };

  // Der aktuelle Takt wandert mit der Lektion mit. Nur beim Taktwechsel neu setzen.
  function takt(dr, unterricht) {
    const quelle = dr ? $('drGrid') : unterricht && !$('teachBar').hidden ? $('teachBar') : $('score');
    const zeile = dr ? quelle : (quelle.querySelector('.cell.on')?.parentElement || quelle.querySelector('.bar'));
    if (!zeile) { raster.replaceChildren(); rasterId = null; return; }
    const zellen = [...zeile.children];
    const muster = zellen.map(c => (dr ? c.dataset.sound : c.dataset.note) || '.').join('');
    const istTab = /[0-6EAD]/.test(muster);
    text(noten, istTab ? 'Tabs' : 'Takt');
    if (!tab) return;
    if (rasterId !== muster) {
      rasterId = muster;
      raster.classList.toggle('mitBund',istTab);
      const reihe = [];
      if (istTab) {
        const saiten = document.createElement('div');
        saiten.innerHTML = '<small></small><b></b>' + [...'eHGDAE'].map(s => '<i>' + s + '</i>').join('');
        reihe.push(saiten);
      }
      zellen.forEach((c,i) => {
        const k = muster[i], sp = Stuecke.spalte(k);
        const feld = document.createElement('div');
        feld.dataset.ton = k;
        feld.innerHTML = '<small></small><b></b>' + (istTab ? [...sp.tab].map(n => n === ' ' ? '<i></i>' : '<i><em>' + n + '</em></i>').join('') : '');
        feld.firstChild.textContent = dr ? i+1 : c.querySelector('span').textContent;
        feld.children[1].textContent = dr ? c.querySelector('span').textContent : sp.zeichen || (k === '.' ? '·' : '');
        reihe.push(feld);
      });
      raster.replaceChildren(...reihe);
    }
    zellen.forEach((c,i) => raster.children[i+Number(istTab)].classList.toggle('an',c.classList.contains(dr ? 'active' : 'on')));
  }

  function abgleichen() {
    if (!offen()) return;
    const dr = drums(), lupe = detail(), lehrt = stage.classList.contains('teaching');
    const aktion = document.body.dataset.lehrer;
    const wechsel = aktion==='wechsel';
    const istStopp = wechsel ? $('listen').querySelector('use').getAttribute('href') === '#stop'
      : dr ? $('drGo').querySelector('use').getAttribute('href') === '#stop'
      : lupe ? $('detailReplay').querySelector('use').getAttribute('href') === '#stop' : !!aktion;
    const status = lupe ? 'Zeitlupe · ¼×' : dr ? $('drTurn').textContent : lehrt ? $('phase').textContent :
      $('nah').hidden ? 'Foto · 3D nicht verfügbar' : $('status').textContent;
    text($('grossTitel'),lupe ? $('detailName').textContent : dr ? $('drStep').selectedOptions[0]?.text || 'Drumming' : $('title').textContent);
    text($('grossStand'),status);
    symbol('grossPlay',istStopp ? 'stop' : 'play');
    hinweis($('grossPlay'),dr ? $('drGo').querySelector('span').textContent :
      istStopp ? 'Stoppen' : lupe ? 'Vierteltempo abspielen' : 'Mitspielen');
    $('grossPlay').disabled = dr && $('drGo').disabled;
    $('grossTeach').hidden = dr || lehrt || lupe;
    $('grossTeach').disabled = $('teach').disabled;
    $('grossTempo').hidden = lehrt || lupe || wechsel;
    $('grossPause').hidden = $('grossWieder').hidden = !lehrt;
    $('grossPause').disabled = $('pausePart').disabled;
    text($('grossPause'),$('pausePart').textContent);
    $('grossWeiter').hidden = lupe || !(lehrt || dr);
    $('grossWeiter').disabled = $(dr ? 'drNext' : 'nextPart').disabled;
    for (const id of ['grossVor','grossKontakt','grossLos']) $(id).hidden = !lupe;
    text($('grossBpm'),dr ? $('drBpm').textContent : $('tempo').textContent.replace('BPM',' BPM'));
    $('grossMinus').disabled = $(dr ? 'drDown' : 'minus').disabled;
    $('grossPlus').disabled = $(dr ? 'drUp' : 'plus').disabled;
    noten.hidden = lupe;
    raster.hidden = !tab || lupe;
    if (!lupe) takt(dr,lehrt);
    photo.classList.toggle('grossFoto',$('nah').hidden);
  }
  function planen() {
    if (!bild && offen()) bild = requestAnimationFrame(() => { bild = 0; abgleichen(); });
  }
  const beobachter = new MutationObserver(planen);
  const groesse = new ResizeObserver(() => { if (offen() && !$('nah').hidden) Handbild.wake(); });
  function freiSchalten(ja) {
    photo.classList.toggle('ohnePult',ja);
    frei.setAttribute('aria-pressed',ja);
    hinweis(frei,ja ? 'Bedienung einblenden' : 'Bedienung ausblenden');
  }
  function taste(e) {
    if (!offen() || document.querySelector('dialog[open]')) return;
    if (e.key === 'Escape') { e.preventDefault(); schliessen(); }
  }
  function schliessen() {
    if (!offen()) return;
    ++anfrage;
    beobachter.disconnect(); groesse.disconnect();
    cancelAnimationFrame(bild); bild = 0;
    document.removeEventListener('keydown',taste);
    if (nativ && document.fullscreenElement === document.documentElement) document.exitFullscreen().catch(() => {});
    nativ = false;
    photo.classList.remove('grossBild','grossFoto','ohnePult');
    document.documentElement.classList.remove('lehrerOffen');
    start.setAttribute('aria-pressed','false');
    icon.setAttribute('d',erweitern);
    hinweis(start,'Lehrer im Vollbild');
    fremd.splice(0).forEach(el => { el.inert = false; });
    if (!$('nah').hidden) Handbild.wake();
    if (!document.querySelector('dialog[open]')) {
      (vorher.fokus?.isConnected ? vorher.fokus : start).focus({preventScroll:true});
      window.scrollTo({top:vorher.y,behavior:'instant'});
    }
  }
  function oeffnen(mitGeste) {
    if (offen() || document.querySelector('dialog[open]')) return;
    vorher = {fokus:document.activeElement,y:window.scrollY};
    // Auch Safari ohne Element-Vollbild erhält die ganze sichtbare Fläche.
    const id = ++anfrage;
    if (mitGeste && document.fullscreenEnabled && !document.fullscreenElement) {
      // Browser können Vollbild schon beim Aufruf oder erst asynchron ablehnen.
      (async () => {
        await document.documentElement.requestFullscreen({navigationUI:'hide'});
        if (id === anfrage) nativ = true;
        else if (!offen() && document.fullscreenElement === document.documentElement) document.exitFullscreen().catch(() => {});
      })().catch(() => {});
    }
    for (let knoten = photo; knoten !== document.body; knoten = knoten.parentElement) {
      for (const el of knoten.parentElement.children) {
        if (el !== knoten && el instanceof HTMLElement && !el.inert && !el.matches('script,style,dialog')) {
          el.inert = true; fremd.push(el);
        }
      }
    }
    document.documentElement.classList.add('lehrerOffen');
    photo.classList.add('grossBild');
    freiSchalten(false);
    start.setAttribute('aria-pressed','true');
    icon.setAttribute('d','M4 9h5V4m6 0v5h5M4 15h5v5m6 0v-5h5');
    hinweis(start,'Vollbild verlassen');
    start.focus({preventScroll:true});
    document.addEventListener('keydown',taste);
    noten.setAttribute('aria-pressed',tab);
    abgleichen();
    Handbild.gross();
    abgleichen();
    for (const ziel of ['score','status','title','lessonBox','tempo','drGrid','drGo','drBpm','drTurn','drStep','detailName','detailReplay','teach','listen']) {
      beobachter.observe($(ziel),{subtree:true,childList:true,attributes:true,attributeFilter:['class','hidden','disabled','href','aria-pressed']});
    }
    beobachter.observe(stage,{attributes:true,attributeFilter:['class']});
    beobachter.observe($('nah'),{attributes:true,attributeFilter:['hidden']});
    groesse.observe($('nah'));
  }
  start.onclick = () => offen() ? schliessen() : oeffnen(true);
  frei.onclick = () => freiSchalten(!photo.classList.contains('ohnePult'));
  noten.onclick = () => { tab = !tab; noten.setAttribute('aria-pressed',tab); abgleichen(); };
  $('grossPlay').onclick = () => {
    if (drums()) return $('drGo').click();
    if (detail()) return $('detailReplay').click();
    if (!document.body.dataset.lehrer && stage.classList.contains('testing')) document.querySelector('[data-mode="demo"]').click();
    $('listen').click();
  };
  $('grossWeiter').onclick = () => $(drums() ? 'drNext' : 'nextPart').click();
  $('grossMinus').onclick = () => $(drums() ? 'drDown' : 'minus').click();
  $('grossBpm').onclick = () => $(drums() ? 'drBpm' : 'tempo').click();
  $('grossPlus').onclick = () => $(drums() ? 'drUp' : 'plus').click();
  for (const b of $('grossPult').querySelectorAll('[data-aktion]')) b.onclick = () => $(b.dataset.aktion).click();
  document.addEventListener('fullscreenchange',() => { if (nativ && !document.fullscreenElement) schliessen(); });
  window.addEventListener('pagehide',schliessen);
  const params = new URL(location.href).searchParams;
  if (params.get('vollbild') === '1') window.addEventListener('load',() => {
    if (!params.has('live') && !params.has('stueck') && !params.has('akkord')) oeffnen(false);
  },{once:true});
})();
