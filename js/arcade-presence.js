/* Wer ist online, Einladungen und Grüsse. Läuft auf der Spieleseite und, wenn man online sichtbar ist, auch in den
   Spielen. Gesendet wird nur, was auf der Spieleseite freigegeben wurde: Spielname, Figur und welches Spiel offen ist.
   Private Chats sind nach Zustimmung möglich. Gegenstelle: functions/api/arcade-online.js. Oberfläche: js/arcade-hub.js */
(() => {
  "use strict";
  if (window.parent !== window || window.AbanOnline) return;
  window.arcadePresenceLoaded = true;
  const SICHTBAR = "arcadeVisibleV1", // {token, name, bild, spiel, time}: nur vorhanden, wenn man online sichtbar ist
    GELESEN = "arcadePostGelesen",
    STUMM = "arcadeStumm";
  const BUCHSTABEN = "ABCDEFGHJKLMNPQRSTUVWXYZ";
  // n Name, p Seite, max Spieler, c Länge des Raumcodes, t: läuft über den Zweierlink der Spieleseite
  const SPIELE = {
    zusammen: { n: "Tempel · Klassiker", p: "/neon-zusammen.html", max: 2, t: 1 },
    dungeon: { n: "Neon Dungeon", p: "/neon-dungeon.html", max: 2, t: 1 },
    wildnis: { n: "Neon Wildnis", p: "/neon-wildnis.html", max: 2, t: 1 },
    park: { n: "Neon-Park", p: "/neon-park.html", max: 2, t: 1 },
    sprung: { n: "Neon Jump · Klassiker", p: "/neon-jump.html", max: 2, t: 1 },
    racer: { n: "Neon Racer", p: "/neon-racer.html", max: 2, t: 1 },
    bruecke: { n: "Wortbrücke", p: "/wortbruecke.html", max: 2, t: 1 },
    wort: { n: "Wort des Tages", p: "/wort-des-tages.html", max: 2, t: 1 },
    menschheit: { n: "Menschheit", p: "/menschheit.html", max: 2, stadt: true },
    kaltfront: { n: "Kaltfront", p: "/kaltfront.html", max: 4, c: 4 },
    wacht: { n: "Nexus-Wacht", p: "/nexus-wacht.html", max: 4, c: 4 },
    rallye: { n: "Prisma Rallye", p: "/prisma-rallye.html", max: 4, c: 4 },
    jump: { n: "Neon Jump", p: "/neon-jump-kampagne.html", max: 4, c: 4 },
    tempel: { n: "Tempel der Zwei", p: "/tempel-kampagne.html", max: 2, c: 4 },
    rift: { n: "Rift Rush", p: "/rift-rush.html", max: 4, c: 6 },
    versteck: { n: "Versteck dich 3D", p: "/versteck.html", max: 2, t: 1 },
    schnippkick: { n: "Schnippkick", p: "/schnippkick.html", max: 2, t: 1 },
    tischkicker: { n: "Tischkicker", p: "/tischkicker.html", max: 2, t: 1 },
    kaefigkick: { n: "Käfigkick", p: "/kaefigkick.html", max: 2, t: 1 },
    cityempire: { n: "City Empire", p: "/city-empire.html", max: 2, t: 1 },
    kritzelblitz: { n: "Kritzelblitz", p: "/kritzelblitz.html", max: 2, t: 1 },
    minigolf: { n: "Alpengolf", p: "/minigolf.html", max: 2, t: 1 },
    lebenspfad: { n: "Lebenspfad", p: "/lebenspfad.html", max: 4, c: 4 },
    flug: { n: "Aether Run", p: "/neon-flug.html", max: 2, c: 4 },
    orbital: { n: "Aether Run · Orbitalduell", p: "/neon-flug.html", max: 2, t: 1 },
    survivor: { n: "Neon Survivor", p: "/neon-survivor.html", max: 2, c: 4 },
    traumhaus: { n: "Traumhaus", p: "/traumhaus.html", max: 2, t: 1 },
    minis: { n: "Mix Arena", p: "/minispiele/", max: 2, t: 1 },
  };
  // Auch ausserhalb der Spieleseite müssen Einladungen zum einzelnen Minispiel lesbar sein.
  const minis = {
    "drei-gewinnt": "Drei gewinnt",
    "vier-gewinnt": "Vier gewinnt",
    "memory": "Memory",
    "schere-stein-papier": "Schere Stein Papier",
    "reaktions-duell": "Reaktions-Duell",
    "tap-duell": "Tipp-Duell",
    "pong": "Pong",
    "tauziehen": "Tauziehen",
    "mathe-duell": "Mathe-Duell",
    "farb-klick": "Farb-Klick",
    "elfmeter": "Elfmeterschiessen",
    "hoch-tief": "Höher oder Tiefer",
    "simon": "Farben merken",
    "schlange-duell": "Schlangen-Duell",
    "ballon-pump": "Ballon-Wettpumpen",
    "auto-rennen": "Schalt-Rennen",
    "maulwurf": "Maulwurf klopfen",
    "quiz-buzzer": "Quiz-Buzzer",
    "stapel-turm": "Stapel-Turm",
    "punkte-jagd": "Punkte-Jagd",
  };
  for (const [key,n] of Object.entries(minis))
    SPIELE[key] = { n, p: "/minispiele/" + key + ".html", t: 1, max: 2, mini: true };
  // Der Raum ist eine Einladung, kein zusätzlicher Eintrag im Spielekatalog.
  Object.defineProperty(SPIELE, "spielraum", {value:{n:"Gemeinsamer Spielraum",p:"/spiele-duell",max:2}});
  for(const id of Object.keys(SPIELE)){
    if(id==="minis")continue;
    Object.defineProperty(SPIELE,"gruppe"+id,{value:{
      n:SPIELE[id].n+" · Gruppe",p:"/versteck",gruppe:true,max:12
    }});
  }
  const lies = (k) => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } };
  const leg = (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } };
  const sichtbar = () => { const s = lies(SICHTBAR); return s && /^[0-9a-f]{64}$/.test(s.token) && s.name ? s : null; };
  const ort = location.pathname.replace(/(index)?\.html$/, "").replace(/\/$/, "");
  const duell = ort === "/spiele-duell";
  const hub = ort === "/spiele" || duell;
  const stadt = ort==="/spiele" ? crypto.randomUUID().replaceAll("-","") : undefined;
  let amPlatz=false;
  if (hub) Object.defineProperty(SPIELE,"offen",{value:{n:"Öffentlicher Raum",p:"/spiele-duell",max:2}});
  function oeffneRaum(daten) {
    if (duell && typeof A.betreten === "function") return A.betreten(daten);
    // Übergabe nur an die nächste Seite in diesem Tab. Keine Kennung im Link.
    if (daten.offen && daten.gast && wunsch) daten.wunsch = wunsch;
    sessionStorage.setItem("arcadeDirekt", JSON.stringify(daten));
    unterwegs = true;
    location.assign("/spiele-duell");
    return true;
  }
  const hier = Object.keys(SPIELE).find((k) => { const p = SPIELE[k].p.replace(/\.html$/, "").replace(/\/$/, ""); return p === ort; }) || "";

  async function ruf(action, mehr) {
    const s = sichtbar(), ab = new AbortController(), uhr = setTimeout(() => ab.abort(), 9000);
    try {
      const r = await fetch("/api/arcade-online", {
        method: "POST", headers: { "Content-Type": "application/json" }, cache: "no-store", signal: ab.signal,
        keepalive: mehr?.lobby === "aus" || action === "post" && mehr?.art === "ja",
        body: JSON.stringify({ action, token: s?.token, stadt:action==="join"?stadt:undefined, ...mehr }),
      });
      if (!r.ok) throw Object.assign(new Error("offline"), { status: r.status });
      const daten=await r.json();
      if(action==="join"&&stadt)amPlatz=true;
      return daten;
    } finally { clearTimeout(uhr); }
  }

  /* ---------- Takt: anmelden, Liste, Post ---------- */
  let uhr, dran = false, erneut = false, listeUm = 0, tatUm = Date.now(), fehler = 0;
  let lobby, gemeldet, wechsel = 0, wunsch = "", unterwegs = false;
  const A = {
    async oeffentlich(spiel) {
      const s = sichtbar();
      if (!s || !hub || duell) throw Error("nicht online");
      const status = spiel === null ? "aus" : "frei";
      await ruf("join",{name:s.name,bild:s.bild,spiel:spiel || "",lobby:status,auto:status==="frei"});
      if (sichtbar()?.token !== s.token) throw Error("Profil gewechselt");
      wunsch = spiel || "";
      lobby = gemeldet = status === "frei" ? status : undefined;
      A.auffrischen();
    },
    platz(status) {
      if (!duell || lobby === status) return;
      lobby = status;
      listeUm = 0;
      takt();
    },
    get ruhe(){return !!lies("arcadeRuhe")},
    set ruhe(wert){leg("arcadeRuhe",wert)},
    SPIELE, stadt, leute: null, gestoert: false, hier,
    get sichtbar() { return !!sichtbar(); },
    get spielbild() { return sichtbar()?.bild ?? 0; },
    get spielname() { return sichtbar()?.name || ""; },
    async push(action, endpoint) {
      if (!sichtbar()) throw Error("nicht online");
      return ruf(action,{endpoint});
    },
    freunde:[],
    async freund(person,aktion,brief){
      const s=sichtbar();
      if(!s)throw Error("nicht online");
      if(aktion==="fragen")return A.sende(person.id,"freund");
      const r=await ruf(aktion,{an:person.id,brief});
      if(sichtbar()?.token!==s.token)throw Error("Profilwechsel");
      A.freunde=r.freunde.filter(p=>!A.stumme().some(q=>q.id===p.id));
      if(brief)abschliessen(brief);
      melde();
    },
    async anfragen(person,offen=false,freund=false) {
      const s = sichtbar();
      if (!s || !(freund ? A.freunde.some(q=>q.id===person.id) : A.leute?.some(q=>q.id===person.id && !q.self))) throw Error("nicht online");
      const raum = Array.from(crypto.getRandomValues(new Uint8Array(10)), n=>n.toString(16).padStart(2,"0")).join("");
      if(freund)await ruf("post",{an:person.id,art:"einladung",freund:true,spiel:"spielraum",name:s.name,bild:s.bild,raum});
      else await A.sende(person.id,"einladung",offen?"offen":"spielraum",raum);
      if (sichtbar()?.token !== s.token) throw Error("Profil gewechselt");
      return oeffneRaum({raum, offen, gast:false, name:person.name, id:person.id, bis:Date.now()+180000});
    },
    async kontakte() {
      const stumm = new Set(A.stumme().map(q => q.id));
      return (await ruf("list")).players.filter(q => !q.self && !stumm.has(q.id));
    },
    // Räume: der Code entsteht hier, damit Einladung und Raum zusammenpassen.
    raum: (spiel) => SPIELE[spiel].stadt
      ? Array.from(crypto.getRandomValues(new Uint8Array(32)), b => b.toString(16).padStart(2,"0")).join("")
      : Array.from(crypto.getRandomValues(new Uint32Array(SPIELE[spiel].c)), (n) => BUCHSTABEN[n % BUCHSTABEN.length]).join(""),
    adresse(spiel, raum, gast, von) {
      const s = SPIELE[spiel];
      if (s.gruppe) return "/versteck#"+raum;
      if (s.stadt) return s.p + (gast ? "#raum=" + raum : "#neue-stadt");
      if (s.t) return "/spiele.html#mit=" + raum + (von ? "&von=" + encodeURIComponent(von) : "") + "&zu=" + spiel;
      if (!gast) return s.p + "?gastgeber=" + raum;
      return s.c === 6 ? s.p + "?sofort=1#raum=" + raum : s.p + "?raum=" + raum;
    },
    async anmelden(name, bild) {
      const stand = ++wechsel;
      const alt = sichtbar();
      const kennung=profil();
      const gemerkt=kennung!=="gast"&&lies("arcadeFreundProfil:"+kennung);
      const vorhanden=gemerkt?.bis>Date.now()&&/^[a-f0-9]{64}$/.test(gemerkt.token)?gemerkt.token:null;
      const token = alt?.token || vorhanden || Array.from(crypto.getRandomValues(new Uint8Array(32)), (n) => n.toString(16).padStart(2, "0")).join("");
      const status = lobby;
      await ruf("join", { token, name, bild, spiel: hier==="menschheit" ? "" : wunsch || hier, lobby:status, auto:!duell && status==="frei" });
      if (stand !== wechsel) {
        if (sichtbar()?.token !== token) await ruf("leave",{token}).catch(()=>{});
        return false;
      }
      gemeldet = status;
      if (!leg(SICHTBAR, { token, name, bild, spiel: hier, time: Date.now(), kennung })) throw new Error("speicher");
      listeUm = 0;
      takt();
      return true;
    },
    async abmelden() {
      ++wechsel;
      if (!duell) { lobby = gemeldet = undefined; wunsch = ""; }
      const s = sichtbar();
      // Nur das zugehörige lokale Profil kann nach dem Abmelden seine Freunde wiedersehen.
      if(s?.kennung && s.kennung!=="gast" && s.kennung===profil()){
        leg("arcadeFreundProfil:"+s.kennung,{token:s.token,bis:Date.now()+30*86400000});
      }
      amPlatz=false;
      leg(SICHTBAR, null);
      leg("arcadePushBis", null);
      A.freunde=[];
      aktualisierePost([], "");
      melde();
      if (s) await ruf("leave", { token: s.token }).catch(() => {});
      listeUm = 0;
      takt();
    },
    async suche(spiel = "", art) {
      const s = sichtbar();
      if (!s) throw new Error("nicht online");
      const r = await ruf("suche", {spiel, art});
      if (!r.ok || r.suche === undefined || sichtbar()?.token !== s.token) throw new Error("Profil gewechselt");
      listeUm = 0;
      takt();
      return r.suche;
    },
    async chat(an, art, kanal, text) {
      const s = sichtbar();
      if (!s || A.stumme().some(q => q.id === an)) throw new Error("privat");
      const r = await ruf("post",{an,art,kanal,text});
      if (!r.ok || !r.kanal || sichtbar()?.token !== s.token) throw new Error("Profilwechsel");
      return r;
    },
    async sende(an, art, spiel, raum) {
      const s = sichtbar();
      if (!s) throw new Error("nicht online");
      await ruf("post", { an, art, name: s.name, bild: s.bild, spiel, raum });
    },
    stumm(person) {
      leg(STUMM, [...(lies(STUMM) || []).filter((p) => p.id !== person.id), { id: person.id, name: person.name }].slice(-50));
      aktualisierePost(post,empfaenger);
      if(A.freunde.some(p=>p.id===person.id))A.freund(person,"entfernen").catch(()=>{});
      A.freunde=A.freunde.filter(p=>p.id!==person.id);
      A.leute = A.leute?.filter((p) => p.id !== person.id);
      melde();
    },
    stumme: () => lies(STUMM) || [],
    laut: (id) => { leg(STUMM, A.stumme().filter((p) => p.id !== id)); listeUm = 0; takt(); },
    auffrischen: () => { listeUm = 0; takt(); },
    gesicht, zettel,
    post: () => offenePost(),
    antworte,
    get hinweise() { return lies("arcadeHinweise:" + profil()) !== false; },
    set hinweise(an) { leg("arcadeHinweise:" + profil(), !!an); },
  };
  A.heim = () => kasten?.heim(); // nach dem Öffnen eines Fensters
  window.AbanOnline = A;
  const melde = () => dispatchEvent(new Event("arcade-leute"));

  async function takt() {
    // In Menschheit nur bei geöffnetem Chat abrufen. Die private Insel bleibt unsichtbar.
    if (hier === "menschheit" && !window.ArcadeChat?.offen()) return;
    clearTimeout(uhr);
    if (document.hidden) return;
    if (dran) { erneut = true; return; }
    erneut = false;
    const s = sichtbar();
    if (!s && !hub) return;
    dran = true;
    const jetzt = Date.now();
    try {
      // Lebenszeichen alle zwei Minuten und beim Wechsel in ein anderes Spiel.
      if (s && ((stadt&&!amPlatz) || Math.abs(jetzt - s.time) > 120000 || s.spiel !== hier || gemeldet !== lobby)) {
        const status = lobby;
        await ruf("join", { name: s.name, bild: s.bild, spiel: hier==="menschheit" ? "" : wunsch || hier, lobby:status, auto:!duell && status==="frei" });
        gemeldet = status;
        const neu = sichtbar();
        if (neu?.token === s.token) leg(SICHTBAR, { ...neu, spiel: hier, time: jetzt });
      }
      // Post darf nicht hinter einer langsamen oder fehlgeschlagenen Liste warten.
      if (s && sichtbar()?.token === s.token) {
        const eingang = await ruf("holen", {token:s.token});
        if (sichtbar()?.token === s.token) {
          aktualisierePost(eingang.post, s.token);
          for (const b of eingang.post) empfang(b);
        }
      }
      if (hub && jetzt - listeUm > 9000) {
        const weg = new Set(A.stumme().map((p) => p.id));
        const {players:liste,freunde=[]}=await ruf("list",s?{freunde:true}:{});
        if (!erneut && sichtbar()?.token === s?.token) {
          A.freunde=freunde.filter(p=>!weg.has(p.id));
          A.leute = liste.filter((p) => !weg.has(p.id));
          listeUm = Date.now();
          melde();
        }
      }

      fehler = 0;
      if (A.gestoert) { A.gestoert = false; melde(); }
    } catch {
      fehler++;
      if (hub && !A.gestoert) { A.gestoert = true; melde(); }
    }
    dran = false;
    if (erneut) { listeUm = 0; return takt(); }
    const ruhig = !duell && !lobby && Date.now() - tatUm > 600000;
    uhr = setTimeout(takt, fehler ? Math.min(60000, 5000 * 2 ** fehler) : window.ArcadeChat?.offen() ? 2200 : ruhig ? 30000 : hub ? 5000 : 9000);
  }
  for (const e of ["pointerdown", "keydown"]) addEventListener(e, () => { tatUm = Date.now(); }, { capture: true, passive: true });
  document.addEventListener("visibilitychange", () => { if (!document.hidden) takt(); });
  addEventListener("online", () => { fehler = 0; takt(); });
  if (hub) addEventListener("pagehide", () => {
    const s = sichtbar();
    gemeldet = undefined;
    if (s && lobby && !unterwegs) ruf("join",{name:s.name,bild:s.bild,spiel:hier,lobby:"aus"}).catch(()=>{});
  });
  addEventListener("pageshow", (e) => { if (e.persisted) { unterwegs=false; takt(); } });
  addEventListener("storage", (e) => { if (e.key === SICHTBAR) A.auffrischen(); });

  /* ---------- Post ---------- */
  // Raumcodes bleiben nur im laufenden Tab. Nach einem Wechsel lädt der Server
  // die offene Post erneut. Lokal merken wir ausschliesslich erledigte Briefnummern.
  const profil = () => lies("abanProfile")?.aktiv || "gast";
  const erledigt = "arcadePostErledigt";
  const weg = new Map(), sendet = new Set();
  let post = [], empfaenger = "", ablauf;
  function offenePost() {
    if (!empfaenger || empfaenger !== sichtbar()?.token) return [];
    const alt = new Set(lies(erledigt) || []), stumm = new Set(A.stumme().map(p => p.id));
    return post.filter(b => b.zeit + 180000 > Date.now() && !alt.has(b.id) && !stumm.has(b.von));
  }
  function aktualisierePost(liste, token) {
    const vorher = post.map(b => b.id).join();
    empfaenger = token;
    post = liste.filter(b => b && !b.art.startsWith("chat") && (b.art !== "einladung" || SPIELE[b.spiel]))
      .sort((a,b) => b.zeit - a.zeit);
    const offen = offenePost();
    post = offen;
    for (const [id,entferne] of weg) if (!offen.some(b => b.id === id)) {
      entferne(); weg.delete(id);
    }
    clearTimeout(ablauf);
    if (offen.length) ablauf = setTimeout(() => aktualisierePost(post,empfaenger),
      Math.max(10,offen.at(-1).zeit + 180000 - Date.now()));
    if (vorher !== post.map(b => b.id).join()) dispatchEvent(new Event("arcade-post"));
  }
  function abschliessen(id) {
    leg(erledigt,[...(lies(erledigt) || []),id].slice(-80));
    aktualisierePost(post,empfaenger);
  }
  async function antworte(id,art) {
    const b = offenePost().find(q => q.id === id);
    if (!b || sendet.has(id)) return false;
    if (art === "weg") { abschliessen(id); return true; }
    const einladung = b.art === "einladung", token = empfaenger;
    if (!(einladung ? ["ja","gleich","nein"].includes(art) : b.art === "gruss" && art === "gruss")) return false;
    sendet.add(id);
    try {
      const direkt = b.spiel === "spielraum" || b.spiel === "offen";
      if (direkt && !/^[0-9a-f]{20}$/.test(b.raum)) return false;
      const antwort = A.sende(b.von,art,b.spiel || undefined,direkt ? b.raum : undefined);
      if (art === "ja") {
        await Promise.race([antwort.catch(() => {}), new Promise(r => setTimeout(r,2300))]);
        if (sichtbar()?.token !== token || !offenePost().some(q => q.id === id)) return false;
        if (direkt) {
          if (!oeffneRaum({raum:b.raum, offen:b.spiel==="offen", gast:true, name:b.name, id:b.von, bis:b.zeit+180000})) return false;
          abschliessen(id);
          return true;
        }
        abschliessen(id);
        const ziel = A.adresse(b.spiel,b.raum,true,b.name);
        if (SPIELE[b.spiel].t && hub && !duell) location.hash = ziel.split("#")[1];
        else location.href = ziel;
      } else {
        await antwort;
        if (sichtbar()?.token !== token) return false;
        if (art !== "gleich") abschliessen(id);
      }
      return true;
    } catch { return false; }
    finally { sendet.delete(id); }
  }
  addEventListener("storage",e => {
    if ([SICHTBAR,erledigt,STUMM].includes(e.key)) aktualisierePost(post,empfaenger);
  });
  function empfang(b) {
    const alt = lies(GELESEN) || [];
    if(A.ruhe)return;
    if (b?.art?.startsWith("chat")) {
      if (!A.stumme().some(q => q.id === b.von)) window.ArcadeChat?.empfang(b);
      return;
    }
    if (!b || alt.includes(b.id) || !post.some(q => q.id === b.id)) return;
    leg(GELESEN, [...alt, b.id].slice(-60));
    if ((hub && b.spiel === "offen") || (duell && b.spiel === "spielraum")) return; // dauerhaft im Posteingang der Lobby
    if (!A.hinweise || window.ArcadeChat?.offen()) return;
    const s = SPIELE[b.spiel], von = { id: b.von, name: b.name };
    const antwort = async art => {
      if (!await antworte(b.id,art)) zettel({bild:b.bild,titel:"Antwort nicht gesendet",text:"Prüfe die Anfrage im Postfach."});
    };
    const hinweis = {bild:b.bild, text:s?.n, stumm:von};
    if(b.art==="freund"){
      if(duell)return;
      hinweis.titel=b.name+" möchte dich als Freund hinzufügen";
      hinweis.knoepfe=[["Zur Anfrage",()=>location.assign("/spiele-duell#freunde"),1]];
    } else if (b.art === "einladung" && s) {
      hinweis.titel = b.name + " lädt dich ein";
      hinweis.bleibt = Math.min(s.gruppe ? 60000 : 18000, 180000 - (Date.now() - b.zeit));
      hinweis.knoepfe = [[b.spiel === "spielraum" ? "Annehmen" : "Mitspielen",()=>antwort("ja"),1],["Gleich",()=>antwort("gleich")],["Nein",()=>antwort("nein")]];
    } else if (b.art === "gruss") {
      hinweis.titel = b.name + " winkt dir";
      hinweis.knoepfe = [["Zurückwinken",()=>antwort("gruss"),1]];
    } else {
      const t = { ja:" kommt dazu", nein:" hat gerade keine Zeit", gleich:" kommt gleich" }[b.art];
      if (!t) return;
      hinweis.titel = b.name + t;
    }
    const entfernen = zettel(hinweis);
    if (entfernen) weg.set(b.id,entfernen);
  }

  /* ---------- Zettel oben im Bild, in eigenem Schatten, damit kein Spiel ihn verformt ---------- */
  function gesicht(bild) {
    const i = document.createElement("i");
    i.className = "gesicht";
    i.setAttribute("aria-hidden", "true");
    i.style.backgroundPosition = ((bild | 0) % 6) * 20 + "% " + (((bild | 0) / 6) | 0) * 33.3333 + "%";
    return i;
  }
  let kasten;
  function zettel({ bild, titel, text, knoepfe = [], bleibt = 7000, stumm }) {
    if (bleibt < 1000) return;
    if (!kasten) {
      const wirt = document.createElement("div");
      wirt.id = "arcadePost";
      wirt.style.cssText = "position:fixed;z-index:2147483000;top:0;left:0;right:0;pointer-events:none";
      const schatten = wirt.attachShadow({ mode: "open" });
      schatten.innerHTML = '<div id="k" role="status"></div>';
      // Als Objekt statt als <style>: einige Spiele verbieten eingebettete Stile (_headers).
      const stil = new CSSStyleSheet();
      stil.replaceSync(`
        #k{display:grid;gap:8px;justify-items:center;padding:calc(10px + env(safe-area-inset-top,0px)) 10px 0}
        .z{pointer-events:auto;box-sizing:border-box;width:min(400px,100%);display:grid;grid-template-columns:52px 1fr auto;gap:2px 12px;align-items:center;padding:10px 12px 12px;border:3px solid #0d0620;border-radius:20px;background:#fffdf8;color:#1a0f33;box-shadow:0 6px 0 #0d0620,0 14px 30px #0008;font:600 15px/1.3 "Baloo 2",system-ui,sans-serif;animation:r .3s cubic-bezier(.2,1.3,.4,1)}
        @keyframes r{from{transform:translateY(-70px);opacity:0}}
        .gesicht{width:52px;height:52px;border-radius:14px;border:2.5px solid #0d0620;box-sizing:border-box;background:url(/assets/neon-jump/gesichter.webp) 0 0/600% 400%}
        b{display:block;font-size:17.5px;line-height:1.2;overflow-wrap:anywhere}span{color:#5b4a7a}
        .r{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:8px;margin-top:9px}
        button{font:700 15.5px/1 "Baloo 2",system-ui,sans-serif;color:#2b1752;min-height:44px;padding:0 15px;border:2.5px solid #0d0620;border-radius:13px;background:#eadfff;cursor:pointer}
        button.h{background:#ffd84a;color:#2c1503;flex:1}button:hover{filter:brightness(1.05)}button:active{transform:translateY(2px)}
        button.x{border:0;background:none;min-width:44px;padding:0;font-size:24px;align-self:start;margin:-6px -8px 0 0}
        button.s{border:0;background:none;color:#6d5a91;text-decoration:underline;padding:0 4px;font-size:14px}
        button:focus-visible{outline:3px solid #7a3cff;outline-offset:2px}
        .z{border:1px solid #536180;background:linear-gradient(120deg,#273453,#141b31);color:#fff;box-shadow:0 12px 30px #070e2080}
        span,button.s{color:#c8d5ed}button{background:#34425e;color:white;border:0;padding:0 11px}button.h{background:#69eedb}button.x{color:#fff}
        @media(prefers-reduced-motion:reduce){.z{animation:none}}`);
      schatten.adoptedStyleSheets = [stil];
      kasten = schatten.getElementById("k");
      // Ein offenes Fenster (dialog) sperrt alles ausserhalb: dann gehört der Zettel hinein.
      kasten.heim = () => (document.querySelector("dialog[open]") || document.body).append(wirt);
      document.addEventListener("close", () => kasten.heim(), true);
    }
    kasten.heim();
    const z = document.createElement("div"), weg = () => { clearTimeout(ende); z.remove(); };
    const ende = setTimeout(() => z.remove(), bleibt);
    z.className = "z";
    const worte = document.createElement("div"), b = document.createElement("b"), sp = document.createElement("span");
    b.textContent = titel; sp.textContent = text || "";
    worte.append(b, sp);
    const knopf = (t, tun, k) => {
      const e = document.createElement("button");
      e.type = "button"; e.textContent = t; e.className = k || "";
      e.onclick = () => { weg(); tun?.(); };
      return e;
    };
    const x = knopf("×", null, "x");
    x.setAttribute("aria-label", "Schliessen");
    z.append(gesicht(bild), worte, x);
    if (knoepfe.length) {
      const r = document.createElement("div");
      r.className = "r";
      r.append(...knoepfe.map(([t, tun, haupt]) => knopf(t, tun, haupt ? "h" : "")));
      if (stumm) r.append(knopf("Stumm", () => A.stumm(stumm), "s"));
      z.append(r);
    }
    // Spiele hören auf Tasten und Berührungen im ganzen Fenster: hier nicht.
    for (const e of ["pointerdown", "pointerup", "touchstart", "touchend", "mousedown", "keydown", "keyup", "click"]) z.addEventListener(e, (v) => v.stopPropagation());
    kasten.prepend(z);
    while (kasten.children.length > 3) kasten.lastChild.remove();
    return weg;
  }
  // Einzelne Minispiele laden die gemeinsamen Funktionen dynamisch.
  if (!hub && sichtbar() && !document.querySelector('script[src^="/js/arcade-chat.js"]')) {
    const laden = () => {
      if (window.ArcadeChat) return;
      const script = document.createElement("script");
      script.src = "/js/arcade-chat.js?v=4";
      document.head.append(script);
    };
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", laden, {once:true});
    else laden();
  }
  takt();
})();
