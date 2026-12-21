/* Kopien erst auf Wunsch anlegen. Eine neue Übestelle schreibt nur die
   kleinen Einstellungen. Die Audiodatei bleibt in einem eigenen Speicher. */
window.Songregal = (() => {
  'use strict';
  const mb = 1000000, grenze = 200 * mb, anzahl = 12;
  let laden, speichern, regal, titel, listeBox, status;
  let auswahl = null, eintraege = [], beschaeftigt = false, aufruf = 0, wechsel = 0;

  function zugriff(modus, aktion) {
    return new Promise((resolve, reject) => {
      const anfrage = indexedDB.open('aban.gitarrenstudio.regal', 1);
      anfrage.onupgradeneeded = () => {
        anfrage.result.createObjectStore('songs', {keyPath:'id', autoIncrement:true});
        anfrage.result.createObjectStore('dateien');
      };
      anfrage.onerror = () => reject(anfrage.error);
      let blockiert = false;
      anfrage.onblocked = () => { blockiert = true; reject(new Error('Speicher belegt')); };
      anfrage.onsuccess = () => {
        const db = anfrage.result;
        if (blockiert) { db.close(); return; }
        try {
          const tx = db.transaction(['songs','dateien'], modus);
          let wert;
          tx.oncomplete = () => resolve(wert);
          tx.onabort = () => reject(tx.error);
          aktion(tx.objectStore('songs'), tx.objectStore('dateien'), x => { wert = x; });
        } catch (e) { reject(e); }
        finally { db.close(); }
      };
    });
  }

  const melden = text => { status.textContent = text; };
  const menge = n => n < mb/10 ? '< 0.1 MB' : (n/mb).toLocaleString('de-CH',{maximumFractionDigits:1}) + ' MB';
  const summe = rows => rows.reduce((n, r) => n + r.bytes, 0);

  function knoepfe() {
    speichern.hidden = !auswahl || !!auswahl.id;
    speichern.disabled = beschaeftigt;
    for (const b of listeBox.querySelectorAll('button')) b.disabled = beschaeftigt;
  }
  function anzeigen() {
    listeBox.replaceChildren();
    regal.hidden = !eintraege.length;
    titel.textContent = 'Meine Songs · ' + eintraege.length + ' / ' + anzahl;
    for (const r of eintraege) {
      const zeile = document.createElement('div');
      zeile.innerHTML = '<button type="button"><bdi></bdi><small></small></button><button type="button">Löschen</button>';
      const [start, entfernen] = zeile.children;
      start.querySelector('bdi').textContent = r.name;
      start.title = r.name;
      const aktiv = auswahl?.id === r.id;
      start.querySelector('small').textContent = (aktiv ? 'Geöffnet' : 'Weiterüben') + ' · ' + menge(r.bytes);
      start.setAttribute('aria-label', r.name + ' öffnen');
      start.onclick = () => oeffnen(r);
      entfernen.setAttribute('aria-label', 'Kopie von ' + r.name + ' löschen');
      entfernen.onclick = () => loeschen(r);
      listeBox.append(zeile);
    }
    knoepfe();
  }
  async function liste() {
    const nr = ++aufruf;
    try {
      const rows = await zugriff('readonly', (songs, _, fertig) => {
        const alle = songs.getAll();
        alle.onsuccess = () => fertig(alle.result);
      });
      if (nr !== aufruf) return;
      eintraege = rows.reverse();
      if (auswahl?.id && !rows.some(r => r.id === auswahl.id)) auswahl.id = null;
      anzeigen();
    } catch (_) {
      if (nr === aufruf) melden('Lokaler Speicher nicht verfügbar. Du kannst trotzdem eine Datei öffnen.');
    }
  }

  // Auch bei mehreren schnellen Änderungen nur die letzte Position nachschreiben.
  async function aktualisieren(song) {
    if (!song.id || song.schreibt) return;
    song.schreibt = true;
    try {
      let punkt;
      do {
        await zugriff('readwrite', songs => {
          const q = songs.get(song.id);
          q.onsuccess = () => {
            punkt = song.punkt;
            if (q.result) songs.put({...q.result, punkt});
          };
        });
      } while (punkt !== song.punkt);
    } catch (_) {
      if (song === auswahl) melden('Deine Übestelle konnte nicht gespeichert werden.');
    } finally { song.schreibt = false; }
  }
  function merken(punkt) {
    if (!auswahl) return;
    auswahl.punkt = punkt;
    return aktualisieren(auswahl);
  }
  function zeigen(file, id = null) {
    ++wechsel;
    auswahl = file ? {file, id, punkt:null} : null;
    regal.open = !file;
    melden('');
    anzeigen();
  }

  async function bearbeiten(aktion, fehler) {
    if (beschaeftigt) return;
    beschaeftigt = true;
    knoepfe();
    try { await aktion(); }
    catch (_) { melden(fehler); }
    finally { beschaeftigt = false; knoepfe(); }
  }
  function sichern() {
    const song = auswahl;
    if (!song || song.id) return;
    bearbeiten(async () => {
      melden('Kopie wird gespeichert …');
      const {file, punkt} = song;
      // Beide Grenzen in derselben Transaktion wie die Kopie prüfen.
      const id = await zugriff('readwrite', (songs, dateien, fertig) => {
        const alle = songs.getAll();
        alle.onsuccess = () => {
          if (alle.result.length >= anzahl || summe(alle.result) + file.size > grenze) return;
          const neu = songs.add({name:file.name, bytes:file.size, punkt});
          neu.onsuccess = () => {
            dateien.add(file, neu.result);
            fertig(neu.result);
          };
        };
      });
      if (id) {
        song.id = id;
        if (punkt !== song.punkt) aktualisieren(song);
      }
      if (song === auswahl) melden(id ? 'Kopie gespeichert. Deine Übestelle wird automatisch aktualisiert.' :
        'Maximal ' + anzahl + ' Songs mit zusammen ' + grenze/mb + ' MB. Lösche zuerst eine Kopie.');
      await liste();
    }, 'Speichern fehlgeschlagen. Prüfe den freien Speicher im Browser.');
  }
  function oeffnen(r) {
    const vor = wechsel;
    bearbeiten(async () => {
      const kopie = await zugriff('readonly', (songs, dateien, fertig) => {
        const daten = songs.get(r.id), ton = dateien.get(r.id);
        ton.onsuccess = () => { if (daten.result && ton.result) fertig({file:ton.result, punkt:daten.result.punkt}); };
      });
      if (vor !== wechsel) return;
      if (!kopie) { melden('Kopie nicht mehr vorhanden.'); await liste(); return; }
      await laden(kopie.file, kopie.punkt, r.id);
    }, 'Kopie konnte nicht geöffnet werden. Wähle die Datei erneut.');
  }
  function loeschen(r) {
    if (!confirm('Kopie von „' + r.name + '“ und Übestelle aus diesem Browser löschen? Deine Originaldatei bleibt erhalten.')) return;
    bearbeiten(async () => {
      await zugriff('readwrite', (songs, dateien) => {
        songs.delete(r.id);
        dateien.delete(r.id);
      });
      if (auswahl?.id === r.id) auswahl.id = null;
      melden('Kopie gelöscht.');
      await liste();
    }, 'Löschen fehlgeschlagen. Versuche es noch einmal.');
  }
  function init(box, optionen) {
    laden = optionen.oeffnen;
    box.innerHTML = '<button type="button" hidden><svg aria-hidden="true"><use href="#ablage"/></svg>Kopie auf diesem Gerät speichern</button>' +
      '<div role="status"></div><details open hidden><summary></summary><div></div></details>';
    [speichern, status, regal] = box.children;
    [titel, listeBox] = regal.children;
    speichern.onclick = sichern;
  }
  return Object.freeze({init, zeigen, merken, liste});
})();
