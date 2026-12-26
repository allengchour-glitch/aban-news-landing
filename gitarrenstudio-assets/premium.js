/* Premium-Einbau Gitarrenstudio (NEU, von Muse, 26.12.2026)
 * Klebe-Schicht für die neuen Module (Animationen, Meisterklasse,
 * Daniel-Reden, Satz-Varianten, Live-Gespräch, Stufen) plus:
 *  - Sauberes Menü: Meisterklasse + Live-Gespräch in der Pfad-Leiste,
 *    «Profil» in der Schnellzugriff-Leiste (öffnet den vorhandenen
 *    Profil-Dialog von schueler.js – kein zweites Profil-System).
 *  - Profil für Wiederkehrende: liest die ECHTEN Bestands-Schlüssel
 *    (aban.gitarrenstudio.v1, aban.profi.v1, aban.percussion.v1,
 *    aban.uebungsreise.v1, profil-Präfix aus aban.lernprofile.v1)
 *    plus die neuen Schlüssel (beatstudio.meisterklasse.1,
 *    beatstudio.stufe.1). Nichts wird erfunden: Gezählt wird nur,
 *    was in diesen Daten steht.
 *  - Übungsstücke-Bibliothek: Etüden, die ausschliesslich aus dem
 *    vorhandenen Material (Akkorde Em/Am, Muster und Tempi aus
 *    stufen.js) zusammengesetzt sind – klar als «Übungsstück von
 *    Daniel» gekennzeichnet. Keine fremden Songs.
 * Alle Logik-Funktionen sind rein und per Node testbar (premium-test.cjs).
 */
'use strict';

/* ---------- Profil: echte Bestandsdaten lesen ---------- */

const PROFIL_BEREICHE = [
  { key: 'aban.gitarrenstudio.v1', id: 'gitarre', name: 'Gitarre' },
  { key: 'aban.profi.v1', id: 'profi', name: 'Profi-Studio' },
  { key: 'aban.percussion.v1', id: 'percussion', name: 'Percussion' },
  { key: 'aban.uebungsreise.v1', id: 'reise', name: 'Übungsreise' },
];
const PFAD_NAMEN = { guitar: 'Gitarre', pro: 'Profi-Studio', perc: 'Percussion', reise: 'Übungsreise' };

function profilAktiv(speicher) {
  let id = 'ich', name = 'Mein Profil';
  try {
    const daten = JSON.parse(speicher.getItem('aban.lernprofile.v1'));
    if (daten && typeof daten.id === 'string') id = daten.id;
    const person = Array.isArray(daten?.personen) ? daten.personen.find(p => p.id === id) : null;
    if (person && typeof person.name === 'string' && person.name.trim()) name = person.name.trim();
  } catch (_) { /* kein Profil-Bestand → Standardprofil */ }
  return { id, name, praefix: id === 'ich' ? '' : 'profil.' + id + '.' };
}

function _json(speicher, key) {
  try { const v = JSON.parse(speicher.getItem(key)); return v && typeof v === 'object' ? v : null; }
  catch (_) { return null; }
}

