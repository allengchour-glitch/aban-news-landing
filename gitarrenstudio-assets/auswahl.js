/* Hörproben im Musikregal. Fortschritt, Suche und Favoriten gehören weiter
   zur Stückauswahl. Die Reihenfolge der Unterrichtsdaten bleibt unverändert. */
window.Auswahl = (() => {
  'use strict';
  const empfehlung = ['blauestunde','salzluft','asphalt','mondbucht','stromschnellen','rauch','feuerfalter','tintenblau',
    'holzsaiten','nachtfahrt','insel','segelflug','lichtermeer','pflaesterli','hinterhof','prisma',
    'kupferregen','garage','weidenweg','achtkanten','ufer','funkenflug','limone','bahnsteig'];
  function sortieren(stuecke) {
    const rang = new Map(empfehlung.map((id,i)=>[id,i]));
    return [...stuecke].sort((a,b)=>(rang.get(a.id)??99)-(rang.get(b.id)??99));
  }

  let aktiv;
  function beenden() {
    const alt = aktiv;
    if (!alt) return;
    aktiv = null;
    clearTimeout(alt.timer);
    alt.abbruch.abort();
    alt.stop?.();
    alt.knopf.setAttribute('aria-pressed','false');
    alt.knopf.setAttribute('aria-label',alt.knopf.title);
    alt.reihe.classList.remove('awSpielt');
    alt.status.textContent = '';
  }

  async function anhoeren(song,knopf,status) {
    const wieder = aktiv?.knopf === knopf;
    beenden();
    if (wieder) return;
    const reihe = knopf.closest('.maLied');
    const abbruch = new AbortController();
    const probe = {knopf,reihe,status,abbruch};
    aktiv = probe;
    const onDone = () => { if (aktiv === probe) beenden(); };
    knopf.setAttribute('aria-pressed','true');
    knopf.setAttribute('aria-label',song.titel+' · Hörprobe stoppen');
    status.textContent = song.titel+' lädt …';
    try {
      let dauer = 15;
      probe.timer = setTimeout(onDone,30000);
      if (window.Konzertspuren?.vorschau && (song.konzert || Konzertspuren.hat?.(song))) {
        const spiel = await Konzertspuren.vorschau(song,{onDone,signal:abbruch.signal});
        if (aktiv !== probe) { spiel?.stop?.(); return; }
        probe.stop = () => spiel?.stop?.();
        if (Number.isFinite(spiel?.dauer) && spiel.dauer > 0) dauer = spiel.dauer;
      } else {
        // Ganze Takte, ohne Einzählen. Für Stücke mit langem Intro gleich
        // die erste Strophe wählen. Die Einteilung stammt aus dem Spieler.
        const takte = Stuecke.ablauf(song);
        const strophe = takte.findIndex(t=>/strophe|refrain/i.test(song.teile[t.teil].name));
        const von = Math.max(0,strophe);
        const auszug = takte.slice(von,von+Math.min(4,Math.floor(dauer*song.bpm/240)));
        const pattern = auszug.map(t=>t.muster).join('');
        dauer = auszug.length*240/song.bpm;
        probe.stop = () => Sound.stop();
        const ok = await Sound.start({pattern,bpm:song.bpm,steps:song.steps||8,
          backing:!!song.begleitung,onDone});
        if (aktiv !== probe) return;
        if (!ok) { onDone(); return; }
      }
      clearTimeout(probe.timer);
      probe.timer = setTimeout(onDone,dauer*1000+100);
      reihe.style.setProperty('--zeit',dauer+'s');
      reihe.classList.add('awSpielt');
      status.textContent = 'Hörprobe · '+song.titel;
    } catch (_) {
      if (aktiv !== probe) return;
      beenden();
      status.textContent = 'Hörprobe gerade nicht verfügbar';
    }
  }

  let aufraeumen;
  function einrichten(box,katalog) {
    aufraeumen?.();
    const dialog = box.closest('dialog');
    document.getElementById('stueckKopf').textContent = 'Stücke';
    document.getElementById('stueckArt').textContent = 'Hörprobe links · Titel öffnet Tabs';
    const liste = box.querySelector('.maLieder');
    const info = box.querySelector('.maStatus');
    const status = document.createElement('span');
    status.className = 'awStatus';
    status.setAttribute('role','status');
    info.firstElementChild.after(status);
    const laden = box.querySelector('.maLaden');
    laden.querySelector('strong').textContent = 'Link oder Datei';
    laden.title = 'Songlink, Datei oder eigene Melodie';
    laden.setAttribute('aria-label',laden.title);
    const songs = new Map(katalog.map(s=>[s.id,s]));
    for (const [nr,reihe] of [...liste.querySelectorAll('.maLied')].entries()) {
      const titel = reihe.querySelector('[data-stueck]');
      const s = songs.get(titel.dataset.stueck);
      const knopf = document.createElement('button');
      knopf.className = 'awProbe';
      knopf.type = 'button';
      knopf.dataset.probe = s.id;
      knopf.title = s.titel+' · Hörprobe';
      knopf.setAttribute('aria-label',knopf.title);
      knopf.setAttribute('aria-pressed','false');
      knopf.innerHTML = '<svg aria-hidden="true"><use href="#play"/></svg><svg aria-hidden="true"><use href="#stop"/></svg>';
      knopf.onclick = () => anhoeren(s,knopf,status);
      titel.querySelector('.maCover')?.remove();
      reihe.prepend(knopf);
      if (nr < 3) reihe.dataset.tipp = nr;
    }
    // Auch bei Escape, Navigation per Code und während des Ladens abbrechen.
    const leben = new AbortController();
    const signal = leben.signal;
    const schauen = new MutationObserver(()=>{
      if (box.hidden || !dialog.open) aufraeumen();
      else if (aktiv?.reihe.hidden) beenden();
    });
    schauen.observe(box,{attributes:true,subtree:true,attributeFilter:['hidden']});
    schauen.observe(dialog,{attributes:true,attributeFilter:['open']});
    aufraeumen = () => {
      schauen.disconnect();
      leben.abort();
      beenden();
    };
    dialog.addEventListener('click',e=>{
      if (e.target.closest('[data-stueck],.maLaden,.dismiss,#stLiveTabs')) beenden();
    },{capture:true,signal});
    dialog.addEventListener('cancel',beenden,{signal});
    window.addEventListener('pagehide',beenden,{signal});
    document.addEventListener('visibilitychange',()=>{ if(document.hidden)beenden(); },{signal});
  }
  return Object.freeze({sortieren,einrichten});
})();
