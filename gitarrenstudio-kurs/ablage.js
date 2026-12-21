/* Eine optionale Kopie in diesem Browser. Erst nach erfolgreicher Analyse
   und einem eigenen Klick wird die Datei in IndexedDB geschrieben. */
window.SongAblage = options => {
  'use strict';
  const {open, clear, position} = options;
  const marker = 'aban.gitarrenstudio.ausschnitt';
  let key = '';
  // Ein neuer Schlüssel verhindert, dass eine andere Aufnahme die letzte Stelle erbt.
  function readPosition() {
    try {
      const point = JSON.parse(localStorage.getItem(marker));
      if (key && point?.key === key) return point;
    } catch (_) {}
  }
  function update() {
    if (!key || !current || current !== saved) return;
    try { localStorage.setItem(marker, JSON.stringify({key, ...position()})) }
    catch (_) { note.textContent = 'Die Aufnahme ist bereit. Die Übungsstelle lässt sich hier nicht speichern.' }
  }
  const $ = id => document.getElementById(id);
  const save = $('rememberSong'), remove = $('forgetSong'), use = $('useSong');
  const note = $('songStorageNote');
  let saved = null, current = null, busy = false, read = false, version = 0;

  function transaction(mode, action) {
    return new Promise((resolve, reject) => {
      const request = indexedDB.open('aban.gitarrenstudio.song', 1);
      request.onupgradeneeded = () => request.result.createObjectStore('songs');
      request.onerror = () => reject(request.error);
      request.onsuccess = () => {
        const db = request.result;
        try {
          const tx = db.transaction('songs', mode);
          const result = action(tx.objectStore('songs'));
          tx.oncomplete = () => resolve(result.result);
          tx.onabort = () => reject(tx.error);
        } catch (error) { reject(error) }
        finally { db.close() }
      };
    });
  }

  function render() {
    const same = saved && current === saved;
    $('songStorage').hidden = !saved && !current && !note.textContent;
    $('savedSong').hidden = !saved;
    $('savedName').textContent = saved ? saved.name : '';
    save.hidden = !current || !!same || !read;
    save.textContent = saved ? 'Kopie durch diese Datei ersetzen' : 'Auf diesem Gerät merken';
    use.hidden = !!same;
    save.disabled = remove.disabled = use.disabled = busy;
  }

  async function restore() {
    if (busy || current) return;
    const entry = ++version;
    busy = true;
    try {
      const data = await transaction('readonly', store => store.get('song'));
      saved = data?.file;
      key = data?.key || '';
      read = true;
      note.textContent = '';
      // Zwischenzeitlich gewählte Dateien und andere Übungsarten haben Vorrang.
      if (saved && version === entry) await open(saved, readPosition());
    } catch (_) {
      read = false;
      note.textContent = 'Lokaler Speicher nicht verfügbar. Du kannst trotzdem mit einer Datei üben.';
    } finally { busy = false; render() }
  }

  async function write(file) {
    if (busy || !read) return;
    busy = true;
    note.textContent = file ? 'Kopie wird gespeichert …' : 'Kopie wird gelöscht …';
    render();
    try {
      const next = file ? Date.now().toString(36) + Math.random().toString(36).slice(2) : '';
      await transaction('readwrite', store => file ? store.put({file, key:next}, 'song') : store.delete('song'));
      key = next;
      if (!file) try { localStorage.removeItem(marker) } catch (_) {}
      if (!file && current === saved) clear();
      saved = file;
      note.textContent = file ? 'Dein Song öffnet sich künftig an deiner letzten Übungsstelle.' : 'Lokale Kopie gelöscht. Deine Originaldatei bleibt erhalten.';
      update();
    } catch (error) {
      note.textContent = !file ? 'Löschen fehlgeschlagen. Versuche es erneut.' :
        error?.name === 'QuotaExceededError' ? 'Zu wenig Speicherplatz. Wähle einen kürzeren Ausschnitt.' :
          'Speichern fehlgeschlagen. Du kannst weiterüben.';
    } finally { busy = false; render() }
  }

  save.onclick = () => { if (current) write(current) };
  remove.onclick = () => write(null);
  use.onclick = async () => {
    if (!saved || busy) return;
    busy = true;
    try { await open(saved, readPosition()) }
    finally { busy = false; render() }
  };
  return {
    restore, update,
    select(file) {
      version++;
      current = file;
      if (!busy && read) note.textContent = '';
      render();
    }
  };
};
