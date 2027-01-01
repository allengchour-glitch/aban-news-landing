/* Nexus-Wacht · Kampagne: Start. Baut die Teile zusammen, wendet die Einstellungen an, treibt das Bild an und verteilt die Bedienung. */
(function (root) {
  "use strict";
  var d = document, L = root.WachtEinsaetze;
  function finde(id) { return d.getElementById(id); } function fragen() { var q = {}; (root.location.search || "").slice(1).split("&").forEach(function (x) { var p = x.split("="); if (p[0]) q[p[0]] = decodeURIComponent((p[1] || "").replace(/\+/g, " ")); }); return q; }
  function start() {
    var N = root.NexusWacht = { flaeche: finde("flaeche"), menueEl: finde("menue"), breit: root.innerWidth, hoch: root.innerHeight, frage: fragen() }, warte = finde("warte"), speicher = null, G;
    try { speicher = root.localStorage; speicher.getItem("x"); } catch (e) { speicher = { d: {}, getItem: function (k) { return this.d[k] || null; }, setItem: function (k, v) { this.d[k] = v; } }; N.fluechtig = true; }
    var mm = function (q) { return root.matchMedia && root.matchMedia(q).matches; }, handy = mm("(pointer:coarse)") || Math.min(root.screen.width, root.screen.height) < 620, wenig = mm("(prefers-reduced-motion:reduce)");
    N.P = root.WachtProfil.Profil(speicher); N.P.lade(); var g = N.P.G.einst, opt = { handy: handy, stufe: g.stufe < 0 ? undefined : g.stufe, fest: g.stufe >= 0, ruhig: false }; if (N.frage.stufe !== undefined) { opt.stufe = +N.frage.stufe; opt.fest = true; }
    try { N.B = root.WachtBuehne(root.THREE, finde("bild"), opt); } catch (e) { warte.innerHTML = '<div class="kein3d"><h1>Kein 3D in diesem Browser</h1><p>Nexus-Wacht braucht WebGL. Schalte die Grafikbeschleunigung ein oder nimm einen anderen Browser.</p><p><a href="/neon-survivor.html">Zum Klassiker</a></p></div>'; if (root.console) root.console.warn("Nexus-Wacht", e); return; }
    var B = N.B, K = root.WachtKlang; N.T = root.WachtTon ? root.WachtTon(N) : null; var I = N.I = root.WachtEingabe({ flaeche: N.flaeche, tat: tat, boden: function (x, y) { return N.B.amBoden(x, y); } }); N.A = root.WachtAnzeige({ el: N.flaeche, B: B, I: I, pause: function () { G.pause(); }, tat: function (n, a) { G.tat(n, a); }, ton: function (n) { if (N.T) N.T.menue(n); }, alt: function (l) { var p = N.P.aktiv(); return p && p.lv[l.id] ? p.lv[l.id].s : 0; } });
    N.menue = root.WachtMenue(N); [root.WachtFilme, root.WachtNetz].forEach(function (f) { if (f) f(N); }); G = N.spiel = root.WachtSpiel(N);

    N.heute = function () { var t = new Date(); return t.getFullYear() + "-" + ("0" + (t.getMonth() + 1)).slice(-2) + "-" + ("0" + t.getDate()).slice(-2); };
    N.zurKarte = function (blatt) { N.menue.schauWeg(); N.menue.stapelLeer(); N.menue.zeige("titel", {}, { still: 1 }); N.menue.zeige(typeof blatt === "string" ? blatt : "karte", G.lauf && L.nach[G.lauf.id] ? { id: G.lauf.id } : {}, { still: 1 }); };
    N.fahre = function (l, o) { N.menue.schauWeg(); if (N.filmVor && N.filmVor(l, o)) return; G.starte(l, o); };
    /* nach dem Ergebnis: im selben Gebiet gleich weiter, sonst zuerst über die Karte */
    N.weiter = function (l, n) { if (n.welt === l.welt) N.fahre(n); else if (!(N.gebietsfilm && N.gebietsfilm(l.welt, n.welt))) G.raus(function () { G.lauf = n; N.zurKarte(); }); };
    N.einsatz = function (id, tag) { return id === "tag" ? L.tag(tag || N.heute()) : /^endlos/.test(id) ? L.endlos(+id.slice(6)) : L.nach[id]; };
    N.haltname = function (l, s) { return l.art === "chef" ? "Phase " + (s.zahl + 1) + " von 3" : l.art === "geleit" ? Math.round(s.zahl * 25) + " % des Wegs" : l.art === "zellen" ? s.geholt + " Zellen geholt" : l.art === "nester" ? s.geholt + (s.geholt === 1 ? " Nest zerstört" : " Nester zerstört") : "ab Welle " + (s.welle + 1); };
    N.tipp = function (l, e) { if (l.art === "chef") return L.CHEFTIPP[l.welt]; if (!e.gebaut) return "Bau Türme! Lauf zu einem Bauplatz mit dem gelben Kreuz."; if (e.hoch < 2) return "Bau deine Türme aus. Ein Turm auf Stufe 3 ist so stark wie drei neue."; if (e.um > 2) return "Weich öfter aus: Beim Rollen trifft dich nichts."; if (l.art === "geleit") return "Bleib nah beim Wagen, aber räum den Weg vor ihm frei."; if (l.art === "zellen") return "Räum erst auf, dann hol die Zelle: Mit ihr läufst du langsamer."; return "Hol dir in der Werkstatt Verbesserungen, oder stell die Gegner auf leicht."; };
    N.wende = function () { var g = N.P.G.einst; if (K) K.lauter({ musik: g.musik, effekte: g.effekte, stimmen: g.stimmen }); I.links = !!g.links; I.stumm = !g.beben; I.zeige(); opt.ruhig = !g.beben || !!g.ruhig || wenig; d.body.classList.toggle("ruhig", !!g.ruhig || !!wenig); if (N.frage.stufe === undefined && N.stufe !== g.stufe) { var vor = N.stufe; N.stufe = g.stufe; opt.fest = g.stufe >= 0; if (vor !== undefined) B.setzeStufe(g.stufe < 0 ? (handy ? 1 : 2) : g.stufe); } };
    function tat(n, a) {
      if (!G) return false; switch (n) { case "geraet": d.body.dataset.geraet = a; return true; case "pause": if (N.menue.offen === "pause") G.weiter(); else G.pause(); return true; case "ueberspringen": case "weiter": if (N.F && N.F.an) { if (n === "weiter") N.F.weiter(); else N.F.ende(); } else G.weiterfilm(); return true; case "zurueck": return N.menue.zurueck(); case "nav": return N.menue.nav(a); case "zentrieren": G.tat("zentrieren"); return true; } return false;
    }
    N.flaeche.addEventListener("pointerdown", function (e) { if (I.modus === "film" && !(N.F && N.F.an) && !e.target.closest("button")) G.weiterfilm(); });
    var neu = true; function groesse() { N.breit = root.innerWidth; N.hoch = root.innerHeight; B.groesse(N.breit, N.hoch); d.body.classList.toggle("hochkant", N.breit < N.hoch); neu = true; }
    root.addEventListener("resize", groesse); root.addEventListener("orientationchange", function () { setTimeout(groesse, 250); }); groesse(); if (K) ["pointerdown", "keydown", "touchend"].forEach(function (n) { root.addEventListener(n, function () { K.wecken(); }, { passive: true, capture: true }); });
    d.addEventListener("dblclick", function (e) { e.preventDefault(); }); d.addEventListener("gesturestart", function (e) { e.preventDefault(); }); d.addEventListener("visibilitychange", function () { if (d.hidden) { I.leeren(); if (G.lage === "spiel") G.pause(); } });
    /* ---------- Bildschleife ---------- */
    function takt(dt) { I.tick(); if (N.netz) N.netz.tick(dt); if (N.F && N.F.an) { N.F.tick(dt); return true; } return G.bild(dt) || N.menue.bild(dt); }
    N.vor = function (s, f) { for (var i = 0; i < s * 60; i++) { takt(1 / 60); if (f && f()) break; } neu = true; return i / 60; };
    var vor = 0, erst = 0, raumBild = 0, raumSzene, langsamBis = 0;
    function bild(t) {
      root.requestAnimationFrame(bild);
      var ms = t - vor; vor = t;
      if (d.hidden || N.steht && !neu) return;
      var dt = Math.min(0.1, Math.max(0.001, ms / 1000)), an = N.steht ? false : takt(dt);
      if ((!an && !neu) || !B.scene) return;
      // Eingaben und Netz laufen auch dann weiter, wenn der Hintergrund kurz stillsteht.
      if (N.menue.offen === "raum") {
        if (ms > 90) langsamBis = t + 2500;
        var pause = B.soft ? 1200 : t < langsamBis ? 100 : 0;
        if (!neu && erst >= 3 && raumSzene === B.scene && t - raumBild < pause) return;
        raumBild = t; raumSzene = B.scene;
      } else raumSzene = null;
      B.male(); neu = false;
      if (an) B.guete(ms);
      if (erst < 3 && ++erst === 3) { warte.classList.add("fertig"); setTimeout(function () { warte.remove(); }, 600); }
    }
    N.wende(); d.body.dataset.geraet = I.geraet; N.menue.zeige("titel", {}, { still: 1 }); if (N.nachOeffnen) N.nachOeffnen(); root.requestAnimationFrame(function (t) { vor = t; bild(t); });
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", start); else start();
})(window);
