// Ein gemeinsamer Takt für beide Originalspiele. Nur Spielaktionen passieren die Verbindung.
(() => {
  const key = location.pathname
    .split("/")
    .pop()
    .replace(/\.html$/, "");
  // Zu zweit online geht über «☰ Menü» oder die Spieleseite. Der feste Knopf lag auf Karten und Feldern.
  if (parent === window) return;
  const params = new URLSearchParams(location.search);
  if (params.get("duo") !== "1") return;
  let seed = Number(params.get("seed")) >>> 0;
  const math = Object.create(Math);
  math.random = () =>
    (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
  let time = 1000,
    serial = 0;
  const tasks = new Map();
  const schedule = (fn, delay, repeat, frame = false) => {
    const id = ++serial;
    tasks.set(id, { fn, due: time + (delay || 0), repeat, frame });
    return id;
  };
  const clear = (id) => tasks.delete(id);
  window.DuoClock = {
    Math: math,
    performance: { now: () => time },
    Date: { now: () => time },
    requestAnimationFrame: (fn) => schedule(fn, 0, 0, true),
    cancelAnimationFrame: clear,
    setTimeout: (fn, t) => schedule(fn, t, 0),
    clearTimeout: clear,
    setInterval: (fn, t) => schedule(fn, t, t || 1),
    clearInterval: clear,
  };
  function tick() {
    time += 1000 / 30;
    for (const [id, q] of [...tasks]) {
      if (q.due > time || !tasks.has(id)) continue;
      if (q.repeat) q.due += q.repeat;
      else tasks.delete(id);
      q.fn(q.frame ? time : undefined);
    }
  }
  // Auf getrennten Geräten lesen beide von derselben Seite.
  const css = document.createElement("style");
  css.textContent = `
    .half.top .flip,.haelfte.oben,#halfTop,#grid2,.half.p2,.top .half-info,#p1 .lbl,#p1 .sub,.score.p1,#top,.pad.p2{transform:none!important}
    [data-partner]{opacity:.65;filter:saturate(.65)}
    html,body{overscroll-behavior:none}
  `;
  document.head.append(css);
  if (key === "drei-gewinnt")
    document.querySelector(".sub").textContent =
      "Online · Abwechselnd ein Feld wählen";
  if (key === "schlange-duell")
    for (const p of document.querySelectorAll("p"))
      if (p.textContent.includes("auf einem Gerät"))
        p.textContent = "Zwei Spieler · Gemeinsam online";
  const shared =
    "#startBtn,#againBtn,#btnStart,#btnNochmal,#btnAgain,#again,#resetBtn,#nextBtn,#obtn,#ovBtn,button[onclick='restart()']";
  const controls = {
    "drei-gewinnt": ".cell",
    "vier-gewinnt": "#board",
    memory: "#board .card",
    "schere-stein-papier": ".choice",
    "reaktions-duell": ".pane",
    "tap-duell": "#halfTop,#halfBottom",
    pong: "#cv",
    tauziehen: ".pad",
    "mathe-duell": ".ans",
    "farb-klick": ".fbtn",
    elfmeter: ".zbtn",
    "hoch-tief": "#btnHigher,#btnLower",
    simon: "[data-k]",
    "schlange-duell": "#cv",
    "ballon-pump": "[data-act]",
    "auto-rennen": ".pad,.shift",
    maulwurf: ".hole",
    "quiz-buzzer": ".buzzer,.ans",
    "stapel-turm": "#cv",
    "punkte-jagd": ".star",
  };
  const selector = shared + "," + controls[key];
  const targets = () => Array.from(document.querySelectorAll(selector));
  const pointer = [
    "tap-duell",
    "tauziehen",
    "ballon-pump",
    "auto-rennen",
    "maulwurf",
    "simon",
    "stapel-turm",
  ].includes(key);
  const held = ["tauziehen", "auto-rennen"].includes(key);
  const drag = ["pong", "schlange-duell"].includes(key);
  function owner(el) {
    if (el.matches(shared)) return 0;
    if (el.matches(".choice")) return Number(el.dataset.p);
    if (el.dataset.act) return 1 + Number(el.dataset.p);
    if (
      el.closest(
        "#p1,#halfTop,#pad1,#ans1,#knUnten,#padRed,#shiftRed,#grid1,#buz1,#fieldTop",
      )
    )
      return 1;
    if (
      el.closest(
        "#p2,#halfBottom,#pad2,#ans2,#knOben,#padBlue,#shiftBlue,#grid2,#buz2,#fieldBottom",
      )
    )
      return 2;
    return window.DuoClock.turn?.() || 0;
  }
  let player = 0,
    wire,
    paused = true,
    remoteAway = false;
  const recent = new Map();
  const queue = [],
    down = new Map();
  let replay = false;
  const shortcuts = {
    "tap-duell": [["a"], ["l"]],
    tauziehen: [["a"], ["l"]],
    "auto-rennen": [
      ["a", "s"],
      ["k", "l"],
    ],
    "schlange-duell": [
      ["w", "a", "s", "d"],
      ["ArrowUp", "ArrowLeft", "ArrowDown", "ArrowRight"],
    ],
  }[key];
  function apply([who, index, kind, x, y]) {
    if (![1, 2].includes(who)) return;
    if (
      index === -1 &&
      shortcuts &&
      Number.isInteger(x) &&
      (kind === 0 || kind === 2)
    ) {
      const shortcut = shortcuts[who - 1][x];
      if (typeof shortcut !== "string") return;
      replay = true;
      try {
        window.dispatchEvent(
          new KeyboardEvent(kind === 0 ? "keydown" : "keyup", {
            key: shortcut,
            bubbles: true,
          }),
        );
      } finally {
        replay = false;
      }
      return;
    }
    if (index === -2) {
      if (held || drag)
        for (const [i, el] of targets().entries()) {
          if (owner(el) === who || (drag && el.id === "cv"))
            apply([who, i, 2, 0.5, 0.5]);
        }
      shortcuts?.[who - 1].forEach((v, i) => apply([who, -1, 2, i, 0]));
      return;
    }
    if (
      !Number.isInteger(index) ||
      ![0, 1, 2].includes(kind) ||
      !(x >= 0 && x <= 1 && y >= 0 && y <= 1)
    )
      return;
    if (
      drag &&
      !kind &&
      ((key === "pong" ? 2 : 1) === who) !== y < 0.5 &&
      targets()[index]?.id === "cv"
    )
      return;
    const el = targets()[index];
    if (!el || el.disabled || !el.getClientRects().length) return;
    const p = owner(el);
    if (p && p !== who) return;
    if (kind && !held && !drag) return;
    const rect = el.getBoundingClientRect();
    const pos = {
      bubbles: true,
      cancelable: true,
      clientX: rect.left + rect.width * x,
      clientY: rect.top + rect.height * y,
      pointerId: who,
      pointerType: "touch",
    };
    replay = true;
    try {
      if (drag && el.id === "cv") {
        const e = new Event(["touchstart", "touchmove", "touchend"][kind], pos);
        Object.defineProperty(e, "changedTouches", {
          value: [{ ...pos, identifier: who }],
        });
        el.dispatchEvent(e);
      } else if ((pointer && !el.matches(shared)) || key === "ballon-pump") {
        el.dispatchEvent(
          new PointerEvent(kind === 2 ? "pointerup" : "pointerdown", pos),
        );
      } else
        el.dispatchEvent(
          new MouseEvent(
            ["reaktions-duell", "punkte-jagd"].includes(key) &&
              !el.matches(shared)
              ? "mousedown"
              : "click",
            pos,
          ),
        );
    } finally {
      replay = false;
    }
  }
  function submit(a) {
    if (paused || remoteAway) return;
    if (wire.team) return wire.send({t:"key",a});
    if (player === 1) {
      if (queue.length < 64) queue.push([1, ...a]);
    } else wire.send({ t: "key", a });
  }
  const unit = (n) => Math.max(0, Math.min(1, n));
  function input(e) {
    if (replay) return;
    const kind =
      e.type === "pointerdown" ? 0 : e.type === "pointermove" ? 1 : 2;
    const el = kind ? down.get(e.pointerId) : e.target.closest?.(selector);
    if (!el) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    if (kind === 1 && !drag) return;
    if (!kind) {
      const p = owner(el);
      if (p && p !== player) return;
      if (held || drag) {
        down.set(e.pointerId, el);
        try {
          el.setPointerCapture(e.pointerId);
        } catch {}
      }
    } else if (kind === 2) down.delete(e.pointerId);
    const r = el.getBoundingClientRect(),
      x = unit((e.clientX - r.left) / r.width),
      y = unit((e.clientY - r.top) / r.height);
    if (
      drag &&
      !kind &&
      el.id === "cv" &&
      ((key === "pong" ? 2 : 1) === player) !== y < 0.5
    ) {
      down.delete(e.pointerId);
      return;
    }
    submit([targets().indexOf(el), kind, x, y]);
  }
  for (const t of ["pointerdown", "pointermove", "pointerup", "pointercancel"])
    addEventListener(t, input, { capture: true, passive: false });
  for (const t of [
    "lostpointercapture",
    "mousedown",
    "mouseup",
    "mousemove",
    "touchstart",
    "touchmove",
    "touchend",
    "touchcancel",
    "click",
    "keydown",
    "keyup",
  ])
    addEventListener(
      t,
      (e) => {
        if (replay) return;
        if (e.type.startsWith("key")) {
          const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
          const index = shortcuts?.[player - 1]?.indexOf(k);
          if (index >= 0 && !e.repeat)
            submit([-1, e.type === "keydown" ? 0 : 2, index, 0]);
          if (index >= 0) e.preventDefault();
          e.stopImmediatePropagation();
          return;
        }
        if (e.target.closest?.(selector)) {
          e.stopImmediatePropagation();
          if (e.cancelable) e.preventDefault();
        }
      },
      { capture: true, passive: false },
    );
  document.documentElement.style.touchAction = "none";
  for (const el of document.querySelectorAll(
    "button.back,button.backbtn,#back,[onclick*='mini-back']",
  ))
    el.style.display = "none";
  document.addEventListener(
    "DOMContentLoaded",
    () => frameElement?.dispatchEvent(new Event("koopbereit")),
    { once: true },
  );
  window.KoopStart = (s, id) => {
    wire = s;
    player = s.role === "host" ? 1 : 2;
    if(s.team)window.DuoClock.seite=n=>{player=n;down.clear();for(const el of targets()){delete el.dataset.partner;if(!window.DuoClock.turn && owner(el) && owner(el)!==player)el.dataset.partner="true"}};
    if (!window.DuoClock.turn)
      for (const el of targets()) {
        const p = owner(el);
        if (p && p !== player) el.dataset.partner = "true";
      }
    const role = document.createElement("div");
    role.style.cssText =
      "position:fixed;top:0;left:50%;transform:translateX(-50%);z-index:2147483645;font:600 12px system-ui;background:#07172cee;color:white;border-radius:0 0 12px 12px;padding:5px 11px;pointer-events:none;white-space:nowrap;transition:opacity .4s";
    document.body.append(role);
    const entry = parent.MixCatalog.find((g) => g.s === key);
    let ruhe;
    // Das Schild liegt über dem Titel: es zeigt sich kurz am Anfang und solange jemand fehlt.
    const label = () => {
      const wartet = paused || remoteAway;
      role.textContent = wartet
        ? "Pause · Warte auf Partner"
        : s.team ? "Dein Team · Spieler " + player : "Du bist Spieler " + player;
      role.style.opacity = 1;
      clearTimeout(ruhe);
      if (!wartet) ruhe = setTimeout(() => (role.style.opacity = 0), 5000);
    };
    let connected = false,
      timer,
      last = 0,
      received = 0;
    function presence() {
      paused = !connected || document.hidden;
      if (connected) s.send({ t: "away", v: paused, n: last });
      if (paused) {
        down.clear();
        if (player === 1)
          queue.splice(0, queue.length, [1, -2, 2, 0, 0], [2, -2, 2, 0, 0]);
      }
      label();
    }
    addEventListener("blur", () => {
      down.clear();
      submit([-2, 2, 0, 0]);
    });
    document.addEventListener("visibilitychange", presence);
    s.onStatus((st) => {
      connected = st === "connected";
      presence();
      if (!connected || timer) return;
      const tip = document.createElement("div");
      tip.textContent = entry.controls[player - 1].replace(
        /, (Beschriftung )?gedreht|Beschriftung gedreht; /g,
        "",
      );
      tip.style.cssText =
        "position:fixed;bottom:8%;left:5%;width:90%;background:#0b1931eb;color:white;font:600 14px/1.35 system-ui;border-radius:15px;padding:12px;pointer-events:none;z-index:2147483644;box-sizing:border-box";
      document.body.append(tip);
      setTimeout(() => tip.remove(), 2600);
      if (player === 1 && !s.team)
        timer = setInterval(() => {
          if (paused || remoteAway || last - received >= 12) return;
          const a = queue.splice(0);
          const packet = { t: "tick", n: ++last, a };
          recent.set(last, packet);
          s.send(packet);
          a.forEach(apply);
          tick();
        }, 1000 / 30);
      else timer = true;
    });
    s.onMessage((m) => {
      if (m?.t === "away") {
        remoteAway = !!m.v;
        if (remoteAway && player === 1)
          queue.push([1, -2, 2, 0, 0], [2, -2, 2, 0, 0]);
        if (player === 1 && !remoteAway && Number.isInteger(m.n)) {
          // Nach einer Unterbrechung die noch nicht bestätigten Schritte nachreichen.
          for (const packet of recent.values())
            if (packet.n > m.n) s.send(packet);
          if (m.n === last) {
            received = last;
            recent.clear();
          }
        }
        if (player === 2 && !remoteAway) s.send({ t: "resume", n: last });
        label();
        return;
      }
      if (player === 1 && !s.team) {
        if (
          m?.t === "key" &&
          Array.isArray(m.a) &&
          m.a.length === 4 &&
          queue.length < 64
        )
          queue.push([2, ...m.a]);
        if (
          (m?.t === "ack" || m?.t === "resume") &&
          Number.isInteger(m.n) &&
          m.n <= last
        ) {
          received = Math.max(received, m.n);
          for (const n of recent.keys()) {
            if (n <= received) recent.delete(n);
            else if (m.t === "resume") s.send(recent.get(n));
          }
        }
      } else if (
        m?.t === "tick" &&
        m.n === last + 1 &&
        Array.isArray(m.a) &&
        m.a.length <= 64
      ) {
        last = m.n;
        for (const a of m.a) if (Array.isArray(a)) apply(a);
        tick();
        if(!s.team)s.send({ t: "ack", n: last });
      }
    });
  };
})();