/** Sammelt den Übungsstand aus dem Bestand. Fehlende Daten = ehrliche Nullen. */
function profilSammeln(speicher) {
  const aktiv = profilAktiv(speicher);
  const p = aktiv.praefix;
  const bereiche = {};
  let gesamtGespielt = 0;
  for (const b of PROFIL_BEREICHE) {
    const d = _json(speicher, p + b.key);
    const gespielt = d && Array.isArray(d.done) ? d.done.length : 0;
    const tempi = d && d.tempo && typeof d.tempo === 'object' ? Object.values(d.tempo).filter(v => Number.isFinite(v)) : [];
    bereiche[b.id] = {
      name: b.name, gespielt,
      aktuelleLektion: d && Number.isInteger(d.nr) ? d.nr : 0,
      bestTempo: tempi.length ? Math.max(...tempi) : null,
    };
    gesamtGespielt += gespielt;
  }
  /* Fehler-Muster ehrlich aus den Profi-Test-Logs (data.tests in aban.profi.v1):
     gezählt werden Log-Einträge mit score < 100, gruppiert nach Lektions-Index. */
  const fehler = {};
  const profi = _json(speicher, p + 'aban.profi.v1');
  if (profi && profi.tests && typeof profi.tests === 'object') {
    for (const [adresse, eintrag] of Object.entries(profi.tests)) {
      const logs = Array.isArray(eintrag?.log) ? eintrag.log : (Array.isArray(eintrag) ? eintrag : []);
      const idx = String(adresse).split('-')[0];
      for (const zeile of logs) if (zeile && Number.isFinite(zeile.score) && zeile.score < 100) {
        const name = 'Lektion ' + (Number.isInteger(+idx) ? (+idx + 1) : idx);
        fehler[name] = (fehler[name] || 0) + 1;
      }
    }
  }
  const pfad = (() => { try { return speicher.getItem(p + 'aban.studio.path'); } catch (_) { return null; } })();
  const letzterBereich = PROFIL_BEREICHE.find(b => b.id === ({ guitar: 'gitarre', pro: 'profi', perc: 'percussion', reise: 'reise' }[pfad] || '')) || PROFIL_BEREICHE[0];
  const mk = _json(speicher, 'beatstudio.meisterklasse.1');
  const stufeDaten = _json(speicher, 'beatstudio.stufe.1');
  return {
    profil: aktiv,
    bereiche,
    gesamtGespielt,
    fehlerMuster: fehler,
    weiter: { bereich: letzterBereich.name, lektionNr: (bereiche[letzterBereich.id]?.aktuelleLektion ?? 0) + 1 },
    meisterklasse: { bestanden: mk?.bestanden ? Object.keys(mk.bestanden).length : 0, sitzungen: mk?.sitzungen || 0 },
    stufeId: stufeDaten?.aktuell || stufeDaten?.stufe || null,
  };
}

/** Schwächen absteigend nach Häufigkeit – nur echte Zähler > 0. */
function schwaechenRanking(fehlerMuster) {
  return Object.entries(fehlerMuster || {})
    .filter(([, n]) => n > 0)
    .sort((a, b) => b[1] - a[1])
    .map(([name, anzahl]) => ({ name, anzahl }));
}

/** «Deine Stunde heute»: Schwächstes zuerst, dann Weiter-üben-Ziel. */
function stundenPlan(profilDaten) {
  const schritte = [];
  const schwach = schwaechenRanking(profilDaten.fehlerMuster);
  if (schwach.length) schritte.push('Schwäche zuerst: ' + schwach[0].name + ' in Ruhe wiederholen (' + schwach[0].anzahl + '× nicht sauber gemessen).');
  schritte.push('Weiter üben: ' + profilDaten.weiter.bereich + ', Lektion ' + profilDaten.weiter.lektionNr + '.');
  if (profilDaten.meisterklasse.bestanden) schritte.push('Meisterklasse: ' + profilDaten.meisterklasse.bestanden + ' Etappe(n) bestanden – nächste Etappe wagen.');
  return schritte;
}

/** Alle eigenen Schlüssel, die «Daten löschen» entfernt (nur vorhandene). */
function eigeneSchluessel(speicher) {
  const alle = [];
  for (let i = 0; i < speicher.length; i++) { const k = speicher.key(i); if (k) alle.push(k); }
  return alle.filter(k => k.startsWith('aban.') || k.startsWith('beatstudio.') || k.startsWith('profil.'));
}

/* ---------- Übungsstücke (Etüden aus Projekt-Material) ---------- */

const ETUEDEN_FOLGEN = [
  ['Em', 'Am'], ['Am', 'Em'], ['Em', 'Am', 'Em', 'Am'],
  ['Am', 'Em', 'Am', 'Em'], ['Em', 'Em', 'Am', 'Am'], ['Am', 'Am', 'Em', 'Em'],
];
const ETUEDEN_MUSTER = ['schlag', 'viertel', 'achtel', 'pop', 'zupfen'];
const ETUEDEN_DYNAMIK = ['Akzente auf 2 und 4', 'Leise Strophe, lauter Refrain', 'Anschlagstärke je Takt wechseln'];

