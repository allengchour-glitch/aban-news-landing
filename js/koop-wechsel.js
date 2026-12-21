// Der erste Tab hält den Datenkanal. Jeder weitere Spielstand bekommt eine eigene Runden-ID.
(() => {
  "use strict";
  const games = {
    flug: ["Neon-Flug", "hostBtn", "roomInput", "joinForm", "✈"],
    wildnis: ["Neon Wildnis", "coopHost", "coopCode", "coopJoin", "♠"],
    dungeon: ["Neon Dungeon", "dHostBtn", "dCode", "dJoinBtn", "♜"],
    survivor: ["Neon Survivor", "mpMakeBtn", "mpCodeIn", "mpGoBtn", "⚔"],
    park: ["Neon-Park", "bHost", "iCode", "bJoin", "◎"],
    zusammen: ["Tempel der Zwei", "tHostBtn", "tCode", "tJoinBtn", "◇"],
  };
  const initial = location.pathname.match(/neon-([a-z]+)/)?.[1];
  const api = window.MP;
  if (!api || !Object.hasOwn(games, initial)) return;
  if (
    parent !== window &&
    new URLSearchParams(location.search).get("duo") === "1"
  ) {
    // DOMContentLoaded wartet auf die Spielmodule, nicht auf sämtliche Bilder.
    document.addEventListener(
      "DOMContentLoaded",
      () => window.frameElement?.dispatchEvent(new Event("koopbereit")),
      { once: true },
    );
    return;
  }
  const tag = "__aban_pair1";
  let current;
  window.MP = Object.create(api);
  for (const name of ["host", "join", "quick", "hostPublic", "_hostFixed"]) {
    window.MP[name] = (...args) => {
      const wire = api[name](...args);
      const first = Object.create(wire);
      Object.defineProperty(first, "info", {
        get: () => wire.info,
        set: (v) => (wire.info = v),
      });
      for (const method of ["send", "sendFast", "close"])
        first[method] = (...a) => {
          if (!retired) return wire[method](...a);
        };
      let retired = false;
      first.onMessage = (fn) =>
        wire.onMessage((d) => {
          if (!retired && d?.t !== tag) fn(d);
        });
      first.onStatus = (fn) =>
        wire.onStatus((st) => {
          if (!retired) fn(st);
        });
      wire.onStatus((st) => {
        if (st === "connected" && current?.wire !== wire && !retired) {
          current?.dispose();
          current = room(wire, () => {
            retired = true;
          });
        }
      });
      return first;
    };
  }

  function room(wire, retire) {
    const host = wire.role === "host";
    const root = document.createElement("div");
    root.id = "koopWechsel";
    const ui = root.attachShadow({ mode: "open" });
    ui.innerHTML = `<style>
      :host{all:initial;position:fixed;top:33%;right:env(safe-area-inset-right,0px);z-index:2147483646;color:#ebf9ff;font:15px/1.45 system-ui,sans-serif;letter-spacing:normal;text-align:left}
      *{box-sizing:border-box}button{font:600 15px system-ui;color:inherit;cursor:pointer;border:1px solid #88c3ff45;background:#182941;border-radius:13px;padding:12px;min-height:45px;touch-action:manipulation}
      button:hover,button:focus-visible{background:#26455c;outline:2px solid #7ff3ea}
      #open{padding:5px 9px;border-radius:14px 0 0 14px;font-size:10px;background:#08172de8;color:#96fff1;box-shadow:0 3px 15px #020b244d}
      #open b{display:block;font-size:21px;line-height:1}
      dialog{margin:auto;width:min(355px,94vw);max-height:90dvh;overflow:auto;background:linear-gradient(145deg,#172944,#080f21 80%);color:#f6f8ff;border:1px solid #92dcff50;border-radius:24px;padding:20px;box-shadow:0 20px 90px #0009}
      dialog::backdrop{background:#02091eb3}
      small{font:bold 11px system-ui;letter-spacing:2px;color:#80f7de}h2{font:bold 22px system-ui;margin:8px 0}p{color:#c2ccdf;margin:0 0 14px}
      section{display:grid;gap:7px}section button{text-align:left;display:flex;align-items:center;gap:13px}i{font:21px system-ui;color:#8ff8e2;width:24px;text-align:center}
      #yes{background:#7af6df;color:#092938;justify-content:center}#back{width:100%;margin-top:9px;background:transparent}
    </style><button id="open" aria-label="Spiel wechseln"><b>⇄</b>Spiel</button>
    <dialog aria-labelledby="heading"><small></small><h2 id="heading"></h2><p></p><section></section><button id="back">Zurück</button></dialog>`;
    document.documentElement.append(root);
    const el = (s) => ui.querySelector(s),
      dialog = el("dialog"),
      tab = el("#open");
    let game = initial,
      id = "",
      active = null,
      offer = null,
      timer,
      hello,
      compatible = false,
      disposed = false;
    function send(op, token = id, key = game) {
      wire.send({ t: tag, op, id: token, key });
    }
    function screen(title, detail, back = "Zurück") {
      el("small").textContent = "KOOP · RAUM " + wire.code;
      el("h2").textContent = title;
      el("p").textContent = detail;
      el("section").replaceChildren();
      el("#back").disabled = false;
      el("#back").textContent = back;
      if (!dialog.open) dialog.showModal();
    }
    function option(text, action, key) {
      const b = document.createElement("button");
      b.textContent = text;
      if (key) {
        const i = document.createElement("i");
        i.textContent = games[key][4];
        b.prepend(i);
        b.dataset.game = key;
      } else b.id = "yes";
      b.onclick = action;
      el("section").append(b);
    }
    function cancel(note, notify = true) {
      if (offer) {
        if (notify) send("cancel", offer.id, offer.key);
        offer.frame?.remove();
        offer = null;
      }
      clearTimeout(timer);
      if (note) screen(note, "Ihr bleibt bei " + games[game][0] + ".");
      else {
        dialog.close();
        active?.frame.focus();
      }
    }
    dialog.oncancel = (e) => {
      e.preventDefault();
      if (!el("#back").disabled) cancel();
    };
    el("#back").onclick = () => cancel();
    tab.onclick = () => {
      if (!compatible || wire.status !== "connected") {
        screen(
          "Verbindung wird geprüft",
          "Beide brauchen die aktuelle Spielversion.",
        );
        return;
      }
      screen(
        "Spiel wechseln",
        "Ihr bleibt zusammen. Die laufende Runde endet erst, wenn ihr beide bereit seid.",
      );
      for (const key of Object.keys(games))
        if (game !== key) option(games[key][0], () => propose(key), key);
    };
    function arm() {
      clearTimeout(timer);
      timer = setTimeout(() => cancel("Zeit abgelaufen"), 45000);
    }
    function propose(key) {
      const token =
        (host ? "h" : "g") +
        crypto.getRandomValues(new Uint32Array(2)).join("-");
      offer = { key, id: token };
      arm();
      screen(
        games[key][0],
        "Warte auf die Zusage deines Partners …",
        "Abbrechen",
      );
      send("offer", token, key);
    }
    function prepare(o) {
      if (o.frame) return;
      screen(
        games[o.key][0],
        "Das Spiel lädt auf beiden Geräten …",
        "Abbrechen",
      );
      arm();
      const f = (o.frame = document.createElement("iframe"));
      f.title = games[o.key][0];
      f.allow = "autoplay; fullscreen";
      f.style.cssText =
        "position:fixed;inset:0;width:100%;height:100%;border:0;z-index:2147483644;background:#091329;opacity:0;pointer-events:none";
      f.inert = true;
      f.addEventListener(
        "koopbereit",
        () => {
          if (offer !== o) return;
          try {
            const w = f.contentWindow,
              d = w.document;
            if (
              !w.MP ||
              w.location.pathname.replace(/\.html$/, "") !== "/neon-" + o.key
            )
              throw Error();
            const s = (o.session = channel(o));
            w.MP.host = w.MP.join = () => s;
            const [, make, input, join] = games[o.key];
            if (host) d.getElementById(make).click();
            else {
              const field = d.getElementById(input);
              field.value = wire.code;
              field.dispatchEvent(new w.Event("input", { bubbles: true }));
              const button = d.getElementById(join);
              if (button.tagName === "FORM") button.requestSubmit();
              else button.click();
            }
            if (!s.listeners.length) throw Error();
            // Nach der Ladebestätigung entscheidet nur der Host über Start oder Abbruch.
            if (!host) {
              clearTimeout(timer);
              el("#back").disabled = true;
            }
            send("loaded", o.id, o.key);
            commit(o);
          } catch {
            cancel("Spiel konnte nicht starten");
          }
        },
        { once: true },
      );
      f.src = "/neon-" + o.key + ".html?duo=1";
      document.documentElement.append(f);
    }
    function channel(o) {
      let resolve;
      const listeners = [],
        status = [];
      const forward = (method) => (data) => {
        // PeerJS erkennt nur Objekte aus dem Fenster des Datenkanals.
        if (active === o)
          wire[method]({
            t: tag,
            op: "play",
            id: o.id,
            data: structuredClone(data),
          });
      };
      return {
        paired: true,
        role: wire.role,
        code: wire.code,
        status: "connecting",
        listeners,
        ready: new Promise((r) => (resolve = r)),
        send: forward("send"),
        sendFast: forward("sendFast"),
        onMessage: (fn) => listeners.push(fn),
        onStatus: (fn) => status.push(fn),
        update(st) {
          this.status = st;
          for (const fn of status) fn(st);
          if (st === "connected") resolve(this);
        },
        close() {
          if (active === o) {
            send("leave");
            wire.close();
            leave();
          }
        },
      };
    }
    function commit(o) {
      if (!host || !o.loaded || !o.session || wire.status !== "connected")
        return;
      send("go", o.id, o.key);
      activate(o);
    }
    function activate(o) {
      clearTimeout(timer);
      if (!active) {
        retire();
        window.dispatchEvent(new Event("koopwechsel"));
        document.body.inert = true;
        document.body.style.display = "none";
      } else {
        const old = active;
        active = null;
        old.frame.remove();
      }
      game = o.key;
      id = o.id;
      active = o;
      offer = null;

      o.frame.inert = false;
      o.frame.style.opacity = "1";
      o.frame.style.pointerEvents = "auto";
      document.title = games[game][0] + " · Koop";
      dialog.close();
      o.frame.focus();
      o.session.update("connected");
    }
    function leave() {
      if (disposed) return;
      dispose();
      if (active) location.replace("/spiele.html");
    }
    function dispose() {
      disposed = true;
      clearTimeout(timer);
      clearInterval(hello);
      offer?.frame?.remove();
      root.remove();
    }
    function receive(m) {
      if (disposed || m?.t !== tag) return;
      if (m.op === "hi" || m.op === "ok") {
        if (m.op === "hi") send("ok");
        compatible = true;
        clearInterval(hello);
        tab.hidden = false;
        if (host && active && m.id !== id) send("go");
        if (!host && offer?.session) send("loaded", offer.id, offer.key);
        return;
      }
      if (m.op === "play") {
        if (active && m.id === id)
          for (const fn of active.session.listeners) fn(m.data);
        return;
      }
      if (m.op === "leave" && id === m.id && active) {
        wire.close();
        leave();
        return;
      }
      if (
        !compatible ||
        typeof m.key !== "string" ||
        typeof m.id !== "string" ||
        !/^[gh]\d{1,10}-\d{1,10}$/.test(m.id) ||
        !Object.hasOwn(games, m.key) ||
        game === m.key
      )
        return;
      if (m.op === "loaded" && host && !offer) {
        send("cancel", m.id, m.key);
        return;
      }
      if (m.op === "offer") {
        if (offer) {
          if (offer.id === m.id) return;
          if (host || offer.frame) {
            send("cancel", m.id, m.key);
            return;
          }
          cancel();
        }
        const o = (offer = { id: m.id, key: m.key, incoming: true });
        arm();
        screen(
          "Zu " + games[m.key][0] + " wechseln?",
          "Dein Partner schlägt eine neue Runde vor. Ihr bleibt im selben Raum.",
          "Hier bleiben",
        );
        option("Gemeinsam wechseln", () => {
          send("accept", o.id, o.key);
          prepare(o);
        });
        return;
      }
      const o = offer;
      if (!o || o.id !== m.id || o.key !== m.key) return;
      if (m.op === "cancel") cancel("Wechsel abgebrochen", false);
      if (m.op === "accept" && !o.incoming) prepare(o);
      if (m.op === "loaded" && o.frame) {
        o.loaded = true;
        commit(o);
      }
      if (m.op === "go" && !host && o.session) activate(o);
    }
    function handshake() {
      send("hi");
      clearInterval(hello);
      let retries = 0;
      hello = setInterval(() => {
        send("hi");
        if (++retries === 6) clearInterval(hello);
      }, 900);
    }
    tab.hidden = true;
    wire.onMessage(receive);
    wire.onStatus((st) => {
      if (disposed) return;
      if (st === "closed") {
        leave();
        return;
      }
      if (st === "connected") {
        handshake();
        if (offer && host && offer.loaded && offer.session) {
          commit(offer);
          return;
        }
      }
      active?.session.update(st);
    });
    handshake();
    return { wire, dispose };
  }
})();
