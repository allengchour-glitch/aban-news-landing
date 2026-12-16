/* traumhaus-profil.js — Profile mit eigenem Speicherstand (User: "profil erstellen für neue spieler, mit speicherstand").
 *
 * WARUM SO. Das Spiel hat EINEN Spielstand (th_save1) und rund zwanzig weitere Fortschritts-Schluessel (Bestzeiten,
 * Serie, Album …), verteilt ueber den ganzen Quelltext. Statt jede Stelle umzubauen, wird beim Profilwechsel
 * UMGELAGERT: die Schluessel des aktiven Profils wandern nach "th_p:<id>:<schluessel>", die des Zielprofils zurueck an
 * ihren gewohnten Platz, dann laedt die Seite neu. Das Spiel selbst merkt davon nichts.
 *   - Das erste Profil ("Spieler 1") uebernimmt den vorhandenen Stand: niemand verliert etwas.
 *   - Geraete-Einstellungen (Grafik, Ton, Hinweise) gehoeren dem Geraet und bleiben fuer alle Profile gleich.
 *   - Alles liegt im Browser dieses Geraets (localStorage). Kein Konto, kein Server, kein Passwort:
 *     ein Profil trennt Spielstaende, es schuetzt sie nicht.
 * Die Logik (THProfil.*) nimmt den Speicher als Argument und laeuft so auch ohne Browser im Test.
 */
