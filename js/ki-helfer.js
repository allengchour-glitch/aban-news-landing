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
  // Entwürfe sind Klartext für E-Mails: Markdown-Zeichen, die das Modell trotz Anweisung schreibt, entfernen.
  function klartext(t) { return String(t).replace(/\*\*|__/g, "").replace(/^[ \t]*#{1,6}[ \t]+/gm, ""); }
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
    nachfassen: ["Offerte vom 10. November an Familie Keller, Wohnzimmer streichen, CHF 1'240. Noch keine Antwort.", "Offerte für 6 Fensterrahmen an Herrn Meier geschickt, vor 2 Wochen."],
    zahlung: ["Rechnung 2026-114 vom 3. November, CHF 1'240, fällig am 3. Dezember, noch nicht bezahlt.", "Zweite Erinnerung: Rechnung 2026-087 an Herrn Meier, CHF 380, die erste Erinnerung vor 10 Tagen blieb unbeantwortet."],
    einwand: ["Ihr seid 400 Franken teurer als die andere Offerte, die wir bekommen haben.", "Das ist uns zu teuer. Geht es nicht günstiger?"],
    social: ["Wir haben ab Montag eine neue Lehrtochter im Team", "Herbstaktion: Fensterläden auffrischen vor dem Winter"],
  };
  // Demo: Beispielfirmen je Branche (die Malerei nutzt BEISPIELE oben)
  var BRANCHEN = {
    maler: { name: "Malerei Muster GmbH", label: "Maler" },
    coiffeur: { name: "Coiffeur Muster", label: "Coiffeur", bsp: {
      offerte: ["Hoi, ich heirate im Juni und brauche Hochsteckfrisur und Make-up für mich und zwei Brautjungfern. Was würde das kosten?", "Was kostet bei euch Färben und Schneiden für schulterlange Haare?"],
      mail: ["Habt ihr am Samstagmorgen noch einen Termin frei? Kann ich mit TWINT zahlen?", "Ich muss meinen Termin morgen um 10 Uhr leider absagen, bin krank. Ist das ein Problem?"],
      bewertung: ["⭐⭐⭐⭐⭐ Super Schnitt, endlich jemand, der zuhört!", "⭐⭐ Musste trotz Termin 25 Minuten warten, und die Farbe ist dunkler als besprochen."],
      nachfassen: ["Brautfrisur-Anfrage von Frau Bianchi vom 3. November, Preis noch nicht bestätigt.", "Angebot Färben und Schnitt an Lara geschickt, keine Antwort."],
      einwand: ["CHF 95 fürs Färben ist mir zu viel, im Salon um die Ecke kostet es 70.", "Warum ist Damenschnitt teurer als Herrenschnitt?"],
      social: ["Neue Mitarbeiterin Lea ab Dezember im Team", "Weihnachtsgutscheine jetzt im Salon erhältlich"] } },
    elektriker: { name: "Elektro Muster AG", label: "Elektriker", bsp: {
      offerte: ["Guten Tag, wir möchten in unserer Garage eine Wallbox für unser Elektroauto installieren lassen. Was kostet das ungefähr?", "Bitte Offerte für 4 neue Steckdosen im Wohnzimmer, Altbau Luzern."],
      mail: ["Bei uns ist seit heute Morgen in der Küche der Strom weg, die Sicherung springt immer wieder raus. Können Sie kommen?", "Wie lange dauert es ungefähr, bis Sie einen Termin für eine Lampenmontage haben?"],
      bewertung: ["⭐⭐⭐⭐⭐ Schnell, sauber und hat alles erklärt.", "⭐⭐ Rechnung war deutlich höher als am Telefon gesagt."],
      nachfassen: ["Offerte Wallbox an Familie Huber vom 20. Oktober, CHF 1'450, keine Rückmeldung.", "Offerte 4 Steckdosen an Frau Roth, vor 10 Tagen geschickt."],
      einwand: ["Ein anderer Elektriker macht die Wallbox für 1'100.", "Die Anfahrt von 45 Franken finde ich übertrieben."],
      social: ["Wir installieren jetzt auch Wallboxen", "Tipp: FI-Schalter einmal im Jahr testen"] } },
    restaurant: { name: "Restaurant Muster", label: "Restaurant", bsp: {
      offerte: ["Guten Tag, wir sind eine Firma mit 25 Personen und suchen für den 12. Dezember einen Raum mit Weihnachtsessen. Haben Sie Platz und was kostet ein Menü?", "Können wir bei Ihnen für 14 Personen einen Geburtstag feiern? Mit Apéro."],
      mail: ["Habt ihr auch vegane Gerichte? Und darf mein Hund mit?", "Ich habe gestern meinen Schal bei euch liegen lassen, grau, Wolle. Habt ihr ihn gefunden?"],
      bewertung: ["⭐⭐⭐⭐⭐ Beste Rösti der Stadt und super freundlicher Service!", "⭐⭐ Essen gut, aber wir haben 50 Minuten auf die Hauptspeise gewartet."],
      nachfassen: ["Angebot Weihnachtsessen für Firma Muster AG, 25 Personen, 12. Dezember, noch nicht bestätigt.", "Anfrage Geburtstag 14 Personen, Menüvorschlag vor einer Woche geschickt."],
      einwand: ["52 Franken pro Person für das Gruppenmenü ist uns zu viel.", "Können wir das Menü auch ohne Dessert günstiger haben?"],
      social: ["Neu: Wildkarte ab Oktober", "Mittagsmenü der Woche"] } },
    garage: { name: "Garage Muster GmbH", label: "Garage", bsp: {
      offerte: ["Guten Tag, mein VW Golf (2017, 95 000 km) muss in die MFK. Was kostet die Vorbereitung ungefähr?", "Bitte Offerte für Winterreifen wechseln und einlagern, 4 Räder auf Felgen."],
      mail: ["Beim Bremsen quietscht es seit einer Woche. Ist das gefährlich und wann haben Sie Zeit?", "Kann ich während der Reparatur einen Ersatzwagen haben?"],
      bewertung: ["⭐⭐⭐⭐⭐ Ehrlich beraten, nicht mehr gemacht als nötig.", "⭐⭐ Auto war einen Tag später fertig als versprochen, niemand hat angerufen."],
      nachfassen: ["Kostenvoranschlag Bremsen an Herrn Frei, CHF 640, seit 8 Tagen keine Antwort.", "Offerte MFK-Vorbereitung Golf an Frau Kunz geschickt."],
      einwand: ["Die Garage im Nachbardorf macht den Service für 220 Franken.", "145 Franken Stundenansatz ist sehr hoch."],
      social: ["Jetzt Termin für den Reifenwechsel buchen", "Wir haben eine neue Diagnose-Station"] } },
    treuhand: { name: "Treuhand Muster AG", label: "Treuhand", bsp: {
      offerte: ["Guten Tag, ich habe eine Einzelfirma (Grafikdesign) und suche jemanden für Buchhaltung und Steuererklärung. Was kostet das pro Jahr?", "Wir gründen eine GmbH und brauchen Hilfe bei Buchhaltung und MWST. Bitte um Offerte."],
      mail: ["Bis wann muss ich meine Unterlagen für die Steuererklärung 2026 abgeben?", "Ich habe einen Brief vom Steueramt bekommen, den ich nicht verstehe. Können Sie das anschauen?"],
      bewertung: ["⭐⭐⭐⭐⭐ Kompetent und schnell, endlich Ordnung in der Buchhaltung.", "⭐⭐ Musste dreimal nachfragen, bis ich eine Antwort bekam."],
      nachfassen: ["Offerte Buchhaltung Einzelfirma an Herrn Weber, CHF 120 pro Monat, vor 2 Wochen.", "Angebot Jahresabschluss GmbH an Muster Design GmbH, noch offen."],
      einwand: ["Ein Online-Anbieter macht die Steuererklärung für 99 Franken.", "Warum kostet die Buchhaltung jeden Monat etwas, auch wenn wenig läuft?"],
      social: ["Erinnerung: Steuerunterlagen bis Ende März", "Neu im Team: unsere Lernende Sara"] } },
  };
  var BRANCHE_WORT = [[/coiffeur|friseur|barbershop|kosmetik|nagel|wimpern|haar/, "coiffeur"], [/elektr|solar|smart-home|waermepump|ladestation/, "elektriker"],
    [/restaurant|gastro|cafe|pizzeria|imbiss|baecker|konditor|catering|foodtruck|eisdiele/, "restaurant"], [/kfz|garage|auto|reifen|motorrad|wohnmobil/, "garage"],
    [/steuer|treuhand|buchhaltung|wirtschaftspruef|finanzberat/, "treuhand"]];
  function brancheAusUrl() {
    try { var c = (new URLSearchParams(location.search).get("utm_campaign") || "").toLowerCase(); for (var i = 0; i < BRANCHE_WORT.length; i++) if (BRANCHE_WORT[i][0].test(c)) return BRANCHE_WORT[i][1]; } catch (e) {}
    return "maler";
  }
  var TITEL = { ueberarbeiten: "Überarbeitet", offerte: "Anfrage → Offerte", mail: "E-Mail-Antwort", nachfassen: "Offerte nachfassen", zahlung: "Zahlungserinnerung", einwand: "Antwort auf Preis-Einwand", bewertung: "Bewertung beantworten", social: "Social-Media-Beiträge" };
  var EINGABE = { offerte: "Kundenanfrage einfügen", mail: "Kundenmail einfügen", nachfassen: "Offerte oder kurze Notiz (Kunde, Datum, Betrag)", zahlung: "Rechnung oder Notiz (Nummer, Datum, Betrag, Fälligkeit)", einwand: "Was der Kunde zum Preis sagt", bewertung: "Bewertung einfügen", social: "Thema oder Anlass" };

  // Werkzeug-Bereich (Demo und Arbeitsplatz teilen sich das)
  function werkzeug(root, opt) {
    var autoText = "";
    var aufgabe = opt.start || "offerte", laeuft = false, ergebnis = null;
    var tabs = $$(".kh-tab", root), feld = $("textarea", root), aus = $(".kh-ausgabe", root), los = $(".kh-los", root), kop = $(".kh-kopieren", root), m = $(".kh-meld", root), bsp = $(".kh-beispiele", root), lab = $(".kh-feldname", root);
    var nach = $("#nachbearbeiten", root), nachKnoepfe = $$("#nachbearbeiten [data-art]", root);
    var quelle = document.createElement("p"); quelle.className = "kh-hinweis kh-ergebnis-quelle"; quelle.hidden = true; aus.insertAdjacentElement("beforebegin", quelle);
    function nachZeigen() { if (nach) nach.hidden = !ergebnis; nachKnoepfe.forEach(function (b) { b.disabled = laeuft || !ergebnis; }); }
    function zeigeErgebnis(text, a) { text = klartext(text); var dc = $("#demo-cta"); if (dc) dc.hidden = false; aus.classList.remove("leer"); aus.textContent = text; ergebnis = { text: aus.textContent, a: a }; kop.hidden = false; quelle.textContent = "Entwurf für: " + (TITEL[a] || "unbekanntes Werkzeug"); quelle.hidden = false; nachZeigen(); }
    function setze(a) {
      aufgabe = a; tabs.forEach(function (t) { t.setAttribute("aria-selected", String(t.dataset.aufgabe === a)); });
      if (lab) lab.textContent = EINGABE[a];
      var quelle = opt.beispiele ? opt.beispiele() : BEISPIELE; bsp.innerHTML = "";
      // Demo auf der Angebotsseite: erstes Beispiel schon im Feld (nur wenn leer oder noch das zuletzt selbst gesetzte).
      if (opt.vorbefuellen && quelle[a] && quelle[a][0] && (!feld.value.trim() || feld.value === autoText)) { feld.value = autoText = quelle[a][0]; } (quelle[a] || []).forEach(function (b, i) { var c = document.createElement("button"); c.type = "button"; c.className = "kh-chip"; c.textContent = "Beispiel " + (i + 1); c.onclick = function () { feld.value = b; feld.focus(); }; bsp.appendChild(c); });
      var gesperrt = opt.erlaubt && opt.erlaubt.indexOf(a) < 0;
      los.disabled = laeuft || !!gesperrt; meld(m, gesperrt ? "Im Paket Starter nicht enthalten. Unter «Abo verwalten» auf Pro wechseln." : "", gesperrt ? "fehler" : ""); nachZeigen();
    }
    function anfragen(a, text, art) {
      if (laeuft) return;
      var vorher = a === "ueberarbeiten" ? ergebnis : null;
      laeuft = true; los.disabled = true; var alt = los.textContent; los.textContent = a === "ueberarbeiten" ? "Wird überarbeitet …" : "Entwurf wird geschrieben …"; meld(m, ""); kop.hidden = true;
      if (!vorher) { ergebnis = null; quelle.hidden = true; quelle.textContent = ""; aus.classList.add("leer"); aus.textContent = "Einen Moment …"; }
      else meld(m, "Wird überarbeitet …");
      nachZeigen(); if (opt.beginn) opt.beginn(a);
      var daten = Object.assign({ aufgabe: a, text: text }, opt.extra ? opt.extra() : {}); if (vorher) daten.art = art;
      api(opt.pfad, daten, opt.schluessel && opt.schluessel()).then(function (j) {
        laeuft = false; los.textContent = alt; setze(aufgabe);
        if (j.ok) { zeigeErgebnis(j.text, a); if (opt.fertig) opt.fertig(j, a, text); if (vorher) meld(m, "Überarbeitet ✓", "gut"); }
        else {
          if (vorher) zeigeErgebnis(vorher.text, vorher.a);
          else { ergebnis = null; aus.textContent = ""; aus.classList.add("leer"); kop.hidden = true; quelle.hidden = true; quelle.textContent = ""; nachZeigen(); }
          meld(m, j.fehler || "Fehler.", "fehler"); if (opt.fehler) opt.fehler(j);
        }
      });
    }
    tabs.forEach(function (t) { t.addEventListener("click", function () { setze(t.dataset.aufgabe); }); });
    los.addEventListener("click", function () {
      if (laeuft) return;
      var text = feld.value.trim(); if (text.length < 10) { meld(m, "Bitte mindestens 10 Zeichen eingeben.", "fehler"); return; }
      anfragen(aufgabe, text);
    });
    nachKnoepfe.forEach(function (b) { b.addEventListener("click", function () {
      if (laeuft || !ergebnis || ergebnis.text.trim().length < 10) return;
      anfragen("ueberarbeiten", ergebnis.text.trim(), b.dataset.art);
    }); });
    kop.addEventListener("click", function () { kopieren(aus.textContent, kop); });
    setze(aufgabe);
    return { setze: setze, erlauben: function (l) { opt.erlaubt = l; setze(aufgabe); }, zeigeErgebnis: zeigeErgebnis };
  }

  var RUHIG = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  // Live-Vorschau: tippt die Beispieltexte nacheinander (lokal, ohne Anfrage)
  function vorschau() {
    var ein = $("#vorschau-ein"), aus = $("#vorschau-aus"); if (!ein || !aus || RUHIG || !("IntersectionObserver" in window)) return;
    var tEin = ein.textContent, hAus = aus.innerHTML, tAus = aus.textContent, lief = false;
    var cur = document.createElement("span"); cur.className = "kh-cursor"; cur.setAttribute("aria-hidden", "true");
    function tippe(el, text, ms, fertig) { var i = 0; el.textContent = ""; el.appendChild(cur); (function n() { if (i < text.length) { cur.insertAdjacentText("beforebegin", text.charAt(i++)); setTimeout(n, ms); } else fertig(); })(); }
    var io = new IntersectionObserver(function (e) {
      if (!e[0].isIntersecting || lief) return; lief = true; io.disconnect(); aus.textContent = "";
      tippe(ein, tEin, 22, function () { setTimeout(function () { tippe(aus, tAus, 12, function () { aus.innerHTML = hAus; }); }, 350); });
    }, { threshold: .4 });
    io.observe(ein);
  }
  function einblenden() {
    var el = $$(".kh-rein"); if (!el.length) return;
    if (!RUHIG && "IntersectionObserver" in window) document.body.classList.add("kh-js");
    if (RUHIG || !("IntersectionObserver" in window)) { el.forEach(function (x) { x.classList.add("da"); }); return; }
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("da"); io.unobserve(e.target); } }); }, { rootMargin: "0px 0px -8% 0px" });
    el.forEach(function (x) { io.observe(x); });
  }
  function ctaLeiste() {
    var l = $("#cta-leiste"), ziele = ["#start", "#preise", "#demo"].map(function (s) { return $(s); }).filter(Boolean); if (!l || !("IntersectionObserver" in window)) return;
    var sichtbar = {}; var io = new IntersectionObserver(function (es) { es.forEach(function (e) { sichtbar[e.target.id] = e.isIntersecting; }); l.classList.toggle("weg", Object.keys(sichtbar).some(function (k) { return sichtbar[k]; })); });
    ziele.forEach(function (z) { io.observe(z); });
  }

  // Seite: Angebot
  function angebot() {
    vorschau(); einblenden(); ctaLeiste();
    var d = $("#demo");
    if (d) {
      var br = brancheAusUrl();
      var w = werkzeug(d, { pfad: "helfer-demo", vorbefuellen: true, extra: function () { return { branche: br }; }, beispiele: function () { return BRANCHEN[br].bsp || BEISPIELE; } });
      var leiste = $(".kh-branchen", d), liste = $(".kh-branchen-liste", d), unter = $("#demo-firma");
      var waehle = function (k) {
        br = k; if (unter) unter.textContent = "Mit unserer Beispielfirma «" + BRANCHEN[k].name + "». Dreimal pro Tag gratis, ohne Konto.";
        $$(".kh-chip", liste).forEach(function (c) { var an = c.dataset.branche === k; c.setAttribute("aria-pressed", String(an)); c.style.borderStyle = an ? "solid" : ""; c.style.color = an ? "var(--kh-fg)" : ""; });
        var aktiv = $(".kh-tab[aria-selected=\"true\"]", d); w.setze(aktiv ? aktiv.dataset.aufgabe : "offerte");
      };
      if (leiste && liste) {
        Object.keys(BRANCHEN).forEach(function (k) { var c = document.createElement("button"); c.type = "button"; c.className = "kh-chip"; c.dataset.branche = k; c.textContent = BRANCHEN[k].label; c.onclick = function () { waehle(k); }; liste.appendChild(c); });
        leiste.hidden = false;
      }
      waehle(br);
    }
    var kaufKnoepfe = $$("[data-plan]"), preisfeld = $("#preise .kh-preise"), kaufLaeuft = false;
    var kaufMeld = document.createElement("p"), kaufText = document.createElement("span"), kaufRetry = document.createElement("button");
    kaufMeld.id = "kauf-meld"; kaufMeld.className = "kh-hinweis"; kaufMeld.hidden = true; kaufMeld.setAttribute("role", "status");
    kaufText.id = "kauf-status"; kaufRetry.id = "kauf-retry"; kaufRetry.type = "button"; kaufRetry.className = "kh-btn sek"; kaufRetry.textContent = "Kaufoptionen erneut laden";
    kaufMeld.appendChild(kaufText); kaufMeld.appendChild(document.createElement("br")); kaufMeld.appendChild(kaufRetry);
    if (preisfeld) preisfeld.insertAdjacentElement("beforebegin", kaufMeld);
    function kaufSperren(text) {
      kaufKnoepfe.forEach(function (a) { a.removeAttribute("href"); a.setAttribute("aria-disabled", "true"); a.classList.add("sek"); a.textContent = text; });
    }
    function kaufLaden() {
      if (kaufLaeuft) return;
      var retryFokus = document.activeElement === kaufRetry;
      kaufLaeuft = true; kaufRetry.disabled = true; kaufText.textContent = "Kaufoptionen werden geladen …"; kaufSperren("Lädt …");
      var beendet = false, controller = typeof AbortController === "function" ? new AbortController() : null;
      var timer = setTimeout(function () { fertig(null); }, 15000);
      function fertig(s) {
        if (beendet) return;
        beendet = true; clearTimeout(timer); kaufLaeuft = false; kaufRetry.disabled = false;
        var fokusZurueck = retryFokus && (document.activeElement === document.body || document.activeElement === kaufRetry);
        if (!s) {
          if (controller) controller.abort();
          kaufSperren("Nicht geladen"); kaufText.textContent = "Kaufoptionen konnten nicht geladen werden. Bitte erneut versuchen."; kaufMeld.hidden = false;
          if (fokusZurueck) kaufRetry.focus({ preventScroll: true }); return;
        }
        var erster = null;
        kaufKnoepfe.forEach(function (a) {
          var p = s[a.dataset.plan];
          if (p && typeof p.link === "string" && p.link.indexOf("https://buy.stripe.com/") === 0) { a.href = p.link; a.removeAttribute("aria-disabled"); a.classList.remove("sek"); a.textContent = a.dataset.text || "14 Tage gratis testen"; if (!erster) erster = a; }
          else { a.removeAttribute("href"); a.setAttribute("aria-disabled", "true"); a.classList.add("sek"); a.textContent = "Bald verfügbar"; }
        });
        kaufMeld.hidden = !!erster;
        if (erster && fokusZurueck) erster.focus({ preventScroll: true });
        if (!erster) { kaufText.textContent = "Zurzeit sind keine Kaufoptionen verfügbar."; if (fokusZurueck) kaufRetry.focus({ preventScroll: true }); }
      }
      fetch("/data/ki-helfer-stripe.json", { cache: "no-store", signal: controller ? controller.signal : undefined })
        .then(function (r) { if (beendet) return null; if (!r.ok) throw new Error("Kaufoptionen nicht geladen"); return r.json(); })
        .then(function (s) { if (beendet) return; if (!s || typeof s !== "object" || Array.isArray(s)) throw new Error("Ungültige Kaufoptionen"); fertig(s); })
        .catch(function () { fertig(null); });
    }
    kaufRetry.addEventListener("click", kaufLaden); kaufLaden();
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
    var f = $("#zugang-form"), m = $("#meld"), knopf = $("button[type=\"submit\"]", f), weiter = $("#z-weiter"), laeuft = false;
    f.addEventListener("submit", function (e) {
      e.preventDefault(); if (laeuft) return;
      laeuft = true; knopf.disabled = true; var alt = knopf.textContent; knopf.textContent = "Zugang wird geprüft …";
      weiter.hidden = true; weiter.removeAttribute("href"); meld(m, "Wird geprüft …");
      api("helfer-zugang", { email: $("#z-email").value, rechnung: $("#z-rechnung").value }).then(function (j) {
        laeuft = false; knopf.disabled = false; knopf.textContent = alt;
        if (!j.ok) { meld(m, j.fehler || "Fehler.", "fehler"); return; }
        speicher(KEY, j.schluessel); meld(m, "Zugang wiederhergestellt. Dein alter Zugang gilt nicht mehr.", "gut");
        weiter.hidden = false; weiter.href = "/ki-helfer-app.html#k=" + encodeURIComponent(j.schluessel);
      });
    });
  }

  // Seite: Arbeitsplatz
  function app() {
    var h = location.hash.match(/k=([A-Za-z0-9_-]+)/); if (h) { speicher(KEY, decodeURIComponent(h[1])); history.replaceState(null, "", location.pathname); }
    var key = function () { return speicher(KEY) || ""; }, stand = null, wz;
    var bereiche = $$("[data-bereich]"), knoepfe = $$(".kh-menue button[data-ziel]");
    function zeige(b) { bereiche.forEach(function (x) { x.hidden = x.dataset.bereich !== b; }); knoepfe.forEach(function (k) { k.setAttribute("aria-current", String(k.dataset.ziel === b)); }); if (["offerte", "mail", "nachfassen", "zahlung", "einwand", "bewertung", "social"].indexOf(b) >= 0) { zeige("werkzeug"); wz.setze(b); knoepfe.forEach(function (k) { k.setAttribute("aria-current", String(k.dataset.ziel === b)); }); } }
    knoepfe.forEach(function (k) { k.addEventListener("click", function () { zeige(k.dataset.ziel); }); });
    function anmelden(text) { $("#anmelden").hidden = false; $("#arbeitsplatz").hidden = true; if (text) meld($("#anm-meld"), text, "fehler"); }
    $("#anm-form").addEventListener("submit", function (e) { e.preventDefault(); var v = $("#anm-key").value.trim(); if (!/^kh_[A-Za-z0-9_-]{20,80}$/.test(v)) { meld($("#anm-meld"), "Das sieht nicht wie ein Zugangsschlüssel aus (beginnt mit kh_).", "fehler"); return; } speicher(KEY, v); laden(); });
    var vs = { sync: false, liste: [] }, letzte = { t: 0, g: 0 };
    function verlaufLokal() { try { return JSON.parse(speicher(VERLAUF) || "[]"); } catch (e) { return []; } }
    function verlauf() { return vs.sync ? vs.liste : verlaufLokal(); }
    function syncZeigen() {
      var c = $("#verlauf-sync"), h = $("#verlauf-hinweis"); if (c) c.checked = vs.sync;
      if (h) h.textContent = vs.sync ? "Die letzten 30 Entwürfe, auf allen deinen Geräten verfügbar (auf unserem Server gespeichert)." : "Die letzten 30 Entwürfe, nur in diesem Browser gespeichert.";
    }
    function gutZeigen(t, g) {
      var k = $("#gut-merken"), h = $("#gut-hinweis"); if (!k) return;
      letzte = { t: vs.sync && t ? t : 0, g: g ? 1 : 0 };
      var an = !!letzte.t; k.hidden = !an; if (h) h.hidden = !an;
      k.setAttribute("aria-pressed", String(!!letzte.g)); k.textContent = letzte.g ? "★ Gemerkt (zurücknehmen)" : "☆ Gut, merken";
    }
    function verlaufLaden() {
      return api("helfer-verlauf", null, key(), "GET").then(function (j) {
        if (!j.ok) return; vs.sync = !!j.sync; vs.liste = j.eintraege || []; syncZeigen(); verlaufZeigen(); standZeigen();
      });
    }
    function verlaufZeigen() {
      var l = $("#verlauf"); l.innerHTML = ""; var v = verlauf();
      if (!v.length) { l.innerHTML = '<p class="kh-hinweis">Noch keine Entwürfe.</p>'; return; }
      v.forEach(function (e) { var b = document.createElement("button"); b.type = "button"; b.textContent = (vs.sync && e.g === 1 ? "★ " : "") + new Date(e.t).toLocaleString("de-CH") + " · " + TITEL[e.a] + " · " + e.i.slice(0, 60); b.onclick = function () { zeige(e.a === "ueberarbeiten" ? "werkzeug" : e.a); $("#werkzeug textarea").value = e.i; wz.zeigeErgebnis(e.o, e.a); gutZeigen(e.t, e.g); }; l.appendChild(b); });
    }
    function bausteine() { return (stand && stand.bausteine) || []; }
    function bausteineSpeichern(liste, meldung) {
      var m = $("#baustein-meld"); meld(m, "Wird gespeichert …");
      return api("helfer-profil", { bausteine: liste }, key()).then(function (j) {
        if (!j.ok) { meld(m, j.fehler || "Speichern nicht möglich.", "fehler"); return false; }
        stand.bausteine = j.bausteine; bausteineZeigen(); meld(m, meldung, "gut"); return true;
      });
    }
    function bausteineZeigen() {
      var l = $("#baustein-liste"), wahl = $("#baustein-wahl"), zeile = $("#baustein-einfuegen"); if (!l || !wahl) return;
      var b = bausteine(); l.innerHTML = ""; wahl.innerHTML = "";
      if (!b.length) l.innerHTML = '<p class="kh-hinweis">Noch keine Textbausteine.</p>';
      b.forEach(function (e, i) {
        var d = document.createElement("div"); d.className = "kh-baustein";
        var t = document.createElement("div"), h = document.createElement("strong"), p = document.createElement("p");
        h.textContent = e.titel; p.textContent = e.text; t.appendChild(h); t.appendChild(p);
        var x = document.createElement("button"); x.type = "button"; x.className = "kh-btn sek klein"; x.textContent = "Löschen"; x.setAttribute("aria-label", "Baustein «" + e.titel + "» löschen");
        x.onclick = function () { bausteineSpeichern(bausteine().filter(function (_, j) { return j !== i; }), "Gelöscht ✓"); };
        d.appendChild(t); d.appendChild(x); l.appendChild(d);
        var o = document.createElement("option"); o.value = String(i); o.textContent = e.titel; wahl.appendChild(o);
      });
      if (zeile) zeile.hidden = !b.length;
    }
    function standZeigen(profilFuellen) {
      $("#paket").textContent = stand.planName; $("#genutzt").textContent = stand.genutzt + " von " + stand.limit;
      $("#balken").style.width = Math.min(100, Math.round(100 * stand.genutzt / stand.limit)) + "%";
      $("#abo-status").textContent = { trialing: "Testphase", active: "aktiv", past_due: "Zahlung offen", canceled: "gekündigt", unbekannt: "wird geprüft" }[stand.status] || stand.status;
      var hw = $("#abo-hinweis");
      if (hw) {
        var ht = "";
        if (stand.status === "past_due") ht = "Deine letzte Zahlung ist noch offen. Unter «Abo verwalten» kannst du die Zahlungsart prüfen, damit der Zugang bleibt.";
        else if (stand.limit && stand.genutzt >= stand.limit) ht = "Das Monatskontingent ist erreicht. Es setzt sich am Monatsersten zurück.";
        else if (stand.limit && stand.genutzt >= Math.ceil(0.8 * stand.limit)) ht = "Du hast " + stand.genutzt + " von " + stand.limit + " Entwürfen diesen Monat genutzt. Am Monatsersten beginnt das Kontingent neu.";
        hw.textContent = ht; hw.hidden = !ht;
      }
      knoepfe.forEach(function (k) { if (["offerte", "mail", "nachfassen", "zahlung", "einwand", "bewertung", "social"].indexOf(k.dataset.ziel) >= 0) k.title = stand.aufgaben.indexOf(k.dataset.ziel) < 0 ? "Nur im Paket Pro" : ""; });
      wz.erlauben(stand.aufgaben);
      var p = stand.profil || {}; if (profilFuellen) $$("#profil-form [name]").forEach(function (el) { el.value = p[el.name] || (el.name === "sprache" ? "de" : ""); });
      $("#profil-fehlt").hidden = !!p.firma;
      bausteineZeigen();
      startliste();
    }
    function platzhalter() { var n = 0; $$("#profil-form [name]").forEach(function (el) { n += (String(el.value).match(/\[[^\]\n]{1,60}\]/g) || []).length; }); return n; }
    function startliste() {
      var p = (stand && stand.profil) || {}, fertigP = !!p.firma && !/\[[^\]\n]{1,60}\]/.test(Object.keys(p).map(function (k) { return p[k]; }).join(" "));
      var s1 = $("[data-schritt=profil]"), s2 = $("[data-schritt=entwurf]");
      if (s1) s1.textContent = fertigP ? "✓" : "○";
      if (s2) s2.textContent = verlauf().length || (stand && stand.genutzt) ? "✓" : "○";
    }
    $$("[data-gehe]").forEach(function (a) { a.addEventListener("click", function (e) { e.preventDefault(); zeige(a.dataset.gehe); }); });
    var vSel = $("#vorlage"), V = window.KH_VORLAGEN || {};
    if (vSel) {
      Object.keys(V).forEach(function (k) { var o = document.createElement("option"); o.value = k; o.textContent = V[k].label; vSel.appendChild(o); });
      $("#vorlage-laden").addEventListener("click", function () {
        var v = V[vSel.value]; if (!v) { meld($("#profil-meld"), "Bitte zuerst eine Vorlage wählen.", "fehler"); return; }
        var n = 0; $$("#profil-form [name]").forEach(function (el) { if (v[el.name] && !String(el.value).trim()) { el.value = v[el.name]; n++; } });
        meld($("#profil-meld"), n ? n + " Felder ausgefüllt. Ersetze jetzt die Werte in [eckigen Klammern] und speichere." : "Alle passenden Felder sind schon ausgefüllt, nichts überschrieben.", n ? "gut" : "");
      });
    }
    function laden() {
      if (!key()) { anmelden(); return; }
      api("helfer-profil", null, key(), "GET").then(function (j) {
        if (!j.ok) { if (j.anmelden) { speicher(KEY, null); anmelden(j.fehler); } else meld($("#app-meld"), j.fehler, "fehler"); return; }
        $("#anmelden").hidden = true; $("#arbeitsplatz").hidden = false; stand = j; standZeigen(true); verlaufZeigen(); verlaufLaden();
        zeige(j.profil && j.profil.firma ? "start" : "profil");
      });
    }
    function gemerkt(j, a, i) { stand.genutzt = j.genutzt; var eintrag = { t: Date.now(), a: a, i: i, o: j.text };
      if (vs.sync) { eintrag.g = 0; vs.liste = [eintrag].concat(vs.liste).slice(0, 30); api("helfer-verlauf", { eintrag: eintrag }, key()); gutZeigen(eintrag.t, 0); }
      else { var v = verlaufLokal(); v.unshift(eintrag); speicher(VERLAUF, JSON.stringify(v.slice(0, 30))); }
      standZeigen(); verlaufZeigen(); var nb = $("#nachbearbeiten"); if (nb) nb.hidden = false; }
    wz = werkzeug($("#werkzeug"), { pfad: "helfer-run", schluessel: key, fertig: gemerkt, beginn: function (a) { if (a !== "ueberarbeiten") gutZeigen(0, 0); }, fehler: function (j) { if (j.profil) zeige("profil"); if (j.anmelden) anmelden(j.fehler); } });
    function profilWerte() { var p = {}; $$("#profil-form [name]").forEach(function (el) { p[el.name] = el.value; }); return p; }
    var profilSpeichert = false, profilKnopf = $("#profil-form button[type=\"submit\"]");
    var dr = $("#drucken");
    if (dr) dr.addEventListener("click", function () {
      var p = (stand && stand.profil) || {}, k = $("#druckkopf");
      k.textContent = [p.firma, p.ort, new Date().toLocaleDateString("de-CH")].filter(Boolean).join(" · ");
      window.print();
    });
    $("#profil-form").addEventListener("submit", function (e) {
      e.preventDefault(); if (profilSpeichert) return;
      var p = profilWerte(), gesendet = JSON.stringify(p);
      profilSpeichert = true; profilKnopf.disabled = true;
      meld($("#profil-meld"), "Wird gespeichert …");
      var offen = platzhalter();
      api("helfer-profil", { profil: p }, key()).then(function (j) {
        if (!j.ok) { meld($("#profil-meld"), j.fehler, "fehler"); return; }
        var geaendert = JSON.stringify(profilWerte()) !== gesendet;
        stand = j; standZeigen(!geaendert);
        if (geaendert) { meld($("#profil-meld"), "Gesendete Fassung gespeichert. Neuere Eingaben sind noch nicht gespeichert. Bitte erneut «Profil speichern» wählen.", "fehler"); return; }
        meld($("#profil-meld"), offen ? "Gespeichert. Noch " + offen + " Platzhalter in [eckigen Klammern] offen: bitte durch deine Angaben ersetzen, sonst übernimmt der Helfer sie in Entwürfe." : "Gespeichert ✓", offen ? "fehler" : "gut");
      }).finally(function () { profilSpeichert = false; profilKnopf.disabled = false; });
    });
    var wBtn = $("#wunsch-senden");
    if (wBtn) wBtn.addEventListener("click", function () {
      var feld = $("#wunsch-text"), m = $("#wunsch-meld"), txt = feld ? String(feld.value).trim() : "";
      if (txt.length < 10) { meld(m, "Bitte etwas mehr schreiben.", "fehler"); return; }
      wBtn.disabled = true;
      api("helfer-wunsch", { text: txt }, key()).then(function (j) { wBtn.disabled = false; if (j.ok) { feld.value = ""; meld(m, "Danke, dein Wunsch ist angekommen.", "gut"); } else meld(m, j.fehler, "fehler"); });
    });
    $("#portal").addEventListener("click", function () { var b = this; b.disabled = true; api("helfer-portal", {}, key()).then(function (j) { b.disabled = false; if (j.ok) location.href = j.url; else meld($("#konto-meld"), j.fehler, "fehler"); }); });
    $("#zeige-key").addEventListener("click", function () { $("#key-anzeige").hidden = false; $("#key-anzeige").textContent = key(); });
    $("#key-kopieren").addEventListener("click", function () { kopieren(key(), $("#key-kopieren")); });
    $("#abmelden").addEventListener("click", function () { speicher(KEY, null); anmelden(); });
    $("#baustein-form").addEventListener("submit", function (e) {
      e.preventDefault(); var titel = $("#b-titel").value.trim(), text = $("#b-text").value.trim(); if (!titel || !text) return;
      var liste = bausteine().concat([{ titel: titel, text: text }]);
      if (liste.length > 12) { meld($("#baustein-meld"), "Höchstens 12 Textbausteine. Bitte zuerst einen löschen.", "fehler"); return; }
      bausteineSpeichern(liste, "Gespeichert ✓").then(function (ok) { if (ok) { $("#b-titel").value = ""; $("#b-text").value = ""; } });
    });
    $("#baustein-in-text").addEventListener("click", function () {
      var b = bausteine()[Number($("#baustein-wahl").value)], ta = $("#w-text"); if (!b || !ta) return;
      var von = ta.selectionStart == null ? ta.value.length : ta.selectionStart, bis = ta.selectionEnd == null ? von : ta.selectionEnd;
      var neu = ta.value.slice(0, von) + b.text + ta.value.slice(bis);
      if (neu.length > Number(ta.getAttribute("maxlength") || 4000)) { meld($("#baustein-meld"), "Der Text wäre zu lang (höchstens 4000 Zeichen).", "fehler"); return; }
      ta.value = neu; ta.focus(); var pos = von + b.text.length; ta.setSelectionRange(pos, pos);
    });
    $("#verlauf-leeren").addEventListener("click", function () {
      speicher(VERLAUF, null);
      if (vs.sync) { vs.liste = []; verlaufZeigen(); api("helfer-verlauf", { leeren: true }, key()); } else verlaufZeigen();
    });
    $("#gut-merken").addEventListener("click", function () {
      var k = this, t = letzte.t, neu = !letzte.g; if (!t) return; k.disabled = true;
      api("helfer-verlauf", { bewerten: { t: t, g: neu } }, key()).then(function (j) {
        k.disabled = false;
        if (!j.ok) { meld($("#verlauf-meld"), j.fehler || "Speichern nicht möglich.", "fehler"); return; }
        vs.liste = j.eintraege || vs.liste; gutZeigen(t, neu ? 1 : 0); verlaufZeigen();
      });
    });
    $("#verlauf-sync").addEventListener("change", function () {
      var an = this.checked, c = this, m = $("#verlauf-meld"); c.disabled = true; meld(m, "Wird gespeichert …");
      api("helfer-verlauf", { sync: an }, key()).then(function (j) {
        c.disabled = false;
        if (!j.ok) { c.checked = vs.sync; meld(m, j.fehler || "Speichern nicht möglich.", "fehler"); return; }
        var lokal = verlaufLokal(); vs.sync = !!j.sync; vs.liste = j.eintraege || [];
        if (vs.sync && lokal.length && !vs.liste.length) { vs.liste = lokal.slice(0, 30); lokal.slice().reverse().forEach(function (e) { api("helfer-verlauf", { eintrag: e }, key()); }); }
        if (vs.sync) speicher(VERLAUF, null);
        syncZeigen(); verlaufZeigen(); standZeigen(); if (!vs.sync) gutZeigen(0, 0);
        meld(m, vs.sync ? "Eingeschaltet ✓" : "Ausgeschaltet: der Verlauf auf dem Server ist gelöscht.", "gut");
      });
    });
    var loesch = $("#loeschen");
    loesch.addEventListener("click", function () {
      if (!loesch.dataset.sicher) { loesch.dataset.sicher = "1"; loesch.textContent = "Wirklich alles löschen? Nochmals tippen"; return; }
      api("helfer-loeschen", {}, key()).then(function (j) { if (j.ok) { speicher(KEY, null); speicher(VERLAUF, null); anmelden(); meld($("#anm-meld"), j.aboAktiv ? "Deine Daten sind gelöscht. Wichtig: Dein Abo läuft weiter und wird weiter abgerechnet, bis du es im Kundenportal kündigst." : "Deine Daten sind gelöscht.", "gut"); } else meld($("#konto-meld"), j.fehler, "fehler"); });
    });
    laden();
  }

  var s = document.body.dataset.seite;
  if (s === "angebot") angebot(); else if (s === "start") start(); else if (s === "zugang") zugang(); else if (s === "app") app();
})();
