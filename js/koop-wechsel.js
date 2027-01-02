// Die erste Seite hält den Datenkanal. Jeder weitere Spielstand bekommt eine eigene Runden-ID.
// Ist die erste Seite die Spieleseite (js/arcade-team.js), bleibt die Verbindung auch nach einem Spiel
// bestehen: «Zurück» führt beide in die Auswahl, das nächste Spiel startet ohne Code.
(() => {
  "use strict";
  const duelle = { wort: "/wort-des-tages", bruecke: "/wortbruecke", racer: "/neon-racer", sprung: "/neon-jump" };
  const games = {
    dungeon: ["Neon Dungeon", "dHostBtn", "dCode", "dJoinBtn", "💎"],
    wildnis: ["Neon Wildnis", "coopHost", "coopCode", "coopJoin", "🌲"],
    park: ["Neon-Park", "bHost", "iCode", "bJoin", "🎢"],
    sprung: ["Neon Jump · Klassiker", null, null, null, "⚡"],
    racer: ["Neon Racer", null, null, null, "🏁"],
    bruecke: ["Wortbrücke", null, null, null, "B"],
    wort: ["Wort des Tages", null, null, null, "W"],
    versteck: ["Versteck dich 3D", null, null, null, "🌴"],
    schnippkick: ["Schnippkick", null, null, null, "🎯"],
    tischkicker: ["Tischkicker", null, null, null, "⚽"],
    kaefigkick: ["Käfigkick", null, null, null, "🥅"],
    cityempire: ["City Empire", null, null, null, "🏙️"],
    kritzelblitz: ["Kritzelblitz", null, null, null, "✏️"],
    minigolf: ["Alpengolf", null, null, null, "⛳"],
    lebenspfad: ["Lebenspfad", null, null, null, "🎲"],
    traumhaus: ["Traumhaus", "hostBtn", "mpCode", "joinBtn", "🏡"],
    flug: ["Neon-Flug", "hostBtn", "roomInput", "joinForm", "✈"],
    orbital: ["Aether Run · Orbitalduell", "hostBtn", "roomInput", "joinForm", "◎"],
    survivor: ["Neon Survivor", "mpMakeBtn", "mpCodeIn", "mpGoBtn", "⚔"],
    tempel: ["Tempel der Zwei", "bRaum", "codeFeld", "beitritt", "◇"],
    zusammen: ["Tempel der Zwei · Klassiker", "tHostBtn", "tCode", "tJoinBtn", "◇"],
  };
  const initial = location.pathname
    .split("/")
    .pop()
    .replace(/^(neon-)|(-kampagne)?(\.html)?$/g, "");
  const gruppenraum = initial === "versteck" && parent === window && document.body.hasAttribute("data-gruppenraum");
  const zentrale = gruppenraum || initial === "spiele" || initial === "spiele-duell";
  // Spiele mit eigener Netzwerklogik erhalten eine einmalige Einladung pro Runde.
  // Der gemeinsame Kanal bleibt währenddessen für Wechsel und Rückkehr offen.
  const eigene = {
    rallye: ["/prisma-rallye", "Prisma Rallye", "🏎️"],
    jump: ["/neon-jump-kampagne", "Neon Jump", "⚡"],
    wacht: ["/nexus-wacht", "Nexus-Wacht", "🛡️"],
    kaltfront: ["/kaltfront", "Kaltfront", "❄️"],
    rift: ["/rift-rush", "Rift Rush", "🥊"],
    menschheit: ["/menschheit", "Menschheit", "🌍"],
  };
  if (zentrale) for (const [key, [,name,icon]] of Object.entries(eigene))
    games[key] = [name, null, null, null, icon];

  function einladung(key) {
    if (key === "menschheit")
      return Array.from(crypto.getRandomValues(new Uint8Array(32)), n => n.toString(16).padStart(2,"0")).join("");
    const alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ";
    return Array.from(crypto.getRandomValues(new Uint32Array(key === "rift" ? 6 : 4)), n => alphabet[n % alphabet.length]).join("");
  }
  function gueltig(key, id) {
    const [runde, code, ...rest] = id.split(":");
    if (rest.length || !/^[gh]\d{1,10}-\d{1,10}$/.test(runde)) return false;
    if (!Object.hasOwn(eigene,key)) return code === undefined;
    if (key === "menschheit") return /^[a-f0-9]{64}$/.test(code || "");
    return (key === "rift" ? /^[A-HJ-NP-Z]{6}$/ : /^[A-HJ-NP-Z]{4}$/).test(code || "");
  }
  const kampagnen={rallye:"PrismaRallye",jump:"NeonJump",wacht:"NexusWacht"};
  const vierer=new Set(["wacht","kaltfront","jump","rallye","rift","lebenspfad","traumhaus"]);
  function spielAdresse(o) {
    const url = path(o.key) + ".html";
    if((o.tisch && o.key==="traumhaus") || Object.hasOwn(kampagnen,o.key))return url+"?duo=1";
    if (!o.tisch && !Object.hasOwn(eigene,o.key))
      return url + "?duo=1&seed=" + o.id.slice(1).split("-")[0] + (o.key === "orbital" ? "&pvp=1" : "");
    const code = o.id.split(":")[1];
    if (o.key === "menschheit") {
      if (localStorage.getItem("menschheit.offline") === "1") throw Error();
      if (o.incoming) return url + "#raum=" + code;
      sessionStorage.setItem("arcadeNeueStadt", code);
      return url + "#neue-stadt";
    }
    if (!o.incoming) return url + "?gastgeber=" + code;
    return url + (o.key === "rift" ? "?sofort=1#raum=" : "?raum=") + code;
  }
  const minis = new Set();
  for (const { s, n, e } of window.MixCatalog || []) {
    if (!/^[a-z-]+$/.test(s)) continue;
    minis.add(s);
    games[s] = [n, null, null, null, e];
  }
  function path(key) {
    if (Object.hasOwn(eigene,key)) return eigene[key][0];
    if (key === "schnippkick" || key === "tischkicker" || key === "kaefigkick") return "/" + key;
    if (key === "cityempire") return "/city-empire";
    if (key === "orbital") return "/neon-flug";
    if (Object.hasOwn(duelle, key)) return duelle[key];
    return minis.has(key)
      ? "/minispiele/" + key
      : ["traumhaus", "lebenspfad", "versteck", "minigolf", "kritzelblitz"].includes(key)
        ? "/" + key
        : key === "tempel"
          ? "/tempel-kampagne"
          : "/neon-" + key;
  }
  const api = window.MP;
  if ((!api && !gruppenraum) || (!zentrale && !Object.hasOwn(games, initial))) return;
  if (
    parent !== window &&
    new URLSearchParams(location.search).get("duo") === "1"
  ) {
    // Der Raum steht schon: die Wege zu zweit auf der Startkarte wären hier überflüssig.
    const css = document.createElement("style");
    css.textContent = "[data-zweit]{display:none!important}";
    document.head.append(css);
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
  // Für die Spieleseite: Spiel vorschlagen, Auswahl öffnen, Partnername für die Anzeige.
  window.KoopRaum = {
    partner: "",
    get spiel() {
      return current?.spiel() || "";
    },
    schluessel: (href) => {
      const ziel = new URL(href, location.href).pathname.replace(/\.html$/, "");
      return Object.keys(games).find(k => path(k) === ziel);
    },
    titel: (key) => (Object.hasOwn(games, key) ? games[key][0] : ""),
    vorschlag: (key) => current?.vorschlag(key),
    auswahl: (nurMinis) => current?.auswahl(nurMinis),
  };
  // «‹ Andere Spiele» im Menü eines Spiels (data-koop-menue) ist ein gewöhnlicher Link zur Spieleseite.
  // Seid ihr hier über einen Raum-Code verbunden, öffnet er die gemeinsame Auswahl und ihr bleibt zusammen.
  document.addEventListener("click", (e) => {
    if (!e.target.closest?.("[data-koop-menue]") || !current?.verbunden()) return;
    e.preventDefault();
    current.auswahl();
  });
  window.KoopAnbinden = (wire) => {
    current?.dispose();
    current = room(wire, () => wire.retire?.());
    return current;
  };
  if(gruppenraum){
    window.KoopRaum.tischcode=einladung;
    window.KoopRaum.vierer=key=>vierer.has(key);
    window.KoopRaum.tische=(key,ids)=>{
      if(!vierer.has(key)||ids.length<2||ids.length===2&&!Object.hasOwn(kampagnen,key))return null;
      // Fünf Personen werden zu 3+2 statt 4+1.
      const tische=[];
      for(let i=0;i<ids.length;){
        const n=ids.length-i===5?3:Math.min(4,ids.length-i);
        tische.push({code:einladung(key),ids:ids.slice(i,i+n)});
        i+=n;
      }
      return tische;
    };
    window.KoopRaum.spiele=Object.entries(games).map(([key,[name]])=>({key,name}));
    return;
  }
  if (initial === "spiele-duell") return; // Die Lobby bindet ihren Kanal selbst an.
  window.MP = Object.create(api);
  for (const name of initial === "traumhaus"
    ? ["mehrHost", "joinMehr"]
    : ["host", "join", "quick", "hostPublic", "_hostFixed"]) {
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
      if (wire.gaeste)
        wire.onMessage((m) => {
          if (m?.t === "__da" || m?.t === "__weg") current?.roster?.();
        });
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
    // Nur die Spielleitung hält den vollständigen Stadtstand. Bei der Rückkehr
    // darf auch der Gast das Spiel auswählen, ohne die Rollen zu tauschen.
    let stadtRolle;
    const gruppe=wire.gruppe;
    function zurGruppe(){
      if(!disposed)wire.zurGruppe();
    }
    const root = document.createElement("div");
    root.id = "koopWechsel";
    const ui = root.attachShadow({ mode: "open" });
    ui.innerHTML = `<style>
      :host{all:initial;position:fixed;top:33%;right:env(safe-area-inset-right,0px);z-index:2147483646;color:#ebf9ff;font:15px/1.45 system-ui,sans-serif;letter-spacing:normal;text-align:left}
      *{box-sizing:border-box}button{font:600 15px system-ui;color:inherit;cursor:pointer;border:1px solid #88c3ff45;background:#182941;border-radius:13px;padding:12px;min-height:45px;touch-action:manipulation}
      button:hover,button:focus-visible{background:#26455c;outline:2px solid #7ff3ea}
      #open{padding:5px 9px;border-radius:14px 0 0 14px;font-size:10px;background:#08172de8;color:#96fff1;box-shadow:0 3px 15px #020b244d}
      #open b{display:block;font-size:21px;line-height:1}
      :host(.stift){top:max(12px,env(safe-area-inset-top,0px))}
      :host(.mini){top:env(safe-area-inset-top,0px)}
      :host(.mini) #open{display:flex;align-items:center;gap:6px;min-height:36px;padding:4px 12px;border-radius:0 0 0 14px;font-size:13px}
      :host(.mini) #open b{font-size:16px}
      :host(.mini) #open[hidden]{display:none}
      #dreh{display:none;position:fixed;left:20px;top:0;bottom:0;width:calc(50vw - 27dvh - 40px);max-width:190px;align-items:center;margin:0;color:#9fb6d6;pointer-events:none}
      @media(orientation:landscape) and (max-height:500px){:host(.mini) #dreh{display:flex}}
      #heim{background:#22364f;justify-content:center}#allein{background:transparent;color:#c2ccdf}
      dialog{margin:auto;width:min(355px,94vw);max-height:90dvh;overflow:auto;background:linear-gradient(145deg,#172944,#080f21 80%);color:#f6f8ff;border:1px solid #92dcff50;border-radius:24px;padding:20px;box-shadow:0 20px 90px #0009}
      dialog::backdrop{background:#02091eb3}
      small{font:bold 11px system-ui;letter-spacing:2px;color:#80f7de}h2{font:bold 22px system-ui;margin:8px 0}p{color:#c2ccdf;margin:0 0 14px}
      section{display:grid;gap:7px;overflow-y:auto;max-height:49dvh;overscroll-behavior:contain}section h3{font-size:12px;letter-spacing:1px;color:#9bdedd;margin:8px 0 2px}section button{text-align:left;display:flex;align-items:center;gap:13px}i{font:21px system-ui;color:#8ff8e2;width:24px;text-align:center}
      #yes{background:#7af6df;color:#092938;justify-content:center}#back{width:100%;margin-top:9px;background:transparent}
      dialog.wahl{width:min(480px,96vw);padding:15px}
      .wahl section{grid-template-columns:repeat(2,minmax(0,1fr));max-height:46dvh}
      .wahl section h3{grid-column:1/-1}
      .wahl section button{font-size:13px;padding:9px 6px;gap:5px;hyphens:auto;overflow-wrap:anywhere}
      .wahl section i{flex:none;width:21px;font-style:normal;font-size:18px}
      footer{display:flex;gap:7px}
      footer button{flex:1;padding:8px;margin-top:9px;font-size:14px}
      #schnell{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}
      #schnell button{padding:8px;background:#124742;border-color:#43bca2;font-size:14px}
      #schnell input[type=search],#schnell label,#schnell button:only-of-type{grid-column:1/-1}
      #schnell input[type=search]{width:100%;font:16px system-ui;background:#08152a;color:white;border:1px solid #719ab6;border-radius:12px;padding:10px}
      #schnell label{display:flex;align-items:center;gap:8px;min-height:38px;cursor:pointer;font-size:14px}
      #schnell input[type=checkbox]{width:20px;height:20px;accent-color:#7af6df}
      .wahl p{margin-bottom:8px;font-size:13px}
      .wahl h2{margin:3px 0}
      @media(max-height:540px){.wahl section{max-height:none}.wahl small,.wahl p{display:none}}
    </style><button id="open" aria-label="Spiel wechseln"><b>⇄</b>Spiel</button><div id="dreh">Hochkant ist das Spielfeld grösser.</div>
    <dialog aria-labelledby="heading"><small></small><h2 id="heading"></h2><p></p><div id="schnell"></div><section></section><footer><button id="back">Zurück</button></footer></dialog>`;
    document.documentElement.append(root);
    const fit = () => active?.fit?.();
    addEventListener("resize", fit);
    addEventListener("message", ausDemSpiel);
    if (zentrale) addEventListener("popstate", zurueck);
    const el = (s) => ui.querySelector(s),
      dialog = el("dialog"),
      tab = el("#open");
    let game = initial,
      titel = "",
      hoehe = 0,
      wunsch = "",
      id = "",
      active = null,
      offer = null,
      timer,
      verlust,
      hello,
      compatible = false,
      sofort = false,
      zuletzt = {}, // welches Spiel wann zu Ende ging
      disposed = false;
    function send(op, token = id, key = game) {
      wire.send({ t: tag, op, id: token, key });
    }
    const wer = () => window.KoopRaum.partner || "Dein Partner";
    function screen(title, detail, back = "Zurück") {
      el("small").textContent = zentrale ? "ZU ZWEIT" : "KOOP · RAUM " + wire.code;
      el("h2").textContent = title;
      el("p").textContent = detail;
      el("#heim")?.remove();
      dialog.classList.remove("wahl");
      dialog.scrollTop = 0;
      el("#schnell").replaceChildren();
      el("section").replaceChildren();
      el("section").scrollTop = 0;
      delete dialog.dataset.verlust;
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
      return b;
    }
    function cancel(note, notify = true) {
      if(gruppe){
        if(note)wire.fehler(note);
        zurGruppe();
        return;
      }
      if (offer) {
        if (notify) send("cancel", offer.id, offer.key);
        offer.frame?.remove();
        offer = null;
      }
      clearTimeout(timer);
      if (note)
        screen(
          note,
          "Ihr bleibt bei " + (games[game]?.[0] || "der Spielauswahl") + ".",
        );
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
    function auswahl(nurMinis) {
      if(gruppe)return zurGruppe();
      if (!compatible || wire.status !== "connected") {
        screen(
          "Verbindung wird geprüft",
          "Beide brauchen die aktuelle Spielversion.",
        );
        return;
      }
      if (offer) return;
      const laeuft = active || !zentrale;
      screen(laeuft ? "Spiel wechseln" : "Was spielt ihr?",
        laeuft ? "Die Runde endet erst, wenn das neue Spiel bei beiden geladen ist." : "Ihr startet zusammen.",
        laeuft ? "Weiterspielen" : "Zurück");
      dialog.classList.add("wahl");
      const schnell = el("#schnell");
      const liste = Object.keys(games).filter(k => k !== game && (!nurMinis || minis.has(k)));
      function direkt(text, key) {
        const b = document.createElement("button");
        b.textContent = text;
        b.onclick = () => propose(key || liste[Math.floor(Math.random() * liste.length)]);
        schnell.append(b);
      }
      if (liste.includes(zuletzt.key)) direkt("↩ " + games[zuletzt.key][0], zuletzt.key);
      if (liste.length) direkt("⚄ Zufallsspiel");
      const suche = document.createElement("input");
      suche.type = "search";
      suche.placeholder = "Spiel suchen";
      suche.setAttribute("aria-label", suche.placeholder);
      schnell.append(suche);
      if (laeuft) {
        const label = document.createElement("label"), an = document.createElement("input");
        an.type = "checkbox";
        an.checked = sofort;
        an.onchange = () => { sofort = an.checked; };
        label.append(an, "In diesem Raum sofort mitwechseln");
        schnell.append(label);
      }
      const normal = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]/g, "");
      function zeige() {
        const feld = el("section"), q = normal(suche.value);
        feld.replaceChildren();
        feld.scrollTop = 0;
        const zuerst = nurMinis || minis.has(game);
        for (const mini of nurMinis ? [true] : [zuerst, !zuerst]) {
          const treffer = liste.filter(k => minis.has(k) === mini &&
            (!q || normal(games[k][0]).includes(q) || normal(k).includes(q)));
          if (!treffer.length) continue;
          const heading = document.createElement("h3");
          heading.textContent = mini ? "MINISPIELE" : "ABENTEUER & DUELLE";
          feld.append(heading);
          for (const key of treffer)
            option(games[key][0].replace("Elfmeterschiessen", "Elfmeter\u00adschiessen") + (Object.hasOwn(duelle, key) ? " · Duell" : ""), () => propose(key), key);
        }
        if (!feld.children.length) feld.textContent = "Kein Spiel gefunden.";
      }
      if (zentrale && active) {
        const zurLobby = document.createElement("button");
        zurLobby.id = "heim";
        zurLobby.textContent = "Zum Spielraum";
        zurLobby.onclick = () => { send("leave"); heim(); };
        el("footer").prepend(zurLobby);
      }
      suche.oninput = zeige;
      zeige();
    }
    if(gruppe){
      tab.textContent=wire.wechseln?"⇄ Spiel":"‹ Gruppe";
      tab.setAttribute("aria-label",wire.wechseln?"Spiel wechseln":"Zur Gruppe");
    }
    tab.onclick = () => auswahl();
    // Führt das Menü des Spiels selbst zur Auswahl (data-koop-menue), liegt kein zweiter Knopf über dem Bild.
    function tabZeigen() {
      let eigenes = false;
      try {
        eigenes = !!(active ? active.frame.contentDocument : document).querySelector("[data-koop-menue]");
      } catch {}
      tab.hidden = gruppe ? !active : (zentrale && !active) || (!zentrale && eigenes);
    }
    function arm(frist = 45000) {
      clearTimeout(timer);
      timer = setTimeout(() => cancel("Zeit abgelaufen"), frist);
    }
    function propose(key) {
      const token =
        (host ? "h" : "g") +
        crypto.getRandomValues(new Uint32Array(2)).join("-") +
        (Object.hasOwn(eigene,key) ? ":" + einladung(key) : "");
      offer = { key, id: token };
      arm();
      screen(
        games[key][0],
        zentrale && !active
          ? wer() + " kommt dazu …"
          : "Warte auf die Zusage deines Partners …",
        "Abbrechen",
      );
      if (initial === "spiele" && !active && !minis.has(key))
        option("Lieber allein spielen", () => {
          cancel();
          location.href = path(key) + ".html";
        }).id = "allein";
      send("offer", token, key);
    }
    function prepare(o) {
      if (o.frame) return;
      screen(
        games[o.key][0],
        "Das Spiel lädt auf beiden Geräten …",
        "Abbrechen",
      );
      arm(minis.has(o.key) ? 45000 : 120000); // grosse Spiele laden auf langsamen Handys lange
      const f = (o.frame = document.createElement("iframe"));
      f.title = games[o.key][0];
      f.allow = "autoplay; fullscreen; microphone 'none'";
      f.style.cssText =
        "position:fixed;inset:0;width:100%;height:100%;border:0;z-index:2147483644;background:#091329;opacity:0;pointer-events:none";
      f.inert = true;
      f.addEventListener("load", () => {
        // Die Tempel-Kampagne lädt dieses Modul nicht und meldet sich darum nicht selbst.
        if (!o.session) f.dispatchEvent(new Event("koopbereit"));
        // Lädt sich ein Spiel selbst neu, beginnt die Runde bei beiden neu. Verlässt es seine Seite, gehen beide in
        // die Auswahl. Die Frist schützt vor Spielen, die sich gleich nach dem Start neu laden: endlose Runden.
        else if (o.geladen && active === o) {
          let seite = "";
          try {
            seite = f.contentWindow.location.pathname.replace(/\.html$/, "");
          } catch {}
          if (seite === path(o.key) && Date.now() - o.seit > 5000) nochmal();
          else o.session.close();
        }
        o.geladen = true;
      });
      f.addEventListener(
        "koopbereit",
        () => {
          if (offer !== o || o.session) return;
          try {
            const w = f.contentWindow,
              d = w.document;
            if (
              (!Object.hasOwn(eigene,o.key) && !w.MP && o.key !== "versteck" && o.key !== "minigolf" && o.key !== "schnippkick" && o.key !== "tischkicker" && o.key !== "kaefigkick" && o.key !== "cityempire" && o.key !== "kritzelblitz" && !minis.has(o.key) && !Object.hasOwn(duelle, o.key)) ||
              w.location.pathname.replace(/\.html$/, "") !== path(o.key)
            )
              throw Error();
            const s = (o.session = channel(o));
            // «Alle Spiele» im Spiel führt beide zurück, andere Seiten öffnen sich daneben.
            d.addEventListener(
              "click",
              (e) => {
                const a = e.target.closest?.("a[href]");
                if (!a || a.target === "_blank" || /^(#|javascript:)/.test(a.getAttribute("href"))) return;
                e.preventDefault();
                if (!/^\/(mini)?spiele(\/|\.html|$)/.test(new URL(a.href).pathname))
                  window.open(a.href, "_blank", "noopener");
                else if (zentrale && !a.hasAttribute("data-koop-menue")) s.close();
                else auswahl();
              },
              true,
            );
            // Die feste Fusszeile lag im Spielfeld. Sie steht auch unten auf der Spieleseite.
            const css = d.createElement("style");
            css.textContent = "#aban-recht{display:none!important}";
            d.head.append(css);
            if((o.tisch && o.key==="traumhaus") || Object.hasOwn(kampagnen,o.key)){
              // Die Kampagnen nutzen den Gruppenkanal direkt, auch bei vier Geräten.
              const tisch = o.tisch || o.id.split(":")[1];
              const anschluss = o.tisch ? wire.mehr : () => s;
              w.MP.host=w.MP.mehrHost=w.MP.joinMehr=anschluss;
              if (!o.tisch) {
                // Der einzige Gast ist Sitz 1. Die Partei-ID bleibt im äußeren Kanal.
                s.code=tisch;
                s.gaeste=()=>s.status==="connected" ? [1] : [];
                s.sendAn=(k,d)=>{ if(k===1)s.send(d); };
                s.sendFastAn=(k,d)=>{ if(k===1)s.sendFast(d); };
                s.sendAusser=(k,d)=>{ if(k!==1)s.send(d); };
                s.sendFastAusser=(k,d)=>{ if(k!==1)s.sendFast(d); };
              }
              if(o.key==="traumhaus"){
                css.textContent+="#mpEinladung,#mpCodeShow{display:none!important}";
                const zeile=d.getElementById("mpLobby").firstChild;
                if(zeile?.nodeType===3)zeile.textContent="Deine Gruppe";
                if(o.incoming)d.getElementById("mpCode").value=o.tisch;
                d.getElementById(o.incoming?"joinBtn":"hostBtn").click();
              }else{
                const spiel=w[kampagnen[o.key]];
                // Der Raum ist schon verbunden. Ein zweiter Einladungslink würde
                // zu einer anderen Sitzung führen.
                css.textContent+=".r-code,.r-raumcode{display:none!important}";
                const menue=d.getElementById("menue");
                const vereinfachen=()=>{
                  if(!menue.querySelector(".r-code,.r-raumcode"))return;
                  for(const b of menue.querySelectorAll("button span")){
                    if(["Einladen","QR-Code"].includes(b.textContent.trim()))
                      b.closest("button").remove();
                  }
                  for(const p of menue.querySelectorAll("p"))
                    if(p.textContent.startsWith("Schick den Code."))p.textContent="Die Gruppe verbindet sich …";
                };
                new w.MutationObserver(vereinfachen).observe(menue,{childList:true,subtree:true});
                spiel.frage[o.incoming?"raum":"gastgeber"]=tisch;
                spiel.nachOeffnen();
              }
            }else if(o.tisch || Object.hasOwn(eigene, o.key)) {
              // Das Spiel baut seine eigene Verbindung auf. Der Rahmen steuert nur den Wechsel.
            } else if (Object.hasOwn(duelle, o.key)) {
              duell(o, w, s);
            } else if (minis.has(o.key) || o.key === "lebenspfad" || o.key === "versteck" || o.key === "minigolf" || o.key === "schnippkick" || o.key === "tischkicker" || o.key === "kaefigkick" || o.key === "cityempire" || o.key === "kritzelblitz") {
              if (initial === "spiele-duell" && w.MiniSound?.bus) {
                w.MiniSound.bus.music = 0;
                w.MiniSound.bus.mix();
              }
              w.KoopStart(s, o.id);
            } else {
              w.MP.host = w.MP.join = () => s;
              if (o.key === "traumhaus")
                w.MP.mehrHost = w.MP.joinMehr = () => s;
              const [, make, input, join] = games[o.key];
              if (o.key === "orbital" && d.getElementById("flightMode").value !== "duel") {
                cancel("Das Orbitalduell braucht die 3D-Ansicht");
                return;
              }
              if (o.key === "tempel") {
                // Der Raum steht schon: hier bleibt nur der Hinweis, wer das Level wählt.
                css.textContent +=
                  "#bOnline,#bLokal,#online .zu,#online>:not(header):not(#netzText){display:none!important}";
                d.getElementById("bOnline").click();
              }
              if (s.role === "host") d.getElementById(make).click();
              else {
                const field = d.getElementById(input);
                field.value = wire.code;
                field.dispatchEvent(new w.Event("input", { bubbles: true }));
                const button = d.getElementById(join);
                if (button.tagName === "FORM") button.requestSubmit();
                else button.click();
              }
            }
            if(o.tisch)return activate(o);
            if (!Object.hasOwn(eigene,o.key) && !s.listeners.length) throw Error();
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
      if (minis.has(o.key)) {
        // Identische Spielfeldabmessungen auch bei zwei verschiedenen Geräten.
        o.fit = () => {
          // Hochkant bleibt oben ein Streifen für «Spiel»: der Knopf lag sonst auf Karten und Feldern.
          // Quer ist neben dem Spielfeld Platz, dort zählt jede Zeile in der Höhe.
          const leiste = innerWidth > innerHeight * 1.05 ? 0 : 40;
          const scale = Math.min(innerWidth / 390, (innerHeight - leiste) / 720);
          f.style.width = "390px";
          f.style.height = "720px";
          f.style.transformOrigin = "top left";
          f.style.transform =
            "translate(" +
            (innerWidth - scale * 390) / 2 +
            "px," +
            (leiste + (innerHeight - leiste - scale * 720) / 2) +
            "px) scale(" +
            scale +
            ")";
        };
        o.fit();
      }
      try { f.src = spielAdresse(o); }
      catch { return cancel("Für Menschheit die Online-Verbindung und den Browserspeicher aktivieren."); }
      document.documentElement.append(f);
    }
    // Beide Geräte rechnen ihre eigene Runde. Übertragen werden nur Zahlen, keine Lösungswörter.
    function duell(o, w, s) {
      const wort = o.key === "wort" || o.key === "bruecke", rennen = o.key === "racer";
      const bar = document.createElement("div"), stand = document.createElement("span");
      bar.style.cssText = "position:fixed;inset:0 0 auto;height:46px;display:flex;align-items:center;justify-content:center;gap:8px;padding:0 6px;background:#101831;color:#fff;font:bold 13px system-ui";
      stand.style.cssText = "min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap";
      const aktion = document.createElement("button");
      aktion.style.cssText = "flex:none;min-height:40px;padding:4px 10px;font-size:13px;background:#8ff4de;color:#092337";
      bar.append(stand, aktion);
      const f = o.frame;
      f.style.top = "46px";
      f.style.height = "calc(100% - 46px)";
      let ich, er, start = false, fertig = false, aufgabe = false;
      const aufgeben = () => {
        if (ich?.ende) return;
        if (!aufgabe) {
          aufgabe = true;
          aktion.textContent = "Aufgeben?";
          w.setTimeout(() => {
            aufgabe = false;
            if (!ich.ende) aktion.textContent = "Passen";
          }, 3000);
          return;
        }
        w.duellStopp?.();
        f.inert = true;
        melden({ wert: -1, ende: true });
      };
      aktion.onclick = aufgeben;
      aktion.textContent = "Passen";
      const kurz = x => !x ? "…" : x.wert < 0 ? "–" : wort ? x.zahl + (x.ende ? (x.wert ? " ✓" : " ×") : "") :
        rennen ? x.zahl + " m" + (x.ende && x.wert >= 0 ? " · " + Math.floor(x.wert % 2000000 / 100000) + " Tore" : "") : x.ende ? ((100000000 - x.wert) / 100).toFixed(2) + " s" : x.zahl + "/3";
      function zeichne() {
        if (active !== o || fertig) return;
        const ende = ich.ende && er?.ende;
        const punkte = "Du " + kurz(ich) + "  ·  " + wer().slice(0, 10) + " " + kurz(er);
        stand.textContent = punkte;
        if (ich.ende) {
          aktion.hidden = true;
          if (!ende) stand.textContent = "Warte auf " + wer() + " · " + kurz(ich);
        }
        if (!ende) return;
        fertig = true;
        if (!offer) {
          screen(ich.wert === er.wert ? "Unentschieden" : ich.wert > er.wert ? "Du gewinnst!" : wer() + " gewinnt!", punkte, "Ergebnis ansehen");
          option("Revanche", () => propose(o.key));
          option("Spiel wechseln", () => auswahl()).id = "wechseln";
        }
        aktion.hidden = false;
        aktion.textContent = "Revanche";
        aktion.onclick = () => propose(o.key);
      }
      function melden(x) {
        if (ich?.ende || !start || active !== o) return;
        ich = { wert: x.wert, zahl: x.zahl || 0, ende: !!x.ende };
        s.send(ich);
        zeichne();
      }
      s.onMessage(x => {
        if (er?.ende || !Number.isSafeInteger(x?.wert) || !Number.isSafeInteger(x.zahl) || typeof x.ende !== "boolean") return;
        er = x;
        zeichne();
      });
      s.onStatus(st => {
        if (st !== "connected") return;
        if (start) return s.send(ich);
        start = true;
        ui.append(bar);
        o.bar = bar;
        w.duellStand = melden;
        melden({wert:0});
        w.duellStart?.();
      });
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
        // Auf der Spieleseite ist Gastgeber, wer das Spiel antippt: ihr spielt in seiner Welt.
        role: o.key === "cityempire" && stadtRolle
          ? stadtRolle
          : zentrale ? (o.incoming ? "join" : "host") : wire.role,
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
          if (active !== o) return;
          send("leave");
          if (zentrale) return heim();
          wire.close();
          leave();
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
        wire.lockPair?.();
        if (zentrale) {
          titel = document.title;
          hoehe = scrollY;
          history.pushState({ koop: o.key }, ""); // «Zurück» am Handy führt in die Auswahl
        } else retire();
        document.documentElement.style.background = "#081226";
        document.documentElement.style.overflow = "hidden";
        window.dispatchEvent(new Event("koopwechsel"));
        document.body.inert = true;
        document.body.style.display = "none";
      } else {
        const old = active;
        active = null;
        if (old.key === "traumhaus")
          old.frame.contentWindow.dispatchEvent(new Event("koopwechsel"));
        old.bar?.remove();
        old.frame.remove();
      }
      o.fit?.();
      if (game !== o.key && Object.hasOwn(games, game)) zuletzt = { key: game, um: Date.now() };
      if (o.key === "cityempire") stadtRolle = o.session.role;
      game = o.key;
      id = o.id;
      active = o;
      o.seit = Date.now();
      offer = null;

      o.frame.inert = false;
      o.frame.style.opacity = "1";
      o.frame.style.pointerEvents = "auto";
      document.title = (games[game]?.[0] || "der Spielauswahl") + ((Object.hasOwn(duelle, game) || minis.has(game) || game === "orbital" || game === "versteck" || game === "minigolf" || game === "schnippkick" || game === "tischkicker" || game === "kaefigkick") ? " · Duell" : " · Koop");
      root.classList.toggle("mini", minis.has(game));
      root.classList.toggle("stift", game==="kritzelblitz");
      tabZeigen();
      dialog.close();
      o.frame.focus();
      if((gruppenraum||initial==="spiele-duell")&&minis.has(game)&&host){
        const mini=o.frame.contentWindow.MiniMix;
        if(mini){
          const fertig=mini.finish;
          mini.finish=sieg=>{
            if(active===o){
              if(gruppenraum)dispatchEvent(new CustomEvent("partyresultat",{detail:{key:o.key,sieg}}));
              else if([0,1,2].includes(sieg))dispatchEvent(new CustomEvent("duoErgebnis",{
                detail:{spiel:o.key,sieg:sieg&&o.incoming?3-sieg:sieg}
              }));
            }
            return fertig.call(mini,sieg);
          };
        }
      }
      o.session.update("connected");
      if (zentrale) dispatchEvent(new CustomEvent("koopstand"));
    }
    // Nur auf der Spieleseite: Spiel schliessen, verbunden bleiben.
    function heim(note = "") {
      if (!active) return;
      const old = active;
      zuletzt = { key: old.key, um: Date.now() };
      active = null;
      game = initial;
      id = "";
      clearTimeout(timer);
      offer?.frame?.remove();
      offer = null;
      try {
        old.frame.contentWindow.dispatchEvent(new Event("koopwechsel"));
      } catch {}
      old.bar?.remove();
      old.frame.remove();
      document.body.inert = false;
      document.body.style.display = "";
      document.documentElement.style.background = "";
      document.documentElement.style.overflow = "";
      document.title = titel;
      tab.hidden = true;
      if (dialog.open) dialog.close();
      scrollTo({ top: hoehe, behavior: "instant" });
      if (history.state?.koop) history.back();
      if(gruppe)zurGruppe();
      dispatchEvent(new CustomEvent("koopstand", { detail: note }));
    }
    function zurueck() {
      if (!active || history.state?.koop) return;
      send("leave");
      heim();
    }
    function nochmal() {
      const key = game;
      active.session.close();
      if (zentrale && !gruppe) vorschlag(key);
    }
    // Spiele im Rahmen melden «mini-back» für die Auswahl und «nochmal» für eine neue Runde.
    // Ohne Spieleseite (Raum mit Code) bleibt ihr dabei verbunden: Auswahl als Fenster, neue Runde als Vorschlag.
    function ausDemSpiel(e) {
      if (!active || e.source !== active.frame.contentWindow) return;
      if (e.data === "mini-back") zentrale ? active.session.close() : auswahl();
      if (e.data === "nochmal") zentrale ? nochmal() : propose(game);
    }
    function leave() {
      if (disposed) return;
      dispose();
      if (zentrale) heim("Die Verbindung ist abgebrochen.");
      else if (active) location.replace("/spiele.html");
    }
    function dispose() {
      disposed = true;
      if(gruppe && active)heim();
      removeEventListener("popstate", zurueck);
      removeEventListener("message", ausDemSpiel);
      clearTimeout(timer);
      clearTimeout(verlust);
      clearInterval(hello);
      offer?.frame?.remove();
      removeEventListener("resize", fit);
      root.remove();
    }
    function receive(m) {
      if (
        disposed ||
        m?.t !== tag ||
        (wire.gaeste && wire.gaeste().length !== 1)
      )
        return;
      if (m.op === "gruppe" && !host && initial === "traumhaus") {
        compatible = false;
        tab.hidden = true;
        cancel();
        clearInterval(hello);
        return;
      }
      if (m.op === "hi" || m.op === "ok") {
        if (m.op === "hi") send("ok");
        compatible = true;
        clearInterval(hello);
        tabZeigen();
        if (host && active && m.id !== id) send("go");
        if (!host && offer?.session) send("loaded", offer.id, offer.key);
        // Eine offene Einladung überlebt den Verbindungswechsel. Doppelte fallen beim Partner weg.
        if (offer && !offer.incoming) send("offer", offer.id, offer.key);
        // Der Gastgeber startet zuerst. Steht er in der Auswahl, hat er neu geladen.
        if (zentrale && !host && active && !m.id)
          heim(wer() + " hat neu geladen. Startet das Spiel noch einmal.");
        if (wunsch) vorschlag(wunsch);
        return;
      }
      if (m.op === "play") {
        if (active && m.id === id)
          for (const fn of active.session.listeners) {
            const kampagne=Object.hasOwn(kampagnen,active.key) && !active.tisch;
            fn(kampagne && active.session.role==="host" ? {...m.data,_von:1} : m.data);
          }
        return;
      }
      if (m.op === "leave" && id === m.id && active) {
        if (zentrale) return heim(wer() + " ist zurück in der Auswahl.");
        wire.close();
        leave();
        return;
      }
      if (
        !compatible ||
        typeof m.key !== "string" ||
        typeof m.id !== "string" ||
        !gueltig(m.key, m.id) ||
        !Object.hasOwn(games, m.key) ||
        (game === m.key && !active) // dasselbe Spiel nur als neue Runde im Rahmen
      )
        return;
      if (m.op === "loaded" && host && !offer) {
        send("cancel", m.id, m.key);
        return;
      }
      // Der Gastgeber steckt noch im Spiel, diese Seite wurde neu geladen: beide in die Auswahl.
      if (m.op === "go" && zentrale && !host && !active && !offer) {
        send("leave", m.id, m.key);
        return;
      }
      if(gruppe && (m.key!==gruppe || (host && m.op==="offer")))return;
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
        const los = () => {
          if (offer !== o || o.frame) return;
          send("accept", o.id, o.key);
          prepare(o);
        };
        arm();
        if (gruppe)return los();
        if (sofort && !document.hidden && wire.status === "connected") return los();
        if (zentrale && !active) {
          let rest = 2;
          const wieder = zuletzt.key === m.key && Date.now() - zuletzt.um < 3000;
          const text = () => wer() + (wieder ? " will nochmal spielen. Los in " : " startet das Spiel. Los in ") + rest + " …";
          screen(games[m.key][0], text(), "Nicht jetzt");
          option("Jetzt starten", los);
          const zaehler = setInterval(() => {
            if (offer !== o || o.frame) return clearInterval(zaehler);
            if (document.hidden) return;
            if (--rest <= 0) los();
            else el("p").textContent = text();
          }, 1000);
          return;
        }
        screen(
          "Zu " + games[m.key][0] + " wechseln?",
          wer() + " schlägt eine neue Runde vor. Ihr bleibt zusammen.",
          "Hier bleiben",
        );
        option("Gemeinsam wechseln", los);
        return;
      }
      const o = offer;
      if (!o || o.id !== m.id || o.key !== m.key) {
        if (m.op === "accept") send("cancel", m.id, m.key); // Einladung ging hier verloren
        return;
      }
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
    function vorschlag(key) {
      if (!Object.hasOwn(games, key) || disposed || active) return;
      wunsch = compatible ? "" : key; // der Handschlag dauert einen Augenblick
      if (compatible && !offer) propose(key);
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
      if (!zentrale) return;
      clearTimeout(verlust);
      if (st === "connected") {
        if (dialog.dataset.verlust) dialog.close();
      } else if (st === "lost" && active)
        verlust = setTimeout(() => {
          if (!active || disposed || wire.status !== "lost") return;
          screen(wer() + " ist kurz weg", "Ich verbinde euch wieder. Das Spiel wartet so lange.", "Warten");
          dialog.dataset.verlust = "1";
          option("‹ Zur Spielauswahl", () => heim()).id = "heim";
        }, 2500);
    });
    if(wire.tisch && vierer.has(gruppe)){
      prepare(offer={id:"h1-1:"+wire.tisch,key:gruppe,tisch:wire.tisch,incoming:!host});
    }else handshake();
    return {
      wire,
      dispose,
      zurLobby:()=>{if(zentrale)heim()},
      vorschlag,
      auswahl,
      verbunden: () => compatible && !active && wire.status === "connected",
      spiel: () => (active ? game : ""),
      roster() {
        if (wire.gaeste().length !== 1) {
          send("gruppe");
          compatible = false;
          tab.hidden = true;
          cancel();
          clearInterval(hello);
        } else handshake();
      },
    };
  }
})();
