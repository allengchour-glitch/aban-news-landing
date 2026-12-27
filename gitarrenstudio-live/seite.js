(() => {
  'use strict';
  const storageKey='beatstudio.tablatur.v1';
  let data={};
  try {
    const parsed=JSON.parse(localStorage.getItem(storageKey));
    if(parsed && typeof parsed==='object'&&!Array.isArray(parsed))data=parsed;
  } catch {}
  let player;
  function mount() {
    player=mountBeatSongs(document.getElementById('songs'), data, () => {
      try { localStorage.setItem(storageKey,JSON.stringify(Object.fromEntries(Object.entries(data).slice(-50)))); }
      catch { document.getElementById('bsSaved').textContent='Dein Fortschritt bleibt nur bis zum Schließen dieser Seite erhalten.'; }
    },{view:location.hash==='#heute'?'home':'songs'});
  }
  mount();
  addEventListener('pagehide',()=>player.close());
  addEventListener('pageshow',event=>{if(event.persisted)mount();});
})();