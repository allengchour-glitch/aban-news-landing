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
  const sichern = () => { try { localStorage.setItem(KEY, JSON.stringify(D)); window.Freundesraum?.karte(); return true; } catch { return false; } };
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
    if(D.aktiv && D.aktiv!==p.id && O.sichtbar)await O.abmelden();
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
    schnippkick:"chips fußball schnippen aufziehen",tischkicker:"wm weltmeisterschaft schnippkick käfigkick kaefigkick aufziehen fussball fußball kicker tischfussball sport", kaefigkick:"fussball fußball straße sport käfig bolzplatz", cityempire:"stadt city empire immobilien handel brettspiel würfel", kritzelblitz:"malen kritzel zeichnen raten party", versteck:"verstecken prop hunt party 3d versteck dich", minigolf:"minigolf golf sport physik",
    rallye:"kart racing auto rennen coast rush", jump:"jump and run platformer hüpfen",
    kaltfront:"ego shooter fps schießen schiessen action",
    wacht:"tower defense strategie", tempel:"puzzle rätsel plattform", rift:"kampf fighting",
    lebenspfad:"brettspiel würfel", minis:"minispiele duell", flug:"neon flug fliegen shooter",
    survivor:"action survival shooter", traumhaus:"bauen simulation",
    menschheit:"aufbau stadtbau strategie simulation geschichte steinzeit mittelalter gegenwart"
  };
  const modus = {
    schnippkick:"Duell", tischkicker:"Duell", kaefigkick:"Duell", cityempire:"Duell", kritzelblitz:"Koop", versteck:"Duell", minigolf:"Duell",
    menschheit:"Koop", kaltfront:"Koop · Duell", wacht:"Koop", rallye:"Koop · Duell", jump:"Koop",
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
  const fussText = {"tischkicker": "Verschiebe die Stangen und wische zum Schuss nach oben.", "kaefigkick": "Sprinte zum Ball und schieß über die Bande ins Tor.", "schnippkick": "Zieh deine Chips auf und hol die WM allein oder zu zweit."};
  const fussKarte=document.querySelector('.fusswahl')?.closest('.spiel');
  function fussball(key){
    const k=fussKarte;
    try{localStorage.setItem('abanFussball',JSON.stringify(key))}catch{}
    k.dataset.spiel=key;
    for(const b of k.querySelectorAll('[data-fuss]'))b.setAttribute('aria-pressed',String(b.dataset.fuss===key));
    k.querySelector('.text p:not(.wer)').textContent=fussText[key];
    k.querySelector('img').src='/assets/platz/'+key+'.webp';
    for(const a of k.querySelectorAll('a[href]'))a.href='/'+key+'.html';
    k.querySelector('[data-game-name]').dataset.gameName=O.SPIELE[key].n;
    k.querySelector('.mehrOnline')?.setAttribute('aria-label',O.SPIELE[key].n+' · Freunde einladen und weitere Optionen');
    male();
  }
  for(const b of document.querySelectorAll('[data-fuss]'))b.onclick=()=>fussball(b.dataset.fuss);
  const karten = [...document.querySelectorAll(".spiel")].map(k => {
    const id = k.dataset.spiel || k.querySelector(".bild").pathname;
    const name = k.querySelector("h2").textContent;
    const art = modus[id] || "";
    k.dataset.modus = art.toLowerCase();
    const wer = k.querySelector(".wer");
    if (wer && art && !["versteck","tischkicker"].includes(id)) wer.textContent = art + " · " + (k.hasAttribute("data-vier") ? "2–4 Spieler" : "2 Spieler");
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
      const vorher = [...new Set(p.sterne.map(key => id==="tischkicker" && Object.hasOwn(fussText,key) ? id : ["wort","bruecke"].includes(id) && key === O.SPIELE[id].p ? id : key))];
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
      const an = sterne.includes(id) || id==="tischkicker" && sterne.some(key=>Object.hasOwn(fussText,key)) || (["wort","bruecke"].includes(id) && sterne.includes(O.SPIELE[id].p));
      stern.setAttribute("aria-pressed",String(an));
      const g = document.documentElement.dataset.gruppe;
      k.hidden = ((g === "koop" || g === "duell") && !k.dataset.modus.includes(g)) || (nurSterne && !an) || !passt(text,frage);
      if (!k.hidden && getComputedStyle(k).display !== "none") n++;
    }
    $("lieblinge").setAttribute("aria-pressed",String(nurSterne));
    $("lieblinge").firstElementChild.textContent = sterne.length;
    if(frage&&fussKarte){
      const k=["wm","weltmeisterschaft"].includes(normal(frage))?"schnippkick":Object.keys(fussText).find(k=>normal(O.SPIELE[k].n).startsWith(normal(frage))||k.startsWith(normal(frage)));
      if(k&&k!==fussKarte.dataset.spiel)fussball(k);
    }
    $("treffer").hidden = !nurSterne && !frage && !document.documentElement.dataset.gruppe;
    $("treffer").firstElementChild.textContent = n ? n + (n === 1 ? " Spiel" : " Spiele") :
      nurSterne && !sterne.length ? "Tippe auf den Stern am Spiel, um es zu merken." : "Kein Treffer. Probiere ein anderes Stichwort.";
  }
  $("finden").oninput = suchen;
  $("lieblinge").onclick = () => { nurSterne = !nurSterne; suchen(); };
  $("reset").onclick = () => { nurSterne = false; $("finden").value = ""; filter[0].click(); $("finden").focus(); };

  // Ein öffentlicher Platz bleibt offen, solange diese Spieleseite aktiv ist.
  let platz = null, schreibt = false, wechselt = false;
  const aktuell = q => q?.suche?.bis > Date.now() && O.SPIELE[q.suche.spiel];
  $("personen").oninput = male;
  let gruppenOnline=[];
  addEventListener("arcade-gruppen",e=>{gruppenOnline=e.detail;male()});
  async function gruppenstart(spiel,taste){
    if(wechselt||schreibt)return;
    if(!spiel)return gruppenwahl();
    if(spiel==="minis")return gruppenwahl(minis[0][0]);
    wechselt=true;
    const vorher=taste.textContent;
    taste.dataset.vorher=vorher;
    taste.disabled=true;
    taste.textContent="Suche läuft …";
    try{
      const {raeume,passend,beitreten}=await import("/js/versteck/oeffentlich.mjs?v=99fc16a6c057");
      const offen=passend(await raeume(),spiel);
      if(offen)return beitreten(offen.id);
      sessionStorage.setItem("arcadeGruppenstart",spiel);
      location.assign("/versteck#gruppe="+spiel);
    }catch{
      wechselt=false;
      taste.disabled=false;
      taste.textContent=vorher;
      blatt(el("h2","","Suche unterbrochen"),el("p","","Die öffentlichen Räume sind gerade nicht erreichbar."),
        knopf("Erneut suchen",e=>gruppenstart(spiel,e.currentTarget),"knopf gelb gross"),
        knopf("Zu zweit suchen",()=>schalten(spiel)));
    }
  }
  $("sofort").onclick=async e=>{
    if(wechselt||schreibt)return;
    const b=e.currentTarget;
    b.disabled=true;b.textContent="Suche …";
    try{
      const {raeume,beitreten}=await import("/js/versteck/oeffentlich.mjs?v=99fc16a6c057");
      const rang={wartet:0,platz:1,ende:2,verstecken:3};
      const gruppen=(await raeume()).filter(g=>g.namen.length<12&&O.SPIELE[g.spiel]&&g.spiel!=="minis")
        .sort((a,b)=>(rang[a.phase]??4)-(rang[b.phase]??4)||b.namen.length-a.namen.length);
      const frei=!O.gestoert&&O.leute?.find(p=>!p.self&&!p.inaktiv&&p.lobby==="frei");
      if(frei&&(!gruppen.length||!(gruppen[0].phase in rang)))return await direkt(frei,b);
      if(gruppen.length)return beitreten(gruppen[0].id);
      // Gleicher Tagesfavorit, damit gleichzeitig Suchende zusammenfinden.
      const pool=["pong","kritzelblitz","minigolf","vier-gewinnt","racer","versteck"].filter(k=>O.SPIELE[k]);
      await gruppenstart(pool[Math.floor(Date.now()/86400000)%pool.length],b);
    }catch{hinweis("Suche gerade nicht erreichbar. Bitte erneut versuchen.")}
    finally{b.disabled=false;b.textContent="⚡ Sofort spielen";delete b.dataset.vorher}
  };
  function kreise(){
    const gruppen=window.ArcadeGruppen,inhalt=el("div","stapel"),fehler=el("p","fehler");
    const link=(name,hash,stil="blau")=>{
      const a=el("a","knopf "+stil,name);a.href="/versteck#"+hash;return a;
    };
    for(const g of gruppen.liste()){
      const zeile=el("div","aktionen");
      const weg=knopf("×",()=>{
        if(!confirm("Gruppe auf diesem Gerät vergessen?"))return;
        if(gruppen.vergessen(g.code))kreise();else fehler.textContent="Speicher nicht verfügbar.";
      });
      weg.setAttribute("aria-label",g.name+" vergessen");
      zeile.append(knopf(g.name+" · "+(g.host?"Öffnen":"Beitreten"),()=>{
        if(!gruppen.oeffnen(g))fehler.textContent="Gruppe nicht mehr gespeichert.";
      },"knopf gelb"),weg);
      inhalt.append(zeile);
    }
    inhalt.append(link("Private Gruppe erstellen","kreis","gelb"),link("Party mit Abstimmung","party"),link("🏆 Turnier · 3 Runden","pokal"));
    try{
      const pokale=JSON.parse(localStorage.getItem("arcadePokale1."+(ich()?.id||"gast")))||[];
      if(pokale.length){
        inhalt.append(el("h3","","Letzte Turniere"));
        for(const q of pokale.slice(0,3))inhalt.append(el("p","",new Date(q.um).toLocaleDateString("de-DE")+" · Platz "+q.platz+" · "+q.punkte+" Punkte"));
      }
    }catch{}
    blatt(el("h2","","Freundesgruppen"),inhalt,fehler,el("p","","2–12 Personen · Auf diesem Gerät gespeichert. Die Spielleitung öffnet die Gruppe zuerst."));
  }
  $("kreise").onclick=kreise;
  function gruppenwahl(wahl=""){
    const feld=el("select","feld");
    feld.id="suchspiel";
    feld.setAttribute("aria-label","Spiel auswählen");

    for(const [key,s] of Object.entries(O.SPIELE).sort((a,b)=>a[1].n.localeCompare(b[1].n,"de"))){
      if(key!=="minis")feld.add(new Option(s.n,key));
    }
    const offen=gruppenOnline.find(g=>g.namen.length<12 && Object.keys(O.SPIELE).includes(g.spiel) && g.spiel!=="minis");
    feld.value=wahl || offen?.spiel || "kritzelblitz";
    const los=knopf("Jetzt suchen",e=>gruppenstart(feld.value,e.currentTarget),"knopf gelb gross");
    los.id="jetztSuchen";
    const info=el("p","suchStand"),liste=el("ul","spielerreihe"),gruppe=el("div","suchGruppe");
    liste.id="direktOnline";
    liste.setAttribute("aria-label","Mitspieler online");
    info.setAttribute("role","status");
    function aktualisieren(){
      if(!fenster.open||!liste.isConnected)return;
      const leute=O.gestoert?[]:(O.leute||[]).filter(q=>!q.self&&!q.inaktiv);
      const text=O.gestoert?"Liste nicht erreichbar":!O.leute?"Lade Mitspieler …":
        leute.length?leute.length+" Mitspieler online":"Keine weiteren Spieler online";
      if(info.textContent!==text)info.textContent=text;
      spielerListe(liste,leute,feld.value);
      const raum=gruppenOnline.find(g=>g.spiel===feld.value&&g.namen.length<12);
      gruppe.textContent=raum?"Offene Gruppe · "+raum.namen.join(", "):"";
      if(!los.disabled)los.textContent=raum?"Gruppe beitreten":"Jetzt suchen";
    }
    blatt(el("h2","","Öffentlich spielen"),feld,info,liste,gruppe,los,
      el("p","suchHinweis","Beim Spielen ist dein Spielname sichtbar."));
    fenster.aktualisiereSuche=feld.onchange=aktualisieren;
    aktualisieren();
    O.auffrischen();
  }
  // Pro Paar startet nur ein Gerät die Verbindung, auch bei gleichzeitigem Tippen.
  function abgleichen(){
    if (platz===null || schreibt || wechselt || document.hidden || !O.sichtbar || O.gestoert) return;
    const paare=(O.leute||[]).filter(q=>q.auto && q.lobby==="frei" && q.spiel===platz)
      .sort((a,b)=>a.id.localeCompare(b.id,"en"));
    const i=paare.findIndex(q=>q.self);
    if(i>=1 && i%2===1) direkt(paare[i-1],$("posten"));
  }
  addEventListener("arcade-leute",abgleichen);
  $("posten").onclick = () => platz===null?gruppenwahl():schalten(null);
  function hinweis(text) { $("meldung").textContent = text; }
  async function schalten(spiel) {
    if (schreibt || wechselt) return;
    schreibt = true;
    $("posten").disabled = true;
    if (fenster.open) zu();
    $("online").scrollIntoView({block:"nearest"});
    hinweis(spiel === null ? "Suche wird beendet …" : "Suche läuft an …");
    try {
      if (!O.sichtbar && !await online_an()) throw Error();
      await O.oeffentlich(spiel);
      platz = spiel;
      hinweis(platz === null ? "" : (O.SPIELE[platz]?.n || "Spiel gemeinsam wählen") + " · Suche läuft. Lass diese Seite offen.");
      male();
    } catch {
      hinweis("Suche konnte nicht geändert werden. Bitte erneut versuchen.");
    } finally {
      schreibt = false;
      $("posten").disabled = false;
      eingang();
      abgleichen();
    }
  }
  async function eingang() {
    if (wechselt || schreibt || document.hidden || !O.sichtbar) return;
    const b = O.post().find(b => b.spiel === "offen" && b.art === "einladung" && /^[0-9a-f]{20}$/.test(b.raum));
    if (!b) return;
    // Ein Klick auf eine bereits geschlossene Lobby darf später niemanden verbinden.
    if (platz === null) { await O.antworte(b.id,"nein"); return; }
    wechselt = true;
    hinweis("Verbinde mit " + b.name + " …");
    if (!await O.antworte(b.id,"ja")) {
      wechselt = false;
      hinweis("Verbindung fehlgeschlagen. Dein Platz bleibt frei.");
    }
  }
  addEventListener("arcade-post",eingang);
  document.addEventListener("visibilitychange",eingang);
  addEventListener("pageshow",e=>{
    if(e.persisted){ for(const b of document.querySelectorAll("[data-vorher]")){b.textContent=b.dataset.vorher;b.disabled=false;delete b.dataset.vorher} wechselt=false; $("leute").stand=null; hinweis(""); male(); eingang(); }
  });
  async function direkt(q, taste) {
    if (wechselt || schreibt) return;
    const jetzt = O.leute?.find(a=>a.id===q.id && !a.self);
    if (!jetzt || jetzt.lobby !== q.lobby || jetzt.spiel !== q.spiel || jetzt.lobby === "voll") {
      hinweis("Dieser Platz hat sich geändert. Bitte erneut wählen.");
      O.auffrischen();
      return;
    }
    wechselt = true;
    taste.disabled = true;
    hinweis("Verbinde mit " + q.name + " …");
    try {
      if (!O.sichtbar && !await online_an()) throw Error();
      if (!await O.anfragen(jetzt,jetzt.lobby === "frei")) throw Error();
    } catch {
      wechselt = false;
      taste.disabled = false;
      hinweis("Verbindung fehlgeschlagen. Bitte erneut versuchen.");
      O.auffrischen();
    }
  }

  /* ---------- Kopf und Liste ---------- */
  function status(q) {
    if(q.inaktiv)return "Zuletzt aktiv";
    if (q.lobby) return q.lobby === "frei" ? O.SPIELE[q.spiel]?.n || "Platz frei" : "Besetzt";
    return aktuell(q) ? "Sucht · " + O.SPIELE[q.suche.spiel].n : O.SPIELE[q.spiel]?.n || "Online";
  }
  function profilkopf(q, info) {
    const kopf = el("div","person meinprofil"), text = el("div");
    text.append(el("h2","",q.name),el("p","",info));
    kopf.append(O.gesicht(q.bild),text);
    return kopf;
  }
  // Spielnamen sind lokal gemerkte Favoriten, keine verifizierten Konten.
  function treff(){
    const key="insel3d."+(ich()?.id||"gast");
    let profil={};
    try{profil=JSON.parse(localStorage.getItem(key))||{}}catch{}
    const namen=profil.freunde||[],zuletzt=profil.zuletzt||[];
    const online=(O.leute||[]).filter(p=>!p.self);
    const zeilen=[el("h2","","Freunde"),knopf("Freundesgruppen",kreise,"knopf gelb")];
    const verwalten=el("a","knopf blau","Freunde hinzufügen und verwalten");
    verwalten.href="/spiele-duell#freunde";
    const duo=window.Freundesraum?.lesen();
    if(duo){
      const link=el("a","knopf gelb","Freundesraum · "+duo.name);
      link.href="/spiele-duell#duo";zeilen.push(link);
    }
    const favoriten=Array.isArray(profil.favoriten)?profil.favoriten:[];
    if(O.sichtbar)for(const f of [...(O.freunde||[])].sort((a,b)=>Number(favoriten.includes(b.id))-Number(favoriten.includes(a.id)))){
      const da=online.find(p=>p.id===f.id);
      const taste=knopf(f.name+" · "+(da?.lobby==="voll"?"Besetzt":da?"Einladen":"Offline einladen"),async()=>{
        taste.disabled=true;
        try{if(!await O.anfragen(f,false,true))throw Error()}
        catch{taste.disabled=false;taste.textContent=f.name+" · Erneut versuchen"}
      },"knopf gelb");
      taste.disabled=da?.lobby==="voll";
      const reihe=el("div","aktionen");
      const aktiv=favoriten.includes(f.id);
      const stern=knopf(aktiv?"★":"☆",()=>{
        profil.favoriten=aktiv?favoriten.filter(id=>id!==f.id):[f.id,...favoriten].slice(0,60);
        speichern();
      },"knopf");
      stern.setAttribute("aria-pressed",String(aktiv));
      stern.setAttribute("aria-label",f.name+" als Favorit");
      reihe.append(stern,taste);zeilen.push(reihe);
      if(da?.inaktiv)zeilen.push(el("small","","Zuletzt aktiv"));
      else if(da&&O.SPIELE[da.spiel]?.n)zeilen.push(el("small","","Spielt gerade · "+O.SPIELE[da.spiel].n));
    }
    zeilen.push(verwalten,el("h3","","Gemerkte Spielnamen"),el("small","","Nur auf diesem Gerät. Namen können mehrfach vorkommen."));
    const anfang=zeilen.length;
    const speichern=()=>{
      try{localStorage.setItem(key,JSON.stringify(profil))}catch{}
      treff();
    };
    for(const n of new Set([...namen,...zuletzt,...online.map(q=>q.name)])){
      const q=online.find(q=>q.name===n),raum=gruppenOnline.find(g=>g.namen.includes(n));
      const reihe=el("div","aktionen");
      const stern=knopf(namen.includes(n)?"★":"☆",()=>{
        profil.freunde=namen.includes(n)?namen.filter(m=>m!==n):[n,...namen].slice(0,60);
        speichern();
      },"knopf");
      stern.setAttribute("aria-label",n+" merken");
      const b=knopf(n+" · "+(q?"Online":raum?"In Gruppe":zuletzt.includes(n)?"Zuletzt gespielt":"Offline"),()=>{
        if(q)person(q);
        else if(raum){
          try{sessionStorage.setItem("versteckBeitritt",raum.id)}catch{}
          location.assign("/versteck#offen-"+raum.id);
        }
      },"knopf");
      b.disabled=!q&&!raum;
      reihe.append(stern,b);zeilen.push(reihe);
    }
    if(zeilen.length===anfang)zeilen.push(el("p","","Sobald jemand online ist, kannst du hier einen Stern vergeben."));
    zeilen.push(knopf("Online-Hinweise · "+(profil.hinweise?"An":"Aus"),()=>{
      profil.hinweise=!profil.hinweise;speichern();
    },"knopf"),knopf("Bitte nicht stören · "+(O.ruhe?"An":"Aus"),()=>{
      O.ruhe=!O.ruhe;treff();
    },"knopf"));
    const push=el("a","knopf blau","Einladungen aufs Handy");
    push.href=$("zurLobby").href;zeilen.push(el("p","","Ruhe pausiert Hinweise auf der Spieleseite. Handy-Mitteilungen stellst du separat ein."),push);
    for(const q of O.stumme())zeilen.push(knopf(q.name+" wieder zulassen",()=>{O.laut(q.id);treff()},"leise"));
    blatt(...zeilen);
  }
  let vorherige,letztesProfil;
  function hinweise(p,liste){
    let profil;
    try{profil=JSON.parse(localStorage.getItem("insel3d."+p.id))}catch{}
    const da=new Set([...liste.filter(q=>!q.self).map(q=>q.name),...gruppenOnline.flatMap(g=>g.namen)]);
    const namen=profil?.freunde||[];
    const an=namen.filter(n=>da.has(n)&&n!==p.name);
    $("freunde").textContent="★ Freunde"+(an.length?" · "+an.length+" online":"");
    if(letztesProfil===p.id&&vorherige&&profil?.hinweise&&!O.ruhe){
      const neu=an.filter(n=>!vorherige.has(n));
      if(neu.length)O.zettel({titel:neu.join(", ")+" online",text:"Auf der Spieleseite",knoepfe:[["Freunde",treff,1]]});
    }
    if(!O.gestoert&&O.leute){vorherige=da;letztesProfil=p.id}
  }
  $("freunde").onclick=treff;
  function spielerListe(ul, leute, spiel="") {
    const passt=q=>Number(!!spiel&&q.lobby!=="voll"&&(q.spiel===spiel||aktuell(q)&&q.suche.spiel===spiel));
    const sortiert = [...leute].sort((a,b) => passt(b)-passt(a) || Number(b.lobby==="frei")-Number(a.lobby==="frei") || Number(a.lobby==="voll")-Number(b.lobby==="voll") || a.name.localeCompare(b.name,"de")).slice(0,80);
    const stand = JSON.stringify(sortiert.map(q => [q.id,q.name,q.bild,q.lobby,status(q)]));
    if (ul.stand === stand) return;
    ul.stand = stand;
    ul.classList.add("spielerreihe");
    ul.replaceChildren(...sortiert.map(q => {
      const haupt = ul === $("leute") || ul.id==="direktOnline";
      const li = el("li",q.lobby === "frei" ? "frei" : "");
      const k = knopf("", () => {
        if(!haupt||q.lobby==="voll")return person(q);
        if(ul.id==="direktOnline")zu();
        return direkt(q,k);
      }, "");
      const text = el("span");
      text.append(el("b","",q.name),el("small","",status(q)));
      k.append(O.gesicht(q.bild),text,el("strong","",!haupt || q.lobby === "voll" ? "Profil" : q.lobby === "frei" ? "Beitreten" : "Anfragen"));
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
    hinweise(p,liste);
    const treffer = liste.filter(q => passt([q.name,O.SPIELE[q.spiel]?.n,O.SPIELE[q.suche?.spiel]?.n].join(" "),$("personen").value));
    const andere = treffer.filter(q => !q.self);
    if (!O.sichtbar && platz !== null) { platz = null; hinweis(""); }
    $("posten").textContent = platz === null ? "Spiel wählen" : "Suche stoppen";
    $("posten").setAttribute("aria-pressed",String(platz !== null));
    $("personen").hidden = !liste.some(q=>!q.self) && !$("personen").value;

    fenster.aktualisiereSuche?.();
    for (const {k} of karten) {
      const online = k.querySelector("[data-online]");
      if (!online) continue;
      const n = liste.filter(q => !q.self && q.lobby !== "voll" && (q.lobby === "frei"
        ? q.spiel && passtZu(k.dataset.spiel,q.spiel) : aktuell(q) && passtZu(k.dataset.spiel,q.suche.spiel))).length;

      const ziel=k.dataset.spiel==="flug" && document.documentElement.dataset.gruppe==="duell"?"orbital":k.dataset.spiel;
      const frei=gruppenOnline.some(g=>g.namen.length<12 && (g.spiel===ziel || ziel==="minis" && O.SPIELE[g.spiel]?.mini));
      online.textContent = frei ? "Beitreten" : n ? "Online · " + n + (n === 1 ? " sucht" : " suchen") :
        "Öffentlich";
    }
    const onlineZahl=liste.filter(q=>!q.self&&!q.inaktiv).length+Number(O.sichtbar);
    const imRaum=gruppenOnline.reduce((n,g)=>n+g.namen.length,0);
    // Die Raumliste kennt keine Profil-IDs. Beide Gruppen können sich überschneiden.
    $("zahl").textContent = O.gestoert ? "Liste offline" : !O.leute ? "Lobby" :
      imRaum&&!onlineZahl ? imRaum+(gruppenOnline.length===1?" im Raum":" in Räumen") : onlineZahl+" online";
    const offen=gruppenOnline.filter(g=>g.namen.length<12).length;
    $("oeffentlichInfo").textContent=(offen?offen+(offen===1?" offener Raum":" offene Räume")+" · ":"")+"Öffentlich mit deinem Spielnamen";
    $("leute").hidden = !andere.length;
    spielerListe($("leute"),andere);
    fenster.profilListe?.();
    $("leer").textContent = O.gestoert ? "Die Liste lädt gerade nicht. Ich versuche es weiter."
      : !O.leute ? "Lade Spieler …"
      : $("personen").value && !andere.length ? "Keine weiteren Treffer."
      : !andere.length && !gruppenOnline.length && platz===null ? "Noch niemand da." : "";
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
    st.append(aktionen,titel,liste,leer,knopf(platz === null ? "Öffentliche Lobby erstellen" : "Lobby schließen", () => $("posten").click()),mehr);
    aktionen.append(knopf("Freunde einladen",async()=>{
      if(anmeldungLaeuft)await anmeldungLaeuft.auftrag;
      location.assign("/spiele-duell#freunde");
    }));
    aktionen.append(knopf("Handy-Mitteilungen", () => { zu(); $("zurLobby").click(); }));
    if (window.AbanTeam) extras.append(knopf("Privaten Einladungslink teilen", () => { zu(); window.AbanTeam.einladen(); }));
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
      zu(); O.abmelden(); localStorage.removeItem("arcadeFreundProfil:"+p.id); localStorage.removeItem("duoPlatz1."+p.id); D.liste = D.liste.filter((q) => q.id !== p.id); D.aktiv = ""; sichern(); anmeldung();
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
  const bildVon = (spiel) => Object.hasOwn(fussText,spiel) ? "/assets/platz/"+spiel+".webp" : spiel === "orbital" ? bildVon("flug") : O.SPIELE[spiel]?.mini ? bildVon("minis") : document.querySelector(`.spiel[data-spiel="${spiel}"] img`)?.getAttribute("src");
  const mitTeam = (spiel) => window.AbanTeam?.verbunden && (O.SPIELE[spiel]?.t || ["tempel", "flug", "survivor", "lebenspfad", "jump", "rallye", "wacht", "kaltfront", "rift", "menschheit"].includes(spiel));

  $("stadtbild")?.addEventListener("stadt-spielen", e => {
    const leute=e.detail.ids.map(id=>O.leute?.find(a=>!a.self && a.stadt && "aban-city-"+a.stadt===id));
    if(O.sichtbar && leute.length && leute.every(Boolean))person(leute[0],{...e.detail,leute});
  });
  async function gruppeEinladen(spiel,leute,fehler){
    const art="gruppe"+spiel;
    if(unterwegs||!O.SPIELE[art]?.gruppe||leute.length>=O.SPIELE[art].max)return;
    unterwegs=true;
    const code=crypto.randomUUID().replaceAll("-","");
    try{
      const start={code,spiel,anzahl:leute.length+1};
      sessionStorage.setItem("stadtStart",JSON.stringify(start));
      fehler.textContent="Einladungen werden gesendet …";
      const resultate=await Promise.allSettled(leute.map(p=>O.sende(p.id,"einladung",art,code)));
      const fehlt=leute.filter((_,i)=>resultate[i].status==="rejected");
      if(fehlt.length===leute.length)throw Error();
      start.anzahl-=fehlt.length;
      start.fehlt=fehlt.map(p=>p.name);
      sessionStorage.setItem("stadtStart",JSON.stringify(start));
      merken(O.SPIELE[spiel].p,O.SPIELE[spiel].n);
      location.assign("/versteck#stadtStart");
    }catch{
      fehler.textContent="Einladung fehlgeschlagen. Bitte erneut versuchen.";
    }finally{unterwegs=false}
  }
  function person(q, ausStadt=false) {
    const gruppe=ausStadt && ausStadt.leute.length>1;
    const kopf = profilkopf(q,status(q)), g = el("div","kacheln spielwahl"), fehler = el("p","fehler"), st = el("div","stapel");
    fehler.setAttribute("role","alert");
    const senden = spiel => {
      const liste=[];
      for(const p of ausStadt.leute||[q]){
        const jetzt=O.leute?.find(a=>a.id===p.id&&!a.self);
        if(!jetzt || (ausStadt && (!O.sichtbar || !ausStadt.da("aban-city-"+p.stadt) || jetzt.stadt!==p.stadt || jetzt.lobby==="voll"))){
          fehler.textContent=p.name+" ist gerade nicht verfügbar.";return;
        }
        liste.push(jetzt);
      }
      if(gruppe)return gruppeEinladen(spiel,liste,fehler);
      einladen(spiel,liste,fehler);
    };
    if (!O.sichtbar) {
      st.append(knopf("Online gehen und einladen", async () => { if (await online_an()) person(q); }, "knopf gelb gross"));
      return blatt(kopf, st);
    }
    const gesucht = !ausStadt && aktuell(q) && q.suche.spiel;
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
    const spiele=Object.keys(O.SPIELE);
    if (ausStadt) {
      let zuletzt;
      try { zuletzt=JSON.parse(localStorage.getItem("aban_last_game"))?.href?.split(/[?#]/)[0]; } catch {}
      const rang=id=>O.SPIELE[id].p===zuletzt ? 0 : id==="versteck" ? 1 : 2;
      spiele.sort((a,b)=>rang(a)-rang(b));
    }
    for (const spiel of spiele) {
      if (spiel === gesucht || (!gruppe && O.SPIELE[spiel].mini)) continue;
      if(gruppe && !(O.SPIELE["gruppe"+spiel]?.max>ausStadt.leute.length))continue;
      const b = knopf("", () => senden(spiel), ""), i = el("img");
      b.dataset.titel = spiel;
      if (ausStadt) i.onerror=()=>i.remove();
      i.src = bildVon(spiel); i.alt = ""; i.loading = "lazy";
      b.append(i, el("span", "", gruppe ? O.SPIELE[spiel].n : spiel === "flug" ? "Aether Run · Koop" : spiel === "orbital" ? "Aether Run · Duell" : O.SPIELE[spiel].n + " · " + modus[spiel]));
      if(gruppe){
        const mini=O.SPIELE[spiel].mini;
        const vier=["traumhaus","jump","kaltfront","wacht","rallye","rift","lebenspfad"].includes(spiel);
        const art=mini?"Zwei Teams":vier?(ausStadt.leute.length>3?"Mehrere Tische":"Gemeinsam"):
          ["wort","bruecke","sprung","racer"].includes(spiel)?"Rangliste":spiel==="versteck"?"Gemeinsam":"Gruppenvariante";
        b.lastChild.append(el("small","gruppenart",art));
        if(mini)i.remove();
      }
      g.append(b);
    }
    filtern("");
    if (ausStadt) {
      const titel=el("h2","",gruppe?"Ihr seid "+(ausStadt.leute.length+1):"Mit "+q.name+" spielen");
      const mehr=knopf(gruppe?"Auswahl ändern":"+ Weitere auswählen",()=>{zu();ausStadt.mehr()},"knopf blau stadtMehr");
      const namen=el("p","",gruppe?"Du · "+ausStadt.leute.map(p=>p.name).join(" · "):"");
      const tipp=el("p","","Spiel antippen und einladen");
      if(gruppe){
        const suche=el("input","gruppensuche");
        suche.type="search";suche.placeholder="Spiel suchen";
        suche.setAttribute("aria-label",suche.placeholder);
        suche.oninput=()=>{
          for(const b of g.children)b.hidden=!b.textContent.toLowerCase().includes(suche.value.trim().toLowerCase());
        };
        return blatt(titel,namen,mehr,tipp,suche,fehler,g);
      }
      return blatt(titel,namen,mehr,tipp,fehler,g);
    }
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
    const offen = (O.leute || []).filter(q => !q.self && q.lobby !== "voll" && (
      q.lobby === "frei" ? q.spiel && passtZu(spiel,q.spiel) : aktuell(q) && passtZu(spiel,q.suche.spiel)));
    const stand = JSON.stringify([O.sichtbar,...offen.map(q => [q.id,q.name,q.bild,q.lobby,q.spiel,q.suche?.spiel,q.suche?.bis])]);
    if (feld.dataset.stand === stand) return;
    feld.dataset.stand = stand;
    feld.hidden = !offen.length;
    feld.replaceChildren();
    for (const q of offen.slice(0, 4)) {
      const b = knopf("", async () => {
        if (q.lobby === "frei") { zu(); return direkt(q,b); }
        const neu = O.leute?.find(v => v.id === q.id);
        if (!aktuell(neu) || neu.suche.spiel !== q.suche.spiel || neu.suche.bis !== q.suche.bis) {
          fehler.textContent = "Diese Suche ist beendet. Wähle eine andere Person.";
          passende(spiel,feld,fehler);
          return;
        }
        if (O.sichtbar || await online_an()) einladen(neu.suche.spiel,[neu],fehler);
      }, "angebot");
      const text = el("span");
      text.append(el("b","",q.name + " sucht"), el("small","",O.SPIELE[q.lobby === "frei" ? q.spiel : q.suche.spiel].n));
      b.append(O.gesicht(q.bild), text, el("strong","",q.lobby === "frei" ? "Beitreten" : O.sichtbar ? "Einladen" : "Online & einladen"));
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
    teile.push(knopf(platz===spiel?"Suche stoppen":"Öffentlich spielen",e=>platz===spiel?schalten(null):gruppenstart(spiel,e.currentTarget),"knopf gelb gross"));
    if(platz!==spiel) teile.push(el("p","","Dein Spielname ist sichtbar. Weitere Spieler können jederzeit in die Gruppe kommen."));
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
    if(platz!==spiel) st.append(knopf("Nur zu zweit suchen", () => schalten(spiel)));
    st.append(knopf("Link schicken", () => linkSchicken(spiel, fehler), andere.length && O.sichtbar ? "knopf" : "knopf gelb gross"));
    if (s.stadt) {
      st.append(knopf("Eigene Stadt öffnen", () => location.href = s.p));
      teile.push(st,el("p","","Eine bestehende Stadt teilst du im Spiel unter Freunde per Link oder QR-Code."));
    } else teile.push(st);
    blatt(...teile);
    fenster.aktualisiereSuche = () => {
      if (fenster.open && angebote.isConnected) passende(spiel,angebote,fehler);
    };
    O.auffrischen();
  }
  for (const b of document.querySelectorAll("[data-online]")) {
    const id=b.closest("[data-spiel]").dataset.spiel;
    const mehr=knopf("•••",()=>zusammen(id==="flug" && document.documentElement.dataset.gruppe==="duell"?"orbital":b.closest("[data-spiel]").dataset.spiel),"knopf mehrOnline");
    mehr.setAttribute("aria-label",O.SPIELE[id].n+" · Freunde einladen und weitere Optionen");
    b.after(mehr);
  }
  for (const b of document.querySelectorAll("[data-online]")) b.onclick = () => {
    const id = b.closest("[data-spiel]").dataset.spiel;
    const spiel=id === "flug" && document.documentElement.dataset.gruppe === "duell" ? "orbital" : id;
    if(id==="minis"){
      const spiel=gruppenOnline.find(g=>g.namen.length<12 && O.SPIELE[g.spiel]?.mini)?.spiel;
      return spiel?gruppenstart(spiel,b):gruppenwahl(minis[0][0]);
    }
    if(mitTeam(spiel))return zusammen(spiel);
    const frei=O.leute?.find(q=>!q.self && q.lobby==="frei" && q.spiel===spiel);
    if(frei && !gruppenOnline.some(g=>g.spiel===spiel && g.namen.length<12))return direkt(frei,b);
    gruppenstart(spiel,b);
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
    if (s) merken(a.getAttribute("href"), s===fussKarte ? O.SPIELE[s.dataset.spiel].n : s.querySelector("h2").textContent);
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
  let variante;
  try{variante=JSON.parse(localStorage.getItem('abanFussball'))}catch{}
  if(fussKarte&&Object.hasOwn(fussText,variante))fussball(variante);
  const wunsch = new URLSearchParams(location.search).get("einladen");
  const suche = new URLSearchParams(location.search).get("suche");
  if (Object.keys(O.SPIELE).includes(suche)) {
    if (an.open) an.addEventListener("close",()=>gruppenwahl(suche==="minis"?minis[0][0]:suche),{once:true});
    else gruppenwahl(suche==="minis"?minis[0][0]:suche);
  } else if (["minigolf","versteck","kritzelblitz","tischkicker","kaefigkick","schnippkick","cityempire"].includes(wunsch)) {
    const oeffne = () => zusammen(wunsch);
    if (an.open) an.addEventListener("close", oeffne, {once:true});
    else oeffne();
  }
})();
