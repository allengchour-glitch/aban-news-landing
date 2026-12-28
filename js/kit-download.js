// Der Dateikopf kann beim Freischalten noch stimmen, der Abruf später scheitern.
// Den vom Server freigegebenen Link erst beim Klick laden, genau einmal.
function kitDownload(link, erneut, ladetext, dateifehler) {
  'use strict';
  // Ältere Browser behalten ihren nativen Download.
  if (!('download' in link) || typeof URL === 'undefined' ||
      typeof URL.createObjectURL !== 'function' || typeof URL.revokeObjectURL !== 'function' ||
      typeof Blob !== 'function' || typeof Response === 'undefined' ||
      typeof Response.prototype.arrayBuffer !== 'function') return;

  const pfad = link.getAttribute('href');
  const beschriftung = link.textContent;
  let lokal;

  // Unser Paketbau schreibt nichtleere ZIPs ohne Archivkommentar. Anfang,
  // Verzeichnis und Ende prüfen, ohne auf dem Gerät Dateien zu entpacken.
  function istPaket(daten) {
    const ende = daten.byteLength - 22;
    if (ende < 30 + 46) return false;
    const sicht = new DataView(daten);
    const start = sicht.getUint32(ende + 16, true);
    const laenge = sicht.getUint32(ende + 12, true);
    return sicht.getUint32(0) === 0x504b0304 &&
      sicht.getUint32(ende) === 0x504b0506 &&
      sicht.getUint16(ende + 20, true) === 0 &&
      sicht.getUint16(ende + 10, true) > 0 &&
      start >= 30 && laenge >= 46 && start + laenge === ende &&
      sicht.getUint32(start) === 0x504b0102;
  }

  link.addEventListener('click', async function (event) {
    // Ein zweiter Klick kann die lokale Datei auch dann direkt speichern,
    // wenn der Browser den programmatischen Klick nicht zulässt.
    if (lokal) return;
    event.preventDefault();
    if (erneut.disabled) return;
    erneut.disabled = true;
    link.setAttribute('aria-disabled', 'true');
    link.textContent = ladetext;
    const controller = typeof AbortController === 'function' ? new AbortController() : null;
    let timer;
    try {
      const frist = new Promise((_, reject) => {
        timer = setTimeout(() => {
          reject(new Error('Zeitgrenze'));
          if (controller) controller.abort();
        }, 60000);
      });
      const optionen = {
        mode: 'same-origin', redirect: 'error', credentials: 'omit',
        cache: 'no-store', referrerPolicy: 'no-referrer'
      };
      if (controller) optionen.signal = controller.signal;
      const antwort = await Promise.race([fetch(pfad, optionen), frist]);
      const typ = (antwort.headers.get('Content-Type') || '').split(';')[0].trim().toLowerCase();
      if (antwort.status !== 200 ||
          !['application/zip', 'application/x-zip-compressed', 'application/octet-stream'].includes(typ)) {
        throw new Error('Kein ZIP-Abruf');
      }
      const daten = await Promise.race([antwort.arrayBuffer(), frist]);
      if (!istPaket(daten)) throw new Error('Unvollständiges Paket');
      lokal = URL.createObjectURL(new Blob([daten], {type: 'application/zip'}));
      link.href = lokal;
      setTimeout(() => {
        link.href = pfad;
        URL.revokeObjectURL(lokal);
        lokal = null;
      }, 60000);
      link.click();
    } catch {
      dateifehler();
    } finally {
      clearTimeout(timer);
      erneut.disabled = false;
      link.removeAttribute('aria-disabled');
      link.textContent = beschriftung;
    }
  });
}
