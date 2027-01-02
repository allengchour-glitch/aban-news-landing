// Für Spiele mit eigenem Tonschalter und bisher ausschliesslich Geräuschen.
export function spielMusik(url, aktiv) {
  if (window.parent !== window && !new URLSearchParams(location.search).has('duo') || typeof Audio === 'undefined') return;
  const lied = new Audio();
  lied.preload = 'none';
  lied.loop = true;
  lied.volume = window.parent === window ? 0.17 : 0.065;
  let bereit = false, gesperrt = false, ladend = false;
  function sync() {
    if (!bereit || document.hidden || !aktiv()) {
      if (!lied.paused) lied.pause();
      return;
    }
    if (gesperrt || ladend || !lied.paused) return;
    if (!lied.src) lied.src = url;
    ladend = true;
    lied.play().catch(e => { gesperrt = e.name !== 'AbortError'; })
      .finally(() => { ladend = false; });
  }
  function start() {
    bereit = true;
    gesperrt = false;
    sync();
  }
  window.addEventListener('click', start);
  window.addEventListener('keydown', start);
  window.addEventListener('pointerup', start);
  document.addEventListener('visibilitychange', sync);
  window.addEventListener('pagehide', () => lied.pause());
  window.addEventListener('pageshow', sync);
  // Online-Runden können auch ohne lokalen Tastendruck beginnen oder enden.
  setInterval(sync, 350);
}
