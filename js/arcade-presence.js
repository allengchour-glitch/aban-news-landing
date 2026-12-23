(() => {
  "use strict";
  if (window.parent !== window || window.arcadePresenceLoaded) return;
  window.arcadePresenceLoaded = true;
  const key = "arcadeVisibleV1";
  const el = id => document.getElementById(id);
  const hub = el("profileDialog");
  const read = k => { try { return localStorage.getItem(k); } catch { return null; } };
  function visible() {
    try { return JSON.parse(read(key)); } catch { return null; }
  }
  function nickname() {
    return window.AbanArcade?.profile().name ?? read("ns_name") ?? "";
  }
  function paint() {
    if (!hub) return;
    const name = nickname();
    const shared = visible();
    el("playerName").textContent = name || "Namen wählen";
    el("playerIcon").textContent = Array.from(name)[0]?.toUpperCase() || "✦";
    el("playerHint").textContent = shared ? (shared.name === name ? "Mein Profil · online sichtbar" : "Sichtbar als " + shared.name) : "Mein Profil";
  }
  async function api(action, token, name) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 9000);
    try {
      const res = await fetch("/api/arcade-online", {
        method:"POST", headers:{"Content-Type":"application/json"},
        cache:"no-store", signal:controller.signal, body:JSON.stringify({action,token,name})
      });
      if (!res.ok) throw new Error("Arcade offline");
      return await res.json();
    } finally { clearTimeout(timer); }
  }
  function show(players) {
    // Solange niemand da ist, braucht es die Liste nicht.
    if (!players?.length && !visible()) {
      el("rosterBtn").hidden = el("roster").hidden = true;
      return;
    }
    el("rosterBtn").hidden = false;
    const count = el("playerCount");
    count.textContent = players ? players.length + " online" : "Keine Daten";
    count.classList.toggle("live", !!players?.length);
    const list = el("onlineNames");
    list.replaceChildren();
    if (!players?.length) {
      list.textContent = players ? "Gerade ist niemand sichtbar." : "Verbindung unterbrochen. Wir versuchen es erneut.";
      return;
    }
    for (const player of players.sort((a,b) => b.self - a.self || a.name.localeCompare(b.name,"de"))) {
      const li = document.createElement("li");
      li.textContent = player.name + (player.self ? " · Du" : "");
      list.append(li);
    }
  }

  // Eine Freigabe pro Browser. In Spielen geänderte Namen bleiben bis zur Bestätigung privat.
  let timer, generation = 0, saving = false;
  async function refresh() {
    clearTimeout(timer);
    const id = ++generation;
    paint();
    if (document.hidden || saving) return;
    const shared = visible();
    if (!hub && !shared) return;
    try {
      if (shared && Date.now() - shared.time >= 55000) {
        await api("join", shared.token, shared.name);
        if (visible()?.token === shared.token && visible().time === shared.time) {
          shared.time = Date.now();
          localStorage.setItem(key, JSON.stringify(shared));
        }
      }
      if (hub) {
        const {players} = await api("list", shared?.token);
        if (id === generation) show(players);
      }
    } catch {
      if (hub && id === generation) show(null);
    }
    if (id === generation) timer = setTimeout(refresh, hub && !el("roster").hidden ? 15000 : 30000);
  }
  if (hub) {
    const input = el("profileInput");
    const error = el("profileError");
    el("pName").onclick = () => {
      input.value = nickname();
      el("profileShare").checked = !!visible();
      error.textContent = "";
      hub.showModal();
      input.select();
    };
    el("closeProfile").onclick = () => hub.close();
    el("rosterBtn").onclick = () => {
      const panel = el("roster");
      panel.hidden = !panel.hidden;
      el("rosterBtn").setAttribute("aria-expanded",String(!panel.hidden));
      if (!panel.hidden) refresh();
    };
    async function save(online) {
      if (saving) return;
      const name = input.value.replace(/[<>&"'`\p{Cc}\p{Cf}]/gu,"").trim();
      if (!name && online) {
        error.textContent = "Wähle zuerst einen Spielnamen.";
        input.focus();
        return;
      }
      saving = true;
      ++generation;
      el("profileSave").disabled = true;
      error.textContent = "";
      const old = visible();
      try {
        AbanArcade.setName(name);
        if (AbanArcade.profile().name !== name) throw new Error("storage");
        if (online) {
          const token = old?.token || Array.from(crypto.getRandomValues(new Uint8Array(32)),
            n => n.toString(16).padStart(2,"0")).join("");
          await api("join",token,name);
          localStorage.setItem(key,JSON.stringify({token,name,time:Date.now()}));
        } else {
          localStorage.removeItem(key);
          if (old) await api("leave",old.token);
        }
        hub.close();
      } catch (e) {
        error.textContent = e.message === "storage" ? "Dein Browser blockiert den Profilspeicher." :
          online ? "Online-Anmeldung fehlgeschlagen. Bitte erneut versuchen." :
          "Deine Freigabe ist aus. Der Eintrag läuft nach zwei Minuten ab.";
      } finally {
        saving = false;
        el("profileSave").disabled = false;
        refresh();
      }
    }
    el("profileForm").onsubmit = e => { e.preventDefault(); save(el("profileShare").checked); };
  }
  window.addEventListener("storage", e => {
    if (!e.key || e.key === key || e.key === "abanArcade") refresh();
  });
  window.addEventListener("arcade-name",paint);
  document.addEventListener("visibilitychange",refresh);
  window.addEventListener("online",refresh);
  window.addEventListener("pageshow", e => { if (e.persisted) refresh(); });
  refresh();
})();
