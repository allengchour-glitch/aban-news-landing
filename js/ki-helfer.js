/* KI-Helfer für Kleinfirmen: Seitenlogik (Angebot, Start, Arbeitsplatz, Zugang). Kein Framework. */
(function () {
  "use strict";
  var KEY = "ki-helfer-schluessel", VERLAUF = "ki-helfer-verlauf";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function speicher(k, v) { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { return null; } }
  function meld(el, text, art) { if (!el) return; el.textContent = text || ""; el.className = "kh-meld" + (art ? " " + art : ""); }
  function api(pfad, body, schluessel, methode) {
    var h = { "Content-Type": "application/json" }; if (schluessel) h.Authorization = "Bearer " + schluessel;
    return fetch("/api/" + pfad, { method: methode || "POST", headers: h, body: methode === "GET" ? undefined : JSON.stringify(body || {}) })
      .then(function (r) { return r.json().catch(function () { return { ok: false, fehler: "Unerwartete Antwort (" + r.status + ")." }; }).then(function (j) { j._http = r.status; return j; }); })
      .catch(function () { return { ok: false, fehler: "Keine Verbindung. Bitte Internet prüfen und erneut versuchen." }; });
  }
  function kopieren(text, knopf) {
    var fertig = function () { if (!knopf) return; var t = knopf.textContent; knopf.textContent = "Kopiert ✓"; setTimeout(function () { knopf.textContent = t; }, 1500); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(fertig, function () { alt(); });
    else alt();
    function alt() { var ta = document.createElement("textarea"); ta.value = text; document.body.appendChild(ta); ta.select(); try { document.execCommand("copy"); fertig(); } catch (e) {} ta.remove(); }
  }
  var BEISPIELE = {
    offerte: ["Guten Tag, wir möchten unser Wohnzimmer (ca. 25 m², Decke und Wände) neu streichen lassen. Wann hätten Sie Zeit und was kostet das ungefähr?", "Hallo, bitte Offerte für 6 Fensterrahmen streichen, Altbau in Winterthur. Danke, M. Keller"],
    mail: ["Haben Sie am Samstag geöffnet? Und kann man bei Ihnen auch mit TWINT bezahlen?", "Ich habe vor zwei Wochen eine Anfrage geschickt und noch nichts gehört. Ist das noch aktuell?"],
    bewertung: ["⭐⭐⭐⭐⭐ Sehr sauber gearbeitet, pünktlich und freundlich. Gerne wieder!", "⭐⭐ Arbeit ok, aber zwei Tage später als abgemacht und niemand hat Bescheid gegeben."],
    social: ["Wir haben ab Montag eine neue Lehrtochter im Team", "Herbstaktion: Fensterläden auffrischen vor dem Winter"],
  };
  var TITEL = { offerte: "Anfrage → Offerte", mail: "E-Mail-Antwort", bewertung: "Bewertung beantworten", social: "Social-Media-Beiträge" };
  var EINGABE = { offerte: "Kundenanfrage einfügen", mail: "Kundenmail einfügen", bewertung: "Bewertung einfügen", social: "Thema oder Anlass" };

  // Werkzeug-Bereich (Demo und Arbeitsplatz teilen sich das)
  function werkzeug(root, opt) {
    var aufgabe = opt.start || "offerte";
    var tabs = $$(".kh-tab", root), feld = $("textarea", root), aus = $(".kh-ausgabe", root), los = $(".kh-los", root), kop = $(".kh-kopieren", root), m = $(".kh-meld", root), bsp = $(".kh-beispiele", root), lab = $(".kh-feldname", root);
    function setze(a) {
      aufgabe = a; tabs.forEach(function (t) { t.setAttribute("aria-selected", String(t.dataset.aufgabe === a)); });
      if (lab) lab.textContent = EINGABE[a];
      bsp.innerHTML = ""; (BEISPIELE[a] || []).forEach(function (b, i) { var c = document.createElement("button"); c.type = "button"; c.className = "kh-chip"; c.textContent = "Beispiel " + (i + 1); c.onclick = function () { feld.value = b; feld.focus(); }; bsp.appendChild(c); });
      var gesperrt = opt.erlaubt && opt.erlaubt.indexOf(a) < 0;
      los.disabled = !!gesperrt; meld(m, gesperrt ? "Im Paket Starter nicht enthalten. Unter «Abo verwalten» auf Pro wechseln." : "", gesperrt ? "fehler" : "");
    }
    tabs.forEach(function (t) { t.addEventListener("click", function () { setze(t.dataset.aufgabe); }); });
    los.addEventListener("click", function () {
      var text = feld.value.trim(); if (text.length < 10) { meld(m, "Bitte mindestens 10 Zeichen eingeben.", "fehler"); return; }
      los.disabled = true; var alt = los.textContent; los.textContent = "Entwurf wird geschrieben …"; meld(m, ""); aus.classList.add("leer"); aus.textContent = "Einen Moment …";
      api(opt.pfad, { aufgabe: aufgabe, text: text }, opt.schluessel && opt.schluessel()).then(function (j) {
        los.disabled = false; los.textContent = alt;
        if (j.ok) { aus.classList.remove("leer"); aus.textContent = j.text; kop.hidden = false; if (opt.fertig) opt.fertig(j, aufgabe, text); }
        else { aus.textContent = ""; aus.classList.add("leer"); meld(m, j.fehler || "Fehler.", "fehler"); if (opt.fehler) opt.fehler(j); }
      });
    });
    kop.addEventListener("click", function () { kopieren(aus.textContent, kop); });
    setze(aufgabe);
    return { setze: setze, erlauben: function (l) { opt.erlaubt = l; setze(aufgabe); } };
  }

  // Seite: Angebot
  function angebot() {
    var d = $("#demo"); if (d) werkzeug(d, { pfad: "helfer-demo" });
    fetch("/data/ki-helfer-stripe.json", { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; }).then(function (s) {
      $$("[data-plan]").forEach(function (a) {
        var p = s && s[a.dataset.plan];
        if (p && typeof p.link === "string" && p.link.indexOf("https://buy.stripe.com/") === 0) { a.href = p.link; a.removeAttribute("aria-disabled"); a.classList.remove("sek"); a.textContent = a.dataset.text || "14 Tage gratis testen"; }
        else { a.removeAttribute("href"); a.setAttribute("aria-disabled", "true"); a.classList.add("sek"); a.textContent = "Bald verfügbar"; }
      });
    });
  }

  // Seite: Start nach der Zahlung
  function start() {
    var m = $("#meld"), box = $("#schluessel-box"), id = new URLSearchParams(location.search).get("session_id") || "";
    if (!id) { meld(m, "Kein Bezahl-Code gefunden. Wenn du schon bezahlt hast: «Zugang wiederherstellen».", "fehler"); $("#lade").hidden = true; return; }
    api("helfer-start", { session_id: id }).then(function (j) {
      $("#lade").hidden = true;
      if (!j.ok) { meld(m, j.fehler || "Fehler.", "fehler"); $("#hilfe").hidden = false; return; }
      speicher(KEY, j.schluessel); history.replaceState(null, "", location.pathname);
      $("#schluessel").textContent = j.schluessel; box.hidden = false;
      $("#paket").textContent = j.plan === "pro" ? "Pro" : "Starter";
      $("#weiter").href = "/ki-helfer-app.html#k=" + encodeURIComponent(j.schluessel);
      $("#kopieren").addEventListener("click", function () { kopieren(j.schluessel, $("#kopieren")); });
    });
  }

  // Seite: Zugang wiederherstellen
  function zugang() {
    var f = $("#zugang-form"), m = $("#meld");
    f.addEventListener("submit", function (e) {
      e.preventDefault(); meld(m, "Wird geprüft …");
      api("helfer-zugang", { email: $("#z-email").value, rechnung: $("#z-rechnung").value }).then(function (j) {
        if (!j.ok) { meld(m, j.fehler || "Fehler.", "fehler"); return; }
        speicher(KEY, j.schluessel); meld(m, "Zugang wiederhergestellt. Dein alter Zugang gilt nicht mehr.", "gut");
        $("#z-weiter").hidden = false; $("#z-weiter").href = "/ki-helfer-app.html#k=" + encodeURIComponent(j.schluessel);
      });
    });
  }

  // Seite: Arbeitsplatz
  function app() {
    var h = location.hash.match(/k=([A-Za-z0-9_-]+)/); if (h) { speicher(KEY, decodeURIComponent(h[1])); history.replaceState(null, "", location.pathname); }
    var key = function () { return speicher(KEY) || ""; }, stand = null, wz;
    var bereiche = $$("[data-bereich]"), knoepfe = $$(".kh-menue button[data-ziel]");
    function zeige(b) { bereiche.forEach(function (x) { x.hidden = x.dataset.bereich !== b; }); knoepfe.forEach(function (k) { k.setAttribute("aria-current", String(k.dataset.ziel === b)); }); if (["offerte", "mail", "bewertung", "social"].indexOf(b) >= 0) { zeige("werkzeug"); wz.setze(b); knoepfe.forEach(function (k) { k.setAttribute("aria-current", String(k.dataset.ziel === b)); }); } }
    knoepfe.forEach(function (k) { k.addEventListener("click", function () { zeige(k.dataset.ziel); }); });
    function anmelden(text) { $("#anmelden").hidden = false; $("#arbeitsplatz").hidden = true; if (text) meld($("#anm-meld"), text, "fehler"); }
    $("#anm-form").addEventListener("submit", function (e) { e.preventDefault(); var v = $("#anm-key").value.trim(); if (!/^kh_[A-Za-z0-9_-]{20,80}$/.test(v)) { meld($("#anm-meld"), "Das sieht nicht wie ein Zugangsschlüssel aus (beginnt mit kh_).", "fehler"); return; } speicher(KEY, v); laden(); });
    function verlauf() { try { return JSON.parse(speicher(VERLAUF) || "[]"); } catch (e) { return []; } }
    function verlaufZeigen() {
      var l = $("#verlauf"); l.innerHTML = ""; var v = verlauf();
      if (!v.length) { l.innerHTML = '<p class="kh-hinweis">Noch keine Entwürfe. Sie werden nur in diesem Browser gespeichert.</p>'; return; }
      v.forEach(function (e) { var b = document.createElement("button"); b.type = "button"; b.textContent = new Date(e.t).toLocaleString("de-CH") + " · " + TITEL[e.a] + " · " + e.i.slice(0, 60); b.onclick = function () { zeige(e.a); $("#werkzeug textarea").value = e.i; var o = $("#werkzeug .kh-ausgabe"); o.textContent = e.o; o.classList.remove("leer"); $("#werkzeug .kh-kopieren").hidden = false; }; l.appendChild(b); });
    }
    function standZeigen() {
      $("#paket").textContent = stand.planName; $("#genutzt").textContent = stand.genutzt + " von " + stand.limit;
      $("#balken").style.width = Math.min(100, Math.round(100 * stand.genutzt / stand.limit)) + "%";
      $("#abo-status").textContent = { trialing: "Testphase", active: "aktiv", past_due: "Zahlung offen", canceled: "gekündigt", unbekannt: "wird geprüft" }[stand.status] || stand.status;
      knoepfe.forEach(function (k) { if (["offerte", "mail", "bewertung", "social"].indexOf(k.dataset.ziel) >= 0) k.title = stand.aufgaben.indexOf(k.dataset.ziel) < 0 ? "Nur im Paket Pro" : ""; });
      wz.erlauben(stand.aufgaben);
      var p = stand.profil || {}; $$("#profil-form [name]").forEach(function (el) { el.value = p[el.name] || (el.name === "sprache" ? "de" : ""); });
      $("#profil-fehlt").hidden = !!p.firma;
    }
    function laden() {
      if (!key()) { anmelden(); return; }
      api("helfer-profil", null, key(), "GET").then(function (j) {
        if (!j.ok) { if (j.anmelden) { speicher(KEY, null); anmelden(j.fehler); } else meld($("#app-meld"), j.fehler, "fehler"); return; }
        $("#anmelden").hidden = true; $("#arbeitsplatz").hidden = false; stand = j; standZeigen(); verlaufZeigen();
        zeige(j.profil && j.profil.firma ? "start" : "profil");
      });
    }
    wz = werkzeug($("#werkzeug"), { pfad: "helfer-run", schluessel: key, fertig: function (j, a, i) {
      stand.genutzt = j.genutzt; standZeigen(); var v = verlauf(); v.unshift({ t: Date.now(), a: a, i: i, o: j.text }); speicher(VERLAUF, JSON.stringify(v.slice(0, 30))); verlaufZeigen();
    }, fehler: function (j) { if (j.profil) zeige("profil"); if (j.anmelden) anmelden(j.fehler); } });
    $("#profil-form").addEventListener("submit", function (e) {
      e.preventDefault(); var p = {}; $$("#profil-form [name]").forEach(function (el) { p[el.name] = el.value; });
      meld($("#profil-meld"), "Wird gespeichert …");
      api("helfer-profil", { profil: p }, key()).then(function (j) { if (!j.ok) { meld($("#profil-meld"), j.fehler, "fehler"); return; } stand = j; standZeigen(); meld($("#profil-meld"), "Gespeichert ✓", "gut"); });
    });
    $("#portal").addEventListener("click", function () { var b = this; b.disabled = true; api("helfer-portal", {}, key()).then(function (j) { b.disabled = false; if (j.ok) location.href = j.url; else meld($("#konto-meld"), j.fehler, "fehler"); }); });
    $("#zeige-key").addEventListener("click", function () { $("#key-anzeige").hidden = false; $("#key-anzeige").textContent = key(); });
    $("#key-kopieren").addEventListener("click", function () { kopieren(key(), $("#key-kopieren")); });
    $("#abmelden").addEventListener("click", function () { speicher(KEY, null); anmelden(); });
    $("#verlauf-leeren").addEventListener("click", function () { speicher(VERLAUF, null); verlaufZeigen(); });
    var loesch = $("#loeschen");
    loesch.addEventListener("click", function () {
      if (!loesch.dataset.sicher) { loesch.dataset.sicher = "1"; loesch.textContent = "Wirklich alles löschen? Nochmals tippen"; return; }
      api("helfer-loeschen", {}, key()).then(function (j) { if (j.ok) { speicher(KEY, null); speicher(VERLAUF, null); anmelden(); meld($("#anm-meld"), "Deine Daten sind gelöscht. Denk daran, das Abo im Kundenportal zu kündigen, falls noch nicht geschehen.", "gut"); } else meld($("#konto-meld"), j.fehler, "fehler"); });
    });
    laden();
  }

  var s = document.body.dataset.seite;
  if (s === "angebot") angebot(); else if (s === "start") start(); else if (s === "zugang") zugang(); else if (s === "app") app();
})();
