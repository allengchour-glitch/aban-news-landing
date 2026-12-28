/* Spieleseite: Profil wählen, sehen wer online ist, einladen, Räume öffnen.
   Neue Gäste starten mit einem zufälligen Spielnamen. Private Profile bleiben privat.
   js/arcade-presence.js sorgt für Liste und Post. Zu zweit per Link: js/arcade-team.js */
(() => {
  "use strict";
  const O = window.AbanOnline, $ = (id) => document.getElementById(id);
  if (!O || !$("anmeldung")) return;
  const KEY = "abanProfile", HOECHSTENS = 6;
  // Farbtupfer für die sechs Anzüge je Figur, in der Reihenfolge von gesichter.webp
  const FARBEN = [
    ["#f5792e", "#f7a3da", "#93d134", "#e9e4ff", "#ee3f55", "#ffcf2a"],
    ["#14c3ee", "#bd8cf0", "#1c8e6c", "#c6ccff", "#3cc0f0", "#ffe9df"],
    ["#8f55ee", "#b9efe2", "#e87a33", "#7f8dff", "#c8e02c", "#f08022"],
    ["#ee4a58", "#ffe3b8", "#ee5a35", "#dba8f5", "#ffb01f", "#ee4a9c"],
  ];
  const ARTEN = ["Fuchs", "Katze", "Bär", "Hase"];

  const sauber = (t) => Array.from(String(t || "").replace(/[<>&"'`\p{Cc}\p{Cf}]/gu, "").trim()).slice(0, 14).join("");
  const nummer = () => Array.from(crypto.getRandomValues(new Uint8Array(6)), (n) => n.toString(16).padStart(2, "0")).join("");
  function spielname(art) {
    const woerter = ["Blitz","Mond","Pixel","Stern","Wolken","Turbo","Nacht","Funkel","Sonnen","Eis"];
    const zufall = crypto.getRandomValues(new Uint32Array(2));
    return woerter[zufall[0] % woerter.length] + ARTEN[art].toLowerCase() + (10 + zufall[1] % 90);
  }
  function lies() {
    try {
      const d = JSON.parse(localStorage.getItem(KEY));
      const liste = (d?.liste || []).filter((p) => p && p.id && sauber(p.name)).map((p) => ({ id: String(p.id), name: sauber(p.name), bild: p.bild >= 0 && p.bild < 24 ? p.bild | 0 : 0, online: !!p.online, sterne: Array.isArray(p.sterne) ? p.sterne.filter(x => typeof x === "string").slice(0, 50) : [] }));
      return { liste, aktiv: liste.some((p) => p.id === d.aktiv) ? d.aktiv : "" };
    } catch { return { liste: [], aktiv: "" }; }
  }
  let D = lies();
  const sichern = () => { try { localStorage.setItem(KEY, JSON.stringify(D)); return true; } catch { return false; } };
  const ich = () => D.liste.find((p) => p.id === D.aktiv);

  const el = (tag, klasse, text) => { const e = document.createElement(tag); if (klasse) e.className = klasse; if (text) e.textContent = text; return e; };
  const knopf = (text, tun, klasse = "knopf") => { const b = el("button", klasse, text); b.type = "button"; b.onclick = tun; return b; };

  /* ---------- Anmeldung ---------- */
  const an = $("anmeldung"), tafel = an.querySelector(".tafel");
  const einladend = sauber(new URLSearchParams(location.hash.slice(1)).get("von") || window.AbanTeam?.team?.name); // jemand hat einen Link geschickt
  an.addEventListener("cancel", (e) => { if (!ich()) e.preventDefault(); });
  function anmeldung(form) {
    if (!an.open) an.showModal();
    tafel.replaceChildren();
    if (D.liste.length && !form) {
      tafel.append(el("h1", "", "Wer spielt?"));
      if (einladend) tafel.append(el("p", "", einladend + " lädt dich ein."));
      const g = el("div", "profile");
      for (const p of D.liste) {
        const b = knopf("", () => rein(p, p.online), "");
        b.append(O.gesicht(p.bild), el("span", "", p.name));
        g.append(b);
      }
      if (D.liste.length < HOECHSTENS) {
        const b = knopf("", () => anmeldung({}), "");
        b.setAttribute("aria-label", "Neu");
        b.append(el("i", "plus", "+"), el("span", "", "Neu"));
        g.append(b);
      }
      tafel.append(g, el("p", "fehler"));
      g.querySelector("button").focus();
      return;
    }
    // Neues Profil oder ein bestehendes ändern
    const alt = form?.id ? form : null;
    let art = alt ? (alt.bild / 6) | 0 : (Math.random() * 4) | 0, farbe = alt ? alt.bild % 6 : 0;
    const f = el("form"), name = el("input", "feld"), figur = el("div", "figur"), arten = el("div", "arten"), farben = el("div", "farben"), rechts = el("div"), fehler = el("p", "fehler");
    fehler.setAttribute("role", "alert");
    name.type = "text"; name.maxLength = 14; name.autocomplete = "nickname"; name.placeholder = "Dein Spielname"; name.setAttribute("aria-label", "Dein Spielname"); name.enterKeyHint = "go";
    name.value = alt ? alt.name : D.liste.length ? "" : sauber(window.AbanArcade?.profile().name);
    const male = () => {
      figur.firstChild?.replaceWith(O.gesicht(art * 6 + farbe));
      arten.replaceChildren(...ARTEN.map((n, i) => { const b = knopf("", () => { art = i; male(); }, ""); b.append(O.gesicht(i * 6 + farbe)); b.setAttribute("aria-label", n); b.setAttribute("aria-pressed", String(i === art)); return b; }));
      farben.replaceChildren(...FARBEN[art].map((c, i) => { const b = knopf("", () => { farbe = i; male(); }, ""); b.style.setProperty("--f", c); b.setAttribute("aria-label", "Anzug " + (i + 1)); b.setAttribute("aria-pressed", String(i === farbe)); return b; }));
    };
    rechts.append(arten, farben);
    figur.append(el("i"), rechts);
    male();
    const fertig = (online) => {
      const n = sauber(name.value);
      if (!n) { fehler.textContent = "Gib dir zuerst einen Namen."; name.focus(); return; }
      // Erst beim Speichern die bisherige Sitzung trennen. Abmelden löscht den lokalen Token sofort.
      if (!alt && ich()) void O.abmelden();
      const p = { id: alt?.id || nummer(), sterne: alt?.sterne || [], name: n, bild: art * 6 + farbe, online };
      D.liste = alt ? D.liste.map((q) => (q.id === p.id ? p : q)) : [...D.liste, p];
      rein(p, online, fehler);
    };
    f.append(el("h1", "", alt ? "Dein Profil" : einladend ? einladend + " lädt dich ein" : "Spielprofil erstellen"));
    if (!alt) f.append(el("p", "", "Eine Figur und ein Spitzname für alle Spiele."));
    const feld = el("div","spielname");
    const wuerfel = knopf("", () => {
      name.value = spielname(art);
      fehler.textContent = "";
    }, "wuerfel");
    wuerfel.title = "Namen vorschlagen";
    wuerfel.setAttribute("aria-label",wuerfel.title);
    wuerfel.innerHTML = '<svg viewBox="0 0 24 24" width="25" height="25" aria-hidden="true" fill="currentColor"><g transform="rotate(12 12 12)"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="8" cy="8" r="1.5"/><circle cx="16" cy="8" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="8" cy="16" r="1.5"/><circle cx="16" cy="16" r="1.5"/></g></svg>';
    feld.append(name,wuerfel);
    f.append(figur,feld);
    const st = el("div", "stapel");
    if (alt) {
      const s = el("button", "knopf gelb gross", "Speichern"); s.type = "submit";
      st.append(s);
      f.onsubmit = (e) => { e.preventDefault(); fertig(alt.online); };
    } else {
      const s = el("button", "knopf gelb gross", "Online spielen"); s.type = "submit";
      st.append(s, el("p", "hinweis", "Andere sehen deinen Spitznamen und deine Figur bis zu 15 Minuten nach deiner letzten Verbindung. Dein Profil bleibt auf diesem Gerät."), knopf("Nur für mich spielen", () => fertig(false), "leise"));
      f.onsubmit = (e) => { e.preventDefault(); fertig(true); };
    }
    if (D.liste.length) st.append(knopf("Zurück", () => (ich() ? an.close() : anmeldung()), "leise"));
    else st.append(knopf("Als Gast stöbern", () => { if (!sauber(name.value)) name.value = "Gast"; fertig(false); }, "leise"));
    f.append(fehler, st);
    tafel.append(f);
  }
  async function rein(p, online, wo = tafel.querySelector(".fehler")) {
    D.aktiv = p.id;
    p.online = online;
    D.liste = D.liste.map((q) => (q.id === p.id ? p : q));
    if (!sichern()) { wo.textContent = "Dein Browser speichert nichts. Schalte den privaten Modus aus, dann klappt es."; return; }
    window.AbanArcade?.setName(p.name);
    document.documentElement.classList.remove("anmelden");
    an.close();
    nurSterne = false; $("finden").value = $("personen").value = ""; suchen();
    male();
    scrollTo(0, 0);
    if (online) await online_an();
    else if (O.sichtbar) await O.abmelden();
    male();
  }
  let anmeldungLaeuft;
  function online_an() {
    const p = ich();
    if (!p) return Promise.resolve(false);
    if (anmeldungLaeuft?.profil === p) return anmeldungLaeuft.auftrag;
    const auftrag = verbinden(p).finally(() => {
      if (anmeldungLaeuft?.auftrag === auftrag) { anmeldungLaeuft = null; male(); }
    });
    anmeldungLaeuft = {profil:p,auftrag};
    male();
    return auftrag;
  }
  async function verbinden(p) {
    try {
      if (!await O.anmelden(p.name, p.bild) || ich() !== p) return false;
      p.online = true;
      sichern();
      male();
      return true;
    } catch {
      O.zettel({ bild: p.bild, titel: "Online geht gerade nicht", text: "Prüf dein Internet. Allein spielen kannst du trotzdem.", knoepfe: [["Nochmals versuchen", online_an, 1]], bleibt: 15000 });
      return false;
    }
  }
  async function online_aus() {
    ich().online = false;
    sichern();
    await O.abmelden();
    male();
  }

  /* Persönliche Bibliothek */
  const normal = t => t.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "").replace(/ß/g,"ss").replace(/[^\p{L}\p{N}]+/gu," ").trim();
  const passt = (text, eingabe) => normal(eingabe).split(" ").every(w => normal(text).includes(w));
  const genre = {
    minigolf:"minigolf golf sport physik",
    rallye:"kart racing auto rennen coast rush", jump:"jump and run platformer hüpfen",
    wacht:"tower defense strategie", tempel:"puzzle rätsel plattform", rift:"kampf fighting",
    lebenspfad:"brettspiel würfel", minis:"minispiele duell", flug:"neon flug fliegen shooter",
    survivor:"action survival shooter", traumhaus:"bauen simulation",
    menschheit:"aufbau stadtbau strategie simulation geschichte steinzeit mittelalter gegenwart"
  };
  const modus = {
    minigolf:"Duell",
    menschheit:"Koop", wacht:"Koop", rallye:"Koop · Duell", jump:"Koop",
    tempel:"Koop", rift:"Duell", lebenspfad:"Koop · Duell", flug:"Koop · Duell", orbital:"Duell",
    survivor:"Koop", traumhaus:"Koop", minis:"Duell", wort:"Duell", bruecke:"Duell",
    racer:"Duell", sprung:"Duell", park:"Koop", wildnis:"Koop", dungeon:"Koop", zusammen:"Koop"
  };
  const minis = Object.entries(O.SPIELE).filter(([,s]) => s.mini);
  for (const [key] of minis) modus[key] = "Duell";
  function miniWahl(spiel, waehlen) {
    const feld = el("select","feld");
    feld.setAttribute("aria-label","Minispiel wählen");
    feld.add(new Option("Mix Arena · freie Auswahl", "minis"));
    for (const [key,s] of minis) feld.add(new Option(s.n,key));
    feld.value = spiel;
    feld.onchange = () => waehlen(feld.value);
    return feld;
  }
  const karten = [...document.querySelectorAll(".spiel")].map(k => {
    const id = k.dataset.spiel || k.querySelector(".bild").pathname;
    const name = k.querySelector("h2").textContent;
    const art = modus[id] || "";
    k.dataset.modus = art.toLowerCase();
    const wer = k.querySelector(".wer");
    if (wer && art) wer.textContent = art + " · " + (k.hasAttribute("data-vier") ? "2–4 Spieler" : "2 Spieler");
    if (id === "minis") {
      const feld = miniWahl("minis", key => {
        if (key !== "minis") zusammen(key);
        feld.value = "minis";
      });
      feld.options[0].text = "Direkt zu einem der 20 Duelle …";
      k.querySelector(".text").append(feld);
    }
    const stern = knopf("★", () => {
      const p = ich();
      if (!p) return;
      const vorher = p.sterne.map(key => ["wort","bruecke"].includes(id) && key === O.SPIELE[id].p ? id : key);
      p.sterne = vorher.includes(id) ? vorher.filter(v => v !== id) : [...vorher,id];
      if (!sichern()) {
        p.sterne = vorher;
        O.zettel({titel:"Favorit konnte nicht gespeichert werden",bild:p.bild});
      }
      suchen();
    }, "stern");
    stern.setAttribute("aria-label", name + " als Favorit");
    k.append(stern);
    return {k,id,stern,text:k.querySelector(".text").textContent + " " + (genre[id] || (id === "wort" || id === "bruecke" ? "Wortspiel Rätsel" : "")) + (id === "minis" ? " " + minis.map(([,s]) => s.n).join(" ") : "") + (art ? " Online Multiplayer " + (art.includes("Duell") ? "PvP gegeneinander " : "") + (art.includes("Koop") ? "zusammen Team " : "") : "")};
  });
  let nurSterne = false;
  function suchen() {
    const sterne = ich()?.sterne || [], frage = $("finden").value;
    let n = 0;
    for (const {k,id,stern,text} of karten) {
      const an = sterne.includes(id) || (["wort","bruecke"].includes(id) && sterne.includes(O.SPIELE[id].p));
      stern.setAttribute("aria-pressed",String(an));
      const g = document.documentElement.dataset.gruppe;
      k.hidden = ((g === "koop" || g === "duell") && !k.dataset.modus.includes(g)) || (nurSterne && !an) || !passt(text,frage);
      if (!k.hidden && getComputedStyle(k).display !== "none") n++;
    }
    $("lieblinge").setAttribute("aria-pressed",String(nurSterne));
    $("lieblinge").firstElementChild.textContent = sterne.length;
    $("treffer").hidden = !nurSterne && !frage && !document.documentElement.dataset.gruppe;
    $("treffer").firstElementChild.textContent = n ? n + (n === 1 ? " Spiel" : " Spiele") :
      nurSterne && !sterne.length ? "Tippe auf den Stern am Spiel, um es zu merken." : "Kein Treffer. Probiere ein anderes Stichwort.";
  }
  $("finden").oninput = suchen;
  $("lieblinge").onclick = () => { nurSterne = !nurSterne; suchen(); };
  $("reset").onclick = () => { nurSterne = false; $("finden").value = ""; filter[0].click(); $("finden").focus(); };

  /* Öffentliche, befristete Spielsuche. Die Einladung bleibt privat. */
  let meldung;
  const stile = {locker:"Lockere Runde", lernen:"Zusammen üben", rekord:"Auf Rekordjagd"};
  const aktuell = q => q?.suche?.bis > Date.now() && O.SPIELE[q.suche.spiel] && stile[q.suche.art];
  const eigene = () => O.sichtbar && O.leute?.find(q => q.self && aktuell(q))?.suche;
  function lobby(offen) {
    $("online").hidden = !offen;
    $("treff").setAttribute("aria-expanded",String(offen));
  }
  $("treff").onclick = () => { lobby($("online").hidden); if (!$("online").hidden) O.auffrischen(); };
  $("aktuell").onclick = () => O.auffrischen();
  $("personen").oninput = male;
  $("posten").onclick = () => entwurf();
  function entwurf(spiel) {
    const alt = eigene(), p = ich();
    const auswahl = el("select","feld"), stil = el("select","feld"), vorschau = el("div","vorschau");
    const fehler = el("p","fehler"), st = el("div","stapel");
    fehler.setAttribute("role","alert");
    for (const [key,s] of Object.entries(O.SPIELE)) auswahl.add(new Option(s.n,key));
    for (const [key,t] of Object.entries(stile)) stil.add(new Option(t,key));
    auswahl.value = spiel || alt?.spiel || "rallye";
    stil.value = alt?.art || "locker";
    const zeige = () => {
      const v = el("div"), img = el("img");
      img.src = bildVon(auswahl.value); img.alt = "";
      v.append(el("b","",p.name + " sucht Mitspieler"),el("p","",auswahl.selectedOptions[0].text + " · " + stile[stil.value]));
      vorschau.replaceChildren(img,v);
    };
    zeige();
    for (const [name,feld] of [["Spiel",auswahl],["Spielstil",stil]]) {
      const label = el("label","",name);
      feld.onchange = zeige; label.append(feld); st.append(label);
    }
    const senden = async weg => {
      for (const b of st.querySelectorAll("button,select")) b.disabled = true;
      fehler.textContent = "";
      try {
        if (!O.sichtbar && (weg || !await online_an())) throw new Error();
        const suche = await O.suche(weg ? "" : auswahl.value,stil.value);
        const selbst = O.leute?.find(q => q.self);
        if (selbst) selbst.suche = suche;
        else if (suche) O.leute = [...(O.leute || []),{self:true,name:p.name,bild:p.bild,suche}];
        zu(); $("personen").value = ""; lobby(true); male();
        $("online").scrollIntoView({block:"nearest"});
        $("meldung").textContent = weg ? "Suche beendet." : "Gepostet. Du kannst jetzt Einladungen bekommen.";
        clearTimeout(meldung);
        meldung = setTimeout(() => { $("meldung").textContent = ""; },5000);
      } catch(e) {
        fehler.textContent = e.status === 429 ? "Zu viele Änderungen. Warte kurz und versuche es erneut." : "Änderung fehlgeschlagen. Prüfe die Verbindung und versuche es erneut.";
      } finally { for (const b of st.querySelectorAll("button,select")) b.disabled = false; }
    };
    st.append(vorschau,el("p","", "Dein Spitzname und deine Figur sind online sichtbar. Die Suche endet nach 10 Minuten oder sobald du eine Einladung für dieses Spiel annimmst."),fehler,
      knopf(!O.sichtbar ? "Online gehen und posten" : alt ? "Suche aktualisieren" : "Suche posten",()=>senden(false),"knopf gelb"));
    if (alt) st.append(knopf("Suche beenden",()=>senden(true)));
    blatt(el("h2","",alt ? "Deine Suche" : "Mitspieler suchen"),st);
  }
  function brett(liste) {
    const offen = liste.filter(aktuell).sort((a,b) => Number(b.self)-Number(a.self) || b.suche.bis-a.suche.bis);
    $("posten").textContent = eigene() ? "Suche bearbeiten" : "＋ Mitspieler suchen";
    const zahl = (O.leute || []).filter(aktuell).length;
    $("aktiv").textContent = zahl ? " · " + zahl + (zahl === 1 ? " Suche" : " Suchen") : "";
    $("brett").replaceChildren(...offen.map(q => {
      const {spiel,art,bis} = q.suche, s = O.SPIELE[spiel];
      const b = knopf("",() => {
        if (bis <= Date.now()) return male();
        if (q.self) return entwurf();
        const fehler = el("p","fehler"), st = el("div","stapel");
        st.append(el("p","",s.n + " · " + stile[art]), fehler,knopf(O.sichtbar ? "Einladen und starten" : "Online gehen und einladen",async () => {
          const frisch = O.leute?.find(a => a.id === q.id);
          if (!aktuell(frisch) || frisch.suche.bis !== bis) {
            fehler.textContent = "Die Suche ist abgelaufen oder wurde geändert. Öffne die Liste erneut.";
            return;
          }
          if (O.sichtbar || await online_an()) einladen(spiel,[frisch],fehler);
        },"knopf gelb"), knopf("Profil ansehen",()=>person(q)));
        blatt(el("h2","",q.name),st);
      },"angebot");
      const v = el("span");
      v.append(el("b","",(q.self ? "Du" : q.name) + " · " + s.n),el("small","",stile[art] + " · noch " + Math.ceil((bis-Date.now())/60000) + " Min."));
      b.append(O.gesicht(q.bild),v,el("strong","",q.self ? "Ändern" : "Einladen"));
      return b;
    }));
  }

  /* ---------- Kopf und Liste ---------- */
  function status(q) {
    if (q.lobby) return q.lobby === "frei" ? "Öffentliche Lobby · Platz frei" : "Besetzt";
    return aktuell(q) ? "Sucht · " + O.SPIELE[q.suche.spiel].n : O.SPIELE[q.spiel]?.n || "Online";
  }
  function profilkopf(q, info) {
    const kopf = el("div","person meinprofil"), text = el("div");
    text.append(el("h2","",q.name),el("p","",info));
    kopf.append(O.gesicht(q.bild),text);
    return kopf;
  }
  function spielerListe(ul, leute) {
    const sortiert = [...leute].sort((a,b) => Number(!!aktuell(b))-Number(!!aktuell(a)) || a.name.localeCompare(b.name,"de")).slice(0,80);
    const stand = JSON.stringify(sortiert.map(q => [q.id,q.name,q.bild,status(q)]));
    if (ul.stand === stand) return;
    ul.stand = stand;
    ul.classList.add("spielerreihe");
    ul.replaceChildren(...sortiert.map(q => {
      const li = el("li"), k = knopf("", () => person(q), "");
      const text = el("span");
      text.append(el("b","",q.name),el("small","",status(q)));
      k.append(O.gesicht(q.bild),text,el("strong","",q.lobby === "frei" ? "Beitreten" : q.lobby === "voll" ? "Profil" : "Einladen"));
      k.setAttribute("aria-label",q.name + " · " + k.lastChild.textContent);
      li.append(k);
      return li;
    }));
  }
  function male() {
    const p = ich();
    if (!p) return;
    const b = $("ich"), stand = el("small", O.sichtbar ? "an" : "", O.sichtbar ? "Online" : "Nur für dich"), w = el("span");
    w.append(el("b", "", p.name), stand);
    b.replaceChildren(O.gesicht(p.bild), w);
    const liste = (O.leute || []).filter(q => !q.self || O.sichtbar);
    const treffer = liste.filter(q => passt([q.name,O.SPIELE[q.spiel]?.n,O.SPIELE[q.suche?.spiel]?.n,stile[q.suche?.art]].join(" "),$("personen").value));
    const andere = treffer.filter(q => !q.self);
    brett(treffer);
    fenster.aktualisiereSuche?.();
    for (const {k} of karten) {
      const online = k.querySelector("[data-online]");
      if (!online) continue;
      const n = liste.filter(q => !q.self && aktuell(q) && passtZu(k.dataset.spiel,q.suche.spiel)).length;
      const label = modus[k.dataset.spiel];
      online.textContent = n ? "Online · " + n + (n === 1 ? " sucht" : " suchen") :
        label.includes("·") ? "Online" : label + " online";
    }
    $("zahl").textContent = O.gestoert ? "Liste offline" : !O.leute ? "Lobby" : (liste.filter(q => !q.self).length + Number(O.sichtbar)) + " online";
    $("leute").hidden = !andere.length;
    spielerListe($("leute"),andere);
    fenster.profilListe?.();
    $("leer").textContent = O.gestoert ? "Die Liste lädt gerade nicht. Ich versuche es weiter."
      : !O.leute ? "Ich schaue nach, wer da ist …"
      : $("personen").value && !andere.length ? "Keine weiteren Treffer."
      : andere.length ? (O.sichtbar ? "Tippe jemanden an, um zusammen zu spielen." : "Geh online, dann kannst du sie einladen.")
      : O.sichtbar ? "Ausser dir ist gerade niemand da. Schick jemandem einen Link."
      : "Gerade ist niemand da. Geh online, dann können dich andere einladen.";
    const wartet = anmeldungLaeuft?.profil === p && !O.sichtbar;
    $("geh").hidden = O.sichtbar || wartet;
    $("sichtbarInfo").hidden = !O.sichtbar && !wartet;
    $("sichtbarText").textContent = wartet ? "Verbindung zur Lobby …" :
      O.sichtbar ? "Öffentlich sichtbar als " + O.spielname + "." : "";
    $("verbergen").hidden = !O.sichtbar;
  }
  addEventListener("arcade-leute", male);
  $("geh").onclick = online_an;
  $("verbergen").onclick = online_aus;
  // Bei einem schnellen Wechsel erst den gemeinsamen Zugang für die Lobby speichern.
  $("zurLobby").onclick = async e => {
    if (!anmeldungLaeuft || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    await anmeldungLaeuft.auftrag;
    location.assign($("zurLobby").href);
  };
  addEventListener("online", () => { if (ich()?.online && !O.sichtbar) online_an(); });
  O.platzAnmelden = online_an;
  $("ich").onclick = () => {
    const p = ich(), st = el("div","stapel"), kopf = profilkopf(p,O.sichtbar ? "Online" : "Privat");
    const mehr = el("details","optionen"), extras = el("div","stapel");
    mehr.append(el("summary","","Profil & Einstellungen"),extras);
    const aktionen = el("div","aktionen");
    aktionen.append(knopf("Postfach öffnen", () => { zu(); window.ArcadeChat.zeige(); },"knopf blau"),
      knopf("Favoriten · " + p.sterne.length, () => { zu(); $("reset").click(); $("lieblinge").click(); $("lieblinge").scrollIntoView({block:"center"}); }));
    const liste = el("ul"), titel = el("h3"), leer = el("p");
    function aktualisieren() {
      const andere = (O.leute || []).filter(q => !q.self);
      titel.textContent = "Einladen · " + andere.length + " online";
      spielerListe(liste,andere);
      leer.hidden = !!andere.length;
      leer.textContent = O.gestoert ? "Liste wird neu geladen …" : !O.leute ? "Lade Spieler …" : "Gerade ist niemand sonst online.";
    }
    if (!O.sichtbar) st.append(knopf("Online gehen",async () => { if (await online_an()) $("ich").click(); },"knopf gelb"));
    st.append(aktionen,titel,liste,leer,knopf(eigene() ? "Meine Suche bearbeiten" : "Mitspieler suchen", () => entwurf()),mehr);
    extras.append(knopf("Name und Figur ändern", () => { zu(); anmeldung(p); }),
      knopf("Profil wechseln", async () => { zu(); await O.abmelden(); D.aktiv = ""; sichern(); anmeldung(); }));
    const hinweise = knopf("", () => { O.hinweise = !O.hinweise; schalter(); }, "schalter");
    hinweise.setAttribute("role","switch");
    hinweise.setAttribute("aria-label","Spielanfragen einblenden");
    function schalter() {
      hinweise.setAttribute("aria-checked", String(O.hinweise));
      hinweise.replaceChildren(el("span","","Spielanfragen einblenden"),el("b","",O.hinweise ? "An" : "Aus"));
    }
    schalter();
    extras.prepend(hinweise);
    if (D.liste.length < HOECHSTENS) extras.append(knopf("Neues Profil erstellen", () => { zu(); anmeldung({}); }));
    if (O.sichtbar) extras.append(knopf("Unsichtbar werden", () => { zu(); online_aus(); }),
      el("small","","Nach dem letzten Lebenszeichen bleibst du bis zu 15 Minuten sichtbar. Du kannst dich jederzeit ausblenden."));
    const stumme = O.stumme();
    if (stumme.length) {
      const l = el("div", "stapel");
      for (const q of stumme) l.append(knopf(q.name + " wieder zeigen", (e) => { O.laut(q.id); e.target.remove(); }, "leise"));
      extras.append(el("h3", "", "Stumm geschaltet"), l);
    }
    if (D.liste.length > 1) extras.append(knopf("Profil löschen", (e) => {
      if (e.target.textContent !== "Wirklich löschen?") { e.target.textContent = "Wirklich löschen?"; return; }
      zu(); O.abmelden(); D.liste = D.liste.filter((q) => q.id !== p.id); D.aktiv = ""; sichern(); anmeldung();
    }, "leise"));
    aktualisieren();
    blatt(kopf,st);
    fenster.profilListe = aktualisieren;
    O.auffrischen();
  };

  /* ---------- Fenster ---------- */
  const fenster = $("blatt");
  const zu = () => fenster.close();
  fenster.addEventListener("close", () => { if (!fenster.open) fenster.profilListe = null; });
  fenster.addEventListener("click", (e) => { if (e.target === fenster) zu(); });
  function blatt(...teile) {
    fenster.profilListe = null;
    fenster.aktualisiereSuche = null;
    const x = knopf("×", zu, "zu");
    x.setAttribute("aria-label", "Schliessen");
    fenster.setAttribute("aria-label", teile[0]?.querySelector("h2")?.textContent || teile[0]?.textContent || "Arcade");
    fenster.replaceChildren(...teile, x);
    if (!fenster.open) fenster.showModal();
    O.heim();
    fenster.scrollTop = 0;
  }
  const bildVon = (spiel) => spiel === "orbital" ? bildVon("flug") : O.SPIELE[spiel]?.mini ? bildVon("minis") : document.querySelector(`.spiel[data-spiel="${spiel}"] img`)?.getAttribute("src");
  const mitTeam = (spiel) => window.AbanTeam?.verbunden && (O.SPIELE[spiel]?.t || ["tempel", "flug", "survivor", "lebenspfad", "jump", "rallye", "wacht", "rift", "menschheit"].includes(spiel));

  function person(q) {
    const kopf = profilkopf(q,status(q)), g = el("div","kacheln spielwahl"), fehler = el("p","fehler"), st = el("div","stapel");
    fehler.setAttribute("role","alert");
    const senden = spiel => {
      const jetzt = O.leute?.find(a => a.id === q.id && !a.self);
      if (!jetzt) { fehler.textContent = q.name + " ist nicht mehr online."; return; }
      einladen(spiel,[jetzt],fehler);
    };
    if (!O.sichtbar) {
      st.append(knopf("Online gehen und einladen", async () => { if (await online_an()) person(q); }, "knopf gelb gross"));
      return blatt(kopf, st);
    }
    const gesucht = aktuell(q) && q.suche.spiel;
    const gruppen = el("div", "aktionen");
    const filtern = art => {
      for (const b of g.children) b.hidden = !!art && !(b.dataset.titel === "flug" ? "Koop" : modus[b.dataset.titel]).includes(art);
      for (const b of gruppen.children) b.setAttribute("aria-pressed",String(b.dataset.art === art));
    };
    for (const art of ["", "Koop", "Duell"]) {
      const b = knopf(art || "Alle", () => filtern(art));
      b.dataset.art = art;
      gruppen.append(b);
    }
    for (const spiel of Object.keys(O.SPIELE)) {
      if (spiel === gesucht || O.SPIELE[spiel].mini) continue;
      const b = knopf("", () => senden(spiel), ""), i = el("img");
      b.dataset.titel = spiel;
      i.src = bildVon(spiel); i.alt = ""; i.loading = "lazy";
      b.append(i, el("span", "", spiel === "flug" ? "Aether Run · Koop" : spiel === "orbital" ? "Aether Run · Duell" : O.SPIELE[spiel].n + " · " + modus[spiel]));
      g.append(b);
    }
    filtern("");
    const chat = knopf("Chat öffnen", () => { zu(); window.ArcadeChat.zeige(q); }, "knopf blau");
    const aktionen = el("div","aktionen");
    aktionen.append(chat,knopf("Winken", async (e) => {
      const k = e.target;
      k.disabled = true;
      try { await O.sende(q.id, "gruss"); k.textContent = "Gewinkt"; } catch { k.disabled = false; k.textContent = "Nochmals winken"; }
    }));
    st.append(aktionen,knopf(q.name + " stumm schalten", () => { O.stumm(q); zu(); }, "leise"));
    const spielanfrage = knopf(q.lobby === "frei" ? "Ohne Code beitreten" : "Direkt zum Spielen anfragen", async () => {
      spielanfrage.disabled = true;
      fehler.textContent = "";
      try { await O.anfragen(q,q.lobby === "frei"); }
      catch { spielanfrage.disabled = false; fehler.textContent = "Anfrage fehlgeschlagen. Prüfe, ob ihr beide online seid."; }
    }, "knopf gelb gross");
    const teile = [kopf,fehler];
    if (q.lobby !== "voll") teile.push(spielanfrage);
    if (gesucht) teile.push(knopf("Zu " + O.SPIELE[gesucht].n + " einladen", () => {
      const neu = O.leute?.find(a => a.id === q.id);
      if (!aktuell(neu) || neu.suche.bis !== q.suche.bis) {
        fehler.textContent = "Diese Suche ist abgelaufen. Wähle ein anderes Spiel.";
        return;
      }
      senden(gesucht);
    },"knopf gelb direkt"));
    let mini = "minis";
    const direkt = knopf("Zur Mix Arena einladen", () => senden(mini),"knopf blau");
    teile.push(miniWahl(mini, k => {
      mini = k;
      direkt.textContent = "Zu " + O.SPIELE[k].n + " einladen";
    }), direkt);
    blatt(...teile,el("h3","",gesucht ? "Anderes Spiel wählen" : "Spiel antippen und einladen"),gruppen,g,st);
  }

  /* ---------- Einladen: Einladung verschicken und selbst den Raum öffnen ---------- */
  // Eine private Stadt wird nur geöffnet, wenn der Einladende sie online spielen will.
  function stadtBereit(fehler) {
    try {
      if (localStorage.getItem("menschheit.offline") === "1") {
        fehler.textContent = "Menschheit ist offline. Aktiviere im Spiel unter Einstellungen die Verbindung, bevor du einlädst.";
        return false;
      }
      sessionStorage.setItem("arcadeNeueStadt", "");
      sessionStorage.removeItem("arcadeNeueStadt");
      return true;
    } catch {
      fehler.textContent = "Öffne deine Stadt und lade im Spiel unter Freunde ein.";
      return false;
    }
  }
  let unterwegs = false;
  async function einladen(spiel, leute, fehler) {
    if (unterwegs || (spiel === "menschheit" && !stadtBereit(fehler))) return;
    unterwegs = true;
    fehler.textContent = "";
    const s = O.SPIELE[spiel];
    try {
      if (s.t) {
        const raum = window.AbanTeam.einladung(spiel, leute[0].name);
        if (raum) await O.sende(leute[0].id, "einladung", spiel, raum);
        zu();
        O.zettel({ bild: leute[0].bild, titel: "Einladung ist bei " + leute[0].name, text: s.n + " startet, sobald ihr verbunden seid." });
        $("team").scrollIntoView({ block: "center" });
        return;
      }
      const raum = O.raum(spiel), r = await Promise.allSettled(leute.map((q) => O.sende(q.id, "einladung", spiel, raum)));
      if (!r.some((x) => x.status === "fulfilled")) throw r[0].reason;
      geheZu(spiel, raum);
    } catch (e) {
      fehler.textContent = e?.status === 429 ? "Das waren viele Einladungen auf einmal. Warte eine Minute." : "Die Einladung ging nicht raus. Prüf dein Internet und versuch es nochmals.";
    } finally { unterwegs = false; }
  }
  function geheZu(spiel, raum, gast) {
    if (O.SPIELE[spiel].stadt && !gast)
      sessionStorage.setItem("arcadeNeueStadt",raum);
    merken(O.SPIELE[spiel].p, O.SPIELE[spiel].n);
    location.href = O.adresse(spiel, raum, gast);
  }
  async function linkSchicken(spiel, fehler) {
    if (spiel === "menschheit" && !stadtBereit(fehler)) return;
    const s = O.SPIELE[spiel];
    if (s.t) {
      zu();
      window.AbanTeam.spiele(spiel);
      $("team").scrollIntoView({ block: "center" });
      return window.AbanTeam.einladen();
    }
    const raum = O.raum(spiel), url = location.origin + O.adresse(spiel, raum, true), text = "Spiel mit mir " + s.n + ". Öffne den Link, dann bist du in meinem Raum.";
    try {
      if (navigator.share) await navigator.share({ title: s.n, text, url });
      else await navigator.clipboard.writeText(text + " " + url);
    } catch (e) {
      if (e?.name === "AbortError") return;
      fehler.textContent = s.stadt ? "Öffne deine Stadt und teile den Link unter Freunde." : "Teilen geht hier nicht. Öffne den Raum und gib den Code weiter.";
      return;
    }
    geheZu(spiel, raum);
  }
  // Eine laufende Suche im passenden Spiel direkt anbieten, auch bei geschlossener Lobby.
  function passtZu(spiel, gesucht) {
    return spiel === gesucht || (spiel === "minis" && O.SPIELE[gesucht]?.mini) || (spiel === "flug" && gesucht === "orbital");
  }
  function passende(spiel, feld, fehler) {
    const offen = (O.leute || []).filter(q => !q.self && aktuell(q) && passtZu(spiel,q.suche.spiel));
    const stand = JSON.stringify([O.sichtbar,...offen.map(q => [q.id,q.name,q.bild,q.suche.spiel,q.suche.bis])]);
    if (feld.dataset.stand === stand) return;
    feld.dataset.stand = stand;
    feld.hidden = !offen.length;
    feld.replaceChildren();
    for (const q of offen.slice(0, 4)) {
      const b = knopf("", async () => {
        const neu = O.leute?.find(v => v.id === q.id);
        if (!aktuell(neu) || neu.suche.spiel !== q.suche.spiel || neu.suche.bis !== q.suche.bis) {
          fehler.textContent = "Diese Suche ist beendet. Wähle eine andere Person.";
          passende(spiel,feld,fehler);
          return;
        }
        if (O.sichtbar || await online_an()) einladen(neu.suche.spiel,[neu],fehler);
      }, "angebot");
      const text = el("span");
      text.append(el("b","",q.name + " sucht"), el("small","",O.SPIELE[q.suche.spiel].n + " · " + stile[q.suche.art]));
      b.append(O.gesicht(q.bild), text, el("strong","", O.sichtbar ? "Einladen" : "Online & einladen"));
      feld.append(b);
    }
  }
  function zusammen(spiel) {
    const s = O.SPIELE[spiel], fehler = el("p", "fehler"), teile = [el("h2", "", s.n), el("p", "", modus[spiel] + " · " + (s.max === 2 ? "Zu zweit, jeder am eigenen Gerät." : "Zwei bis " + ["", "", "", "drei", "vier", "", "", "", "acht"][s.max] + ", jeder am eigenen Gerät."))];
    if (s.stadt) teile[1].textContent = "Ihr startet eine neue Steinzeitwelt. Gäste schauen zuerst zu. Unter Freunde kannst du das Mitbauen erlauben.";
    if (spiel === "flug" || spiel === "orbital") {
      teile[1].textContent = spiel === "flug" ? "Koop · Gemeinsam durch die Schlucht." : "Duell · Wer zuerst drei Abschüsse schafft, gewinnt.";
      teile.push(knopf(spiel === "flug" ? "Zum Orbitalduell wechseln" : "Zum Koop wechseln", () => zusammen(spiel === "flug" ? "orbital" : "flug")));
    }
    if (s.mini || spiel === "minis") teile.push(miniWahl(spiel, zusammen));
    const angebote = el("div","stapel");
    passende(spiel,angebote,fehler);
    teile.push(angebote);
    if (mitTeam(spiel)) {
      const st = el("div", "stapel");
      st.append(knopf("Mit " + (AbanTeam.team.name || "deinem Partner") + " starten", () => { zu(); AbanTeam.spiele(spiel); }, "knopf gelb gross"));
      teile.push(st);
    }
    const andere = (O.leute || []).filter((q) => !q.self);
    if (andere.length && O.sichtbar) {
      const ul = el("ul", "wahl"), los = knopf("Einladen und starten", () => einladen(spiel, [...ul.querySelectorAll(":checked")].map((i) => andere[i.value]), fehler), "knopf gelb gross"), st = el("div", "stapel");
      andere.slice(0, 40).forEach((q, i) => {
        const li = el("li"), l = el("label"), c = el("input"), n = el("span", "", q.name);
        c.type = s.max === 2 ? "radio" : "checkbox"; c.name = "wen"; c.value = i;
        n.append(el("small","",status(q)));
        l.append(c, O.gesicht(q.bild), n);
        li.append(l);
        ul.append(li);
      });
      los.disabled = true;
      ul.onchange = () => {
        const n = ul.querySelectorAll(":checked").length;
        los.disabled = !n;
        if (s.max > 2) for (const c of ul.querySelectorAll("input:not(:checked)")) c.disabled = n >= s.max - 1;
      };
      st.append(los);
      teile.push(el("h3", "", "Wer ist da?"), ul, fehler, st);
    } else {
      teile.push(fehler);
      if (!O.sichtbar) { const st = el("div", "stapel"); st.append(knopf("Online gehen", async () => { if (await online_an()) zusammen(spiel); }, "knopf blau")); teile.push(st); }
      else teile.push(el("h3", "", "Gerade ist niemand sonst online"));
    }
    const st = el("div", "stapel");
    st.append(knopf("Mitspieler suchen", () => entwurf(spiel)));
    st.append(knopf("Link schicken", () => linkSchicken(spiel, fehler), andere.length && O.sichtbar ? "knopf" : "knopf gelb gross"));
    if (s.stadt) {
      st.append(knopf("Eigene Stadt öffnen", () => location.href = s.p));
      teile.push(st,el("p","","Eine bestehende Stadt teilst du im Spiel unter Freunde per Link oder QR-Code."));
    } else if (!s.t) {
      st.append(knopf("Raum öffnen", () => geheZu(spiel, O.raum(spiel))));
      const f = el("form", "codezeile"), i = el("input", "feld"), b = el("button", "knopf", "Beitreten");
      i.maxLength = s.c; i.placeholder = "Code"; i.setAttribute("aria-label", "Code mit " + s.c + " Zeichen"); i.autocomplete = "off"; i.autocapitalize = "characters"; i.spellcheck = false;
      b.type = "submit";
      f.append(i, b);
      f.onsubmit = (e) => {
        e.preventDefault();
        const c = i.value.trim().toUpperCase();
        if (!new RegExp("^[A-Z]{" + s.c + "}$").test(c)) { fehler.textContent = "Der Code hat " + s.c + " Buchstaben."; fehler.scrollIntoView({ block: "nearest" }); return; }
        geheZu(spiel, c, true);
      };
      teile.push(st, el("h3", "", "Du hast einen Code?"), f);
    } else teile.push(st);
    blatt(...teile);
    fenster.aktualisiereSuche = () => {
      if (fenster.open && angebote.isConnected) passende(spiel,angebote,fehler);
    };
    O.auffrischen();
  }
  for (const b of document.querySelectorAll("[data-online]")) b.onclick = () => {
    const id = b.closest("[data-spiel]").dataset.spiel;
    zusammen(id === "flug" && document.documentElement.dataset.gruppe === "duell" ? "orbital" : id);
  };

  /* ---------- Weiterspielen ---------- */
  function merken(href, name) { try { localStorage.setItem("aban_last_game", JSON.stringify({ href, name })); } catch {} }
  try {
    const l = JSON.parse(localStorage.getItem("aban_last_game") || "null");
    if (l?.name && /^\/[a-z][a-z0-9/-]*(\.html)?$/.test(l.href)) {
      $("contName").textContent = l.name;
      $("contLink").href = l.href;
      $("contBar").hidden = false;
    }
  } catch {}
  document.addEventListener("click", (e) => {
    const a = e.target.closest?.(".library a[href]"), s = a?.closest(".spiel");
    if (s) merken(a.getAttribute("href"), s.querySelector("h2").textContent);
  }, true);

  /* ---------- Auswahl der Karten ---------- */
  const filter = [...document.querySelectorAll(".auswahl a")];
  const modusMenue = document.createElement("select");
  modusMenue.id = "spielart";
  modusMenue.setAttribute("aria-label", "Spielmodus");
  for (const a of filter) modusMenue.add(new Option(a.textContent, a.dataset.g));
  $("finden").after(modusMenue);
  filter[0].parentElement.hidden = true;
  modusMenue.onchange = () => filter[modusMenue.selectedIndex].click();
  function gruppe() {
    const q = new URLSearchParams(location.search), g = q.get("spieler") === "4" ? "vier" : /^(online|allein|koop|duell)$/.test(q.get("spiele")) ? q.get("spiele") : "";
    modusMenue.value = g;
    document.documentElement.dataset.gruppe = g;
    suchen();
    for (const a of filter) a.dataset.g === g ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current");
  }
  for (const a of filter) a.onclick = (e) => {
    if (e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    history.replaceState(history.state, "", a.getAttribute("href") + location.hash);
    gruppe();
  };
  addEventListener("popstate", gruppe);
  gruppe();

  /* ---------- Rekorde ---------- */
  for (const r of document.querySelectorAll(".rec")) {
    const v = window.AbanArcade?.readBest(r.dataset.best, r.dataset.json);
    if (!v) continue;
    r.textContent = (r.dataset.prefix || "Rekord: ") + v + (r.dataset.suffix || "");
    r.classList.add("on");
  }

  /* ---------- Start ---------- */
  // Ohne Profilauswahl starten. Ein bisher nur lokal verwendeter Name bleibt privat.
  if (!D.liste.length) {
    const bild = crypto.getRandomValues(new Uint8Array(1))[0] % 24;
    const gast = {id:nummer(), name:sauber(O.spielname) || spielname(Math.floor(bild / 6)),
      bild:O.sichtbar ? O.spielbild : bild, sterne:[], online:true};
    D = {aktiv:gast.id, liste:[gast]};
    if (!sichern()) D = {aktiv:"",liste:[]};
  }
  const p = ich();
  if (!p) anmeldung();
  else {
    document.documentElement.classList.remove("anmelden");
    if (O.sichtbar) {
      p.name = sauber(O.spielname);
      p.bild = O.spielbild;
      p.online = true;
      sichern();
    }
    if (!window.AbanArcade?.profile().name) window.AbanArcade?.setName(p.name);
    if (p.online && !O.sichtbar) online_an();
    else male();
  }
  if (new URLSearchParams(location.search).get("einladen") === "minigolf") {
    const oeffne = () => zusammen("minigolf");
    if (an.open) an.addEventListener("close", oeffne, {once:true});
    else oeffne();
  }
})();
