/* Der Kurs behält die Kontrolle über Wiedergabe, Dialoge und Unterricht. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const dialog = $('downloads'), player = dialog.querySelector('video');
  function unterbrechen() {
    if ($('listen').querySelector('use')?.getAttribute('href') === '#stop') $('listen').click();
    if ($('fragDaniel')?.open) $('fragDaniel').close();
    $('mehr').open = false;
  }
  $('direktStuecke').onclick = () => { unterbrechen(); $('stueckOeffnen').click() };
  $('direktDaniel').onclick = () => { unterbrechen(); $('fragDanielOeffnen')?.click() };
  $('direktSuno').onclick = unterbrechen;
  dialog.querySelector('.dismiss').onclick = () => dialog.close();
  dialog.addEventListener('close', () => player.pause());
  $('unrealBlick').ontoggle = () => { if (!$('unrealBlick').open) player.pause() };
  let installation;
  window.addEventListener('beforeinstallprompt', e => {
    e.preventDefault();
    installation = e;
    $('installieren').hidden = false;
  });
  $('installieren').onclick = async () => {
    const prompt = installation;
    installation = null;
    $('installieren').hidden = true;
    if (prompt) await prompt.prompt().catch(() => {});
  };
  window.addEventListener('appinstalled', () => { $('appHilfe').hidden = true });

  const save = $('ladeStart'), cancel = $('ladeStopp'), remove = $('ladeWeg');
  const label = $('ladeStand'), bar = $('ladeBalken'), auto = $('ladeAuto');
  const option = 'gitarrenstudio.offline.auto';
  const mb = bytes => Math.ceil(bytes / 1000000) + ' MB';
  const online = () => navigator.onLine !== false;
  let worker, running = false, checkTimer, plan;
  function remember(value) {
    try {
      if (value) localStorage.setItem(option, '1');
      else localStorage.removeItem(option);
      auto.checked = value;
    } catch (_) {
      auto.checked = false;
      label.textContent = 'Dieser Browser kann deine Einstellung nicht speichern.';
    }
  }
  try { auto.checked = localStorage.getItem(option) === '1' } catch (_) {}
  auto.onchange = () => remember(auto.checked);
  async function connect() {
    if (worker?.state === 'activated') return worker;
    const url = '/gitarrenstudio-offline.js';
    const sw = navigator.serviceWorker;
    if (!sw) throw Error();
    let reg = await sw.getRegistration('/gitarrenstudio');
    if (reg?.active?.scriptURL !== location.origin + url)
      reg = await sw.register(url, {scope:'/gitarrenstudio', updateViaCache:'none'});
    const target = reg.active || reg.installing || reg.waiting;
    if (!target) throw Error();
    if (target.state !== 'activated') await new Promise((resolve,reject) => {
      const end = setTimeout(reject, 12000);
      target.addEventListener('statechange', () => {
        if (target.state === 'activated') { clearTimeout(end); resolve() }
        if (target.state === 'redundant') { clearTimeout(end); reject() }
      });
    });
    worker = target;
    return worker;
  }
  function progress(data) {
    bar.hidden = false;
    bar.max = data.total || 1;
    bar.value = data.loaded;
    cancel.hidden = false;
    $('pakete').classList.add('laedt');
    const pct = Math.floor(bar.position * 100);
    const text = 'Speichere ' + pct + ' % · ' + mb(data.total);
    if (text !== label.textContent) label.textContent = text;
  }
  async function send(type) {
    const target = await connect();
    return new Promise((resolve,reject) => {
      const {port1,port2} = new MessageChannel();
      let timer;
      function wait() {
        clearTimeout(timer);
        timer = setTimeout(() => { port1.close(); reject() }, 90000);
      }
      port1.onmessage = ({data}) => {
        if (data.type === 'progress') { progress(data); wait(); return }
        clearTimeout(timer);
        port1.close();
        resolve(data);
      };
      target.postMessage({type},[port2]);
      wait();
    });
  }
  function display(data) {
    $('pakete').classList.toggle('gespeichert', data.saved);
    $('pakete').classList.toggle('laedt', data.busy);
    cancel.hidden = !data.busy;
    cancel.disabled = false;
    remove.hidden = !data.saved || data.busy;
    auto.disabled = !data.saved || data.busy;
    bar.hidden = !data.busy;
    const current = data.saved && data.version === plan?.version;
    save.hidden = !!data.busy || current;
    save.disabled = !online() || !plan;
    save.textContent = data.saved ? 'Aktualisieren' : 'Offline speichern';
    let text = data.saved ? 'Offline bereit · ' + mb(data.bytes) : 'Zum Speichern bitte verbinden.';
    if (online() && !plan) text = data.saved ? text : 'Liste nicht verfügbar. Öffne die Downloads erneut.';
    if (online() && plan && !current) text = (data.saved ? 'Update verfügbar' : 'Kompletter Kurs') + ' · ' + mb(plan.bytes);
    label.textContent = data.message ? data.message + (data.saved ? ' Bisheriger Kurs bleibt verfügbar.' : '') : text;
    if (data.busy) {
      progress(data);
      checkTimer = setTimeout(() => refresh(), 1000);
    }
  }
  function fallback() {
    worker = null;
    save.disabled = auto.disabled = true;
    bar.hidden = cancel.hidden = remove.hidden = true;
    $('pakete').classList.remove('laedt');
    label.textContent = 'Offline-Speicher nicht erreichbar. MP3 und PDF kannst du einzeln laden.';
  }
  async function run(type) {
    if (running) return;
    running = true;
    clearTimeout(checkTimer);
    save.disabled = auto.disabled = true;
    remove.hidden = true;
    label.textContent = type === 'save' ? 'Speichern beginnt …' : 'Kopie wird entfernt …';
    try {
      const status = await send(type);
      if (type === 'remove' && status.type === 'done') remember(false);
      display(status);
    } catch (_) { fallback() }
    finally { running = false }
  }
  async function refresh(background = false) {
    if (running) return;
    clearTimeout(checkTimer);
    running = true;
    let update = false;
    try {
      const status = await send('status');
      if (online() && !status.busy) {
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), 8000);
        try {
          const response = await fetch('/gitarrenstudio-assets/offline.json',
            {cache:'no-store',signal:controller.signal});
          plan = response.ok ? await response.json() : null;
        } catch (_) { plan = null }
        finally { clearTimeout(timer) }
      }
      display(status);
      const net = navigator.connection;
      update = background && status.saved && !status.busy && auto.checked && online() &&
        !net?.saveData && net?.type !== 'cellular' && plan && plan.version !== status.version;
    } catch (_) { fallback() }
    finally { running = false }
    if (update) run('save');
  }
  save.onclick = () => run('save');
  cancel.onclick = () => {
    cancel.disabled = true;
    send('cancel').then(() => refresh()).catch(fallback);
  };
  remove.onclick = () => run('remove');
  $('pakete').onclick = () => {
    unterbrechen();
    dialog.showModal();
    dialog.scrollTop = 0;
    refresh();
  };
  const liveTabs = $('stLiveTabs');
  liveTabs.hidden = !online();
  window.addEventListener('online', () => {
    liveTabs.hidden = false;
    if (auto.checked || dialog.open) refresh(auto.checked);
  });
  window.addEventListener('offline', () => {
    liveTabs.hidden = true;
    if (dialog.open) refresh();
  });
  const url = new URL(location.href);
  if (url.searchParams.get('downloads') === '1') {
    url.searchParams.delete('downloads');
    history.replaceState(history.state, '', url);
    $('pakete').click();
  } else if (auto.checked) refresh(true);
})();
