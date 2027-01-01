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

  // ZIP speichert die CRC32 der unkomprimierten Bytes je Eintrag.
  const tabelle = new Uint32Array(256);
  for (let i = 0; i < tabelle.length; i++) {
    let wert = i;
    for (let bit = 0; bit < 8; bit++) wert = (wert >>> 1) ^ ((wert & 1) ? 0xedb88320 : 0);
    tabelle[i] = wert;
  }
  // Fehler brechen die Prüfung ab. Der Rückgabewert unterscheidet leere
  // Einträge von Inhalt, ohne die entpackte Datei nochmals zu lesen.
  async function pruefeInhalt(block, methode, groesse, soll, frist) {
    let crc = 0xffffffff;
    let gelesen = 0;
    let belegt = false;
    function pruefe(bytes) {
      gelesen += bytes.length;
      if (gelesen > groesse) throw new Error('ZIP-Eintrag zu gross');
      for (let i = 0; i < bytes.length; i++) {
        const b = bytes[i];
        // Wie bytes.strip() im Paketbau reinen ASCII-Leerraum ausnehmen.
        if (b !== 32 && (b < 9 || b > 13)) belegt = true;
        crc = (crc >>> 8) ^ tabelle[(crc ^ b) & 255];
      }
    }
    if (methode === 0) {
      pruefe(block);
    } else {
      if (methode !== 8 || !block.length) throw new Error('ZIP-Kompression nicht lesbar');
      // Ältere Browser prüfen weiterhin die Struktur. Fehler beim Lesen
      // eines unterstützten Deflate-Stroms müssen den Download stoppen.
      if (typeof DecompressionStream !== 'function' || typeof Blob.prototype.stream !== 'function') return groesse > 0;
      let deflate;
      try {
        deflate = new DecompressionStream('deflate-raw');
      } catch (fehler) {
        if (fehler.name === 'TypeError' || fehler.name === 'NotSupportedError') return groesse > 0;
        throw fehler;
      }
      const leser = new Blob([block]).stream().pipeThrough(deflate).getReader();
      try {
        for (;;) {
          const teil = await Promise.race([leser.read(), frist]);
          if (teil.done) break;
          pruefe(teil.value);
        }
      } finally {
        leser.cancel().catch(() => {});
      }
    }
    if (gelesen !== groesse || (~crc >>> 0) !== soll) throw new Error('ZIP-Eintrag beschädigt');
    return belegt;
  }

  // Unser Paketbau schreibt Grösse und CRC direkt in die lokalen Köpfe.
  // Das Verzeichnis folgt in derselben Reihenfolge, ohne Archivkommentar.
  async function istPaket(daten, frist) {
    const ende = daten.byteLength - 22;
    if (ende < 30 + 46) return false;
    const sicht = new DataView(daten);
    const u16 = pos => sicht.getUint16(pos, true);
    const u32 = pos => sicht.getUint32(pos, true);
    const start = u32(ende + 16);
    const anzahl = u16(ende + 10);
    if (u32(ende) !== 0x06054b50 || u16(ende + 20) || u32(ende + 4) ||
        !anzahl || u16(ende + 8) !== anzahl || start + u32(ende + 12) !== ende) return false;

    let lokalStart = 0;
    let pos = start;
    let gesamt = 0;
    let produktdatei = false;
    for (let i = 0; i < anzahl; i++) {
      if (pos + 46 > ende || u32(pos) !== 0x02014b50 || u32(pos + 42) !== lokalStart ||
          lokalStart + 30 > start || u32(lokalStart) !== 0x04034b50) return false;
      const methode = u16(pos + 10);
      const crc = u32(pos + 16);
      const gepackt = u32(pos + 20);
      const groesse = u32(pos + 24);
      const namenslaenge = u16(pos + 28);
      const inhalt = lokalStart + 30 + namenslaenge + u16(lokalStart + 28);
      gesamt += groesse;
      // Wie beim Paketbau nur das UTF-8-Flag zulassen und die Ausgabe begrenzen.
      if (gesamt > 64 * 1024 * 1024 || inhalt + gepackt > start ||
          (u16(pos + 8) & ~0x800) || u16(pos + 8) !== u16(lokalStart + 6) ||
          methode !== u16(lokalStart + 8) || crc !== u32(lokalStart + 14) ||
          gepackt !== u32(lokalStart + 18) || groesse !== u32(lokalStart + 22) ||
          !namenslaenge || namenslaenge !== u16(lokalStart + 26) || pos + 46 + namenslaenge > ende) return false;
      // Nur der letzte Pfadteil zählt. Die Begleitdateien im Paketbau
      // haben ASCII-Namen, auch in Unterordnern eines Sammelpakets.
      let name = '';
      for (let n = 0; n < namenslaenge; n++) {
        const zeichen = sicht.getUint8(pos + 46 + n);
        if (sicht.getUint8(lokalStart + 30 + n) !== zeichen) return false;
        name = zeichen === 47 ? '' : name + String.fromCharCode(zeichen);
      }
      const block = new Uint8Array(daten, inhalt, gepackt);
      const belegt = await pruefeInhalt(block, methode, groesse, crc, frist);
      if (belegt && name && !/^(liesmich\.txt|anleitung\.md|checkliste\.md|readme\.md)$/i.test(name)) {
        produktdatei = true;
      }
      lokalStart = inhalt + gepackt;
      pos += 46 + namenslaenge + u16(pos + 30) + u16(pos + 32);
    }
    return produktdatei && pos === ende && lokalStart === start;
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
    let timer;
    try {
      const controller = typeof AbortController === 'function' ? new AbortController() : null;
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
      if (!await istPaket(daten, frist)) throw new Error('Unvollständiges Paket');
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