/** Deterministische Etüden-Bibliothek. Jede Etüde: Akkorde, Muster, Ziel-Tempo,
 *  Abschnitte, Toncheck-Ziel und Tempo-Leiter – vollständig übbar.
 *  Stufen-Logik: Einstieg/Aufbau = ein Abschnitt, langsame Tempi;
 *  Profi+ = mehrteilig, schnellere Wechsel, Dynamik-Aufgabe. */
function etuedenBibliothek() {
  const liste = [];
  const stufenPlan = [
    { stufe: 'einstieg', tempi: [40, 60], abschnitte: ['A'], dynamik: null, wechsel: 'je Takt' },
    { stufe: 'aufbau', tempi: [60, 76], abschnitte: ['A'], dynamik: null, wechsel: 'je Takt' },
    { stufe: 'profi', tempi: [84, 96], abschnitte: ['A', 'B'], dynamik: 0, wechsel: 'je Takt' },
    { stufe: 'meisterklasse', tempi: [96, 112], abschnitte: ['A', 'B', 'A'], dynamik: 1, wechsel: 'je halber Takt' },
    { stufe: 'ultra-profi', tempi: [112], abschnitte: ['A', 'B', 'C'], dynamik: 2, wechsel: 'je halber Takt' },
  ];
  for (const plan of stufenPlan) {
    for (const folge of ETUEDEN_FOLGEN) {
      for (const muster of ETUEDEN_MUSTER) {
        for (const bpm of plan.tempi) {
          const id = 'et-' + plan.stufe + '-' + liste.length;
          liste.push({
            id, herkunft: 'uebungsstueck-daniel',
            titel: 'Übungsstück: ' + folge.join('–') + ' · ' + muster + ' · ' + bpm + ' BPM',
            stufe: plan.stufe, akkorde: [...new Set(folge)], folge, muster, bpm,
            abschnitte: plan.abschnitte, wechsel: plan.wechsel,
            dynamik: plan.dynamik === null ? null : ETUEDEN_DYNAMIK[plan.dynamik],
            tempoLeiter: [...new Set([40, 60, 76, 84, 96, 112].filter(t => t <= bpm))],
            toncheckZiel: 'Wechsel ' + folge.join('→') + ' bei ' + bpm + ' BPM, Timing in 8 von 10 Takten im Fenster.',
            vormachbar: true,
          });
        }
      }
    }
  }
  return liste;
}

/** Vollständigkeits-Check: true, wenn jede Etüde alle Pflichtfelder hat. */
function etuedenVollstaendig(liste) {
  return liste.every(e => e.titel && e.stufe && e.akkorde.length && e.muster &&
    Number.isFinite(e.bpm) && e.abschnitte.length && e.toncheckZiel && e.tempoLeiter.length);
}

/** Empfehlung: passende Stufe, Schwächen-Akkord (Em/Am) bevorzugt, sonst erste. */
function etuedeEmpfehlen(liste, stufeId, schwaecheAkkord) {
  const passende = liste.filter(e => e.stufe === stufeId);
  if (!passende.length) return liste[0] || null;
  if (schwaecheAkkord) { const treffer = passende.find(e => e.akkorde.includes(schwaecheAkkord)); if (treffer) return treffer; }
  return passende[0];
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { profilAktiv, profilSammeln, schwaechenRanking, stundenPlan, eigeneSchluessel,
    etuedenBibliothek, etuedenVollstaendig, etuedeEmpfehlen, PROFIL_BEREICHE };
}

