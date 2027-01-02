/* Zu zweit: einmal einen Link schicken, danach finden sich beide Geräte von selbst.
   Gespeichert wird nur auf den zwei Geräten: eine zufällige Raumnummer und der Name des Partners.
   Die Spiele laufen über js/koop-wechsel.js, die Verbindung über js/mp.js. Anleitung und Tests:
   spiele-dev/koop-team/README.md */
(() => {
  "use strict";
  const box = document.getElementById("team");
  if (!box || parent !== window) return;
  const KEY = "abanTeam";
  const CODE = "TEAM"; // vier Buchstaben, wie sie mp.js verlangt; geheim ist die Raumnummer davor
  const NUMMER = /^[a-z0-9]{20}$/;
  const SKRIPTE = [
    "/js/vendor/peerjs.min.js",
    "/js/mp.js?v=duo5",
    "/js/minispiele-mix/catalog.js?v=10ac4388224f",
    "/js/koop-wechsel.js?v=c639643ba907",
  ];
  const SPIELE = [
    [/^\/rift-rush(\.html)?$/, "rift"],
    [/^\/prisma-rallye(\.html)?$/, "rallye"],
    [/^\/nexus-wacht(\.html)?$/, "wacht"],
    [/^\/kaltfront(\.html)?$/, "kaltfront"],
    [/^\/menschheit(\.html)?$/, "menschheit"],
    [/^\/neon-jump-kampagne(\.html)?$/, "jump"],
    [/^\/neon-zusammen(\.html)?$/, "zusammen"],
    [/^\/neon-dungeon(\.html)?$/, "dungeon"],
    [/^\/neon-wildnis(\.html)?$/, "wildnis"],
    [/^\/neon-park(\.html)?$/, "park"],
    [/^\/neon-jump(\.html)?$/, "sprung"],
    [/^\/neon-racer(\.html)?$/, "racer"],
    [/^\/wortbruecke(\.html)?$/, "bruecke"],
    [/^\/wort-des-tages(\.html)?$/, "wort"],
    [/^\/versteck(\.html)?$/, "versteck"],
    [/^\/schnippkick(\.html)?$/, "schnippkick"],
    [/^\/tischkicker(\.html)?$/, "tischkicker"],
    [/^\/kaefigkick(\.html)?$/, "kaefigkick"],
    [/^\/city-empire(\.html)?$/, "cityempire"],
    [/^\/kritzelblitz(\.html)?$/, "kritzelblitz"],
    [/^\/minigolf(\.html)?$/, "minigolf"],
    [/^\/lebenspfad(\.html)?$/, "lebenspfad"],
    [/^\/traumhaus(\.html)?$/, "traumhaus"],
    [/^\/tempel-kampagne(\.html)?$/, "tempel"],
    [/^\/neon-(flug|survivor)(\.html)?$/, ""],
    [/^\/minispiele\/?(index\.html)?$/, "minis"],
  ];

  /* ---------- Merken ---------- */
  function sauber(text) {
    return Array.from(String(text || "").replace(/[<>&"'`\p{Cc}\p{Cf}]/gu, "").trim())
      .slice(0, 20)
      .join("");
  }
  function lesen() {
    try {
      const t = JSON.parse(localStorage.getItem(KEY));
      return t && NUMMER.test(t.id) ? { ...t, name: sauber(t.name) } : null;
    } catch {
      return null;
    }
  }
  function sichern(neu) {
    team = neu;
    try {
      if (neu) localStorage.setItem(KEY, JSON.stringify(neu));
      else localStorage.removeItem(KEY);
    } catch {} // Ohne Speicher gilt das Team nur bis zum Schliessen der Seite.
  }
  const nummer = () =>
    Array.from(
      crypto.getRandomValues(new Uint8Array(20)),
      (b) => "abcdefghijklmnopqrstuvwxyz0123456789"[b % 36],
    ).join("");
  const ich = () => sauber(window.AbanArcade?.profile().name);
  const wer = () => team?.name || "Dein Partner";

  let team = lesen(),
    fremd = null, // Einladung, solange schon ein anderes Team besteht
    wunsch = "", // dieses Spiel startet, sobald beide da sind
    sitzung = null,
    da = false,
    lauf = 0,
    versuche = 0,
    uhr,
    letzter = 0,
    allein = !navigator.locks, // nur ein Tab je Browser hält die Verbindung
    gefragt = false,
    umzug = false, // beide wechseln gerade in den neuen Raum
    umzugUhr,
    wand = 0, // bis dann gilt: Partner da, aber die Netze lassen keinen direkten Weg zu
    stand = "",
    hinweis = "", // einmalige Meldung
    notiz = "", // bleibt stehen, bis sich der Stand ändert
    geladen;

  /* ---------- Verbinden ----------
     Wer eingeladen hat, wartet zuerst; der andere sucht zuerst. Findet eine Seite nichts, tauscht sie die
     Rolle und wartet selbst: wer als Zweiter kommt, trifft den Ersten darum immer gleich an. */
  function laden() {
    geladen ||= SKRIPTE.reduce(
      (kette, src) =>
        kette.then(
          () =>
            new Promise((ok, fehler) => {
              const s = document.createElement("script");
              s.src = src;
              s.onload = ok;
              s.onerror = fehler;
              document.head.append(s);
            }),
        ),
      Promise.resolve(),
    ).catch((e) => {
      geladen = null;
      throw e;
    });
    return geladen;
  }
  function trennen() {
    const alt = sitzung;
    sitzung = null;
    da = false;
    alt?.close();
  }
  // Reihenfolge der Versuche. Die alte Raumnummer zählt nur, bis beide die neue einmal benutzt haben.
  function plan() {
    const warten = [false, team.id],
      suchen = [true, team.id];
    if (team.rolle === "a") return [warten, suchen];
    return team.altOffen ? [suchen, [true, team.alt], warten] : [suchen, warten];
  }
  function start() {
    if (!team) return;
    if (!allein) {
      if (gefragt) return;
      gefragt = true;
      // Der zweite Tab wartet hier, bis der erste zu ist.
      navigator.locks.request("aban-team", () => {
        allein = true;
        start();
        return new Promise(() => {});
      });
      setTimeout(() => allein || zeige("tab"), 400);
      return;
    }
    versuche = 0;
    zeige("suche");
    suche(0);
  }
  async function suche(schritt) {
    clearTimeout(uhr);
    if (!team || !allein || document.hidden) return;
    const nr = ++lauf;
    letzter = Date.now();
    trennen();
    try {
      await laden();
    } catch {
      if (nr !== lauf) return;
      zeige("netz");
      uhr = setTimeout(() => suche(schritt), 8000);
      return;
    }
    if (nr !== lauf || !team) return;
    const folge = plan(),
      [alsGast, id] = folge[schritt % folge.length],
      s = alsGast ? MP.join("team-" + id, CODE, undefined, 0) : MP._hostFixed("team-" + id, CODE);
    let begruesst = false;
    sitzung = s;
    const weiter = (n, ms) => {
      clearTimeout(uhr);
      uhr = setTimeout(() => suche(n), ms);
    };
    s.onMessage((m) => {
      if (s !== sitzung || m?.t !== "__team") return;
      if (m.op === "hallo" && !begruesst) {
        // Erst die Antwort zählt: ein belegter Raum nimmt kurz an und legt wieder auf.
        begruesst = da = true;
        versuche = wand = 0;
        clearTimeout(uhr);
        if (id === team.id) sichern({ ...team, altOffen: undefined });
      }
      if (begruesst) empfang(m);
    });
    const melde = (st) => {
      if (s !== sitzung) return;
      if (st === "connected") {
        gruss();
        if (begruesst) {
          da = true;
          zeige("da");
        } else weiter(schritt + 1, 8000);
      } else if (st === "waiting") {
        zeige(warteStand());
        // Beide warten nur selten zugleich (zwei Vermittler): ab und zu selbst nachsehen.
        const bis = Date.now() + Math.min(300, 45 * 2 ** versuche++) * 1000;
        let ohne = 0;
        const wache = () => {
          if (s._netzFehler > 1 && wand < Date.now()) {
            wand = Date.now() + 120000;
            zeige("netzwand");
          }
          ohne = s._peer?.disconnected ? ohne + 1 : 0;
          if (ohne > 1) return suche(schritt); // Vermittler weg: neu anmelden, notfalls beim zweiten
          if (Date.now() > bis) return suche(schritt + 1);
          uhr = setTimeout(wache, 4000);
        };
        uhr = setTimeout(wache, 4000);
      } else if (st === "lost") {
        da = false;
        zeige("kurz");
        // Die suchende Seite wählt gleich neu. Im laufenden Spiel übernimmt das mp.js.
        if (alsGast && !KoopRaum.spiel) suche(schritt);
      } else if (st === "closed") {
        sitzung = null;
        da = false;
        if (begruesst) {
          versuche = 0;
          return weiter(0, 700);
        }
        versuche++;
        if (s._netz) wand = Date.now() + 120000;
        if (s._netz || versuche >= folge.length) zeige(navigator.onLine === false ? "netz" : warteStand());
        weiter(schritt + 1, Math.min(versuche > 20 ? 20000 : 5000, 150 * 2 ** versuche) * (0.7 + Math.random() * 0.6));
      }
    };
    s.onStatus(melde);
    if (s.status === "closed") melde("closed");
  }
  const warteStand = () =>
    wand > Date.now() ? "netzwand" : team.rolle === "a" && !team.gesehen ? "einladung" : "weg";

  /* ---------- Nachrichten zwischen den zwei Spieleseiten ---------- */
  const sage = (op, mehr) => sitzung?.send({ t: "__team", op, ...mehr });
  const gruss = (antwort) => sage("hallo", { n: ich(), neu: !!team?.frisch, antwort });
  /* Ein verschickter Link gilt nur einmal: nach dem ersten Treffen ziehen beide in einen neuen Raum um.
     Ab dann stimmen Raum und gemerkte Nummer überein, auch nach dem Neuladen mitten im Spiel. */
  function umziehen(id) {
    if (team.id === id) return;
    sichern({ id, alt: team.id, altOffen: true, rolle: team.rolle, name: team.name, gesehen: true });
    umzugAn();
    clearTimeout(uhr);
    uhr = setTimeout(() => suche(0), sitzung?.role === "host" ? 0 : 60); // die Bestätigung muss noch raus
  }
  function umzugAn() {
    umzug = true;
    clearTimeout(umzugUhr);
    umzugUhr = setTimeout(() => {
      umzug = false;
      if (!da) zeige(stand === "da" ? "suche" : stand);
      else if (wunsch) starten(wunsch);
    }, 4000);
  }
  function empfang(m) {
    if (m.op === "hallo") {
      // Was ankommt, bevor die andere Seite offen ist, geht verloren: darum jeden Gruss beantworten.
      if (!m.antwort) gruss(true);
      sichern({ ...team, name: sauber(m.n) || team.name || "", gesehen: true });
      KoopRaum.partner = team.name;
      const neu = team.frisch || m.neu;
      if (neu) umzugAn();
      if (neu && sitzung.role === "host") {
        if (!team.neu) sichern({ ...team, neu: nummer() });
        sage("nummer", { id: team.neu });
      }
      notiz = "";
      zeige("da");
      if (!neu) {
        umzug = false;
        clearTimeout(umzugUhr);
        if (wunsch) starten(wunsch);
      }
    } else if (m.op === "nummer" && NUMMER.test(m.id) && sitzung.role !== "host") {
      sage("nummer-ok", { id: m.id });
      umziehen(m.id);
    } else if (m.op === "nummer-ok" && m.id === team.neu) umziehen(m.id);
    else if (m.op === "tschuess") {
      hinweis = wer() + " hat das Team gelöst.";
      abschied(false);
    } else if (m.op === "weg") {
      // Nur Spiele, die auf dieser Seite selbst verlinkt sind.
      const a = [...document.querySelectorAll(".library a[href]")].find(
        (x) => x.getAttribute("href") === m.wo,
      );
      if (a) notiz = wer() + " spielt gerade " + spielTitel(a) + ".";
    }
  }
  function abschied(sagen) {
    if (sagen) sage("tschuess");
    const alt = sitzung;
    sitzung = null;
    da = false;
    ++lauf;
    clearTimeout(uhr);
    setTimeout(() => alt?.close(), sagen ? 400 : 0); // der Abschied muss noch raus
    wunsch = notiz = "";
    sichern(null);
    zeige("allein");
  }

  /* ---------- Einladen ---------- */
  function link() {
    const n = ich();
    return location.origin + "/spiele.html#mit=" + team.id + (n ? "&von=" + encodeURIComponent(n) : "");
  }
  async function einladen() {
    if (!team) sichern({ id: nummer(), rolle: "a", name: "", frisch: true });
    else if (!team.frisch) sichern({ ...team, frisch: true });
    const url = link();
    const text = team.name
      ? "Ich bin auf aban Arcade. Öffne den Link, dann verbinden wir uns von selbst."
      : "Spiel mit mir auf aban Arcade! Öffne den Link, dann sind wir verbunden.";
    // Teilen braucht den Tipp: darum vor allem anderen.
    const teilen = navigator.share?.({ title: "Zu zweit spielen", text, url });
    if (!da) start();
    try {
      if (teilen) return await teilen;
      await navigator.clipboard.writeText(url);
      notiz = "Link kopiert. Schick ihn deinem Partner oder zeig den QR-Code.";
    } catch (e) {
      if (e?.name === "AbortError") return;
      notiz = "Schick diesen Link: " + url;
    }
    if (!da) zeige(stand);
  }
  // Einladung an jemanden aus der Online-Liste (js/arcade-hub.js): gibt die Teamnummer zurück, "" wenn ihr schon verbunden seid.
  function einladung(key, name) {
    if (da && team.name === name) return spiele(key), "";
    fremd = null;
    if (team && team.name !== name) abschied(true);
    sichern(team ? { ...team, frisch: true } : { id: nummer(), rolle: "a", name: "", frisch: true });
    wunsch = key;
    if (!da) start();
    return team.id;
  }
  function annehmen(id, name) {
    fremd = null;
    if (team) {
      const w = wunsch;
      abschied(true);
      wunsch = w;
    }
    sichern({ id, rolle: "b", name });
    start();
  }
  function adresse() {
    const p = new URLSearchParams(location.hash.slice(1));
    const mit = p.get("mit"),
      zu = p.get("zu");
    if (mit === null && zu === null) return;
    history.replaceState(history.state, "", location.pathname + location.search);
    if (/^[a-z-]{3,30}$/.test(zu || "")) {
      wunsch = zu;
      laden().then(() => da || zeige(stand), () => {}); // damit das Spiel beim Namen steht
    }
    if (NUMMER.test(mit || "")) {
      const von = sauber(p.get("von"));
      if (!team) return annehmen(mit, von);
      if (team.id !== mit && team.alt !== mit) fremd = { id: mit, name: von };
    } else if (mit !== null) hinweis = "Der Link ist unvollständig. Bitte noch einmal schicken.";
    box.scrollIntoView({ block: "center", behavior: "instant" });
    if (wunsch) spiele(wunsch);
    zeige(stand);
  }

  /* ---------- Spiele ---------- */
  function spiele(key) {
    if (da && !umzug) starten(key);
    else wunsch = key; // startet, sobald ihr verbunden seid
  }
  const spielTitel = (a) => a.dataset.gameName || a.querySelector("h2")?.textContent || "ein anderes Spiel";
  function spielName(key) {
    const a = [...document.querySelectorAll(".library a[href]")].find((x) => schluessel(x) === key);
    return window.KoopRaum?.titel(key) || (a ? spielTitel(a) : "euer Spiel");
  }
  function starten(key) {
    wunsch = "";
    if (key === "minis") KoopRaum.auswahl(true);
    else if (KoopRaum.titel(key)) KoopRaum.vorschlag(key);
  }
  function schluessel(a) {
    const u = new URL(a.href, location.href);
    if (u.origin !== location.origin || u.searchParams.has("solo")) return "";
    for (const [muster, key] of SPIELE) {
      const m = muster.exec(u.pathname);
      if (m) return key || m[1];
    }
    return "";
  }
  document.addEventListener("click", (e) => {
    if (!(da || umzug) || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const a = e.target.closest?.("a[href]");
    if (!a || a.target === "_blank" || !a.closest(".library,.marquee,#contBar")) return;
    const key = schluessel(a);
    if (key) {
      e.preventDefault();
      spiele(key);
    } else sage("weg", { wo: a.getAttribute("href") });
  });

  /* ---------- Anzeige ---------- */
  const el = (tag, klasse, text) => {
    const e = document.createElement(tag);
    if (klasse) e.className = klasse;
    if (text) e.textContent = text;
    return e;
  };
  function knopf(text, tun, klasse = "") {
    const b = el("button", klasse, text);
    b.type = "button";
    b.onclick = tun;
    return b;
  }
  function namensfeld() {
    const f = el("form", "team-name"),
      i = el("input");
    i.id = "teamName";
    i.maxLength = 20;
    i.autocomplete = "nickname";
    i.placeholder = "Dein Name";
    i.setAttribute("aria-label", "Dein Spielname");
    f.append(i, el("button", "", da ? "Speichern" : "Link schicken"));
    f.onsubmit = (e) => {
      e.preventDefault();
      if (i.value.trim()) AbanArcade.setName(i.value);
      i.blur();
      if (da) zeige("da");
      else einladen();
    };
    return f;
  }
  function qr() {
    const c = el("canvas", "team-qr");
    c.setAttribute("role", "img");
    c.setAttribute("aria-label", "QR-Code mit deinem Einladungslink");
    const malen = () => {
      const q = qrcode(0, "M");
      q.addData(link(), "Byte");
      q.make();
      const n = q.getModuleCount();
      c.width = c.height = (n + 8) * 5;
      const x = c.getContext("2d");
      x.fillStyle = "#fff";
      x.fillRect(0, 0, c.width, c.height);
      x.fillStyle = "#101629";
      for (let r = 0; r < n; r++)
        for (let k = 0; k < n; k++) if (q.isDark(r, k)) x.fillRect((k + 4) * 5, (r + 4) * 5, 5, 5);
    };
    if (window.qrcode) malen();
    else {
      const s = el("script");
      s.src = "/js/vendor/qrcode-generator.js";
      s.onload = malen;
      document.head.append(s);
    }
    return c;
  }
  let fragt = false, // Namensfeld offen
    qrOffen = false;
  const texte = el("div", "team-text"),
    tun = el("div", "team-knoepfe");
  texte.setAttribute("aria-live", "polite");
  function einladenMitNamen() {
    if (ich() || fragt) return einladen();
    fragt = true;
    zeige("allein", "Wie heisst du? So sieht dein Partner, wer einlädt.");
    document.getElementById("teamName").focus();
  }
  function zeige(neu, text = "") {
    neu ||= team ? "suche" : "allein";
    // Der Umzug dauert einen Augenblick und bleibt unsichtbar.
    if (umzug && !da && ["suche", "kurz", "weg", "einladung"].includes(neu)) return;
    const gleich = neu === stand;
    if (!gleich) qrOffen = false;
    if (neu !== "allein") fragt = false;
    stand = neu;
    if (text) hinweis = text;
    const bild = fremd ? "frage" : stand;
    box.dataset.stand = bild;
    document.documentElement.classList.toggle("zu-zweit", bild === "da");
    for (const a of document.querySelectorAll(".library a[href]"))
      a.classList.toggle("zwei", !!schluessel(a));
    // Ein angefangener Name bleibt stehen.
    if (gleich && document.activeElement?.id === "teamName") return;
    const n = wer(),
      warte = wunsch && wunsch !== "minis" ? spielName(wunsch) : "";
    const [titel, satz] = {
      allein: [
        "",
        warte
          ? "Schick einen Link. Sobald ihr verbunden seid, startet " + warte + " bei euch beiden."
          : "Link teilen und gemeinsam das Spiel wechseln.",
      ],
      einladung: ["Warte auf deinen Partner", "Sobald der Link geöffnet ist, seid ihr verbunden."],
      suche: [team?.name ? "Suche " + n + " …" : "Verbinde …", ""],
      weg: [
        n + " ist gerade nicht da",
        team?.gesehen
          ? "Ihr verbindet euch von selbst, sobald ihr beide auf dieser Seite seid."
          : "Ihr verbindet euch, sobald ihr beide auf dieser Seite seid. Ein Link gilt nur einmal.",
      ],
      da: ["Mit " + (team?.name || "deinem Partner") + " verbunden", "Tippt ein Spiel an, es startet bei euch beiden."],
      kurz: [n + " ist kurz weg", "Ich verbinde euch wieder."],
      netzwand: [
        n + " ist da, aber eure Netze passen nicht zusammen",
        "Geht beide ins gleiche WLAN, dann klappt es von selbst.",
      ],
      tab: ["In einem anderen Tab offen", "Schliess den anderen Tab, dann geht es hier weiter."],
      netz: ["Keine Verbindung", "Prüfe dein Internet. Ich versuche es weiter."],
      frage: [
        (fremd?.name || "Jemand") + " lädt dich ein",
        "Du spielst schon mit " + (team?.name || "jemand anderem") + " zu zweit. Wechseln?",
      ],
    }[bild];
    const satz2 = hinweis || notiz || (warte && !da && team ? "Sobald ihr verbunden seid, startet " + warte + "." : satz);
    hinweis = "";
    texte.replaceChildren(...(titel ? [el("strong", "", titel)] : []), ...(satz2 ? [el("p", "", satz2)] : []));
    const teile = [];
    if (bild === "allein") teile.push(fragt ? namensfeld() : knopf("Zu zweit spielen", einladenMitNamen, "haupt"));
    if (bild === "frage")
      teile.push(
        knopf("Wechseln", () => annehmen(fremd.id, fremd.name), "haupt"),
        knopf("Nein", () => {
          fremd = null;
          zeige(stand);
        }),
      );
    if (bild === "einladung")
      teile.push(
        knopf("Link nochmals schicken", einladen, "haupt"),
        knopf(qrOffen ? "QR-Code zu" : "QR-Code", () => {
          qrOffen = !qrOffen;
          zeige("einladung");
        }),
        knopf("Abbrechen", () => abschied(false), "leise"),
      );
    if (bild === "weg") teile.push(knopf("Bescheid sagen", einladen, "haupt"));
    if (bild === "da" && !ich()) teile.push(namensfeld());
    if (["weg", "da", "kurz", "netz", "netzwand"].includes(bild)) teile.push(knopf("Team lösen", () => abschied(true), "leise"));
    if (qrOffen) teile.push(qr());
    tun.replaceChildren(...teile);
    if (!texte.isConnected) box.replaceChildren(texte, tun);
  }

  /* ---------- Anlässe ---------- */
  // Während einer Partie repariert mp.js den Kanal. Eine zweite Suche würde
  // die Sitzung schließen und das aktive Spiel samt Spielstand entfernen.
  function inPartie() {
    return sitzung && sitzung.status !== "closed" && window.KoopRaum?.spiel;
  }
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden && team && !da && !inPartie() && Date.now() - letzter > 1500) start();
  });
  addEventListener("online", () => {
    wand = 0; // neues Netz, neuer Versuch
    if (team && !da && !inPartie()) start();
  });
  addEventListener("pagehide", (e) => {
    if (!e.persisted || !inPartie()) trennen();
  });
  addEventListener("pageshow", (e) => {
    if (e.persisted && team && !inPartie()) start();
  });
  addEventListener("hashchange", adresse);
  addEventListener("storage", (e) => {
    if (e.key === "abanArcade") return da && gruss();
    if (e.key !== KEY || allein) return;
    team = lesen(); // der andere Tab hat das Team geändert
  });
  addEventListener("arcade-name", () => da && gruss());
  addEventListener("koopstand", (e) => {
    if (da) zeige("da", e.detail);
    else if (team && !KoopRaum.spiel) start();
  });

  window.AbanTeam = {
    get stand() {
      return stand;
    },
    get team() {
      return team && { ...team };
    },
    get verbunden() {
      return da && !umzug;
    },
    spiele,
    einladung,
    einladen,
  };
  zeige(team ? "suche" : "allein");
  adresse();
  if (!sitzung && !lauf && !gefragt) start();
})();
