/* Neon Jump · Kampagne: Start. Baut die Teile zusammen, wendet die Einstellungen an, treibt das Bild an und verteilt die Bedienung. */
(function (root) {
  "use strict";
  var d = document, S = root.JumpKlang;
  function finde(id) { return d.getElementById(id); }
  function fragen() { var q = {}; (root.location.search || "").slice(1).split("&").forEach(function (x) { var p = x.split("="); if (p[0]) q[p[0]] = decodeURIComponent((p[1] || "").replace(/\+/g, " ")); }); return q; }

  function start() {
    var N = root.NeonJump = { flaeche: finde("flaeche"), karteEl: finde("karte"), menueEl: finde("menue"), gruppe: null, breit: root.innerWidth, hoch: root.innerHeight, frage: fragen() }, warte = finde("warte"), speicher = null;
    try { speicher = root.localStorage; speicher.getItem("x"); } catch (e) { speicher = { d: {}, getItem: function (k) { return this.d[k] || null; }, setItem: function (k, v) { this.d[k] = v; }, removeItem: function (k) { delete this.d[k]; } }; N.fluechtig = true; }
    var handy = root.matchMedia && root.matchMedia("(pointer:coarse)").matches || Math.min(root.screen.width, root.screen.height) < 620, wenig = root.matchMedia && root.matchMedia("(prefers-reduced-motion:reduce)").matches;
    N.P = root.JumpProfil.Profil(speicher); N.P.lade(); var g = N.P.G.einst, opt = { handy: handy, stufe: g.stufe < 0 ? undefined : g.stufe, fest: g.stufe >= 0, ruhig: false };
    if (N.frage.stufe !== undefined) { opt.stufe = +N.frage.stufe; opt.fest = true; }
    try { N.B = root.JumpBuehne(root.THREE, finde("bild"), opt); } catch (e) { warte.innerHTML = '<div class="kein3d"><h1>Kein 3D in diesem Browser</h1><p>Neon Jump braucht WebGL. Schalte die Grafikbeschleunigung ein oder nimm einen anderen Browser.</p><p><a href="/neon-jump.html">Zum Klassiker</a></p></div>'; if (root.console) root.console.warn("Neon Jump", e); return; }
    var B = N.B, T = N.T = root.JumpTon(B); N.F = root.JumpFilm(B, { el: d.body, ton: T.film, musik: T.filmmusik, antrieb: S.antrieb, bossname: function () { return B.nr ? root.JumpLevel.WELT[B.nr - 1].boss : ""; } });
    var I = N.I = root.JumpEingabe({ flaeche: N.flaeche, tat: tat }); N.A = root.JumpAnzeige({ el: N.flaeche, B: B, pause: function () { N.spiel.pause(); }, ton: function (n, v) { S.spiel(n, { laut: v === undefined ? 0.7 : v }); } });
    N.menue = root.JumpMenue(N); [root.JumpMenue2, root.JumpBau, root.JumpRaum].forEach(function (f) { if (f) f(N); }); N.karte = root.JumpKarte(N); if (root.JumpNetz) N.netz = root.JumpNetz(N); var G = N.spiel = root.JumpSpiel(N);

    /* ---------- Einstellungen ---------- */
    N.wende = function () {
      var g = N.P.G.einst; S.lauter({ musik: g.musik, effekte: g.effekte, stimmen: g.stimmen }); I.links = !!g.links; I.zeige(); opt.ruhig = !g.beben || !!g.ruhig || wenig; d.body.classList.toggle("ruhig", !!g.ruhig || !!wenig);
      if (N.frage.stufe === undefined && N.stufe !== g.stufe) { var vor = N.stufe; N.stufe = g.stufe; opt.fest = g.stufe >= 0; if (vor !== undefined) B.setzeStufe(g.stufe < 0 ? (handy ? 1 : 2) : g.stufe); }
    };
    /* ---------- Bedienung verteilen ---------- */
    function tat(n, a, b) {
      if (!N.spiel) return false; switch (n) {
        case "geraet": d.body.dataset.geraet = a; I.zeige(); return true;
        case "pause": if (G.lage === "spiel" && !N.menue.offen) { G.pause(); return true; } if (N.menue.offen === "pause") { G.weiter(); return true; } return false;
        case "ueberspringen": if (N.F.an) N.F.ende(); return true;
        case "weiter": if (N.F.an) N.F.weiter(); return true;
        case "zurueck": if (N.menue.zurueck()) return true; if (N.karte.an) N.menue.zeige("titel"); return true;
        case "nav": return N.menue.offen ? N.menue.nav(a) : N.karte.an ? N.karte.nav(a) : false;
        default: return N.menue.tat(n, a, b);
      }
    }
    /* ---------- Grösse ---------- */
    var neu = true; function groesse() { N.breit = root.innerWidth; N.hoch = root.innerHeight; B.groesse(N.breit, N.hoch); d.body.classList.toggle("hochkant", N.breit < N.hoch); if (N.menue) N.menue.frei(); neu = true; }
    root.addEventListener("resize", groesse); root.addEventListener("orientationchange", function () { setTimeout(groesse, 250); }); groesse();
    ["pointerdown", "keydown", "touchend"].forEach(function (n) { root.addEventListener(n, function () { S.wecken(); }, { passive: true, capture: true }); });
    d.addEventListener("dblclick", function (e) { e.preventDefault(); }); d.addEventListener("gesturestart", function (e) { e.preventDefault(); });

    /* ---------- Bildschleife ---------- */
    function takt(dt) { I.tick(); if (N.netz) N.netz.tick(dt); var an = G.bild(dt); if (!an && N.karte.an && G.lage !== "laden") { B.tick(dt); an = true; } N.menue.tick(dt); return an; }
    /* für Tests: s Sekunden rechnen, ohne zu zeichnen */
    N.vor = function (s, f) { for (var i = 0; i < s * 60; i++) { takt(1 / 60); if (f && f()) break; } neu = true; return i / 60; };
    var vor = 0, erst = 0; function bild(t) {
      root.requestAnimationFrame(bild); var ms = t - vor; vor = t; if (d.hidden || N.steht && !neu) return; var dt = Math.min(0.12, Math.max(0.001, ms / 1000)), an = N.steht ? false : takt(dt);
      if (N.menue.deckt && erst >= 3) return; /* eine ganze Seite liegt davor: nichts zeichnen */
      if (an || neu) { B.male(); neu = false; if (an && G.lage !== "laden") B.guete(ms); if (erst < 3 && ++erst === 3) { warte.classList.add("fertig"); setTimeout(function () { warte.remove(); }, 600); } }
    }
    N.wende(); d.body.dataset.geraet = I.geraet; N.warteWeg = function () { erst = 3; warte.remove(); };
    var p = N.P.aktiv(), ort = p ? p.halt && p.halt.id || p.weit : "1-1"; N.karte.oeffne(ort, "titel"); N.menue.zeige("titel", null, { still: 1 }); if (N.nachOeffnen) N.nachOeffnen(); root.requestAnimationFrame(function (t) { vor = t; bild(t); });
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", start); else start();
})(window);
