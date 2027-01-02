/* Gemeinsames Profil, Spielmenü und Musik für Aban Arcade. */
(function (global) {
  "use strict";
  var KEY = "abanArcade";
  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  // In Einzelspielen nur nach Freigabe laden. Im Koop meldet sich das Hauptfenster.
  if (global === global.parent && lsGet("arcadeVisibleV1") &&
      !document.querySelector('script[src^="/js/arcade-presence.js"]')) {
    var presence = document.createElement("script");
    presence.src = "/js/arcade-presence.js?v=11";
    document.head.appendChild(presence);
  }

  var A = {
    /* --- Touch-Erkennung --- */
    isTouch: !!((global.matchMedia && global.matchMedia("(pointer:coarse)").matches) ||
      ((typeof navigator !== "undefined" && navigator.maxTouchPoints) | 0) > 0),

    /* --- Gemeinsames Spieler-Profil (localStorage "abanArcade") --- */
    profile: function () {
      try { var o = JSON.parse(lsGet(KEY) || "{}"); return (o && typeof o === "object" && !Array.isArray(o)) ? o : {}; }
      catch (e) { return {}; }
    },
    setName: function (name) {
      var p = A.profile();
      p.name = clean(name);
      p.t = Date.now();
      lsSet(KEY, JSON.stringify(p));
      lsSet("ns_name", shortName(p.name));
      global.dispatchEvent(new CustomEvent("arcade-name", { detail: p.name }));
      return p;
    },

    /* --- Highscore/Fortschritt defensiv lesen ---
       key: localStorage-Key; jsonField: optionales Feld, wenn der Wert ein JSON-Spielstand ist.
       Gibt eine Zahl > 0 zurück oder 0 (nie Exception). */
    readBest: function (key, jsonField) {
      try {
        var raw = lsGet(key);
        if (raw == null || raw === "") return 0;
        var v;
        if (jsonField) { var o = JSON.parse(raw); v = o ? o[jsonField] : 0; }
        else v = parseFloat(raw);
        v = Math.round(Number(v) * 10) / 10;
        return (isFinite(v) && v > 0) ? v : 0;
      } catch (e) { return 0; }
    },

    /* --- Ton (Mute-Flag pro Spiel, "1"/"0") --- */
    getMuted: function (key) { return lsGet(key) === "1"; },
    setMuted: function (key, on) { lsSet(key, on ? "1" : "0"); },

    /* --- Vollbild an/aus (best effort, iOS-safe no-op) --- */
    fullscreen: function (el) {
      try {
        el = el || document.documentElement;
        if (document.fullscreenElement) { if (document.exitFullscreen) document.exitFullscreen(); }
        else if (el.requestFullscreen) el.requestFullscreen();
      } catch (e) {}
    },

    /* --- Pause-Hooks: ruft cb("esc") bei Escape, cb("hidden") bei Tab-Wechsel --- */
    onPause: function (cb) {
      if (typeof cb !== "function") return;
      global.addEventListener("keydown", function (e) { if (e.key === "Escape") cb("esc"); });
      document.addEventListener("visibilitychange", function () { if (document.hidden) cb("hidden"); });
    }
  };

  // Gemeinsames Profil. Alte Namen beim ersten Besuch übernehmen.
  function clean(name) {
    return Array.from(String(name || "").replace(/[<>&"'`]/g, "").trim()).slice(0, 20).join("");
  }
  function nameNow() {
    var p = A.profile();
    return clean(p.name === undefined ? lsGet("ns_name") : p.name);
  }
  function shortName(n) { return n.slice(0,12).replace(/[\uD800-\uDBFF]$/, ""); }
  var fields = "#mpName,#netName,#nameInput,#pn0,#name1";
  function refresh() {
    var n = nameNow();
    document.querySelectorAll(fields).forEach(function (input) {
      if (input !== document.activeElement) {
        if (input.id === "name1") { if (n && input.value === "Spieler 1") input.value = n; }
        else input.value = shortName(n);
      }
    });
    var label = document.getElementById("pName");
    if (label && !label.querySelector("#playerName")) label.textContent = n ? "👤 " + n + " · ✎" : "👤 Namen wählen";
  }

  // Pro Spiel ein eigener Titel. Nach blockiertem Autoplay erst beim nächsten Tipp erneut versuchen.
  var track, active, pending = false, blocked = false, enabled = lsGet("abanMusic") !== "0";
  function sync() {
    var toggle = document.getElementById("arcMusic");
    if (toggle) {
      toggle.textContent = enabled ? "♫ An" : "♫ Aus";
      toggle.setAttribute("aria-pressed", String(enabled));
    }
    if (!track) return;
    if (!enabled || document.hidden || !active()) {
      if (!track.paused) track.pause();
    } else if (track.paused && !pending && !blocked) {
      pending = true;
      track.play().catch(function (e) { blocked = e.name !== "AbortError"; })
        .finally(function () { pending = false; });
    }
  }
  A.soundtrack = function (playing) {
    active = playing;
    var slug = location.pathname.split("/").pop().replace(/\.html$/, "");
    var titles = {"neon-survivor":14, "neon-park":21, "neon-wildnis":22, "neon-dungeon":23, "neon-zusammen":24};
    track = new Audio(titles[slug] ? "/audio/arcade/aban-" + titles[slug] + ".mp3" : "/audio/" + slug + ".mp3");
    track.preload = "none";
    track.volume = 0.23;
    if (titles[slug] && window.arcadeRotation) window.arcadeRotation(track, track.src);
    else track.loop = true;
    function retry() { blocked = false; sync(); }
    document.addEventListener("visibilitychange", retry);
    window.addEventListener("pageshow", retry);
    window.addEventListener("click", retry);
    window.addEventListener("keydown", retry);
    setInterval(sync, 400);
  };

  // Die Startkarte erscheint vor den großen 3D-Skripten. Nur einen noch
  // unbehandelten Startwunsch merken. Eine neue Auswahl ersetzt die vorige.
  if (document.readyState === "loading" && /^\/(?:neon-|lebenspfad(?:\.html)?$)/.test(location.pathname)) {
    var pendingStart = null;
    function rememberStart(event) {
      var button = event.target.closest("button");
      if (!button) return;
      if (pendingStart) pendingStart.removeAttribute("aria-busy");
      pendingStart = null;
      if (button.onclick || !button.matches("#startBtn,#soloBtn,#bSolo,#trainingBtn")) return;
      pendingStart = button;
      button.setAttribute("aria-busy", "true");
    }
    document.addEventListener("click", rememberStart, true);
    document.addEventListener("DOMContentLoaded", function () {
      document.removeEventListener("click", rememberStart, true);
      var button = pendingStart;
      pendingStart = null;
      if (!button) return;
      button.removeAttribute("aria-busy");
      // Ein vorhandener Lebenspfad-Spielstand darf durch einen frühen Tipp
      // vor dem Einblenden von „Weiterspielen“ nicht überschrieben werden.
      var savedGame = document.getElementById("contBtn");
      if (savedGame && savedGame.getClientRects().length) return;
      // Neon Jump zeigt nach der Geräteerkennung nur noch eine Taste.
      if (button.id === "soloBtn" && !button.getClientRects().length)
        button = document.getElementById("startBtn");
      if (button && button.onclick && button.getClientRects().length) button.click();
    }, {once:true});
  }

  function mount() {
    document.addEventListener("change", function (e) {
      if (e.target.matches(fields)) {
        var profile = A.setName(e.target.value);
        e.target.value = e.target.id === "name1" ? profile.name : shortName(profile.name);
        refresh();
      }
    });
    window.addEventListener("storage", function (e) {
      if (e.key === KEY) refresh();
      if (e.key === "abanMusic") { enabled = e.newValue !== "0"; sync(); }
    });
    window.addEventListener("pageshow", refresh);
    refresh();
    // Auch bei kleinen Displays und geöffneter Tastatur den Menüanfang erreichbar halten.
    var overlay = document.querySelector("#start > h1,#ov > h1");
    if (overlay) {
      var panel = overlay.parentNode;
      panel.style.overflowY = "auto";
      if (getComputedStyle(panel).justifyContent === "center") {
        panel.style.justifyContent = "flex-start";
        if (CSS.supports("justify-content", "safe center")) panel.style.justifyContent = "safe center";
      }
    }
    var back = document.querySelector('button[onclick*="mini-back"]');
    var badge;
    if (back) {
      var game = location.pathname.split("/").pop().replace(/\.html$/, "");
      var ns = "http://www.w3.org/2000/svg";
      badge = document.createElementNS(ns, "svg");
      badge.setAttribute("aria-hidden", "true");
      badge.setAttribute("viewBox", "0 0 104 64");
      badge.style.cssText = "display:block;width:116px;height:clamp(42px,9svh,72px);margin:0 auto 8px";
      var icon = document.createElementNS(ns, "use");
      icon.setAttribute("href", "/assets/arcade/badges.svg#" + game);
      badge.appendChild(icon);
      var card = document.querySelector(":is(#ovStart,#startScreen,#startOv,#startOverlay,#startO,#start)>.card");
      if (card) {
        var old = card.querySelector("div.big,div.emoji,div.sieger");
        if (old) old.replaceWith(badge);
        else {
          var label = card.querySelector("h1");
          if (label) label.textContent = label.textContent.replace(/^[🐍🌟]\s*/u, "");
          card.prepend(badge);
        }
      }
    }
    if(back && window.parent!==window){
      // Der Rahmen stellt die Navigation bereit.
      document.querySelectorAll("#aban-recht,body>footer,.card>div:has(>a[href*='impressum'])").forEach(function(el){
        el.style.setProperty("display","none","important");
      });
    }
    // Rift Rush hat oben schon «Alle Spiele»: die Leiste lag dort auf den Kämpfer-Reitern.
    if (window.parent !== window || document.getElementById("pName") || document.body.dataset.menue === "eigen") return;
    var heading = document.querySelector("#start h1,#ov h1,main h1,header h1");
    if (!heading && !back) return;
    var bar = document.createElement("nav");
    bar.setAttribute("aria-label","Spielmenü");
    bar.addEventListener("keydown", function (e) { e.stopPropagation(); });
    bar.style.cssText = "display:flex;align-items:center;justify-content:center;gap:5px;margin:5px auto;flex-wrap:wrap;max-width:100%;flex-shrink:0";
    function item(text, id, href) {
      var el = document.createElement(href ? "a" : "button");
      if (href) el.href = href;
      else el.type = "button";
      el.id = id;
      el.textContent = text;
      el.style.cssText = "box-sizing:border-box;display:block;max-width:170px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;border:1px solid #46607c;border-radius:14px;background:#122339;color:#e5f6ff;font:600 14px/20px system-ui;padding:8px 11px;text-decoration:none;cursor:pointer;margin:0;min-height:38px";
      bar.appendChild(el);
      return el;
    }
    item(back ? "Zur Spieleseite" : "‹ Spiele","arcHome","/spiele");
    if (track) {
      var music = item("♫ An","arcMusic");
      music.title = "Hintergrundmusik";
      music.onclick = function () {
        enabled = !enabled;
        lsSet("abanMusic", enabled ? "1" : "0");
        sync();
      };
    }
    if (back) {
      var box = document.createElement("dialog");
      box.setAttribute("aria-label","Spielmenü");
      var style = document.createElement("style");
      style.textContent = "dialog.arcadeBox{margin:auto;color:#f5faff;max-width:90vw;box-shadow:0 20px 70px #0006}dialog.arcadeBox::backdrop{background:#060e23ad;backdrop-filter:blur(5px)}";
      document.head.appendChild(style);
      box.className = "arcadeBox";
      box.style.cssText = "background:linear-gradient(#badef4,#fdf9ef 54%);color:#182c48;border:2px solid white;border-radius:24px;padding:20px";
      item("Minispiele","arcMini","/minispiele/index.html");
      var online = item("Öffentlich spielen","arcZwei");
      online.onclick = function () {
        import("/js/arcade-suche.mjs?v=1").then(function(mod){return mod.suchen(game,online);})
          .catch(function(){location.assign("/spiele?suche="+game);});
      };
      item("Weiterspielen","arcClose").onclick = function () { box.close(); };
      var title = document.createElement("strong");
      title.textContent = document.title.split("|")[0];
      title.style.cssText="display:block;text-align:center;font:700 18px system-ui;margin:6px 0 14px";
      box.appendChild(badge.cloneNode(true));
      box.appendChild(title);
      box.appendChild(bar);
      // Rechtliche Links im Menü erreichbar halten, ohne das Spielfeld zu überdecken.
      var links=document.querySelector("#aban-recht,body>footer, .card>div:has(>a[href*='impressum'])");
      if(links){
        var fuss=document.createElement("nav");
        fuss.className="arcLinks";
        links.querySelectorAll("a").forEach(function(link){fuss.appendChild(link.cloneNode(true));});
        box.appendChild(fuss);
        links.hidden=true;
        links.style.setProperty("display","none","important");
      }
      document.body.appendChild(box);
      // Auch vor dem Start erreichbar, selbst wenn die Startkarte das ganze Spielfeld abdeckt.
      var look = document.createElement("style");
      look.textContent = `
        .arcMenuBtn{position:fixed!important;inset:calc(9px + env(safe-area-inset-top)) auto auto calc(10px + env(safe-area-inset-left))!important;z-index:100040!important;min-height:36px!important;padding:6px 12px!important;background:#162f50!important;color:#fff!important;border:1px solid #ffffff70!important;border-radius:12px!important;box-shadow:0 3px 9px #12325330!important;font:650 14px/20px system-ui!important;cursor:pointer}
        .arcMenuBtn:focus-visible{outline:3px solid #f9be41;outline-offset:2px}
        :is(#ovStart,#startScreen,#startOv,#startOverlay,#startO,#start)>.card{
          border:1px solid #ffffffc9;border-radius:24px;background:linear-gradient(155deg,#fff 45%,#edf4ff);box-shadow:0 20px 55px #12376730,0 2px 5px #2140650d;
          max-height:calc(100dvh - 98px);overflow:auto;color:#1a3452;line-height:1.5
        }
        :is(#ovStart,#startScreen,#startOv,#startOverlay,#startO,#start)>.card h1{color:#15345b;letter-spacing:-.035em;line-height:1.15}
        :is(#ovStart,#startScreen,#startOv,#startOverlay,#startO,#start)>.card button{background:#173e73;color:white;text-shadow:none;box-shadow:0 5px 0 #092445;border-radius:14px}
        :is(#ovStart,#startScreen,#startOv,#startOverlay,#startO,#start)>.card button:active{transform:translateY(3px);box-shadow:0 2px 0 #092445}
      `;
      document.head.appendChild(look);
      bar.className="arcAktionen";
      back.classList.add("arcMenuBtn");
      if (back.parentElement.matches(".topbar,.top")) {
        var spacer = document.createElement("span");
        spacer.style.cssText="flex:0 0 84px;height:38px";
        back.before(spacer);
      }
      document.body.appendChild(back);
      document.documentElement.classList.add("mit-menue"); // Platz für den Knopf, siehe maulwurf.html
      back.textContent = "☰ Menü";
      back.setAttribute("aria-label","Spielmenü öffnen");
      back.onclick = function () {
        if(global.Sternpass?.karte && innerHeight>=550){
          global.Sternpass.karte(title);
          box.firstElementChild.style.setProperty("display","none","important");
        }
        box.showModal();
      };
    }
    else heading.after(bar);
    if (heading && heading.closest("#menu")) bar.style.justifyContent = "flex-start";
    refresh();
    sync();
  }
  document.addEventListener("DOMContentLoaded", mount);

  global.AbanArcade = A;
})(typeof window !== "undefined" ? window : this);