(function (root) {
  var KEY = "th_profile_v1", LAGER = "th_p:", MAX = 6, NAME_MAX = 14;
  /* gehoert dem Geraet, nicht dem Profil */
  var GERAET = { th_grafik: 1, th_fps: 1, th_radio: 1, th_spar: 1, th_wandHalb: 1, th_filmlook: 1, th_stickhint: 1, th_maptip: 1, th_kontextVerlust: 1 };

  function alleSchluessel(st) { var L = []; for (var i = 0; i < st.length; i++) { var k = st.key(i); if (k !== null) L.push(k); } return L; }
  function istProfilSchluessel(k) { return k.indexOf("th_") === 0 && k !== KEY && k.indexOf(LAGER) !== 0 && !GERAET[k]; }
  function sauber(name) { return String(name == null ? "" : name).replace(/[<>&"'`\\]/g, "").replace(/\s+/g, " ").trim().slice(0, NAME_MAX); }

  function lesen(st) {
    var P = null; try { P = JSON.parse(st.getItem(KEY) || "null"); } catch (e) { P = null; }
    if (!P || !Array.isArray(P.liste) || !P.liste.length) return null;
    P.liste = P.liste.filter(function (p) { return p && typeof p.id === "string" && /^p[0-9a-z]+$/.test(p.id); })
      .map(function (p) { return { id: p.id, name: sauber(p.name) || "Spieler", neu: +p.neu || 0 }; });
    if (!P.liste.length) return null;
    if (!P.liste.some(function (p) { return p.id === P.aktiv; })) P.aktiv = P.liste[0].id;
    return { aktiv: P.aktiv, liste: P.liste };
  }
  function schreiben(st, P) { st.setItem(KEY, JSON.stringify(P)); return P; }
  /* Liefert die Profile; legt beim ersten Aufruf "Spieler 1" an, dem der vorhandene Stand gehoert. */
  function laden(st, jetzt) {
    var P = lesen(st); if (P) return P;
    return schreiben(st, { aktiv: "p1", liste: [{ id: "p1", name: "Spieler 1", neu: jetzt || 0 }] });
  }
  function neueId(P) { for (var n = 1; n < 1000; n++) { var id = "p" + n; if (!P.liste.some(function (p) { return p.id === id; })) return id; } return "p" + Date.now().toString(36); }

  /* Umlagern. Jeder Schluessel wird erst kopiert, dann am alten Ort geloescht; scheitert ein Schritt (voller Speicher),
     wird alles bisher Verschobene zurueckgelegt und das aktive Profil bleibt, wie es war. */
  function wechseln(st, id) {
    var P = laden(st);
    if (!P.liste.some(function (p) { return p.id === id; })) return { ok: false, grund: "Profil gibt es nicht" };
    if (P.aktiv === id) return { ok: true, profile: P, gewechselt: false };
    var alt = P.aktiv, raus = [], rein = [];
    try {
      alleSchluessel(st).filter(istProfilSchluessel).forEach(function (k) {
        st.setItem(LAGER + alt + ":" + k, st.getItem(k)); st.removeItem(k); raus.push(k);
      });
      var pre = LAGER + id + ":";
      alleSchluessel(st).filter(function (k) { return k.indexOf(pre) === 0; }).forEach(function (k) {
        var ziel = k.slice(pre.length); st.setItem(ziel, st.getItem(k)); st.removeItem(k); rein.push(ziel);
      });
      P.aktiv = id; schreiben(st, P);
    } catch (e) {
      try {
        rein.forEach(function (k) { st.setItem(LAGER + id + ":" + k, st.getItem(k)); st.removeItem(k); });
        raus.forEach(function (k) { var l = LAGER + alt + ":" + k; st.setItem(k, st.getItem(l)); st.removeItem(l); });
      } catch (e2) { /* nichts mehr zu retten: der Stand liegt dann im Lager des alten Profils */ }
      return { ok: false, grund: "Speicher voll oder gesperrt" };
    }
    return { ok: true, profile: P, gewechselt: true };
  }
  /* Neues Profil anlegen und gleich dorthin wechseln: es beginnt ohne Spielstand. */
  function neu(st, name, jetzt) {
    var P = laden(st), n = sauber(name);
    if (!n) return { ok: false, grund: "Bitte einen Namen eingeben" };
    if (P.liste.length >= MAX) return { ok: false, grund: "Höchstens " + MAX + " Profile" };
    if (P.liste.some(function (p) { return p.name.toLowerCase() === n.toLowerCase(); })) return { ok: false, grund: "Diesen Namen gibt es schon" };
    var id = neueId(P); P.liste.push({ id: id, name: n, neu: jetzt || 0 }); schreiben(st, P);
    var w = wechseln(st, id);
    if (!w.ok) { P = laden(st); P.liste = P.liste.filter(function (p) { return p.id !== id; }); schreiben(st, P); return w; }
    return { ok: true, id: id, profile: w.profile };
  }
  function umbenennen(st, id, name) {
    var P = laden(st), n = sauber(name), p = P.liste.filter(function (q) { return q.id === id; })[0];
    if (!p) return { ok: false, grund: "Profil gibt es nicht" };
    if (!n) return { ok: false, grund: "Bitte einen Namen eingeben" };
    if (P.liste.some(function (q) { return q.id !== id && q.name.toLowerCase() === n.toLowerCase(); })) return { ok: false, grund: "Diesen Namen gibt es schon" };
    p.name = n; schreiben(st, P); return { ok: true, profile: P };
  }
  /* Loeschen entfernt das Profil UND seinen Spielstand. Das letzte Profil bleibt; wer das aktive loescht, landet im naechsten. */
  function loeschen(st, id) {
    var P = laden(st);
    if (!P.liste.some(function (p) { return p.id === id; })) return { ok: false, grund: "Profil gibt es nicht" };
    if (P.liste.length < 2) return { ok: false, grund: "Das letzte Profil bleibt" };
    if (P.aktiv === id) { var ziel = P.liste.filter(function (p) { return p.id !== id; })[0].id, w = wechseln(st, ziel); if (!w.ok) return w; P = w.profile; }
    var pre = LAGER + id + ":";
    alleSchluessel(st).filter(function (k) { return k.indexOf(pre) === 0; }).forEach(function (k) { st.removeItem(k); });
    P.liste = P.liste.filter(function (p) { return p.id !== id; }); schreiben(st, P);
    return { ok: true, profile: P };
  }
  /* Kurzangabe zum Spielstand eines Profils (fuer die Liste): Geld, Tag, zuletzt gespielt. */
  function stand(st, id) {
    var P = laden(st), roh = null;
    try { roh = st.getItem(P.aktiv === id ? "th_save1" : LAGER + id + ":th_save1"); } catch (e) { roh = null; }
    if (!roh) return null;
    try { var s = JSON.parse(roh); if (!s || typeof s !== "object") return null;
      return { geld: typeof s.geld === "number" ? Math.round(s.geld) : null, tag: typeof s.tag === "number" ? s.tag : null, zuletzt: +s.zt || 0 }; } catch (e) { return null; }
  }

  var api = { KEY: KEY, LAGER: LAGER, MAX: MAX, GERAET: GERAET, sauber: sauber, laden: laden, wechseln: wechseln, neu: neu, umbenennen: umbenennen, loeschen: loeschen, stand: stand, istProfilSchluessel: istProfilSchluessel };
  root.THProfil = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;

  /* ── Oberflaeche (nur im Browser, nur auf dem Startbildschirm) ─────────────────────────────── */
  if (typeof document === "undefined") return;
  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function speicher() { try { var s = root.localStorage; s.getItem(KEY); return s; } catch (e) { return null; } }
  function datum(ms) { if (!ms) return ""; try { return new Date(ms).toLocaleDateString("de-CH", { day: "2-digit", month: "2-digit", year: "numeric" }); } catch (e) { return ""; } }

  function zeichnen() {
    var st = speicher(), box = $("profilListe"), btn = $("profilBtn"); if (!box || !btn) return;
    if (!st) { btn.style.display = "none"; return; }
    var P = laden(st, Date.now()), aktiv = P.liste.filter(function (p) { return p.id === P.aktiv; })[0];
    $("profilName").textContent = aktiv.name;
    var mp = $("mpName"); if (mp && !mp.value && aktiv.name !== "Spieler 1") mp.value = aktiv.name.slice(0, 12);
    box.textContent = "";
    P.liste.forEach(function (p) {
      var z = el("div", "profil-zeile" + (p.id === P.aktiv ? " aktiv" : "")), s = stand(st, p.id);
      var links = el("div", "profil-wer"); links.appendChild(el("b", null, p.name));
      links.appendChild(el("span", null, s ? ("Tag " + (s.tag == null ? "?" : s.tag) + " · " + (s.geld == null ? "?" : s.geld) + " $" + (s.zuletzt ? " · zuletzt " + datum(s.zuletzt) : "")) : "noch kein Spielstand"));
      z.appendChild(links);
      var kn = el("div", "profil-knoepfe");
      if (p.id === P.aktiv) kn.appendChild(el("span", "profil-marke", "aktiv"));
      else { var w = el("button", "btn ghost", "Spielen"); w.type = "button"; w.onclick = function () { var r = wechseln(st, p.id); if (r.ok) neuLaden(); else meldung(r.grund); }; kn.appendChild(w); }
      var u = el("button", "btn ghost", "Umbenennen"); u.type = "button"; u.setAttribute("aria-label", "Profil " + p.name + " umbenennen");
      u.onclick = function () { var n = root.prompt("Neuer Name für «" + p.name + "»:", p.name); if (n === null) return; var r = umbenennen(st, p.id, n); if (!r.ok) meldung(r.grund); zeichnen(); };
      kn.appendChild(u);
      if (P.liste.length > 1) { var l = el("button", "btn ghost profil-weg", "Löschen"); l.type = "button"; l.setAttribute("aria-label", "Profil " + p.name + " löschen");
        l.onclick = function () { if (!root.confirm("Profil «" + p.name + "» mit seinem Spielstand löschen? Das lässt sich nicht rückgängig machen.")) return;
          var warAktiv = p.id === P.aktiv, r = loeschen(st, p.id); if (!r.ok) { meldung(r.grund); return; } if (warAktiv) neuLaden(); else zeichnen(); };
        kn.appendChild(l); }
      z.appendChild(kn); box.appendChild(z);
    });
    var voll = P.liste.length >= MAX; $("profilNeuName").disabled = voll; $("profilNeuBtn").disabled = voll;
    meldung(voll ? "Höchstens " + MAX + " Profile auf diesem Gerät." : "");
  }
  function neuLaden() { root._profilWechsel = true; root.location.reload(); }
  function meldung(t) { var m = $("profilMeldung"); if (m) m.textContent = t || ""; }
  function auf(offen) { var d = $("profilDlg"); if (!d) return; d.hidden = !offen; if (offen) { zeichnen(); var f = $("profilNeuName"); if (f && !f.disabled) f.focus(); } else { var b = $("profilBtn"); if (b) b.focus(); } }
  function start() {
    var btn = $("profilBtn"); if (!btn) return;
    zeichnen();
    btn.onclick = function () { auf(true); };
    $("profilZu").onclick = function () { auf(false); };
    $("profilDlg").addEventListener("click", function (e) { if (e.target === $("profilDlg")) auf(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !$("profilDlg").hidden) auf(false); });
    function anlegen() { var st = speicher(); if (!st) return; var r = neu(st, $("profilNeuName").value, Date.now()); if (r.ok) neuLaden(); else meldung(r.grund); }
    $("profilNeuBtn").onclick = anlegen;
    $("profilNeuName").addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); anlegen(); } });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})(typeof window !== "undefined" ? window : globalThis);