/* ---------- Browser-Klebe-Schicht (nur mit DOM) ---------- */
if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', () => {
    const $ = id => document.getElementById(id);
    const speicher = (() => { try { return window.localStorage; } catch (_) { return null; } })();
    if (!speicher) return;

    /* --- Menü: Profil-Knopf (öffnet vorhandenen Dialog) --- */
    const studioNav = document.querySelector('.studioNav');
    if (studioNav && !$('navProfil')) {
      const b = document.createElement('button');
      b.id = 'navProfil'; b.innerHTML = '<svg><use href="#list"/></svg>Profil';
      b.setAttribute('aria-haspopup', 'dialog');
      b.onclick = () => { const w = $('werLernt'); if (w) w.click(); };
      const downloads = $('pakete');
      if (downloads) studioNav.insertBefore(b, downloads); else studioNav.appendChild(b);
    }

    /* --- Pfad-Leiste: Meisterklasse + Live-Gespräch --- */
    const paths = document.querySelector('.paths');
    const links = document.querySelector('.layout .left');
    let mkSitzung = null, lgSitzung = null, stimme = null;
    const neuerPfad = (id, text, ziel) => {
      const b = document.createElement('button');
      b.id = id; b.setAttribute('aria-pressed', 'false'); b.textContent = text;
      b.onclick = () => {
        const panel = $(ziel);
        const offen = panel && !panel.hidden;
        for (const p of ['mkPanel', 'lgPanel']) { const el = $(p); if (el) el.hidden = true; }
        for (const x of ['mkPath', 'lgPath']) { const el = $(x); if (el) el.setAttribute('aria-pressed', 'false'); }
        document.body.classList.remove('gs-fokus');
        if (panel && !offen) { panel.hidden = false; b.setAttribute('aria-pressed', 'true'); document.body.classList.add('gs-fokus'); }
      };
      return b;
    };

    if (paths && links) {
      /* Meisterklasse-Panel */
      const mk = document.createElement('section');
      mk.id = 'mkPanel'; mk.className = 'mk-panel'; mk.hidden = true;
      mk.setAttribute('aria-label', 'Meisterklasse mit Daniel');
      mk.innerHTML = '<div class="mk-status" id="mkStatus" data-zustand="bereit" role="status"><i></i><span>Bereit</span></div>' +
        '<div id="mkInhalt"><p class="mk-wahl">Wähle eine Etappe – Daniel hört live zu und gibt Feedback aus der echten Messung.</p><div class="mk-etappen" id="mkEtappen"></div>' +
        '<div class="mk-aktionen"><button type="button" id="mkWeiter" hidden>Weiter</button><button type="button" id="mkBewerten" hidden>Bewertung zeigen</button></div>' +
        '<div id="mkFeedback" role="status"></div></div>';
      links.appendChild(mk);
      /* Live-Gespräch-Panel */
      const lg = document.createElement('section');
      lg.id = 'lgPanel'; lg.className = 'lg-panel'; lg.hidden = true;
      lg.setAttribute('aria-label', 'Live-Video-Gespräch mit Daniel');
      lg.innerHTML = '<p class="lg-kennzeichnung" id="lgKennzeichnung"></p>' +
        '<div class="lg-buehne"><video id="lgEigen" autoplay muted playsinline hidden></video>' +
        '<div class="lg-status" id="lgStatus" role="status">Kein Gespräch</div></div>' +
        '<div id="lgVerlauf" class="lg-verlauf" aria-live="polite"></div>' +
        '<div class="lg-schnell"><button type="button" data-lg="Zeig mir das">Zeig mir das</button>' +
        '<button type="button" data-lg="Langsamer">Langsamer</button><button type="button" data-lg="Noch einmal">Noch einmal</button>' +
        '<button type="button" data-lg="War das richtig?">War das richtig?</button>' +
        '<button type="button" data-lg="Warum ist das so?">Warum ist das so?</button>' +
        '<button type="button" data-lg="Was mache ich falsch?">Was mache ich falsch?</button></div>' +
        '<form class="lg-eingabe" id="lgForm"><input id="lgText" type="text" autocomplete="off" placeholder="Daniel etwas sagen oder fragen …" aria-label="Nachricht an Daniel">' +
        '<button type="submit">Senden</button></form>' +
        '<div class="lg-steuerung"><button type="button" id="lgStart">Gespräch starten</button>' +
        '<button type="button" id="lgMikro" aria-pressed="false" disabled>Mikro</button>' +
        '<button type="button" id="lgKamera" aria-pressed="false" disabled>Kamera</button>' +
        '<button type="button" id="lgBeenden" class="lg-beenden" disabled>Beenden</button></div>';
      links.appendChild(lg);

      const proPfad = $('proPath');
      const mkBtn = neuerPfad('mkPath', 'Meisterklasse', 'mkPanel');
      const lgBtn = neuerPfad('lgPath', 'Live-Gespräch', 'lgPanel');
      if (proPfad && proPfad.nextSibling) { paths.insertBefore(lgBtn, proPfad.nextSibling); paths.insertBefore(mkBtn, lgBtn); }
      else { paths.appendChild(mkBtn); paths.appendChild(lgBtn); }

      /* Meisterklasse verdrahten */
      try {
        if (typeof MeisterklasseSitzung !== 'undefined') {
          mkSitzung = new MeisterklasseSitzung({ speicher });
          const etappenBox = $('mkEtappen');
          for (const e of mkSitzung.lektionen) {
            const b = document.createElement('button');
            b.type = 'button'; b.textContent = e.titel + ' · ' + e.bpm + ' BPM';
            b.onclick = () => {
              mkSitzung.starten(e.id);
              $('mkWeiter').hidden = false; $('mkBewerten').hidden = false;
              $('mkFeedback').textContent = 'Etappe gestartet bei ' + mkSitzung.tempo + ' BPM. Daniel wärmt mit dir auf.';
              const st = $('mkStatus'); st.dataset.zustand = mkSitzung.phase; st.querySelector('span').textContent = (typeof MK_STATUS_TEXT !== 'undefined' && MK_STATUS_TEXT[mkSitzung.phase]) || mkSitzung.phase;
            };
            etappenBox.appendChild(b);
          }
          $('mkWeiter').onclick = () => { mkSitzung.weiter(); const st = $('mkStatus'); st.dataset.zustand = mkSitzung.phase; st.querySelector('span').textContent = (typeof MK_STATUS_TEXT !== 'undefined' && MK_STATUS_TEXT[mkSitzung.phase]) || mkSitzung.phase; };
          $('mkBewerten').onclick = () => {
            const b = mkSitzung.bewerten();
            $('mkFeedback').textContent = !b.bewertet ? b.grund :
              'Gemessen: ' + b.takteGemessen + ' Takte. Timing ' + b.timing.ok + '/' + b.timing.von + ' im Fenster. ' +
              (b.griff.ok === null ? b.griff.hinweis : 'Griff ' + b.griff.ok + '/' + b.griff.von + ' richtig. ') +
              (b.buehnenreif ? 'Bühnenreif für diese Etappe.' : 'Noch nicht bühnenreif – die nächsten Schritte stehen in «Deine Stunde heute».');
            /* Fortgeschrittene Stufe: Daniel begründet die Bewertung mit dem
               Warum (Erklär-Schicht 2, erklaerung.js) statt nur «richtig/falsch». */
            try {
              if (b.bewertet && typeof erklaerungFuer === 'function' && typeof kontextAusEtappe === 'function') {
                const etappe = mkSitzung.etappe || mkSitzung.lektionen[1] || mkSitzung.lektionen[0];
                if (etappe) $('mkFeedback').textContent += ' Warum das zählt: ' + erklaerungFuer(kontextAusEtappe(etappe)).warum;
              }
            } catch (_) { /* Begründung optional */ }
            const schritte = $('stundeSchritte');
            if (schritte && b && Array.isArray(b.naechsteSchritte) && b.naechsteSchritte.length) {
              schritte.replaceChildren(...b.naechsteSchritte.map(s => { const li = document.createElement('li'); li.textContent = s; return li; }));
              const stunde = $('stunde'); if (stunde) stunde.hidden = false;
            }
          };
        }
      } catch (_) { /* Meisterklasse bleibt optional – Kurs läuft ohne sie weiter */ }

      /* Live-Gespräch verdrahten */
      try {
        if (typeof LiveGespraech !== 'undefined') {
          if (typeof DanielStimme !== 'undefined') { try { stimme = new DanielStimme({}); } catch (_) { stimme = null; } }
          lgSitzung = new LiveGespraech({ stimme });
          $('lgKennzeichnung').textContent = lgSitzung.kennzeichnung();
          const zeigeVerlauf = () => {
            const box = $('lgVerlauf'); if (!box) return;
            box.replaceChildren(...lgSitzung.verlauf.map(v => { const p = document.createElement('p'); p.className = v.von === 'daniel' ? 'lg-daniel' : 'lg-schueler'; p.textContent = (v.von === 'daniel' ? 'Daniel: ' : 'Du: ') + v.text; return p; }));
            $('lgStatus').textContent = lgSitzung.statusText();
          };
          $('lgStart').onclick = async () => {
            const r = await lgSitzung.starten({ video: true, audio: true });
            const video = $('lgEigen');
            if (lgSitzung.stream && video) { video.srcObject = lgSitzung.stream; video.hidden = !lgSitzung.kameraAn; }
            $('lgMikro').disabled = $('lgKamera').disabled = $('lgBeenden').disabled = false;
            $('lgMikro').setAttribute('aria-pressed', String(lgSitzung.mikroAn));
            $('lgKamera').setAttribute('aria-pressed', String(lgSitzung.kameraAn));
            if (r.hinweis) { const p = document.createElement('p'); p.textContent = r.hinweis; $('lgVerlauf').appendChild(p); }
            zeigeVerlauf();
          };
          $('lgBeenden').onclick = () => { lgSitzung.beenden(); const v = $('lgEigen'); if (v) { v.srcObject = null; v.hidden = true; } zeigeVerlauf(); };
          $('lgMikro').onclick = () => { lgSitzung.mikroUmschalten(); $('lgMikro').setAttribute('aria-pressed', String(lgSitzung.mikroAn)); };
          $('lgKamera').onclick = () => { lgSitzung.kameraUmschalten(); $('lgKamera').setAttribute('aria-pressed', String(lgSitzung.kameraAn)); const v = $('lgEigen'); if (v) v.hidden = !lgSitzung.kameraAn; };
          $('lgForm').onsubmit = e => { e.preventDefault(); const t = $('lgText').value.trim(); if (!t) return; $('lgText').value = ''; lgSitzung.schuelerSagt(t); zeigeVerlauf(); };
          for (const b of lg.querySelectorAll('[data-lg]')) b.onclick = () => { lgSitzung.schuelerSagt(b.dataset.lg); zeigeVerlauf(); };
        }
      } catch (_) { /* Gespräch bleibt optional */ }
    }

    /* --- «Für dich jetzt» in der Seitenleiste --- */
    const sidebar = $('sidebar');
    if (sidebar && typeof empfehleJetzt !== 'undefined' && typeof StufenStand !== 'undefined' && typeof uebungsPool !== 'undefined') {
      try {
        const stand = new StufenStand(speicher);
        const daten = profilSammeln(speicher);
        const schwaechen = schwaechenRanking(daten.fehlerMuster).length ? ['akkorde'] : [];
        let empfehlung = empfehleJetzt(uebungsPool().uebungen, { stufe: stand.daten.aktuell, schwaechen });
        /* Könnens-Check (fortgeschrittene.js): Gekonntes wird NICHT serviert –
           «Für dich jetzt» überspringt Themen, die der Check als gekonnt misst. */
        try {
          const checkRoh = JSON.parse(speicher.getItem('beatstudio.koennenscheck.1') || 'null');
          if (checkRoh && checkRoh.messungen && typeof bewerteCheck === 'function' && typeof gekonnteThemen === 'function') {
            const gekonnt = gekonnteThemen(bewerteCheck(checkRoh.messungen));
            if (gekonnt.length && empfehlung && empfehlung.uebung && gekonnt.includes(empfehlung.uebung.thema)) {
              const naechste = uebungsPool().uebungen.find(u => u.stufe === stand.daten.aktuell && !gekonnt.includes(u.thema) && u.id !== empfehlung.uebung.id);
              if (naechste) empfehlung = { ...empfehlung, uebung: naechste, grund: 'Daniel überspringt, was dein Check als gekonnt gemessen hat – weiter geht es hier.' };
            }
          }
        } catch (_) { /* Check-Filter optional */ }
        if (empfehlung && empfehlung.uebung) {
          const karte = document.createElement('div');
          karte.className = 'fdj-karte'; karte.id = 'fdjKarte';
          karte.innerHTML = '<small>Für dich jetzt · Daniel empfiehlt</small><strong></strong><span></span>';
          karte.querySelector('strong').textContent = empfehlung.uebung.titel;
          karte.querySelector('span').textContent = empfehlung.grund;
          const head = sidebar.querySelector('.courseHead');
          if (head) head.appendChild(karte);
        }
      } catch (_) { /* Empfehlung optional */ }
    }

    /* --- Profil-Daten im vorhandenen Profil-Dialog --- */
    const dialog = $('lernprofil');
    if (dialog && !$('profilDaten')) {
      const daten = profilSammeln(speicher);
      const box = document.createElement('div');
      box.id = 'profilDaten'; box.className = 'profil-daten';
      const zeilen = Object.values(daten.bereiche).map(b => b.name + ': ' + b.gespielt + ' geübt').join(' · ');
      const schwach = schwaechenRanking(daten.fehlerMuster);
      box.innerHTML = '<h3>Dein Übungsstand</h3>' +
        '<p><strong>Weiter üben:</strong> ' + daten.weiter.bereich + ', Lektion ' + daten.weiter.lektionNr + '</p>' +
        '<p>' + zeilen + '</p>' +
        (schwach.length ? '<p><strong>Woran Daniel mit dir arbeitet:</strong> ' + schwach.slice(0, 3).map(s => s.name + ' (' + s.anzahl + '×)').join(', ') + '</p>' : '<p>Noch keine Mess-Muster gespeichert – spiele eine Lektion mit Toncheck, dann zeigt Daniel hier deine Schwerpunkte.</p>') +
        '<p>Meisterklasse: ' + daten.meisterklasse.bestanden + ' Etappe(n) bestanden.</p>' +
        (() => { try {
          const checkRoh = JSON.parse(speicher.getItem('beatstudio.koennenscheck.1') || 'null');
          if (checkRoh && checkRoh.messungen && typeof bewerteCheck === 'function') {
            const b = bewerteCheck(checkRoh.messungen);
            if (b.gekonnt.length) return '<p><strong>Kannst du schon</strong> (im Check gemessen, wird nicht mehr serviert): ' + b.gekonnt.map(id => ({ wechsel: 'Wechsel-Geschwindigkeit', timing: 'Timing-Genauigkeit', rhythmus: 'Rhythmus halten', gehoer: 'Nach Gehör nachspielen' }[id] || id)).join(', ') + '</p>';
          } } catch (_) {}
          return '<p><strong>Kannst du schon:</strong> Noch kein Könnens-Check gespeichert – sobald der Check gemessen hat, führt Daniel Gekonntes hier und serviert es nicht mehr als Übung.</p>'; })() +
        '<p class="profil-hinweis">Alles bleibt lokal in diesem Browser – kein Konto, kein Server.</p>' +
        '<div class="row"><button type="button" id="profilExport">Daten exportieren (JSON)</button>' +
        '<button type="button" id="profilLoeschen">Alle Daten löschen</button></div><p role="status" id="profilDatenStatus"></p>';
      const form = $('profilForm');
      if (form) dialog.insertBefore(box, form); else dialog.appendChild(box);
      $('profilExport').onclick = () => {
        const exportDaten = {};
        for (const k of eigeneSchluessel(speicher)) { try { exportDaten[k] = JSON.parse(speicher.getItem(k)); } catch (_) { exportDaten[k] = speicher.getItem(k); } }
        const a = document.createElement('a');
        a.href = URL.createObjectURL(new Blob([JSON.stringify(exportDaten, null, 2)], { type: 'application/json' }));
        a.download = 'gitarrenstudio-profil.json'; a.click();
        setTimeout(() => URL.revokeObjectURL(a.href), 4000);
      };
      $('profilLoeschen').onclick = () => {
        if (!window.confirm('Wirklich alle Übungsdaten auf diesem Gerät löschen? Das kann nicht rückgängig gemacht werden.')) return;
        for (const k of eigeneSchluessel(speicher)) speicher.removeItem(k);
        $('profilDatenStatus').textContent = 'Alle Daten gelöscht. Die Seite lädt neu …';
        setTimeout(() => location.reload(), 600);
      };
      /* Stunde aus Profil-Daten füllen, wenn der Bestand nichts gesetzt hat */
      const schritte = $('stundeSchritte');
      if (schritte && !schritte.children.length) {
        schritte.replaceChildren(...stundenPlan(daten).map(s => { const li = document.createElement('li'); li.textContent = s; return li; }));
        const stunde = $('stunde'); if (stunde && daten.gesamtGespielt) stunde.hidden = false;
      }
    }

    /* --- Übungsstücke: eigener Dialog, an «Ganze Stücke üben» angedockt --- */
    if (!document.getElementById('etueden')) {
      const d = document.createElement('dialog');
      d.id = 'etueden'; d.setAttribute('aria-labelledby', 'etuedenTitel');
      d.innerHTML = '<div class="row"><h2 id="etuedenTitel">Übungsstücke von Daniel</h2>' +
        '<button class="dismiss" id="etuedenZu" aria-label="Übungsstücke schliessen">×</button></div>' +
        '<p>Etüden aus den Akkorden, Mustern und Tempi des Kurses – von Daniel zusammengestellt, keine fremden Songs.</p>' +
        '<label>Stufe <select id="etuedenStufe"><option value="">Alle Stufen</option><option value="einstieg">Einstieg</option>' +
        '<option value="aufbau">Aufbau</option><option value="profi">Profi</option><option value="meisterklasse">Meisterklasse</option>' +
        '<option value="ultra-profi">Ultra Profi</option></select></label><div id="etuedenListe" class="etueden-liste"></div>';
      document.body.appendChild(d);
      const liste = etuedenBibliothek();
      const malen = () => {
        const wahl = $('etuedenStufe').value;
        const box = $('etuedenListe');
        box.replaceChildren(...liste.filter(e => !wahl || e.stufe === wahl).map(e => {
          const p = document.createElement('p'); p.className = 'etuede';
          p.innerHTML = '<strong></strong><small></small>';
          p.querySelector('strong').textContent = e.titel;
          p.querySelector('small').textContent = e.stufe + ' · Akkorde ' + e.akkorde.join(', ') + ' · Abschnitte ' + e.abschnitte.join('-') + (e.dynamik ? ' · ' + e.dynamik : '') + ' · Ziel: ' + e.toncheckZiel;
          return p;
        }));
      };
      $('etuedenStufe').onchange = malen; malen();
      $('etuedenZu').onclick = () => d.close();
      const oeffner = document.createElement('button');
      oeffner.className = 'practiceLink'; oeffner.id = 'etuedenOeffnen';
      oeffner.innerHTML = '<span class="badge"><svg><use href="#note"/></svg></span><span><strong>Übungsstücke üben</strong><small>Viele Etüden von Daniel – auch für Profi und Ultra Profi</small></span><svg><use href="#next"/></svg>';
      oeffner.onclick = () => d.showModal();
      const stueckKnopf = $('stueckOeffnen');
      if (stueckKnopf && stueckKnopf.parentNode) stueckKnopf.parentNode.insertBefore(oeffner, stueckKnopf.nextSibling);
    }
  });
}
